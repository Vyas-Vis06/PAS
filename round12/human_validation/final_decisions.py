"""Final decisions on the 200-record double-screening sample (Section sec:humanval), round 13.

1. The 21 records on which VV and AN disagree are settled by human consensus between the two authors, reached without
   the automated first pass (adjudication.xlsx; editor point 1). The first pass is no longer a vote. Written into the
   FINAL columns of disagreements.xlsx.
2. Main pool: every record whose human final decision (agreed, or consensus) differs from the first pass.
   - human include, first pass exclude: assessed at full text (round12/gap2 for the 7 agreed records,
     round13/adjudication/gap3 for the 5 settled by consensus); eligible ones enter the evidence base.
   - human exclude, first pass include: kept only where the human decision could not see the deciding evidence:
     the 500-citation route of IC4 (citation counts were hidden from the authors) or a production property measured
     in the full text, where IC4 is decided.
3. Below the floor: the human final decision replaces the automated pass for the 55 sampled records
   (round12/floor_screen/out, a title-abstract tabulation only; floor_overrides.tsv holds the coding of new includes).
4. The eligible share among the first pass's sampled exclusions, projected to the unsampled exclusions of the main pool
   (Wilson 95% interval).
Writes final_decisions.json (humanval_text.py, prisma/synthesize.py and round12/floor_bias read it).
Usage: python -I human_agreement.py && python -I final_decisions.py"""
import csv, glob, json, math, os
import openpyxl

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, '..', '..', 'prisma')
G2 = os.path.join(H, '..', 'gap2', 'gap2_decisions.tsv')
G3 = os.path.join(H, '..', '..', 'round13', 'adjudication', 'gap3_decisions.tsv')
res = json.load(open(os.path.join(H, 'human_result.json'), encoding='utf-8'))
CONS = res['consensus']
assert len(CONS) == 200, 'run human_agreement.py with adjudication.xlsx first'


def load(name):
    ws = openpyxl.load_workbook(os.path.join(H, name), data_only=True)['Screening']
    rows = list(ws.iter_rows(values_only=True)); h = [str(c).strip() for c in rows[0]]
    return {str(r[1]).strip(): dict(zip(h, r)) for r in rows[1:] if r[1]}


def tsv(path):
    return {r['sid']: r for r in csv.DictReader(open(path, encoding='utf-8'), delimiter='\t')}


V, A = load('screening_VV.xlsx'), load('screening_AN.xlsx')
auto = {r['record']: r['first_pass'] for r in csv.DictReader(open(os.path.join(P, 'kappa_key.csv')))}
for f in sorted(glob.glob(os.path.join(H, '..', 'floor_screen', 'out', 'batch_*.csv'))):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        auto.setdefault(r['record'], r['decision'].strip().lower())
included = {r['sid']: r for r in csv.DictReader(open(os.path.join(P, 'included.csv'), encoding='utf-8'))}
ftd = {r['key']: r for r in csv.DictReader(open(os.path.join(P, 'fulltext_decisions.tsv'), encoding='utf-8'), delimiter='\t')}
abs_note = {l.split()[0]: l.strip() for l in open(os.path.join(P, 'abstract_screen.txt'), encoding='utf-8') if l[:1] == 'R'}

# 1. human consensus on the disagreements
adj = {r[0]: r for r in list(openpyxl.load_workbook(os.path.join(H, 'adjudication.xlsx'), data_only=True)['Adjudication']
                            .iter_rows(values_only=True))[1:] if r[0]}
wb = openpyxl.load_workbook(os.path.join(H, 'disagreements.xlsx')); ws = wb.active
hdr = [c.value for c in ws[1]]
FIN = next(i for i, x in enumerate(hdr) if str(x).startswith('FINAL decision'))
WHY = hdr.index('How settled' if 'How settled' in hdr else 'Why (one line)')   # rerun-safe: the first run renames it
ws.cell(1, FIN + 1, 'FINAL decision (human consensus of VV and AN, without the first pass)')
ws.cell(1, WHY + 1, 'How settled')
dis = []
for row in ws.iter_rows(min_row=2):
    rid = row[0].value
    if not rid:
        continue
    a = adj[rid]  # columns as written by make_adjudication_sheet.py
    row[FIN].value = CONS[rid]
    row[hdr.index('FINAL reason')].value = a[12]
    row[WHY].value = f'{a[13]} ({a[14]}, {a[15]}): {a[16]}'
    dis.append(dict(id=rid, final=CONS[rid], auto=auto[rid], in_review=rid in included, settled_by=a[13]))
