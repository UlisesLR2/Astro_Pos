import sys
import os
from sqlalchemy import text
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine

def migrate():
    with engine.connect() as conn:
        print("Añadiendo columna payment_method a la tabla sales...")
        conn.execute(text("ALTER TABLE sales ADD COLUMN payment_method VARCHAR DEFAULT 'Efectivo';"))
        conn.commit()
        print("¡Migración completada!")

if __name__ == "__main__":
    migrate()
