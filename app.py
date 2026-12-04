st.set_page_config(page_title="Calidad del Aire | Colombia", page_icon="🌎", layout="wide", initial_sidebar_state="expanded")
ARCHIVO = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261204.csv"
import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import re
from pathlib import Path
@st.cache_data
def cargar_datos():
    ruta=Path(__file__).parent/ARCHIVO
    if not ruta.exists(): raise FileNotFoundError(f"No se encontró el archivo: {ARCHIVO}")
    errores=[]
    for encoding in ["utf-8","latin-1","cp1252"]:
        try:
            data=pd.read_csv(ruta,encoding=encoding,sep=None,engine="python"); break
        except Exception as exc: errores.append(str(exc))
    else: raise ValueError("No fue posible leer el CSV. "+" | ".join(errores))
    data.columns=data.columns.str.strip()
    def convertir_numero(valor):
        if pd.isna(valor): return np.nan
        texto=str(valor).strip()
        if texto.lower() in ("","nan","none","null"): return np.nan
        texto=texto.replace(" ","")
        if "," in texto and "." not in texto: texto=texto.replace(",",".")
        coincidencia=re.search(r"[-+]?\d+(?:\.\d+)?",texto)
        return float(coincidencia.group()) if coincidencia else np.nan
    numericas=["Latitud","Longitud","Promedio","Suma","No. de datos","Representatividad Temporal","Excedencias limite actual","Porcentaje excedencias limite actual","Mediana","Percentil 98","Máximo","Mínimo","Días de excedencias","Código del Departamento","Código del Municipio"]
    for columna in numericas:
        if columna in data.columns: data[columna]=data[columna].apply(convertir_numero)
    if "Año" in data.columns:
        data["Año"]=pd.to_numeric(data["Año"].astype(str).str.replace(r"\D","",regex=True),errors="coerce")
    if "Variable" in data.columns: data["Variable"]=data["Variable"].astype(str).str.strip().str.upper()
    return data

try: df=cargar_datos()
except Exception as error: st.error(f"Error al cargar los datos: {error}"); st.stop()

requeridas=["Año","Variable","Promedio"]
faltantes=[c for c in requeridas if c not in df.columns]
if faltantes: st.error(f"Faltan columnas necesarias en el CSV: {faltantes}"); st.stop()
df=df.dropna(subset=["Año","Promedio","Variable"]).copy(); df["Año"]=df["Año"].astype(int)

st.markdown('''<div class="hero"><div class="eyebrow">Observatorio ambiental · Colombia</div><h1>🌎 Calidad del Aire en Colombia</h1><p>Explora indicadores de contaminación atmosférica, compara variables ambientales y consulta patrones temporales y territoriales a partir de los registros de monitoreo.</p></div>''',unsafe_allow_html=True)

# Filtros
st.sidebar.markdown("## 🎛️ Panel de consulta")
st.sidebar.caption("Personaliza el análisis seleccionando los criterios.")
anios=sorted(df["Año"].dropna().unique().tolist()); variables=sorted(df["Variable"].dropna().unique().tolist())
preferidas=[v for v in ["PM10","PM2.5"] if v in variables]
anios_sel=st.sidebar.multiselect("Periodo de análisis",anios,default=anios)
variables_sel=st.sidebar.multiselect("Contaminantes y variables",variables,default=preferidas if preferidas else variables)
if "Nombre del Departamento" in df.columns:
    departamentos=sorted(df["Nombre del Departamento"].dropna().astype(str).unique().tolist())
    departamentos_sel=st.sidebar.multiselect("Departamentos",departamentos,default=departamentos)
else: departamentos_sel=[]
if "Tipo de Estación" in df.columns:
    tipos=sorted(df["Tipo de Estación"].dropna().astype(str).unique().tolist())
    tipos_sel=st.sidebar.multiselect("Tipo de estación",tipos,default=tipos)
else: tipos_sel=[]

datos=df.copy()
datos=datos[datos["Año"].isin(anios_sel)] if anios_sel else datos.iloc[0:0]
datos=datos[datos["Variable"].isin(variables_sel)] if variables_sel else datos.iloc[0:0]
if "Nombre del Departamento" in datos.columns:
    datos=datos[datos["Nombre del Departamento"].astype(str).isin(departamentos_sel)] if departamentos_sel else datos.iloc[0:0]
if "Tipo de Estación" in datos.columns:
    datos=datos[datos["Tipo de Estación"].astype(str).isin(tipos_sel)] if tipos_sel else datos.iloc[0:0]
st.sidebar.divider(); st.sidebar.caption(f"Registros en la base: {len(df):,}"); st.sidebar.caption(f"Registros según filtros: {len(datos):,}")
if datos.empty: st.warning("No hay registros para los filtros seleccionados. Modifica los criterios de consulta."); st.stop()

# Indicadores
st.markdown("## 📊 Panorama general")
cols=st.columns(4)
items=[("REGISTROS ANALIZADOS",f"{len(datos):,}","Filas incluidas"),("AÑOS CONSULTADOS",f"{datos['Año'].nunique():,}",f"{datos['Año'].min()}–{datos['Año'].max()}"),("VARIABLES AMBIENTALES",f"{datos['Variable'].nunique():,}","En la selección"),("CONCENTRACIÓN PROMEDIO",f"{datos['Promedio'].mean():.2f}","Según filtros activos")]
for col,(label,value,note) in zip(cols,items):
    col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)
