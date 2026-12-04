import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# CONFIGURACIÓN GENERAL
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Calidad del Aire | Colombia",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# El CSV debe estar en la misma carpeta que este archivo app.py.
ARCHIVO = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"

# -----------------------------------------------------------------------------
# DISEÑO VISUAL
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    :root {
        --texto: #edf6f7;
        --suave: #b7cbd0;
        --turquesa: #43dbc8;
        --borde: rgba(190, 225, 230, .18);
    }
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp {
        background:
          linear-gradient(115deg, rgba(4, 18, 29, .96), rgba(7, 34, 47, .91)),
          url('https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=2200&q=85');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(7, 25, 38, .99), rgba(10, 43, 54, .98));
        border-right: 1px solid var(--borde);
    }
    [data-testid="stSidebar"] * { color: var(--texto); }
    .block-container { max-width: 1500px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3, p, label { color: var(--texto); }
    h1 { font-weight: 800; letter-spacing: -1.2px; }
    h2, h3 { font-weight: 700; }
    .hero {
        padding: 2.1rem 2.3rem;
        border: 1px solid var(--borde);
        border-radius: 24px;
        background: linear-gradient(120deg, rgba(7, 29, 42, .96), rgba(15, 68, 75, .82));
        box-shadow: 0 18px 55px rgba(0, 0, 0, .23);
        margin-bottom: 1.5rem;
    }
    .eyebrow { color: var(--turquesa); text-transform: uppercase; letter-spacing: 2px; font-size: .76rem; font-weight: 800; }
    .hero h1 { margin: .45rem 0; font-size: clamp(2rem, 4vw, 3.2rem); }
    .hero p { color: #c5d7db; font-size: 1rem; max-width: 900px; margin: 0; }
    .kpi {
        background: linear-gradient(145deg, rgba(15, 46, 60, .97), rgba(10, 31, 44, .94));
        border: 1px solid var(--borde); border-radius: 18px;
        padding: 1.15rem 1.25rem; min-height: 125px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, .16);
    }
    .kpi-label { color: #b7cbd0; font-size: .76rem; font-weight: 800; letter-spacing: .5px; }
    .kpi-value { color: white; font-size: 1.9rem; font-weight: 800; margin-top: .4rem; }
    .kpi-note { color: var(--turquesa); font-size: .76rem; margin-top: .15rem; }
    div[data-testid="stTabs"] button { border-radius: 12px 12px 0 0; font-weight: 700; }
    .stButton button, .stDownloadButton button {
        border-radius: 12px; border: 1px solid rgba(67, 219, 200, .5);
        background: linear-gradient(90deg, #087e83, #176e9c); color: white; font-weight: 700;
    }
    [data-testid="stDataFrame"], [data-testid="stPlotlyChart"] { border: 1px solid var(--borde); border-radius: 14px; overflow: hidden; }
    hr { border-color: var(--borde); }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# CARGA Y PREPARACIÓN DE DATOS
# -----------------------------------------------------------------------------
def convertir_numero(valor):
    """Convierte números guardados como texto, incluidos separadores de miles."""
    if pd.isna(valor):
        return np.nan
    texto = str(valor).strip().replace("\u00a0", "").replace(" ", "")
    if texto.lower() in {"", "nan", "none", "null", "-"}:
        return np.nan
