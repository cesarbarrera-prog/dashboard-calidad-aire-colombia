
import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# 1. CONFIGURACION GENERAL
# ============================================================

st.set_page_config(
    page_title="Calidad del Aire | Colombia",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)

ARCHIVO = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"

# ============================================================
# 2. DISENO VISUAL
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --texto: #edf6f7;
    --suave: #b7cbd0;
    --turquesa: #43dbc8;
    --borde: rgba(190, 225, 230, .18);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
      linear-gradient(115deg, rgba(4, 18, 29, .96), rgba(7, 34, 47, .91)),
      url('https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=2200&q=85');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #071926, #0a2b36);
    border-right: 1px solid var(--borde);
}

[data-testid="stSidebar"] * {
    color: var(--texto);
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, p, label {
    color: var(--texto);
}

h1 {
    font-weight: 800;
    letter-spacing: -1.2px;
}

h2, h3 {
    font-weight: 700;
}

.hero {
    padding: 2.1rem 2.3rem;
    border: 1px solid var(--borde);
    border-radius: 24px;
    background: linear-gradient(120deg, rgba(7, 29, 42, .96), rgba(15, 68, 75, .82));
    box-shadow: 0 18px 55px rgba(0, 0, 0, .23);
    margin-bottom: 1.5rem;
}

.eyebrow {
    color: var(--turquesa);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: .76rem;
    font-weight: 800;
}

.hero h1 {
    margin: .45rem 0;
    font-size: clamp(2rem, 4vw, 3.2rem);
}

.hero p {
    color: #c5d7db;
    font-size: 1rem;
    max-width: 900px;
    margin: 0;
}

.kpi {
    background: linear-gradient(145deg, rgba(15, 46, 60, .97), rgba(10, 31, 44, .94));
    border: 1px solid var(--borde);
    border-radius: 18px;
    padding: 1.15rem 1.25rem;
    min-height: 125px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, .16);
}

.kpi-label {
    color: #b7cbd0;
    font-size: .76rem;
    font-weight: 800;
    letter-spacing: .5px;
}

.kpi-value {
    color: white;
    font-size: 1.9rem;
    font-weight: 800;
    margin-top: .4rem;
}

.kpi-note {
    color: var(--turquesa);
    font-size: .76rem;
    margin-top: .15rem;
}

div[data-testid="stTabs"] button {
    border-radius: 12px 12px 0 0;
    font-weight: 700;
}

.stButton button, .stDownloadButton button {
    border-radius: 12px;
    border: 1px solid rgba(67, 219, 200, .5);
    background: linear-gradient(90deg, #087e83, #176e9c);
    color: white;
    font-weight: 700;
}

[data-testid="stDataFrame"],
[data-testid="stPlotlyChart"] {
    border: 1px solid var(--borde);
    border-radius: 14px;
    overflow: hidden;
}

hr {
    border-color: var(--borde);
}

/* TITULOS BLANCOS PARA FONDO OSCURO */

h1, h2, h3, h4,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stTabs"] button {
    color: #FFFFFF !important;
}

/* TITULO PRINCIPAL */
.hero h1 {
    color: #FFFFFF !important;
}

/* TITULOS DE SECCIONES */
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    font-weight: 750 !important;
    letter-spacing: -0.4px;
}

/* TEXTO SECUNDARIO */
[data-testid="stMarkdownContainer"] p {
    color: #D5E6EB;
}

/* ACENTOS TURQUESA */
.eyebrow,
.kpi-note {
    color: #43DBC8 !important;
}

/* CORRECCIÓN DEL DESPLEGABLE: ALCANCE E INTERPRETACIÓN */

[data-testid="stExpander"] {
    background: rgba(8, 32, 48, 0.94) !important;
    border: 1px solid rgba(67, 219, 200, 0.45) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* Encabezado del desplegable */
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    background: rgba(8, 32, 48, 0.98) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Contenido interior */
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: rgba(8, 32, 48, 0.94) !important;
    color: #FFFFFF !important;
}

