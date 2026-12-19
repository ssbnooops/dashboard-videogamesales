"""Fungsi analisis: menghitung angka dari data (sudah terfilter) dan menyusun teks interpretasi.

Semua angka dalam teks dihitung langsung dari DataFrame, sehingga penjelasan selalu
sesuai dengan filter yang dipilih pengguna di dashboard.
"""
import numpy as np
import pandas as pd

REG = {
    "NA_Sales": "Amerika Utara",
    "EU_Sales": "Eropa",
    "JP_Sales": "Jepang",
    "Other_Sales": "Wilayah Lain",
}


def idn(x, d=1):
    """Format angka gaya Indonesia: 1.234,5"""
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, d=1):
    return idn(x, d) + "%"


def load(path):
    df = pd.read_csv(path)
    df["Year"] = df["Year"].astype("Int64")
    df = df[(df["Year"].isna()) | (df["Year"] <= 2016)].copy()  # 2017 & 2020 hanya 4 baris (tidak lengkap)
    df["Publisher"] = df["Publisher"].fillna("Unknown")
    df["Era"] = pd.cut(
        df["Year"].astype("float"),
        bins=[0, 1999, 2009, 2016],
        labels=["≤ 1999", "2000–2009", "2010–2016"],
    )
    return df

# 1. Tren tahunan
def yearly(df):
    d = df.dropna(subset=["Year"])
    return d.groupby("Year")[list(REG) + ["Global_Sales"]].sum().reset_index(), d.groupby("Year").size()


def text_trend(df):
    y, n = yearly(df)
    t = dict(
        judul="Tren Penjualan Game per Wilayah (Line Chart)",
        jenis="Jenis grafik: Line chart multi-seri (4 garis, satu per wilayah) · Sumbu X: tahun rilis · Sumbu Y: penjualan (juta unit)",
        tujuan="Melihat bagaimana penjualan game berkembang dari tahun ke tahun dan wilayah mana yang menggerakkan pertumbuhan atau penurunan.",
        variabel="Year (numerik/waktu) dan NA_Sales, EU_Sales, JP_Sales, Other_Sales (numerik, juta unit), dijumlahkan per tahun.",
        alasan="Line chart adalah bentuk paling tepat untuk data berurutan waktu karena kemiringan garis langsung memperlihatkan kenaikan, penurunan, dan titik puncak.",
    )
    if len(y) < 2:
        t.update(interpretasi="Rentang tahun yang dipilih terlalu sempit untuk membaca tren; perlebar filter tahun.",
                 pola="Tidak cukup titik waktu untuk menilai pola.",
                 rekomendasi="Gunakan minimal dua tahun agar tren dapat dianalisis.")
        return t
    gi = y["Global_Sales"].idxmax()
    py, pv = int(y.loc[gi, "Year"]), y.loc[gi, "Global_Sales"]
    y0, v0 = int(y.iloc[0]["Year"]), y.iloc[0]["Global_Sales"]
    yl, vl = int(y.iloc[-1]["Year"]), y.iloc[-1]["Global_Sales"]
    diff = y["Global_Sales"].diff()
    up = int(y.loc[diff.idxmax(), "Year"]); upv = diff.max()
    dn = int(y.loc[diff.idxmin(), "Year"]); dnv = diff.min()
    reg_peak = {REG[c]: int(y.loc[y[c].idxmax(), "Year"]) for c in REG}
    t["interpretasi"] = (
        f"Penjualan global berawal dari {idn(v0)} juta unit pada {y0}, mencapai puncak {idn(pv)} juta unit pada {py}, "
        f"dan berakhir di {idn(vl)} juta unit pada {yl}. Puncak per wilayah: "
        + ", ".join(f"{k} ({v})" for k, v in reg_peak.items()) + "."
    )
    t["pola"] = (
        f"Lonjakan tahunan terbesar terjadi pada {up} (+{idn(upv)} juta unit) dan penurunan tahunan terbesar pada {dn} "
        f"({idn(dnv)} juta unit). "
    )
    if yl == 2016:
        t["pola"] += (
            f"Jumlah judul tercatat {int(n.iloc[-1])} pada {yl} dibanding {int(n.iloc[-2])} pada {int(y.iloc[-2]['Year'])}; "
            f"penurunan di tahun terakhir kemungkinan besar mencerminkan data yang belum lengkap (dataset berhenti sekitar 2016), "
            f"sehingga tidak boleh langsung dibaca sebagai runtuhnya pasar."
        )
    else:
        t["pola"] += "Perubahan tajam antartahun umumnya berkaitan dengan pergantian generasi konsol dan jumlah judul yang dirilis pada tahun tersebut."
    top_reg = max(reg_peak, key=lambda k: y[[c for c in REG if REG[c] == k][0]].sum())
    t["rekomendasi"] = (
        f"Pada filter ini {top_reg} memiliki penjualan kumulatif terbesar sehingga layak menjadi pasar prioritas, tetapi tetap pantau "
        "siklus konsol karena puncak penjualan berhubungan dengan generasi konsol yang matang. Analisis lanjutan sebaiknya menambahkan "
        "data penjualan digital dan tahun setelah 2016."
    )
    return t

