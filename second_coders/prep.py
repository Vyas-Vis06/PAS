"""Blind inputs for the round-12 second-coder agreement tests. Nothing here contains the first coder's labels."""
import csv, json, os, random
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
inc = {r['key']: r for r in csv.DictReader(open(os.path.join(R, 'prisma', 'included.csv'), encoding='utf-8'))}
full = {r['key']: r for r in json.load(open(os.path.join(R, 'prisma', 'included_full.json'), encoding='utf-8'))}
prim = sorted(k for k, r in inc.items() if r['type'] != 'P')
sample = random.Random(20261204).sample(prim, 60)
os.makedirs(os.path.join(H, 'extraction'), exist_ok=True)
with open(os.path.join(H, 'extraction', 'studies_blind.txt'), 'w', encoding='utf-8') as f:
    for i, k in enumerate(sample, 1):
        x = full.get(k, {})
        f.write(f"### X{i:03d}\nTitle/ref: {x.get('reftext', inc[k]['short'])}\narXiv: {x.get('arxiv') or 'none'}\nAbstract: {x.get('abstract', '')}\n\n")
csv.writer(open(os.path.join(H, 'extraction', 'key_map.csv'), 'w', newline='', encoding='utf-8')).writerows([['id', 'key']] + [[f'X{i:03d}', k] for i, k in enumerate(sample, 1)])
# external systems: units without first-coder layer columns
ext = os.path.join(R, 'round12', 'external')
rows = list(csv.DictReader(open(os.path.join(ext, 'systems_mapping.tsv'), encoding='utf-8'), delimiter='\t'))
os.makedirs(os.path.join(H, 'systems'), exist_ok=True)
w = csv.writer(open(os.path.join(H, 'systems', 'units_blind.tsv'), 'w', newline='', encoding='utf-8'), delimiter='\t')
w.writerow(['row_id', 'system', 'unit', 'url', 'paraphrase'])
for r in rows:
    w.writerow([r['row_id'], r['system'], r['unit'], r['url'], r['paraphrase']])
fail = list(csv.DictReader(open(os.path.join(ext, 'failure_coverage.tsv'), encoding='utf-8'), delimiter='\t'))
w = csv.writer(open(os.path.join(H, 'systems', 'failure_modes_blind.tsv'), 'w', newline='', encoding='utf-8'), delimiter='\t')
w.writerow(['taxonomy', 'mode_id', 'mode_name', 'source_url'])
for r in fail:
    w.writerow([r['taxonomy'], r['mode_id'], r['mode_name'], r['source_url']])
# gold set: 150-record blind re-judge sample
g = list(csv.DictReader(open(os.path.join(R, 'round12', 'search', 'gold', 'gold_decisions.csv'), encoding='utf-8')))
cand = {c.get('title', '').strip().lower(): c for c in json.load(open(os.path.join(R, 'round12', 'search', 'gold', 'gold_candidates.json'), encoding='utf-8'))}
gs = random.Random(20261205).sample(g, 150)
os.makedirs(os.path.join(H, 'gold'), exist_ok=True)
with open(os.path.join(H, 'gold', 'records_blind.txt'), 'w', encoding='utf-8') as f:
    for r in gs:
        c = cand.get(r['title'].strip().lower(), {})
        f.write(f"### {r['record']}\nTitle: {r['title']}\nYear: {r['year']}\nAbstract: {c.get('abstract') or '(none)'}\n\n")
print(len(sample), len(rows), len(fail), len(gs), sum(1 for r in gs if cand.get(r['title'].strip().lower())))
