from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, SessionLocal
from app import models
from app.routes import router as api_router

# Esta línea va a Neon y crea todas las tablas que definimos en models.py
models.Base.metadata.create_all(bind=engine)

# Sembrar el usuario administrador en la Base de Datos si no existe
db = SessionLocal()
try:
    if not db.query(models.AdminUser).filter_by(email="Armando#42astro@musclestore.com").first():
        new_admin = models.AdminUser(email="Armando#42astro@musclestore.com", password="Sosaboy_42.astro")
        db.add(new_admin)
        db.commit()
finally:
    db.close()

app = FastAPI(title="Astro_Pos API", description="API para el sistema de punto de venta y control de ganancias", version="1.0.0")

# ---------------------------------------------------------
# CONFIGURACIÓN DE CORS
# ---------------------------------------------------------
origins = [
    "http://localhost",
    "http://localhost:5500",
    "http://localhost:3000",
    "http://127.0.0.1:5500",
    "*"  # En desarrollo dejamos "*" para que acepte pruebas desde cualquier lugar
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],
)

# ---------------------------------------------------------
# RUTAS DE LA API
# ---------------------------------------------------------
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "¡Bienvenido a la API de Astro_Pos! Base de datos conectada correctamente."
    }
