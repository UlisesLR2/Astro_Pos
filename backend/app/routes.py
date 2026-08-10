from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from typing import Optional
from datetime import datetime
from app.database import get_db
from app import models
from app import schemas

router = APIRouter()


class StockUpdate(BaseModel):
    stock: int

@router.put("/products/{barcode}/stock")
def update_stock(barcode: str, stock_data: StockUpdate, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.barcode == barcode).first()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
        
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    if not latest_list:
        raise HTTPException(status_code=400, detail="No hay lista de precios activa")
        
    active_price = db.query(models.ProductMonthlyPrice).filter(
        models.ProductMonthlyPrice.product_id == product.id,
        models.ProductMonthlyPrice.monthly_list_id == latest_list.id
    ).first()
    
    if not active_price:
        raise HTTPException(status_code=404, detail="El producto no tiene precio en la lista actual")
        
    active_price.stock = stock_data.stock
    db.commit()
    return {"message": "Stock actualizado exitosamente", "new_stock": active_price.stock}

@router.get("/brand-images")
def get_brand_images():
    """Devuelve un diccionario estático para mapear las marcas con sus imágenes."""
    base_map = {
        "applied nutrition": "Applied_Nutrition.jpg",
        "bsn": "BSN.jpg",
        "bebidas bloom": "Bebidas_Bloom.jpg",
        "bebidas raw nutrition": "Bebidas_Raw_Nutrition.jpg",
        "bebidas ryse": "Bebidas_Ryse.jpg",
        "bebidas applied": "Bebidas_applied.jpg",
        "bebidas applied nutrition": "Bebidas_applied_nutrition.jpg",
        "bebidas optimum nutrition": "Bebidas_optimum_nutrition.jpg",
        "biosport": "Biosport.jpg",
        "cellucor": "Cellucor.jpg",
        "dymatize": "Dymatize.jpg",
        "evogen": "Evogen.jpg",
        "fit butters": "Fit_Butters.jpg",
        "gat sport": "Gat_sport.jpg",
        "hi tech": "Hi_Tech.jpg",
        "incluye shaker shadow": "Incluye_Shaker_shadow.jpg",
        "insane labz": "Insane_Labz.jpg",
        "isopure": "Isopure.jpg",
        "lander fit": "Lander_Fit.jpg",
        "muscle sport": "Muscle_sport.jpg",
        "mutant": "Mutant.jpg",
        "myprotein": "Myprotein.jpg",
        "nutrex": "Nutrex.jpg",
        "pvl": "PVL.jpg",
        "prosupps": "Prosupps.jpg",
        "psycho pharma": "Psycho_pharma.jpg",
        "pump sauce": "Pump_Sauce.jpg",
        "raw": "RAW.jpg",
        "raze": "Raze.jpg",
        "revive": "Revive.jpg",
        "saiyan labz": "Saiyan_Labz.jpg",
        "samples": "Samples.jpg",
        "shaker": "Shaker.jpg",
        "skulls nutrition": "Skulls_nutrition.jpg",
        "smash": "Smash.jpg",
        "snacks applied nutrition": "Snacks_Applied_Nutrition.jpg",
        "snacks bsn": "Snacks_BSN.jpg",
        "snacks barebells": "Snacks_Barebells.jpg",
        "snacks muscle sandwich": "Snacks_Muscle_Sandwich.jpg",
        "snacks raw nutrition": "Snacks_Raw_Nutrition.jpg",
        "snacks whoopie muscle sport": "Snacks_Whoopie_Muscle_Sport.jpg",
        "snacks my protein": "Snacks_my_protein.jpg",
        "terror labz": "Terror_Labz.jpg"
    }

    mapping = {}
    mapping.update(base_map)
    
    # Mapeo manual (Alias) para las marcas que no coinciden exactamente
    aliases = {
        "hi-tech": "hi tech",
        "snacks-fit butter's": "fit butters",
        "my protein": "myprotein",
        "landerfit": "lander fit",
        "raw nutrition": "raw",
        "incluye shaker(no aplica en promociones)": "incluye shaker shadow",
        "bebidas-bloom": "bebidas bloom",
        "bebidas-ryse": "bebidas ryse",
        "bebidas-applied": "bebidas applied",
        "bebidas-applied nutrition": "bebidas applied nutrition",
        "bebidas-optimum nutrition": "bebidas optimum nutrition",
        "snacks-muscle sandwich": "snacks muscle sandwich",
        "snacks-barebells": "snacks barebells",
        "snacks-whoopie muscle sport": "snacks whoopie muscle sport",
        "snacks-my protein": "snacks my protein",
        "snacks-bsn": "snacks bsn",
        "snacks-applied nutrition": "snacks applied nutrition",
        "snacks-raw nutrition": "snacks raw nutrition"
    }
    
    for db_name, file_norm in aliases.items():
        if file_norm in base_map:
            mapping[db_name] = base_map[file_norm]
            
    return mapping

