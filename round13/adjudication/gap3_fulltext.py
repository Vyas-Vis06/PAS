"""Full-text assessment of the 5 main-pool records (plus R511, see RECS) that the human consensus on the 21 disagreements (round 13) included
and the automated title-abstract pass excluded (EC5). Same retrieval and IC4 evidence rule as round12/gap2/gap2_fulltext.py
and prisma/fulltext_assess.py; the rule only flags evidence, the decision is made by reading (gap3_decisions.tsv).
Properties tested: those named in AN's note, plus cost and latency where the note names none.
Texts -> fulltext/<sid>.txt.gz, results -> gap3_result.tsv, snippets -> gap3_review.txt.
Usage: python -I gap3_fulltext.py <tmpdir>"""
import csv, gzip, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REV, 'prisma'))
sys.path.insert(0, os.path.join(REV, 'round12', 'gap2'))
from fulltext_assess import evidence, experimental_part, released, MIN_HITS  # noqa: E402
from gap2_fulltext import fetch  # noqa: E402
RECS = [  # sid, arXiv id, short, properties
    ('R083', '2501.07811', 'CodeCoR', ['REL', 'COST']),
    # R309 and R466 were read here while AN's decision stood on all 21 rows; the consensus of 19 Dec 2026 excludes both on
    # title and abstract, so they are not returned and gap3_decisions.tsv omits them (both were EC5 here in any case).
    ('R309', '2505.16282', 'ARPO', ['COST', 'LAT']),
    ('R466', '2406.11176', 'IPR', ['COST', 'LAT']),
    ('R495', '2501.01702', 'AgentRefine', ['REL']),
    ('R508', '2504.10458', 'GUI-R1', ['COST', 'LAT']),
    # round12/gap2 read the wrong AgentPRM (Choudhury, arXiv 2502.10325); the screened record R511 is arXiv 2511.08325
    ('R511', '2511.08325', 'AgentPRM', ['COST', 'LAT']),
]


def main(tmp):
    os.makedirs(os.path.join(HERE, 'fulltext'), exist_ok=True); os.makedirs(tmp, exist_ok=True)
    rows, review = [], []
    for sid, ax, short, props in RECS:
        p = os.path.join(HERE, 'fulltext', sid + '.txt.gz')
        if not os.path.exists(p):
            txt, _ = fetch(ax, tmp)
            gzip.open(p, 'wt', encoding='utf-8').write(txt)
        txt = gzip.open(p, 'rt', encoding='utf-8').read()
        part, head = experimental_part(txt)
        ev = {q: evidence(part, q) for q in props}
        ok = [q for q, (h, _) in ev.items() if h >= MIN_HITS]
        rows.append(dict(sid=sid, arxiv=ax, short=short, props=','.join(props), eval_heading=head,
                         evidence='; '.join(f'{q}={h}' for q, (h, _) in ev.items()),
                         rule=('INC (' + ','.join(ok) + ')') if ok else 'not met', q4_fulltext=released(txt)))
        review.append(f'### {sid} {short} arXiv:{ax} props {props}\n' + '\n'.join(f'  [{q}] ' + ' || '.join(s) for q, (h, s) in ev.items()))
    with open(os.path.join(HERE, 'gap3_result.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
    open(os.path.join(HERE, 'gap3_review.txt'), 'w', encoding='utf-8').write('\n\n'.join(review))
    for r in rows:
        print(r)


if __name__ == '__main__':
    main(sys.argv[1])
