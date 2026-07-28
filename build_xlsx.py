# -*- coding: utf-8 -*-
import csv
import sys
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from categories import CATEGORY_GROUPS, DROPDOWN_LABELS
from rules import classify_row

FONT_NAME = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(name=FONT_NAME, bold=True, color="FFFFFF", size=10)
UNSURE_FILL = PatternFill("solid", fgColor="FFF2CC")
INTERNAL_FILL = PatternFill("solid", fgColor="D9D9D9")
GROUP_FILL = {
    "BEVÉTELEK": "D9EAD3",
    "MEGTAKARÍTÁSOK": "CFE2F3",
    "HITELEK": "F4CCCC",
    "REZSISZÁMLÁK": "FCE5CD",
    "BIZTOSÍTÁSI DÍJAK/ADÓK": "EAD1DC",
    "ÉLELMISZER + NAPI KIADÁSOK": "FFF2CC",
    "EGYÉB KIADÁSOK": "D9D2E9",
    "UTAZÁS": "C9DAF8",
    "GYEREKEK": "D0E0E3",
    "SZÓRAKOZÁS": "F9CB9C",
}
THIN = Side(style="thin", color="BBBBBB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def read_transactions(csv_path):
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = [r for r in reader if r.get("könyvelés dátuma")]
    return rows


def build_workbook(csv_path, out_path):
    rows = read_transactions(csv_path)

    wb = Workbook()

    # ---------------- Sheet 1: Tranzakciók ----------------
    ws = wb.active
    ws.title = "Tranzakciók"
    headers = ["Dátum", "Kártyatulajdonos", "Partner / Leírás", "Közlemény", "Összeg (HUF)",
               "Kategória", "Megjegyzés / ellenőrizendő"]
    ws.append(headers)
    for col, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"

    r = 2
    n_auto = 0
    n_manual = 0
    n_internal = 0
    for row in rows:
        label, note = classify_row(row)
        date = row.get("könyvelés dátuma", "")
        acct = row.get("könyvelési számla elnevezése", "")
        partner = row.get("partner elnevezése", "")
        comment = row.get("közlemény", "")
        try:
            amount = float(str(row.get("összeg") or "0").replace(",", "."))
        except ValueError:
            amount = row.get("összeg")

        ws.cell(row=r, column=1, value=date)
        ws.cell(row=r, column=2, value=acct)
        ws.cell(row=r, column=3, value=partner)
        ws.cell(row=r, column=4, value=comment)
        cell_amount = ws.cell(row=r, column=5, value=amount)
        cell_amount.number_format = "#,##0"
        cell_cat = ws.cell(row=r, column=6, value=label if label != "(BELSŐ TÉTEL)" else "(belső tétel - kihagyva)")
        ws.cell(row=r, column=7, value=note)

        if label == "(BELSŐ TÉTEL)":
            n_internal += 1
            for col in range(1, 8):
                ws.cell(row=r, column=col).fill = INTERNAL_FILL
        elif label and not note:
            n_auto += 1
        elif label and note:
            n_auto += 1
            cell_cat.fill = UNSURE_FILL
            ws.cell(row=r, column=7).fill = UNSURE_FILL
        else:
            n_manual += 1
            cell_cat.fill = UNSURE_FILL
            ws.cell(row=r, column=7).fill = UNSURE_FILL

        for col in range(1, 8):
            ws.cell(row=r, column=col).font = Font(name=FONT_NAME, size=10)
            ws.cell(row=r, column=col).border = BORDER
        r += 1

    last_row = r - 1

    widths = [12, 16, 34, 40, 13, 46, 46]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # ---------------- Sheet 2: Kategóriák (dropdown forrás, rejtett) ----------------
    ws_cat = wb.create_sheet("Kategóriák")
    ws_cat.append(["Csoport | Kategória"])
    for label in DROPDOWN_LABELS:
        ws_cat.append([label])
    ws_cat.append(["(BELSŐ TÉTEL) | (belső tétel - kihagyva)"])
    ws_cat.sheet_state = "hidden"

    n_labels = len(DROPDOWN_LABELS) + 1
    dv = DataValidation(
        type="list",
        formula1=f"='Kategóriák'!$A$2:$A${n_labels + 1}",
        allow_blank=True,
        showDropDown=False,
    )
    dv.error = "Válassz egy kategóriát a listából!"
    dv.errorTitle = "Érvénytelen kategória"
    ws.add_data_validation(dv)
    dv.add(f"F2:F{last_row}")

    # ---------------- Sheet 3: Összesítő ----------------
    ws_sum = wb.create_sheet("Összesítő")
    ws_sum.append(["Csoport", "Kategória", "Összeg (HUF)"])
    for col, h in enumerate(["Csoport", "Kategória", "Összeg (HUF)"], start=1):
        c = ws_sum.cell(row=1, column=col)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center")
    ws_sum.freeze_panes = "A2"

    sr = 2
    group_start_rows = {}
    for group, cats in CATEGORY_GROUPS:
        group_start_rows.setdefault(group, sr)
        for cat in cats:
            label = f"{group} | {cat}"
            ws_sum.cell(row=sr, column=1, value=group)
            ws_sum.cell(row=sr, column=2, value=cat)
            formula = f'=SUMIF(Tranzakciók!$F$2:$F${last_row},$A{sr}&" | "&$B{sr},Tranzakciók!$E$2:$E${last_row})'
            cell = ws_sum.cell(row=sr, column=3, value=formula)
            cell.number_format = "#,##0"
            fill = PatternFill("solid", fgColor=GROUP_FILL.get(group, "FFFFFF"))
            for col in range(1, 4):
                ws_sum.cell(row=sr, column=col).fill = fill
                ws_sum.cell(row=sr, column=col).font = Font(name=FONT_NAME, size=10)
                ws_sum.cell(row=sr, column=col).border = BORDER
            sr += 1
        # csoport-összesítő sor
        group_end = sr - 1
        group_total_formula = f"=SUM(C{group_start_rows[group]}:C{group_end})"
        ws_sum.cell(row=sr, column=1, value=f"{group} - ÖSSZESEN")
        cell = ws_sum.cell(row=sr, column=3, value=group_total_formula)
        cell.number_format = "#,##0"
        for col in range(1, 4):
            ws_sum.cell(row=sr, column=col).font = Font(name=FONT_NAME, size=10, bold=True)
            ws_sum.cell(row=sr, column=col).fill = PatternFill("solid", fgColor="BFBFBF")
            ws_sum.cell(row=sr, column=col).border = BORDER
        sr += 2

    # Nem kategorizált tételek ellenőrzése
    ws_sum.cell(row=sr, column=1, value="MÉG NINCS KATEGORIZÁLVA (üres Kategória mező)")
    ws_sum.cell(row=sr, column=3, value=f'=COUNTBLANK(Tranzakciók!$F$2:$F${last_row})-SUMPRODUCT((Tranzakciók!$F$2:$F${last_row}="(belső tétel - kihagyva)")*0)')
    ws_sum.cell(row=sr, column=1).font = Font(name=FONT_NAME, size=10, bold=True, color="CC0000")
    sr += 1
    ws_sum.cell(row=sr, column=1, value="Összes tranzakció (ellenőrzés)")
    ws_sum.cell(row=sr, column=3, value=f"=SUM(Tranzakciók!$E$2:$E${last_row})")
    ws_sum.cell(row=sr, column=3).number_format = "#,##0"
    ws_sum.cell(row=sr, column=1).font = Font(name=FONT_NAME, size=10, italic=True)

    ws_sum.column_dimensions["A"].width = 34
    ws_sum.column_dimensions["B"].width = 46
    ws_sum.column_dimensions["C"].width = 16

    wb.save(out_path)
    return dict(total=len(rows), auto=n_auto, manual=n_manual, internal=n_internal)


if __name__ == "__main__":
    csv_path = sys.argv[1]
    out_path = sys.argv[2]
    stats = build_workbook(csv_path, out_path)
    print(stats)
