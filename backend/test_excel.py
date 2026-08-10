import pandas as pd
file_path = r"C:\Astro_Pos\backend\Lista_Precios_Agosto_mas_30_2026.xlsx"
df = pd.read_excel(file_path, sheet_name='Lista de Precios')
with open("excel_dump_full.txt", "w", encoding="utf-8") as f:
    for i in range(50):
        f.write(f"Row {i}: {df.iloc[i].to_dict()}\n")
