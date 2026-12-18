"""Build the evidence base and every generated artifact of the review from the stored decisions.

Inputs : screening.json, abstract_screen.txt, coding_db.tsv, coding_refs.tsv, ref_meta.json,
         records_unique.json, identification.json, search_log.json
Outputs: included.csv (master extraction table), refs_review.json (references for new studies),
         ../content/gen_tab_*.md, gen_prisma_text.md, gen_appqa.md, ../figs/fig19_prisma.png,
         counts.json (numbers quoted in Section 'Answers to the research questions'),
         kappa_sample.csv (second-reviewer sheet, decisions hidden)."""
import collections, csv, json, os, random, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.dirname(HERE)
sys.path.insert(0, REV)
sys.path.insert(0, HERE)
from fetch_refs import norm, title_of  # noqa: E402
import refformat  # noqa: E402

CONTENT = os.path.join(REV, 'content')
os.makedirs(CONTENT, exist_ok=True)
LAYER = dict(IA='Interaction', PL='Planning', ME='Memory', KN='Knowledge', TO='Tools', OR='Orchestration',
             EX='Execution', EV='Evaluation', OB='Observability', GV='Governance', IN='Infrastructure')
TYPE = dict(M='Method', S='System', B='Benchmark', E='Empirical', P='Specification')
MOD = dict(T='Text', C='Code', W='Web', G='GUI/OS', MM='Multimodal', D='Tabular')
PROP = dict(COST='Cost', LAT='Latency', THR='Throughput', REL='Reliability', SEC='Security', PRIV='Privacy',
            SAFE='Safety', OBS='Observability', INTEROP='Interoperability', MEM='Memory integrity',
            EVAL='Evaluation validity', CIT='Foundational')
# DB record -> already-cited key where titles differ slightly
MANUAL_MAP = {'R342': 'r30', 'R477': 'r108',
              # round 13: studies included through the human double screening; their references live in refs_springer.json
              'R171': 'wang2024kgp', 'R127': 'ouyang2025reasoningbank', 'R615': 'bouzenia2025repairagent',
              'R426': 'niu2025flow', 'R083': 'pan2026codecor'}
HUMAN_FD = os.path.join(REV, 'round12', 'human_validation', 'final_decisions.json')
FLOOR_CIT = 500


def read_tsv(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding='utf-8'), delimiter='\t'))


def load():
    import refs as R
    S = {s['sid']: s for s in json.load(open(os.path.join(HERE, 'screening.json'), encoding='utf-8'))}
    absdec = {}
    for ln in open(os.path.join(HERE, 'abstract_screen.txt'), encoding='utf-8'):
        if ln.startswith('R'):
            sid, code = ln.split('#')[0].split()[:2]
            absdec[sid] = code
    W = json.load(open(os.path.join(HERE, 'records_unique.json'), encoding='utf-8'))
    wk = {('ax:' + w['arxiv']['arxiv'] if w.get('arxiv') else 's2:' + w['s2']['paperId']): w for w in W}
    meta = json.load(open(os.path.join(HERE, 'ref_meta.json'), encoding='utf-8'))
    return R, S, absdec, wk, meta


def ref_text_of(R, key):
    t = R.REFS[key]['text']
    if t.startswith('see refs_springer.json'):  # round-12/13 keys: the text is kept in refs_springer.json
        t = json.load(open(os.path.join(REV, 'refs_springer.json'), encoding='utf-8'))[key]['text']
    return t


def make_key(rec, used):
    a = (rec.get('authors') or [{'name': 'anon'}])[0]['name'].split()[-1].lower()
    a = re.sub(r'[^a-z]', '', a) or 'anon'
    w = re.sub(r'[^a-z0-9]', '', rec['title'].split(':')[0].split()[0].lower())[:12]
    k = f'{a}{rec.get("year")}{w}'
    base, i = k, 2
    while k in used:
        k, i = f'{base}{chr(96 + i)}', i + 1
    used.add(k)
    return k


def q1_from_text(text, venue_kind):
    if venue_kind == 'spec':
        return None
    t = text.lower()
    if 'workshop' in t or 'symposi' in t and 'fall' in t:
        return 0.5
    if re.search(r'arxiv:\d', t) and not re.search(r'\bin (proc|advances|findings|companion)|transactions|journal|nature|bmj|proc\. acm', t):
        return 0
    return 1


ART = re.compile(r'github\.com|gitlab|huggingface\.co|code (is|are|will be)? ?(publicly |openly |freely )?(available|released)|'
                 r'open[- ]sourc|we (release|open-source|make)|publicly available|available at http|https?://', re.I)


