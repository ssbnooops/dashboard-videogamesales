"""Dashboard Analisis Penjualan Video Game Dunia (1980–2016) — Streamlit + Plotly.

Jalankan:  streamlit run app.py
"""
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import analysis as A
NAMA = "Shabrina Budi Aldania"
NIM = "23090250013"
PRODI = "Sains Data"
MATKUL = "Visualisasi Data"
KAMPUS = "UIN SALATIGA"

SUMBER_URL = "https://www.kaggle.com/datasets/gregorut/videogamesales"
DATA_PATH = next((p for p in [Path(__file__).parent / "vgsales_clean.csv", Path(__file__).parent / "data" / "vgsales_clean.csv"] if p.exists()), Path(__file__).parent / "vgsales_clean.csv")

# Palet ungu pastel
INK = "#3B2F63"        
PURPLE = "#8E7CC3"     
PURPLE_L = "#A596E0"   
C_REG = {"Amerika Utara": "#7B61C9", "Eropa": "#E58BB6", "Jepang": "#5FB7A5", "Wilayah Lain": "#F0A868"}
C_ERA = {"≤ 1999": "#CBBFF0", "2000–2009": "#8E7CC3", "2010–2016": "#4B3A8C"}
SCALE = [[0, "#F3EEFF"], [1, "#9C86DB"]]

st.set_page_config(page_title="Dashboard Penjualan Video Game", page_icon="🎮", layout="wide")

