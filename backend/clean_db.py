import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import SaleDetail, Sale, ProductMonthlyPrice, Product, MonthlyList
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "postgresql://neondb_owner:npg_tEQq1wl4WIMC@ep-sparkling-hat-ayynivtu-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

try:
    # Eliminamos en orden para no violar las llaves foráneas
    deleted_details = session.query(SaleDetail).delete()
    deleted_sales = session.query(Sale).delete()
    deleted_prices = session.query(ProductMonthlyPrice).delete()
    deleted_products = session.query(Product).delete()
    deleted_lists = session.query(MonthlyList).delete()
    
    session.commit()
    print(f"Base de datos limpiada con éxito.")
    print(f"- {deleted_details} detalles de venta eliminados.")
    print(f"- {deleted_sales} ventas eliminadas.")
    print(f"- {deleted_prices} precios eliminados.")
    print(f"- {deleted_products} productos eliminados.")
    print(f"- {deleted_lists} listas mensuales eliminadas.")
except Exception as e:
    session.rollback()
    print("Error limpiando la base de datos:", e)
finally:
    session.close()
