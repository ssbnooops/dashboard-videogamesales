# Dashboard Analisis Penjualan Video Game Dunia (1980–2016)

Dashboard interaktif berbasis **Python · Streamlit · Plotly**.

## Menjalankan di VS Code
1. Buka folder ini di VS Code (`File > Open Folder`).
2. Buka terminal (`Ctrl+``) lalu jalankan:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   streamlit run app.py
   ```
3. Browser terbuka di http://localhost:8501.

## Wajib diisi
Ubah identitas di bagian atas `app.py` (`NAMA`, `NIM`, `PRODI`, `MATKUL`, `KAMPUS`).

## Struktur
- `app.py` – tampilan dashboard (7 grafik, filter, KPI, kesimpulan)
- `analysis.py` – perhitungan dan teks interpretasi (angka dihitung dari data terfilter)
- `data/vgsales_clean.csv` – data hasil pembersihan
- `scripts/clean.py` – skrip pembersihan dari file .xls asli

## Sumber dataset
Kaggle – Video Game Sales (gregorut): https://www.kaggle.com/datasets/gregorut/videogamesales (data asal VGChartz).
