
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

from datetime import datetime
from extract import obtener_datos


# ==========================================
# CONFIGURACION DE LA PAGINA
# ==========================================

st.set_page_config(
    page_title="WorldAnalytics",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# ESTILOS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0f172a;
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background-color: #1e293b;
}

[data-testid="stMetric"] {
    background-color: #1e293b;
    border: 1px solid #334155;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #f8fafc;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def formato_numero(numero):
    return f"{numero:,.0f}".replace(",", ".")


def formato_millones(numero):
    return f"{numero / 1000000:,.2f} M"


# ==========================================
# TITULO PRINCIPAL
# ==========================================

st.title("🌎 WorldAnalytics")

st.write(
    "Dashboard interactivo de población mundial. "
    "Explora y compara indicadores demográficos "
    "obtenidos directamente de la API del Banco Mundial."
)


# ==========================================
# EXTRACCION Y CACHE
# ==========================================

@st.cache_data(ttl=600, show_spinner=False)
def cargar_datos():

    df = obtener_datos()

    fecha = datetime.now().astimezone().strftime(
        "%d/%m/%Y %H:%M:%S %Z"
    )

    return df, fecha


# ==========================================
# PANEL LATERAL
# ==========================================

st.sidebar.title("🌐 WorldAnalytics")

st.sidebar.write("Panel de control")

if st.sidebar.button(
    "🔄 Actualizar datos",
    use_container_width=True
):
    cargar_datos.clear()


# ==========================================
# MANEJO DE ERRORES
# ==========================================

try:

    with st.spinner(
        "Consultando datos del Banco Mundial..."
    ):

        df, fecha = cargar_datos()

except requests.exceptions.Timeout:

    st.error("La API tardó demasiado en responder.")
    st.stop()

except requests.exceptions.ConnectionError:

    st.error("No se pudo conectar con la API.")
    st.stop()

except requests.exceptions.RequestException as error:

    st.error(f"Error al consultar la API: {error}")
    st.stop()

except (ValueError, KeyError, TypeError, IndexError) as error:

    st.error(f"Error en los datos: {error}")
    st.stop()


st.success("Datos cargados correctamente desde la API.")

st.caption(f"Última extracción: {fecha}")

st.caption(
    "Fuente: Banco Mundial | Indicador SP.POP.TOTL"
)


# ==========================================
# FILTROS INTERACTIVOS
# ==========================================

st.sidebar.divider()

st.sidebar.header("Filtros")

anios = sorted(
    df["Anio"].unique().tolist(),
    reverse=True
)

anio = st.sidebar.selectbox(
    "Seleccionar año",
    anios
)

regiones = ["Todas"] + sorted(
    df["Region"].unique().tolist()
)

region = st.sidebar.selectbox(
    "Seleccionar región",
    regiones
)


# FILTRAR REGION

df_region = df.copy()

if region != "Todas":

    df_region = df_region[
        df_region["Region"] == region
    ]


# FILTRAR PAIS

paises = sorted(
    df_region.loc[
        df_region["Anio"] == anio,
        "Pais"
    ].unique().tolist()
)

paises_seleccionados = st.sidebar.multiselect(
    "Seleccionar países",
    paises,
    help="Si no seleccionas ninguno, se muestran todos."
)

if paises_seleccionados:

    df_region = df_region[
        df_region["Pais"].isin(
            paises_seleccionados
        )
    ]


# FILTRAR AÑO

df_filtrado = df_region[
    df_region["Anio"] == anio
].copy()


if df_filtrado.empty:

    st.warning(
        "No existen datos para los filtros seleccionados."
    )

    st.stop()


# CANTIDAD DEL RANKING

top_n = st.sidebar.slider(
    "Cantidad de países en el ranking",
    min_value=5,
    max_value=20,
    value=10
)


# ==========================================
# INDICADORES
# ==========================================

st.header(f"📊 Resumen demográfico — {anio}")

total_poblacion = df_filtrado["Poblacion"].sum()

cantidad_paises = df_filtrado["Codigo"].nunique()

promedio = df_filtrado["Poblacion"].mean()

mayor = df_filtrado.loc[
    df_filtrado["Poblacion"].idxmax()
]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Países y economías",
    cantidad_paises
)

