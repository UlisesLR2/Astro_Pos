from pydantic import BaseModel
from typing import List, Optional

# Lo que nos enviará el frontend por cada producto vendido
class SaleItemCreate(BaseModel):
    barcode: str
    quantity: int
    final_price: float
    reason_for_loss: str | None = None

# La venta completa (una lista de los productos de arriba)
class SaleCreate(BaseModel):
    items: List[SaleItemCreate]
    payment_method: str = "Efectivo"

# Autenticación
class LoginRequest(BaseModel):
    username: str
    password: str

# Producto fuera de catálogo
class CustomProductCreate(BaseModel):
    name: str
    brand: Optional[str] = "N/A"
    category: Optional[str] = "Extra"
    purchase_cost: float
    sale_price: float

class SalesDeleteRequest(BaseModel):
    sale_ids: list[int]
