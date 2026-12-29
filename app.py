import textwrap
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Filter Chemical Use 2026",
    layout="wide",
)

# Tema modern dengan palet #5B1A03, #EE7022, #FFC15C, #FFF4D2
st.markdown(
    textwrap.dedent(
        """
        <style>
            .stApp {
                background: linear-gradient(180deg, #FFF4D2 0%, #FFFDF7 45%, #FFFFFF 100%);
                color: #5B1A03;
            }
            .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 1440px;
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
                margin-bottom: 1.25rem;
            }
            .sc-card {
                background: #FFFFFF;
                border: 1.5px solid #FFC15C;
                border-top: 4px solid #EE7022;
                border-radius: 14px;
                padding: 0.8rem 0.9rem;
                box-shadow: 0 6px 16px rgba(91, 26, 3, 0.06);
                margin-bottom: 0.75rem;
            }
            .sc-title {
                font-size: 0.88rem;
                font-weight: 700;
                color: #5B1A03;
                margin-bottom: 0.55rem;
                padding-bottom: 0.35rem;
                border-bottom: 1px solid #FFF4D2;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
            .sc-metrics {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 0.4rem 0.5rem;
            }
            .sc-metric {
                background: #FFF4D2;
                border-radius: 8px;
                padding: 0.38rem 0.5rem;
            }
            .sc-k {
                font-size: 0.68rem;
                color: #7C280A;
                font-weight: 600;
                line-height: 1.1;
            }
            .sc-v {
                font-size: 0.9rem;
                font-weight: 700;
                color: #5B1A03;
                margin-top: 0.12rem;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
        </style>
        """
    ),
    unsafe_allow_html=True,
)

SHEET_ID = "1u3wBvIZeBkItlbJGOTfTnSQDMsIkXgd07yFmIIgpN2A"
GID = "0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

# Daftar chemical untuk scorecard (otomatis dibagi 5 per baris)
SCORECARD_CHEMICALS = [
    "AL SULPHATE",
    "BIOCIDE C-3",
    "CHROMOSAL B",
    "FORMALINE 37 %",
    "FORMIC ACID CINA 94%",
    "GELLON PK CONC",
    "KMN 04",
    "NOVALTAN AL",
    "NOVALTAN PF",
    "PELLAN 802",
]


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
col_chemical = df.columns[1]   # B
col_po = df.columns[5]         # F
col_sf = df.columns[6]         # G
col_artikel = df.columns[8]    # I
col_proses = df.columns[11]    # L
col_formula = df.columns[12]   # M
col_adj = df.columns[13]       # N
col_awal = df.columns[14]      # O
col_total = df.columns[15]     # P

st.markdown(
    '<div class="app-header"><h1>Data Chemical Use 2026</h1><p>Filter pemakaian bahan kimia berdasarkan Chemical</p></div>',
    unsafe_allow_html=True,
)

# Filter langsung di halaman utama (tanpa panel kiri/sidebar)
opsi_chemical = sorted(df[col_chemical].dropna().astype(str).str.strip().unique())
pilihan_chemical = st.multiselect(
    "Filter Chemical",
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

# Scorecard per Chemical (5 per baris) di bawah tabel
chem_series = df[col_chemical].astype(str).str.strip()
cols_per_row = 5

for start in range(0, len(SCORECARD_CHEMICALS), cols_per_row):
    batch = SCORECARD_CHEMICALS[start : start + cols_per_row]
    cols = st.columns(cols_per_row)

    for idx, chem_name in enumerate(batch):
        sub = df[chem_series.str.upper() == chem_name.upper()]

        total_pakai = pd.to_numeric(sub[col_total], errors="coerce").fillna(0).sum()
        adj = pd.to_numeric(sub[col_adj], errors="coerce").fillna(0).sum()

        po_clean = sub[col_po].dropna().astype(str).str.strip()
        total_po = po_clean[po_clean != ""].nunique()

        sf_total = pd.to_numeric(sub[col_sf], errors="coerce").fillna(0).sum()

        card_html = (
            f'<div class="sc-card">'
            f'<div class="sc-title" title="{chem_name}">{chem_name}</div>'
            f'<div class="sc-metrics">'
            f'<div class="sc-metric"><div class="sc-k">Total Penggunaan</div><div class="sc-v">{total_pakai:,.2f}</div></div>'
            f'<div class="sc-metric"><div class="sc-k">Adjustment</div><div class="sc-v">{adj:+,.2f}</div></div>'
            f'<div class="sc-metric"><div class="sc-k">Total PO</div><div class="sc-v">{total_po:,}</div></div>'
            f'<div class="sc-metric"><div class="sc-k">Total SF</div><div class="sc-v">{sf_total:,.2f}</div></div>'
            f'</div>'
            f'</div>'
        )
        cols[idx].markdown(card_html, unsafe_allow_html=True)
