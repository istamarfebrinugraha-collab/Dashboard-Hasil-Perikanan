import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import base64
import re
from datetime import datetime

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Perikanan – UNSOED",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  LOAD & CLEAN DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("Data Tangkapan Ikan.csv")

    # --- Normalise jenis_ikan ---
    df["jenis_ikan"] = (
        df["jenis_ikan"]
        .str.strip()
        .str.replace(r"[_.]", " ", regex=True)
        .str.title()
    )

    # --- Normalise alat_tangkap ---
    df["alat_tangkap"] = (
        df["alat_tangkap"]
        .str.strip()
        .str.replace(r"[_\-]", " ", regex=True)  # noqa: W605
        .str.title()
    )

    # --- Normalise tgl_mendarat ---
    def parse_date(s):
        s = str(s).strip()
        s = re.sub(r"[._]", "/", s)
        s = re.sub(r"-", "/", s)
        for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%-d/%-m/%Y"):
            try:
                return pd.to_datetime(s, format=fmt)
            except Exception:
                pass
        try:
            return pd.to_datetime(s, dayfirst=True)
        except Exception:
            return pd.NaT

    df["tgl_parsed"] = df["tgl_mendarat"].apply(parse_date)
    df["bulan"]      = df["tgl_parsed"].dt.strftime("%b %Y")
    df["minggu"]     = df["tgl_parsed"].dt.isocalendar().week

    # Kategori hasil
    df["kategori_hasil"] = pd.cut(
        df["hasil_ton"],
        bins=[0, 0.5, 1.5, 3.0, 99],
        labels=["Rendah (<0.5 T)", "Sedang (0.5–1.5 T)", "Tinggi (1.5–3 T)", "Sangat Tinggi (>3 T)"],
    )

    return df

df = load_data()

# ─────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────
OCEAN_PALETTE = [
    "#0077B6", "#00B4D8", "#90E0EF", "#48CAE4",
    "#023E8A", "#0096C7", "#ADE8F4", "#CAF0F8",
    "#264653", "#2A9D8F", "#E9C46A", "#F4A261",
    "#E76F51", "#1B4332", "#40916C", "#74C69D",
    "#D62828",
]

# ─────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;700&display=swap');

/* ── Reset & root ── */
html, body, [class*="css"] {
    font-family: 'Book Antiqua', Palatino, serif;
}

/* ── Hero banner ── */
.hero-banner {
    position: relative;
    width: 100%;
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 2rem;
    box-shadow: 0 20px 60px rgba(0,0,50,.4);
}
.hero-banner img.bg {
    width: 100%;
    height: 220px;
    object-fit: cover;
    display: block;
    filter: brightness(.45) saturate(1.2);
}
.hero-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg,
        rgba(0,30,80,.75) 0%,
        rgba(0,119,182,.45) 60%,
        rgba(0,180,216,.15) 100%);
    display: flex;
    align-items: center;
    padding: 1.5rem 2.5rem;
    gap: 2rem;
}
.hero-text h1 {
    font-family: 'Book Antiqua', Palatino, serif;
    font-size: 2rem;
    font-weight: 700;
    color: #fff;
    margin: 0 0 .3rem;
    letter-spacing: -.02em;
}
.hero-text p {
    color: #ADE8F4;
    font-size: .95rem;
    margin: 0;
    font-weight: 300;
}
.hero-logo img {
    height: 80px;
    filter: drop-shadow(0 4px 12px rgba(0,0,0,.5));
    border-radius: 8px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #012A4A 0%, #013A5E 60%, #01497C 100%) !important;
}
[data-testid="stSidebar"] * {
    color: #CAF0F8 !important;
}
[data-testid="stSidebar"] .sidebar-title {
    font-family: 'Book Antiqua', Palatino, serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: #90E0EF !important;
    letter-spacing: .08em;
    text-transform: uppercase;
    padding: .5rem 0 .25rem;
    border-bottom: 1px solid rgba(144,224,239,.25);
    margin-bottom: .75rem;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(144,224,239,.2) !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #023E8A 0%, #0077B6 100%);
    border-radius: 16px;
    padding: 1.25rem 1.5rem !important;
    border: 1px solid rgba(144,224,239,.2);
    box-shadow: 0 8px 32px rgba(0,30,80,.3);
    transition: transform .2s;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
}
[data-testid="stMetricLabel"] {
    color: #ADE8F4 !important;
    font-size: .8rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: .06em;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
   font-family: 'Book Antiqua', Palatino, serif !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricDelta"] > div {
    color: #90E0EF !important;
}

