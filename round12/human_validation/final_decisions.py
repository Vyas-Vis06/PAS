"""Final decisions on the 200-record double-screening sample (Section 2.5).

1. The 21 records on which VV and AN disagree: the decision shared by two of the three raters (VV, AN, automated first
   pass) stands. Written into the FINAL columns of disagreements.xlsx.
2. Records on which both authors agree against the first pass (main pool only; below-floor records are not in the
   evidence base): both-exclude records are checked against the citation route and the full-text decision; both-include
   records were assessed at full text (round12/gap2/gap2_fulltext.py, reading in gap2/gap2_decisions.tsv).
3. The eligible share among the first pass's sampled exclusions, projected to the unsampled exclusions of the main pool
   (Wilson 95% interval).
Writes final_decisions.json, which humanval_text.py reads.  Usage: python -I final_decisions.py"""
import csv, json, math, os
import openpyxl

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, '..', '..', 'prisma')
res = json.load(open(os.path.join(H, 'human_result.json'), encoding='utf-8'))


def load(name):
    ws = openpyxl.load_workbook(os.path.join(H, name), data_only=True)['Screening']
    rows = list(ws.iter_rows(values_only=True)); h = [str(c).strip() for c in rows[0]]
    return {str(r[1]).strip(): dict(zip(h, r)) for r in rows[1:] if r[1]}


V, A = load('screening_VV.xlsx'), load('screening_AN.xlsx')
auto = {r['record']: r['first_pass'] for r in csv.DictReader(open(os.path.join(P, 'kappa_key.csv')))}
included = {r['sid'] for r in csv.DictReader(open(os.path.join(P, 'included.csv'), encoding='utf-8'))}

# 1. majority of three on the disagreements
wb = openpyxl.load_workbook(os.path.join(H, 'disagreements.xlsx')); ws = wb.active
hdr = [c.value for c in ws[1]]
NEW = 'FINAL decision (2 of 3: VV, AN, first pass)'   # rerun-safe: the first run renames the header
FIN = hdr.index(NEW if NEW in hdr else 'FINAL decision (agree together)')
ws.cell(1, FIN + 1, NEW)
dis = []
for row in ws.iter_rows(min_row=2):
    rid = row[0].value
    if not rid:
        continue
    d = next(x for x in res['disagreements'] if x['id'] == rid)
    votes = [d['Vyas'], d['Adhitya'], d['auto']]
    final = max(set(votes), key=votes.count)
    side = 'VV' if d['Vyas'] == final else 'AN'
    reason = (d['Vyas_reason'] if side == 'VV' else d['Adhitya_reason']) or ''
    row[FIN].value = final
    row[hdr.index('FINAL reason')].value = reason
    row[hdr.index('Why (one line)')].value = (f'majority of three: first pass ({d["auto"]}) agrees with {side}; '
                                              + ('record is in the evidence base' if rid in included else 'not in the evidence base'))
    dis.append(dict(id=rid, final=final, auto=d['auto'], in_review=rid in included))
wb.save(os.path.join(H, 'disagreements.xlsx'))
assert all(x['final'] == x['auto'] for x in dis), 'a majority overturned the first pass: text must change'

# 2. both authors against the first pass (main pool)
main = [i for i in auto if i in V]
both_exc = [i for i in main if V[i]['decision'] == A[i]['decision'] == 'exclude' and auto[i] == 'include']
both_inc = [i for i in main if V[i]['decision'] == A[i]['decision'] == 'include' and auto[i] == 'exclude']
abs_note = {l.split()[0]: l for l in open(os.path.join(P, 'abstract_screen.txt'), encoding='utf-8') if l[:1] == 'R'}
gap2 = {r['sid']: r for r in csv.DictReader(open(os.path.join(H, '..', 'gap2', 'gap2_decisions.tsv'), encoding='utf-8'), delimiter='\t')}
assert set(gap2) == set(both_inc), (sorted(gap2), sorted(both_inc))
exc_rows = [dict(id=i, title=V[i]['title'], first_pass_note=abs_note.get(i, '').strip(), in_review=i in included) for i in both_exc]
eligible = sorted(i for i, r in gap2.items() if r['decision'] == 'INC')

# 3. projection: eligible among the sampled first-pass exclusions -> unsampled exclusions of the main pool
c = json.load(open(os.path.join(P, 'counts.json'), encoding='utf-8'))
pool, pool_inc = c['ident']['to_screening'], c['db_abstract_included']
s_exc = sum(auto[i] == 'exclude' for i in main)
unsampled_exc = (pool - pool_inc) - s_exc
k, n, z = len(eligible), s_exc, 1.959964
cen = (k / n + z * z / (2 * n)) / (1 + z * z / n)
half = z * math.sqrt(k / n * (1 - k / n) / n + z * z / (4 * n * n)) / (1 + z * z / n)
proj = dict(eligible=k, sampled_exclusions=n, rate=k / n, wilson=[cen - half, cen + half], unsampled_exclusions=unsampled_exc,
            expected=round(k / n * unsampled_exc), range=[round((cen - half) * unsampled_exc), round((cen + half) * unsampled_exc)])
out = dict(disagreements=dis, both_exclude=exc_rows, both_include=[gap2[i] for i in sorted(gap2)], eligible=eligible, projection=proj,
           pool=pool, pool_included=pool_inc)
json.dump(out, open(os.path.join(H, 'final_decisions.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(f'{len(dis)} disagreements, all kept at first pass; {sum(x["in_review"] for x in dis)} in review')
print('both exclude vs first pass:', [(r['id'], r['first_pass_note'][-40:]) for r in exc_rows])
print('both include vs first pass:', {i: gap2[i]['decision'] for i in sorted(gap2)})
print('projection:', proj)
