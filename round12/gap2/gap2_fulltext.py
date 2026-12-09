"""Full-text assessment of the 7 main-pool records that both authors included in the blind double screening and the
automated title-abstract pass excluded (EC5). Same retrieval (arXiv PDF via PyMuPDF) and the same IC4 evidence rule as
prisma/fulltext_assess.py (>= 3 matches of the property vocabulary within 120 characters of a number, in the
experimental part); the property tested is the one the authors' notes name. Texts go to gap2/fulltext/<sid>.txt.gz,
results to gap2/gap2_result.tsv, snippets to gap2/gap2_review.txt for reading.
Usage: python -I gap2_fulltext.py <tmpdir>"""
import csv, gzip, os, sys, urllib.request
import fitz
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'prisma'))
from fulltext_assess import evidence, experimental_part, released, MIN_HITS  # noqa: E402
RECS = [  # sid, arXiv id, short, properties named in the authors' notes
    ('R239', '2308.04026', 'AgentSims', ['EVAL']),
    ('R511', '2502.10325', 'AgentPRM', ['COST']),
    ('R171', '2308.11730', 'Knowledge Graph Prompting', ['LAT']),
    ('R127', '2509.25140', 'ReasoningBank', ['COST']),
    ('R621', '2310.10634', 'OpenAgents', ['LAT', 'REL']),
    ('R615', '2403.17134', 'RepairAgent', ['COST']),
    ('R426', '2501.07834', 'Flow', ['LAT', 'REL']),
]


def fetch(ax, tmp):
    req = urllib.request.Request(f'https://arxiv.org/pdf/{ax}', headers={'User-Agent': 'PAS-survey-fulltext/1.0'})
    pdf = os.path.join(tmp, ax + '.pdf')
    with urllib.request.urlopen(req, timeout=120) as r, open(pdf, 'wb') as f:
        f.write(r.read())
    doc = fitz.open(pdf); txt = '\n'.join(p.get_text() for p in doc); n = doc.page_count; doc.close(); os.remove(pdf)
    return txt, n


def main(tmp):
    os.makedirs(os.path.join(HERE, 'fulltext'), exist_ok=True); os.makedirs(tmp, exist_ok=True)
    rows, review = [], []
    for sid, ax, short, props in RECS:
        p = os.path.join(HERE, 'fulltext', sid + '.txt.gz')
        if not os.path.exists(p):
            txt, n = fetch(ax, tmp)
            gzip.open(p, 'wt', encoding='utf-8').write(txt)
        txt = gzip.open(p, 'rt', encoding='utf-8').read()
        part, head = experimental_part(txt)
        ev = {q: evidence(part, q) for q in props}
        ok = [q for q, (h, _) in ev.items() if h >= MIN_HITS]
        rows.append(dict(sid=sid, arxiv=ax, short=short, props=','.join(props), eval_heading=head,
                         evidence='; '.join(f'{q}={h}' for q, (h, _) in ev.items()),
                         rule=('INC (' + ','.join(ok) + ')') if ok else 'not met', q4_fulltext=released(txt)))
        review.append(f'### {sid} {short} arXiv:{ax} props {props}\n' + '\n'.join(f'  [{q}] ' + ' || '.join(s) for q, (h, s) in ev.items()))
    with open(os.path.join(HERE, 'gap2_result.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
    open(os.path.join(HERE, 'gap2_review.txt'), 'w', encoding='utf-8').write('\n\n'.join(review))
    for r in rows: print(r)


if __name__ == '__main__':
    main(sys.argv[1])
