"""IMPROVEMENTS.csv -> IMPROVEMENTS.xlsx (colour by priority, filters). usage: python3 tools/make_sheet.py"""
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
rows = list(csv.reader(open(os.path.join(root, "IMPROVEMENTS.csv"), newline="")))
wb = Workbook(); ws = wb.active; ws.title = "Improvements"
for r in rows:
    ws.append(r)
fills = {"P1": "F8CBAD", "P2": "FFE699", "P3": "DDEBF7"}
for c in ws[1]:
    c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="D9D9D9")
for row in ws.iter_rows(min_row=2):
    row[1].fill = PatternFill("solid", fgColor=fills.get(row[1].value, "FFFFFF"))
    if str(row[5].value).startswith("Fixed"):
        for c in row: c.font = Font(color="808080", strike=True)
for col, w in zip("ABCDEFG", (6, 9, 13, 70, 14, 12, 50)):
    ws.column_dimensions[col].width = w
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
wb.save(os.path.join(root, "IMPROVEMENTS.xlsx")); print("saved IMPROVEMENTS.xlsx", len(rows) - 1, "rows")