# 2. Genre
def genre_table(df):
    g = df.groupby("Genre").agg(total=("Global_Sales", "sum"), judul=("Name", "size"), rata=("Global_Sales", "mean"))
    return g.sort_values("total", ascending=False)


def text_genre(df):
    g = genre_table(df)
    tot = g["total"].sum()
    top = g.index[0]
    best_avg = g["rata"].idxmax()
    t = dict(
        judul="Total Penjualan Global menurut Genre (Bar Chart Horizontal)",
        jenis="Jenis grafik: Bar chart horizontal terurut · Sumbu X: total penjualan global (juta unit) · Sumbu Y: genre",
        tujuan="Membandingkan genre mana yang menyumbang penjualan terbesar dan mengukur seberapa timpang kontribusi antargenre.",
        variabel="Genre (kategorikal nominal) dan Global_Sales (numerik, juta unit) yang dijumlahkan per genre.",
        alasan="Bar chart horizontal cocok untuk membandingkan banyak kategori dengan label teks panjang; urutan menurun memudahkan pembacaan peringkat.",
    )
    t["interpretasi"] = (
        f"Genre {top} menempati peringkat pertama dengan {idn(g.iloc[0]['total'])} juta unit ({pct(g.iloc[0]['total']/tot*100)} dari total), "
        f"diikuti {g.index[1]} ({idn(g.iloc[1]['total'])} juta) dan {g.index[2]} ({idn(g.iloc[2]['total'])} juta). "
        f"Tiga genre teratas menguasai {pct(g['total'].iloc[:3].sum()/tot*100)} penjualan, sedangkan {g.index[-1]} paling kecil "
        f"({idn(g.iloc[-1]['total'])} juta unit)."
    ) if len(g) >= 3 else f"Genre {top} mendominasi dengan {idn(g.iloc[0]['total'])} juta unit."
    t["pola"] = (
        f"Total terbesar tidak selalu berarti rata-rata per judul terbesar: {top} memiliki {idn(g.loc[top,'judul'],0)} judul dengan rata-rata "
        f"{idn(g.loc[top,'rata'],2)} juta unit per judul, sedangkan {best_avg} mencatat rata-rata tertinggi, yaitu {idn(g.loc[best_avg,'rata'],2)} juta "
        f"unit per judul. "
        + (f"Artinya dominasi {top} banyak dipengaruhi oleh banyaknya judul yang dirilis." if best_avg != top
           else f"Jadi {top} unggul baik secara total maupun per judul.")
    )
    t["rekomendasi"] = (
        f"Pengembang yang mengejar volume dapat berfokus pada genre {top}, namun pasar ini padat. Genre dengan rata-rata per judul tinggi seperti "
        f"{best_avg} menawarkan peluang yang lebih efisien bagi studio kecil karena persaingan per judul lebih rendah."
    )
    return t