/* Texto de la explicación */
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
    color: #E5F2F5 !important;
    line-height: 1.7 !important;
}

/* Recuadro informativo */
[data-testid="stAlert"] {
    background: rgba(20, 65, 78, 0.85) !important;
    border: 1px solid rgba(67, 219, 200, 0.4) !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #FFFFFF !important;
}

/* ==========================================
   CORRECCIÓN DE RECUADROS Y TEXTOS
   ========================================== */

/* Fondo del desplegable */
[data-testid="stExpander"] {
    background: rgba(8, 32, 48, 0.96) !important;
    border: 1px solid rgba(67, 219, 200, 0.45) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* Encabezado */
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    background: #082030 !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Interior del desplegable */
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: #082030 !important;
    color: #FFFFFF !important;
}

/* Eliminar fondos blancos de alertas */
[data-testid="stExpander"] [data-testid="stAlert"],
[data-testid="stExpander"] [data-testid="stAlert"] > div,
[data-testid="stExpander"] [data-testid="stAlert"] > div > div {
    background: #0B2939 !important;
    background-color: #0B2939 !important;
    border: none !important;
    box-shadow: none !important;
    color: #FFFFFF !important;
}

/* Texto informativo */
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
[data-testid="stExpander"] [data-testid="stAlert"] p,
[data-testid="stExpander"] [data-testid="stAlert"] span {
    color: #FFFFFF !important;
    line-height: 1.7 !important;
}

/* Borde turquesa */
[data-testid="stExpander"] [data-testid="stAlert"] {
    border: 1px solid rgba(67, 219, 200, 0.35) !important;
    border-radius: 10px !important;
}

# ==========================================
# PERSONALIZACIÓN DE GRÁFICAS PLOTLY
# ==========================================

f.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",

    font=dict(
        color="#FFFFFF",
        family="Arial",
        size=12
    ),

    title_font=dict(
        color="#FFFFFF",
        size=20
    ),

    xaxis=dict(
        title_font=dict(color="#FFFFFF", size=13),
        tickfont=dict(color="#FFFFFF", size=11),
        gridcolor="rgba(255,255,255,0.15)",
        zerolinecolor="rgba(255,255,255,0.25)"
    ),

    yaxis=dict(
        title_font=dict(color="#FFFFFF", size=13),
        tickfont=dict(color="#FFFFFF", size=11),
        gridcolor="rgba(255,255,255,0.12)"
    ),

    hoverlabel=dict(
        bgcolor="#123B4A",
        font_color="#FFFFFF",
        bordercolor="#43DBC8"
    ),

    legend=dict(
        font=dict(color="#FFFFFF")
    ),

    margin=dict(l=20, r=20, t=45, b=35)
)

st.plotly_chart(f, use_container_width=True)
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. FUNCION PARA CONVERTIR DATOS NUMERICOS
# ============================================================

def convertir_numero(valor):
    if pd.isna(valor):
        return np.nan

    texto = str(valor).strip().replace("\u00a0", "").replace(" ", "")

    if texto.lower() in {"", "nan", "none", "null", "-"}:
        return np.nan

    if "," in texto and "." in texto:
        texto = texto.replace(",", "")
    elif "," in texto:
        texto = texto.replace(",", ".")

    coincidencia = re.search(
        r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?",
        texto
    )

    return float(coincidencia.group()) if coincidencia else np.nan


# ============================================================
# 4. CARGA DE DATOS
# ============================================================