col2.metric(
    "Población seleccionada",
    formato_millones(total_poblacion)
)

col3.metric(
    "Población promedio",
    formato_millones(promedio)
)

col4.metric(
    "Mayor población",
    mayor["Pais"]
)

st.caption(
    "M = millones de habitantes. "
    "Los indicadores corresponden a los filtros actuales."
)

st.divider()


# ==========================================
# GRAFICO 1: RANKING
# ==========================================

st.header("🏆 Ranking de población")

ranking = df_filtrado.nlargest(
    top_n,
    "Poblacion"
).sort_values("Poblacion")

fig1 = px.bar(
    ranking,
    x="Poblacion",
    y="Pais",
    orientation="h",
    color="Poblacion",
    color_continuous_scale="Blues",
    title=f"Países y economías con mayor población — {anio}",
    template="plotly_dark",
    labels={
        "Poblacion": "Habitantes",
        "Pais": "País o economía"
    }
)

fig1.update_layout(
    height=500,
    paper_bgcolor="#1e293b",
    plot_bgcolor="#1e293b",
    coloraxis_showscale=False
)

st.plotly_chart(
    fig1,
    use_container_width=True
)

st.caption(
    "Compara la cantidad de habitantes de los "
    "países y economías seleccionados."
)


# ==========================================
# GRAFICO 2: MAPA MUNDIAL
# ==========================================

st.header("🗺️ Mapa mundial de población")

fig2 = px.choropleth(
    df_filtrado,
    locations="Codigo",
    locationmode="ISO-3",
    color="Poblacion",
    hover_name="Pais",
    hover_data={
        "Codigo": False,
        "Region": True,
        "Poblacion": ":,.0f"
    },
    color_continuous_scale="Blues",
    projection="natural earth",
    title=f"Distribución geográfica — {anio}",
    template="plotly_dark",
    labels={
        "Poblacion": "Habitantes",
        "Region": "Región"
    }
)

