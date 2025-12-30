import pandas as pd
import streamlit as st
import zipfile
import os

# Descomprimir ZIP si no existen los CSV
if not os.path.exists("parte_1.csv"):
    with zipfile.ZipFile("parte_1.zip", "r") as zip_ref:
        zip_ref.extractall(".")

if not os.path.exists("parte_2.csv"):
    with zipfile.ZipFile("parte_2.zip", "r") as zip_ref:
        zip_ref.extractall(".")

# Cargar los datos
df_ventas = pd.read_csv("parte_1.csv")
df_info = pd.read_csv("parte_2.csv")

# Merge
df = pd.merge(df_ventas, df_info, on="id", how="left")

# Seleccionar columnas definitivas
df_final = df[["id", "date_x", "store_nbr_x", "family_x", "sales_x","onpromotion_x", "transactions_y", "city_y", 
               "state_y", "store_type_y", "cluster_y", "year_x", "month_x", "week_x", "quarter_x", "day_of_week_x"]]

# Renombrar columnas
df_final.columns = ["id", "date", "store_nbr", "family", "sales", "onpromotion", "transactions",
                    "city", "state", "store_type", "cluster", "year", "month", "week","quarter","day_of_week"]


# --------------------
# STREAMLIT APP
# --------------------
st.set_page_config(page_title="Dashboard Ventas", layout="wide")

st.title("📊 Dashboard de Ventas – Empresa Alimentación")

tab1, tab2, tab3, tab4 = st.tabs([
    "🌍 Visión global",
    "🏪 Análisis por tienda",
    "🗺️ Análisis por estado",
    "✨ Insights extra"
])

