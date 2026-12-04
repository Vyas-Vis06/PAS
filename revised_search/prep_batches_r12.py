"""new_above_floor.json -> batches/batch_NN.txt (240 per batch, ids N0001..) + records_map.tsv, same format as floor_screen/prep_batches.py"""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HERE, 'batches'), exist_ok=True)
W = json.load(open(os.path.join(HERE, 'new_above_floor.json'), encoding='utf-8'))
rows = []
for i, r in enumerate(W, 1):
    s = r.get('s2') or {}
    ax = (r.get('arxiv') or {}).get('arxiv') or (s.get('externalIds') or {}).get('ArXiv') or ''
    rows.append(dict(rid=f'N{i:04d}', arxiv=ax, s2=s.get('paperId', ''), title=' '.join(str(r['title']).split()), year=r['year'],
                     cites=s.get('citationCount') or 0, queries=';'.join(r['found_by']), abstract=' '.join(str(r.get('abstract') or '').split())))
with open(os.path.join(HERE, 'records_map.tsv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
for b in range(0, len(rows), 240):
    with open(os.path.join(HERE, 'batches', f'batch_{b // 240 + 1:02d}.txt'), 'w', encoding='utf-8') as fh:
        for x in rows[b:b + 240]:
            fh.write(f"### {x['rid']}\nTitle: {x['title']}\nYear: {x['year']}\nAbstract: {x['abstract'] or '(no abstract available)'}\n\n")
print(len(rows), 'records,', -(-len(rows) // 240), 'batches')