# 3. Porsi wilayah
def region_sum(df):
    s = df[list(REG)].sum()
    s.index = [REG[c] for c in s.index]
    return s


def text_region(df):
    s = region_sum(df)
    tot = s.sum()
    sh = s / tot * 100
    order = sh.sort_values(ascending=False)
    t = dict(
        judul="Komposisi Penjualan Global menurut Wilayah (Donut Chart)",
        jenis="Jenis grafik: Donut chart · Sudut/irisan: persentase kontribusi tiap wilayah terhadap total penjualan",
        tujuan="Menunjukkan bagian (proporsi) setiap wilayah terhadap total penjualan untuk mengetahui pasar geografis utama.",
        variabel="NA_Sales, EU_Sales, JP_Sales, dan Other_Sales (numerik, juta unit) yang dijumlahkan seluruh judul pada filter aktif.",
        alasan="Donut chart sesuai untuk menampilkan komposisi bagian-terhadap-keseluruhan dengan hanya empat kategori, sehingga irisan mudah dibandingkan.",
    )
    first, second, last = order.index[0], order.index[1], order.index[-1]
    t["interpretasi"] = (
        f"{first} menyumbang {pct(order.iloc[0])} ({idn(s[first])} juta unit), disusul {second} {pct(order.iloc[1])} "
        f"({idn(s[second])} juta). Jepang berkontribusi {pct(sh['Jepang'])} dan wilayah lain {pct(sh['Wilayah Lain'])}. "
        f"Total keempat wilayah adalah {idn(tot)} juta unit."
    )
    t["pola"] = (
        f"Dua wilayah teratas ({first} dan {second}) bersama-sama menguasai {pct(order.iloc[:2].sum())} pasar. "
        f"Jepang berada di peringkat {list(order.index).index('Jepang') + 1} dari 4 wilayah"
        + (f", dan penjualan {first} sekitar {idn(s[first]/s['Jepang'],1)} kali lipat Jepang." if s["Jepang"] > 0 else ".")
        + " Selisih antarwilayah ini mencerminkan perbedaan ukuran pasar dan selera pembeli."
    )
    t["rekomendasi"] = (
        f"Strategi rilis sebaiknya memprioritaskan {first} dan {second} untuk volume penjualan, sementara wilayah dengan porsi kecil "
        "seperti Jepang memerlukan pendekatan lokalisasi khusus (genre dan platform yang sesuai selera lokal) agar tidak sekadar "
        "mengandalkan rilis internasional."
    )
    return t

# 4. Publisher
def publisher_table(df, n=15):
    p = df.groupby("Publisher").agg(total=("Global_Sales", "sum"), judul=("Name", "size"))
    p["rata"] = p["total"] / p["judul"]
    return p.sort_values("total", ascending=False).head(n)


