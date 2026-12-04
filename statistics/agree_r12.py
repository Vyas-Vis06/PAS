"""Second-coder agreement (round 12). Both coders are LLMs; this measures coding consistency, not human agreement."""
import csv, json, os, collections
import numpy as np
from sklearn.metrics import cohen_kappa_score as ck
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); AG = os.path.join(R, 'round12', 'agreement')
rd = lambda p, d=',': list(csv.DictReader(open(p, encoding='utf-8'), delimiter=d))
rng = np.random.default_rng(20261207)

def boot(a, b, f, n=2000):
    a, b = np.array(a), np.array(b); v = []
    for _ in range(n):
        i = rng.integers(0, len(a), len(a)); v.append(f(a[i], b[i]))
    v = np.array([x for x in v if not np.isnan(x)])
    return [round(float(np.percentile(v, 2.5)), 3), round(float(np.percentile(v, 97.5)), 3)]

def kap(a, b, weights=None):
    a, b = list(map(str, a)), list(map(str, b))
    lab = sorted(set(a) | set(b))
    f = lambda x, y: ck(x, y, weights=weights, labels=lab)
    k = f(a, b)
    po = float(np.mean(np.array(a) == np.array(b))); q = max(len(lab), 2)
    pi = np.array([(a.count(c) + b.count(c)) / (2 * len(a)) for c in lab]); pe = float(np.sum(pi * (1 - pi))) / (q - 1)
    # Gwet AC1 and PABAK: prevalence-insensitive companions to kappa (unweighted; for ordinal Q items they treat levels as nominal)
    return dict(n=len(a), agree=round(po, 3), kappa=round(float(k), 3), ci=boot(a, b, f),
                ac1=round((po - pe) / (1 - pe), 3), pabak=round((q * po - 1) / (q - 1), 3))

out = {}
# 1 extraction / QA
L = dict(Planning='PL', Memory='ME', Knowledge='KN', Tools='TO', Orchestration='OR', Execution='EX', Evaluation='EV', Observability='OB',
         Governance='GV', Infrastructure='IN', Interaction='IA')
T = dict(Method='M', System='S', Benchmark='B', Empirical='E')
M = {'Text': 'T', 'Code': 'C', 'Web': 'W', 'GUI/OS': 'G', 'Multimodal': 'MM', 'Tabular/Data': 'D'}
P = {'Cost': 'COST', 'Latency': 'LAT', 'Throughput': 'THR', 'Reliability': 'REL', 'Security': 'SEC', 'Privacy': 'PRIV', 'Safety': 'SAFE',
     'Observability': 'OBS', 'Interoperability': 'INTEROP', 'Memory integrity': 'MEM', 'Evaluation validity': 'EVAL', 'Foundational': 'CIT'}
inc = {r['key']: r for r in rd(os.path.join(R, 'prisma', 'included.csv'))}
km = {r['id']: r['key'] for r in rd(os.path.join(AG, 'extraction', 'key_map.csv'))}
sc = rd(os.path.join(AG, 'extraction', 'second_coder.csv'))
f1 = {k: [] for k in ('layer', 'type', 'modality', 'Q2', 'Q3', 'Q5')}; f2 = {k: [] for k in f1}; jac = []; anyov = []; pres1 = []; pres2 = []
for r in sc:
    a = inc[km[r['id']]]
    f1['layer'].append(a['layers'].split(',')[0].split(';')[0]); f2['layer'].append(L.get(r['primary_layer'], r['primary_layer']))
    f1['type'].append(a['type']); f2['type'].append(T.get(r['type'], r['type']))
    f1['modality'].append(a['modality']); f2['modality'].append(M.get(r['modality'], r['modality']))
    for q in ('Q2', 'Q3', 'Q5'):
        f1[q].append(int(round(2 * float(a[q] or 0)))); f2[q].append(int(round(2 * float(r[q] or 0))))
    s1 = set(a['props'].replace(';', ',').split(',')) - {''}; s2 = {P.get(x.strip(), x.strip()) for x in r['properties'].split(';')} - {''}
    jac.append(len(s1 & s2) / len(s1 | s2) if s1 | s2 else 1); anyov.append(bool(s1 & s2))
    pres1.append([p in s1 for p in P.values()]); pres2.append([p in s2 for p in P.values()])
