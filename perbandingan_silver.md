# Perbandingan Modul Silver (`src/silver/`): Capstone vs Kunci Jawaban (K12-Upah)

Dokumen ini membandingkan implementasi modul data wrangling layer **Silver** antara proyek capstone (**`capstone-data-wrangling`**) dengan repositori acuan/kunci jawaban (**`k12-upah-informalitas-s1`**) pada **Kasus 12 (Upah dan Pekerjaan Informal - SDG 8)**.

---

## 1. Ringkasan Eksekutif

| Aspek | Capstone (`capstone-data-wrangling`) | Kunci Jawaban (`k12-upah-informalitas-s1`) |
| :--- | :--- | :--- |
| **Fokus & Pendekatan** | **Spesifik Kasus (Task-Oriented):** Dibuat khusus untuk menyelesaikan requirement instan Kasus 12 (BPS `var1172`, `var2153` & ILOSTAT). | **Arsitektur Framework (Modular & Reusable):** Dirancang sebagai sistem pipeline modular yang scalable dan dapat menangani berbagai jenis data statistik resmi. |
| **Orkestrator `silver`** | Logika pembersihan BPS, penumpukan data, draf log, dan print terminal digabung di `__init__.py`. | `__init__.py` hanya 31 baris, murni sebagai orkestrator yang memanggil submodul independen. |
| **Skema Tabel Silver** | Menyertakan kolom audit seperti `outlier_ekstrem` (boolean) dan dimensi raw (`dim_sex`, `dim_ocu`, `dim_eco`). | Mematuhi skema standar murni tanpa flag boolean outlier; menambahkan kolom metadata SDG (`sdg_kode`, `batas_bawah`, `batas_atas`, `rujukan_tahun`). |
| **Klasifikasi Sel Kosong** | Pembagian biner: `diharapkan` (berdasarkan tahun pemekaran) vs belum berdiri. | Taksonomi 4 kategori domain: `belum_ada`, `batas_lama`, `tidak_diterbitkan`, dan `missing`. |
| **Analisis Anomali** | Deteksi outlier IQR 1.5x (skala log untuk upah). | Membedakan antara **galat input**, **patahan seri (lompatan serentak $\ge 70\%$)**, **patahan pemekaran wilayah**, dan **outlier statistik**. |
| **Pengujian (Testing)** | Menggunakan skrip utilitas mandiri `python -m src.silver.cek`. | Suite otomatis berbasis `pytest` (`tests/test_khusus.py`, `tests/test_validasi.py`). |

---

## 2. Struktur Berkas di `src/silver/`

```
capstone-data-wrangling/src/silver/
├── __init__.py         # Orkestrasi + pembersihan BPS + logger terminal
├── cek.py              # CLI verifikasi kepatuhan skema & baris
├── grid.py             # Pembentukan grid 38 provinsi, kelengkapan, & IQR outlier
├── ilostat.py          # Ekstraksi & penyeragaman CSV SDMX ILOSTAT
├── katalog.py          # Verifikasi satuan & kode SDG terhadap bukti
└── wilayah.py          # Master data 38 provinsi & tahun pemekaran

k12-upah-informalitas-s1/sprint-1/src/silver/
├── __init__.py         # Orkestrator ringkas (6 langkah berurutan)
├── anomali.py          # Klasifikasi 5 jenis anomali & galat rentang
├── bangun.py           # Engine pembangun Silver multi-sumber & multi-snapshot
├── deret.py            # Abstraksi deret provinsi x rincian
├── grid.py             # Analisis grid 38 provinsi & 4 taksonomi sel kosong
├── metadata.py         # Ekstraksi bukti metadata langsung dari file mentah
├── pembanding.py       # Profiling ketersediaan pembanding nasional (ILOSTAT vs BPS)
└── profil.py           # Statistik deskriptif & deteksi anomali 3 arah
```

> **Catatan Struktur:**  
> Pada capstone, modul profiling diletakkan terpisah di folder `src/profil/` (`profil_tahap2.py`, `profil_ilo.py`), sedangkan kunci jawaban mengintegrasikan profiling langsung sebagai tahapan inti Silver di `src/silver/profil.py` dan `src/silver/pembanding.py`.

---

## 3. Perbandingan Teknis Mendalam

