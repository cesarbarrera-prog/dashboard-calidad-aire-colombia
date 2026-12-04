
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================================
# 1. CONFIGURACIÓN GENERAL
# ==========================================================

st.set_page_config(
    page_title="Observatorio Ambiental | Colombia",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)

ARCHIVO_URL = (
    "https://raw.githubusercontent.com/"
    "cesarbarrera-prog/dashboard-calidad-aire-colombia/"
    "main/Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"
)

AZUL = "#0878D1"
TURQUESA = "#43DBC8"
BLANCO = "#FFFFFF"
FONDO = "#071C2B"
PANEL = "#0B2939"

# ==========================================================
# 2. DISEÑO VISUAL GENERAL
# ==========================================================

st.markdown("""
<style>
    /* Fondo general */
    .stApp {
        background:
            radial-gradient(circle at 85% 10%,
            rgba(16, 86, 105, 0.28), transparent 35%),
            linear-gradient(135deg, #061725 0%, #0A2939 55%, #061725 100%);
        color: #FFFFFF !important;
    }

    /* Área principal */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Textos y títulos */
    h1, h2, h3, h4, h5, h6,
    p, label, span, li,
    [data-testid="stMarkdownContainer"] {
        color: #FFFFFF;
    }

    h1, h2, h3 {
        font-weight: 750 !important;
        letter-spacing: -0.4px;
    }

    /* Barra lateral */
    [data-testid="stSidebar"] {
        background: rgba(5, 23, 36, 0.98);
        border-right: 1px solid rgba(67, 219, 200, 0.30);
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    /* Contenedores de indicadores */
    div[data-testid="stMetric"] {
        background: rgba(11, 41, 57, 0.90);
        border: 1px solid rgba(67, 219, 200, 0.30);
        border-radius: 15px;
        padding: 18px;
        box-shadow: 0 5px 18px rgba(0,0,0,0.18);
    }

    div[data-testid="stMetric"] label {
        color: #B8D4DF !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-weight: 800;
    }

    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        color: #43DBC8 !important;
    }

    /* Desplegables */
    [data-testid="stExpander"] {
        background: rgba(8, 32, 48, 0.96) !important;
        border: 1px solid rgba(67, 219, 200, 0.45) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span {
        background: #082030 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }

    [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background: #082030 !important;
    }

    /* Alertas y recuadros informativos */
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlert"] > div > div {
        background: #0B2939 !important;
        background-color: #0B2939 !important;
        border: 1px solid rgba(67, 219, 200, 0.35) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
    }

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #FFFFFF !important;
    }

    /* Pestañas */
    [data-testid="stTabs"] button {
        color: #FFFFFF !important;
        font-weight: 650;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #43DBC8 !important;
        border-bottom-color: #43DBC8 !important;
    }

    /* Selectores y campos */
    [data-baseweb="select"] > div {
        background-color: #102F40 !important;
        border-color: rgba(67, 219, 200, 0.35) !important;
    }

    [data-baseweb="select"] * {
        color: #FFFFFF !important;
    }

    input, textarea {
        color: #FFFFFF !important;
        background-color: #102F40 !important;
    }

    /* Tabla */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(67, 219, 200, 0.25);
        border-radius: 10px;
    }

    /* Botones */
    .stDownloadButton button,
    .stButton button {
        background: #0878D1 !important;
        color: #FFFFFF !important;
        border: 1px solid #43DBC8 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
    }

    .stDownloadButton button:hover,
    .stButton button:hover {
        background: #075FA6 !important;
        border-color: #FFFFFF !important;
    }

    /* Texto secundario */
    .texto-secundario {
        color: #C6DCE5 !important;
        font-size: 14px;
        line-height: 1.7;
    }

    .etiqueta {
        color: #43DBC8 !important;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* Separadores */
    hr {
        border-color: rgba(67, 219, 200, 0.25);
    }
</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. CARGA Y PREPARACIÓN DE DATOS
# ==========================================================

@st.cache_data(show_spinner="Cargando información ambiental...")
def cargar_datos():
    datos = pd.read_csv(ARCHIVO_URL, low_memory=False)

    datos.columns = datos.columns.astype(str).str.strip()

    # Normalización del año
    if "Año" in datos.columns:
        datos["Año"] = (
            datos["Año"].astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
        )
        datos["Año"] = pd.to_numeric(
            datos["Año"], errors="coerce"
        )

    # Conversión de variables numéricas
    columnas_numericas = [
        "Promedio",
        "Suma",
        "No. de datos",
        "Latitud",
        "Longitud",
        "Excedencias limite actual",
        "Porcentaje excedencias limite actual",
        "Días de excedencias",
        "Representatividad Temporal"
    ]

    for columna in columnas_numericas:
        if columna in datos.columns:
            datos[columna] = pd.to_numeric(
                datos[columna], errors="coerce"
            )

    # Limpieza de variables de texto
    columnas_texto = [
        "Variable",
        "Nombre del Departamento",
        "Nombre del Municipio",
        "Autoridad Ambiental",
        "Tipo de Estación",
        "Estación"
    ]

    for columna in columnas_texto:
        if columna in datos.columns:
            datos[columna] = (
                datos[columna].astype("string").str.strip()
            )

    return datos


try:
    df = cargar_datos()
except Exception as error:
    st.error(
        "No fue posible cargar el CSV desde GitHub. "
        "Verifique que el archivo esté en la rama main "
        "y que su nombre coincida con la dirección configurada."
    )
    st.code(str(error))
    st.stop()


# ==========================================================
# 4. VALIDACIÓN DE COLUMNAS
# ==========================================================

columnas_requeridas = [
    "Año", "Variable", "Promedio",
    "Nombre del Departamento"
]

faltantes = [
    columna for columna in columnas_requeridas
    if columna not in df.columns
]

if faltantes:
    st.error(
        "El CSV no contiene las columnas necesarias: "
        + ", ".join(faltantes)
    )
    st.stop()

# Eliminar filas sin datos esenciales para los análisis
df = df.dropna(
    subset=["Año", "Variable", "Promedio"]
).copy()

df["Año"] = df["Año"].astype(int)

if "Tipo de Estación" in df.columns:
    df["Tipo de Estación"] = (
        df["Tipo de Estación"].fillna("No especificado")
    )

# ==========================================================
# 5. FILTROS LATERALES
# ==========================================================

st.sidebar.markdown("## 🔎 Filtros de consulta")
st.sidebar.markdown(
    "Personalice los criterios para explorar "
    "la información ambiental de Colombia."
)

anios_disponibles = sorted(df["Año"].dropna().unique().tolist())

variables_disponibles = sorted(
    df["Variable"].dropna().unique().tolist()
)

departamentos_disponibles = sorted(
    df["Nombre del Departamento"].dropna().unique().tolist()
)

tipos_disponibles = (
    sorted(df["Tipo de Estación"].dropna().unique().tolist())
    if "Tipo de Estación" in df.columns else []
)

anios_seleccionados = st.sidebar.multiselect(
    "Seleccione los años",
    options=anios_disponibles,
    default=anios_disponibles
)

variables_seleccionadas = st.sidebar.multiselect(
    "Contaminantes y variables",
    options=variables_disponibles,
    default=[
        variable for variable in ["PM10", "PM2.5"]
        if variable in variables_disponibles
    ] or variables_disponibles
)

departamentos_seleccionados = st.sidebar.multiselect(
    "Departamentos",
    options=departamentos_disponibles,
    default=departamentos_disponibles
)

tipos_seleccionados = []

if tipos_disponibles:
    tipos_seleccionados = st.sidebar.multiselect(
        "Tipo de estación",
        options=tipos_disponibles,
        default=tipos_disponibles
    )

# ==========================================================
# 6. APLICACIÓN DE FILTROS
# ==========================================================

datos = df.copy()

if anios_seleccionados:
    datos = datos[
        datos["Año"].isin(anios_seleccionados)
    ]

if variables_seleccionadas:
    datos = datos[
        datos["Variable"].isin(variables_seleccionadas)
    ]
else:
    datos = datos.iloc[0:0]

if departamentos_seleccionados:
    datos = datos[
        datos["Nombre del Departamento"].isin(
            departamentos_seleccionados
        )
    ]
else:
    datos = datos.iloc[0:0]

if tipos_disponibles:
    if tipos_seleccionados:
        datos = datos[
            datos["Tipo de Estación"].isin(tipos_seleccionados)
        ]
    else:
        datos = datos.iloc[0:0]

# ==========================================================
# 7. ENCABEZADO
# ==========================================================

st.markdown("""
<div style="
    background: linear-gradient(120deg,
    rgba(8,32,48,0.96), rgba(12,65,78,0.92));
    border: 1px solid rgba(67,219,200,0.40);
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
">
    <div class="etiqueta">
        OBSERVATORIO AMBIENTAL · COLOMBIA
    </div>
    <h1 style="
        color: #FFFFFF;
        font-size: 36px;
        margin-top: 18px;
        margin-bottom: 12px;
    ">
        🌎 Calidad del Aire en Colombia
    </h1>
    <p class="texto-secundario">
        Dashboard interactivo para explorar indicadores de
        contaminación atmosférica, comparar variables ambientales
        y consultar patrones temporales y territoriales a partir
        de registros de monitoreo.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================================
# 8. INDICADORES GENERALES
# ==========================================================

st.markdown("## 📊 Indicadores generales")

if datos.empty:
    st.warning(
        "No hay registros disponibles para los filtros seleccionados. "
        "Modifique los criterios de consulta."
    )
    st.stop()

total_registros = len(datos)
total_anios = datos["Año"].nunique()
total_variables = datos["Variable"].nunique()
concentracion_media = datos["Promedio"].mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Registros analizados",
        f"{total_registros:,}"
    )

