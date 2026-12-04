"""Excel sheets for the two checks only the authors can do:
kappa_sample.xlsx  - second-reviewer screening of the 145-record sample (drop-down decision and reason code)
fulltext_check.xlsx - author check of the 19 full-text decisions made outside the automatic rule
kappa.py reads kappa_sample.xlsx when it exists."""
import csv, json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.abspath(__file__))
CRIT = [("IC1-IC5", "include: meets all inclusion criteria"),
        ("EC1", "contribution specific to an application domain outside the general-purpose domains"),
        ("EC2", "embodied, robotic, game or video agent; contribution in perception or control"),
        ("EC3", "secondary study: survey, review, SoK, position or vision paper"),
        ("EC4", "not about agent systems or their components"),
        ("EC5", "capability only: no production property targeted or measured, and fewer than 500 citations"),
        ("EC6", "duplicate or superseded version")]


def sheet_header(ws, cols, widths):
    ws.append(cols)
    for c, w in zip("ABCDEFGHIJ", widths):
        ws.column_dimensions[c].width = w
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"


# ---- second-reviewer sample
wb = Workbook()
ws = wb.active; ws.title = "screening"
sheet_header(ws, ["record", "title", "year", "abstract", "decision (include/exclude)", "reason code", "reviewer"], [8, 45, 6, 90, 14, 12, 12])
rows = list(csv.DictReader(open(os.path.join(HERE, "kappa_sample.csv"), encoding="utf-8")))
for r in rows:
    ws.append([r["record"], r["title"], r["year"], r["abstract"], "", "", ""])
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
dv = DataValidation(type="list", formula1='"include,exclude"', allow_blank=True); ws.add_data_validation(dv)
dv.add(f"E2:E{len(rows) + 1}")
dv2 = DataValidation(type="list", formula1='"' + ",".join(c for c, _ in CRIT) + '"', allow_blank=True); ws.add_data_validation(dv2)
dv2.add(f"F2:F{len(rows) + 1}")
cr = wb.create_sheet("criteria")
sheet_header(cr, ["code", "meaning"], [10, 100])
for c in CRIT:
    cr.append(list(c))
cr.append([])
cr.append(["", "Screen on title and abstract only, without looking at kappa_key.csv. Then save and run: python prisma/kappa.py"])
wb.save(os.path.join(HERE, "kappa_sample.xlsx"))

# ---- the 19 full-text decisions made outside the automatic rule
inc = {i["key"]: i for i in json.load(open(os.path.join(HERE, "included_full.json"), encoding="utf-8"))}
wb = Workbook(); ws = wb.active; ws.title = "fulltext decisions"
sheet_header(ws, ["key", "study", "paper link", "decision", "justification recorded", "author agrees (yes/no)", "comment"],
             [24, 40, 34, 9, 70, 14, 40])
n = 0
for r in csv.DictReader(open(os.path.join(HERE, "fulltext_manual.tsv"), encoding="utf-8"), delimiter="\t"):
    i = inc.get(r["key"], {})
    link = f"https://arxiv.org/abs/{i['arxiv']}" if i.get("arxiv") else ""
    ws.append([r["key"], i.get("short", ""), link, r["decision"], r["note"], "", ""])
    n += 1
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"F2:F{n + 1}")
wb.save(os.path.join(HERE, "fulltext_check.xlsx"))
print(len(rows), "sample records;", n, "full-text decisions")
