
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import re
import unicodedata
from pathlib import Path

# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Calidad del Aire | Colombia",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)

ARCHIVO = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"

# Fondo fotográfico de ciudad
FONDO = (
    "https://images.unsplash.com/photo-1519501025264-65ba15a82390"
    "?auto=format&fit=crop&w=2000&q=85"
)

# ============================================================
# 2. DISEÑO VISUAL
# ============================================================

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background:
        linear-gradient(rgba(3, 19, 31, 0.91), rgba(3, 19, 31, 0.94)),
        url("{FONDO}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: #ffffff;
}}

[data-testid="stHeader"] {{
    background: rgba(3, 19, 31, 0.75);
}}

[data-testid="stSidebar"] {{
    background: rgba(3, 22, 35, 0.97);
    border-right: 1px solid #24566a;
}}

[data-testid="stSidebar"] * {{
    color: #ffffff !important;
}}

h1, h2, h3, h4, p, label, span, li {{
    color: #ffffff;
}}

.hero {{
    background: linear-gradient(120deg, rgba(5, 35, 53, .96),
    rgba(10, 66, 76, .91));
    border: 1px solid rgba(48, 211, 195, .55);
    border-radius: 22px;
    padding: 35px;
    margin: 20px 0 28px 0;
    box-shadow: 0 10px 35px rgba(0,0,0,.25);
}}

.hero-kicker {{
    color: #43e6d1;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
}}

.hero h1 {{
    font-size: 34px;
    font-weight: 800;
    margin: 22px 0 15px 0;
    color: #ffffff;
}}

.hero p {{
    color: #e4f3fa;
    font-size: 14px;
    line-height: 1.8;
}}

.kpi {{
    background: rgba(8, 39, 55, .93);
    border: 1px solid #226174;
    border-radius: 17px;
    padding: 19px;
    min-height: 105px;
}}