def text_publisher(df):
    p = publisher_table(df)
    tot = df["Global_Sales"].sum()
    top = p.index[0]
    best = p["rata"].idxmax()
    t = dict(
        judul="Penerbit Teratas menurut Total Penjualan (Treemap)",
        jenis="Jenis grafik: Treemap · Luas kotak: total penjualan global · Warna: rata-rata penjualan per judul (juta unit)",
        tujuan="Memetakan konsentrasi pasar di antara penerbit besar sekaligus membedakan penerbit yang besar karena volume dengan yang besar karena kualitas hit.",
        variabel="Publisher (kategorikal), Global_Sales (numerik, dijumlahkan) dan jumlah judul (dihitung dari Name) untuk rata-rata per judul.",
        alasan="Treemap memadukan dua ukuran sekaligus (luas dan warna) pada puluhan kategori, sehingga lebih informatif daripada bar chart biasa untuk melihat dominasi penerbit.",
    )
    t["interpretasi"] = (
        f"{top} adalah penerbit terbesar dengan {idn(p.iloc[0]['total'])} juta unit ({pct(p.iloc[0]['total']/tot*100)} dari seluruh penjualan), "
        + (f"diikuti {p.index[1]} ({idn(p.iloc[1]['total'])} juta)" + (f" dan {p.index[2]} ({idn(p.iloc[2]['total'])} juta). " if len(p) > 2 else ". ") if len(p) > 1 else "")
        + f"Lima penerbit teratas bersama-sama menguasai {pct(p['total'].iloc[:5].sum()/tot*100)} pasar."
    )
    t["pola"] = (
        f"Di antara {len(p)} penerbit teratas, rata-rata per judul tertinggi dimiliki {best} ({idn(p.loc[best,'rata'],2)} juta unit/judul dari "
        f"{int(p.loc[best,'judul'])} judul). "
        + (f"Sebaliknya {p['rata'].idxmin()} hanya {idn(p['rata'].min(),2)} juta unit/judul, yang menunjukkan "
           f"strategi portofolio berbasis jumlah judul banyak dengan penjualan rata-rata kecil." if p['rata'].idxmin() != best else "")
    )
    t["rekomendasi"] = (
        "Penerbit baru sulit bersaing langsung dengan raksasa; kemitraan distribusi atau spesialisasi genre niche menjadi alternatif. "
        "Investor dapat menilai penerbit bukan hanya dari total penjualan, tetapi dari rata-rata penjualan per judul sebagai indikator efisiensi."
    )
    return t

# 5. Scatter NA vs EU
def scatter_df(df):
    return df[(df["NA_Sales"] > 0) & (df["EU_Sales"] > 0)]


def text_scatter(df):
    d = scatter_df(df)
    t = dict(
        judul="Hubungan Penjualan Amerika Utara vs Eropa (Scatter Plot)",
        jenis="Jenis grafik: Scatter plot, skala logaritmik · Sumbu X: NA_Sales · Sumbu Y: EU_Sales (juta unit) · Warna: era rilis",
        tujuan="Menguji apakah game yang laris di Amerika Utara juga laris di Eropa, serta menemukan judul pencilan (outlier).",
        variabel="NA_Sales dan EU_Sales (numerik, juta unit) per judul, serta Era (kategorikal turunan dari Year) sebagai warna.",
        alasan="Scatter plot adalah grafik standar untuk melihat hubungan dua variabel numerik; skala logaritmik dipakai karena sebaran penjualan sangat miring sehingga titik tidak menumpuk di pojok.",
    )
    if len(d) < 3:
        t.update(interpretasi="Data pada filter ini terlalu sedikit untuk membaca hubungan.", pola="-", rekomendasi="Perlebar filter.")
        return t
    rho = d["NA_Sales"].corr(d["EU_Sales"], method="spearman")
    r = d["NA_Sales"].corr(d["EU_Sales"])
    gt = (d["NA_Sales"] > d["EU_Sales"]).mean() * 100
    top = d.loc[d["Global_Sales"].idxmax()]
    kuat = "sangat kuat" if rho >= 0.8 else "kuat" if rho >= 0.6 else "sedang" if rho >= 0.4 else "lemah"
    t["interpretasi"] = (
        f"Dari {idn(len(d),0)} judul yang terjual di kedua wilayah, korelasi peringkat Spearman NA–EU sebesar {idn(rho,2)} dan korelasi Pearson {idn(r,2)}, "
        f"yaitu hubungan positif {kuat}. Penjualan Amerika Utara lebih besar daripada Eropa pada {pct(gt)} judul."
    )
    t["pola"] = (
        f"Titik membentuk pita naik ke kanan atas: judul laris di satu wilayah cenderung laris di wilayah lain. Pencilan paling jelas adalah "
        f"{top['Name']} ({top['Platform']}) dengan NA {idn(top['NA_Sales'],2)} juta dan EU {idn(top['EU_Sales'],2)} juta unit. "
        f"Titik di bawah garis diagonal imajiner adalah game yang lebih kuat di Amerika Utara."
    )
    t["rekomendasi"] = (
        "Performa di satu wilayah Barat dapat dijadikan indikator awal untuk memperkirakan wilayah lainnya, sehingga anggaran pemasaran Eropa bisa "
        "disesuaikan dengan hasil Amerika Utara. Judul yang menyimpang dari pola (lebih kuat di Eropa) layak diteliti sebagai peluang pasar khusus."
    )
    return t