/* ── Section headers ── */
.section-header {
    display: flex;
    align-items: center;
    gap: .6rem;
    margin: 1.5rem 0 1rem;
}
.section-header .icon {
    font-size: 1.4rem;
}
.section-header h2 {
    font-family: 'Book Antiqua', Palatino, serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #023E8A;
    margin: 0;
    letter-spacing: -.01em;
}

/* ── Chart containers ── */
.chart-card {
    background: #fff;
    border-radius: 16px;
    padding: 1.25rem;
    box-shadow: 0 4px 24px rgba(0,30,80,.1);
    border: 1px solid #E0F0FF;
    margin-bottom: 1rem;
}
.chart-card h3 {
    font-family: 'Book Antiqua', Palatino, serif;
    font-size: 1rem;
    font-weight: 600;
    color: #012A4A;
    margin: 0 0 .75rem;
}

/* ── Info badge ── */
.info-badge {
    display: inline-block;
    background: #EFF9FF;
    border: 1px solid #ADE8F4;
    border-radius: 8px;
    padding: .25rem .75rem;
    font-size: .8rem;
    color: #0077B6;
    font-weight: 600;
}

/* ── Divider ── */
.ocean-divider {
    height: 3px;
    background: linear-gradient(90deg, #0077B6, #00B4D8, #90E0EF, transparent);
    border: none;
    border-radius: 3px;
    margin: 1.5rem 0;
}

/* ── Data table ── */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid #E0F0FF;
}

/* ── Footer ── */
.footer {
    text-align: center;
    padding: 1.5rem;
    color: #64748B;
    font-size: .8rem;
    border-top: 1px solid #E0F0FF;
    margin-top: 2rem;
}

/* ── Tab styling ── */
[data-baseweb="tab-list"] {
    background: #012A4A !important;
    border-radius: 12px;
    padding: 4px;
}
[data-baseweb="tab"] {
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: .9rem !important;
    color: #ADE8F4 !important;
}
[data-baseweb="tab"]:hover {
    background: rgba(0,119,182,0.3) !important;
    color: #ffffff !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background: #0077B6 !important;
    color: #ffffff !important;
}
[data-baseweb="tab"] p {
    color: inherit !important;
}