st.markdown(
    f"""
    <style>
      .stApp {{ background: #F8F5FF; }}
      [data-testid="stSidebar"] {{ background: #EDE7FB; }}
      .block-container {{ padding-top: 2rem; max-width: 1200px; }}
      h2, h3 {{ color: {INK}; }}
      .hero {{ background: linear-gradient(120deg,#DCD2F8 0%,#E9E0FB 55%,#F5E6F7 100%);
               padding: 1.6rem 2rem; border-radius: 18px; color: {INK}; margin-bottom: 1rem;
               border: 1px solid #D5C9F3; }}
      .hero h1 {{ margin: 0 0 .3rem 0; font-size: 2rem; color: {INK}; }}
      .hero p {{ margin: 0; font-size: 1rem; color: #5A4A8A; }}
      .idtag {{ display:inline-block; background:#fff; padding:.25rem .75rem; border-radius: 999px;
                margin: .7rem .4rem 0 0; font-size:.82rem; color:{INK}; border:1px solid #D5C9F3; }}
      .kpi {{ background:#fff; border:1px solid #E1D8F7; border-radius:16px; padding:.9rem 1rem; text-align:center; }}
      .kpi .l {{ font-size:.8rem; color:#7A6BA8; }}
      .kpi .v {{ font-size:1.55rem; font-weight:700; color:{INK}; line-height:1.3; }}
      .intinya {{ background:#EDE7FB; border-left:6px solid {PURPLE}; border-radius:12px;
                  padding:.8rem 1.1rem; color:{INK}; font-size:1.05rem; margin:.2rem 0 .6rem 0; }}
      .baca {{ color:#6B5C99; font-size:.9rem; margin-bottom:.3rem; }}
      .card {{ background:#fff; border:1px solid #E1D8F7; border-radius:14px; padding:.8rem 1rem;
               height:100%; color:{INK}; font-size:.93rem; line-height:1.55; }}
      .card b.t {{ display:block; color:{PURPLE}; margin-bottom:.25rem; font-size:.9rem; }}
      .num {{ display:inline-block; background:{PURPLE}; color:#fff; border-radius:999px;
              width:2rem; height:2rem; line-height:2rem; text-align:center; margin-right:.5rem; font-size:1rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    return A.load(DATA_PATH)


raw = get_data()

st.markdown(
    f"""
    <div class="hero">
      <h1>🎮 Dashboard Penjualan Video Game Dunia (1980–2016)</h1>
      <p>Game apa yang paling laris, siapa penerbit terbesar, dan negara mana yang paling banyak membeli?</p>
      <span class="idtag">👤 {NAMA}</span><span class="idtag">🆔 {NIM}</span>
      <span class="idtag">🎓 {PRODI}</span><span class="idtag">📘 {MATKUL}</span><span class="idtag">🏫 {KAMPUS}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("ℹ️ Tentang dataset & sumber data", expanded=True):
    c1, c2 = st.columns([3, 2])
    c1.markdown(
        f"""
**Video Game Sales** berisi daftar video game yang terjual lebih dari 100.000 unit (data dari situs VGChartz).
Satu baris = satu judul game pada satu platform.

- **Ukuran:** {A.idn(len(raw), 0)} baris × 11 kolom, tahun rilis 1980–2016.
- **Data kategori:** `Name`, `Platform`, `Genre`, `Publisher`, `Year`.
- **Data angka:** `Rank`, `NA_Sales`, `EU_Sales`, `JP_Sales`, `Other_Sales`, `Global_Sales` (satuan **juta unit**).
- **Pembersihan:** 26 nama game yang mengandung tanda `;` (mis. *Steins;Gate*) sempat terpecah ke kolom lain dan sudah digabung
  kembali. 4 baris tahun 2017/2020 dibuang karena tidak lengkap. {int(raw['Year'].isna().sum())} baris tanpa tahun hanya
  dikecualikan dari grafik tren.
"""
    )
    c2.markdown(
        f"""
**Sumber data asli**

[Kaggle — Video Game Sales (gregorut)]({SUMBER_URL})

Data berasal dari VGChartz (`vgchartz.com`).

**Cara memakai:** ubah filter di panel kiri; semua grafik dan penjelasan ikut berubah.
"""
    )

st.sidebar.header("🎛️ Filter")
ymin, ymax = int(raw["Year"].min()), int(raw["Year"].max())
yr = st.sidebar.slider("Rentang tahun rilis", ymin, ymax, (ymin, ymax))
genres = st.sidebar.multiselect("Genre", sorted(raw["Genre"].unique()), default=[])
plats = st.sidebar.multiselect("Platform", raw["Platform"].value_counts().index.tolist(), default=[])
incl_na = st.sidebar.checkbox("Sertakan judul tanpa tahun rilis", value=True)
st.sidebar.caption("Kosongkan Genre/Platform untuk menampilkan semuanya.")

df = raw.copy()
df = df[df["Year"].between(yr[0], yr[1]) | (df["Year"].isna() & incl_na)]
if genres:
    df = df[df["Genre"].isin(genres)]
if plats:
    df = df[df["Platform"].isin(plats)]

if df.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Ubah filter di panel kiri.")
    st.stop()

st.sidebar.download_button("⬇️ Unduh data terfilter (CSV)", df.to_csv(index=False).encode("utf-8"),
                           "vgsales_terfilter.csv", "text/csv")

y_tbl, _ = A.yearly(df)
g_tbl = A.genre_table(df)
p_tbl = A.publisher_table(df, 1)
kpis = [
    ("Jumlah judul game", A.idn(len(df), 0)),
    ("Total terjual (juta unit)", A.idn(df["Global_Sales"].sum(), 0)),
    ("Genre terlaris", g_tbl.index[0]),
    ("Penerbit terbesar", p_tbl.index[0]),
    ("Tahun puncak", str(int(y_tbl.loc[y_tbl["Global_Sales"].idxmax(), "Year"])) if len(y_tbl) else "-"),
]
for col, (label, val) in zip(st.columns(5), kpis):
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{val}</div></div>', unsafe_allow_html=True)
st.write("")

LAYOUT = dict(template="plotly_white", font=dict(size=13, color=INK), margin=dict(l=10, r=10, t=50, b=10),
              separators=",.", legend=dict(orientation="h", y=-0.2), paper_bgcolor="rgba(0,0,0,0)",
              plot_bgcolor="#FFFFFF")

PL = A.plain(df)


def show(no, t, fig, key, baca):
    st.subheader(f"{no}. {t['judul']}")
    st.markdown(f'<div class="intinya">💡 <b>Intinya:</b> {PL[key]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="baca">👀 <b>Cara membaca:</b> {baca}</div>', unsafe_allow_html=True)
    st.caption(t["jenis"])
    fig.update_layout(**LAYOUT)
    st.plotly_chart(fig, width="stretch")
    st.markdown("**📖 Penjelasan lengkap**")
    items = [("🎯 Tujuan", t["tujuan"]), ("🧮 Variabel", t["variabel"]), ("📐 Alasan pilih grafik", t["alasan"]),
             ("🔎 Interpretasi", t["interpretasi"]), ("📈 Pola / anomali", t["pola"]), ("💡 Rekomendasi", t["rekomendasi"])]
    for row in (items[:3], items[3:]):
        for col, (h, body) in zip(st.columns(3), row):
            col.markdown(f'<div class="card"><b class="t">{h}</b>{body}</div>', unsafe_allow_html=True)
        st.write("")
    st.divider()


yl = y_tbl.rename(columns=A.REG).melt("Year", list(A.REG.values()), var_name="Wilayah", value_name="Penjualan")
f1 = px.line(yl, x="Year", y="Penjualan", color="Wilayah", markers=True, color_discrete_map=C_REG,
             labels={"Year": "Tahun rilis", "Penjualan": "Penjualan (juta unit)"},
             title="Penjualan per tahun menurut wilayah")
f1.update_layout(hovermode="x unified")
show(1, A.text_trend(df), f1, "trend", "Semakin tinggi garis, semakin banyak game terjual pada tahun itu. Tiap warna adalah satu wilayah.")

gt = g_tbl.reset_index().sort_values("total")
f2 = px.bar(gt, x="total", y="Genre", orientation="h", text=gt["total"].map(lambda v: A.idn(v, 0)),
            labels={"total": "Total penjualan global (juta unit)", "Genre": "Genre"},
            title="Total penjualan global per genre", color_discrete_sequence=[PURPLE_L])
f2.update_traces(textposition="outside", cliponaxis=False)
show(2, A.text_genre(df), f2, "genre", "Semakin panjang batang, semakin laris genre tersebut. Genre diurutkan dari yang paling laris di atas.")

rs = A.region_sum(df).reset_index()
rs.columns = ["Wilayah", "Penjualan"]
f3 = px.pie(rs, names="Wilayah", values="Penjualan", hole=0.55, color="Wilayah", color_discrete_map=C_REG,
            title="Kontribusi wilayah terhadap penjualan global")
f3.update_traces(textinfo="label+percent", sort=False, textfont_color=INK)
f3.add_annotation(text=f"{A.idn(rs['Penjualan'].sum(), 0)}<br>juta unit", showarrow=False, font=dict(size=16, color=INK))
show(3, A.text_region(df), f3, "region", "Seluruh lingkaran = 100% penjualan. Semakin besar irisan, semakin besar kontribusi wilayah itu.")

pt = A.publisher_table(df).reset_index()
f4 = px.treemap(pt, path=["Publisher"], values="total", color="rata", color_continuous_scale=SCALE,
                labels={"total": "Total penjualan (juta unit)", "rata": "Rata-rata/judul (juta unit)"},
                title="15 penerbit teratas: luas = total penjualan, warna = rata-rata per judul")
f4.update_traces(root_color="#F8F5FF", pathbar_visible=False, tiling_pad=0, marker_pad=dict(t=0, l=0, r=0, b=0), marker_line=dict(color="#F8F5FF", width=3), textfont_color=INK, textinfo="label+value",
                 texttemplate="%{label}<br>%{value:,.0f} jt",
                 hovertemplate="<b>%{label}</b><br>Total: %{value:,.1f} jt unit<br>Rata-rata/judul: %{color:.2f} jt<extra></extra>")
f4.update_layout(coloraxis_colorbar=dict(title="Rata-rata<br>per judul"))
show(4, A.text_publisher(df), f4, "publisher", "Kotak lebih besar = penerbit menjual lebih banyak. Warna lebih ungu tua = rata-rata penjualan per game lebih tinggi.")

sd = A.scatter_df(df).dropna(subset=["Era"])
f5 = px.scatter(sd, x="NA_Sales", y="EU_Sales", color="Era", color_discrete_map=C_ERA, log_x=True, log_y=True,
                hover_name="Name", hover_data={"Platform": True, "Genre": True, "Era": False},
                labels={"NA_Sales": "Penjualan Amerika Utara (juta unit, skala log)",
                        "EU_Sales": "Penjualan Eropa (juta unit, skala log)", "Era": "Era rilis"},
                title="Penjualan Amerika Utara vs Eropa per judul", opacity=0.6, render_mode="webgl")
show(5, A.text_scatter(df), f5, "scatter", "Satu titik = satu game. Makin ke kanan makin laris di Amerika Utara, makin ke atas makin laris di Eropa. Arahkan kursor untuk melihat nama game.")

order = df.groupby("Genre")["Global_Sales"].median().sort_values(ascending=False).index.tolist()
f6 = px.box(df, x="Genre", y="Global_Sales", log_y=True, category_orders={"Genre": order},
            color_discrete_sequence=[PURPLE], points="outliers", hover_name="Name",
            labels={"Genre": "Genre (urut median menurun)", "Global_Sales": "Penjualan global per judul (juta unit, skala log)"},
            title="Distribusi penjualan global per judul menurut genre")
show(6, A.text_box(df), f6, "box", "Kotak = tempat sebagian besar game berada, garis di dalam kotak = nilai tengah (median), titik di atas = game 'hit' yang luar biasa laris.")

hm = A.heat_matrix(df)
hm = hm.loc[hm["Jepang"].sort_values(ascending=False).index]
f7 = go.Figure(go.Heatmap(z=hm.values, x=hm.columns, y=hm.index, colorscale=[[0, "#F6F2FF"], [1, "#7B61C9"]], zmin=0,
                          text=hm.round(1).values, texttemplate="%{text}%", colorbar=dict(title="% dari<br>penjualan genre"),
                          hovertemplate="Genre: %{y}<br>Wilayah: %{x}<br>Porsi: %{z:.1f}%<extra></extra>"))
f7.update_layout(title="Porsi penjualan tiap genre menurut wilayah (%, tiap baris berjumlah 100%)",
                 xaxis_title="Wilayah", yaxis_title="Genre (urut porsi Jepang menurun)", yaxis_autorange="reversed")
show(7, A.text_heat(df), f7, "heat", "Baca per baris (genre). Warna lebih ungu tua = wilayah itu menyumbang porsi lebih besar dari penjualan genre tersebut.")

st.header("📝 Ringkasan Hasil Analisis dan Kesimpulan")
st.markdown("**Temuan utama**")
for line in A.summary(df):
    st.markdown(f"- {line}")
st.markdown(f'<div class="intinya"><b>Kesimpulan.</b> {A.conclusion(df)}</div>', unsafe_allow_html=True)
st.markdown(
    "**Keterbatasan.** Data berhenti di sekitar 2016, terutama mencakup penjualan ritel yang dilacak VGChartz "
    "(bukan unduhan digital), dan angka penjualan berupa estimasi sehingga hasil menggambarkan pola historis, bukan kondisi pasar saat ini."
)

with st.expander("🗂️ Lihat data terfilter"):
    st.dataframe(df.drop(columns=["Era"]), width="stretch", hide_index=True)

st.caption(f"Sumber dataset: [{SUMBER_URL}]({SUMBER_URL}) · Dibuat oleh {NAMA} ({NIM}) · {PRODI}, {KAMPUS}")