# 6. Box plot distribusi per genre
def text_box(df):
    g = df.groupby("Genre")["Global_Sales"].agg(["median", "mean", "max", "size"]).sort_values("median", ascending=False)
    small = (df["Global_Sales"] < 1).mean() * 100
    ratio = df["Global_Sales"].mean() / df["Global_Sales"].median()
    topm = g.index[0]
    mx_g = g["max"].idxmax()
    name_mx = df.loc[df[df["Genre"] == mx_g]["Global_Sales"].idxmax(), "Name"]
    t = dict(
        judul="Sebaran Penjualan Global per Judul menurut Genre (Box Plot)",
        jenis="Jenis grafik: Box plot, sumbu Y logaritmik · Sumbu X: genre · Sumbu Y: penjualan global per judul (juta unit)",
        tujuan="Memahami sebaran penjualan per judul di dalam tiap genre, bukan hanya total, termasuk median, rentang, dan pencilan.",
        variabel="Genre (kategorikal) dan Global_Sales per judul (numerik, juta unit).",
        alasan="Box plot meringkas median, kuartil, dan outlier sekaligus untuk banyak kelompok, sehingga cocok membandingkan distribusi yang sangat miring seperti penjualan game.",
    )
    t["interpretasi"] = (
        f"Median tertinggi dimiliki genre {topm} ({idn(g.loc[topm,'median'],2)} juta unit per judul), sedangkan median keseluruhan hanya "
        f"{idn(df['Global_Sales'].median(),2)} juta unit. Rata-rata keseluruhan ({idn(df['Global_Sales'].mean(),2)} juta) sekitar "
        f"{idn(ratio,1)} kali median, dan {pct(small)} judul terjual kurang dari 1 juta unit."
    )
    t["pola"] = (
        f"Distribusi sangat miring ke kanan: sebagian besar judul berpenjualan kecil, dengan sedikit judul blockbuster sebagai pencilan. "
        f"Pencilan terbesar berasal dari genre {mx_g} ({name_mx}, {idn(g.loc[mx_g,'max'])} juta unit). Genre dengan median terendah adalah "
        f"{g.index[-1]} ({idn(g.iloc[-1]['median'],2)} juta unit), sehingga selisih median antargenre relatif kecil dibanding selisih antarjudul di dalam genre."
    )
    t["rekomendasi"] = (
        "Rata-rata menyesatkan untuk data seperti ini; gunakan median dan persentil ketika menyusun target penjualan. Perencana bisnis perlu menyadari "
        "bahwa hasil khas sebuah game jauh di bawah rata-rata karena pendapatan industri ditopang segelintir hit besar."
    )
    return t

# 7. Heatmap genre × wilayah
def heat_matrix(df):
    m = df.groupby("Genre")[list(REG)].sum()
    m = m.div(m.sum(axis=1), axis=0) * 100
    m.columns = [REG[c] for c in m.columns]
    return m