@st.cache_data(show_spinner="Cargando y preparando los datos...")
def cargar_datos(nombre_archivo):

    ruta = Path(__file__).resolve().parent / nombre_archivo

    if not ruta.exists():
        disponibles = [
            p.name for p in Path(__file__).resolve().parent.glob("*.csv")
        ]

        raise FileNotFoundError(
            f"No se encontró el archivo {nombre_archivo}. "
            f"CSV disponibles: {disponibles}"
        )

    datos = None
    errores = []

    for codificacion in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            datos = pd.read_csv(
                ruta,
                encoding=codificacion,
                low_memory=False
            )
            break
        except Exception as exc:
            errores.append(str(exc))

    if datos is None:
        raise ValueError(
            "No fue posible leer el CSV: " + " | ".join(errores)
        )

    datos.columns = datos.columns.astype(str).str.strip()

    columnas_numericas = [
        "Latitud",
        "Longitud",
        "Promedio",
        "Suma",
        "No. de datos",
        "Representatividad Temporal",
        "Excedencias limite actual",
        "Porcentaje excedencias limite actual",
        "Mediana",
        "Percentil 98",
        "Máximo",
        "Mínimo",
        "Días de excedencias",
        "Código del Departamento",
        "Código del Municipio",
        "Tiempo de exposición (horas)"
    ]

    for columna in columnas_numericas:
        if columna in datos.columns:
            datos[columna] = datos[columna].map(convertir_numero)

    if "Año" in datos.columns:
        datos["Año"] = (
            datos["Año"]
            .astype(str)
            .str.replace(",", "", regex=False)
            .str.replace(r"\.0$", "", regex=True)
        )

        datos["Año"] = pd.to_numeric(
            datos["Año"],
            errors="coerce"
        )

    columnas_texto = [
        "Variable",
        "Nombre del Departamento",
        "Nombre del Municipio",
        "Tipo de Estación"
    ]

    for columna in columnas_texto:
        if columna in datos.columns:
            datos[columna] = (
                datos[columna].astype("string").str.strip()
            )

    return datos


# ============================================================
# 5. EJECUTAR CARGA
# ============================================================

try:
    df = cargar_datos(ARCHIVO)

except Exception as error:
    st.error(f"No fue posible cargar los datos: {error}")

    st.info(
        "Compruebe que el CSV esté en el repositorio de GitHub, "
        "junto a app.py, y que el nombre coincida exactamente."
    )

    st.stop()


columnas_requeridas = ["Año", "Variable", "Promedio"]

columnas_ausentes = [
    col for col in columnas_requeridas
    if col not in df.columns
]

if columnas_ausentes:
    st.error(
        f"El CSV no contiene estas columnas: {columnas_ausentes}"
    )
    st.stop()

df = df.dropna(subset=columnas_requeridas).copy()

df["Año"] = df["Año"].astype(int)

df["Variable"] = (
    df["Variable"].astype(str).str.strip().str.upper()
)

# ============================================================
# 6. ENCABEZADO PRINCIPAL
# ============================================================

