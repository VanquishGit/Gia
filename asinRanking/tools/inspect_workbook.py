import openpyxl
from pathlib import Path

p = Path("asinRanking/exports/run-6.xlsx")
wb = openpyxl.load_workbook(p, read_only=True)
for name in ["Brand Analysis", "Category Metrics", "Summary"]:
    if name in wb.sheetnames:
        s = wb[name]
        headers = [
            s.cell(row=1, column=col).value for col in range(1, s.max_column + 1)
        ]
        print(name, headers)
    else:
        print(name, "MISSING")
wb.close()