/* ── Download button ── */
[data-testid="baseButton-secondary"] {
    background: linear-gradient(135deg, #0077B6, #00B4D8) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'Book Antiqua', Palatino, serif !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
#  UNSOED LOGO (base64 embed – no external deps)
# ─────────────────────────────────────────────
UNSOED_LOGO_URL = "https://dinaspajak.com/wp-content/uploads/2023/07/Logo-UNSOED-e1691736987438.png"

# ─────────────────────────────────────────────
#  SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f"""
        <div style="text-align:center; padding: 1rem 0 .5rem;">
            <img src="{UNSOED_LOGO_URL}" style="height:72px; border-radius:8px; margin-bottom:.5rem;">
            <div style="font-family: 'Book Antiqua', Palatino, serif; font-size:.85rem;
                        color:#90E0EF; font-weight:600; letter-spacing:.06em;">
                UNIVERSITAS JENDERAL SOEDIRMAN
            </div>
            <div style="font-size:.75rem; color:#ADE8F4; margin-top:.25rem;">
                Praktikum Pengolahan Data Kelautan
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">🧭 Navigasi</div>', unsafe_allow_html=True)

    menu = st.radio(
        label="",
        options=["🏠 Beranda", "📊 Analisis Produksi", "🗺️ Analisis WPP", "🎣 Alat Tangkap", "🔍 Pencarian Data", "📋 Data Lengkap"],
        label_visibility="collapsed",
    )

    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">🔎 Filter Global</div>', unsafe_allow_html=True)

    all_wpp    = ["Semua"] + sorted(df["wpp"].astype(str).unique().tolist())
    sel_wpp    = st.selectbox("Wilayah WPP", all_wpp)

    all_ikan   = ["Semua"] + sorted(df["jenis_ikan"].unique().tolist())
    sel_ikan   = st.selectbox("Jenis Ikan", all_ikan)

    all_alat   = ["Semua"] + sorted(df["alat_tangkap"].unique().tolist())
    sel_alat   = st.selectbox("Alat Tangkap", all_alat)

    hasil_min, hasil_max = float(df["hasil_ton"].min()), float(df["hasil_ton"].max())
    sel_range  = st.slider("Rentang Hasil (ton)", hasil_min, hasil_max, (hasil_min, hasil_max), 0.05)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.markdown(
        '<div style="font-size:.72rem; color:#64A0B4; text-align:center; padding-top:.5rem;">'
        'Dashboard v2.0 · 2026<br>Data: 50 catatan tangkapan'
        '</div>',
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
#  APPLY FILTERS
# ─────────────────────────────────────────────
fdf = df.copy()
if sel_wpp  != "Semua": fdf = fdf[fdf["wpp"].astype(str) == sel_wpp]
if sel_ikan != "Semua": fdf = fdf[fdf["jenis_ikan"] == sel_ikan]
if sel_alat != "Semua": fdf = fdf[fdf["alat_tangkap"] == sel_alat]
fdf = fdf[(fdf["hasil_ton"] >= sel_range[0]) & (fdf["hasil_ton"] <= sel_range[1])]

# ─────────────────────────────────────────────
#  HERO BANNER (shared)
# ─────────────────────────────────────────────
FISH_BG = "https://i.pinimg.com/1200x/73/cf/f3/73cff34ed0e5fc2a2518777d1528bf48.jpg"

st.markdown(
    f"""
    <div class="hero-banner">
        <img class="bg" src="{FISH_BG}" alt="fishing background">
        <div class="hero-overlay">
            <div class="hero-text" style="flex:1;">
                <h1> Dashboard Data Hasil Penangkapan Ikan</h1>
                <p>Istamar Sholeh Febrinugraha · L1C024119 · Praktikum Pengolahan Data Kelautan</p>
            </div>
            <div class="hero-logo">
                <img src="{UNSOED_LOGO_URL}" alt="Logo UNSOED">
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
#  METRIC CARDS (shared top)
# ─────────────────────────────────────────────
m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.metric("Total Produksi", f"{fdf['hasil_ton'].sum():.2f} Ton")
with m2:
    st.metric("Jumlah Catatan", len(fdf))
with m3:
    st.metric("Jenis Ikan", fdf["jenis_ikan"].nunique())
with m4:
    st.metric("WPP Aktif", fdf["wpp"].nunique())
with m5:
    st.metric("Alat Tangkap", fdf["alat_tangkap"].nunique())

st.markdown('<hr class="ocean-divider">', unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  HELPER
# ─────────────────────────────────────────────
def section(icon, title):
    st.markdown(
        f'<div class="section-header"><span class="icon">{icon}</span>'
        f'<h2>{title}</h2></div>',
        unsafe_allow_html=True,
    )


def plotly_cfg(fig, h=380):
    fig.update_layout(
        height=h,
        margin=dict(l=10, r=10, t=40, b=10),
        font=dict(family="Book Antiqua, Palatino, serif", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="#FFFFFF",
            borderwidth=1,
            font=dict(size=11),
        ),
    )
    fig.update_xaxes(gridcolor="#FFFFFF", showgrid=True)
    fig.update_yaxes(gridcolor="#FFFFFF", showgrid=True)
    return fig


# ═══════════════════════════════════════════════════
#  PAGE: BERANDA
# ═══════════════════════════════════════════════════
if menu == "🏠 Beranda":
    section("📈", "Ringkasan Produksi")

    col_l, col_r = st.columns(2)

    with col_l:
        # Bar chart produksi per jenis ikan
        prod_ikan = (
            fdf.groupby("jenis_ikan")["hasil_ton"]
            .sum()
            .sort_values(ascending=True)
            .reset_index()
        )
        fig = px.bar(
            prod_ikan,
            x="hasil_ton",
            y="jenis_ikan",
            orientation="h",
            color="hasil_ton",
            color_continuous_scale=["#90E0EF", "#0077B6", "#023E8A"],
            labels={"hasil_ton": "Hasil (ton)", "jenis_ikan": ""},
            title="🐠 Total Produksi per Jenis Ikan",
        )
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(plotly_cfg(fig, 420), use_container_width=True)

    with col_r:
        # Pie / donut WPP
        prod_wpp = fdf.groupby("wpp")["hasil_ton"].sum().reset_index()
        fig = px.pie(
            prod_wpp,
            values="hasil_ton",
            names="wpp",
            hole=0.45,
            color_discrete_sequence=OCEAN_PALETTE,
            title="🗺️ Distribusi Produksi per WPP",
        )
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(plotly_cfg(fig, 420), use_container_width=True)

    col_a, col_b = st.columns(2)

    with col_a:
        # Top 5 tangkapan terbesar
        section("🏆", "Top 5 Tangkapan Terbesar")
        top5 = fdf.nlargest(5, "hasil_ton")[["id_log", "jenis_ikan", "alat_tangkap", "wpp", "hasil_ton"]]
        top5.columns = ["ID Log", "Jenis Ikan", "Alat Tangkap", "WPP", "Hasil (ton)"]
        st.dataframe(top5, use_container_width=True, hide_index=True)

    with col_b:
        # Distribusi kategori hasil
        section("📊", "Distribusi Kategori Hasil")
        kat = fdf["kategori_hasil"].value_counts().reset_index()
        kat.columns = ["Kategori", "Jumlah"]
        fig = px.bar(
            kat,
            x="Kategori",
            y="Jumlah",
            color="Kategori",
            color_discrete_sequence=OCEAN_PALETTE,
            text="Jumlah",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, title="Sebaran Kategori Hasil Tangkapan")
        st.plotly_chart(plotly_cfg(fig, 320), use_container_width=True)

    # Timeline tangkapan
    section("📅", "Timeline Tangkapan")
    tl = (
        fdf.dropna(subset=["tgl_parsed"])
        .sort_values("tgl_parsed")
        .groupby("tgl_parsed")["hasil_ton"]
        .sum()
        .reset_index()
    )
    fig = px.area(
        tl,
        x="tgl_parsed",
        y="hasil_ton",
        color_discrete_sequence=["#0077B6"],
        labels={"tgl_parsed": "Tanggal", "hasil_ton": "Hasil (ton)"},
        title="Tren Harian Total Tangkapan",
    )
    fig.update_traces(fill="tozeroy", fillcolor="rgba(0,119,182,.15)")
    st.plotly_chart(plotly_cfg(fig, 280), use_container_width=True)


# ═══════════════════════════════════════════════════
#  PAGE: ANALISIS PRODUKSI
# ═══════════════════════════════════════════════════
elif menu == "📊 Analisis Produksi":
    section("📊", "Analisis Produksi Detail")

    tab1, tab2, tab3 = st.tabs(["📦 Per Jenis Ikan", "📈 Tren Waktu", "🎯 Perbandingan"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            prod = fdf.groupby("jenis_ikan")["hasil_ton"].agg(["sum", "mean", "count"]).reset_index()
            prod.columns = ["Jenis Ikan", "Total (ton)", "Rata-rata (ton)", "Frekuensi"]
            prod = prod.sort_values("Total (ton)", ascending=False)
            fig = px.bar(
                prod,
                x="Jenis Ikan",
                y="Total (ton)",
                color="Total (ton)",
                color_continuous_scale=["#ADE8F4", "#0077B6", "#012A4A"],
                text="Total (ton)",
                title="Total Produksi per Jenis Ikan",
            )
            fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
            fig.update_coloraxes(showscale=False)
            fig.update_xaxes(tickangle=-35)
            st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

        with col2:
            fig = px.scatter(
                prod,
                x="Frekuensi",
                y="Total (ton)",
                size="Total (ton)",
                color="Jenis Ikan",
                color_discrete_sequence=OCEAN_PALETTE,
                text="Jenis Ikan",
                title="Frekuensi vs Total Produksi",
            )
            fig.update_traces(textposition="top center")
            st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

        st.dataframe(prod, use_container_width=True, hide_index=True)

    with tab2:
        tl_full = (
            fdf.dropna(subset=["tgl_parsed"])
            .sort_values("tgl_parsed")
        )
        fig = px.line(
            tl_full,
            x="tgl_parsed",
            y="hasil_ton",
            color="jenis_ikan",
            markers=True,
            color_discrete_sequence=OCEAN_PALETTE,
            labels={"tgl_parsed": "Tanggal", "hasil_ton": "Hasil (ton)", "jenis_ikan": "Jenis Ikan"},
            title="📈 Tren Tangkapan per Jenis Ikan",
        )
        st.plotly_chart(plotly_cfg(fig, 450), use_container_width=True)

        # Heatmap (pivot)
        if len(tl_full) > 0:
            pivot = tl_full.pivot_table(
                index="jenis_ikan",
                columns=tl_full["tgl_parsed"].dt.strftime("%d %b"),
                values="hasil_ton",
                aggfunc="sum",
                fill_value=0,
            )
            fig = px.imshow(
                pivot,
                color_continuous_scale="Blues",
                title="Heatmap Produksi (Jenis Ikan × Tanggal)",
                aspect="auto",
            )
            st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            fig = px.box(
                fdf,
                x="jenis_ikan",
                y="hasil_ton",
                color="jenis_ikan",
                color_discrete_sequence=OCEAN_PALETTE,
                title="Distribusi Hasil per Jenis Ikan",
            )
            fig.update_xaxes(tickangle=-35)
            fig.update_layout(showlegend=False)
            st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

        with c2:
            fig = px.violin(
                fdf,
                x="jenis_ikan",
                y="hasil_ton",
                color="jenis_ikan",
                box=True,
                color_discrete_sequence=OCEAN_PALETTE,
                title="Violin Plot Hasil per Jenis Ikan",
            )
            fig.update_xaxes(tickangle=-35)
            fig.update_layout(showlegend=False)
            st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)


# ═══════════════════════════════════════════════════
#  PAGE: ANALISIS WPP
# ═══════════════════════════════════════════════════
elif menu == "🗺️ Analisis WPP":
    section("🗺️", "Analisis Wilayah Pengelolaan Perikanan (WPP)")

    st.info(
        " WPP (Wilayah Pengelolaan Perikanan) adalah pembagian wilayah laut Indonesia "
        "untuk tujuan pengelolaan sumber daya perikanan. Data ini mencakup WPP: "
        + ", ".join(sorted(df["wpp"].astype(str).unique())),
        icon="🌊",
    )

    col1, col2 = st.columns(2)
    with col1:
        wpp_prod = fdf.groupby("wpp")["hasil_ton"].sum().reset_index().sort_values("hasil_ton", ascending=False)
        fig = px.funnel(
            wpp_prod,
            x="hasil_ton",
            y="wpp",
            color="wpp",
            color_discrete_sequence=OCEAN_PALETTE,
            title="🎯 Produksi per WPP (Funnel)",
            labels={"hasil_ton": "Hasil (ton)", "wpp": "WPP"},
        )
        st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

    with col2:
        wpp_ikan = fdf.groupby(["wpp", "jenis_ikan"])["hasil_ton"].sum().reset_index()
        fig = px.bar(
            wpp_ikan,
            x="wpp",
            y="hasil_ton",
            color="jenis_ikan",
            barmode="stack",
            color_discrete_sequence=OCEAN_PALETTE,
            title="🐠 Komposisi Jenis Ikan per WPP",
            labels={"hasil_ton": "Hasil (ton)", "wpp": "WPP", "jenis_ikan": "Jenis Ikan"},
        )
        st.plotly_chart(plotly_cfg(fig, 400), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        wpp_alat = fdf.groupby(["wpp", "alat_tangkap"])["hasil_ton"].sum().reset_index()
        fig = px.bar(
            wpp_alat,
            x="wpp",
            y="hasil_ton",
            color="alat_tangkap",
            barmode="group",
            color_discrete_sequence=OCEAN_PALETTE,
            title="🎣 Alat Tangkap per WPP",
            labels={"hasil_ton": "Hasil (ton)", "wpp": "WPP"},
        )
        st.plotly_chart(plotly_cfg(fig, 380), use_container_width=True)

    with c2:
        wpp_stat = fdf.groupby("wpp")["hasil_ton"].agg(["sum", "mean", "max", "count"]).reset_index()
        wpp_stat.columns = ["WPP", "Total (ton)", "Rata-rata (ton)", "Maks (ton)", "Frekuensi"]
        fig = go.Figure(
            data=go.Scatterpolar(
                r=wpp_stat["Total (ton)"].tolist(),
                theta=wpp_stat["WPP"].astype(str).tolist(),
                fill="toself",
                fillcolor="rgba(0,119,182,.25)",
                line_color="#0077B6",
                name="Total Produksi",
            )
        )
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            title="🕸️ Radar Produksi per WPP",
            showlegend=False,
            height=380,
            font=dict(family="Book Antiqua, Palatino, serif"),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

    section("📋", "Statistik per WPP")
    st.dataframe(wpp_stat, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════
#  PAGE: ALAT TANGKAP
# ═══════════════════════════════════════════════════
elif menu == "🎣 Alat Tangkap":
    section("🎣", "Analisis Alat Tangkap")

    col1, col2 = st.columns([3, 2])
    with col1:
        alat_prod = (
            fdf.groupby("alat_tangkap")["hasil_ton"]
            .agg(["sum", "mean", "count"])
            .reset_index()
            .sort_values("sum", ascending=True)
        )
        alat_prod.columns = ["Alat Tangkap", "Total (ton)", "Rata-rata (ton)", "Frekuensi"]
        fig = px.bar(
            alat_prod,
            x="Total (ton)",
            y="Alat Tangkap",
            orientation="h",
            color="Total (ton)",
            color_continuous_scale=["#90E0EF", "#0077B6", "#012A4A"],
            text="Total (ton)",
            title="⚖️ Total Produksi per Alat Tangkap",
        )
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(plotly_cfg(fig, 420), use_container_width=True)

    with col2:
        fig = px.pie(
            fdf.groupby("alat_tangkap").size().reset_index(name="count"),
            values="count",
            names="alat_tangkap",
            hole=0.4,
            color_discrete_sequence=OCEAN_PALETTE,
            title="📊 Frekuensi Penggunaan Alat",
        )
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(plotly_cfg(fig, 420), use_container_width=True)

    # Treemap alat × jenis ikan
    section("🌲", "Treemap Alat Tangkap × Jenis Ikan")
    tree = fdf.groupby(["alat_tangkap", "jenis_ikan"])["hasil_ton"].sum().reset_index()
    fig = px.treemap(
        tree,
        path=["alat_tangkap", "jenis_ikan"],
        values="hasil_ton",
        color="hasil_ton",
        color_continuous_scale=["#ADE8F4", "#0077B6", "#023E8A"],
        title="Komposisi Tangkapan per Alat & Jenis Ikan",
    )
    st.plotly_chart(plotly_cfg(fig, 480), use_container_width=True)

    # Sunburst WPP > Alat > Ikan
    section("☀️", "Sunburst WPP → Alat → Ikan")
    sun = fdf.groupby(["wpp", "alat_tangkap", "jenis_ikan"])["hasil_ton"].sum().reset_index()
    fig = px.sunburst(
        sun,
        path=["wpp", "alat_tangkap", "jenis_ikan"],
        values="hasil_ton",
        color="hasil_ton",
        color_continuous_scale=["#CAF0F8", "#00B4D8", "#012A4A"],
        title="Hierarki: WPP → Alat Tangkap → Jenis Ikan",
    )
    st.plotly_chart(plotly_cfg(fig, 520), use_container_width=True)


# ═══════════════════════════════════════════════════
#  PAGE: PENCARIAN DATA
# ═══════════════════════════════════════════════════
elif menu == "🔍 Pencarian Data":
    section("🔍", "Pencarian & Filter Data")

    with st.expander("🔎 Pencarian Lanjutan", expanded=True):
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            q_id = st.text_input("🆔 Cari ID Log", placeholder="TQK-001")
        with sc2:
            q_ikan = st.text_input("🐠 Cari Jenis Ikan", placeholder="Tuna")
        with sc3:
            q_alat = st.text_input("🎣 Cari Alat Tangkap", placeholder="Longline")

        sc4, sc5 = st.columns(2)
        with sc4:
            sort_col = st.selectbox("Urutkan berdasarkan", ["hasil_ton", "wpp", "jenis_ikan", "alat_tangkap"])
        with sc5:
            sort_dir = st.radio("Urutan", ["Descending ↓", "Ascending ↑"], horizontal=True)

    # Apply search
    sdf = fdf.copy()
    if q_id:    sdf = sdf[sdf["id_log"].str.contains(q_id,    case=False, na=False)]
    if q_ikan:  sdf = sdf[sdf["jenis_ikan"].str.contains(q_ikan,  case=False, na=False)]
    if q_alat:  sdf = sdf[sdf["alat_tangkap"].str.contains(q_alat, case=False, na=False)]
    asc = sort_dir.startswith("Ascending")
    sdf = sdf.sort_values(sort_col, ascending=asc)

    st.markdown(
        f'<span class="info-badge">✅ {len(sdf)} hasil ditemukan dari {len(fdf)} data</span>',
        unsafe_allow_html=True,
    )
    st.markdown("")

    col_res, col_sum = st.columns([3, 1])
    with col_res:
        display_cols = ["id_log", "tgl_mendarat", "wpp", "jenis_ikan", "alat_tangkap", "hasil_ton"]
        st.dataframe(
            sdf[display_cols].rename(columns={
                "id_log": "ID Log",
                "tgl_mendarat": "Tgl Mendarat",
                "wpp": "WPP",
                "jenis_ikan": "Jenis Ikan",
                "alat_tangkap": "Alat Tangkap",
                "hasil_ton": "Hasil (ton)",
            }),
            use_container_width=True,
            hide_index=True,
            height=420,
        )

    with col_sum:
        st.markdown("**📊 Statistik Hasil Pencarian**")
        if len(sdf) > 0:
            st.metric("Total Produksi", f"{sdf['hasil_ton'].sum():.2f} ton")
            st.metric("Rata-rata", f"{sdf['hasil_ton'].mean():.2f} ton")
            st.metric("Maksimum", f"{sdf['hasil_ton'].max():.2f} ton")
            st.metric("Minimum", f"{sdf['hasil_ton'].min():.2f} ton")
        else:
            st.warning("Tidak ada data")

    # Download hasil pencarian
    st.download_button(
        "⬇️ Download Hasil Pencarian (CSV)",
        data=sdf.to_csv(index=False),
        file_name="hasil_pencarian.csv",
        mime="text/csv",
    )


# ═══════════════════════════════════════════════════
#  PAGE: DATA LENGKAP
# ═══════════════════════════════════════════════════
elif menu == "📋 Data Lengkap":
    section("📋", "Data Lengkap Hasil Penangkapan Ikan")

    tab_raw, tab_stat, tab_corr = st.tabs(["📄 Tabel Data", "📊 Statistik Deskriptif", "🔗 Korelasi"])

    with tab_raw:
        st.markdown(
            f'<span class="info-badge">📋 Menampilkan {len(fdf)} dari {len(df)} total catatan</span>',
            unsafe_allow_html=True,
        )
        st.markdown("")
        display = fdf[["id_log", "tgl_mendarat", "wpp", "jenis_ikan", "alat_tangkap", "hasil_ton", "kategori_hasil"]].copy()
        display.columns = ["ID Log", "Tgl Mendarat", "WPP", "Jenis Ikan", "Alat Tangkap", "Hasil (ton)", "Kategori"]
        st.dataframe(display, use_container_width=True, hide_index=True, height=500)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "⬇️ Download Data Terfilter (CSV)",
                data=fdf.to_csv(index=False),
                file_name="data_terfilter.csv",
                mime="text/csv",
            )
        with c2:
            st.download_button(
                "⬇️ Download Semua Data (CSV)",
                data=df.to_csv(index=False),
                file_name="data_lengkap.csv",
                mime="text/csv",
            )

    with tab_stat:
        stat = fdf.groupby("jenis_ikan")["hasil_ton"].agg(
            Total="sum",
            Rata_rata="mean",
            Std="std",
            Min="min",
            Max="max",
            Count="count",
        ).round(3).reset_index()
        stat.columns = ["Jenis Ikan", "Total (ton)", "Rata-rata", "Std Dev", "Min", "Max", "Frekuensi"]
        st.dataframe(stat, use_container_width=True, hide_index=True)

        # Distribusi histogram
        fig = px.histogram(
            fdf,
            x="hasil_ton",
            nbins=20,
            color_discrete_sequence=["#0077B6"],
            title="📊 Distribusi Hasil Tangkapan",
            labels={"hasil_ton": "Hasil (ton)", "count": "Frekuensi"},
        )
        fig.update_traces(marker_line_color="#023E8A", marker_line_width=1)
        st.plotly_chart(plotly_cfg(fig, 320), use_container_width=True)

    with tab_corr:
        st.markdown("**Korelasi antara WPP, Hasil Tangkapan, dan variabel numerik lainnya**")
        num_df = fdf[["wpp", "hasil_ton", "No"]].copy()
        corr = num_df.corr().round(3)
        fig = px.imshow(
            corr,
            text_auto=True,
            color_continuous_scale="Blues",
            title="🔗 Matriks Korelasi",
            aspect="auto",
        )
        st.plotly_chart(plotly_cfg(fig, 380), use_container_width=True)

        # Scatter matrix
        fig = px.scatter_matrix(
            fdf,
            dimensions=["wpp", "hasil_ton"],
            color="jenis_ikan",
            color_discrete_sequence=OCEAN_PALETTE,
            title="Scatter Matrix",
        )
        st.plotly_chart(plotly_cfg(fig, 420), use_container_width=True)


# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown('<hr class="ocean-divider">', unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="footer">
        <img src="{UNSOED_LOGO_URL}" style="height:32px; vertical-align:middle; margin-right:.5rem; border-radius:4px;">
        <strong>Dashboard Praktikum Pengolahan Data Kelautan</strong> · Universitas Jenderal Soedirman · 2026<br>
    </div>
    """,
    unsafe_allow_html=True,
)