st.markdown("""
<div class="hero">
    <div class="eyebrow">Observatorio ambiental · Colombia</div>
    <h1>🌎 Calidad del Aire en Colombia</h1>
    <p>
        Dashboard interactivo para explorar indicadores de
        contaminación atmosférica, comparar variables ambientales
        y consultar patrones temporales y territoriales a partir
        de registros de monitoreo.
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# 7. FILTROS LATERALES
# ============================================================

st.sidebar.markdown("## 🎛️ Filtros de consulta")

st.sidebar.caption(
    "Seleccione los criterios para personalizar el análisis."
)

anios_disponibles = sorted(
    df["Año"].dropna().unique().tolist()
)

variables_disponibles = sorted(
    df["Variable"].dropna().unique().tolist()
)

variables_prioritarias = [
    v for v in ["PM10", "PM2.5"]
    if v in variables_disponibles
]

anios_sel = st.sidebar.multiselect(
    "Seleccione los años",
    anios_disponibles,
    default=anios_disponibles
)

default_variables = (
    variables_prioritarias
    if variables_prioritarias
    else variables_disponibles
)

variables_sel = st.sidebar.multiselect(
    "Contaminantes y variables",
    variables_disponibles,
    default=default_variables
)

if "Nombre del Departamento" in df.columns:

    departamentos_disponibles = sorted(
        df["Nombre del Departamento"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    departamentos_sel = st.sidebar.multiselect(
        "Departamentos",
        departamentos_disponibles,
        default=departamentos_disponibles
    )

else:
    departamentos_sel = []

if "Tipo de Estación" in df.columns:

    tipos_disponibles = sorted(
        df["Tipo de Estación"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    tipos_sel = st.sidebar.multiselect(
        "Tipo de estación",
        tipos_disponibles,
        default=tipos_disponibles
    )

else:
    tipos_sel = []

# ============================================================
# 8. APLICAR FILTROS
# ============================================================

datos = df.copy()

datos = (
    datos[datos["Año"].isin(anios_sel)]
    if anios_sel else datos.iloc[0:0]
)

datos = (
    datos[datos["Variable"].isin(variables_sel)]
    if variables_sel else datos.iloc[0:0]
)

if "Nombre del Departamento" in datos.columns:
    datos = (
        datos[
            datos["Nombre del Departamento"]
            .astype(str)
            .isin(departamentos_sel)
        ]
        if departamentos_sel else datos.iloc[0:0]
    )

if "Tipo de Estación" in datos.columns:
    datos = (
        datos[
            datos["Tipo de Estación"]
            .astype(str)
            .isin(tipos_sel)
        ]
        if tipos_sel else datos.iloc[0:0]
    )

st.sidebar.divider()

st.sidebar.caption(
    f"Registros válidos en la base: {len(df):,}"
)

st.sidebar.caption(
    f"Registros según filtros: {len(datos):,}"
)

if datos.empty:
    st.warning(
        "No hay registros para los filtros seleccionados. "
        "Modifique los criterios de consulta."
    )
    st.stop()

# ============================================================
# 9. INDICADORES GENERALES
# ============================================================

st.markdown("## 📊 Indicadores generales")

indicadores = st.columns(4)

resumen_kpi = [
    (
        "REGISTROS ANALIZADOS",
        f"{len(datos):,}",
        "Filas incluidas en la consulta"
    ),
    (
        "AÑOS CONSULTADOS",
        f"{datos['Año'].nunique():,}",
        f"{datos['Año'].min()} – {datos['Año'].max()}"
    ),
    (
        "VARIABLES AMBIENTALES",
        f"{datos['Variable'].nunique():,}",
        "En la selección actual"
    ),
    (
        "CONCENTRACIÓN PROMEDIO",
        f"{datos['Promedio'].mean():.2f}",
        "Media de los registros filtrados"
    )
]

for contenedor, (etiqueta, valor, nota) in zip(
    indicadores,
    resumen_kpi
):
    contenedor.markdown(
        f'<div class="kpi">'
        f'<div class="kpi-label">{etiqueta}</div>'
        f'<div class="kpi-value">{valor}</div>'
        f'<div class="kpi-note">{nota}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

st.caption(
    "La concentración promedio corresponde a la media de los "
    "registros incluidos en los filtros. Las unidades dependen "
    "de la variable ambiental."
)

# ============================================================
# 10. ESTILO DE GRAFICOS
# ============================================================

TEMA_GRAFICOS = {
    "template": "plotly_dark",
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {
        "family": "Inter",
        "color": "#edf6f7"
    },
    "margin": {
        "l": 25,
        "r": 20,
        "t": 65,
        "b": 30
    },
    "legend": {
        "orientation": "h",
        "y": 1.12,
        "x": 0
    }
}

# ============================================================
# 11. PESTANAS INTERACTIVAS
# ============================================================

tendencias, comparaciones, territorio, estaciones, registros = st.tabs(
    [
        "📈 Tendencias",
        "⚖️ Comparaciones",
        "🗺️ Territorio",
        "📡 Estaciones",
        "📋 Registros"
    ]
)

# ============================================================
# PESTAÑA 1: TENDENCIAS
# ============================================================

with tendencias:

    st.markdown("### Evolución anual de las concentraciones")

    evolucion = (
        datos.groupby(
            ["Año", "Variable"],
            as_index=False
        )
        .agg(
            Concentracion_promedio=("Promedio", "mean"),
            Cantidad_registros=("Promedio", "count")
        )
    )

    figura = px.line(
        evolucion,
        x="Año",
        y="Concentracion_promedio",
        color="Variable",
        markers=True,
        hover_data={
            "Cantidad_registros": True
        },
        labels={
            "Año": "Año",
            "Concentracion_promedio": "Concentración promedio",
            "Variable": "Contaminante"
        }
    )

    figura.update_traces(
        line=dict(width=3),
        marker=dict(size=8)
    )

    figura.update_layout(
        **TEMA_GRAFICOS,
        hovermode="x unified"
    )

    st.plotly_chart(
        figura,
        use_container_width=True
    )

    st.markdown("### Cantidad de registros por año")

    registros_anuales = (
        datos.groupby("Año")
        .size()
        .reset_index(name="Cantidad de registros")
    )

    figura_anual = px.bar(
        registros_anuales,
        x="Año",
        y="Cantidad de registros",
        text_auto=True
    )

    figura_anual.update_layout(**TEMA_GRAFICOS)

    st.plotly_chart(
        figura_anual,
        use_container_width=True
    )

# ============================================================
# PESTAÑA 2: COMPARACIONES
# ============================================================

with comparaciones:

    st.markdown(
        "### Comparación de concentraciones por variable"
    )

    resumen_variables = (
        datos.groupby("Variable", as_index=False)
        .agg(
            Concentracion_promedio=("Promedio", "mean"),
            Mediana=("Promedio", "median"),
            Registros=("Promedio", "count")
        )
    )

    figura_comparacion = px.bar(
        resumen_variables,
        x="Variable",
        y="Concentracion_promedio",
        color="Variable",
        text_auto=".2f",
        labels={
            "Variable": "Variable ambiental",
            "Concentracion_promedio": "Concentración promedio"
        }
    )

    figura_comparacion.update_layout(
        **TEMA_GRAFICOS,
        showlegend=False
    )

    st.plotly_chart(
        figura_comparacion,
        use_container_width=True
    )

    st.dataframe(
        resumen_variables.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.markdown(
        "### Distribución de las concentraciones y valores extremos"
    )

    figura_caja = px.box(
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

    figura_caja.update_layout(
        **TEMA_GRAFICOS,
        showlegend=False
    )

    st.plotly_chart(
        figura_caja,
        use_container_width=True
    )

    st.caption(
        "Las comparaciones entre variables diferentes deben "
        "interpretarse considerando sus unidades y criterios de medición."
    )

# ============================================================
# PESTAÑA 3: TERRITORIO
# ============================================================

with territorio:

    st.markdown(
        "### Distribución de registros por departamento"
    )

    if "Nombre del Departamento" in datos.columns:

        distribucion = (
            datos.groupby("Nombre del Departamento")
            .size()
            .reset_index(name="Registros")
            .sort_values(
                "Registros",
                ascending=False
            )
            .head(15)
        )

        figura_deptos = px.bar(
            distribucion,
            x="Registros",
            y="Nombre del Departamento",
            orientation="h",
            text_auto=True,
            labels={
                "Nombre del Departamento": "Departamento"
            }
        )

        figura_deptos.update_layout(
            **TEMA_GRAFICOS,
            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            figura_deptos,
            use_container_width=True
        )

    if {"Latitud", "Longitud"}.issubset(datos.columns):

        puntos = datos.dropna(
            subset=["Latitud", "Longitud"]
        )

        if not puntos.empty:

            st.markdown(
                "### Ubicación de los registros de monitoreo"
            )

            mapa = puntos[
                ["Latitud", "Longitud"]
            ].rename(
                columns={
                    "Latitud": "lat",
                    "Longitud": "lon"
                }
            )

            st.map(
                mapa,
                use_container_width=True
            )

            st.caption(
                "Cada punto representa un registro con coordenadas "
                "disponibles. Algunos puntos pueden superponerse."
            )

        else:
            st.info(
                "No hay coordenadas válidas para representar en el mapa."
            )

    else:
        st.info(
            "El archivo no contiene las columnas de latitud y longitud."
        )

# ============================================================
# PESTAÑA 4: ESTACIONES
# ============================================================

with estaciones:

    st.markdown(
        "### Tipo de estación de monitoreo"
    )

    if "Tipo de Estación" in datos.columns:

        distribucion_estaciones = (
            datos["Tipo de Estación"]
            .fillna("No especificado")
            .value_counts()
            .rename_axis("Tipo de estación")
            .reset_index(name="Cantidad")
        )

        figura_estaciones = px.pie(
            distribucion_estaciones,
            names="Tipo de estación",
            values="Cantidad",
            hole=0.62,
            color_discrete_sequence=[
                "#43dbc8",
                "#72a7ff",
                "#f5b85b",
                "#c28cff"
            ]
        )

        figura_estaciones.update_layout(
            **TEMA_GRAFICOS
        )

        st.plotly_chart(
            figura_estaciones,
            use_container_width=True
        )

        st.dataframe(
            distribucion_estaciones,
            use_container_width=True,
            hide_index=True
        )

    if "Autoridad Ambiental" in datos.columns:

        st.markdown(
            "### Registros por autoridad ambiental"
        )

        por_autoridad = (
            datos["Autoridad Ambiental"]
            .fillna("No especificada")
            .value_counts()
            .head(15)
            .reset_index()
        )

        por_autoridad.columns = [
            "Autoridad ambiental",
            "Registros"
        ]

        figura_autoridad = px.bar(
            por_autoridad,
            x="Registros",
            y="Autoridad ambiental",
            orientation="h",
            text_auto=True
        )

        figura_autoridad.update_layout(
            **TEMA_GRAFICOS,
            yaxis={
                "categoryorder": "total ascending"
            }
        )

        st.plotly_chart(
            figura_autoridad,
            use_container_width=True
        )

# ============================================================
# PESTAÑA 5: REGISTROS
# ============================================================

with registros:

    st.markdown("### Consulta de registros")

    columnas_visibles = [
        "Año",
        "Variable",
        "Promedio",
        "Unidades",
        "Nombre del Departamento",
        "Nombre del Municipio",
        "Estación",
        "Tipo de Estación",
        "Autoridad Ambiental"
    ]

    columnas_visibles = [
        col for col in columnas_visibles
        if col in datos.columns
    ]

    tabla = datos[columnas_visibles].sort_values(
        [
            c for c in ["Año", "Variable"]
            if c in columnas_visibles
        ]
    )

    st.dataframe(
        tabla,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Descargar datos filtrados",
        data=datos.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="datos_calidad_aire_filtrados.csv",
        mime="text/csv"
    )

# ============================================================
# 12. NOTAS Y PIE DE PAGINA
# ============================================================

st.markdown("---")

with st.expander(
    "ℹ️ Alcance e interpretación del dashboard"
):

    st.write(
        "Esta herramienta facilita la exploración de registros "
        "mediante filtros temporales, territoriales y por variable "
        "ambiental. Las gráficas permiten identificar tendencias, "
        "diferencias entre variables y distribución de los registros "
        "de monitoreo."
    )

    st.info(
        "La cantidad de registros por departamento o contaminante "
        "no equivale necesariamente a una mayor contaminación. "
        "Las concentraciones de variables diferentes deben "
        "interpretarse considerando sus unidades y criterios de medición."
    )

st.markdown(
    '<div style="text-align:center;color:#a8bdc5;'
    'padding:1.2rem 0 .5rem;">'
    'PROYECTO ACADÉMICO · ANÁLISIS DE DATOS DE CALIDAD DEL AIRE EN COLOMBIA'
    '</div>',
    unsafe_allow_html=True
)