st.caption("La concentración promedio corresponde a la media de los registros filtrados. Las unidades dependen de cada variable ambiental.")

layout=dict(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(family="Inter",color="#eaf3f5"),margin=dict(l=20,r=20,t=65,b=25),legend=dict(orientation="h",y=1.12,x=0))
t1,t2,t3,t4,t5=st.tabs(["📈 Tendencias","⚖️ Comparaciones","🗺️ Territorio","📡 Estaciones","📋 Datos"])
with t1:
    st.markdown("### Evolución anual de las concentraciones")
    evolucion=datos.groupby(["Año","Variable"],as_index=False).agg(Concentracion=("Promedio","mean"),Registros=("Promedio","count"))
    fig=px.line(evolucion,x="Año",y="Concentracion",color="Variable",markers=True,hover_data=["Registros"],labels={"Año":"Año","Concentracion":"Concentración promedio","Variable":"Variable"})
    fig.update_traces(line=dict(width=3),marker=dict(size=8)); fig.update_layout(**layout,hovermode="x unified")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Registros por año")
    por_anio=datos.groupby("Año").size().reset_index(name="Registros")
    f=px.bar(por_anio,x="Año",y="Registros",text_auto=True); f.update_layout(**layout); st.plotly_chart(f,use_container_width=True)
with t2:
    st.markdown("### Comparación entre variables ambientales")
    comparacion=datos.groupby("Variable",as_index=False).agg(Concentracion_promedio=("Promedio","mean"),Mediana=("Promedio","median"),Registros=("Promedio","count"))
    f=px.bar(comparacion,x="Variable",y="Concentracion_promedio",color="Variable",text_auto=".2f",labels={"Variable":"Variable ambiental","Concentracion_promedio":"Concentración promedio"})
    f.update_layout(**layout,showlegend=False); st.plotly_chart(f,use_container_width=True); st.dataframe(comparacion.round(2),use_container_width=True,hide_index=True)
    st.markdown("### Distribución y valores extremos")
    f=px.box(datos,x="Variable",y="Promedio",color="Variable",points="outliers",labels={"Variable":"Variable","Promedio":"Concentración promedio"})
    f.update_layout(**layout,showlegend=False); st.plotly_chart(f,use_container_width=True)
    st.caption("Las comparaciones entre variables diferentes deben interpretarse teniendo en cuenta sus unidades y criterios de medición.")
with t3:
    st.markdown("### Registros por departamento")
    if "Nombre del Departamento" in datos.columns:
        distribucion=datos.groupby("Nombre del Departamento").size().reset_index(name="Registros").sort_values("Registros",ascending=False)
        f=px.bar(distribucion.head(15),x="Registros",y="Nombre del Departamento",orientation="h",text_auto=True,labels={"Nombre del Departamento":"Departamento"})
        f.update_layout(**layout,yaxis={"categoryorder":"total ascending"}); st.plotly_chart(f,use_container_width=True)
    if {"Latitud","Longitud"}.issubset(datos.columns):
        puntos=datos.dropna(subset=["Latitud","Longitud"])
        if not puntos.empty:
            st.markdown("### Ubicación de los registros de monitoreo")
            st.map(puntos.rename(columns={"Latitud":"lat","Longitud":"lon"})[["lat","lon"]],use_container_width=True)
            st.caption("Cada punto representa un registro con coordenadas disponibles; puntos cercanos pueden superponerse.")
        else: st.info("No hay coordenadas válidas para representar en el mapa.")
    else: st.info("El archivo no contiene las columnas de latitud y longitud.")
with t4:
    st.markdown("### Tipo de estación de monitoreo")
    if "Tipo de Estación" in datos.columns:
        estaciones=datos["Tipo de Estación"].fillna("No especificado").value_counts().rename_axis("Tipo de estación").reset_index(name="Cantidad")
        f=px.pie(estaciones,names="Tipo de estación",values="Cantidad",hole=.62,color_discrete_sequence=["#39d6c5","#72a7ff","#f5b85b"])
        f.update_layout(**layout); st.plotly_chart(f,use_container_width=True); st.dataframe(estaciones,use_container_width=True,hide_index=True)
with t5:
    st.markdown("### Consulta de registros")
    mostrar=[c for c in ["Año","Variable","Promedio","Unidades","Nombre del Departamento","Nombre del Municipio","Estación","Tipo de Estación"] if c in datos.columns]
    st.dataframe(datos[mostrar].sort_values(["Año","Variable"]),use_container_width=True,hide_index=True)
    st.download_button("⬇️ Descargar datos filtrados",data=datos.to_csv(index=False).encode("utf-8-sig"),file_name="datos_calidad_aire_filtrados.csv",mime="text/csv")

st.markdown("---")
with st.expander("ℹ️ Alcance e interpretación del dashboard"):
    st.write("Esta herramienta facilita la exploración de los registros mediante filtros temporales, territoriales y por variable ambiental. Las gráficas permiten identificar tendencias, diferencias entre variables y distribución de los registros de monitoreo.")
    st.info("La cantidad de registros por departamento o contaminante no equivale necesariamente a una mayor contaminación. Las concentraciones de variables diferentes deben interpretarse considerando sus unidades y criterios de medición.")
st.markdown('<div style="text-align:center;color:#9db4bd;padding:1.2rem 0 .5rem">PROYECTO ACADÉMICO · ANÁLISIS DE DATOS DE CALIDAD DEL AIRE EN COLOMBIA</div>',unsafe_allow_html=True)

