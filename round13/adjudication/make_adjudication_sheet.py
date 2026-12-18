"""Blind human adjudication sheet for the records on which VV and AN disagreed (editor point 1, round 13).

Reads only the two authors' own blind screening sheets (decision, reason, note) and the coder sheet for
title/year/abstract/link and the Criteria text. The automated first-pass decision is never read, so it cannot
leak into the sheet. Output: PAS/For_Vyas_and_Adhitya/Adjudication_21_Disagreements.xlsx
Usage: python make_adjudication_sheet.py"""
import os

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.path.dirname(os.path.dirname(HERE))
PAS = os.path.dirname(REV)
HV = os.path.join(REV, 'round12', 'human_validation')
CODER = os.path.join(PAS, 'For_Vyas_and_Adhitya', 'Coder_Vyas.xlsx')  # blank blind sheet: abstracts + Criteria
OUT = os.path.join(PAS, 'For_Vyas_and_Adhitya', 'Adjudication_21_Disagreements.xlsx')
LEAK = ('first pass', 'first-pass', 'first_pass', 'kappa_key', 'majority of three', 'automated decision', 'final decision')  # abstracts mention LLMs, so only pipeline phrases


def sheet_rows(path):
    ws = openpyxl.load_workbook(path, read_only=True)['Screening']
    rows = list(ws.iter_rows(values_only=True))
    h = [str(c).strip().lower() for c in rows[0]]
    return {r[h.index('record id')]: dict(zip(h, r)) for r in rows[1:] if r[h.index('record id')]}


def norm(d):
    return (d or '').strip().lower()


def main():
    an, vv, coder = sheet_rows(os.path.join(HV, 'screening_AN.xlsx')), sheet_rows(os.path.join(HV, 'screening_VV.xlsx')), sheet_rows(CODER)
    assert set(an) == set(vv) == set(coder) and len(an) == 200, (len(an), len(vv), len(coder))
    ids = sorted(k for k in an if norm(an[k]['decision']) != norm(vv[k]['decision']))
    assert len(ids) == 21, len(ids)

    wb = openpyxl.Workbook()
    ins = wb.active
    ins.title = 'Instructions'
    text = [
        'ADJUDICATION OF THE 21 SCREENING DISAGREEMENTS (round 13, editor point 1)',
        '',
        'VV and AN screened the same 200 records blind and disagreed on the 21 records in the Adjudication sheet.',
        'The editor asked that these be settled by people only: by consensus between the two screeners, or by an independent human adjudicator.',
        '',
        'How to do it',
        '1. Read each record (title, year, abstract; the link opens the record) against the Criteria sheet, the same protocol used for screening.',
        '2. Both decisions and reasons are shown. Discuss each record and agree on one decision. Fill the yellow columns.',
        '3. If you cannot agree on a record, a third author who did not screen (for example the last author) decides it alone. Write his or her name in "Adjudicator(s)".',
        '4. Citation counts are not given, as in the original screening: judge IC4 on the production-property route only.',
        '',
        'Keep it blind',
        '- Do not open disagreements.xlsx, final_decisions.json, kappa_key.csv, the round12/human_validation folder, the public repository',
        '  or the human-validation section of the manuscript while adjudicating. They contain the automated first-pass decision, which must not influence this step.',
        '- Do not use an AI tool to decide.',
        '',
        'Columns to fill (yellow)',
        'Consensus decision: include or exclude.',
        'Consensus reason: IC if included, otherwise the single most relevant EC code.',
        'Settled by: "Consensus VV+AN" or "Third adjudicator".',
        'Adjudicator(s): initials of who made the final call. Date: date of the decision.',
        'Rationale: one line on why, in your own words.',
        '',
        'When done, save the file as Adjudication_21_Disagreements_done.xlsx and send it back. Every row must be filled.',
    ]
    for i, t in enumerate(text, 1):
        ins.cell(i, 1, t).font = Font(bold=(i in (1, 6, 12, 17)))
    ins.column_dimensions['A'].width = 140

    ws = wb.create_sheet('Adjudication')
    head = ['record id', 'title', 'year', 'link', 'abstract',
            'AN decision', 'AN reason', 'AN note', 'VV decision', 'VV reason', 'VV note',
            'Consensus decision', 'Consensus reason', 'Settled by', 'Adjudicator(s)', 'Date', 'Rationale']
    ws.append(head)
    for k in ids:
        c = coder[k]
        ws.append([k, c['title'], c['year'], c['link'], ' '.join(str(c['abstract'] or '').split()),
                   norm(an[k]['decision']), an[k]['reason'], an[k]['note'],
                   norm(vv[k]['decision']), vv[k]['reason'], vv[k]['note'], None, None, None, None, None, None])
    widths = [9, 34, 6, 28, 80, 10, 8, 30, 10, 8, 30, 12, 11, 17, 13, 11, 40]
    fill = PatternFill('solid', fgColor='FFF2CC')
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w
        ws.cell(1, j).font = Font(bold=True)
        for i in range(1, len(ids) + 2):
            ws.cell(i, j).alignment = Alignment(wrap_text=True, vertical='top')
            if j >= 12:
                ws.cell(i, j).fill = fill
    ws.freeze_panes = 'C2'
    n = len(ids) + 1
    for col, opts in (('L', 'include,exclude'), ('M', 'IC,EC1,EC2,EC3,EC4,EC5,EC6'), ('N', 'Consensus VV+AN,Third adjudicator')):
        dv = DataValidation(type='list', formula1=f'"{opts}"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f'{col}2:{col}{n}')

    cr = wb.create_sheet('Criteria')
    for r in openpyxl.load_workbook(CODER, read_only=True)['Criteria'].iter_rows(values_only=True):
        cr.append(list(r))
    cr.column_dimensions['A'].width = 140
    for row in cr.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(OUT)

    # self-check: nothing from the automated pipeline in any cell, and the 21 really are disagreements
    chk = openpyxl.load_workbook(OUT)
    a = list(chk['Adjudication'].iter_rows(values_only=True))
    assert len(a) == 22 and all(r[5] != r[8] and r[5] in ('include', 'exclude') and r[8] in ('include', 'exclude') for r in a[1:])
    leaks = [(s.title, str(v)[:60]) for s in chk if s.title != 'Instructions'
             for row in s.iter_rows(values_only=True) for v in row if v and any(w in str(v).lower() for w in LEAK)]
    assert not leaks, leaks
    print(f'wrote {OUT}: {len(ids)} records, no first-pass decision present')


if __name__ == '__main__':
    main()