with col2:
    st.metric(
        "Años consultados",
        total_anios
    )

with col3:
    st.metric(
        "Variables ambientales",
        total_variables
    )

with col4:
    st.metric(
        "Concentración promedio",
        f"{concentracion_media:.2f}"
    )

st.caption(
    "La concentración promedio corresponde a la media de los "
    "registros incluidos en los filtros seleccionados. "
    "Las unidades dependen de la variable ambiental."
)

st.markdown("---")


# ==========================================================
# 9. FUNCIÓN DE ESTILO PARA TODAS LAS GRÁFICAS
# ==========================================================

def aplicar_estilo_grafica(fig, altura=430):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=altura,
        font=dict(
            family="Arial",
            size=12,
            color="#FFFFFF"
        ),
        title_font=dict(
            family="Arial",
            size=19,
            color="#FFFFFF"
        ),
        xaxis=dict(
            color="#FFFFFF",
            tickfont=dict(color="#FFFFFF", size=11),
            title_font=dict(color="#FFFFFF", size=13),
            gridcolor="rgba(255,255,255,0.13)",
            linecolor="rgba(255,255,255,0.35)",
            zerolinecolor="rgba(255,255,255,0.25)"
        ),
        yaxis=dict(
            color="#FFFFFF",
            tickfont=dict(color="#FFFFFF", size=11),
            title_font=dict(color="#FFFFFF", size=13),
            gridcolor="rgba(255,255,255,0.13)",
            linecolor="rgba(255,255,255,0.35)",
            zerolinecolor="rgba(255,255,255,0.25)"
        ),
        legend=dict(
            font=dict(color="#FFFFFF", size=11),
            bgcolor="rgba(8,32,48,0.65)",
            bordercolor="rgba(67,219,200,0.25)"
        ),
        hoverlabel=dict(
            bgcolor="#0B2939",
            font=dict(color="#FFFFFF", size=12),
            bordercolor="#43DBC8"
        ),
        margin=dict(l=45, r=25, t=55, b=45)
    )

    fig.update_annotations(
        font=dict(color="#FFFFFF")
    )

    return fig