### A. Kontrak Input Pipeline (`silver.jalankan`)
* **Capstone:** Menerima `mentah` dalam bentuk **satu DataFrame panjang tunggal** hasil rekonsiliasi awal tahap ekstraksi.
* **K12-Upah:** Menerima `mentah` dalam bentuk **dictionary of DataFrames/metadata** (`{"bps_json": df, "bps_csv": df, "ilo_csv": df, "ilo_dataflow": meta, ...}`).  
  *Keunggulan K12:* Memungkinkan fitur `pilih_snapshot`, yaitu membandingkan data BPS dari beberapa folder tanggal unduh yang berbeda dan mencatat selisih perubahannya di `reports/snapshot-bps.csv`.

### B. Standardisasi Skema Parquet (`silver.parquet`)
* **Capstone:**
  ```python
  KOLOM_URUT = [
      "sumber", "seri_kode", "wilayah_kode", "nama_wilayah",
      "periode", "jenis_periode", "rincian", "nilai", "satuan",
      "_berkas_raw", "_sha256_raw",
      "outlier_ekstrem", "status_obs", "dim_sex", "dim_ocu", "dim_eco"
  ]
  ```
  *Karakteristik:* Menambahkan penanda `outlier_ekstrem` langsung ke dalam baris tabel Silver dan mempertahankan dimensi raw ILOSTAT dalam kolom terpisah.
* **K12-Upah:**
  ```python
  KOLOM = [
      "sumber", "seri_kode", "wilayah_kode", "nama_wilayah",
      "periode", "jenis_periode", "rincian", "nilai", "satuan",
      "sdg_kode", "batas_bawah", "batas_atas", "rujukan_tahun",
      "_berkas_raw", "_sha256_raw"
  ]
  # status_obs ditambahkan untuk ILOSTAT
  ```
  *Karakteristik:* Silver murni berisi observasi valid. Seluruh hasil temuan anomali atau outlier dicatat di laporan terpisah (`reports/`), bukan disuntikkan ke kolom fakta data.

### C. Strategi Encoding Rincian / Dimensi
* **Capstone:**
  * BPS: `turvar` diubah ke huruf kecil, spasi diganti underscore, `"tidak ada"` $\rightarrow$ `"total"`.
  * ILOSTAT: Menggabungkan nilai dimensi mentah huruf kecil: `sex_m_ocu_isco08_1` atau `sex_t_ocu_total`.
* **K12-Upah (`src/kamus_ilo.py`):**
  * Menggunakan format semantik pasangan kunci-nilai: `"jenis_kelamin=MALE;jabatan=ISCO08_1"`.
  * Rincian yang mewakili total keseluruhan (misal `SEX_T`, `OCU_SKILL_TOTAL`, `ECO_SECTOR_TOTAL`) otomatis disederhanakan menjadi `"total"`.
  * *Dampak:* Pada tahap Gold (Sprint 2), baris BPS (`"total"`) dapat di-join langsung dengan baris ILOSTAT (`"total"`) secara instan tanpa perlu string parsing tambahan.

### D. Taksonomi Sel Kosong pada Grid Wilayah × Periode
* **Capstone (`grid.py`):**
  * Membentuk matriks 38 provinsi $\times$ tahun $\times$ rincian.
  * Status sel bersifat biner: `diharapkan = True` jika tahun $\ge$ tahun berdiri provinsi pemekaran (misal 2012 untuk Kaltara, 2022 untuk Papua baru).
* **K12-Upah (`grid.py`):**
  * Menerapkan 4 kategori domain data publik:
    1. `belum_ada`: Wilayah provinsi belum dibentuk secara hukum.
    2. `batas_lama`: Provinsi baru sudah dibentuk UU, namun penerbit (BPS) masih mencatat datanya di bawah provinsi induk.
    3. `tidak_diterbitkan`: Konfirmasi rilis resmi bahwa indikator memang tidak disurvei/diterbitkan pada tahun tersebut.
    4. `missing`: Data seharusnya ada tetapi hilang (hanya kategori ini yang memerlukan tindakan penanganan/imputasi data).

### E. Deteksi Anomali & Patahan Metodologi
* **Capstone:**
  * Menghitung IQR 1.5x dengan transformasi $\ln(\text{nilai})$ khusus upah per jam untuk mengatasi skewness distribusi.
  * Ditandai langsung pada kolom `outlier_ekstrem`.
