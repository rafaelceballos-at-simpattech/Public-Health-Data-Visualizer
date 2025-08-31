import pandas as pd
from pathlib import Path
import sys

def run_etl():
    """
    Ejecuta un proceso ETL simple sobre el archivo de defunciones.
    
    Pasos:
    1. Extrae datos del CSV.
    2. Transforma los datos:
        - Filtra por sexo ('Masculino', 'Femenino').
        - Renombra los valores de sexo a 'HOMBRES' y 'MUJERES'.
        - Elimina la columna 'edad_quinquenal'.
    3. Carga (muestra) el resultado y ofrece guardarlo en un nuevo CSV.
    """
    # --- Configuración de Rutas ---
    # Se asume que la carpeta 'data' está en el directorio raíz del proyecto.
    BASE_DIR = Path(__file__).resolve().parent.parent
    INPUT_FILE = BASE_DIR / "data" / "defunciones_uso_sustancias.csv"
    OUTPUT_FILE = BASE_DIR / "data" / "defunciones_procesado.csv"

    print("Starting ETL process...")
    print(f"Looking for input file at: {INPUT_FILE}")

    # --- 1. EXTRACT ---
    try:
        df = pd.read_csv(INPUT_FILE)
        print("Step 1: File read successfully.")
    except FileNotFoundError:
        print(f"Error: File not found at specified path: {INPUT_FILE}", file=sys.stderr)
        print("Please make sure the file 'defunciones_uso_sustancias.csv' exists in the 'data' folder.", file=sys.stderr)
        sys.exit(1)

    # --- 2. TRANSFORM ---
    print("Step 2: Starting data transformation...")
    
    # Filtrar solo 'Masculino' y 'Femenino'
    df_transformado = df[df['sexo'].isin(['Masculino', 'Femenino'])].copy()
    
    # Reemplazar valores en la columna 'sexo'
    df_transformado['sexo'] = df_transformado['sexo'].replace({'Masculino': 'HOMBRES', 'Femenino': 'MUJERES'})
    
    # Eliminar la columna 'edad_quinquenal'
    df_transformado = df_transformado.drop(columns=['edad_quinquenal'])
    print("Transformation completed.")

    # --- 3. LOAD (en este caso, mostrar y opcionalmente guardar) ---
    print("\n--- ETL process finished ---")
    print("Sample of the first 5 transformed records:")
    print(df_transformado.head())

    # Opcional: Guardar el DataFrame transformado en un nuevo archivo CSV
    df_transformado.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    print(f"\nTransformed data optionally saved at: {OUTPUT_FILE}")

if __name__ == "__main__":
    run_etl()