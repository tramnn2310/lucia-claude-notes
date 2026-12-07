"""Add a 'Needs decision' filter to the SW-634 workbook (step 5 follow-up, 2026-12-07).

Usage: python filters.py <workbook.xlsx>

A row needs a decision if it has a flag, a problem, or a proposed decision other than
plain "Keep". On Branches, merged branches ("Delete (merged)") are one grouped decision,
so their rows are hidden too. Rows are only filtered, never deleted.
Also re-adds the answer dropdowns, which openpyxl drops when the file was saved by
ONLYOFFICE (stored as an x14 extension).
"""
import sys
from copy import copy

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

# Renamed by Tram on 2026-12-07 (was "Must keep working").
USE_SHEET = "Files must still work after fix"
TABS = ["Code", "Scripts", "Notebooks", "Configs", "Docs and root", "Branches", "Bucket"]
ANSWERS = '"Agree,Change,Keep instead,Remove instead"'
DROPDOWNS = {  # sheet: (column header, list)
    **{t: ("Owner answer", ANSWERS) for t in TABS},
    USE_SHEET: ("Do you still use this?", '"Yes, weekly,Yes, rarely,No"'),
    "Proposed layout": ("Your choice", ANSWERS),
}
COL = "Needs decision"


def needs_decision(sheet, row, h):
    get = lambda name: row[h[name]].value if name in h else None
    decision = (get("Proposed decision") or "").strip()
    if sheet == "Branches" and decision == "Delete (merged)":
        return False
    # "Keep ..." needs no answer; "(see <USE_SHEET>)" is asked on that tab instead (old name kept for old files).
    asks = (decision and not decision.startswith("Keep")
            and f"see {USE_SHEET}" not in decision and "see Must keep working" not in decision)
    return bool(get("Flags") or get("Problem") or asks)


def main(path):
    wb = openpyxl.load_workbook(path)
    for name in TABS:
        ws = wb[name]
        header = [c.value for c in ws[1]]
        if COL in header:
            col = header.index(COL) + 1
        else:
            col = ws.max_column + 1
            src = ws.cell(1, col - 1)
            new = ws.cell(1, col, COL)
            new.font, new.fill, new.border, new.alignment = (
                copy(src.font), copy(src.fill), copy(src.border), copy(src.alignment))
            ws.column_dimensions[get_column_letter(col)].width = 15
        h = {v: i for i, v in enumerate(header) if v}
        shown = hidden = 0
        for r in range(2, ws.max_row + 1):
            row = ws[r]
            if not row[0].value:
                continue
            yes = needs_decision(name, row, h)
            ws.cell(r, col, "yes" if yes else "no")
            ws.row_dimensions[r].hidden = not yes
            shown += yes
            hidden += not yes
        last = get_column_letter(col)
        ws.auto_filter.ref = f"A1:{last}{ws.max_row}"
        ws.auto_filter.filterColumn = []
        ws.auto_filter.add_filter_column(col - 1, ["yes"])
        print(f"{name}: {shown} shown, {hidden} hidden")

    for name, (header_name, formula) in DROPDOWNS.items():
        ws = wb[name]
        header = [c.value for c in ws[1]]
        letter = get_column_letter(header.index(header_name) + 1)
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        dv.add(f"{letter}2:{letter}{ws.max_row}")
        ws.data_validations.dataValidation = []
        ws.add_data_validation(dv)

    rm = wb["Read me"]
    rm["A9"], rm["B9"] = "Filters", (
        "Code, Scripts, Notebooks, Configs, Docs and root, Branches and Bucket show only rows "
        "that need a decision ('Needs decision' = yes): a flag, a problem, or a proposed "
        "decision other than Keep. Merged branches are one grouped decision (Problems, P8); "
        f"unflagged personal notebooks are asked on '{USE_SHEET}'. "
        "Clear the filter on 'Needs decision' to see every row.")
    for c in ("A", "B"):
        src, dst = rm[f"{c}8"], rm[f"{c}9"]
        dst.font, dst.fill, dst.border, dst.alignment = (
            copy(src.font), copy(src.fill), copy(src.border), copy(src.alignment))
    rm.row_dimensions[9].height = 60
    wb.save(path)


if __name__ == "__main__":
    main(sys.argv[1])