fig2.update_layout(
    height=550,
    paper_bgcolor="#1e293b",
    geo=dict(
        bgcolor="#1e293b",
        showframe=False,
        showcoastlines=True,
        showland=True,
        landcolor="#334155"
    )
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

st.caption(
    "Los colores más intensos representan una mayor "
    "población. Algunas economías pueden no aparecer "
    "en el mapa por limitaciones geográficas de Plotly."
)


# ==========================================
# GRAFICO 3: EVOLUCION HISTORICA
# ==========================================

st.header("📈 Evolución histórica")

# Mantener los mismos países de la selección actual

codigos_actuales = df_filtrado["Codigo"].unique()

historico = df_region[
    df_region["Codigo"].isin(codigos_actuales)
]

historico = historico[
    historico["Anio"] <= anio
]

evolucion = (
    historico.groupby(
        "Anio",
        as_index=False
    )["Poblacion"].sum()
)

fig3 = px.line(
    evolucion,
    x="Anio",
    y="Poblacion",
    markers=True,
    title=f"Evolución de la población hasta {anio}",
    template="plotly_dark",
    labels={
        "Anio": "Año",
        "Poblacion": "Habitantes"
    }
)

fig3.update_traces(
    line=dict(
        color="#38bdf8",
        width=4
    ),
    marker=dict(size=10)
)

fig3.update_layout(
    height=400,
    paper_bgcolor="#1e293b",
    plot_bgcolor="#1e293b"
)

fig3.update_xaxes(
    dtick=1,
    tickformat="d"
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

st.caption(
    "Muestra la evolución histórica de la población "
    "seleccionada desde 2020 hasta el año elegido."
)


# ==========================================
# GRAFICO 4: DISTRIBUCION POBLACIONAL
# ==========================================

st.header("📌 Distribución de la población")

distribucion = (
    df_filtrado.groupby(
        "Region",
        as_index=False
    )["Poblacion"].sum()
)

# Si se selecciona una sola region,
# mostrar la distribucion por pais

if region != "Todas":

    distribucion = df_filtrado.nlargest(
        10,
        "Poblacion"
    )[["Pais", "Poblacion"]].copy()

    resto = (
        total_poblacion
        - distribucion["Poblacion"].sum()
    )

    if resto > 0:

        distribucion = pd.concat(
            [
                distribucion,
                pd.DataFrame({
                    "Pais": ["Otros"],
                    "Poblacion": [resto]
                })
            ],
            ignore_index=True
        )

    columna = "Pais"

else:

    columna = "Region"


fig4 = px.pie(
    distribucion,
    names=columna,
    values="Poblacion",
    hole=0.45,
    title="Participación en la población seleccionada",
    template="plotly_dark"
)

fig4.update_traces(
    textinfo="percent",
    textposition="inside"
)

fig4.update_layout(
    height=450,
    paper_bgcolor="#1e293b"
)

st.plotly_chart(
    fig4,
    use_container_width=True
)


# ==========================================
# TABLA DETALLADA
# ==========================================

st.header("📋 Datos detallados")

st.write(
    f"Mostrando {len(df_filtrado)} registros "
    f"correspondientes al año {anio}."
)

tabla = df_filtrado.sort_values(
    "Poblacion",
    ascending=False
).rename(columns={
    "Codigo": "Código",
    "Pais": "País o economía",
    "Region": "Región",
    "Anio": "Año",
    "Poblacion": "Población"
})

st.dataframe(
    tabla,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# DESCARGAR CSV
# ==========================================

csv = tabla.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="📥 Descargar datos en CSV",
    data=csv,
    file_name=f"poblacion_{anio}.csv",
    mime="text/csv"
)


# ==========================================
# CONCLUSION AUTOMATICA
# ==========================================

st.header("📝 Conclusión del análisis")

participacion = (
    mayor["Poblacion"]
    / total_poblacion
) * 100

menor = df_filtrado.loc[
    df_filtrado["Poblacion"].idxmin()
]

st.info(
    f"Durante el año {anio}, los "
    f"{cantidad_paises} países y economías "
    f"seleccionados registraron una población "
    f"total de {formato_numero(total_poblacion)} "
    f"habitantes. "
    f"{mayor['Pais']} presentó la mayor población "
    f"con {formato_numero(mayor['Poblacion'])} "
    f"habitantes, representando el "
    f"{participacion:.2f}% del total seleccionado. "
    f"Por otro lado, {menor['Pais']} presentó "
    f"la menor población de la selección, con "
    f"{formato_numero(menor['Poblacion'])} habitantes."
)


# ANALISIS DEL CRECIMIENTO

if len(evolucion) > 1:

    poblacion_inicial = evolucion.iloc[0]["Poblacion"]

    poblacion_final = evolucion.iloc[-1]["Poblacion"]

    crecimiento = (
        (poblacion_final - poblacion_inicial)
        / poblacion_inicial
    ) * 100

    anio_inicial = int(evolucion.iloc[0]["Anio"])

    st.write(
        f"Entre {anio_inicial} y {anio}, "
        f"la población de la selección presentó "
        f"una variación acumulada del "
        f"{crecimiento:+.2f}%."
    )


# ==========================================
# INFORMACION DE LA FUENTE
# ==========================================

with st.expander("Información sobre los datos"):

    st.write("API: Banco Mundial")

    st.write("Indicador: Population, total")

    st.write("Código: SP.POP.TOTL")

    st.write("Método: GET")

    st.write("Formato: JSON")

    st.write(
        "Se excluyen las agrupaciones regionales "
        "para evitar contabilizar habitantes dos veces."
    )

    st.write(
        "Los datos corresponden a cifras anuales "
        "publicadas por el Banco Mundial, no a un "
        "contador de población en tiempo real."
    )

    st.write(
        "Documentación: "
        "https://datahelpdesk.worldbank.org/"
    )


# ==========================================
# PIE DE PAGINA
# ==========================================

st.divider()

st.caption(
    "WorldAnalytics | BIS08 - Estructuras de Datos | "
    "Universidad Latina de Costa Rica"
)

st.caption(
    "Desarrollado por Gaby Daniela Solano"
)
