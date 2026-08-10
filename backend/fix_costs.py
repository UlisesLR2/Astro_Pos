import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import case
from app.models import ProductMonthlyPrice, MonthlyList
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "postgresql://neondb_owner:npg_tEQq1wl4WIMC@ep-sparkling-hat-ayynivtu-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

try:
    from sqlalchemy import desc
    latest_list = session.query(MonthlyList).order_by(desc(MonthlyList.upload_date)).first()
    if not latest_list:
        print("No hay lista")
    else:
        count = session.query(ProductMonthlyPrice).filter(
            ProductMonthlyPrice.monthly_list_id == latest_list.id
        ).update({
            ProductMonthlyPrice.purchase_cost: case(
                (ProductMonthlyPrice.purchase_cost >= 30.0, ProductMonthlyPrice.purchase_cost - 30.0),
                else_=ProductMonthlyPrice.purchase_cost
            ),
            ProductMonthlyPrice.sale_price: case(
                (ProductMonthlyPrice.sale_price >= 30.0, ProductMonthlyPrice.sale_price - 30.0),
                else_=ProductMonthlyPrice.sale_price
            )
        }, synchronize_session=False)
        session.commit()
        print(f"Costos base corregidos para {count} productos.")
except Exception as e:
    session.rollback()
    print("Error:", e)
finally:
    session.close()
