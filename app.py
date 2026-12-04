
import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import re
from pathlib import Path

# =========================================================
# 1. CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Calidad del Aire en Colombia",
    page_icon="🌎",
    layout="wide"
)

st.title("🌎 Calidad del Aire en Colombia")
st.subheader("Dashboard interactivo de indicadores ambientales")
st.markdown("""
Esta herramienta permite explorar el comportamiento de los contaminantes
atmosféricos, comparar sus concentraciones y consultar información por
año, departamento y tipo de estación de monitoreo.
""")

# =========================================================
# 2. CARGA Y PREPARACIÓN DE LOS DATOS
# =========================================================

ARCHIVO = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"

@st.cache_data
def cargar_datos():
    ruta = Path(__file__).parent / ARCHIVO

    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {ARCHIVO}")

    errores = []
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(ruta, encoding=encoding, sep=None, engine="python")
            break
        except Exception as e:
            errores.append(str(e))
    else:
        raise ValueError("No fue posible leer el CSV. " + " | ".join(errores))

    df.columns = df.columns.str.strip()

    # Conversión robusta de valores numéricos
    def convertir_numero(valor):
        if pd.isna(valor):
            return np.nan

        texto = str(valor).strip()
        if texto == "" or texto.lower() in ["nan", "none", "null"]:
            return np.nan

        texto = texto.replace(" ", "")

        # Si hay coma decimal y no hay punto, convertir coma en punto
        if "," in texto and "." not in texto:
            texto = texto.replace(",", ".")

        # Extraer el primer número válido
        coincidencia = re.search(r"[-+]?\d+(?:\.\d+)?", texto)
        if coincidencia:
            try:
                return float(coincidencia.group())
            except ValueError:
                return np.nan
        return np.nan

    # Convertir columnas numéricas
    columnas_numericas = [
        "Latitud", "Longitud", "Promedio", "Suma",
        "No. de datos", "Representatividad Temporal",
        "Excedencias limite actual",
        "Porcentaje excedencias limite actual",
        "Mediana", "Percentil 98", "Máximo", "Mínimo",
        "Días de excedencias", "Código del Departamento",
        "Código del Municipio"
    ]

    for columna in columnas_numericas:
        if columna in df.columns:
            df[columna] = df[columna].apply(convertir_numero)

    if "Año" in df.columns:
        df["Año"] = pd.to_numeric(
            df["Año"].astype(str).str.replace(r"\D", "", regex=True),
            errors="coerce"
        )

    if "Variable" in df.columns:
        df["Variable"] = df["Variable"].astype(str).str.strip().str.upper()

    return df


try:
    df = cargar_datos()
except Exception as error:
    st.error(f"Error al cargar los datos: {error}")
    st.stop()

# =========================================================
# 3. VALIDACIÓN DE COLUMNAS
# =========================================================

columnas_requeridas = ["Año", "Variable", "Promedio"]
faltantes = [c for c in columnas_requeridas if c not in df.columns]

if faltantes:
    st.error(f"Faltan columnas necesarias en el CSV: {faltantes}")
    st.stop()

df = df.dropna(subset=["Año", "Promedio", "Variable"]).copy()
df["Año"] = df["Año"].astype(int)

# =========================================================
# 4. FILTROS INTERACTIVOS
# =========================================================

st.sidebar.header("🔎 Filtros de consulta")

anios = sorted(df["Año"].dropna().unique())
anios_seleccionados = st.sidebar.multiselect(
    "Seleccione los años",
    options=anios,
    default=anios
)

variables = sorted(df["Variable"].dropna().unique())
variables_preferidas = [v for v in ["PM10", "PM2.5"] if v in variables]

variables_seleccionadas = st.sidebar.multiselect(
    "Contaminantes y variables",
    options=variables,
    default=variables_preferidas if variables_preferidas else variables
)

if "Nombre del Departamento" in df.columns:
    departamentos = sorted(
        df["Nombre del Departamento"].dropna().astype(str).unique()
    )
    departamentos_seleccionados = st.sidebar.multiselect(
        "Departamentos",
        options=departamentos,
        default=departamentos
    )
else:
    departamentos_seleccionados = []

datos = df.copy()

if anios_seleccionados:
    datos = datos[datos["Año"].isin(anios_seleccionados)]
else:
    datos = datos.iloc[0:0]

if variables_seleccionadas:
    datos = datos[datos["Variable"].isin(variables_seleccionadas)]
else:
    datos = datos.iloc[0:0]

if "Nombre del Departamento" in datos.columns and departamentos_seleccionados:
    datos = datos[
        datos["Nombre del Departamento"].astype(str).isin(
            departamentos_seleccionados
        )
    ]

if datos.empty:
    st.warning("No hay registros para los filtros seleccionados.")
    st.stop()

# =========================================================
# 5. INDICADORES PRINCIPALES
# =========================================================

st.header("📊 Indicadores generales")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Registros analizados", f"{len(datos):,}")
col2.metric("Años consultados", datos["Año"].nunique())
col3.metric("Variables ambientales", datos["Variable"].nunique())
col4.metric("Concentración promedio", f"{datos['Promedio'].mean():.2f}")

st.caption(
    "La concentración promedio corresponde a la media de los registros "
    "incluidos en los filtros seleccionados. Las unidades dependen de "
    "la variable ambiental."
)

