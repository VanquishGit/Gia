import openpyxl
from pathlib import Path

p = Path("asinRanking/exports/run-6.xlsx")
wb = openpyxl.load_workbook(p)
s = wb["Ranked Products"] if "Ranked Products" in wb.sheetnames else wb.worksheets[0]
header_row = 2
count = 0
for r in range(header_row + 1, min(s.max_row, header_row + 2000) + 1):
    cell = s.cell(row=r, column=header_row)  # arbitrary column within row
    if cell.fill and cell.fill.fgColor and cell.fill.fgColor.rgb:
        if (
            cell.fill.fgColor.rgb.upper().endswith("FFC7CE")
            or "FFC7CE" in str(cell.fill.fgColor.rgb).upper()
        ):
            count += 1
print("Found highlighted rows (sample up to 2000):", count)
wb.close()
