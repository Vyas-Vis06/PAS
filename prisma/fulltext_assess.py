"""Full-text eligibility assessment (PRISMA 'reports assessed for eligibility').

For every study that passed title/abstract assessment, the stored full text (fulltext/<key>.txt.gz) is checked against
the criteria that the abstract alone could not settle:
  IC5  full text retrievable                                  -> 'not retrieved' when missing
  IC2  primary study (EC3 if the paper is a survey, review, position or vision paper on reading)
  IC4  the production property coded at abstract level is actually measured: at least MIN_HITS matches of the
       property's vocabulary within 120 characters of a number, in the experimental part of the paper
       (from the first Experiment/Evaluation/Results heading to the references). Studies included through the
       citation route of IC4 (>= 500 citations) need only IC2.
Automated evidence decides clear cases; every other record is listed in fulltext_review.txt with its evidence
snippets and decided by hand in fulltext_manual.tsv (key, decision INC/EC3/EC5, note). Both are merged into
fulltext_decisions.tsv, which synthesize.py reads. Q4 (code or data release) is re-scored from the full text.
Usage: python fulltext_assess.py"""
import csv, gzip, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_HITS = 3
VOCAB = dict(
    COST=r'\bcosts?\b|\$\s?\d|\btokens?\b|api calls|\bprice|\bbudget|cheaper|\bexpens',
    LAT=r'latenc|wall-?clock|\bseconds?\b|\bms\b|speed-?ups?|\bruntime|time to first|\bfaster\b',
    THR=r'throughput|tokens?/s|requests? per second|\bqps\b|\brps\b',
    REL=r'reliab|robust|\bfaults?\b|failure rates?|pass\^|consisten|varian|retr(?:y|ies)|recover',
    SEC=r'attack success|\basr\b|injection|adversar|jailbreak|exploit|malicious',
    PRIV=r'privacy|leak|\bpii\b|personal (?:data|information)|confidential',
    SAFE=r'\bsafe|\bharm|unsafe|\brisk',
    OBS=r'\btrac(?:e|es|ing)\b|attribut|debug|monitor|\blogs?\b|logging|observab',
    INTEROP=r'protocol|\bmcp\b|\ba2a\b|interoperab|\bstandard',
    MEM=r'memor(?:y|ies)|forget|retention|conflict|\bupdat|\bstale',
    EVAL=r'contaminat|\bjudge|agreement|validity|correlat|human evaluation|kappa|\bbias')
EVAL_HEAD = re.compile(r'\n\s*(?:\d+(?:\.\d+)?\s*)?(?:experiments?|experimental (?:setup|results|evaluation)|evaluation|results|'
                       r'empirical (?:study|evaluation|results)|case stud(?:y|ies))\s*\n', re.I)
REF_HEAD = re.compile(r'\n\s*(?:references|bibliography)\s*\n', re.I)
SURVEY = re.compile(r'\b(a survey|survey of|systematic review|literature review|position paper|vision paper|sok:|'
                    r'systematization of knowledge)\b', re.I)
LINK = re.compile(r'(?:github\.com|gitlab\.com|huggingface\.co|zenodo\.org)/[\w.-]+', re.I)
RELEASE = re.compile(r'(?:our|the|all) (?:code|data|dataset|benchmark|implementation|models?)[^.]{0,80}(?:is|are|will be|has been|have been) '
                     r'(?:publicly |openly |freely )?(?:available|released)|we (?:will )?(?:open-?source|release|make)[^.]{0,60}'
                     r'(?:code|data|dataset|benchmark|available)|code (?:is|are) available', re.I)