def text_heat(df):
    m = heat_matrix(df)
    base = df["JP_Sales"].sum() / df[list(REG)].sum().sum() * 100
    base_na = df["NA_Sales"].sum() / df[list(REG)].sum().sum() * 100
    jp_hi = m["Jepang"].idxmax(); jp_lo = m["Jepang"].idxmin()
    na_hi = m["Amerika Utara"].idxmax()
    eu_hi = m["Eropa"].idxmax()
    t = dict(
        judul="Profil Selera Genre per Wilayah (Heatmap)",
        jenis="Jenis grafik: Heatmap · Baris: genre · Kolom: wilayah · Warna dan angka: persentase penjualan genre yang berasal dari wilayah tersebut",
        tujuan="Mengungkap perbedaan selera antarwilayah: genre mana yang relatif lebih kuat di wilayah tertentu dibandingkan rata-rata pasarnya.",
        variabel="Genre (kategorikal), empat kolom penjualan regional (numerik), dinormalkan menjadi persentase per baris (genre).",
        alasan="Heatmap sesuai untuk matriks dua dimensi kategorikal dengan banyak sel; gradasi warna memudahkan mata menemukan kombinasi genre–wilayah yang menonjol.",
    )
    t["interpretasi"] = (
        f"Jepang rata-rata hanya {pct(base)} dari total, namun pada genre {jp_hi} porsinya mencapai {pct(m.loc[jp_hi,'Jepang'])}. "
        f"Sebaliknya {jp_lo} hanya {pct(m.loc[jp_lo,'Jepang'])} di Jepang. Amerika Utara paling dominan pada {na_hi} ({pct(m.loc[na_hi,'Amerika Utara'])}) "
        f"dengan rata-rata keseluruhan {pct(base_na)}."
    )
    t["pola"] = (
        f"Selera Jepang jelas berbeda dari Barat: genre {jp_hi} paling kuat di Jepang, sedangkan {jp_lo} "
        f"paling kecil porsinya. Porsi Eropa tertinggi ada pada genre {eu_hi} ({pct(m.loc[eu_hi,'Eropa'])}), dan porsi wilayah lain tertinggi pada {m['Wilayah Lain'].idxmax()} ({pct(m['Wilayah Lain'].max())})."
    )
    t["rekomendasi"] = (
        f"Strategi lokalisasi sebaiknya memetakan genre ke wilayah: {jp_hi} diprioritaskan untuk pasar Jepang, sedangkan {na_hi} "
        "lebih sesuai diprioritaskan di Amerika Utara. Pemetaan ini membantu tim penerbitan menentukan wilayah rilis awal."
    )
    return t


def word_count(t):
    return len(" ".join(t[k] for k in ["tujuan", "variabel", "alasan", "interpretasi", "pola", "rekomendasi"]).split())


# Ringkasan & kesimpulan
def conclusion(df):
    s = region_sum(df).sort_values(ascending=False)
    p = publisher_table(df)
    tot = df["Global_Sales"].sum()
    return (
        f"Pada filter yang dipilih, pasar cukup terkonsentrasi: lima penerbit teratas menguasai {pct(p['total'].iloc[:5].sum()/tot*100)} penjualan "
        f"dan mayoritas judul ({pct((df['Global_Sales'] < 1).mean()*100)}) terjual di bawah 1 juta unit, sehingga hasil total ditopang segelintir judul blockbuster. "
        f"{s.index[0]} dan {s.index[1]} menggerakkan volume ({pct(s.iloc[:2].sum()/s.sum()*100)} bersama-sama), sedangkan Jepang menyumbang "
        f"{pct(s['Jepang']/s.sum()*100)} dengan profil genre yang berbeda sehingga memerlukan strategi lokalisasi tersendiri."
    )