def arxiv_comments(ids):
    cf = os.path.join(HERE, 'arxiv_comments.json')
    cache = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
    todo = [i for i in ids if i and i not in cache]
    ns = {'a': 'http://www.w3.org/2005/Atom', 'x': 'http://arxiv.org/schemas/atom'}
    for k in range(0, len(todo), 100):
        chunk = todo[k:k + 100]
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(dict(id_list=','.join(chunk), max_results=100))
        for t in range(6):
            try:
                body = urllib.request.urlopen(url, timeout=120).read()
                break
            except Exception:  # noqa: BLE001
                time.sleep(5 + 5 * t)
        for e in ET.fromstring(body).findall('a:entry', ns):
            aid = re.sub(r'v\d+$', '', e.find('a:id', ns).text.rsplit('/abs/', 1)[-1])
            c = e.find('x:comment', ns)
            cache[aid] = c.text if c is not None else ''
        for i in chunk:
            cache.setdefault(i, '')
        json.dump(cache, open(cf, 'w', encoding='utf-8'))
        time.sleep(3)
    return cache


def arxiv_authors(ids):
    """Author lists as entered on arXiv (Semantic Scholar sometimes splits given names with hyphens)."""
    cf = os.path.join(HERE, 'arxiv_authors.json')
    cache = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
    todo = sorted({i for i in ids if i and i not in cache})
    ns = {'a': 'http://www.w3.org/2005/Atom'}
    for k in range(0, len(todo), 100):
        chunk = todo[k:k + 100]
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(dict(id_list=','.join(chunk), max_results=100))
        for t in range(6):
            try:
                body = urllib.request.urlopen(url, timeout=120).read()
                break
            except Exception:  # noqa: BLE001
                time.sleep(5 + 5 * t)
        for e in ET.fromstring(body).findall('a:entry', ns):
            aid = re.sub(r'v\d+$', '', e.find('a:id', ns).text.rsplit('/abs/', 1)[-1])
            cache[aid] = [' '.join(a.find('a:name', ns).text.split()) for a in e.findall('a:author', ns)]
        json.dump(cache, open(cf, 'w', encoding='utf-8'))
        time.sleep(3)
    return cache


