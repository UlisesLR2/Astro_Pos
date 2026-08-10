from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone

Base = declarative_base()

# 1. Tabla para registrar cada vez que subes un Excel (Ej. "Lista Julio 2026")
class MonthlyList(Base):
    __tablename__ = "monthly_lists"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True) # Ej: "Julio 2026"
    upload_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relación con los precios de ese mes
    prices = relationship("ProductMonthlyPrice", back_populates="monthly_list")


# 2. Tabla del Catálogo de Productos (No cambian de mes a mes, solo su nombre o código)
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    barcode = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    brand = Column(String, index=True)
    category = Column(String, index=True)

    # Relaciones
    monthly_prices = relationship("ProductMonthlyPrice", back_populates="product")
    sale_details = relationship("SaleDetail", back_populates="product")


# 3. Tabla que une el Producto con la Lista Mensual (Aquí va el Excel)
class ProductMonthlyPrice(Base):
    __tablename__ = "product_monthly_prices"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    monthly_list_id = Column(Integer, ForeignKey("monthly_lists.id"))
    
    # Usamos Numeric(10,2) para manejar dinero con dos decimales de forma exacta
    purchase_cost = Column(Numeric(10, 2), nullable=False) # En cuánto lo compra el cliente
    sale_price = Column(Numeric(10, 2), nullable=False)    # En cuánto lo vende
    stock = Column(Integer, default=0)                     # Cantidad que llegó en el mes

    # Relaciones
    product = relationship("Product", back_populates="monthly_prices")
    monthly_list = relationship("MonthlyList", back_populates="prices")


# 4. Tabla de Ventas (El ticket general)
class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    sale_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    total_amount = Column(Numeric(10, 2), nullable=False) # Total cobrado al cliente
    total_profit = Column(Numeric(10, 2), nullable=False) # Total de ganancia NETA
    payment_method = Column(String, default="Efectivo") # Metodo de pago

    # Relación con el detalle de los productos vendidos
    details = relationship("SaleDetail", back_populates="sale")


# 5. Tabla del Detalle de Ventas (El "Snapshot" vital para que los reportes cuadren)
class SaleDetail(Base):
    __tablename__ = "sale_details"

    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False)
    
    # SNAPSHOT: Guardamos el costo y precio en el momento exacto de la venta
    historical_cost = Column(Numeric(10, 2), nullable=False)
    historical_price = Column(Numeric(10, 2), nullable=False)
    
    subtotal = Column(Numeric(10, 2), nullable=False) # historical_price * quantity
    profit = Column(Numeric(10, 2), nullable=False)   # (historical_price - historical_cost) * quantity
    reason_for_loss = Column(String, nullable=True)   # Motivo de pérdida si se vende por debajo del costo

    # Relaciones
    sale = relationship("Sale", back_populates="details")
    product = relationship("Product", back_populates="sale_details")

# 6. Tabla de Administradores
class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String) # En un sistema real de producción se encriptaría con bcrypt

