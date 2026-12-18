"""Agreement statistics for the blind double screening of 200 records by two authors (Section 2.5).

Reads screening_VV.xlsx and screening_AN.xlsx, the automated first pass for the 145 main-pool records
(../original_review/kappa_key.csv) and the 55 below-floor records (../floor_screen/out), and writes human_result.json.
"""
import csv, glob, json, random, sys
from collections import Counter
import openpyxl

import os
HERE = os.path.dirname(os.path.abspath(__file__))
A_PATH = os.path.join(HERE, 'screening_AN.xlsx')
V_PATH = os.path.join(HERE, 'screening_VV.xlsx')
OUT = os.path.join(HERE, 'human_result.json')
KEY = os.path.join(HERE, '..', 'original_review', 'kappa_key.csv')
FLOOR = os.path.join(HERE, '..', 'floor_screen', 'out')
if not os.path.exists(KEY):  # project layout (revision/round12/human_validation) instead of the package layout
    KEY = os.path.join(HERE, '..', '..', 'prisma', 'kappa_key.csv')


def load(path):
    ws = openpyxl.load_workbook(path, data_only=True)['Screening']
    rows = list(ws.iter_rows(values_only=True))
    h = [str(c).strip() for c in rows[0]]
    out = {}
    for r in rows[1:]:
        r = dict(zip(h, r))
        rid = (r['record id'] or '').strip()
        if not rid:
            continue
        dec = (r['decision'] or '').strip().lower()
        out[rid] = dict(decision=dec, reason=(str(r['reason'] or '')).strip().upper(),
                        note=r['note'] or '', title=r['title'], year=r['year'], link=r['link'])
    return out


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labs = set(a) | set(b)
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def ac1(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labs = sorted(set(a) | set(b))
    q = len(labs)
    pi = {l: (a.count(l) + b.count(l)) / (2 * n) for l in labs}
    pe = sum(p * (1 - p) for p in pi.values()) / (q - 1)
    return (po - pe) / (1 - pe)


def boot(a, b, f, B=10000, seed=2026):
    rng = random.Random(seed)
    n = len(a)
    vals = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        aa, bb = [a[i] for i in idx], [b[i] for i in idx]
        if len(set(aa) | set(bb)) < 2:
            continue
        vals.append(f(aa, bb))
    vals.sort()
    return [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]]


def stats(a, b, la, lb):
    n = len(a)
    agree = sum(x == y for x, y in zip(a, b))
    cm = Counter(zip(a, b))
    k = kappa(a, b)
    return dict(n=n, raters=[la, lb], agreement=agree / n, n_agree=agree, n_disagree=n - agree,
                kappa=k, kappa_ci95=boot(a, b, kappa), ac1=ac1(a, b), pabak=2 * agree / n - 1,
                includes={la: a.count('include'), lb: b.count('include')},
                confusion={f'{la}={x}|{lb}={y}': cm[(x, y)] for x in ('include', 'exclude') for y in ('include', 'exclude')})


A, V = load(A_PATH), load(V_PATH)
problems = []
if set(A) != set(V):
    problems.append(f'record sets differ: only A {sorted(set(A)-set(V))}, only V {sorted(set(V)-set(A))}')
for nm, d in (('Adhitya', A), ('Vyas', V)):
    bad = [k for k, v in d.items() if v['decision'] not in ('include', 'exclude')]
    if bad:
        problems.append(f'{nm}: missing/invalid decision for {bad}')
if problems:
    print('\n'.join(problems)); sys.exit(1)

ids = sorted(A)
# automated first pass
auto = {r['record']: r['first_pass'] for r in csv.DictReader(open(KEY))}
for f in sorted(glob.glob(os.path.join(FLOOR, 'batch_*.csv'))):
    for r in csv.DictReader(open(f)):
        auto.setdefault(r['record'], r['decision'].strip().lower())
missing_auto = [i for i in ids if i not in auto]

# human consensus (round 13): the decision both authors gave, or for the 21 disagreements the consensus they reached
# together without the first pass (adjudication.xlsx, made by round13/adjudication/make_adjudication_sheet.py)
CONS = {}
ADJ = os.path.join(HERE, 'adjudication.xlsx')
if os.path.exists(ADJ):
    ws = openpyxl.load_workbook(ADJ, data_only=True)['Adjudication']
    rows = list(ws.iter_rows(values_only=True)); h = list(rows[0])
    adj = {r[0]: dict(zip(h, r)) for r in rows[1:] if r[0]}
    dis_ids = {i for i in ids if A[i]['decision'] != V[i]['decision']}
    assert set(adj) == dis_ids, 'adjudication sheet does not cover exactly the disagreements'
    assert all((adj[i]['Consensus decision'] or '') in ('include', 'exclude') for i in adj), 'consensus decision missing'
    CONS = {i: (adj[i]['Consensus decision'] if i in dis_ids else V[i]['decision']) for i in ids}

res = {}
for subset, sel in (('all', ids), ('main_pool', [i for i in ids if i.startswith('R')]),
                    ('below_floor', [i for i in ids if i.startswith('F')])):
    a = [A[i]['decision'] for i in sel]
    v = [V[i]['decision'] for i in sel]
    block = {'human_vs_human': stats(v, a, 'Vyas', 'Adhitya')}
    sel_auto = [i for i in sel if i in auto]
    if sel_auto:
        m = [auto[i] for i in sel_auto]
        block['Vyas_vs_auto'] = stats([V[i]['decision'] for i in sel_auto], m, 'Vyas', 'auto')
        block['Adhitya_vs_auto'] = stats([A[i]['decision'] for i in sel_auto], m, 'Adhitya', 'auto')
        if CONS:
            block['consensus_vs_auto'] = stats([CONS[i] for i in sel_auto], m, 'consensus', 'auto')
    res[subset] = block

# exclusion reason agreement where both excluded
both_ex = [i for i in ids if A[i]['decision'] == V[i]['decision'] == 'exclude']
res['reason_agreement_both_excluded'] = dict(
    n=len(both_ex), same_reason=sum(A[i]['reason'] == V[i]['reason'] for i in both_ex))
res['disagreements'] = [dict(id=i, title=A[i]['title'], Vyas=V[i]['decision'], Vyas_reason=V[i]['reason'],
                             Adhitya=A[i]['decision'], Adhitya_reason=A[i]['reason'], auto=auto.get(i), consensus=CONS.get(i))
                        for i in ids if A[i]['decision'] != V[i]['decision']]
res['missing_auto'] = missing_auto
res['consensus'] = CONS
json.dump(res, open(OUT, 'w'), indent=1)

for subset in ('all', 'main_pool', 'below_floor'):
    for k, s in res[subset].items():
        print(f"{subset:12s} {k:16s} n={s['n']:3d} agree={s['agreement']:.3f} ({s['n_agree']}) "
              f"kappa={s['kappa']:.3f} [{s['kappa_ci95'][0]:.2f}, {s['kappa_ci95'][1]:.2f}] "
              f"AC1={s['ac1']:.3f} PABAK={s['pabak']:.3f} inc={s['includes']} cm={s['confusion']}")
print('reasons:', res['reason_agreement_both_excluded'], 'missing auto:', missing_auto)
print('disagreement auto split:', Counter((d['Vyas'], d['Adhitya'], d['auto']) for d in res['disagreements']))
