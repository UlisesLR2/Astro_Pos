import os
from sqlalchemy import create_engine
from app.models import Base

DATABASE_URL = "postgresql://neondb_owner:npg_tEQq1wl4WIMC@ep-sparkling-hat-ayynivtu-pooler.c-5.us-east-2.aws.neon.tech/neondb?sslmode=require"
engine = create_engine(DATABASE_URL)
Base.metadata.drop_all(bind=engine)
print("Todas las tablas han sido eliminadas para recrearlas con las nuevas columnas.")