# =========================================================
# 6. EVOLUCIÓN ANUAL DE CONTAMINANTES
# =========================================================

st.header("📈 Evolución anual de las concentraciones")

evolucion = (
    datos.groupby(["Año", "Variable"], as_index=False)
    .agg(
        Concentracion=("Promedio", "mean"),
        Cantidad_registros=("Promedio", "count")
    )
)

fig_evolucion = px.line(
    evolucion,
    x="Año",
    y="Concentracion",
    color="Variable",
    markers=True,
    title="Evolución anual de las concentraciones promedio",
    labels={
        "Año": "Año",
        "Concentracion": "Concentración promedio",
        "Variable": "Contaminante"
    },
    template="plotly_white"
)

fig_evolucion.update_layout(hovermode="x unified")
st.plotly_chart(fig_evolucion, use_container_width=True)

# =========================================================
# 7. COMPARACIÓN DE CONTAMINANTES
# =========================================================

st.header("⚖️ Comparación entre contaminantes")

comparacion = (
    datos.groupby("Variable", as_index=False)
    .agg(
        Concentracion_promedio=("Promedio", "mean"),
        Mediana=("Promedio", "median"),
        Registros=("Promedio", "count")
    )
)

fig_comparacion = px.bar(
    comparacion,
    x="Variable",
    y="Concentracion_promedio",
    color="Variable",
    text_auto=".2f",
    title="Concentración promedio por variable ambiental",
    labels={
        "Variable": "Contaminante o variable",
        "Concentracion_promedio": "Concentración promedio"
    },
    template="plotly_white"
)

st.plotly_chart(fig_comparacion, use_container_width=True)

st.dataframe(
    comparacion.round(2),
    use_container_width=True,
    hide_index=True
)

# =========================================================
# 8. DISTRIBUCIÓN DE LOS REGISTROS
# =========================================================

st.header("📍 Distribución territorial de los registros")

if "Nombre del Departamento" in datos.columns:
    distribucion = (
        datos.groupby("Nombre del Departamento")
        .size()
        .reset_index(name="Cantidad de registros")
        .sort_values("Cantidad de registros", ascending=False)
    )

    fig_departamentos = px.bar(
        distribucion.head(15),
        x="Cantidad de registros",
        y="Nombre del Departamento",
        orientation="h",
        title="15 departamentos con mayor cantidad de registros",
        labels={"Nombre del Departamento": "Departamento"},
        template="plotly_white"
    )

    fig_departamentos.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_departamentos, use_container_width=True)

else:
    st.info("El archivo no contiene la columna de departamento.")

# =========================================================
# 9. TIPO DE ESTACIÓN
# =========================================================

st.header("📡 Tipo de estación de monitoreo")

if "Tipo de Estación" in datos.columns:
    estaciones = (
        datos["Tipo de Estación"]
        .fillna("No especificado")
        .value_counts()
        .reset_index()
    )
    estaciones.columns = ["Tipo de estación", "Cantidad"]

    fig_estaciones = px.pie(
        estaciones,
        names="Tipo de estación",
        values="Cantidad",
        hole=0.45,
        title="Distribución por tipo de estación",
        template="plotly_white"
    )

    st.plotly_chart(fig_estaciones, use_container_width=True)

# =========================================================
# 10. DISTRIBUCIÓN DE CONCENTRACIONES
# =========================================================

st.header("📦 Distribución de las concentraciones")

fig_cajas = px.box(
    datos,
    x="Variable",
    y="Promedio",
    color="Variable",
    points="outliers",
    title="Distribución y valores extremos por variable",
    labels={
        "Variable": "Contaminante",
        "Promedio": "Concentración promedio"
    },
    template="plotly_white"
)

st.plotly_chart(fig_cajas, use_container_width=True)

# =========================================================
# 11. TABLA DE DATOS
# =========================================================

st.header("📋 Consulta de registros")

columnas_mostrar = [
    c for c in [
        "Año", "Variable", "Promedio", "Unidades",
        "Nombre del Departamento", "Nombre del Municipio",
        "Estación", "Tipo de Estación"
    ] if c in datos.columns
]

st.dataframe(
    datos[columnas_mostrar].sort_values(
        ["Año", "Variable"]
    ),
    use_container_width=True,
    hide_index=True
)

# Descargar datos filtrados
csv_descarga = datos.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="⬇️ Descargar datos filtrados",
    data=csv_descarga,
    file_name="datos_calidad_aire_filtrados.csv",
    mime="text/csv"
)

# =========================================================
# 12. INTERPRETACIÓN Y ALCANCE
# =========================================================

st.header("🧭 Lectura de los resultados")

st.markdown("""
Este dashboard facilita la exploración de los registros de calidad del aire
mediante filtros temporales, territoriales y por variable ambiental.

Las gráficas permiten identificar tendencias, diferencias entre variables,
concentraciones observadas y distribución de los registros de monitoreo.

**Consideración metodológica:** la cantidad de registros por departamento
o contaminante no equivale necesariamente a una mayor contaminación.
Asimismo, las concentraciones de variables diferentes deben interpretarse
teniendo en cuenta sus unidades y criterios de medición.
""")

st.divider()

st.caption(
    "Proyecto académico | Análisis de datos de calidad del aire en Colombia"
)
