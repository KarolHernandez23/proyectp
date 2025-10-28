import streamlit as st
import pandas as pd
from sklearn.ensemble import IsolationForest

# --- Configuración básica ---
st.set_page_config(page_title="Detección de Anomalías Financieras", page_icon="📊", layout="wide")

# --- Encabezado ---
st.title("📊 Detección de Anomalías Financieras")
st.write("""
Esta aplicación te ayuda a identificar **movimientos financieros inusuales** dentro de tus registros.  
Solo necesitas subir tu archivo Excel y el sistema hará el resto automáticamente.
""")

# --- Subida de archivo ---
uploaded_file = st.file_uploader("📂 Sube tu archivo Excel aquí", type=["xlsx", "xls"])

if uploaded_file:
    try:
        # Leer el archivo
        df = pd.read_excel(uploaded_file)
        st.success("✅ Archivo cargado correctamente.")
        st.write("### 👀 Vista previa de tus datos")
        st.dataframe(df.head())

        # Detectar columnas numéricas
        numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns.tolist()

        if not numeric_cols:
            st.warning("⚠️ No se encontraron columnas numéricas en el archivo.")
        else:
            st.write("### 📌 Columnas numéricas detectadas:")
            st.write(", ".join(numeric_cols))

            # Seleccionar columnas a analizar
            selected = st.multiselect(
                "Selecciona las columnas a analizar (valores numéricos):",
                numeric_cols,
                default=numeric_cols
            )

            if selected:
                # --- Modelo de detección ---
                with st.spinner("🔍 Analizando datos..."):
                    model = IsolationForest(contamination=0.05, random_state=42)
                    df["Anomalía"] = model.fit_predict(df[selected])
                    df["Anomalía"] = df["Anomalía"].map({1: "Normal", -1: "Anómala"})

                # --- Resultados ---
                st.success("✅ Análisis completado")
                st.write("### 📈 Resultados generales:")

                total = len(df)
                anom_count = (df["Anomalía"] == "Anómala").sum()
                normal_count = total - anom_count
                percent_anom = (anom_count / total) * 100

                col1, col2, col3 = st.columns(3)
                col1.metric("Total de registros", total)
                col2.metric("Anómalos detectados", anom_count)
                col3.metric("Porcentaje de anomalías", f"{percent_anom:.2f}%")

                # --- Mostrar tabla con colores ---
                st.write("### 📋 Detalle de registros")
                df_styled = df.style.apply(
                    lambda x: ["background-color: #ffcccc" if v == "Anómala" else "" for v in x["Anomalía"]],
                    axis=1
                )
                st.dataframe(df_styled, use_container_width=True)

                # --- Descargar resultados ---
                st.write("### 💾 Descargar resultados")
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Descargar archivo con resultados (CSV)",
                    data=csv,
                    file_name="resultado_anomalias.csv",
                    mime="text/csv"
                )

    except Exception as e:
        st.error(f"❌ Error al procesar el archivo: {e}")

else:
    st.info("📤 Por favor, sube un archivo Excel para comenzar el análisis.")