@router.get("/products/")
def get_products(db: Session = Depends(get_db)):
    """Obtiene los productos con su precio activo (de la última lista subida)."""
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    if not latest_list:
        return []

    results = db.query(
        models.Product.barcode, 
        models.Product.name,
        models.Product.brand,
        models.Product.category,
        models.ProductMonthlyPrice.purchase_cost,
        models.ProductMonthlyPrice.sale_price,
        models.ProductMonthlyPrice.stock
    ).join(
        models.ProductMonthlyPrice, models.Product.id == models.ProductMonthlyPrice.product_id
    ).filter(
        models.ProductMonthlyPrice.monthly_list_id == latest_list.id
    ).all()
    
    # Formatear respuesta y calcular semáforo
    productos = []
    for r in results:
        estado_stock = "verde"
        if r.stock <= 0:
            estado_stock = "rojo"
        elif r.stock <= 3:
            estado_stock = "amarillo"
            
        productos.append({
            "codigo": r.barcode,
            "nombre": r.name,
            "marca": r.brand,
            "categoria": r.category,
            "costo": float(r.purchase_cost),
            "precio_sugerido": float(r.sale_price),
            "stock": r.stock,
            "semaforo": estado_stock
        })
        
    return productos


@router.get("/dashboard-stats/")
def get_dashboard_stats(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Devuelve las métricas principales basadas en las ventas registradas."""
    query = db.query(models.Sale)
    
    if start_date:
        query = query.filter(models.Sale.sale_date >= start_date)
    if end_date:
        from datetime import timedelta
        end_inclusive = end_date + timedelta(hours=23, minutes=59, seconds=59)
        query = query.filter(models.Sale.sale_date <= end_inclusive)
        
    sales = query.all()
    
    total_income = sum([float(s.total_amount) for s in sales])
    net_profit = sum([float(s.total_profit) for s in sales])
    total_expense = total_income - net_profit # El costo de la mercancía vendida
    
    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "net_profit": net_profit
    }

@router.get("/analytics/chart")
def get_analytics_chart(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Devuelve las ventas agrupadas por día para la gráfica."""
    query = db.query(models.Sale)
    if start_date:
        query = query.filter(models.Sale.sale_date >= start_date)
    if end_date:
        from datetime import timedelta
        end_inclusive = end_date + timedelta(hours=23, minutes=59, seconds=59)
        query = query.filter(models.Sale.sale_date <= end_inclusive)
    
    sales = query.order_by(models.Sale.sale_date).all()
    
    daily_data = {}
    for s in sales:
        date_str = s.sale_date.strftime("%Y-%m-%d")
        if date_str not in daily_data:
            daily_data[date_str] = {"income": 0.0, "profit": 0.0}
        daily_data[date_str]["income"] += float(s.total_amount)
        daily_data[date_str]["profit"] += float(s.total_profit)
        
    labels = list(daily_data.keys())
    incomes = [daily_data[d]["income"] for d in labels]
    profits = [daily_data[d]["profit"] for d in labels]
    
    return {
        "labels": labels,
        "incomes": incomes,
        "profits": profits
    }

@router.get("/analytics/top-products")
def get_top_products(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """Devuelve los productos más vendidos."""
    query = db.query(
        models.Product.name,
        models.Product.brand,
        func.sum(models.SaleDetail.quantity).label("total_sold"),
        func.sum(models.SaleDetail.profit).label("total_profit")
    ).join(
        models.SaleDetail, models.SaleDetail.product_id == models.Product.id
    ).join(
        models.Sale, models.Sale.id == models.SaleDetail.sale_id
    )
    
    if start_date:
        query = query.filter(models.Sale.sale_date >= start_date)
    if end_date:
        from datetime import timedelta
        end_inclusive = end_date + timedelta(hours=23, minutes=59, seconds=59)
        query = query.filter(models.Sale.sale_date <= end_inclusive)
        
    results = query.group_by(
        models.Product.id
    ).order_by(
        desc("total_sold")
    ).limit(limit).all()
    
    products = []
    for r in results:
        products.append({
            "name": r.name,
            "brand": r.brand,
            "quantity": r.total_sold,
            "profit": float(r.total_profit)
        })
        
    return products

@router.get("/sales/history")
def get_sales_history(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    ticket_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Devuelve el historial detallado de ventas con paginación y búsqueda por ID."""
    # Prevenir problema N+1 con joinedload
    query = db.query(models.Sale).options(
        joinedload(models.Sale.details).joinedload(models.SaleDetail.product)
    )
    
    if ticket_id:
        query = query.filter(models.Sale.id == ticket_id)
    else:
        if start_date:
            query = query.filter(models.Sale.sale_date >= start_date)
        if end_date:
            from datetime import timedelta
            end_inclusive = end_date + timedelta(hours=23, minutes=59, seconds=59)
            query = query.filter(models.Sale.sale_date <= end_inclusive)
        
    total_count = query.count()
    total_pages = (total_count + limit - 1) // limit
    
    sales = query.order_by(desc(models.Sale.sale_date)).offset((page - 1) * limit).limit(limit).all()
    
    items = []
    for s in sales:
        sale_date_iso = s.sale_date.isoformat()
        if not s.sale_date.tzinfo and not sale_date_iso.endswith('Z'):
            sale_date_iso += 'Z'
            
        sale_data = {
            "id": s.id,
            "sale_date": sale_date_iso,
            "total_amount": float(s.total_amount),
            "total_profit": float(s.total_profit),
            "payment_method": s.payment_method,
            "details": []
        }
        for d in s.details:
            sale_data["details"].append({
                "product_name": d.product.name,
                "brand": d.product.brand,
                "quantity": d.quantity,
                "historical_cost": float(d.historical_cost),
                "historical_price": float(d.historical_price),
                "profit": float(d.profit),
                "reason_for_loss": d.reason_for_loss
            })
        items.append(sale_data)
        
    return {
        "total": total_count,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "items": items
    }

@router.post("/products/custom/")
async def create_custom_product(custom_data: schemas.CustomProductCreate, db: Session = Depends(get_db)):
    """Crea un producto fuera de catálogo de forma rápida."""
    import uuid
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    if not latest_list:
        raise HTTPException(status_code=400, detail="No hay lista mensual activa.")
        
    barcode = f"CUSTOM-{uuid.uuid4().hex[:6].upper()}"
    
    new_product = models.Product(
        barcode=barcode,
        name=custom_data.name,
        brand=custom_data.brand,
        category=custom_data.category
    )
    db.add(new_product)
    db.flush()
    
    new_price = models.ProductMonthlyPrice(
        product_id=new_product.id,
        monthly_list_id=latest_list.id,
        purchase_cost=custom_data.purchase_cost,
        sale_price=custom_data.sale_price,
        stock=999
    )
    db.add(new_price)
    db.commit()
    
    return {
        "codigo": barcode,
        "nombre": new_product.name,
        "marca": new_product.brand,
        "categoria": new_product.category,
        "costo": float(new_price.purchase_cost),
        "precio_sugerido": float(new_price.sale_price),
        "stock": new_price.stock,
        "semaforo": "verde"
    }

@router.post("/sales/")
async def create_sale(sale_data: schemas.SaleCreate, db: Session = Depends(get_db)):
    # 1. Buscar cuál es la lista mensual más reciente (la activa)
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    
    if not latest_list:
        raise HTTPException(status_code=400, detail="No hay ninguna lista de precios cargada en el sistema.")

    # 2. Variables para sumar el total del ticket
    total_amount = 0
    total_profit = 0

    # 3. Crear el ticket (Venta principal) temporalmente para obtener su ID
    new_sale = models.Sale(total_amount=0, total_profit=0, payment_method=sale_data.payment_method)
    db.add(new_sale)
    db.flush() # Obtenemos el new_sale.id

    # 4. Procesar cada producto escaneado
    for item in sale_data.items:
        # Buscar el producto por código de barras
        product = db.query(models.Product).filter(models.Product.barcode == item.barcode).first()
        if not product:
            db.rollback()
            raise HTTPException(status_code=404, detail=f"Producto con código {item.barcode} no encontrado.")

        # Buscar el precio activo de ese producto en la lista más reciente
        active_price = db.query(models.ProductMonthlyPrice).filter(
            models.ProductMonthlyPrice.product_id == product.id,
            models.ProductMonthlyPrice.monthly_list_id == latest_list.id
        ).first()

        if not active_price:
            db.rollback()
            raise HTTPException(status_code=404, detail=f"El producto '{product.name}' no tiene precio en la lista actual.")

        # Validaciones de inventario
        if active_price.stock < item.quantity:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para '{product.name}'. Disponible: {active_price.stock}")

        # Validación de Pérdidas y Precio Final
        if item.final_price < float(active_price.purchase_cost) and not item.reason_for_loss:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Se detectó pérdida en '{product.name}' (Se vende bajo el costo). Debes proveer un motivo.")

        # 5. MATEMÁTICAS: Calcular totales de esta línea con el PRECIO INDICADO POR EL USUARIO
        subtotal_line = item.final_price * item.quantity
        profit_line = (item.final_price - float(active_price.purchase_cost)) * item.quantity

        # 6. CREAR EL SNAPSHOT: Guardamos el historial intacto
        sale_detail = models.SaleDetail(
            sale_id=new_sale.id,
            product_id=product.id,
            quantity=item.quantity,
            historical_cost=active_price.purchase_cost,
            historical_price=item.final_price,
            subtotal=subtotal_line,
            profit=profit_line,
            reason_for_loss=item.reason_for_loss
        )
        db.add(sale_detail)

        # 7. Actualizar totales del ticket general y restar stock
        total_amount += subtotal_line
        total_profit += profit_line
        active_price.stock -= item.quantity # Restamos del inventario

    # 8. Guardar los totales finales en el ticket
    new_sale.total_amount = total_amount
    new_sale.total_profit = total_profit

    # 9. Todo salió perfecto, guardamos en la base de datos
    db.commit()

    return {
        "status": "success",
        "message": "Venta registrada exitosamente",
        "sale_id": new_sale.id,
        "total_cobrar": total_amount,
        "ganancia_neta": total_profit
    }

@router.post("/login/")
def login(login_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(models.AdminUser).filter(models.AdminUser.email == login_data.username).first()
    
    if not admin or admin.password != login_data.password:
        raise HTTPException(status_code=401, detail="Acceso Denegado: Credenciales no reconocidas en el sistema central.")
    
    return {"status": "success", "message": "Acceso Concedido"}


@router.put("/products/discount/")
def discount_all_products(db: Session = Depends(get_db)):
    """Resta 30 pesos al precio de venta de todos los productos en la lista activa."""
    from sqlalchemy import case
    
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    
    if not latest_list:
        raise HTTPException(status_code=400, detail="No hay ninguna lista de precios activa.")

    # Hacemos la actualización en bloque directo en la DB por rendimiento
    count = db.query(models.ProductMonthlyPrice).filter(
        models.ProductMonthlyPrice.monthly_list_id == latest_list.id
    ).update({
        models.ProductMonthlyPrice.sale_price: case(
            (models.ProductMonthlyPrice.sale_price >= 30.0, models.ProductMonthlyPrice.sale_price - 30.0),
            else_=0.0
        )
    }, synchronize_session=False)

    db.commit()

    return {
        "status": "success", 
        "message": f"Se restaron 30 pesos al precio actual de {count} productos."
    }

@router.put("/products/fix-costs/")
def fix_base_costs(db: Session = Depends(get_db)):
    """Resta 30 pesos al purchase_cost y sale_price de la lista actual."""
    from sqlalchemy import case
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    if not latest_list:
        raise HTTPException(status_code=400, detail="No hay lista de precios activa.")

    count = db.query(models.ProductMonthlyPrice).filter(
        models.ProductMonthlyPrice.monthly_list_id == latest_list.id
    ).update({
        models.ProductMonthlyPrice.purchase_cost: case(
            (models.ProductMonthlyPrice.purchase_cost >= 30.0, models.ProductMonthlyPrice.purchase_cost - 30.0),
            else_=models.ProductMonthlyPrice.purchase_cost
        ),
        models.ProductMonthlyPrice.sale_price: case(
            (models.ProductMonthlyPrice.sale_price >= 30.0, models.ProductMonthlyPrice.sale_price - 30.0),
            else_=models.ProductMonthlyPrice.sale_price
        )
    }, synchronize_session=False)
    db.commit()
    return {"status": "success", "message": f"Costos base corregidos para {count} productos."}

@router.delete("/sales/")
def delete_sales(request: schemas.SalesDeleteRequest, db: Session = Depends(get_db)):
    """Borra múltiples ventas y restaura el stock."""
    sales = db.query(models.Sale).filter(models.Sale.id.in_(request.sale_ids)).all()
    if not sales:
        raise HTTPException(status_code=404, detail="No se encontraron las ventas especificadas.")
    
    latest_list = db.query(models.MonthlyList).order_by(desc(models.MonthlyList.upload_date)).first()
    
    if latest_list:
        for sale in sales:
            for detail in sale.details:
                active_price = db.query(models.ProductMonthlyPrice).filter(
                    models.ProductMonthlyPrice.product_id == detail.product_id,
                    models.ProductMonthlyPrice.monthly_list_id == latest_list.id
                ).first()
                if active_price:
                    active_price.stock += detail.quantity
                    
    db.query(models.SaleDetail).filter(models.SaleDetail.sale_id.in_(request.sale_ids)).delete(synchronize_session=False)
    db.query(models.Sale).filter(models.Sale.id.in_(request.sale_ids)).delete(synchronize_session=False)
    db.commit()
    
    return {"status": "success", "message": f"{len(sales)} tickets eliminados exitosamente."}
