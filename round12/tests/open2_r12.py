"""Open-coding replication: second blind open coding vs layers and vs the first open coding; Gwet AC1 for QA items."""
import csv, json, os, sys
import numpy as np
from sklearn.metrics import normalized_mutual_info_score as nmi, adjusted_rand_score as ari
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
lab = {r['id']: r['primary_layer'] for r in csv.DictReader(open(os.path.join(R, 'round12', 'open_coding', 'blind_map.tsv'), encoding='utf-8'), delimiter='\t')}
c2 = {r['id']: r['category'] for r in csv.DictReader(open(os.path.join(R, 'round12', 'agreement', 'open_codes2', 'assign.csv'), encoding='utf-8'))}
c1 = {r['id']: r['category'] for r in csv.DictReader(open(os.path.join(R, 'round12', 'open_coding', 'blind_llm', 'open_codes.csv'), encoding='utf-8'))} \
    if 'category' in open(os.path.join(R, 'round12', 'open_coding', 'blind_llm', 'open_codes.csv'), encoding='utf-8').readline() else None
ids = [i for i in c2 if i in lab and lab[i]]
y = [lab[i] for i in ids]; z = [c2[i] for i in ids]
rng = np.random.default_rng(20261208)
null = [nmi(rng.permutation(y), z) for _ in range(1000)]
res = dict(n=len(ids), categories=len(set(z)), nmi_vs_layers=round(nmi(y, z), 4), ari_vs_layers=round(ari(y, z), 4),
           null_mean=round(float(np.mean(null)), 4), null_max=round(float(np.max(null)), 4))
# per-layer recovery: share of the layer in its main category, and that category's purity
per = {}
for l in sorted(set(y)):
    cs = [c for yy, c in zip(y, z) if yy == l]
    main = max(set(cs), key=cs.count); p = cs.count(main) / len(cs)
    q = sum(1 for yy, c in zip(y, z) if c == main and yy == l) / sum(1 for c in z if c == main)
    per[l] = dict(n=len(cs), main=main, p_main=round(p, 3), purity=round(q, 3), verdict='recovered' if p >= .5 and q >= .5 else 'split' if p < .5 else 'merged')
res['per_layer'] = per
if c1:
    both = [i for i in ids if i in c1]
    res['nmi_vs_first_open_coding'] = round(nmi([c1[i] for i in both], [c2[i] for i in both]), 4)
    res['ari_vs_first_open_coding'] = round(ari([c1[i] for i in both], [c2[i] for i in both]), 4)

def ac1(a, b):
    cats = sorted(set(a) | set(b)); n = len(a); pa = np.mean(np.array(a) == np.array(b))
    pi = [(a.count(c) + b.count(c)) / (2 * n) for c in cats]; pe = sum(p * (1 - p) for p in pi) / (len(cats) - 1) if len(cats) > 1 else 0
    return round(float((pa - pe) / (1 - pe)), 3) if pe < 1 else 1.0
inc = {r['key']: r for r in csv.DictReader(open(os.path.join(R, 'prisma', 'included.csv'), encoding='utf-8'))}
km = {r['id']: r['key'] for r in csv.DictReader(open(os.path.join(R, 'round12', 'agreement', 'extraction', 'key_map.csv'), encoding='utf-8'))}
sc = list(csv.DictReader(open(os.path.join(R, 'round12', 'agreement', 'extraction', 'second_coder.csv'), encoding='utf-8')))
res['qa_gwet_ac1'] = {q: ac1([str(float(inc[km[r['id']]][q] or 0)) for r in sc], [str(float(r[q] or 0)) for r in sc]) for q in ('Q2', 'Q3', 'Q5')}
res['qa_mean_diff_second_minus_first'] = {q: round(float(np.mean([float(r[q] or 0) - float(inc[km[r['id']]][q] or 0) for r in sc])), 3) for q in ('Q2', 'Q3', 'Q5')}
json.dump(res, open(os.path.join(H, 'open2_r12.json'), 'w'), indent=1)
print(json.dumps(res, indent=0)[:2500])