def summary(df):
    s = region_sum(df); g = genre_table(df); p = publisher_table(df)
    y, _ = yearly(df)
    m = heat_matrix(df)
    tot = df["Global_Sales"].sum()
    out = [
        f"**Skala pasar.** {idn(len(df),0)} judul game tercatat menghasilkan {idn(tot)} juta unit penjualan global.",
        f"**Genre.** {g.index[0]} memimpin ({pct(g.iloc[0]['total']/tot*100)} total), namun {g['rata'].idxmax()} unggul pada rata-rata penjualan per judul.",
        f"**Wilayah.** {s.idxmax()} adalah pasar terbesar ({pct(s.max()/s.sum()*100)}); Jepang hanya {pct(s['Jepang']/s.sum()*100)} dengan selera genre yang khas ({m['Jepang'].idxmax()}).",
        f"**Penerbit.** {p.index[0]} memimpin dengan {pct(p.iloc[0]['total']/tot*100)} penjualan; lima besar menguasai {pct(p['total'].iloc[:5].sum()/tot*100)}.",
        f"**Distribusi.** Median penjualan per judul hanya {idn(df['Global_Sales'].median(),2)} juta unit, jauh di bawah rata-rata {idn(df['Global_Sales'].mean(),2)} juta, "
        "menandakan pasar yang ditopang segelintir judul blockbuster.",
    ]
    if len(y) >= 2:
        out.insert(1, f"**Tren.** Penjualan tahunan memuncak pada {int(y.loc[y['Global_Sales'].idxmax(),'Year'])} "
                      f"({idn(y['Global_Sales'].max())} juta unit), lalu menurun; penurunan tahun terakhir perlu dibaca hati-hati karena data 2016 belum lengkap.")
    return out


# satu kalimat bahasa sederhana per grafik (dihitung dari data terfilter)
def plain(df):
    out = {}
    y, _ = yearly(df)
    if len(y) >= 2:
        i = y["Global_Sales"].idxmax()
        py = int(y.loc[i, "Year"]); last = int(y.iloc[-1]["Year"]); first = int(y.iloc[0]["Year"])
        akhir = ", lalu menurun." if py < last else "." if py == last else "."
        awal = "Penjualan tertinggi justru di awal periode lalu menurun" if py == first else None
        out["trend"] = (f"{awal} ({py}, {idn(y.loc[i, 'Global_Sales'], 0)} juta unit)." if awal else
                        f"Penjualan game memuncak pada tahun {py} ({idn(y.loc[i, 'Global_Sales'], 0)} juta unit){akhir}")
    else:
        out["trend"] = "Pilih rentang minimal dua tahun untuk melihat tren."
    g = genre_table(df)
    out["genre"] = f"Genre {g.index[0]} paling laris: {pct(g.iloc[0]['total'] / g['total'].sum() * 100)} dari seluruh penjualan."
    s = region_sum(df).sort_values(ascending=False)
    out["region"] = (f"{s.index[0]} adalah pasar terbesar ({pct(s.iloc[0] / s.sum() * 100)}), "
                     f"sedangkan Jepang hanya {pct(s['Jepang'] / s.sum() * 100)}.")
    p = publisher_table(df)
    out["publisher"] = (f"{p.index[0]} menjual paling banyak ({pct(p.iloc[0]['total'] / df['Global_Sales'].sum() * 100)} dari total); "
                        f"5 penerbit teratas menguasai {pct(p['total'].iloc[:5].sum() / df['Global_Sales'].sum() * 100)}.")
    d = scatter_df(df)
    if len(d) >= 3:
        rho = d["NA_Sales"].corr(d["EU_Sales"], method="spearman")
        kuat = "sangat kuat" if rho >= 0.8 else "kuat" if rho >= 0.6 else "sedang" if rho >= 0.4 else "lemah"
        out["scatter"] = (f"Game yang laris di Amerika Utara umumnya juga laris di Eropa (hubungan {kuat}), "
                          f"tetapi Amerika Utara lebih besar pada {pct((d['NA_Sales'] > d['EU_Sales']).mean() * 100, 0)} judul.")
    else:
        out["scatter"] = "Data terlalu sedikit untuk membaca hubungan."
    out["box"] = (f"Sebagian besar game laku di bawah 1 juta unit ({pct((df['Global_Sales'] < 1).mean() * 100, 0)}); "
                  f"hanya segelintir game 'hit' yang sangat laris.")
    m = heat_matrix(df)
    out["heat"] = (f"Selera tiap wilayah berbeda: Jepang paling suka {m['Jepang'].idxmax()} "
                   f"({pct(m['Jepang'].max(), 0)} penjualannya), Amerika Utara paling banyak membeli {m['Amerika Utara'].idxmax()}.")
    return out
