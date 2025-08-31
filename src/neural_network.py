# Script para entrenar y evaluar una red neuronal para predecir riesgos de suicidio.

import pandas as pd
from pathlib import Path
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error, r2_score

def train_suicide_risk_model():
    """
    Entrena y evalúa una red neuronal para predecir indicadores de riesgo de suicidio
    basados en datos demográficos y de abuso de sustancias.

    Pasos:
    1. Carga los datos desde 'cruce_defunciones_salud_mental.csv'.
    2. Define las características (X) y las variables objetivo (y).
    3. Preprocesa los datos:
        - Codifica variables categóricas (entidad, sexo) usando One-Hot Encoding.
        - Escala variables numéricas (datos de abuso de sustancias) usando StandardScaler.
    4. Divide los datos en conjuntos de entrenamiento y prueba.
    5. Define y entrena un modelo de red neuronal (MLPRegressor) dentro de un pipeline.
    6. Evalúa el rendimiento del modelo en el conjunto de prueba usando MSE y R².
    7. Guarda el pipeline entrenado (preprocesador + modelo) en un archivo .joblib.
    """
    # --- 1. Configuración y Carga de Datos ---
    print("Starting neural network model training...")
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_PATH = BASE_DIR / "data" / "cruce_defunciones_salud_mental.csv"
    MODEL_DIR = BASE_DIR / "models"
    MODEL_PATH = MODEL_DIR / "suicide_risk_predictor.joblib"

    # Crear el directorio de modelos si no existe
    MODEL_DIR.mkdir(exist_ok=True)

    print(f"Loading data from: {DATA_PATH}")
    try:
        df = pd.read_csv(DATA_PATH)
    except FileNotFoundError:
        print(f"Error: File {DATA_PATH} not found.")
        print("Make sure to run the ETL scripts first to generate this file.")
        return

    # Llenar valores nulos si los hubiera (estrategia simple)
    df.fillna(0, inplace=True)

    # --- 2. Definición de Características y Objetivos ---
    print("Defining features (X) and target variables (y)...")
    
    # Variables objetivo (lo que queremos predecir)
    target_cols = [
        'autolesion_con_riesgo_suicida',
        'autolesion_sin_riesgo_suicida',
        'ideacion_suicida',
        'intento_suicida'
    ]
    
    # Características (lo que usamos para predecir)
    # Excluimos 'anio' ya que los datos están agregados y puede no ser un buen predictor directo
    feature_cols = [col for col in df.columns if col not in target_cols and col != 'anio']
    
    X = df[feature_cols]
    y = df[target_cols]

    # Identificar tipos de columnas para el preprocesamiento
    categorical_features = ['entidad', 'sexo']
    numerical_features = [col for col in feature_cols if col not in categorical_features]

    print(f"Features used: {feature_cols}")
    print(f"Target variables: {target_cols}")

    # --- 3. Preprocesamiento y Creación del Pipeline ---
    print("Creating preprocessing and model pipeline...")

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numerical_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ],
        remainder='passthrough'
    )

    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', MLPRegressor(
            hidden_layer_sizes=(100, 50),  # Dos capas ocultas con 100 y 50 neuronas
            activation='relu',
            solver='adam',
            max_iter=1000,
            random_state=42,
            early_stopping=True, # Detiene el entrenamiento si no hay mejora
            n_iter_no_change=20
        ))
    ])

    # --- 4. División y Entrenamiento ---
    print("Splitting data and training the model... (this may take a moment)")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipeline.fit(X_train, y_train)
    print("Training completed.")

    # --- 5. Evaluación del Modelo ---
    print("\n--- Model Evaluation ---")
    y_pred = pipeline.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    print(f"Overall test R² score: {r2:.2f}")
    print("---------------------------\n")
    
    for i, col in enumerate(target_cols):
        r2_col = r2_score(y_test[col], y_pred[:, i])
        print(f"  - R² for '{col}': {r2_col:.2f}")

    # --- 6. Guardado del Modelo ---
    print(f"\nSaving trained model at: {MODEL_PATH}")
    joblib.dump(pipeline, MODEL_PATH)
    print("Model saved successfully.")

if __name__ == '__main__':
    train_suicide_risk_model()