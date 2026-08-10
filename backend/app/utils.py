import pandas as pd

def process_excel_data(file_path: str):
    """
    Lee un archivo excel usando pandas y devuelve un diccionario con los datos
    """
    try:
        df = pd.read_excel(file_path)
        # Limpiar datos o hacer transformaciones necesarias
        df = df.fillna(0) # Ejemplo: reemplazar NaNs con 0
        
        # Convertir a lista de diccionarios
        records = df.to_dict(orient="records")
        return records
    except Exception as e:
        raise Exception(f"Error procesando el Excel: {str(e)}")
