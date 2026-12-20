"""Record the human consensus on the 21 disagreements. Each author had recorded a decision and reason independently
(the blind screening sheets); on a call on 19 Dec 2026 the two authors discussed every disagreement and agreed on it.
As reported by VV on 19 Dec 2026: on rows 1, 2, 5, 7, 10, 11, 15-18, 20 and 21 of the adjudication sheet VV accepted
AN's decision and reason; on the other nine AN accepted VV's. Release v1.3-revision recorded AN's decision on all 21
rows; this version replaces it. Writes Adjudication_21_Disagreements_done.xlsx.
Usage: python record_consensus.py"""
import os
import openpyxl

PAS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = os.path.join(PAS, 'For_Vyas_and_Adhitya')
AN_ROWS = {1, 2, 5, 7, 10, 11, 15, 16, 17, 18, 20, 21}   # sheet row number (1 = first record): VV accepted AN
wb = openpyxl.load_workbook(os.path.join(D, 'Adjudication_21_Disagreements.xlsx'))
ws = wb['Adjudication']
h = [c.value for c in ws[1]]
col = {name: h.index(name) + 1 for name in h}
n, who = 0, {}
for r in range(2, ws.max_row + 1):
    if not ws.cell(r, 1).value:
        continue
    n += 1
    src, other = ('AN', 'VV') if n in AN_ROWS else ('VV', 'AN')
    ws.cell(r, col['Consensus decision'], ws.cell(r, col[f'{src} decision']).value)
    ws.cell(r, col['Consensus reason'], ws.cell(r, col[f'{src} reason']).value)
    ws.cell(r, col['Settled by'], 'Consensus VV+AN')
    ws.cell(r, col['Adjudicator(s)'], 'VV, AN')
    ws.cell(r, col['Date'], '2026-12-19')
    ws.cell(r, col['Rationale'], f"Discussed on a call between the two authors; {other} accepted {src}'s decision and reason")
    who[ws.cell(r, 1).value] = src
assert n == 21, n
wb.save(os.path.join(D, 'Adjudication_21_Disagreements_done.xlsx'))
print('recorded', n, 'consensus decisions:', sum(v == 'AN' for v in who.values()), 'AN,', sum(v == 'VV' for v in who.values()), 'VV')
print(who)
