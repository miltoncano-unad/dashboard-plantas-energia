import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Plantas de energía en el mundo", page_icon="⚡", layout="wide")

# Nombres de las fuentes en español para que el tablero se entienda sin saber inglés
FUENTES = {
    "Solar": "Solar", "Hydro": "Hidroeléctrica", "Wind": "Eólica", "Gas": "Gas",
    "Coal": "Carbón", "Oil": "Petróleo", "Biomass": "Biomasa", "Waste": "Residuos",
    "Nuclear": "Nuclear", "Geothermal": "Geotérmica", "Storage": "Almacenamiento",
    "Other": "Otra", "Cogeneration": "Cogeneración", "Petcoke": "Coque de petróleo",
    "Wave and Tidal": "Olas y mareas",
}


@st.cache_data
def cargar_datos():
    df = pd.read_csv("plantas.csv")
    df["fuente"] = df["primary_fuel"].map(FUENTES)
    df["rango"] = pd.cut(df["capacity_mw"], bins=[0, 10, 100, 1000, np.inf],
                         labels=["Hasta 10 MW", "10 a 100 MW", "100 a 1.000 MW", "Más de 1.000 MW"],
                         include_lowest=True)
    return df


@st.cache_data
def prueba_carbon_gas(df):
    carbon = df.loc[df["primary_fuel"] == "Coal", "capacity_mw"]
    gas = df.loc[df["primary_fuel"] == "Gas", "capacity_mw"]
    t, p = stats.ttest_ind(carbon, gas, equal_var=False)
    return carbon.mean(), gas.mean(), len(carbon), len(gas), t, p


def fmt(x, dec=1):
    # Formato colombiano: punto para miles y coma para decimales
    texto = f"{x:,.{dec}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


df = cargar_datos()

st.title("⚡ Plantas de generación eléctrica en el mundo")
st.markdown(
    "Tablero construido a partir del análisis exploratorio de la **Global Power Plant Database** "
    "del World Resources Institute (versión 1.3.0, 34.936 plantas en 167 países). "
    "Use los filtros de la izquierda para ver cómo cambian las cifras y los gráficos."
)

# ---------------- Filtros ----------------
with st.sidebar:
    st.header("Filtros")
    paises = ["Todos los países"] + sorted(df["country_long"].unique())
    pais = st.selectbox("País", paises)
    fuentes = st.multiselect("Fuente de energía", sorted(df["fuente"].unique()),
                             placeholder="Todas las fuentes")
    if not fuentes:
        fuentes = sorted(df["fuente"].unique())
    cap_min, cap_max = st.slider("Capacidad de la planta (MW)", 0, 2000, (0, 2000), step=10,
                                 help="Si deja el tope en 2.000, también se incluyen las plantas de más de 2.000 MW.")
    st.caption("1 MW (megavatio) alcanza, más o menos, para unas 800 viviendas. 1 GW (gigavatio) son 1.000 MW.")

filtro = df["fuente"].isin(fuentes) & (df["capacity_mw"] >= cap_min)
if cap_max < 2000:
    filtro &= df["capacity_mw"] <= cap_max
if pais != "Todos los países":
    filtro &= df["country_long"] == pais
dff = df[filtro]

if dff.empty:
    st.warning("No hay plantas con esos filtros. Pruebe con otra combinación.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["Exploración de datos", "Visualizaciones",
                                  "Validación estadística", "Hallazgos"])

# ---------------- Exploración ----------------
with tab1:
    st.subheader("Exploración de datos")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Plantas", f"{len(dff):,}".replace(",", "."))
    c2.metric("Capacidad media", f"{fmt(dff['capacity_mw'].mean())} MW")
    c3.metric("Desviación estándar", f"{fmt(dff['capacity_mw'].std())} MW")
    c4.metric("Capacidad mediana", f"{fmt(dff['capacity_mw'].median())} MW")
    c5.metric("Capacidad total", f"{fmt(dff['capacity_mw'].sum() / 1000, 0)} GW")
    st.caption("La mediana es el valor de la planta que queda en la mitad: la mitad de las plantas son más pequeñas "
               "y la otra mitad más grandes. Cuando la media es mucho mayor que la mediana, hay unas pocas plantas "
               "muy grandes que suben el promedio.")
    tabla = dff[["name", "country_long", "fuente", "capacity_mw", "commissioning_year",
                 "estimated_generation_gwh_2017"]].rename(columns={
        "name": "Planta", "country_long": "País", "fuente": "Fuente", "capacity_mw": "Capacidad (MW)",
        "commissioning_year": "Año de entrada", "estimated_generation_gwh_2017": "Generación estimada 2017 (GWh)"})
    st.dataframe(tabla.sort_values("Capacidad (MW)", ascending=False), width="stretch",
                 hide_index=True, height=380,
                 column_config={"Año de entrada": st.column_config.NumberColumn(format="%d"),
                                "Generación estimada 2017 (GWh)": st.column_config.NumberColumn(format="%.0f")})
    st.download_button("Descargar estas plantas (CSV)", tabla.to_csv(index=False).encode("utf-8"),
                       file_name="plantas_filtradas.csv", mime="text/csv")

