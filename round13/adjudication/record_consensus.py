"""Record the human consensus on the 21 disagreements as stated by VV in chat on 18 Dec 2026:
"I, Vyas, agree with all of Adhitya's decisions for the 21 disagreements". So the consensus decision and reason of
every row are AN's own decision and reason. Writes Adjudication_21_Disagreements_done.xlsx next to the blank sheet.
Usage: python record_consensus.py"""
import os
import openpyxl

PAS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = os.path.join(PAS, 'For_Vyas_and_Adhitya')
wb = openpyxl.load_workbook(os.path.join(D, 'Adjudication_21_Disagreements.xlsx'))
ws = wb['Adjudication']
h = [c.value for c in ws[1]]
col = {name: h.index(name) + 1 for name in h}
n = 0
for r in range(2, ws.max_row + 1):
    if not ws.cell(r, 1).value:
        continue
    ws.cell(r, col['Consensus decision'], ws.cell(r, col['AN decision']).value)
    ws.cell(r, col['Consensus reason'], ws.cell(r, col['AN reason']).value)
    ws.cell(r, col['Settled by'], 'Consensus VV+AN')
    ws.cell(r, col['Adjudicator(s)'], 'VV, AN')
    ws.cell(r, col['Date'], '2026-12-18')
    ws.cell(r, col['Rationale'], "VV reviewed the record and accepted AN's decision and reason")
    n += 1
assert n == 21, n
wb.save(os.path.join(D, 'Adjudication_21_Disagreements_done.xlsx'))
print('recorded', n, 'consensus decisions (AN decision on every row)')
