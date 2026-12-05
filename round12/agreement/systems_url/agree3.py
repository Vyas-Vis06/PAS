"""Third coder (opened every page) vs first coder and vs second coder on the 44-unit sample -> coder3_agreement.json"""
import csv, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
rd = lambda p, dl=',': {r['row_id']: r for r in csv.DictReader(open(p, encoding='utf-8'), delimiter=dl)}
c3 = rd(os.path.join(H, 'coder3_units.csv'))
c1 = rd(os.path.join(R, 'external', 'systems_mapping.tsv'), '\t'); c2 = rd(os.path.join(R, 'agreement', 'systems', 'second_coder_units.csv'))
import numpy as np
from sklearn.metrics import cohen_kappa_score as ck
rng = np.random.default_rng(20261208)
def kap(a, b):  # same kappa + percentile bootstrap as tests/agree_r12.py (that script has no import guard)
    a, b = np.array(list(map(str, a))), np.array(list(map(str, b))); lab = sorted(set(a) | set(b))
    f = lambda x, y: ck(x, y, labels=lab); v = []
    for _ in range(2000):
        i = rng.integers(0, len(a), len(a)); v.append(f(a[i], b[i]))
    v = np.array([x for x in v if not np.isnan(x)])
    return dict(n=len(a), agree=round(float(np.mean(a == b)), 3), kappa=round(float(f(a, b)), 3), ci=[round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)])
ids = sorted(c3); ok = [i for i in ids if c3[i]['url_opened'] == '1']
out = dict(n=len(ids), url_opened=len(ok),
           layer=kap([c1[i]['layer'] for i in ids], [c3[i]['layer'] for i in ids]),
           layer_pages_describing_unit=kap([c1[i]['layer'] for i in ok], [c3[i]['layer'] for i in ok]),
           boundary=kap([c1[i]['boundary_violation'] for i in ids], [c3[i]['boundary_violation'] for i in ids]),
           layer_vs_second=kap([c2[i]['layer'] for i in ids], [c3[i]['layer'] for i in ids]),
           second_vs_first_same_sample=kap([c1[i]['layer'] for i in ids], [c2[i]['layer'] for i in ids]),
           unassignable_first=sum(c1[i]['layer'] == 'UNASSIGNABLE' for i in ids), unassignable_third=sum(c3[i]['layer'] == 'UNASSIGNABLE' for i in ids),
           bv_first=sum(c1[i]['boundary_violation'] == '1' for i in ids), bv_third=sum(c3[i]['boundary_violation'] == '1' for i in ids),
           disagreements=[dict(row=i, first=c1[i]['layer'], third=c3[i]['layer']) for i in ids if c1[i]['layer'] != c3[i]['layer']])
json.dump(out, open(os.path.join(H, 'coder3_agreement.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