* **K12-Upah (`anomali.py` & `profil.py`):**
  * **Analisis Profil 3 Arah:**
    1. *Ke bawah:* Membandingkan antarprovinsi pada tahun yang sama.
    2. *Ke samping:* Runtun waktu (time-series) antartahun pada provinsi yang sama.
    3. *Perubahan:* Delta perubahan satu provinsi antardua periode dibanding delta provinsi lain.
  * **Uji Patahan Seri (*Break in Series*):**
    Menguji apakah suatu perubahan ekstrem terjadi secara serentak ($\ge 70\%$ provinsi mengalami lompatan relatif $> 20\%$). Jika serentak, fenomena ini diklasifikasikan sebagai *patahan seri* (perubahan metode Sakernas/penimbang), bukan outlier lokal.
  * **Pemeriksaan Rentang Fisik:** Memastikan nilai persen berada di $[0, 100]$ dan upah per jam $> 0$.

### F. Pelacakan Bukti Metadata & Pasangan Rekonsiliasi
* **Capstone:**
  * Memiliki `katalog.py` yang memvalidasi satuan dan batas wajar, menghasilkan `docs/katalog_seri.csv`.
* **K12-Upah:**
  * `metadata.py` mengekstrak bukti metadata langsung dari JSON API BPS dan SDMX ILOSTAT, lalu membandingkannya dengan katalog awal untuk mendeteksi koreksi satuan secara otomatis.
  * `pembanding.py` memetakan irisan tahun antara seri utama provinsi dan pembanding nasional (ILOSTAT), menyiapkan pasangan rekonsiliasi P1 (Upah per jam BPS vs ILO) dan P2 (Informalitas BPS vs ILO) beserta konteks metodologinya.

---

## 4. Kelebihan Masing-Masing

### Kelebihan Capstone Anda:
1. **Ringkas dan Fokus:** Alur kode langsung menyelesaikan target Kasus 12 tanpa overhead abstraksi multi-kasus.
2. **Skrip Validasi Cepat (`cek.py`):** Memudahkan inspeksi mandiri cepat dari terminal sebelum commit.
3. **Penyimpanan Dimensi Raw:** Kolom `dim_sex`, `dim_ocu`, dan `dim_eco` disimpan eksplisit, memudahkan pelacakan bila dibutuhkan filtering granular di luar rincian gabungan.

### Kelebihan Kunci Jawaban (K12-Upah):
1. **Separation of Concerns:** Pemisahan tugas modul sangat rapi (`bangun`, `grid`, `profil`, `anomali`, `pembanding`, `metadata`).
2. **Kematangan Konsep Data Wrangling:** Pemisahan tegas antara patahan seri (*break in series*) dan *outlier*, serta taksonomi sel kosong grid (`batas_lama` vs `missing`).
3. **Format Rincian Standar:** Normalisasi rincian ke `"total"` dan format `dimensi=nilai` membuat layer Gold jauh lebih mudah dibangun.
4. **Dokumentasi Laporan Otomatis:** Menghasilkan laporan Markdown analitis lengkap beserta visualisasi boxplot di folder `reports/`.

---

## 5. Rekomendasi Peningkatan untuk Capstone

Jika ingin meningkatkan kualitas repositori capstone Anda mendekati standar kunci jawaban:

1. **Refaktor `__init__.py`:** Pindahkan fungsi `bangun_silver_bps` ke modul tersendiri (misal `bps.py`) agar `__init__.py` menjadi pintu masuk orkestrasi yang bersih.
2. **Seragamkan Rincian Agregat ke `"total"`:** Pastikan baris rincian utama ILOSTAT (`SEX_T` $\times$ `OCU_SKILL_TOTAL` atau `ECO_SECTOR_TOTAL`) dinormalisasi menjadi `"total"` persis seperti baris BPS, guna memudahkan penggabungan di Sprint 2 (Gold).
3. **Adopsi Logika Patahan Wilayah:** Tambahkan pembeda antara `batas_lama` dan `missing` murni pada grid Papua induk dan Kalimantan Timur pasca pemekaran.
4. **Pisahkan Flag Outlier dari Tabel Utama:** Pertimbangkan untuk mencatat outlier di file laporan (`reports/anomali.csv`) daripada menambahkan kolom boolean `outlier_ekstrem` di tabel Silver Parquet utama.
