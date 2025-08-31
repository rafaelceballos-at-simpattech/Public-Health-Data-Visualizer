import streamlit as st
import pandas as pd
import numpy as np
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Mexico Public Health Dashboard",
    page_icon="🇲🇽",
    layout="wide"
)

# --- FUNCIÓN DE CARGA DE DATOS (CON CACHING PARA VELOCIDAD) ---
@st.cache_data
def load_data():
    try:
        # Data loading simulation. Make sure you have these CSV files.
        df_defunciones = pd.read_csv('../data/defunciones_uso_sustancias.csv')
        df_suicidio = pd.read_csv('../data/salud_mental_suicidio.csv')

        # --- Cleaning and preprocessing ---
        # Ensure key columns have the same name and type.
        # For example, if column names differ:
        # df_defunciones.rename(columns={'entidad': 'entidad_defuncion', 'anio': 'anio'}, inplace=True)
        # df_suicidio.rename(columns={'estado': 'entidad_defuncion'}, inplace=True)

        # Convert 'anio' to numeric for correct sorting
        df_defunciones['anio'] = pd.to_numeric(df_defunciones['anio'])
        df_suicidio['anio'] = pd.to_numeric(df_suicidio['anio'])
        
        return df_defunciones, df_suicidio
    except FileNotFoundError:
        st.error("Error: Make sure the files 'defunciones_uso_sustancias.csv' and 'salud_mental_suicidio.csv' are in the correct folder.")
        return None, None

def generate_alerts(df_final, state):
    alerts = []
    # Iterate over each metric column in the final dataframe
    for metric in df_final.columns:
        # Extract historical data (all but the last year)
        historical_data = df_final[metric][:-1]
        
        # If not enough historical data, skip alert
        if len(historical_data) < 3:
            continue

        # Calculate baseline (mean) and variability (std deviation)
        historical_mean = historical_data.mean()
        std_dev = historical_data.std()
        
        # Avoid division by zero or null std deviation
        if std_dev == 0:
            std_dev = 1 

        # Get the most recent value
        recent_value = df_final[metric].iloc[-1]
        recent_year = df_final.index[-1]
        
        # Define alert threshold (e.g., 1.5 std deviations above mean)
        threshold = historical_mean + (1.5 * std_dev)

        if recent_value > threshold:
            # Compose alert message
            alert = (
                f"🚨 **Risk Alert in {metric} for {state}:**\n"
                f"The value recorded in **{recent_year} ({int(recent_value)} cases)** is significantly higher "
                f"than the historical average of {historical_mean:.1f} cases.\n"
                f"(The alert threshold was {threshold:.1f} cases)."
            )
            alerts.append(alert)
            
    return alerts



# --- INITIAL DATA LOAD ---
df_defunciones, df_suicidio = load_data()

# --- USER INTERFACE ---
st.title('📊 Mexico Public Health Dashboard & Alerts')
st.markdown("Trend analysis and anomaly detection in state-level public health data.")

if df_defunciones is not None and df_suicidio is not None:
    st.sidebar.header('Visualization Filters')
    state_list = sorted(df_defunciones['entidad_defuncion'].unique())
    selected_state = st.sidebar.selectbox('Select a State:', state_list)

    # --- FILTERING & PROCESSING LOGIC ---
    df_def_filtered = df_defunciones[df_defunciones['entidad_defuncion'] == selected_state]
    df_sui_filtered = df_suicidio[df_suicidio['entidad'] == selected_state]

    trend_deaths = df_def_filtered.groupby('anio').size().reset_index(name='Deaths by Substances')
    trend_suicide = df_sui_filtered.groupby('anio').size().reset_index(name='Suicide Attempt Demands')

    df_final = pd.merge(trend_deaths, trend_suicide, on='anio', how='outer').fillna(0)
    df_final = df_final.sort_values('anio')
    df_final = df_final.set_index('anio')

    # --- VISUALIZATION ---
    st.header(f'Analysis for: {selected_state}')

    # --- ALERTS SECTION ---
    st.subheader("Proactive Alert System")

    # Generate and show alerts if any
    generated_alerts = generate_alerts(df_final, selected_state)
    if generated_alerts:
        for alert in generated_alerts:
            st.warning(alert)
    else:
        st.success(f"No anomalies or significant statistical risks detected for {selected_state} in the last recorded year.")

    st.markdown("---") # Visual separator

    if df_final.empty:
        st.warning("No data available for the selected state.")
    else:
        st.subheader(f"Annual Comparative Trend ({df_final.index.min()} - {df_final.index.max()})")
        st.line_chart(df_final)

        st.subheader("Tabular Data")
        st.dataframe(df_final, use_container_width=True)
else:
    st.info("Loading data or waiting for files...")

