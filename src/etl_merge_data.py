import pandas as pd
from pathlib import Path
import sys

def run_merge_etl():
    """
    Ejecuta un proceso ETL para cruzar datos de defunciones y salud mental.

    Pasos:
    1. Extrae datos de 'defunciones_procesado.csv' y 'salud_mental_suicidio.csv'.
    2. Transforma los datos:
        - Agrupa y sumariza los datos de defunciones por 'anio', 'entidad_defuncion' y 'sexo'.
        - Renombra la columna 'entidad_defuncion' para alinearla.
        - Realiza un cruce (merge) por 'anio', 'entidad' y 'sexo'.
        - Selecciona y ordena las columnas para el archivo final.
    3. Carga el resultado en un nuevo archivo CSV 'cruce_defunciones_salud_mental.csv'.
    """
    # --- Configuración de Rutas ---
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"
    
    # Archivos de entrada
    defunciones_file = DATA_DIR / "defunciones_procesado.csv"
    salud_mental_file = DATA_DIR / "salud_mental_suicidio.csv"
    
    # Archivo de salida
    output_file = DATA_DIR / "cruce_defunciones_salud_mental.csv"

    print("--- Starting Data Merge ETL Process ---")

    # --- 1. EXTRACT ---
    print("Step 1: Extracting data...")
    try:
        print(f"Reading deaths file: {defunciones_file.name}")
        df_defunciones = pd.read_csv(defunciones_file)
        
        print(f"Reading mental health file: {salud_mental_file.name}")
        df_salud_mental = pd.read_csv(salud_mental_file)
        print("Extraction completed.")
    except FileNotFoundError as e:
        print(f"Error: Required file not found: {e.filename}", file=sys.stderr)
        print("Please make sure both input CSV files exist in the 'data' folder.", file=sys.stderr)
        sys.exit(1)

    # --- 2. TRANSFORM ---
    print("\nStep 2: Transforming and merging data...")
    
    # Agrupar y sumarizar los datos de defunciones para asegurar una fila por clave
    print("Summarizing deaths data by year, state, and gender...")
    df_defunciones_agg = df_defunciones.groupby(
        ['entidad_defuncion', 'sexo']
    ).sum().reset_index()
    print(f"Deaths data summarized. Records before: {len(df_defunciones)}, after: {len(df_defunciones_agg)}")

    # Renombrar columna para que la clave de cruce coincida
    df_defunciones_agg.rename(columns={'entidad_defuncion': 'entidad'}, inplace=True)
    
    # Realizar el cruce (inner merge)
    df_merged = pd.merge(
        df_defunciones_agg,
        df_salud_mental,
        on=['entidad', 'sexo'],
        how='inner'
    )
    print("Data merge completed.")

    # Seleccionar y ordenar las columnas para el archivo final
    final_columns = ['entidad', 'sexo', 'alcohol', 'opiáceos', 'cannabinoides', 
        'cocaína', 'otros_estimulantes', 'tabaco', 'disolventes_volátiles', 
        'múltiples_drogas', 'sedantes', 'alucinógenos', 
        'autolesion_con_riesgo_suicida', 'autolesion_sin_riesgo_suicida', 
        'ideacion_suicida', 'intento_suicida'
    ]
    df_final = df_merged[final_columns]
    print("Final columns selected and ordered.")

    # --- 3. LOAD ---
    print("\nStep 3: Loading transformed data...")
    df_final.to_csv(output_file, index=False, encoding='utf-8')
    print(f"Process completed. File saved at: {output_file}")
    print(f"Total records in the final file: {len(df_final)}")

if __name__ == "__main__":
    run_merge_etl()