def released(text):
    """Q4 from the full text: a repository link in the front matter (title page, abstract, introduction footnotes),
    or a release statement within 300 characters of a repository link. Links to other people's code cited in the
    body do not count."""
    head = text[:max(6000, len(text) // 8)]
    if LINK.search(head):
        return 1
    for m in RELEASE.finditer(text):
        if LINK.search(text[max(0, m.start() - 300):m.end() + 300]):
            return 1
    return 0


def load(key):
    p = os.path.join(HERE, 'fulltext', key + '.txt.gz')
    return gzip.open(p, 'rt', encoding='utf-8').read() if os.path.exists(p) else None


def experimental_part(text):
    refs = REF_HEAD.search(text, len(text) // 3)
    end = refs.start() if refs else len(text)
    head = EVAL_HEAD.search(text, 1500, end)
    return text[head.start() if head else min(3000, end):end], bool(head)


def evidence(part, prop):
    hits, snips = 0, []
    for m in re.finditer(VOCAB[prop], part, re.I):
        win = part[max(0, m.start() - 120):m.end() + 120]
        if re.search(r'\d', win):
            hits += 1
            if len(snips) < 3:
                snips.append(' '.join(win.split()))
    return hits, snips


def main():
    inc = json.load(open(os.path.join(HERE, 'included_full.json'), encoding='utf-8'))
    log = json.load(open(os.path.join(HERE, 'fulltext_log.json'), encoding='utf-8'))
    manual = {}
    mp = os.path.join(HERE, 'fulltext_manual.tsv')
    if os.path.exists(mp):
        for r in csv.DictReader(open(mp, encoding='utf-8'), delimiter='\t'):
            manual[r['key']] = r
    rows, review = [], []
    for s in inc:
        k = s['key']
        if s['type'] == 'P':
            rows.append(dict(key=k, retrieved='spec', pages='', decision='INC', reason='specification (AACODS appraisal)',
                             evidence='', q4_fulltext=''))
            continue
        text = load(k)
        if text is None and k in manual:
            rows.append(dict(key=k, retrieved='documentation', pages='', decision=manual[k]['decision'],
                             reason='manual check: ' + manual[k]['note'], evidence='', q4_fulltext=1))
            continue
        if text is None:
            rows.append(dict(key=k, retrieved='no', pages='', decision='NR', reason='full text not retrievable (IC5)', evidence='',
                             q4_fulltext=''))
            continue
        part, has_head = experimental_part(text)
        props = [p for p in (s['props'] or '').split(',') if p and p != 'CIT']
        ev = {p: evidence(part, p) for p in props}
        ok = [p for p, (h, _) in ev.items() if h >= MIN_HITS]
        title = s['reftext'].split('"')[1] if '"' in s['reftext'] else s['short']
        survey = bool(SURVEY.search(title)) or (not has_head and SURVEY.search(text[:3000]) is not None)
        q4 = released(text)
        cit = 'CIT' in (s['props'] or '')
        if survey:
            auto, reason = None, 'reads as a secondary study (EC3?)'
        elif ok or (cit and not props):
            auto, reason = 'INC', ('IC4 evidence: ' + ', '.join(f'{p} {ev[p][0]}' for p in ok)) if ok else 'IC4 citation route'
        elif cit:
            auto, reason = 'INC', 'IC4 citation route (coded property not quantified: ' + ', '.join(props) + ')'
        else:
            auto, reason = None, 'coded property not found with numbers: ' + ', '.join(f'{p} {ev[p][0]}' for p in props)
        if k in manual:
            dec, reason = manual[k]['decision'], 'manual check: ' + manual[k]['note']
        elif auto:
            dec = auto
        else:
            dec = 'REVIEW'
            review.append(f'### {k} | {s["short"]} | props {s["props"]} | cites {s["cites"]} | {reason}\nTITLE: {title}\n'
                          f'ABSTRACT: {" ".join((s["abstract"] or "").split())[:900]}\n' +
                          '\n'.join(f'  [{p}] ' + ' || '.join(sn) for p, (h, sn) in ev.items()) + '\n')
        rows.append(dict(key=k, retrieved='yes', pages=log[k].get('pages', ''), decision=dec, reason=reason,
                         evidence='; '.join(f'{p}={h}' for p, (h, _) in ev.items()), q4_fulltext=q4))
    with open(os.path.join(HERE, 'fulltext_decisions.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['key', 'retrieved', 'pages', 'decision', 'reason', 'evidence', 'q4_fulltext'], delimiter='\t')
        w.writeheader(); w.writerows(rows)
    open(os.path.join(HERE, 'fulltext_review.txt'), 'w', encoding='utf-8').write('\n'.join(review))
    import collections
    print(collections.Counter(r['decision'] for r in rows), 'to review:', len(review))


if __name__ == '__main__':
    main()