def main():
    R, S, absdec, wk, meta = load()
    rr = os.path.join(REV, 'refs_review.json')
    review_keys = set(json.load(open(rr, encoding='utf-8'))) if os.path.exists(rr) else set()
    REFS = {k: v for k, v in R.REFS.items() if k not in review_keys}  # match only against the paper's own references
    used = set(REFS)
    db_rows = read_tsv('coding_db.tsv')
    # round 13 (editor point 1): records that the first pass excluded on title and abstract and the two authors' double
    # screening included (agreed or by consensus) go to full-text assessment like any other abstract inclusion.
    # The first-pass decisions in absdec stay as they are (kappa_key.csv is built from them).
    human_ret = sorted(r['sid'] for r in json.load(open(HUMAN_FD, encoding='utf-8'))['human_include'])
    hrows = read_tsv('coding_db_human.tsv')
    assert sorted(r['sid'] for r in hrows) == human_ret and all(absdec[s] != 'INC' for s in human_ret)
    db_rows += hrows
    absfinal = dict(absdec, **{s: 'INC' for s in human_ret})
    ref_rows = read_tsv('coding_refs.tsv')

    # ---- map DB records to existing keys
    reftitle = {norm(title_of(v['text']) or '')[:50]: k for k, v in REFS.items() if title_of(v['text'])}
    included, new_refs = [], {}
    axa = arxiv_authors([(wk[S[r['sid']]['key']].get('arxiv') or {}).get('arxiv') or
                         ((wk[S[r['sid']]['key']]['s2'].get('externalIds') or {}).get('ArXiv')) for r in db_rows])
    for r in db_rows:
        s = S[r['sid']]
        rec = wk[s['key']]['s2']
        arx = (wk[s['key']].get('arxiv') or {}).get('arxiv') or (rec.get('externalIds') or {}).get('ArXiv')
        key = MANUAL_MAP.get(r['sid']) or reftitle.get(norm(s['title'])[:50])
        if key is None:
            key = make_key(rec, used)
            frec = dict(rec, authors=[{'name': n} for n in axa[arx]]) if arx in axa and axa[arx] else rec
            text, note = refformat.format_s2(frec, arx)
            new_refs[key] = dict(text=text, verified=note + f' (search record {r["sid"]})')
            ref_text = text
        else:
            ref_text = ref_text_of(R, key)
        included.append(dict(r, key=key, arm='DB', year=rec.get('year'), arxiv=arx, abstract=rec.get('abstract') or s['abstract'],
                             cites=rec.get('citationCount'), reftext=ref_text))
    db_keys = {i['key'] for i in included}

    # ---- other-methods arm: resolve TBD by citation count, skip those already found by the DB arm
    om_assessed, om_excl = [], collections.Counter()
    BG_REASON = {}
    for r in ref_rows:
        k = r['key']
        if k in db_keys or k in {'page2021prisma', 'kitchenham2007slr', 'wohlin2014snowballing', 'cohen1960kappa', 'tyndall2010aacods'}:
            continue
        m = (meta.get(k) or {}).get('s2') or {}
        cites = m.get('citationCount')
        st = r['status']
        if st == 'TBD':
            st = 'INC' if (cites or 0) >= FLOOR_CIT else 'BG'
            BG_REASON[k] = 'EC5'
        om_assessed.append(k)
        if st == 'BG':
            reason = BG_REASON.get(k) or ('EC3' if any(w in r['short'].lower() for w in ('survey', 'coala', 'levels of agi'))
                                          else 'EC2' if k == 'r53' else 'EC5' if k in ('r52', 'r59', 'r60', 'r62', 'r65', 'r79', 'r97',
                                                                                        'r103', 'r104', 'wu2026kair') else 'EC4')
            om_excl[reason] += 1
            continue
        props = r['props']
        if 'CIT' in props and (cites or 0) < FLOOR_CIT:  # foundational route only if the count supports it
            props = ','.join(p for p in props.split(',') if p != 'CIT')
            if not props:
                om_assessed.pop()
                om_excl['EC5'] += 1
                continue
        included.append(dict(r, sid='', props=props, arm='OM', year=m.get('year'), arxiv=meta.get(k, {}).get('arxiv'),
                             abstract=m.get('abstract') or '', cites=cites, reftext=REFS[k]['text']))

    # reports sought for retrieval: the input of fulltext.py / fulltext_assess.py
    json.dump([{k: i.get(k) for k in ('key', 'arm', 'sid', 'short', 'arxiv', 'props', 'type', 'cites', 'reftext', 'abstract')} for i in included],
              open(os.path.join(HERE, 'included_full.json'), 'w', encoding='utf-8'), indent=0)
    # ---- full-text eligibility (fulltext_assess.py): drop reports not retrieved or excluded on reading
    ftd = {r['key']: r for r in read_tsv('fulltext_decisions.tsv')} if os.path.exists(os.path.join(HERE, 'fulltext_decisions.tsv')) else {}
    if ftd:
        pending = [i['key'] for i in included if ftd.get(i['key'], {}).get('decision') in (None, 'REVIEW')]
        assert not pending, f'full-text decision missing for {pending[:10]}'
    ft = {arm: dict(sought=0, not_retrieved=0, assessed=0, excluded=collections.Counter(), included=0) for arm in ('DB', 'OM')}
    ft_excluded = []
    kept = []
    for i in included:
        d = ftd.get(i['key'], {'decision': 'INC'})
        a = ft[i['arm']]
        a['sought'] += 1
        if d['decision'] == 'NR':
            a['not_retrieved'] += 1
            ft_excluded.append((i, 'IC5', d['reason']))
            continue
        a['assessed'] += 1
        if d['decision'] != 'INC':
            a['excluded'][d['decision']] += 1
            ft_excluded.append((i, d['decision'], d['reason'].replace('manual check: ', '')))
            continue
        a['included'] += 1
        if d.get('q4_fulltext') not in (None, ''):
            i['q4_ft'] = int(d['q4_fulltext'])
        kept.append(i)
    included = kept

    # ---- quality appraisal (Q1 venue, Q4 artifact automated; Q2/Q3/Q5 coded)
    com = arxiv_comments([i['arxiv'] for i in included])
    for i in included:
        if i['type'] == 'P':
            i.update(Q1='', Q2='', Q3='', Q4='', Q5='', QA='', AACODS={'mcp_spec': 6, 'a2a_spec': 6, 'otel_genai': 5.5,
                                                                        'bedrock_guardrails': 5.5, 'promptfoo': 5}[i['key']])
            continue
        q1 = q1_from_text(i['reftext'], 'paper')
        q4 = i['q4_ft'] if 'q4_ft' in i else (1 if ART.search((i['abstract'] or '') + ' ' + (com.get(i['arxiv']) or '')) else 0)
        q = [q1, float(i['Q2'] or 0), float(i['Q3'] or 0), q4, float(i['Q5'] or 0)]
        i.update(Q1=q1, Q2=q[1], Q3=q[2], Q4=q4, Q5=q[4], QA=sum(q), AACODS='')

    # ---- write master table and references
    cols = ['key', 'arm', 'sid', 'short', 'year', 'layers', 'type', 'modality', 'bench_metric', 'contribution', 'props',
            'cites', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'QA', 'AACODS']
    with open(os.path.join(HERE, 'included.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(included)
    json.dump(new_refs, open(os.path.join(REV, 'refs_review.json'), 'w', encoding='utf-8'), indent=0)

    # ---- generated layer tables
    def row(i):
        props = '; '.join(PROP[p] for p in i['props'].split(',') if p)
        return ' | '.join([f'{i["short"]} [@{i["key"]}]', TYPE[i['type']], MOD[i['modality']],
                           (i['bench_metric'] or '-').replace(' | ', '; '), i['contribution'] or '-', props])

    TABLES = [('gen_tab_planning.md', 'tab:planning', ['PL'], 'Included studies on planning and reasoning.'),
              ('gen_tab_memory.md', 'tab:memstudies', ['ME'], 'Included studies on agent memory.'),
              ('gen_tab_knowledge.md', 'tab:kstudies', ['KN'], 'Included studies on the knowledge layer.'),
              ('gen_tab_tools.md', 'tab:toolbench', ['TO'], 'Included studies on tools, tool protocols, and tool-use benchmarks.'),
              ('gen_tab_orch.md', 'tab:orchstudies', ['OR'], 'Included studies on orchestration and multi-agent coordination.'),
              ('gen_tab_bench.md', 'tab:bench', ['EV'], 'Included evaluation studies: benchmarks, judges, and evaluation-validity studies.'),
              ('gen_tab_obs.md', 'tab:obsstudies', ['OB'], 'Included studies on observability, provenance, and failure attribution.'),
              ('gen_tab_serving.md', 'tab:serving', ['EX', 'IN', 'IA'], 'Included studies on execution, serving, and cost control.'),
              ('gen_tab_defenses.md', 'tab:defenses', ['GV'], 'Included studies on security, safety, privacy, and governance.')]
    head = 'Study | Type | Modality | Benchmark; metric | Contribution | Production property'
    sizes = {}
    for fname, label, codes, cap in TABLES:
        rows = sorted((i for i in included if i['layers'].split(',')[0] in codes), key=lambda i: (i['type'], i['year'] or 0, i['short'].lower()))
        sizes[label] = len(rows)
        full = (f'{cap} All included studies whose primary layer this is, coded with the shared extraction fields of '
                f'Section {{sec:extraction}}; "Foundational" marks inclusion through the citation route of IC4.')
        open(os.path.join(CONTENT, fname), 'w', encoding='utf-8').write(
            f'::table {label} | {full}\n{head}\n' + '\n'.join(row(i) for i in rows) + '\n::end\n')
        # short manuscripts: most-cited rows first; build_paper keeps the first TOPK and points to the full supplement table
        top = sorted(rows, key=lambda i: -(i['cites'] or 0))
        short = (f'{cap} The {{TOPK}} most-cited of the {len(rows)} included studies whose primary layer this is, coded with the shared '
                 f'extraction fields of Section {{sec:extraction}}; {{app:appqa}} lists all {len(rows)} with their coding and quality scores.')
        open(os.path.join(CONTENT, fname.replace('.md', '_top.md')), 'w', encoding='utf-8').write(
            f'::table {label} | {short}\n{head}\n' + '\n'.join(row(i) for i in top) + '\n::end\n')

    # ---- appendix: quality appraisal of every included study
    qa_rows = sorted(included, key=lambda i: (list(LAYER).index(i['layers'].split(',')[0]), i['short'].lower()))

    def f(x):
        return '' if x in ('', None) else ('%g' % x)
    MET = (('attack success', 'ASR'), ('success', 'SR'), ('accuracy', 'Acc'), ('pass', 'pass'), ('f1', 'F1'), ('cost', 'Cost'),
           ('token', 'Cost'), ('latency', 'Lat'), ('throughput', 'Thr'), ('utility', 'Util'), ('resolve', 'Res'), ('progress', 'Prog'))

    def metric_short(i):
        m = (i['bench_metric'] or '').split(';')[-1].lower()
        out = []
        for term, lab in MET:
            if term in m.replace('attack success', 'asr' if term == 'success' else 'attack success') and lab not in out:
                out.append(lab)
        return ', '.join(out[:3]) or 'other'

    PA = dict(COST='Cost', LAT='Lat', THR='Thr', REL='Rel', SEC='Sec', PRIV='Priv', SAFE='Safe', OBS='Obs', INTEROP='Int', MEM='Mem',
              EVAL='Eval', CIT='Fnd')
    MA = dict(T='Text', C='Code', W='Web', G='GUI', MM='MM', D='Tab')
    lines = [f'{i["short"]} [@{i["key"]}] | {"D" if i["arm"] == "DB" else "O"} | {i["layers"].split(",")[0]} | {i["type"]} | '
             f'{MA[i["modality"]]} | {metric_short(i)} | {", ".join(PA[p] for p in i["props"].split(",") if p)} | '
             + (' | '.join(f(i[q]) for q in ('Q1', 'Q2', 'Q3', 'Q4', 'Q5')) + f' | {f(i["QA"])}'
                if i['type'] != 'P' else f'- | - | - | - | - | {f(i["AACODS"])}/6 AACODS')
             for i in qa_rows]
    open(os.path.join(CONTENT, 'gen_appqa.md'), 'w', encoding='utf-8').write(
        '::table tab:qa | Coding and quality appraisal of every included study, ordered by primary layer. Arm: D database, O other methods. '
        'Layer: IA interaction, PL planning, ME memory, KN knowledge, TO tools, OR orchestration, EX execution, EV evaluation, '
        'OB observability, GV governance, IN infrastructure. Type: M method, S system, B benchmark, E empirical, P specification. '
        'Modality: MM multimodal, Tab tabular. Metric (normalized): Acc accuracy, SR success rate, ASR attack success rate, pass pass@k or '
        'pass^k, F1, Cost, Lat latency, Thr throughput, Util utility, Res resolve rate, Prog progress rate, other: any other metric. Property: Lat latency, Thr throughput, Rel reliability, Sec security, Priv privacy, '
        'Obs observability, Int interoperability, Mem memory integrity, Eval evaluation validity, Fnd foundational (citation route). '
        'Q1 peer-reviewed venue; Q2 public benchmark or real environment; Q3 baselines or ablations; Q4 code or data release stated in '
        'the full text; Q5 production property reported quantitatively; each scores 1, 0.5 or 0. Specifications are appraised with '
        'AACODS (out of 6)\n'
        'Study | Arm | Layer | Type | Modality | Metric | Property | Q1 | Q2 | Q3 | Q4 | Q5 | Total\n' + '\n'.join(lines) + '\n::end\n')

    # ---- counts for the flow diagram and the RQ answers
    ident = json.load(open(os.path.join(HERE, 'identification.json'), encoding='utf-8'))
    title = collections.Counter(s['title_decision'] for s in S.values())
    absc = collections.Counter(absfinal.values())   # after the human double screening (round 13)
    absc_first = collections.Counter(absdec.values())
    prim = [i for i in included if i['type'] != 'P']
    cnt = dict(
        ident=ident, title=dict(title), abstract=dict(absc),
        db_included=sum(i['arm'] == 'DB' for i in included), db_abstract_included=absc_first['INC'],
        abstract_first_pass=dict(absc_first), human_returned=len(human_ret), om_assessed=len(om_assessed), om_excluded=dict(om_excl),
        om_included=sum(i['arm'] == 'OM' for i in included), total=len(included), specs=sum(i['type'] == 'P' for i in included),
        new_refs=len(new_refs), primary_layer=dict(collections.Counter(LAYER[i['layers'].split(',')[0]] for i in included)),
        any_layer=dict(collections.Counter(LAYER[c] for i in included for c in i['layers'].split(','))),
        type=dict(collections.Counter(TYPE[i['type']] for i in included)),
        modality=dict(collections.Counter(MOD[i['modality']] for i in included)),
        props=dict(collections.Counter(PROP[p] for i in included for p in i['props'].split(',') if p)),
        gov_props=dict(collections.Counter(PROP[p] for i in included if i['layers'].split(',')[0] == 'GV'
                                           for p in i['props'].split(',') if p)),   # RQ5: governance-primary only
        year=dict(sorted(collections.Counter(str(i['year']) for i in included).items())),
        peer_reviewed=sum(i['Q1'] == 1 for i in prim), workshop=sum(i['Q1'] == 0.5 for i in prim),
        preprint=sum(i['Q1'] == 0 for i in prim), n_primary=len(prim),
        q_mean={q: round(sum(float(i[q]) for i in prim) / len(prim), 2) for q in ('Q1', 'Q2', 'Q3', 'Q4', 'Q5')},
        qa_mean=round(sum(i['QA'] for i in prim) / len(prim), 2),
        reports_cost=sum('COST' in i['props'] for i in included),
        bench_cost=sum(i['type'] == 'B' and 'COST' in i['props'] for i in included),
        n_bench=sum(i['type'] == 'B' for i in included),
        gov_recent=sum(i['layers'].split(',')[0] == 'GV' and (i['year'] or 0) >= 2025 for i in included),
        mem_recent=sum(i['layers'].split(',')[0] == 'ME' and (i['year'] or 0) >= 2025 for i in included),
        reliability_props=sum('REL' in i['props'] for i in included),
        table_sizes=sizes,
        fulltext={k: dict(v, excluded=dict(v['excluded'])) for k, v in ft.items()},
        ft_assessed=ft['DB']['assessed'] + ft['OM']['assessed'])
    # metrics vocabulary in benchmark/metric field
    mv = collections.Counter()
    for i in included:
        m = (i['bench_metric'] or '').split(';')[-1].lower()
        for term, lab in (('success', 'success rate'), ('accuracy', 'accuracy'), ('attack success', 'attack success rate'),
                          ('pass', 'pass@k / pass^k'), ('f1', 'F1'), ('cost', 'cost'), ('token', 'tokens'), ('latency', 'latency'),
                          ('throughput', 'throughput'), ('utility', 'utility'), ('resolve', 'resolve rate'), ('progress', 'progress rate')):
            if term in m.replace('attack success', 'asr' if term == 'success' else 'attack success'):  # ASR is not task success
                mv[lab] += 1
    cnt['metrics'] = dict(mv.most_common())
    cnt['metric_passk'] = mv.get('pass@k / pass^k', 0)
    cnt['modality_gui'] = cnt['modality'].get('GUI/OS', 0)

    # ---- one cross-layer summary table on the shared extraction fields (used by the RQ answers in every version)
    def top(counter, k=2):
        return ', '.join(f'{lab} {n}' for lab, n in counter.most_common(k)) or '-'
    srows = []
    for code in ('PL', 'ME', 'KN', 'TO', 'OR', 'EX', 'IN', 'EV', 'OB', 'GV'):
        grp = [i for i in included if i['layers'].split(',')[0] == code]
        pg = [i for i in grp if i['type'] != 'P']
        mvl = collections.Counter(lab for i in grp for term, lab in (('success', 'success rate'), ('accuracy', 'accuracy'),
                                  ('attack success', 'attack success rate'), ('pass', 'pass@k / pass^k'), ('cost', 'cost'),
                                  ('latency', 'latency'), ('throughput', 'throughput'), ('f1', 'F1'))
                                  if term in (i['bench_metric'] or '').split(';')[-1].lower().replace(
                                      'attack success', 'asr' if term == 'success' else 'attack success'))
        srows.append(' | '.join([LAYER[code], str(len(grp)),
                                 top(collections.Counter(TYPE[i['type']] for i in grp)),
                                 top(collections.Counter(MOD[i['modality']] for i in grp)), top(mvl),
                                 top(collections.Counter(PROP[p] for i in grp for p in i['props'].split(',') if p and p != 'CIT')),
                                 f'{sum(i["Q1"] == 1 for i in pg)}/{len(pg)}',
                                 '%.1f' % (sum(i['QA'] for i in pg) / len(pg)) if pg else '-']))
    assert sum(int(r.split(' | ')[1]) for r in srows) + sum(i['layers'].split(',')[0] == 'IA' for i in included) == len(included)
    open(os.path.join(CONTENT, 'gen_tab_layersummary.md'), 'w', encoding='utf-8').write(
        '::table tab:layersummary | Included studies by primary PAS layer on the shared extraction fields: number of studies, the two most '
        'frequent study types, modalities, reported metrics and production properties, the share of primary studies published at a '
        'peer-reviewed venue (Q1 = 1), and their mean quality score (QA), out of 5. The last two columns leave out the specifications, '
        'which are appraised with AACODS, so their denominator can be smaller than the study count. '
        + ('Interaction, for which the search had no query block, is the primary layer of no included study and has no row. '
           if not any(i['layers'].split(',')[0] == 'IA' for i in included) else '')
        + 'Execution and infrastructure are listed separately.\n'
        'Layer | Studies | Study types | Modalities | Metrics | Production properties | Peer-reviewed | QA\n'
        + '\n'.join(srows) + '\n::end\n')
    # seed coverage. Denominator: every included primary study collected by hand (seed set, targeted searches), either arm
    # the round-13 keys were registered in refs.py only to carry their references; they came from the database search, not the seed set
    seed = {k for k in REFS if k not in set(MANUAL_MAP.values()) - {'r30', 'r108'}}
    cnt['seed_db'] = sum(1 for i in included if i['arm'] == 'DB' and i['key'] in seed)
    cnt['seed_all'] = sum(1 for i in included if i['key'] in seed and i['type'] != 'P')
    assert 0 < cnt['seed_db'] <= cnt['seed_all'], (cnt['seed_db'], cnt['seed_all'])
    json.dump(cnt, open(os.path.join(HERE, 'counts.json'), 'w'), indent=1)

    # ---- PRISMA text paragraph
    ex_t = cnt['title']
    title_ex = sum(v for k, v in ex_t.items() if k != 'I')
    abs_ex = sum(v for k, v in absc.items() if k != 'INC')
    assert ident['to_screening'] == len(S) == title_ex + ex_t['I']
    assert ex_t['I'] == len(absdec) == abs_ex + absc['INC']
    om_ex = sum(om_excl.values())
    assert cnt['om_assessed'] == om_ex + ft['OM']['sought']
    fdb, fom = ft['DB'], ft['OM']
    def exs(c):
        return ', '.join(f'{k} {v}' for k, v in sorted(c.items())) or 'none'

    def kappa_sentence():
        # ponytail: kappa.py writes kappa_result.json (human second reviewer) and llm_agreement.py writes llm_agreement.json
        # (blind automated re-screenings); a human result takes precedence
        kf, lf = os.path.join(HERE, 'kappa_result.json'), os.path.join(HERE, 'llm_agreement.json')
        lead = f'A random sample of 145 of the {ident["to_screening"]} screened records (20%) was '
        if os.path.exists(kf):
            k = json.load(open(kf, encoding='utf-8'))
            return (lead + 'drawn for independent screening by the second author, with the first-pass decisions hidden. '
                    f'Agreement with the first-pass decisions was {k["agreement"]:.0%} (Cohen\'s kappa {k["kappa"]:.2f}, n = {k["n"]}); '
                    f'the {k["n_disagree"]} disagreements were settled by discussion with the last author.')
        if not os.path.exists(lf):
            return (lead + 'drawn for independent screening, with the first-pass decisions hidden; no agreement statistic is '
                    'reported yet.')
        g = json.load(open(lf, encoding='utf-8'))
        p = g['passes']
        ci = lambda d: f'{d["kappa"]:.2f} [{d["kappa_ci95"][0]:.2f}, {d["kappa_ci95"][1]:.2f}]'
        return (lead + 're-screened blind by three other LLMs (Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5), each given only the '
                'title, year and abstract of every record and the written criteria, never the first-pass decisions. Against the '
                'first pass, Cohen\'s kappa for include versus exclude (95% bootstrap interval) was '
                f'{ci(p["haiku"])} for Haiku, {ci(p["sonnet"])} for Sonnet and {ci(p["opus"])} for Opus, with raw agreement of '
                f'{p["haiku"]["agreement"]:.0%}, {p["sonnet"]["agreement"]:.0%} and {p["opus"]["agreement"]:.0%}; the majority vote '
                f'of the three gave {ci(g["majority"])}, and Fleiss\' kappa among the three re-screenings was '
                f'{g["fleiss_automated"]:.2f}. All four raters agreed on {g["unanimous_with_first"]} of the {g["n"]} records. '
                f'Of the {sum(p[m]["first_exc_model_inc"] + p[m]["first_inc_model_exc"] for m in p)} disagreements over the three models, '
                f'{sum(p[m]["first_exc_model_inc"] for m in p)} were records that the first pass excluded and a re-screening included '
                f'({p["haiku"]["first_exc_model_inc"]}, {p["sonnet"]["first_exc_model_inc"]} and {p["opus"]["first_exc_model_inc"]} for '
                f'Haiku, Sonnet and Opus, against {p["haiku"]["first_inc_model_exc"]}, {p["sonnet"]["first_inc_model_exc"]} and '
                f'{p["opus"]["first_inc_model_exc"]} the other way), so on the whole the first pass was the stricter screener. '
                'These are agreements between language models of one family, the same family as the first pass, so they show how '
                'consistently such models apply the written criteria and not how a human reviewer would decide; the human checks '
                'are reported in Section {sec:humanval}. The re-screenings had no citation counts and could not use the 500-citation route of IC4.')

    def ftsent(f):
        got = 'all were retrieved' if not f['not_retrieved'] else f'{f["not_retrieved"]} could not be retrieved'
        n_ex = sum(f['excluded'].values())
        exc = 'none was excluded on reading' if not n_ex else f'{n_ex} {"was" if n_ex == 1 else "were"} excluded on reading ({exs(f["excluded"])})'
        return f'{got}, {f["assessed"]} were assessed, {exc} and {f["included"]} were included'
    weakest = min(('Q1', 'Q2', 'Q3', 'Q4', 'Q5'), key=lambda q: cnt['q_mean'][q])
    wname = dict(Q1='publication at a peer-reviewed venue (Q1)', Q2='evaluation on a public benchmark or real environment (Q2)',
                 Q3='comparison with baselines (Q3)', Q4='release of code or data, scored from the full text (Q4)',
                 Q5='quantitative reporting of a production property (Q5)')[weakest]
    seed_db, seed_all = cnt['seed_db'], cnt['seed_all']
    txt = (
        f'The database searches returned {ident["records_total"]:,} records ({ident["records_s2"]:,} from Semantic Scholar and '
        f'{ident["records_arxiv"]:,} from arXiv). Removing {ident["duplicates_removed"]:,} duplicates left {ident["unique"]:,} unique records. '
        f'Of these, {ident["auto_below_floor"]:,} fell below the citation floor, and {ident["auto_no_metadata"]} were removed because they had no Semantic Scholar record and therefore no citation count against which the floor could be checked, so '
        f'{ident["to_screening"]} records went to title screening. Title screening excluded {title_ex} '
        f'(EC1 {ex_t.get("E1", 0)}, EC2 {ex_t.get("E2", 0)}, EC3 {ex_t.get("E3", 0)}, EC4 {ex_t.get("E4", 0)}, EC6 {ex_t.get("E7", 0)}). '
        f'The {ex_t["I"]} remaining records were screened on title and abstract against all criteria, which excluded {abs_ex} '
        f'(EC5 {absc.get("E5", 0)}, EC3 {absc.get("E3", 0)}, EC1 {absc.get("E1", 0)}); this count is net of {len(human_ret)} records that '
        f'the first pass had excluded as capability-only and that the two authors\' double screening of a random sample included '
        f'(Section {{sec:humanval}}). The full texts of the remaining {fdb["sought"]} reports '
        f'were sought; {ftsent(fdb)}. '
        f'Through other methods we assessed {cnt["om_assessed"]} further records (the seed set of studies that the database arm did not '
        f'return, plus specifications and documentation). Of these, {om_ex} did not meet the criteria at the abstract stage '
        f'(EC3 {om_excl.get("EC3", 0)}, EC4 {om_excl.get("EC4", 0)}, EC5 {om_excl.get("EC5", 0)}, EC2 {om_excl.get("EC2", 0)}) and are cited only '
        f'as background. Of the {fom["sought"]} reports sought, {ftsent(fom)}. The review therefore rests on {cnt["total"]} '
        f'studies ({cnt["total"] - cnt["specs"]} primary studies and {cnt["specs"]} specifications or official documents). Fig. {{fig:prisma}} '
        f'shows the flow, and Table {{tab:fulltext}} lists every report excluded at the full-text stage with its reason.\n\n'
        f'*Coverage of the seed set.* Of the {seed_all} included primary studies that we had collected by hand (the seed set and the '
        f'targeted searches), the database arm retrieved and included {seed_db} ({seed_db / seed_all:.0%}); the other {seed_all - seed_db} '
        f'reached the review only through the other methods. The database arm also missed most of the 2026 production work (for example '
        f'transactional tool execution and reliability benchmarks), which sits below the citation floor, and {cnt["total"] - cnt["db_included"]} '
        f'of the {cnt["total"]} included studies came from other methods. Against a reference set of 323 eligible studies cited by five '
        f'independent surveys, the database search retrieved 42% before the citation floor and 28% after it (Section {{sec:limitations}}), '
        f'so the database arm should be read as a reproducible core of the literature and not as a complete census. '
        f'Conversely, {cnt["db_included"] - seed_db} included studies came from the database search alone.\n\n'
        f'*Quality of the evidence.* Table {{tab:qasummary}} summarizes the appraisal of the {cnt["n_primary"]} included primary studies. '
        f'Of these, {cnt["peer_reviewed"]} were published at a peer-reviewed venue, {cnt["workshop"]} at a workshop and '
        f'{cnt["preprint"]} are preprints; the mean total '
        f'score is {cnt["qa_mean"]} out of 5. The weakest item is {wname}, with a mean of {cnt["q_mean"][weakest]}, which limits '
        f'the reproducibility of the reported results.\n\n'
        '*Screening agreement.* ' + kappa_sentence() + chr(10))

    # ---- full-text exclusions, one row per report, and the quality-appraisal summary
    ftrows = [f'{i["short"]} [@{i["key"]}] | {"Database" if i["arm"] == "DB" else "Other"} | {code} | {why}'
              for i, code, why in sorted(ft_excluded, key=lambda x: (x[1], x[0]['short'].lower()))]
    open(os.path.join(CONTENT, 'gen_tab_fulltext.md'), 'w', encoding='utf-8').write(
        '::table tab:fulltext | Reports excluded at the full-text stage, with the criterion that failed and the reason recorded for each. '
        'IC5: full text not retrievable; EC3: secondary study on reading; EC5: the production property coded from the abstract is not '
        'measured in the paper\n'
        'Study | Arm | Code | Reason\n' + ('\n'.join(ftrows) if ftrows else 'None | - | - | No report was excluded at this stage') + '\n::end\n')
    qrows = []
    names = dict(Q1='Q1 peer-reviewed venue', Q2='Q2 public benchmark or real environment', Q3='Q3 baselines or ablations',
                 Q4='Q4 code or data released (full text)', Q5='Q5 production property quantified')
    for q in ('Q1', 'Q2', 'Q3', 'Q4', 'Q5'):
        v = [float(i[q]) for i in prim]
        qrows.append(f'{names[q]} | {sum(x == 1 for x in v)} | {sum(x == 0.5 for x in v)} | {sum(x == 0 for x in v)} | {sum(v) / len(v):.2f}')
    tot = [i['QA'] for i in prim]
    bands = [('4.0-5.0', lambda x: x >= 4), ('3.0-3.5', lambda x: 3 <= x < 4), ('2.0-2.5', lambda x: 2 <= x < 3), ('below 2.0', lambda x: x < 2)]
    qrows.append('Total score (out of 5): ' + '; '.join(f'{b} {sum(f(x) for x in tot)}' for b, f in bands) +
                 f' | - | - | - | {sum(tot) / len(tot):.2f}')
    specs = [i for i in included if i['type'] == 'P']
    qrows.append(f'Specifications, AACODS (out of 6) | {len(specs)} documents | - | - | ' +
                 f'{sum(float(i["AACODS"]) for i in specs) / max(1, len(specs)):.2f}')
    open(os.path.join(CONTENT, 'gen_tab_qasummary.md'), 'w', encoding='utf-8').write(
        f'::table tab:qasummary | Results of the quality appraisal of the {len(prim)} included primary studies: number of studies scoring 1, '
        '0.5 and 0 on each item, and the item mean; the last rows give the distribution of total scores and the AACODS appraisal of '
        'specifications. Per-study scores are listed in {app:appqa}\n'
        'Item | Score 1 | Score 0.5 | Score 0 | Mean\n' + '\n'.join(qrows) + '\n::end\n')
    open(os.path.join(CONTENT, 'gen_prisma_text.md'), 'w', encoding='utf-8').write(txt)

    # ---- second-reviewer sample (decisions hidden) and the key with first-pass decisions kept separately
    rnd = random.Random(20261006)
    sample = rnd.sample(sorted(S), 145)
    with open(os.path.join(HERE, 'kappa_sample.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['record', 'title', 'year', 'abstract', 'decision (include/exclude)', 'reason code', 'reviewer'])
        for sid in sample:
            w.writerow([sid, S[sid]['title'], S[sid]['year'], ' '.join((S[sid]['abstract'] or '').split()), '', '', ''])
    with open(os.path.join(HERE, 'kappa_key.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['record', 'first_pass'])
        for sid in sample:
            t = S[sid]['title_decision']
            w.writerow([sid, 'include' if t == 'I' and absdec.get(sid) == 'INC' else 'exclude'])

    print(json.dumps({k: cnt[k] for k in ('db_included', 'om_assessed', 'om_excluded', 'om_included', 'total', 'new_refs',
                                          'primary_layer', 'table_sizes')}, indent=1))
    return cnt


if __name__ == '__main__':
    main()
