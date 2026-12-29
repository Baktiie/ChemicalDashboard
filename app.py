import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Filter Chemical Use 2026",
    layout="wide",
)

# Tema modern dengan palet #5B1A03, #EE7022, #FFC15C, #FFF4D2
st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(180deg, #FFF4D2 0%, #FFFDF7 45%, #FFFFFF 100%);
            color: #5B1A03;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1320px;
        }
        .app-header {
            background: linear-gradient(135deg, #5B1A03 0%, #7C280A 60%, #EE7022 100%);
            color: #FFF4D2;
            padding: 1.25rem 1.5rem;
            border-radius: 16px;
            border: 1px solid rgba(255, 193, 92, 0.45);
            box-shadow: 0 10px 24px rgba(91, 26, 3, 0.12);
            margin-bottom: 1.25rem;
        }
        .app-header h1 {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFF4D2;
        }
        .app-header p {
            margin: 0.35rem 0 0 0;
            font-size: 0.92rem;
            color: #FFC15C;
        }
        div[data-testid="stMultiSelect"] > label {
            color: #5B1A03 !important;
            font-weight: 600 !important;
        }
        div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF;
            border: 1.5px solid #FFC15C;
            border-radius: 12px;
        }
        div[data-testid="stMultiSelect"] span[data-baseweb="tag"] {
            background-color: #EE7022;
            color: #FFF4D2;
            border-radius: 8px;
        }
        .scorecard {
            background: #FFFFFF;
            border: 1.5px solid #FFC15C;
            border-left: 6px solid #EE7022;
            border-radius: 16px;
            padding: 1.15rem 1.35rem;
            box-shadow: 0 8px 20px rgba(91, 26, 3, 0.08);
            margin-bottom: 1.25rem;
        }
        .scorecard-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.9rem;
            gap: 0.75rem;
            flex-wrap: wrap;
        }
        .scorecard-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #5B1A03;
            letter-spacing: 0.01em;
        }
        .scorecard-badge {
            background: #FFF4D2;
            color: #5B1A03;
            border: 1px solid #FFC15C;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .scorecard-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.85rem;
        }
        @media (max-width: 900px) {
            .scorecard-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        .sc-item {
            background: #FFF4D2;
            border: 1px solid rgba(238, 112, 34, 0.28);
            border-radius: 12px;
            padding: 0.8rem 0.95rem;
        }
        .sc-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: #7C280A;
            margin-bottom: 0.25rem;
        }
        .sc-value {
            font-size: 1.25rem;
            font-weight: 700;
            color: #5B1A03;
            word-break: break-word;
        }
        .sc-sub {
            font-size: 0.75rem;
            color: #7C280A;
            margin-top: 0.2rem;
        }
        .row-badge {
            display: inline-block;
            background-color: #FFF4D2;
            color: #5B1A03;
            border: 1px solid #FFC15C;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 0.65rem;
        }
        div[data-testid="stDataFrame"] {
            border: 1.5px solid #FFC15C;
            border-radius: 14px;
            overflow: hidden;
            background-color: #FFFFFF;
            box-shadow: 0 6px 18px rgba(91, 26, 3, 0.06);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

SHEET_ID = "1u3wBvIZeBkItlbJGOTfTnSQDMsIkXgd07yFmIIgpN2A"
GID = "0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"


@st.cache_data(ttl=600, show_spinner="Memuat data sheet 2026...")
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url, low_memory=False)
    df.columns = df.columns.str.strip()
    return df


try:
    df = load_data(CSV_URL)
except Exception as e:
    st.error(
        "Gagal membaca Google Sheets. Pastikan izin sharing spreadsheet disetel ke "
        "'Anyone with the link can view'."
    )
    st.exception(e)
    st.stop()

# Ambil kolom sesuai posisi di sheet 2026
# B=1, F=5, G=6, I=8, L=11, M=12, N=13, O=14, P=15
col_chemical = df.columns[1]   # Kolom B (Chemical)
col_po = df.columns[5]         # Kolom F (PO)
col_sf = df.columns[6]         # Kolom G (Sf)
col_artikel = df.columns[8]    # Kolom I (Artikel)
col_proses = df.columns[11]    # Kolom L (Proses)
col_formula = df.columns[12]   # Kolom M (Formula)
col_adj = df.columns[13]       # Kolom N (Penambahan/Pengurangan)
col_awal = df.columns[14]      # Kolom O (Pakai Awal)
col_total = df.columns[15]     # Kolom P (Total Pakai)

