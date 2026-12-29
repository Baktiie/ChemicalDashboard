import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Filter Chemical Use 2026",
    layout="wide",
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
# B=1, F=5, I=8, L=11, M=12, N=13, O=14, P=15
col_chemical = df.columns[1]   # Kolom B (Chemical)
col_po = df.columns[5]         # Kolom F (PO)
col_artikel = df.columns[8]    # Kolom I (Artikel)
col_proses = df.columns[11]    # Kolom L (Proses)
col_formula = df.columns[12]   # Kolom M (Formula)
col_adj = df.columns[13]       # Kolom N (Penambahan/Pengurangan)
col_awal = df.columns[14]      # Kolom O (Pakai Awal)
col_total = df.columns[15]     # Kolom P (Total Pakai)

st.title("Data Chemical Use 2026")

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
tabel = hasil[[
    col_po,
    col_artikel,
    col_proses,
    col_formula,
    col_adj,
    col_awal,
    col_total,
]].rename(columns={
    col_po: "PO",
    col_artikel: "Artikel",
    col_proses: "Proses",
    col_formula: "Formula",
    col_adj: "Adjusment",
    col_awal: "Pemakaian Awal",
    col_total: "Pemakaian Total",
})

st.caption(f"Menampilkan {len(tabel):,} baris data")
st.dataframe(tabel, use_container_width=True, hide_index=True)