# ---------------- Visualizaciones ----------------
sns.set_theme(style="whitegrid")

with tab2:
    st.subheader("Visualizaciones")
    col_a, col_b = st.columns(2)

    with col_a:
        fig, ax = plt.subplots(figsize=(6, 4))
        datos = dff.loc[dff["capacity_mw"] > 0, "capacity_mw"]
        sns.histplot(datos, bins=40, log_scale=True, color="#2a6f97", ax=ax)
        ax.axvline(datos.median(), color="#c1121f", linestyle="--", label=f"Mediana: {datos.median():,.1f} MW")
        ax.set_title("¿Qué tan grandes son las plantas?")
        ax.set_xlabel("Capacidad (MW, escala logarítmica)")
        ax.set_ylabel("Número de plantas")
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)

    with col_b:
        total = dff.groupby("fuente")["capacity_mw"].sum().sort_values(ascending=False) / 1000
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(x=total.values, y=total.index, color="#2a9d8f", ax=ax)
        ax.set_title("Capacidad total por fuente de energía")
        ax.set_xlabel("Capacidad total (GW)")
        ax.set_ylabel("")
        st.pyplot(fig)
        plt.close(fig)

    col_c, col_d = st.columns(2)

    with col_c:
        top = dff["fuente"].value_counts().head(8).index
        sub = dff[dff["fuente"].isin(top) & (dff["capacity_mw"] > 0)]
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.boxplot(data=sub, x="capacity_mw", y="fuente", order=top, log_scale=True,
                    color="#e9c46a", fliersize=1, ax=ax)
        ax.set_title("Tamaño de las plantas según la fuente")
        ax.set_xlabel("Capacidad (MW, escala logarítmica)")
        ax.set_ylabel("")
        st.pyplot(fig)
        plt.close(fig)

    with col_d:
        sub = dff.dropna(subset=["estimated_generation_gwh_2017"])
        sub = sub[(sub["capacity_mw"] > 0) & (sub["estimated_generation_gwh_2017"] > 0)]
        fig, ax = plt.subplots(figsize=(6, 4))
        if len(sub) > 0:
            sns.scatterplot(data=sub.sample(min(len(sub), 5000), random_state=1), x="capacity_mw",
                            y="estimated_generation_gwh_2017", s=10, alpha=0.4, color="#2a6f97", ax=ax)
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.set_title("Capacidad instalada frente a energía producida (2017)")
        ax.set_xlabel("Capacidad (MW)")
        ax.set_ylabel("Generación estimada (GWh)")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("**Ubicación de las plantas filtradas**")
    st.map(dff.rename(columns={"latitude": "lat", "longitude": "lon"})[["lat", "lon"]], size=20)

