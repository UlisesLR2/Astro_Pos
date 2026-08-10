import pandas as pd

file_path = r"C:\Astro_Pos\backend\Lista_Precios_Agosto_mas_30_2026.xlsx"
xls = pd.ExcelFile(file_path)
print("Sheets:", xls.sheet_names)
df = pd.read_excel(file_path, sheet_name=xls.sheet_names[0], header=None)
with open("excel_dump_full.txt", "w", encoding="utf-8") as f:
    f.write(str(df.head(200)))