ex = {k: kap(f1[k], f2[k], 'linear' if k.startswith('Q') else None) for k in f1}
p1, p2 = np.array(pres1), np.array(pres2)
ex['properties'] = dict(mean_jaccard=round(float(np.mean(jac)), 3), any_overlap=round(float(np.mean(anyov)), 3),
                        per_property_kappa={p: round(float(ck(p1[:, i], p2[:, i])), 3) for i, p in enumerate(P.values()) if p1[:, i].any() or p2[:, i].any()})
# coding-method control for the floor-bias test: does abstract-only coding assign properties/layers more often than full-text coding?
ex['property_counts_fulltext_vs_abstract'] = {p: [int(p1[:, i].sum()), int(p2[:, i].sum())] for i, p in enumerate(P.values())}
ex['layer_counts_fulltext_vs_abstract'] = {l: [f1['layer'].count(l), f2['layer'].count(l)] for l in sorted(set(f1['layer']) | set(f2['layer']))}
ex['layer_confusion'] = collections.Counter(f'{a}->{b}' for a, b in zip(f1['layer'], f2['layer']) if a != b).most_common()
out['extraction_qa'] = ex

# 2 systems mapping and failure modes
first = {r['row_id']: r for r in rd(os.path.join(R, 'round12', 'external', 'systems_mapping.tsv'), '\t')}
sec = rd(os.path.join(AG, 'systems', 'second_coder_units.csv'))
a = [first[r['row_id']]['layer'] for r in sec]; b = [r['layer'] for r in sec]
sy = dict(layer=kap(a, b), boundary=kap([first[r['row_id']]['boundary_violation'] for r in sec], [r['boundary_violation'] for r in sec]),
          unassignable=kap([x == 'UNASSIGNABLE' for x in a], [x == 'UNASSIGNABLE' for x in b]),
          second_coder_unassignable=sum(x == 'UNASSIGNABLE' for x in b), second_coder_bv=sum(r['boundary_violation'] == '1' for r in sec),
          confusion=collections.Counter(f'{x}->{y}' for x, y in zip(a, b) if x != y).most_common(12))
hi = [i for i, r in enumerate(sec) if r['confidence'] != 'low']
sy['layer_excluding_second_coder_low_conf'] = kap([a[i] for i in hi], [b[i] for i in hi])
fc = {r['mode_id']: r for r in rd(os.path.join(R, 'round12', 'external', 'failure_coverage.tsv'), '\t')}
sf = rd(os.path.join(AG, 'systems', 'second_coder_failures.csv'))
o1 = [set(fc[r['mode_id']]['PAS_owners'].split(';')) - {''} for r in sf]; o2 = [set(r['PAS_owners'].split(';')) - {''} for r in sf]
cat = lambda s: 'none' if not s else 'one' if len(s) == 1 else 'two+'
sy['failure_modes'] = dict(n=len(sf), primary_owner_agree=round(float(np.mean([(fc[r['mode_id']]['PAS_owners'].split(';')[0] == r['PAS_owners'].split(';')[0]) for r in sf])), 3),
                           mean_jaccard=round(float(np.mean([len(x & y) / len(x | y) if x | y else 1 for x, y in zip(o1, o2)])), 3),
                           owner_count_class=kap([cat(x) for x in o1], [cat(y) for y in o2]),
                           second_coder_none=sum(not y for y in o2), second_coder_two_plus=sum(len(y) > 1 for y in o2))
out['systems'] = sy

# 3 gold set
g1 = {r['record']: r['decision'] for r in rd(os.path.join(R, 'round12', 'search', 'gold', 'gold_decisions.csv'))}
g2 = rd(os.path.join(AG, 'gold', 'second_judge.csv'))
out['gold'] = kap([g1[r['record']] for r in g2], [r['decision'] for r in g2])
out['gold']['first_includes'] = sum(g1[r['record']] == 'include' for r in g2); out['gold']['second_includes'] = sum(r['decision'] == 'include' for r in g2)

# 4 earlier consistency checks, collected
la = json.load(open(os.path.join(R, 'prisma', 'llm_agreement.json'), encoding='utf-8'))
out['earlier_llm_agreement_main_pool'] = {k: la[k] for k in list(la)[:8]}
json.dump(out, open(os.path.join(H, 'agreement_r12.json'), 'w'), indent=1, default=str)
for k, v in out.items():
    print(k, json.dumps(v, default=str)[:900])
