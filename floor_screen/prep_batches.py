"""Write every below-floor record (original 6 Oct 2026 search) into screening batches.
Usage: python prep_batches.py   -> batches/batch_NN.txt + records_map.tsv"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.join(HERE, '..', '..', 'prisma')
U = json.load(open(os.path.join(PR, 'records_unique.json'), encoding='utf-8'))
below = [r for r in U if (r.get('auto') or '').startswith('below citation floor')]
assert len(below) == 5588, len(below)
def f(r, k):
    for src in ('s2', 'arxiv'):
        v = (r.get(src) or {}).get(k)
        if v: return v
    return ''
rows = []
for i, r in enumerate(below, 1):
    ax = (r.get('arxiv') or {}).get('arxiv') or ((r.get('s2') or {}).get('externalIds') or {}).get('ArXiv') or ''
    rows.append(dict(rid=f'F{i:04d}', arxiv=ax, s2=(r.get('s2') or {}).get('paperId', ''),
                     title=' '.join(str(f(r, 'title')).split()), year=f(r, 'year'),
                     cites=(r.get('s2') or {}).get('citationCount') or 0,
                     queries=';'.join(r.get('found_by') or []), abstract=' '.join(str(f(r, 'abstract') or f(r, 'summary')).split())))
with open(os.path.join(HERE, 'records_map.tsv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
B = 240
for b in range(0, len(rows), B):
    with open(os.path.join(HERE, 'batches', f'batch_{b // B + 1:02d}.txt'), 'w', encoding='utf-8') as fh:
        for x in rows[b:b + B]:
            fh.write(f"### {x['rid']}\nTitle: {x['title']}\nYear: {x['year']}\nAbstract: {x['abstract'] or '(no abstract available)'}\n\n")
print(len(rows), 'records,', -(-len(rows) // B), 'batches,', sum(1 for x in rows if not x['abstract']), 'without abstract')
