import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Chemical Use Dashboard 2026",
    page_icon="🧪",
    layout="wide",
)

# Custom CSS untuk tampilan kartu KPI yang modern
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetric"] label {
        color: #64748b;
        font-size: 0.85rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

SHEET_ID = "1u3wBvIZeBkItlbJGOTfTnSQDMsIkXgd07yFmIIgpN2A"
GID = "0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

@st.cache_data(ttl=600, show_spinner="Memuat data Chemical Use...")
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url, low_memory=False)
    df.columns = df.columns.str.strip()

    text_cols = ["Chemical", "PO", "Sub Proses", "Artikel", "Kulit", "Warna", "Proses", "Formula"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace({"nan": "-", "": "-"})

    df["Tanggal"] = pd.to_datetime(df["Tanggal"], dayfirst=True, errors="coerce")
    for num_col in ["Week", "month", "Penambahan/Pengurangan", "Pakai Awal", "Total Pakai"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0)

    df = df.dropna(subset=["Tanggal"])
    return df

try:
    df = load_data(CSV_URL)
except Exception:
    st.error(
        "Gagal membaca Google Sheets secara langsung. Pastikan izin sharing spreadsheet disetel ke "
        "'Anyone with the link can view' atau gunakan Service Account / upload file CSV."
    )
    st.stop()

# Sidebar Filter
st.sidebar.header("Filter Data")
min_date, max_date = df["Tanggal"].min().date(), df["Tanggal"].max().date()
date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

kulit_opts = sorted(df["Kulit"].unique())
selected_kulit = st.sidebar.multiselect("Jenis Kulit", kulit_opts, default=kulit_opts)

proses_opts = sorted(df["Proses"].unique())
selected_proses = st.sidebar.multiselect("Proses", proses_opts, default=proses_opts)

sub_opts = sorted(df["Sub Proses"].unique())
selected_sub = st.sidebar.multiselect("Sub Proses", sub_opts, default=[])

filtered = df[df["Kulit"].isin(selected_kulit) & df["Proses"].isin(selected_proses)]
if selected_sub:
    filtered = filtered[filtered["Sub Proses"].isin(selected_sub)]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered = filtered[(filtered["Tanggal"] >= start) & (filtered["Tanggal"] <= end)]

# Header
st.title("🧪 Chemical Use Dashboard")
st.caption(f"Monitoring pemakaian bahan kimia produksi 2026 • Menampilkan **{len(filtered):,}** baris data")

# KPI Cards
k1, k2, k3, k4 = st.columns(4)
total_pakai = filtered["Total Pakai"].sum()
pakai_awal = filtered["Pakai Awal"].sum()
total_adj = filtered["Penambahan/Pengurangan"].sum()
jml_po = filtered["PO"].nunique()

k1.metric("Total Pemakaian", f"{total_pakai:,.2f}")
k2.metric("Pakai Awal", f"{pakai_awal:,.2f}")
k3.metric(
    "Penambahan / Pengurangan",
    f"{total_adj:,.2f}",
    delta=f"{(total_adj / pakai_awal * 100):.1f}% dari awal" if pakai_awal else None,
)
k4.metric("Jumlah PO Aktif", f"{jml_po:,}")

st.write("")

# Tabs
tab_overview, tab_efficiency, tab_detail = st.tabs(
    ["📊 Overview", "⚠️ Efisiensi & Re-Proses", "📋 Detail Data"]
)

with tab_overview:
    c1, c2 = st.columns([1.4, 1])

    with c1:
        st.subheader("Tren Pemakaian Harian")
        daily = filtered.groupby("Tanggal", as_index=False)["Total Pakai"].sum()
        fig_trend = px.area(
            daily,
            x="Tanggal",
            y="Total Pakai",
            color_discrete_sequence=["#2563eb"],
            template="plotly_white",
        )
        fig_trend.update_layout(margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="Total Pakai")
        st.plotly_chart(fig_trend, use_container_width=True)

    with c2:
        st.subheader("Top 10 Chemical Terbanyak")
        top_chem = (
            filtered.groupby("Chemical", as_index=False)["Total Pakai"]
            .sum()
            .nlargest(10, "Total Pakai")
            .sort_values("Total Pakai", ascending=True)
        )
        fig_top = px.bar(
            top_chem,
            x="Total Pakai",
            y="Chemical",
            orientation="h",
            color_discrete_sequence=["#0f766e"],
            template="plotly_white",
        )
        fig_top.update_layout(margin=dict(l=0, r=0, t=10, b=0), xaxis_title="Total Pakai", yaxis_title="")
        st.plotly_chart(fig_top, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Komposisi Berdasarkan Jenis Kulit")
        by_kulit = filtered.groupby("Kulit", as_index=False)["Total Pakai"].sum()
        fig_kulit = px.pie(by_kulit, names="Kulit", values="Total Pakai", hole=0.5, template="plotly_white")
        fig_kulit.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_kulit, use_container_width=True)

    with c4:
        st.subheader("Pemakaian per Proses")
        by_proses = (
            filtered.groupby("Proses", as_index=False)["Total Pakai"]
            .sum()
            .sort_values("Total Pakai", ascending=False)
        )
        fig_proses = px.bar(
            by_proses,
            x="Proses",
            y="Total Pakai",
            color_discrete_sequence=["#475569"],
            template="plotly_white",
        )
        fig_proses.update_layout(margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="Total Pakai")
        st.plotly_chart(fig_proses, use_container_width=True)

with tab_efficiency:
    st.subheader("Ringkasan Penambahan / Pengurangan & Re-Proses")
    col_e1, col_e2 = st.columns(2)

    with col_e1:
        reprocess = filtered[
            filtered["Sub Proses"].str.contains("RE", case=False, na=False)
            | filtered["Proses"].str.contains("ULANG", case=False, na=False)
        ]
        st.info(
            f"Total pemakaian kategori **Re-Proses / P. Ulang**: **{reprocess['Total Pakai'].sum():,.2f}** "
            f"({len(reprocess):,} transaksi)"
        )
        if not reprocess.empty:
            rep_top = (
                reprocess.groupby("Chemical", as_index=False)["Total Pakai"]
                .sum()
                .nlargest(10, "Total Pakai")
            )
            fig_rep = px.bar(
                rep_top,
                x="Chemical",
                y="Total Pakai",
                color_discrete_sequence=["#dc2626"],
                template="plotly_white",
            )
            fig_rep.update_layout(margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="Total Pakai")
            st.plotly_chart(fig_rep, use_container_width=True)

    with col_e2:
        adj_data = filtered[filtered["Penambahan/Pengurangan"] != 0]
        if adj_data.empty:
            st.success("Tidak ada baris dengan nilai Penambahan/Pengurangan pada filter ini.")
        else:
            adj_top = (
                adj_data.groupby("Chemical", as_index=False)["Penambahan/Pengurangan"]
                .sum()
                .sort_values("Penambahan/Pengurangan", ascending=False)
                .head(10)
            )
            fig_adj = px.bar(
                adj_top,
                x="Chemical",
                y="Penambahan/Pengurangan",
                color_discrete_sequence=["#d97706"],
                template="plotly_white",
            )
            fig_adj.update_layout(margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fig_adj, use_container_width=True)

with tab_detail:
    st.subheader("Eksplorasi Data Mentah")
    search = st.text_input(
        "Cari PO, Chemical, Artikel, atau Warna",
        placeholder="Contoh: SNOW WHITE atau A.2025...",
    )
    detail_df = filtered.copy()
    if search:
        mask = (
            detail_df["PO"].str.contains(search, case=False, na=False)
            | detail_df["Chemical"].str.contains(search, case=False, na=False)
            | detail_df["Artikel"].str.contains(search, case=False, na=False)
            | detail_df["Warna"].str.contains(search, case=False, na=False)
        )
        detail_df = detail_df[mask]

    st.dataframe(detail_df.head(1000), use_container_width=True, hide_index=True)
    if len(detail_df) > 1000:
        st.caption(
            "Menampilkan 1.000 baris pertama untuk menjaga kecepatan browser. "
            "Gunakan tombol di bawah untuk mengunduh semua hasil filter."
        )

    csv_bytes = detail_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Hasil Filter (CSV)",
        data=csv_bytes,
        file_name="chemical_use_filtered.csv",
        mime="text/csv",
    )
