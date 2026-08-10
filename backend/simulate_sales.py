import sys
import os
import random
from datetime import datetime, timedelta, timezone

# Add backend directory to sys.path so we can import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app import models

def simulate_sales():
    db = SessionLocal()
    
    # 1. Obtener productos activos
    products = db.query(models.Product).all()
    if not products:
        print("No hay productos en la base de datos.")
        return
        
    print(f"Simulando ventas con {len(products)} productos...")
    
    # Vamos a simular ventas de los últimos 45 días
    now = datetime.now(timezone.utc)
    
    total_sales = 0
    total_items = 0
    
    for i in range(45, -1, -1):
        current_date = now - timedelta(days=i)
        
        # Saltarse algunos domingos, por ejemplo
        if current_date.weekday() == 6 and random.random() < 0.5:
            continue
            
        # Número de tickets en el día (aleatorio entre 3 y 10)
        num_tickets = random.randint(3, 10)
        
        for _ in range(num_tickets):
            # Hora aleatoria entre las 9:00 y las 20:00
            hour = random.randint(9, 19)
            minute = random.randint(0, 59)
            sale_date = current_date.replace(hour=hour, minute=minute)
            
            # Crear Venta
            sale = models.Sale(
                sale_date=sale_date,
                total_amount=0,
                total_profit=0
            )
            db.add(sale)
            db.flush() # Para obtener sale.id
            
            # Número de items en el ticket
            num_items = random.randint(1, 5)
            
            sale_total = 0
            sale_profit = 0
            
            # Seleccionar productos al azar, favoreciendo algunos "populares"
            for _ in range(num_items):
                product = random.choice(products)
                
                # Asumiremos precio_venta real del producto o uno ficticio si no tiene
                # Como los productos ya tienen monthly_prices, podríamos consultarlos, pero 
                # para ser más rápidos usaremos datos semi-aleatorios o $100
                precio_venta = 100.0 + random.randint(0, 50)
                costo = precio_venta - 30.0
                
                qty = random.randint(1, 3)
                profit_unit = precio_venta - costo
                
                detail = models.SaleDetail(
                    sale_id=sale.id,
                    product_id=product.id,
                    quantity=qty,
                    historical_price=precio_venta,
                    historical_cost=costo,
                    subtotal=precio_venta * qty,
                    profit=profit_unit * qty,
                    reason_for_loss=None
                )
                db.add(detail)
                
                sale_total += precio_venta * qty
                sale_profit += profit_unit * qty
                total_items += qty
                
            sale.total_amount = sale_total
            sale.total_profit = sale_profit
            total_sales += 1

    try:
        db.commit()
        print(f"¡Simulación completada! Se crearon {total_sales} tickets con {total_items} productos vendidos en total.")
    except Exception as e:
        db.rollback()
        print(f"Error al guardar simulación: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    simulate_sales()