# ==========================================================
# 10. PESTAÑAS DE ANÁLISIS
# ==========================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Tendencias",
    "⚖️ Comparaciones",
    "🗺️ Territorio",
    "🔬 Estaciones",
    "📋 Registros"
])


# ==========================================================
# PESTAÑA 1. EVOLUCIÓN ANUAL
# ==========================================================

with tab1:

    st.markdown("### Evolución anual de las concentraciones")

    evolucion = (
        datos.groupby(["Año", "Variable"], as_index=False)
        .agg(
            Concentracion=("Promedio", "mean"),
            Cantidad_registros=("Promedio", "count")
        )
    )

    if not evolucion.empty:
        fig = px.line(
            evolucion,
            x="Año",
            y="Concentracion",
            color="Variable",
            markers=True,
            color_discrete_sequence=[
                "#0878D1", "#72C7FF", "#43DBC8",
                "#F4B942", "#E879F9", "#F97373"
            ],
            hover_data={
                "Año": True,
                "Variable": True,
                "Concentracion": ":.2f",
                "Cantidad_registros": True
            },
            labels={
                "Año": "Año",
                "Concentracion": "Concentración promedio",
                "Variable": "Contaminante"
            }
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=7)
        )

        fig.update_layout(
            title="Evolución anual de las concentraciones",
            xaxis_title="Año",
            yaxis_title="Concentración promedio (según unidad)",
            hovermode="x unified"
        )

        fig = aplicar_estilo_grafica(fig, 430)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Cantidad de registros por año")

    registros_anuales = (
        datos.groupby("Año")
        .size()
        .reset_index(name="Registros")
    )

    fig = px.bar(
        registros_anuales,
        x="Año",
        y="Registros",
        text="Registros",
        color_discrete_sequence=[AZUL],
        labels={
            "Año": "Año",
            "Registros": "Cantidad de registros"
        }
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(color="#FFFFFF")
    )

    fig.update_layout(
        title="Distribución de registros por año",
        showlegend=False
    )

    fig = aplicar_estilo_grafica(fig, 380)
    st.plotly_chart(fig, use_container_width=True)


