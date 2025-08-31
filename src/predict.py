# Script para cargar el modelo de red neuronal entrenado y hacer predicciones.

import pandas as pd
import joblib
from pathlib import Path

def demonstrate_prediction():
    """
    Carga el modelo entrenado y realiza una predicción con datos de ejemplo
    para demostrar su funcionamiento.
    """
    print("--- Model Prediction Demonstration ---")
    
    # --- 1. Cargar el modelo entrenado ---
    BASE_DIR = Path(__file__).resolve().parent.parent
    MODEL_PATH = BASE_DIR / "models" / "suicide_risk_predictor.joblib"

    if not MODEL_PATH.exists():
        print(f"Error: Model not found at {MODEL_PATH}")
        print("Please run the 'neural_network.py' script first to train and save the model.")
        return

    print(f"Loading model from: {MODEL_PATH}")
    pipeline = joblib.load(MODEL_PATH)

    # --- 2. Crear datos de ejemplo para la predicción ---
    # Estos datos deben tener las mismas columnas que los datos de entrenamiento (X).
    # Create multiple examples:
    # 1. Jalisco, Male, high alcohol and tobacco use
    # 2. Mexico City, Female, high sedatives use
    # 3. Nuevo León, Male, high cocaine and stimulants
    # 4. Yucatán, Female, moderate use of multiple drugs
    # 5. Baja California, Male, high cannabinoids and opiates
    sample_data = pd.DataFrame({
        'entidad': [
            'Jalisco',
            'Ciudad de México',
            'Nuevo León',
            'Yucatán',
            'Baja California'
        ],
        'sexo': [
            'Hombre',
            'Mujer',
            'Hombre',
            'Mujer',
            'Hombre'
        ],
        'alcohol': [150, 10, 30, 60, 40],
        'opiáceos': [5, 2, 1, 0, 12],
        'cannabinoides': [20, 5, 8, 3, 50],
        'cocaína': [10, 0, 40, 2, 5],
        'otros_estimulantes': [3, 1, 25, 0, 2],
        'tabaco': [200, 50, 60, 30, 20],
        'disolventes_volátiles': [0, 0, 0, 5, 0],
        'múltiples_drogas': [15, 3, 5, 10, 8],
        'sedantes': [2, 25, 0, 5, 1],
        'alucinógenos': [1, 4, 2, 6, 3]
    })
    
    print("\nInput data for demonstration:")
    print(sample_data)

    # --- 3. Realizar la predicción ---
    predictions = pipeline.predict(sample_data)
    
    # --- 4. Mostrar los resultados de forma clara ---
    target_cols = [
        'autolesion_con_riesgo_suicida', 'autolesion_sin_riesgo_suicida',
        'ideacion_suicida', 'intento_suicida'
    ]
    
    print("\n--- Prediction Results ---")
    substance_cols = [
        'alcohol', 'opiáceos', 'cannabinoides', 'cocaína', 'otros_estimulantes',
        'tabaco', 'disolventes_volátiles', 'múltiples_drogas', 'sedantes', 'alucinógenos'
    ]
    for i, (index, row) in enumerate(sample_data.iterrows()):
        print(f"\nFor case {i+1} (State: {row['entidad']}, Gender: {row['sexo']}):")
        print("  Substance abuse profile:")
        for col in substance_cols:
            print(f"    - {col}: {row[col]}")
        for j, col_name in enumerate(target_cols):
            predicted_value = max(0, predictions[i, j]) # Avoid nonsensical negative predictions
            print(f"  - Prediction for '{col_name}': {predicted_value:.2f} cases")

if __name__ == '__main__':
    demonstrate_prediction()
