import requests

url = "https://astropos-production.up.railway.app/api/v1/upload-excel/"
file_path = r"C:\Astro_Pos\backend\Lista_Precios_Agosto_mas_30_2026.xlsx"

try:
    with open(file_path, "rb") as f:
        files = {"file": ("Lista_Precios_Agosto_mas_30_2026.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        data = {"list_name": "Agosto 2026 Mas 30"}
        resp = requests.post(url, files=files, data=data)
        print("Response:", resp.status_code)
        print("Body:", resp.text)
except Exception as e:
    print(f"Error: {e}")