with tab1:
    # 1a - Conteo general 
    st.header("Visión global de las ventas")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🛒 Tiendas", df_final["store_nbr"].nunique())

    with col2:
        st.metric("📦 Productos", df_final["family"].nunique())

    with col3:
        st.metric("📍 Estados", df_info["state"].dropna().nunique())

    with col4:
        st.metric("🗓️ Meses", df_final["month"].nunique())
    
    st.subheader("🔝 Top 10 productos más vendidos")

    top_productos = (
        df_final
        .groupby("family")["sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.bar_chart(top_productos)

    st.subheader("🏪 Distribución de ventas por tienda")

    ventas_tienda = (
        df_final
        .groupby("store_nbr")["sales"]
        .sum()
    )

    st.bar_chart(ventas_tienda)

    st.subheader("🔝 Top 10 tiendas con ventas en promoción")

    promo_tiendas = (
        df_final[df_final["onpromotion"] > 0]
        .groupby("store_nbr")["sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.bar_chart(promo_tiendas)

    st.subheader("📅 Ventas medias por día de la semana")

    ventas_dia = (
        df_final
        .groupby("day_of_week")["sales"]
        .mean()
        .sort_values(ascending=False)
    )

    st.bar_chart(ventas_dia)

    st.subheader("📈 Ventas medias por semana del año")

    ventas_semana = (
        df_final
        .groupby("week")["sales"]
        .mean()
    )

    st.line_chart(ventas_semana)

    st.subheader("📊 Ventas medias por mes")

    ventas_mes = (
        df_final
        .groupby("month")["sales"]
        .mean()
    )

    st.bar_chart(ventas_mes)


with tab2:
    st.header("Análisis por tienda")

    tienda_seleccionada = st.selectbox(
        "Selecciona una tienda",
        sorted(df_final["store_nbr"].unique())
    )

    df_tienda = df_final[df_final["store_nbr"] == tienda_seleccionada]
    
    st.subheader("📅 Ventas totales por año")

    ventas_anuales = (
        df_tienda
        .groupby("year")["sales"]
        .sum()
        .sort_index()
    )

    st.bar_chart(ventas_anuales)
    
    st.subheader("📦 Total de productos vendidos")

    total_productos = df_tienda["sales"].sum()

    st.metric("Productos vendidos", int(total_productos))
    
    st.subheader("🏷️ Productos vendidos en promoción")

    productos_promo = df_tienda[df_tienda["onpromotion"] > 0]["sales"].sum()

    st.metric("En promoción", int(productos_promo))


with tab3:
    st.header("Análisis por estado")

    st.subheader("📍 Ventas totales por estado")

    ventas_estado = (df_info.groupby("state")["sales"].sum().sort_values(ascending=False))

    st.bar_chart(ventas_estado)
    
    st.subheader("🏆 Estado con mayores ventas")

    top_estado = ventas_estado.idxmax()
    ventas_top = ventas_estado.max()

    st.metric(top_estado, int(ventas_top))

    st.subheader("🔍 Top 5 estados por ventas")

    st.bar_chart(ventas_estado.head(5))

with tab4:
    st.header("✨ Insights adicionales")

    # ── Impacto de las promociones ─────────────────────────────
    st.subheader("🏷️ Impacto de las promociones")

    ventas_promo = df_final[df_final["onpromotion"] > 0]["sales"].sum()
    ventas_no_promo = df_final[df_final["onpromotion"] == 0]["sales"].sum()

    col1, col2 = st.columns(2)
    col1.metric("Ventas en promoción", f"{int(ventas_promo):,}".replace(",", "."))

    col2.metric("Ventas sin promoción", f"{int(ventas_no_promo):,}".replace(",", "."))

    porcentaje_promo = ventas_promo / (ventas_promo + ventas_no_promo) * 100

    st.write(
        f"📌 Aproximadamente el **{porcentaje_promo:.1f}%** de las ventas "
        "provienen de productos en promoción, lo que indica que las promociones "
        "tienen un impacto relevante en el volumen total de ventas."
    )

    diferencia = abs(ventas_promo - ventas_no_promo)
    st.metric("Diferencia ventas promo vs no promo", f"{int(diferencia):,}".replace(",", "."))
    
    st.caption(
    "La diferencia representa el volumen absoluto de ventas entre productos "
    "en promoción y sin promoción.")

    # ── Producto más dependiente de promociones ────────────────
    st.subheader("📦 Producto más dependiente de promociones")

    promo_por_familia = (
        df_final[df_final["onpromotion"] > 0]
        .groupby("family")["sales"]
        .sum()
    )

    total_por_familia = (
        df_final
        .groupby("family")["sales"]
        .sum()
    )

    ratio_promo = (promo_por_familia / total_por_familia).dropna()

    producto_promo = ratio_promo.idxmax()
    valor_ratio = ratio_promo.max() * 100

    st.metric(
        producto_promo,
        f"{valor_ratio:.1f}% de ventas en promoción"
    )

    # ── Mejor mes del año ──────────────────────────────────────
    st.subheader("📅 Mejor mes de ventas")

    ventas_mes_total = df_final.groupby("month")["sales"].sum()

    mejor_mes = ventas_mes_total.idxmax()
    ventas_mejor_mes = ventas_mes_total.max()

    st.metric(
        f"Mes {mejor_mes}",
        f"{int(ventas_mejor_mes):,}".replace(",", ".")
    )

    # ── Tienda con mayores ventas ──────────────────────────────
    st.subheader("🏬 Tienda con mayores ventas")

    top_tienda = (
        df_final
        .groupby("store_nbr")["sales"]
        .sum()
        .idxmax()
    )

    st.metric("Tienda top", str(top_tienda))

    # ── Insight final ejecutivo ────────────────────────────────
    st.success(
        "📌 **Conclusión **:\n\n"
        "- Existe una **fuerte concentración de ventas** en ciertos estados y tiendas.\n"
        "- Las **promociones tienen un impacto significativo** en el volumen total de ventas.\n"
        "- Se observa una **estacionalidad clara** a nivel semanal y mensual.\n\n"
        "Estos patrones pueden utilizarse para optimizar campañas comerciales, "
        "gestión de inventario y planificación de promociones."

    )