.kpi-label {{
    font-size: 11px;
    color: #b9d8e5;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}}

.kpi-value {{
    font-size: 29px;
    color: #ffffff;
    font-weight: 800;
    margin-top: 8px;
}}

.section-title {{
    color: #ffffff;
    font-size: 23px;
    font-weight: 800;
    margin: 25px 0 14px 0;
}}

div[data-baseweb="select"] > div {{
    background-color: #f4f7fa !important;
    color: #142b3a !important;
    border-radius: 9px !important;
}}

div[data-baseweb="select"] input {{
    color: #142b3a !important;
}}

div[data-baseweb="select"] span {{
    color: #142b3a !important;
}}

[data-baseweb="popover"] {{
    background-color: #f4f7fa !important;
}}

[data-baseweb="menu"] {{
    background-color: #f4f7fa !important;
}}

[data-baseweb="menu"] * {{
    color: #142b3a !important;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 20px;
    border-bottom: 1px solid #527080;
}}

.stTabs [data-baseweb="tab"] {{
    color: #ffffff !important;
    font-weight: 700;
}}

.stTabs [aria-selected="true"] {{
    color: #45e6d2 !important;
}}

[data-testid="stDataFrame"] {{
    background: rgba(8, 32, 47, .95);
    border-radius: 12px;
}}

div[data-testid="stAlert"] {{
    border-radius: 12px;
}}

.stDownloadButton button {{
    background: #087f8c;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}}

.stDownloadButton button:hover {{
    background: #10a99e;
    color: white;
}}

.footer {{
    text-align: center;
    color: #b7d0dc;
    font-size: 11px;
    padding: 25px;
    border-top: 1px solid #36566a;
    margin-top: 35px;
}}
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. FUNCIONES DE LIMPIEZA
# ============================================================

def limpiar_texto(valor):
    if pd.isna(valor):
        return "No especificado"
    texto = str(valor).strip()
    texto = re.sub(r"\s+", " ", texto)
    if texto.lower() in ["", "nan", "none", "null"]:
        return "No especificado"
    return texto

def normalizar_departamento(valor):
    texto = limpiar_texto(valor)
    if texto == "No especificado":
        return texto
    return texto.title()

def normalizar_municipio(valor):
    texto = limpiar_texto(valor)
    if texto == "No especificado":
        return texto
    return texto.title()

def normalizar_autoridad(valor):
    texto = limpiar_texto(valor)
    if texto == "No especificado":
        return texto
    return texto.upper()

def normalizar_variable(valor):
    texto = limpiar_texto(valor)
    if texto == "No especificado":
        return texto
    # Conserva la nomenclatura técnica original de las variables
    return texto.upper() if texto.upper() in [
        "PM10", "PM2.5", "SO2", "NO2", "NO", "CO", "O3", "PST", "RUVB"
    ] else texto

def convertir_numero(serie):
    texto = serie.astype(str).str.strip()
    texto = texto.str.replace(",", ".", regex=False)
    texto = texto.replace(["nan", "None", ""], np.nan)
    return pd.to_numeric(texto, errors="coerce")

# ============================================================
# 4. CARGA DEL ARCHIVO
# ============================================================

@st.cache_data
def cargar_datos():
    carpeta = Path(__file__).parent
    ruta = carpeta / ARCHIVO

    if not ruta.exists():
        archivos = list(carpeta.glob("*.csv"))
        if not archivos:
            raise FileNotFoundError(
                "No se encontró ningún archivo CSV en el repositorio."
            )
        ruta = archivos[0]

    datos = pd.read_csv(
        ruta,
        encoding="utf-8-sig",
        low_memory=False
    )

    datos.columns = datos.columns.str.strip()

    # Normalización de categorías
    if "Nombre del Departamento" in datos.columns:
        datos["Nombre del Departamento"] = (
            datos["Nombre del Departamento"].apply(normalizar_departamento)
        )

    if "Nombre del Municipio" in datos.columns:
        datos["Nombre del Municipio"] = (
            datos["Nombre del Municipio"].apply(normalizar_municipio)
        )

    if "Autoridad Ambiental" in datos.columns:
        datos["Autoridad Ambiental"] = (
            datos["Autoridad Ambiental"].apply(normalizar_autoridad)
        )

    if "Variable" in datos.columns:
        datos["Variable"] = datos["Variable"].apply(normalizar_variable)

    if "Tipo de Estación" in datos.columns:
        datos["Tipo de Estación"] = (
            datos["Tipo de Estación"]
            .apply(limpiar_texto)
            .replace({
                "fija": "Fija",
                "FIJA": "Fija",
                "indicativa": "Indicativa",
                "INDICATIVA": "Indicativa"
            })
        )

    # Conversión de campos numéricos
    for columna in [
        "Año", "Promedio", "Suma", "Latitud", "Longitud",
        "Tiempo de exposición (horas)", "Días de excedencias",
        "Excedencias limite actual",
        "Porcentaje excedencias limite actual",
        "Representatividad Temporal",
        "Código del Departamento", "Código del Municipio"
    ]:
        if columna in datos.columns:
            datos[columna] = convertir_numero(datos[columna])

    return datos

try:
    df = cargar_datos()
except Exception as error:
    st.error(f"Error al cargar los datos: {error}")
    st.stop()

# ============================================================
# 5. VERIFICACIÓN DE COLUMNAS
# ============================================================

columnas_requeridas = [
    "Año", "Variable", "Promedio",
    "Nombre del Departamento"
]

faltantes = [c for c in columnas_requeridas if c not in df.columns]

if faltantes:
    st.error(f"El CSV no contiene estas columnas necesarias: {faltantes}")
    st.stop()

df = df.dropna(subset=["Año", "Promedio"]).copy()
df["Año"] = df["Año"].astype(int)

# ============================================================
# 6. FILTROS
# ============================================================

st.sidebar.markdown("## 🔎 Filtros de consulta")
st.sidebar.write("Personalice los criterios para explorar la información ambiental de Colombia.")

anios = sorted(df["Año"].dropna().unique().tolist())
variables = sorted(df["Variable"].dropna().unique().tolist())
departamentos = sorted(df["Nombre del Departamento"].dropna().unique().tolist())

tipos = (
    sorted(df["Tipo de Estación"].dropna().unique().tolist())
    if "Tipo de Estación" in df.columns else []
)

autoridades = (
    sorted(df["Autoridad Ambiental"].dropna().unique().tolist())
    if "Autoridad Ambiental" in df.columns else []
)

sel_anios = st.sidebar.multiselect(
    "Seleccione los años",
    options=anios,
    default=anios,
    format_func=lambda x: str(x)
)

sel_variables = st.sidebar.multiselect(
    "Contaminantes y variables",
    options=variables,
    default=variables
)

sel_departamentos = st.sidebar.multiselect(
    "Departamentos",
    options=departamentos,
    default=departamentos
)

sel_tipos = st.sidebar.multiselect(
    "Tipo de estación",
    options=tipos,
    default=tipos
) if tipos else []

sel_autoridades = st.sidebar.multiselect(
    "Autoridad ambiental",
    options=autoridades,
    default=autoridades
) if autoridades else []

# Aplicación de filtros
datos = df.copy()

if sel_anios:
    datos = datos[datos["Año"].isin(sel_anios)]
else:
    datos = datos.iloc[0:0]

if sel_variables:
    datos = datos[datos["Variable"].isin(sel_variables)]
else:
    datos = datos.iloc[0:0]

if sel_departamentos:
    datos = datos[
        datos["Nombre del Departamento"].isin(sel_departamentos)
    ]
else:
    datos = datos.iloc[0:0]

if sel_tipos and "Tipo de Estación" in datos.columns:
    datos = datos[datos["Tipo de Estación"].isin(sel_tipos)]

if sel_autoridades and "Autoridad Ambiental" in datos.columns:
    datos = datos[datos["Autoridad Ambiental"].isin(sel_autoridades)]

# ============================================================
# 7. CONFIGURACIÓN DE GRÁFICOS
# ============================================================

def configurar_grafico(fig, altura=430):
    fig.update_layout(
        template="plotly_dark",
        height=altura,
        paper_bgcolor="rgba(5,20,32,0.20)",
        plot_bgcolor="rgba(5,20,32,0.25)",
        font=dict(
            family="Inter, Arial",
            color="#FFFFFF",
            size=12
        ),
        title_font=dict(color="#FFFFFF", size=18),
        legend=dict(
            font=dict(color="#FFFFFF"),
            bgcolor="rgba(4,22,35,0.65)"
        ),
        margin=dict(l=25, r=25, t=60, b=45),
        hoverlabel=dict(
            bgcolor="#102d40",
            font_color="white"
        )
    )

    fig.update_xaxes(
        color="#FFFFFF",
        title_font=dict(color="#FFFFFF"),
        tickfont=dict(color="#FFFFFF"),
        gridcolor="rgba(210,235,245,0.15)",
        zerolinecolor="rgba(255,255,255,0.2)"
    )

    fig.update_yaxes(
        color="#FFFFFF",
        title_font=dict(color="#FFFFFF"),
        tickfont=dict(color="#FFFFFF"),
        gridcolor="rgba(210,235,245,0.15)",
        zerolinecolor="rgba(255,255,255,0.2)"
    )

    return fig

# ============================================================
# 8. ENCABEZADO
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-kicker">OBSERVATORIO AMBIENTAL · COLOMBIA</div>
    <h1>🌎 Calidad del Aire en Colombia</h1>
    <p>
    Dashboard interactivo para explorar indicadores de contaminación
    atmosférica, comparar variables ambientales y consultar patrones
    temporales y territoriales a partir de registros de monitoreo.
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# 9. INDICADORES GENERALES
# ============================================================

st.markdown('<div class="section-title">📊 Indicadores generales</div>',
            unsafe_allow_html=True)

if datos.empty:
    st.warning("No existen registros para los filtros seleccionados.")
    st.stop()

registros = len(datos)
cantidad_anios = datos["Año"].nunique()
cantidad_variables = datos["Variable"].nunique()
promedio_general = datos["Promedio"].mean()

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi">
    <div class="kpi-label">Registros analizados</div>
    <div class="kpi-value">{registros:,}</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi">
    <div class="kpi-label">Años consultados</div>
    <div class="kpi-value">{cantidad_anios}</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi">
    <div class="kpi-label">Variables ambientales</div>
    <div class="kpi-value">{cantidad_variables}</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi">
    <div class="kpi-label">Concentración promedio</div>
    <div class="kpi-value">{promedio_general:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

st.caption(
    "La concentración promedio corresponde a la media de los registros "
    "incluidos en los filtros seleccionados. Las unidades dependen de "
    "cada variable ambiental."
)

# ============================================================
# 10. PESTAÑAS DEL DASHBOARD
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Tendencias",
    "⚖️ Comparaciones",
    "🗺️ Territorio",
    "🔬 Estaciones",
    "📋 Registros"
])

# ------------------------------------------------------------
# PESTAÑA 1: TENDENCIAS
# ------------------------------------------------------------

with tab1:
    st.markdown("### Evolución anual de las concentraciones")

    anual = (
        datos.groupby(["Año", "Variable"], as_index=False)
        .agg(
            Concentracion=("Promedio", "mean"),
            Registros=("Promedio", "count")
        )
    )

    if not anual.empty:
        fig = px.line(
            anual,
            x="Año",
            y="Concentracion",
            color="Variable",
            markers=True,
            hover_data=["Registros"],
            labels={
                "Año": "Año",
                "Concentracion": "Concentración promedio",
                "Variable": "Contaminante"
            }
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=7))
        st.plotly_chart(configurar_grafico(fig), use_container_width=True)

    st.markdown("### Cantidad de registros por año")

    por_anio = (
        datos.groupby("Año")
        .size()
        .reset_index(name="Registros")
        .sort_values("Año")
    )

    fig = px.bar(
        por_anio,
        x="Año",
        y="Registros",
        text="Registros",
        labels={"Registros": "Cantidad de registros"}
    )
    fig.update_traces(
        marker_color="#16A6D1",
        textfont_color="white"
    )
    st.plotly_chart(configurar_grafico(fig, 350), use_container_width=True)

# ------------------------------------------------------------
# PESTAÑA 2: COMPARACIONES
# ------------------------------------------------------------

with tab2:
    st.markdown("### Comparación entre variables ambientales")

    resumen = (
        datos.groupby("Variable")["Promedio"]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .reset_index()
    )

    resumen.columns = [
        "Variable", "Cantidad de registros", "Media",
        "Mediana", "Desviación estándar", "Mínimo", "Máximo"
    ]

    st.dataframe(
        resumen.round(2),
        use_container_width=True,
        hide_index=True
    )

    fig = px.box(
        datos,
        x="Variable",
        y="Promedio",
        color="Variable",
        points="outliers",
        labels={
            "Variable": "Variable ambiental",
            "Promedio": "Concentración promedio"
        }
    )
    st.plotly_chart(configurar_grafico(fig, 450), use_container_width=True)

    st.markdown("### Distribución de registros por variable")

    conteo = (
        datos["Variable"].value_counts()
        .rename_axis("Variable")
        .reset_index(name="Cantidad")
    )

    fig = px.bar(
        conteo,
        x="Variable",
        y="Cantidad",
        color="Variable",
        text="Cantidad"
    )
    fig.update_traces(textfont_color="white")
    st.plotly_chart(configurar_grafico(fig, 380), use_container_width=True)

# ------------------------------------------------------------
# PESTAÑA 3: TERRITORIO
# ------------------------------------------------------------

with tab3:
    st.markdown("### Registros por departamento")

    if "Nombre del Departamento" in datos.columns:
        distribucion = (
            datos.groupby("Nombre del Departamento")
            .size()
            .reset_index(name="Registros")
            .sort_values("Registros", ascending=True)
        )

        fig = px.bar(
            distribucion.tail(20),
            x="Registros",
            y="Nombre del Departamento",
            orientation="h",
            text="Registros",
            labels={
                "Registros": "Cantidad de registros",
                "Nombre del Departamento": "Departamento"
            }
        )
        fig.update_traces(
            marker_color="#087BC1",
            textfont_color="white"
        )
        st.plotly_chart(configurar_grafico(fig, 550), use_container_width=True)

    st.markdown("### Ubicación de los registros de monitoreo")

    if {"Latitud", "Longitud"}.issubset(datos.columns):
        puntos = datos.dropna(subset=["Latitud", "Longitud"]).copy()

        puntos = puntos[
            puntos["Latitud"].between(-5, 15)
            & puntos["Longitud"].between(-82, -65)
        ]

        if not puntos.empty:
            fig = px.scatter_mapbox(
                puntos,
                lat="Latitud",
                lon="Longitud",
                color="Variable",
                hover_name="Estación" if "Estación" in puntos.columns else None,
                hover_data=["Año", "Promedio"],
                zoom=4,
                height=520
            )
            fig.update_layout(
                mapbox_style="carto-darkmatter",
                mapbox_center={"lat": 4.5, "lon": -73.5}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay coordenadas válidas para mostrar en el mapa.")
    else:
        st.info("El archivo no contiene columnas de coordenadas.")

# ------------------------------------------------------------
# PESTAÑA 4: ESTACIONES
# ------------------------------------------------------------

with tab4:
    st.markdown("### Distribución por tipo de estación")

    if "Tipo de Estación" in datos.columns:
        estaciones = (
            datos["Tipo de Estación"]
            .value_counts()
            .reset_index()
        )
        estaciones.columns = ["Tipo de Estación", "Cantidad"]

        fig = px.pie(
            estaciones,
            names="Tipo de Estación",
            values="Cantidad",
            hole=0.48
        )
        st.plotly_chart(configurar_grafico(fig, 400), use_container_width=True)

    st.markdown("### Registros por autoridad ambiental")

    if "Autoridad Ambiental" in datos.columns:
        autoridad = (
            datos["Autoridad Ambiental"]
            .value_counts()
            .head(20)
            .reset_index()
        )
        autoridad.columns = ["Autoridad ambiental", "Registros"]
        autoridad = autoridad.sort_values("Registros")

        fig = px.bar(
            autoridad,
            x="Registros",
            y="Autoridad ambiental",
            orientation="h",
            text="Registros"
        )
        fig.update_traces(
            marker_color="#079CBA",
            textfont_color="white"
        )
        st.plotly_chart(configurar_grafico(fig, 500), use_container_width=True)

# ------------------------------------------------------------
# PESTAÑA 5: REGISTROS
# ------------------------------------------------------------

with tab5:
    st.markdown("### Consulta de registros")

    columnas_mostrar = [
        "Año", "Variable", "Promedio", "Unidades",
        "Nombre del Departamento", "Nombre del Municipio",
        "Estación", "Tipo de Estación", "Autoridad Ambiental"
    ]

    columnas_mostrar = [
        c for c in columnas_mostrar if c in datos.columns
    ]

    tabla = datos[columnas_mostrar].copy()

    st.dataframe(
        tabla.sort_values(["Año", "Variable"]),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="⬇️ Descargar datos filtrados en CSV",
        data=datos.to_csv(index=False).encode("utf-8-sig"),
        file_name="datos_calidad_aire_filtrados.csv",
        mime="text/csv"
    )

# ============================================================
# 11. ALCANCE E INTERPRETACIÓN
# ============================================================

st.markdown("---")

with st.expander("ℹ️ Alcance e interpretación del dashboard"):
    st.markdown("""
    Esta herramienta facilita la exploración de registros mediante
    filtros temporales, territoriales y por variable ambiental.

    Las gráficas permiten identificar tendencias, diferencias entre
    variables y distribución de los registros de monitoreo.

    **Consideraciones para la interpretación:**

    - La cantidad de registros por departamento o contaminante no
      equivale necesariamente a una mayor contaminación.
    - Las concentraciones de variables diferentes deben interpretarse
      considerando sus unidades y criterios de medición.
    - Los resultados dependen de los filtros seleccionados y de la
      disponibilidad de información en el conjunto de datos.
    - Este dashboard tiene fines académicos y de exploración de datos.
    """)

st.markdown("""
<div class="footer">
PROYECTO ACADÉMICO · ANÁLISIS DE DATOS DE CALIDAD DEL AIRE EN COLOMBIA
<br>
Exploración de información ambiental · 2011–2025
</div>
""", unsafe_allow_html=True)