st.markdown(
    """
    <div class="app-header">
        <h1>Data Chemical Use 2026</h1>
        <p>Filter pemakaian bahan kimia berdasarkan kolom Chemical (B:B)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Scorecard khusus AL SULPHATE (Kolom B)
chem_series = df[col_chemical].astype(str).str.strip()
al_df = df[chem_series.str.upper() == "AL SULPHATE"].copy()

al_total_pakai = pd.to_numeric(al_df[col_total], errors="coerce").fillna(0).sum()
al_adj = pd.to_numeric(al_df[col_adj], errors="coerce").fillna(0).sum()
al_total_po = al_df[col_po].dropna().astype(str).str.strip()
al_total_po = al_total_po[al_total_po != ""].nunique()

al_sf_series = al_df[col_sf].dropna().astype(str).str.strip()
al_sf_series = al_sf_series[al_sf_series != ""]
al_sf_numeric = pd.to_numeric(al_sf_series, errors="coerce").dropna()

if len(al_sf_series) == 0:
    al_sf_display = "-"
    al_sf_sub = "Kolom G kosong"
elif len(al_sf_numeric) == len(al_sf_series):
    al_sf_display = f"{al_sf_numeric.sum():,.2f}"
    al_sf_sub = f"{al_sf_series.nunique()} variasi SF"
else:
    sf_unique = sorted(al_sf_series.unique())
    al_sf_display = ", ".join(sf_unique[:3]) + ("..." if len(sf_unique) > 3 else "")
    al_sf_sub = f"{al_sf_series.nunique()} nilai unik (Kolom G)"

st.markdown(
    f"""
    <div class="scorecard">
        <div class="scorecard-top">
            <div class="scorecard-title">AL SULPHATE</div>
            <div class="scorecard-badge">Kolom B • {len(al_df):,} baris</div>
        </div>
        <div class="scorecard-grid">
            <div class="sc-item">
                <div class="sc-label">Total Penggunaan (Kolom P)</div>
                <div class="sc-value">{al_total_pakai:,.2f}</div>
                <div class="sc-sub">Akumulasi Total Pakai</div>
            </div>
            <div class="sc-item">
                <div class="sc-label">Adjustment (Kolom N)</div>
                <div class="sc-value">{al_adj:+,.2f}</div>
                <div class="sc-sub">Penambahan / Pengurangan</div>
            </div>
            <div class="sc-item">
                <div class="sc-label">Total PO (Kolom F)</div>
                <div class="sc-value">{al_total_po:,}</div>
                <div class="sc-sub">PO unik terdaftar</div>
            </div>
            <div class="sc-item">
                <div class="sc-label">SF (Kolom G)</div>
                <div class="sc-value">{al_sf_display}</div>
                <div class="sc-sub">{al_sf_sub}</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Filter langsung di halaman utama (tanpa panel kiri/sidebar)
opsi_chemical = sorted(df[col_chemical].dropna().astype(str).str.strip().unique())
pilihan_chemical = st.multiselect(
    "Filter Chemical (Kolom B)",
    options=opsi_chemical,
    placeholder="Pilih satu atau lebih chemical...",
)

if pilihan_chemical:
    hasil = df[df[col_chemical].astype(str).str.strip().isin(pilihan_chemical)]
else:
    hasil = df

# Susun tabel hasil sesuai kolom yang diminta
tabel = hasil[
    [
        col_po,
        col_artikel,
        col_proses,
        col_formula,
        col_adj,
        col_awal,
        col_total,
    ]
].rename(
    columns={
        col_po: "PO",
        col_artikel: "Artikel",
        col_proses: "Proses",
        col_formula: "Formula",
        col_adj: "Adjusment",
        col_awal: "Pemakaian Awal",
        col_total: "Pemakaian Total",
    }
)

for num_col in ["Adjusment", "Pemakaian Awal", "Pemakaian Total"]:
    tabel[num_col] = pd.to_numeric(tabel[num_col], errors="coerce")

st.markdown(
    f'<div class="row-badge">Menampilkan {len(tabel):,} baris data • Scroll untuk melihat baris ke-7 dst.</div>',
    unsafe_allow_html=True,
)

TABLE_HEIGHT_6_ROWS = 260

st.dataframe(
    tabel,
    use_container_width=True,
    hide_index=True,
    height=TABLE_HEIGHT_6_ROWS,
    column_config={
        "PO": st.column_config.TextColumn("PO", width="medium"),
        "Artikel": st.column_config.TextColumn("Artikel", width="large"),
        "Proses": st.column_config.TextColumn("Proses", width="small"),
        "Formula": st.column_config.TextColumn("Formula", width="medium"),
        "Adjusment": st.column_config.NumberColumn(
            "Adj.",
            width="small",
            format="%.2f",
        ),
        "Pemakaian Awal": st.column_config.NumberColumn(
            "Pemakaian Awal",
            width="small",
            format="%.2f",
        ),
        "Pemakaian Total": st.column_config.NumberColumn(
            "Pemakaian Total",
            width="small",
            format="%.2f",
        ),
    },
)