# ==========================================================
# PESTAÑA 2. COMPARACIÓN DE VARIABLES
# ==========================================================

with tab2:

    st.markdown("### Comparación de contaminantes")

    comparacion = (
        datos.groupby("Variable", as_index=False)
        .agg(
            Registros=("Promedio", "count"),
            Concentracion_media=("Promedio", "mean"),
            Mediana=("Promedio", "median"),
            Maximo=("Promedio", "max")
        )
        .sort_values("Registros", ascending=False)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            comparacion,
            x="Variable",
            y="Registros",
            text="Registros",
            color="Variable",
            color_discrete_sequence=[
                "#0878D1", "#43DBC8", "#F4B942",
                "#E879F9", "#72C7FF", "#F97373"
            ],
            labels={
                "Variable": "Contaminante",
                "Registros": "Cantidad de registros"
            }
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(color="#FFFFFF")
        )

        fig.update_layout(
            title="Cantidad de registros por variable",
            showlegend=False
        )

        fig = aplicar_estilo_grafica(fig, 400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.box(
            datos,
            x="Variable",
            y="Promedio",
            color="Variable",
            points="outliers",
            color_discrete_sequence=[
                "#0878D1", "#43DBC8", "#F4B942",
                "#E879F9", "#72C7FF", "#F97373"
            ],
            labels={
                "Variable": "Contaminante",
                "Promedio": "Concentración promedio"
            }
        )

        fig.update_layout(
            title="Distribución de las concentraciones",
            showlegend=False
        )

        fig = aplicar_estilo_grafica(fig, 400)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Resumen estadístico por variable")

    resumen = comparacion.rename(columns={
        "Variable": "Contaminante",
        "Registros": "Cantidad de registros",
        "Concentracion_media": "Concentración media",
        "Mediana": "Mediana",
        "Maximo": "Valor máximo"
    })

    st.dataframe(
        resumen.round(2),
        use_container_width=True,
        hide_index=True
    )


# ==========================================================
# PESTAÑA 3. ANÁLISIS TERRITORIAL
# ==========================================================

with tab3:

    st.markdown("### Registros por departamento")

    distribucion = (
        datos.groupby("Nombre del Departamento")
        .size()
        .reset_index(name="Registros")
        .sort_values("Registros", ascending=False)
    )

    fig = px.bar(
        distribucion.head(20).sort_values("Registros"),
        x="Registros",
        y="Nombre del Departamento",
        orientation="h",
        text="Registros",
        color_discrete_sequence=[AZUL],
        labels={
            "Registros": "Cantidad de registros",
            "Nombre del Departamento": "Departamento"
        }
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(color="#FFFFFF")
    )

    fig.update_layout(
        title="Registros por departamento",
        showlegend=False
    )

    fig = aplicar_estilo_grafica(fig, 600)
    st.plotly_chart(fig, use_container_width=True)

    if "Latitud" in datos.columns and "Longitud" in datos.columns:

        st.markdown("### Ubicación geográfica de los registros")

        puntos = datos.dropna(
            subset=["Latitud", "Longitud"]
        ).copy()

        puntos = puntos[
            puntos["Latitud"].between(-5, 14)
            & puntos["Longitud"].between(-83, -65)
        ]

        if not puntos.empty:

            columnas_hover = [
                columna for columna in [
                    "Estación",
                    "Nombre del Departamento",
                    "Nombre del Municipio",
                    "Variable",
                    "Promedio",
                    "Año"
                ]
                if columna in puntos.columns
            ]

            mapa = px.scatter_geo(
                puntos,
                lat="Latitud",
                lon="Longitud",
                color="Variable",
                hover_name=(
                    "Estación" if "Estación" in puntos.columns
                    else None
                ),
                hover_data=columnas_hover,
                color_discrete_sequence=[
                    "#43DBC8", "#0878D1", "#F4B942",
                    "#E879F9", "#72C7FF"
                ],
                projection="natural earth",
                scope="south america",
                labels={
                    "Latitud": "Latitud",
                    "Longitud": "Longitud",
                    "Variable": "Variable ambiental"
                }
            )

            mapa.update_geos(
                center=dict(lat=4.5, lon=-73.5),
                lataxis_range=[-5, 14],
                lonaxis_range=[-83, -65],
                showland=True,
                landcolor="#163B4B",
                showocean=True,
                oceancolor="#071C2B",
                showcountries=True,
                countrycolor="#FFFFFF",
                showcoastlines=True,
                coastlinecolor="#72C7FF"
            )

            mapa.update_layout(
                title="Distribución geográfica de estaciones",
                geo=dict(bgcolor="rgba(0,0,0,0)")
            )

            mapa = aplicar_estilo_grafica(mapa, 550)
            st.plotly_chart(mapa, use_container_width=True)

            st.caption(
                "Se representan los registros que cuentan con "
                "coordenadas geográficas válidas. Varios registros "
                "pueden corresponder a una misma estación."
            )

        else:
            st.info(
                "No hay coordenadas válidas para los filtros actuales."
            )


# ==========================================================
# PESTAÑA 4. ESTACIONES DE MONITOREO
# ==========================================================

with tab4:

    st.markdown("### Distribución por tipo de estación")

    if "Tipo de Estación" in datos.columns:

        estaciones = (
            datos["Tipo de Estación"]
            .fillna("No especificado")
            .value_counts()
            .reset_index()
        )

        estaciones.columns = ["Tipo de estación", "Cantidad"]

        fig = px.pie(
            estaciones,
            names="Tipo de estación",
            values="Cantidad",
            hole=0.55,
            color_discrete_sequence=[
                "#0878D1", "#43DBC8", "#F4B942"
            ]
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont=dict(color="#FFFFFF", size=12)
        )

        fig.update_layout(
            title="Participación por tipo de estación",
            showlegend=True
        )

        fig = aplicar_estilo_grafica(fig, 420)
        st.plotly_chart(fig, use_container_width=True)

    if "Autoridad Ambiental" in datos.columns:

        st.markdown("### Registros por autoridad ambiental")

        autoridad = (
            datos.groupby("Autoridad Ambiental")
            .size()
            .reset_index(name="Registros")
            .sort_values("Registros", ascending=False)
        )

        fig = px.bar(
            autoridad.head(20).sort_values("Registros"),
            x="Registros",
            y="Autoridad Ambiental",
            orientation="h",
            text="Registros",
            color_discrete_sequence=[AZUL],
            labels={
                "Registros": "Cantidad de registros",
                "Autoridad Ambiental": "Autoridad ambiental"
            }
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(color="#FFFFFF")
        )

        fig.update_layout(
            title="Registros por autoridad ambiental",
            showlegend=False
        )

        fig = aplicar_estilo_grafica(fig, 570)
        st.plotly_chart(fig, use_container_width=True)


# ==========================================================
# PESTAÑA 5. CONSULTA Y DESCARGA DE REGISTROS
# ==========================================================

with tab5:

    st.markdown("### Consulta de registros")

    columnas_mostrar = [
        columna for columna in [
            "Año",
            "Variable",
            "Promedio",
            "Unidades",
            "Nombre del Departamento",
            "Nombre del Municipio",
            "Estación",
            "Autoridad Ambiental",
            "Tipo de Estación",
            "Latitud",
            "Longitud"
        ]
        if columna in datos.columns
    ]

    tabla = datos[columnas_mostrar].sort_values(
        ["Año", "Variable"]
    )

    st.write(
        f"Se encontraron **{len(tabla):,} registros** "
        "con los criterios seleccionados."
    )

    st.dataframe(
        tabla,
        use_container_width=True,
        hide_index=True
    )

    archivo_csv = tabla.to_csv(
        index=False,
        encoding="utf-8-sig"
    )

    st.download_button(
        label="⬇️ Descargar datos filtrados en CSV",
        data=archivo_csv,
        file_name="datos_calidad_aire_filtrados.csv",
        mime="text/csv"
    )


# ==========================================================
# 11. ALCANCE E INTERPRETACIÓN
# ==========================================================

st.markdown("---")

with st.expander(
    "ℹ️ Alcance e interpretación del dashboard",
    expanded=False
):

    st.markdown("""
    Esta herramienta facilita la exploración de registros mediante
    filtros temporales, territoriales y por variable ambiental.
    Las gráficas permiten identificar tendencias, diferencias entre
    variables y distribución de los registros de monitoreo.
    """)

    st.info(
        "La cantidad de registros por departamento o contaminante "
        "no equivale necesariamente a una mayor contaminación. "
        "Las concentraciones de variables diferentes deben "
        "interpretarse considerando sus unidades y criterios de medición."
    )

# ==========================================================
# 12. PIE DE PÁGINA
# ==========================================================

st.markdown("---")

st.markdown("""
<div style="
    text-align: center;
    padding: 18px;
    color: #B8D4DF;
">
    <div style="
        color: #43DBC8;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
    ">
        PROYECTO ACADÉMICO
    </div>
    <p style="color: #FFFFFF; margin-top: 8px;">
        Análisis de datos de calidad del aire en Colombia
    </p>
    <p style="font-size: 12px; color: #B8D4DF;">
        Dashboard interactivo desarrollado con Python,
        Streamlit y Plotly.
    </p>
</div>
""", unsafe_allow_html=True)

