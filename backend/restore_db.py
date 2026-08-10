import os
import math
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Product, ProductMonthlyPrice, MonthlyList
from dotenv import load_dotenv
import uuid
import re

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "postgresql://neondb_owner:npg_tEQq1wl4WIMC@ep-sparkling-hat-ayynivtu-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

file_path = r"C:\Astro_Pos\backend\Lista_Precios_Agosto_precio_original_2026.xlsx"
df = pd.read_excel(file_path, sheet_name='Lista de Precios')

try:
    # 1. Crear MonthlyList
    new_list = MonthlyList(name="Agosto 2026 Original (Restaurada)")
    session.add(new_list)
    session.flush()

    current_brand = "GENERIC"
    count = 0
    
    for index, row in df.iterrows():
        col0 = str(row.iloc[0]) if not pd.isna(row.iloc[0]) else ""
        col1 = str(row.iloc[1]) if not pd.isna(row.iloc[1]) else ""
        col2 = row.iloc[2]
        
        # Saltamos headers
        if "LISTA DE PRECIOS" in col0 or "CATEGOR" in col0 or "Precios" in col0 or "Cambios" in col0:
            continue
            
        # Si col1 y col2 son vacios/nan, es una marca
        if col1 == "" and pd.isna(col2):
            if col0 and col0 != "nan":
                current_brand = col0.strip()
            continue
            
        if col1 and not pd.isna(col2):
            category = col0.strip() if col0 != "nan" else "General"
            product_name = col1.strip()
            
            words = re.sub(r'[^A-Z0-9]', '', product_name.upper())
            barcode = f"{current_brand[:3].upper()}-{words[:6]}-{str(uuid.uuid4())[:4].upper()}"
            
            cost = float(col2)
            sale_price = cost + 30.0 # El sistema asume 30 de ganancia base
            
            new_product = Product(
                barcode=barcode,
                name=product_name,
                brand=current_brand,
                category=category
            )
            session.add(new_product)
            session.flush()
            
            new_price = ProductMonthlyPrice(
                product_id=new_product.id,
                monthly_list_id=new_list.id,
                purchase_cost=cost,
                sale_price=sale_price,
                stock=100
            )
            session.add(new_price)
            count += 1
            
    session.commit()
    print(f"Catálogo restaurado exitosamente. Se importaron {count} productos.")
except Exception as e:
    session.rollback()
    print("Error:", e)
finally:
    session.close()