# ---------------- Validación estadística ----------------
with tab3:
    st.subheader("Validación estadística")
    st.markdown("**Pregunta:** ¿las plantas de carbón son, en promedio, más grandes que las de gas?")
    st.markdown("En la Tarea 3 se usó la prueba t de Welch, que compara los promedios de dos grupos "
                "sin suponer que los dos grupos tienen la misma variación.")
    media_carbon, media_gas, n_carbon, n_gas, t, p = prueba_carbon_gas(df)
    r1, r2, r3 = st.columns(3)
    r1.metric("Promedio carbón", f"{fmt(media_carbon, 0)} MW")
    r2.metric("Promedio gas", f"{fmt(media_gas, 0)} MW")
    r3.metric("Resultado de la prueba", "Diferencia real" if p < 0.05 else "Sin diferencia clara")
    st.info(
        f"Una planta de carbón tiene en promedio unos {fmt(media_carbon, 0)} MW y una de gas unos {fmt(media_gas, 0)} MW, "
        "más del doble. La prueba indica que una diferencia tan grande no se explica por azar: "
        "las plantas de carbón del mundo son de verdad más grandes que las de gas. "
        "Esto no quiere decir que el carbón sea mejor; refleja que se construyen como grandes centrales "
        "mientras que muchas plantas de gas son medianas o pequeñas."
    )
    with st.expander("Ver detalle técnico"):
        st.write(f"t de Welch = {fmt(t, 2)}; valor p = {p:.1e}; n carbón = {n_carbon}, n gas = {n_gas}. "
                 "Este resultado usa todo el conjunto de datos y no cambia con los filtros.")

# ---------------- Hallazgos ----------------
with tab4:
    st.subheader("Hallazgos")
    st.caption("Esta sección resume el análisis completo y no cambia con los filtros.")
    st.markdown("""
#### ¿Qué analicé?
Una base de datos pública con casi 35.000 plantas que producen electricidad en 167 países. Para cada planta se
conoce su país, su fuente (sol, agua, viento, gas, carbón, etc.), su tamaño en megavatios y una estimación de
cuánta energía produjo en 2017.

#### ¿Qué encontré?
- La mayoría de las plantas son pequeñas: la mitad tiene menos de 17 MW. Sin embargo, menos de 5 de cada 100
  plantas superan los 1.000 MW y entre ellas reúnen más de la mitad de toda la capacidad del mundo.
- El carbón y el gas juntos concentran cerca del 60 % de la capacidad, aunque las plantas solares son las más numerosas.
- Las plantas de carbón son, en promedio, más del doble de grandes que las de gas.
- Las plantas con más capacidad instalada aparecen casi siempre con más energía producida. Hay que leerlo con
  cuidado: para la mayoría de las plantas la producción no fue medida, sino calculada a partir del tamaño y del
  tipo de fuente, así que la relación tan estrecha sale en parte de ese cálculo. En las plantas que sí reportaron
  su producción real la relación también es fuerte, pero hay más diferencias entre una y otra. Que vayan juntas
  no demuestra que agrandar una planta haga que produzca más; eso depende también del sol, el viento, el agua
  o el combustible disponible.

#### ¿Qué significa?
La electricidad del mundo depende de pocas centrales muy grandes, y la mayoría funcionan con carbón o gas.
Si una de ellas sale de servicio, el efecto es mucho mayor que el de cientos de plantas solares pequeñas.

#### ¿Qué se recomendaría?
Quien planee inversiones o la transición a energías limpias debería mirar primero las centrales grandes de carbón,
porque ahí está la mayor parte de la capacidad. También conviene completar los datos que faltan: la mitad de las
plantas no registra su año de entrada en operación.
""")
    g1, g2 = st.columns(2)
    with g1:
        part = df.groupby("rango", observed=True)["capacity_mw"].sum() / df["capacity_mw"].sum() * 100
        cuenta = df["rango"].value_counts(normalize=True).reindex(part.index) * 100
        fig, ax = plt.subplots(figsize=(6, 4))
        x = np.arange(len(part))
        ax.bar(x - 0.2, cuenta.values, width=0.4, label="% de las plantas", color="#8ecae6")
        ax.bar(x + 0.2, part.values, width=0.4, label="% de la capacidad", color="#023047")
        ax.set_xticks(x, part.index, rotation=15)
        ax.set_ylabel("Porcentaje")
        ax.set_title("Pocas plantas grandes tienen la mayor parte de la capacidad")
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)
    with g2:
        part_f = (df.groupby("fuente")["capacity_mw"].sum() / df["capacity_mw"].sum() * 100).sort_values(ascending=False).head(6)
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(x=part_f.values, y=part_f.index, color="#fb8500", ax=ax)
        ax.set_xlabel("% de la capacidad mundial")
        ax.set_ylabel("")
        ax.set_title("Carbón y gas dominan la capacidad instalada")
        st.pyplot(fig)
        plt.close(fig)

st.caption("Milton Alexander Cano García · Programación para el análisis de datos (203008069) · UNAD · 2026. "
           "Datos: Global Energy Observatory, Google, KTH, University of Groningen, WRI (2021).")
