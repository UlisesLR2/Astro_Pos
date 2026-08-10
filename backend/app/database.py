import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# 1. Cargar las variables del archivo .env
load_dotenv()

# 2. Obtener la URL de Neon
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# 3. Crear el motor de la base de datos (Engine)
# Neon maneja muy bien las conexiones estándar de PostgreSQL
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 4. Crear la fábrica de sesiones (para hacer consultas)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 5. Dependencia para inyectar la base de datos en nuestras rutas
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