wb.save(os.path.join(H, 'disagreements.xlsx'))

# 2. main pool: human final against the first pass
main = sorted(i for i in CONS if i.startswith('R'))
g2, g3 = tsv(G2), tsv(G3)
h_inc = [i for i in main if CONS[i] == 'include' and auto[i] == 'exclude']
h_exc = [i for i in main if CONS[i] == 'exclude' and auto[i] == 'include']
assert set(h_inc) == set(g2) | set(g3), (sorted(h_inc), sorted(g2), sorted(g3))
inc_rows = [dict(g3.get(i) or g2[i], route='agreed' if V[i]['decision'] == A[i]['decision'] else 'consensus') for i in sorted(h_inc)]
exc_rows = []
for i in h_exc:
    cit = '500 citations' in abs_note.get(i, '')
    key = included[i]['key'] if i in included else None
    ft = ftd.get(key, {})
    keep = cit or ft.get('decision') == 'INC'
    exc_rows.append(dict(id=i, title=V[i]['title'], route='agreed' if V[i]['decision'] == A[i]['decision'] else 'consensus',
                         first_pass_note=abs_note.get(i, ''), in_review=i in included, key=key,
                         kept_because='citation route' if cit else ('full text: ' + ft.get('reason', '')) if keep else None))
assert all(r['kept_because'] for r in exc_rows), 'a human exclusion removes a study: text and counts must change'
eligible = sorted(r['sid'] for r in inc_rows if r['decision'] == 'INC')

# 3. below the floor: human final replaces the automated pass for the sampled records
floor = [dict(id=i, auto=auto[i], final=CONS[i], route='agreed' if V[i]['decision'] == A[i]['decision'] else 'consensus')
         for i in sorted(CONS) if i.startswith('F') and CONS[i] != auto[i]]

# 4. projection: eligible among the sampled first-pass exclusions -> unsampled exclusions of the main pool
c = json.load(open(os.path.join(P, 'counts.json'), encoding='utf-8'))
pool, pool_inc = c['ident']['to_screening'], c['db_abstract_included']
s_exc = sum(auto[i] == 'exclude' for i in main)
unsampled_exc = (pool - pool_inc) - s_exc
k, n, z = len(eligible), s_exc, 1.959964
cen = (k / n + z * z / (2 * n)) / (1 + z * z / n)
half = z * math.sqrt(k / n * (1 - k / n) / n + z * z / (4 * n * n)) / (1 + z * z / n)
proj = dict(eligible=k, sampled_exclusions=n, rate=k / n, wilson=[cen - half, cen + half], unsampled_exclusions=unsampled_exc,
            expected=round(k / n * unsampled_exc), range=[round((cen - half) * unsampled_exc), round((cen + half) * unsampled_exc)])
out = dict(disagreements=dis, human_exclude=exc_rows, human_include=inc_rows, eligible=eligible, floor_changes=floor,
           projection=proj, pool=pool, pool_included=pool_inc)
json.dump(out, open(os.path.join(H, 'final_decisions.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(f'{len(dis)} disagreements settled by consensus; final differs from first pass on {sum(x["final"] != x["auto"] for x in dis)}')
print('main pool, human exclude vs first pass include:', [(r['id'], r['route'], r['kept_because'][:40]) for r in exc_rows])
print('main pool, human include vs first pass exclude:', [(r['sid'], r['route'], r['decision']) for r in inc_rows])
print('eligible added:', eligible)
print('below floor changes:', [(r['id'], r['auto'], '->', r['final']) for r in floor])
print('projection:', proj)
