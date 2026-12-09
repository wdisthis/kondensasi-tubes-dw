# Rekonstruksi Percakapan Pengerjaan Proyek Bersama Claude

**Capstone Data Wrangling · Kasus 12 — Upah dan Pekerjaan Informal (SDG 8) · Sprint 1 s.d. Sprint 2**
**Pelaku ("Saya"): Fitra · NIM `124450102` · Komponen Transformasi & Panel · Peran tambahan Integrator Sistem**
**Program Studi Sains Data, Institut Teknologi Sumatera (ITERA) · Platform Data Science Workbench**

---



---

## 1. Konteks Proyek

### 1.1 Identitas kasus

| Butir | Isi |
| :-- | :-- |
| Mata kuliah | Capstone Data Wrangling, Program Studi Sains Data ITERA, platform Data Science Workbench |
| Kasus | **Kasus 12 — Upah dan Pekerjaan Informal** (Klaster C — Gender dan Ketenagakerjaan) |
| SDG terkait | **SDG 8 — Decent Work and Economic Growth**: Indikator 8.5.1 (upah rata-rata per jam menurut jenis kelamin dan status pekerjaan) dan Indikator 8.3.1 (proporsi pekerja sektor informal) |
| Snapshot data mentah | Unduhan resmi **17 s.d. 20 Oktober 2026** (lapis Bronze): BPS `2026-10-17`, ILOSTAT `2026-10-20` |
| Repositori | `capstone-data-wrangling/` (arsitektur Medallion Bronze → Silver → Gold) |

### 1.2 Tim dan posisi saya

| Anggota | NIM | Komponen utama | Peran tambahan | Fokus teknis |
| :-- | :-: | :-- | :-- | :-- |
| Cerine Sihotang | `124450049` | Validasi & Dokumentasi | Reproduksi & Demo | Skema validasi Pandera, Data Dictionary, reproduksibilitas, demo |
| Zoland Ryo Febriano | `124450065` | Ekstraksi & Lineage | Koordinator Tim | Modul ingestion BPS/ILOSTAT, provenance SHA-256 |
| Bunga Clarisa Sefa | `124450097` | Profil & Pembersihan | Penjaga Data & Evaluasi | Profiling, outlier IQR/z-score, missing grid, deduplikasi |
| **Fitra (saya)** | **`124450102`** | **Transformasi & Panel** | **Integrator Sistem** | **Silver → Gold (Tahap 4), panel provinsi × tahun, deflasi upah riil, integrasi pipeline** |
| Yulia Kristine Malau | `124450119` | Integrasi & Penyimpanan | Kurator Mutu | Skema SQL (Tahap 5), integrasi pembanding ILOSTAT (Tahap 6) |

Konsekuensi pembagian ini yang berulang kali muncul di percakapan: galat pada tahap `gold` adalah tanggung jawab saya; galat pada tahap `validasi` dikoordinasikan dengan Cerine; `aturan_gold.py` (K-018 s.d. K-020) adalah hasil tugas pembersihan Bunga; `tabel_nasional.py` (Tahap 6) adalah keluaran Yulia; modul `src/common/*` adalah *starter core* yang tidak boleh diubah.

### 1.3 Seri data

| Seri | Sumber | Indikator | Satuan | Rentang | Tingkat |
| :-- | :-- | :-- | :-- | :-: | :-- |
| `var1172` | BPS | Upah rata-rata per jam (SDG 8.5.1) | `rupiah_per_jam` | 2015–2025 | Provinsi + nasional |
| `var2153` | BPS | Proporsi lapangan kerja informal (SDG 8.3.1) | `persen` (di katalog awal `tidak_ada`, dikoreksi di K-002) | 2018–2025 | Provinsi + nasional |
| `SDG_0851_SEX_OCU_NB` | ILOSTAT | Mean hourly earnings (SEX × OCU, 84 kombinasi) | `rupiah_per_jam` | 2007–2023 | Nasional |
| `SDG_0831_SEX_ECO_RT` | ILOSTAT | Informal employment rate (SEX × ECO, 36 kombinasi) | `persen` | 2016–2023 | Nasional |

Empat tantangan metodologis yang menjadi latar seluruh keputusan: (1) upah BPS bersifat **nominal**, tanpa IHK terjadi ilusi daya beli; (2) distribusi upah antarprovinsi **menceng kanan** (skewness upah `+1,202`), sehingga outlier tidak boleh dibuang membabi buta; (3) **pemekaran Papua 2022** mengubah 34 menjadi 38 provinsi dan menimbulkan celah panel; (4) **patahan seri ILOSTAT 2021** (`OBS_STATUS = B`) dan transisi ISCO-88 → ISCO-08.

### 1.4 Arsitektur Medallion

```text
BRONZE  data/raw/              immutable; MANIFEST.csv (ukuran byte + SHA-256 per berkas); unduh_data.py
   │  ekstraksi (Tahap 1)  → tabel memori ber-lineage (_berkas_raw, _sha256_raw)
SILVER  data/silver/silver.parquet   long format, skema minimal 12 kolom, belum menggabungkan lintas sumber,
   │                                  nilai mentah tidak dimodifikasi (upah tetap nominal)
   │  reshape, deflasi, integrasi (Tahap 4–6)
GOLD    data/gold/             panel provinsi × tahun, rekonsiliasi nasional, SQLite
```

Skema minimal Silver (`src/common/skema.py`, milik starter): `sumber`, `seri_kode`, `wilayah_kode`, `nama_wilayah`, `periode`, `jenis_periode`, `rincian`, `nilai`, `satuan`, `_berkas_raw`, `_sha256_raw`, `outlier_ekstrem`. Kunci tak boleh kembar: `sumber × seri_kode × wilayah_kode × periode × rincian × _berkas_raw`. Kode wilayah: `9999` untuk Indonesia (agregat nasional), `1100` s.d. `9700` untuk 38 provinsi (kode BPS dua digit × 100).

### 1.5 Log keputusan yang sudah ada sebelum Sprint 1 (`log-keputusan.csv`, K-001 s.d. K-011)

| Kode | Keputusan inti |
| :-: | :-- |
| K-001 | Standarisasi ke 38 provinsi 2025 (kode BPS × 100) + `9999`; tanpa *back-casting* pemekaran |
| K-002 | Ekstraksi komprehensif BPS (CSV + JSON) dan ILOSTAT (CSV + DSD); `OBS_STATUS` dipertahankan; satuan `var2153` ditetapkan **persen** (katalog awal `tidak_ada`) |
| K-003 | Kandidat pembanding upah ILOSTAT: `SEX_T` + `OCU_SKILL_TOTAL` |
| K-004 | Kandidat pembanding informal ILOSTAT: `SEX_T` + `ECO_SECTOR_TOTAL` |
| K-005 | CSV = sumber kanonik; JSON = uji silang (681 kunci unik, 0 beda nilai) |
| K-006 | Baris nasional `9999` tetap di Silver tetapi dikeluarkan dari grid provinsi dan ambang outlier |
| K-007 | Outlier ekstrem **ditandai** (flag `outlier_ekstrem`), tidak dihapus/di-*winsorize* (IQR 1,5× pada logaritma upah) |
| K-008 | 16 sel kosong pemekaran Papua (2022–2023) **tidak diimputasi** |
| K-009 | Upah tetap nominal di Silver; deflasi (upah riil) ditunda ke Gold dengan indeks harga bersumber |
| K-010 | Deduplikasi berbasis kunci gabungan kanonik |
| K-011 | Taksonomi anomali: 24 outlier asli, 1 patahan seri ILOSTAT, 0 galat input |

### 1.6 Kondisi repositori sebelum Sprint 1 (titik awal)

- `src/silver/__init__.py` **hanya membersihkan BPS** (docstring lama: *"Seri ILOSTAT masih perlu pembersih tersendiri"*). Silver berisi **1.362 baris** (681 kunci × 2 berkas CSV/JSON), **2 seri**, **39 wilayah**, **4 berkas sumber**.
- Gerbang skema: `LOLOS 1,362 baris, 2 seri, 39 wilayah, 4 berkas sumber`; `sel kosong diharapkan: 16`; `outlier ditandai: 24`; uji silang CSV vs JSON `nilai_berbeda: 0`.
- Statistik BPS: `var1172` 393 baris (min 8.525; median 17.009; maks 42.354; skewness +1,202), `var2153` 288 baris (min 29,57; median 60,33; maks 95,76; skewness −0,115).
- Kelengkapan grid: 2015–2021 = 34 provinsi (100%); 2022–2023 = 34/38 (89,5%); 2024–2025 = 38/38. Empat provinsi pemekaran: `9200` Papua Barat Daya, `9500` Papua Selatan, `9600` Papua Tengah, `9700` Papua Pegunungan.
- `src/gold/`, `src/validasi/` baru kerangka; Tahap 4 s.d. 8 belum dikerjakan.

### 1.7 Peta jalan tahap lanjut dan posisi Sprint 1–2

| Tahap | Isi | Sprint |
| :-: | :-- | :-- |
| 1–3 | Ekstraksi, profil, pembersihan awal (Silver BPS) | Sprint 0 / sebelum Sprint 1 |
| 2–4 (Silver) | Silver gabungan BPS + ILOSTAT | **Sprint 1** |
| 4 (persiapan) | Verifikasi katalog seri (satuan, kode SDG) | **Jembatan Sprint 1 → 2** |
| 4 (Gold) | Panel provinsi × periode × indikator + upah riil | **Sprint 2** |
| 5 | SQLite relasional (Yulia) | di luar cakupan |
| 6 | Rekonsiliasi nasional BPS vs ILOSTAT (Yulia, `tabel_nasional.py`) | di luar cakupan |
| 7 | Uji skala arsip WDI 142 rilis (`src/skala/`, `wdi-arsip-raw.zip`; Pandas vs DuckDB/Dask) | di luar cakupan |
| 8 | Validasi Pandera/Great Expectations (Cerine) | koordinasi saja |

### 1.8 Berkas sumber yang dianalisis

| Berkas | Peran dalam rekonstruksi |
| :-- | :-- |
| `0-KONTEKS_LENGKAP_PROYEK.md` | Konteks proyek, arsitektur, struktur repositori, K-001..K-011, temuan profil, alur eksekusi, peta jalan |
| `1_9_2PANDUAN_SPRINT1_SILVER.md` | Instruksi Claude untuk **Sprint 1**: pembersih ILOSTAT, Silver gabungan, `cek.py`, `metrics.json`, dokumentasi |
| `1_8_3PANDUAN_TAHAP4_KATALOG_SERI.md` | Instruksi Claude untuk **verifikasi katalog seri** (`cek_katalog.py`, `katalog.py`, log, dokumentasi) |
| `1_20_PANDUAN_SPRINT2_GOLD.md` | Instruksi Claude untuk **Sprint 2**: `deflator.py`, `panel.py`, `__init__.py` Gold, `cek.py`, IHK, `metrics.json`, koordinasi |

---

## 2. Sprint 1

**Tugas Sprint 1 (sebagaimana diterima):** susun Silver dari hasil ekstraksi dan pembersihan di `src/silver/` sehingga `python pipeline.py` menulis `data/silver/silver.parquet`. Rincian disimpan apa adanya sebagai kolom yang dapat dipakai; pemilihan rincian yang sebanding dikerjakan di Gold (Sprint 2).

**Selesai bila:** (1) `python -m src.common.skema data/silver/silver.parquet` lolos, (2) kunci Silver tidak kembar, (3) `results/<nim>/metrics.json` di-commit lewat `python -m src.common.hasil <nim> seri_silver=… rincian_dienkode=… baris_silver=…` dan dikirim dari Papan Tim.

---

### 2.1 Menyerahkan kode dan memetakan apa yang perlu diubah

**Saya:**
Claude, saya mulai Sprint 1 untuk komponen saya (NIM `124450102`, Transformasi & Panel). Tugasnya: menyusun Silver dari hasil ekstraksi dan pembersihan di `src/silver/`, sehingga `python pipeline.py` menulis `data/silver/silver.parquet`. Rincian harus disimpan apa adanya sebagai kolom yang bisa dipakai. Pemilihan rincian yang sebanding dengan BPS baru dikerjakan di Gold, Sprint 2.

Saya lampirkan dokumen konteks proyek, `src/ekstraksi/`, `src/silver/__init__.py`, `grid.py`, `wilayah.py`, `src/common/skema.py`, dan `pipeline.py`. Kondisi sekarang: Silver hanya BPS, 1.362 baris, 2 seri. Sebelum menulis kode, petakan dulu mana yang perlu diubah dan mana yang tidak. `skema.py` itu starter core, jadi tidak boleh disentuh.

**Claude:**
Dari kode yang Anda berikan, kondisinya begini:

| Komponen | Kondisi | Konsekuensi |
| :-- | :-- | :-- |
| `src/ekstraksi/` | Sudah membaca BPS (CSV + JSON) dan ILOSTAT (2 CSV SDMX) ber-lineage | Tidak perlu diubah |
| `src/silver/__init__.py` | **Hanya membersihkan BPS** (docstring: *"Seri ILOSTAT masih perlu pembersih tersendiri"*) | Silver sekarang 1.362 baris, 2 seri, tanpa ILOSTAT |
| `src/silver/grid.py`, `wilayah.py` | Berfungsi untuk BPS provinsi | Dipakai ulang; hanya cara pemanggilannya yang disaring ke BPS |
| `src/common/skema.py` | Pemeriksa baku (milik starter) | Tidak boleh diubah |
| `pipeline.py` | Sudah memanggil `silver.jalankan(ekstraksi)` | Tidak perlu diubah |

Intinya: tambahkan pembersih ILOSTAT, gabungkan ke Silver (ditumpuk, **tidak** digabung nilainya), simpan semua rincian apa adanya, lalu buktikan lewat `metrics.json`.

Berkas yang dibuat/diubah:

| Berkas | Aksi | Commit? |
| :-- | :-- | :-: |
| `cek_ilo.py` (akar repo) | Baru, skrip inspeksi sekali pakai | Tidak |
| `src/silver/ilostat.py` | **Baru**, pembersih ILOSTAT | Ya |
| `src/silver/__init__.py` | **Ganti isi** (BPS dipertahankan, ILOSTAT ditambahkan) | Ya |
| `src/silver/cek.py` | Baru, pemeriksaan mandiri | Ya |
| `log-keputusan.csv` | Tambah baris keputusan baru | Ya |
| `results/<nim>/metrics.json` | Dibuat oleh perintah resmi | Ya |

**Saya:**
Satu hal saya pastikan dulu: ekstraksi tidak perlu diubah karena sudah membawa `_berkas_raw` dan `_sha256_raw` untuk ILOSTAT juga, kan? Kalau lineage ILOSTAT belum ada di tahap 1, pembersihan Silver tidak bisa memenuhi kolom wajib `_berkas_raw` dan `_sha256_raw`.

**Claude:**
Benar. Menurut dokumen konteks, `src/ekstraksi/ilostat.py` sudah mengurai SDMX CSV, menaut label DSD JSON, dan membawa `OBS_STATUS`, dan keluaran tahap 1 sudah ber-lineage. Pembersih ILOSTAT di Silver membaca kolom `_berkas_raw` dan `_sha256_raw` dari keluaran itu dan meneruskannya apa adanya, jadi tahap 1 tidak perlu disentuh.

> **Dasar sumber:** `1_9_2PANDUAN_SPRINT1_SILVER.md` §1 (tabel kondisi, tabel berkas); konteks §3.1–3.2, §4.
> **Status bukti:** [REKONSTRUKSI] — tabel dari Claude diambil verbatim; kalimat saya disusun dari tugas dan kondisi yang tertulis.

---

### 2.2 Merancang cara menyimpan rincian ILOSTAT di satu kolom `rincian`

**Saya:**
Masalah desain utamanya: skema Silver hanya punya satu kolom `rincian`, sedangkan kunci `sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw` tidak boleh kembar. ILOSTAT punya dua dimensi per seri: `SEX × OCU` untuk upah dan `SEX × ECO` untuk informal. Kalau hanya satu dimensi yang masuk `rincian`, baris `SEX_M` dan `SEX_F` jadi kembar. Bagaimana kamu mengodekannya? Saya tidak mau memilih kombinasi tertentu di Silver (misalnya hanya `SEX_T` + total), karena itu tugas Gold.

**Claude:**
Kedua dimensi dikodekan ke satu string `rincian`:

| Seri | Dimensi | Contoh nilai `rincian` | Jumlah kombinasi (menurut `docs/profil_ilo.md`) |
| :-- | :-- | :-- | :-: |
| `SDG_0851_SEX_OCU_NB` (upah, `rupiah_per_jam`) | `SEX` × `OCU` | `sex_t_ocu_skill_total`, `sex_f_ocu_skill_l3-4` | 84 |
| `SDG_0831_SEX_ECO_RT` (informal, `persen`) | `SEX` × `ECO` | `sex_t_eco_sector_total`, `sex_m_eco_sector_agr` | 36 |

Aturan pengodean: kode SDMX diubah ke huruf kecil lalu disambung `_`, konsisten dengan `_rincian()` BPS yang juga huruf kecil dan `_`. Kode mentahnya **juga** disimpan utuh di kolom `dim_sex`, `dim_ocu`, `dim_eco` supaya Gold bisa memfilter tanpa mem-parsing string. `OBS_STATUS` (mis. `B` = patahan seri 2021) disimpan di `status_obs`, sesuai K-002. Tidak ada kombinasi yang dibuang; memilih yang sebanding dengan BPS tetap pekerjaan Gold.

**Saya:**
Kolom tambahan `status_obs`, `dim_*` itu tidak ada di skema minimal. Jangan sampai gerbang `skema.py` menolak. Saya tidak mau bergantung pada dugaan; apa dasarnya kolom tambahan aman?

**Claude:**
`outlier_ekstrem`, `status_obs`, dan `dim_*` tidak dilarang `skema.py` karena pemeriksa itu hanya memeriksa **kolom wajib dan kunci**. Dasarnya adalah isi `skema.py` yang Anda kirim. Buktinya tetap datang dari eksekusi nanti: `python -m src.common.skema data/silver/silver.parquet` harus `LOLOS`. Kalau gerbang menolak, kita ubah desain kolom tambahan, bukan `skema.py`.

**Saya:**
Satu lagi: baris Indonesia dari ILOSTAT. Di K-006 agregat nasional tidak ikut penanda ekstrem dan tidak masuk grid provinsi. Bagaimana perlakuannya di sini?

**Claude:**
Baris ILOSTAT (`REF_AREA = IDN`) diberi `wilayah_kode = 9999`, `nama_wilayah = "Indonesia"`, dan `outlier_ekstrem = False`, konsisten dengan K-006. Kode `REF_AREA` selain `IDN` dianggap galat dan menghentikan proses, supaya tidak ada negara lain yang masuk diam-diam.

> **Dasar sumber:** Sprint 1 §2 (cara rincian disimpan), §5 (penjelasan `ilostat.py`), konteks K-006, K-002.
> **Status bukti:** [REKONSTRUKSI] — angka 84 dan 36 dari `docs/profil_ilo.md` lewat panduan; total 121 terbukti belakangan (lihat §2.9).

---

### 2.3 Mengonfirmasi asumsi yang tidak tertulis di materi

**Claude:**
Beberapa hal tidak tertulis eksplisit di materi yang saya terima. Kode memakai asumsi berikut. **Cocokkan dengan panduan "Langkah Kerja"/dosen**:

1. **`seri_silver`** = jumlah `seri_kode` unik di Silver → **4** (2 BPS + 2 ILOSTAT).
2. **`rincian_dienkode`** = jumlah nilai `rincian` unik di seluruh Silver. Perkiraan: 1 (`total` BPS) + 84 + 36 = **≈ 121** *bila semua kombinasi punya data*. Jika panduan mendefinisikannya lain (mis. hanya hitungan ILOSTAT, atau jumlah kolom dimensi), ubah satu baris `stat["rincian_dienkode"]` di `bangun_silver`.
3. **`baris_silver`** = jumlah baris akhir = 1.362 (BPS, tidak berubah) + baris ILOSTAT.
4. **Kunci Silver** persis seperti `KUNCI` di `skema.py`; karena `_berkas_raw` ikut kunci, baris BPS dari CSV dan JSON sama-sama dipertahankan (itu sebabnya 681 × 2 = 1.362).
5. **NIM** Anda `124450102` (Fitra) sudah diisi di konstanta `NIM` pada `src/silver/__init__.py`. Pada kode lama NIM `124450065` (Zoland) tertanam; sudah saya ganti ke NIM Anda.
6. **Nomor log** berikutnya: saya asumsikan log sudah sampai `K-011` (sesuai dokumen konteks), jadi draf mulai `K-012`. Ubah `KODE_LOG_MULAI` bila berbeda.

**Saya:**
Saya jawab satu per satu supaya tidak ada yang lewat.

1. `seri_silver = 4`: setuju, itu jumlah `seri_kode` unik.
2. `rincian_dienkode`: saya pakai definisi jumlah `rincian` unik di seluruh Silver. Tapi perkiraan 121 hanya berlaku kalau 84 + 36 kombinasi itu semuanya punya observasi, dan itu belum saya buktikan. Jadi angka ini tidak boleh saya ketik dari panduan; harus saya salin dari cetakan. Kalau definisi dosen ternyata beda, saya ubah satu baris `stat["rincian_dienkode"]`, tidak seluruh logikanya.
3. `baris_silver`: 1.362 BPS + ILOSTAT, tetapi nilai kosong ILOSTAT dibuang (aturan Silver hanya memuat observasi yang ada), jadi jumlah ILOSTAT-nya juga akan saya baca dari cetakan.
4. Kunci Silver: setuju. Karena `_berkas_raw` ikut kunci, BPS CSV dan JSON sama-sama bertahan, jadi BPS harus tetap tepat 1.362. Itu invarian yang mau saya jaga.
5. NIM: benar. Kode lama itu bawaan modul ekstraksi Zoland, NIM saya `124450102`.
6. Nomor log: log saya memang berakhir di `K-011` (K-001 sampai K-011 di dokumen konteks), jadi mulai `K-012` sudah benar.

**Claude:**
Catatan jujur tentang pengujian: kode saya uji dengan data sintetis berstruktur sama (lolos `skema.py`, kunci tidak kembar, jalur error teruji), tetapi **belum** dengan berkas ILOSTAT asli Anda, karena berkas mentah tidak ikut terunggah. Nama kolom SDMX (`REF_AREA`, `TIME_PERIOD`, `OBS_VALUE`, `OBS_STATUS`, `SEX`, `OCU`, `ECO`) adalah asumsi standar SDMX. Karena itu **Langkah 0 wajib**.

**Saya:**
Setuju, dan itu justru alasan saya tidak mau langsung menjalankan pembersih. Saya inspeksi dulu berkas mentahnya, baru kolom dan dimensinya saya kunci.

> **Dasar sumber:** Sprint 1 §3 (enam asumsi dan catatan jujur pengujian).
> **Status bukti:** [REKONSTRUKSI] atas jawaban saya; keenam asumsi dan catatan Claude [TERBUKTI] verbatim. Angka 4 seri dan 121 rincian dikonfirmasi di §2.9.

---

### 2.4 Langkah 0 — Inspeksi berkas ILOSTAT mentah (`cek_ilo.py`)

**Saya:**
Berikan skrip inspeksi sekali pakai untuk dua berkas `DF_SDG_0851_SEX_OCU_NB.csv` dan `DF_SDG_0831_SEX_ECO_RT.csv` di `data/raw/ilostat/2026-10-20/data/`. Saya mau lihat nama kolom, jumlah nilai unik per kolom, dan sel kosong. Skrip ini sementara, jangan masuk commit.

**Claude:**
Simpan sebagai `cek_ilo.py` di akar repo (jangan di-commit), lalu jalankan `python cek_ilo.py`:

```python
"""Inspeksi cepat berkas ILOSTAT mentah (sekali, sebelum menulis pembersih). Jalankan dari akar repo:
    python cek_ilo.py
Berkas ini sementara; tidak perlu di-commit."""
from pathlib import Path

import pandas as pd

BERKAS = [
    "data/raw/ilostat/2026-10-20/data/DF_SDG_0851_SEX_OCU_NB.csv",
    "data/raw/ilostat/2026-10-20/data/DF_SDG_0831_SEX_ECO_RT.csv",
]
for b in BERKAS:
    df = pd.read_csv(Path(b), dtype=str)
    print("=" * 70)
    print(b, df.shape)
    print("Kolom:", df.columns.tolist())
    for k in df.columns:
        n = df[k].nunique(dropna=False)
        if n <= 40:
            print(f"  {k:<22} {n:>3} nilai unik: {sorted(df[k].dropna().unique())[:40]}")
        else:
            print(f"  {k:<22} {n:>3} nilai unik (contoh: {list(df[k].dropna().unique()[:3])})")
    print("  kosong per kolom (hanya yang >0):", {k: int(v) for k, v in df.isna().sum().items() if v})
```

Yang harus Anda pastikan dari keluarannya:

- Kolom wilayah, waktu, nilai, status memang bernama `REF_AREA`, `TIME_PERIOD`, `OBS_VALUE`, `OBS_STATUS`. Jika beda, ubah konstanta `KOL_*` di `ilostat.py` (Langkah 1).
- Kolom dimensi memang `SEX` + `OCU` (berkas 0851) dan `SEX` + `ECO` (berkas 0831).
- `REF_AREA` hanya berisi `IDN`.
- **Ada tidaknya kolom dimensi lain yang bervariasi** (mis. `UNIT_MEASURE`, `MEASURE`, `SOURCE`, `CURRENCY`/jenis mata uang). Jika ada kolom lain dengan lebih dari satu nilai unik, tambahkan ke daftar `dimensi` di `SERI_ILO`, kalau tidak, pembersih akan berhenti dengan pesan *kunci kembar dengan nilai berbeda* (disengaja, agar tidak ada nilai yang diam-diam tertimpa).
- Format `TIME_PERIOD` (harapannya `2015`, empat digit).

**Saya:**
Saya jalankan, lalu saya baca keluarannya terhadap lima poin itu. Yang saya cek: nama kolom wilayah/waktu/nilai/status, dimensi `SEX`+`OCU` dan `SEX`+`ECO`, isi `REF_AREA`, format `TIME_PERIOD`, dan kolom-kolom metadata yang mungkin bervariasi. Dari keluarannya, kolom satuan dan penanda memang ada dan masing-masing hanya satu nilai per berkas: `UNIT_MEASURE=LC` dengan `NOTE_INDICATOR=IDR` pada 0851, dan `UNIT_MEASURE=PT` dengan `UNIT_MEASURE_TYPE=RT` pada 0831. Berarti tidak ada dimensi tambahan yang perlu masuk `SERI_ILO["dimensi"]`.

**Claude:**
Itu sesuai kebutuhan: kolom metadata satu-nilai tidak membentuk kunci kembar, jadi cukup `SEX`+`OCU` dan `SEX`+`ECO` sebagai dimensi. Nilai `LC`/`PT` itu juga akan berguna kemudian sebagai bukti satuan seri ILOSTAT saat verifikasi katalog. Karena struktur kolomnya sudah Anda konfirmasi dari data asli, konstanta `KOL_*` pada `ilostat.py` bisa dipertahankan sesuai kode di bawah.

**Saya:**
Oke. Simpan dulu hasilnya; nilai `LC`/`PT` itu saya catat karena nanti dibutuhkan untuk memastikan satuan ILOSTAT yang katalog awalnya tidak punya kolom satuan.

> **Dasar sumber:** Sprint 1 §4 (kode `cek_ilo.py`, lima hal yang diperiksa); `1_8_3PANDUAN_TAHAP4_KATALOG_SERI.md` §1 tabel kedua (bukti `UNIT_MEASURE=LC` + `NOTE_INDICATOR=IDR` untuk 0851, `UNIT_MEASURE=PT` + `RT` untuk 0831 "dari keluaran `cek_ilo.py` Anda").
> **Status bukti:** Kode dan daftar pemeriksaan [TERBUKTI]. Isi keluaran penuh `cek_ilo.py` **tidak ada di sumber**; hanya nilai `LC/IDR` dan `PT/RT` yang terbukti dari panduan katalog. Laporan saya selebihnya [REKONSTRUKSI]. Bahwa nama kolom SDMX sesuai asumsi disimpulkan dari fakta bahwa pembersih berjalan dan menghasilkan 903 baris ILOSTAT.

---

### 2.5 Membangun pembersih ILOSTAT (`src/silver/ilostat.py`)

**Saya:**
Sekarang tulis `src/silver/ilostat.py`. Batasan implementasinya:

- satu baris = seri × wilayah × periode × rincian × berkas, semua kombinasi dimensi disimpan apa adanya;
- `seri_kode` diturunkan dari nama berkas (tanpa awalan `DF_`);
- `IDN` → `9999`, kode lain harus gagal keras;
- nilai kosong atau tak terbaca angka tidak disimpan, tapi jumlahnya harus terhitung supaya bisa masuk log;
- duplikat identik jadi satu, duplikat dengan nilai berbeda harus menghentikan proses. Jangan ada nilai yang tertimpa diam-diam;
- periode non-tahunan jangan diratakan.

**Claude:**
Berikut kerangka intinya. Konstanta di bagian atas adalah titik penyesuaian bila hasil `cek_ilo.py` berkata lain:

```python
"""Pembersih Silver untuk seri ILOSTAT (SDMX CSV hasil src/ekstraksi/ilostat.py).

Aturan: satu baris = seri x wilayah x periode x rincian x berkas. Seluruh kombinasi dimensi
(SEX x OCU atau SEX x ECO) disimpan APA ADANYA dalam kolom `rincian`; memilih rincian yang
sebanding dengan BPS adalah pekerjaan Gold (Sprint 2), bukan Silver.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from .wilayah import INDONESIA

# Nama kolom pada CSV SDMX ILOSTAT. Bila hasil cek_ilo.py menunjukkan nama lain, ubah di sini.
KOL_WILAYAH = "REF_AREA"
KOL_WAKTU = "TIME_PERIOD"
KOL_NILAI = "OBS_VALUE"
KOL_STATUS = "OBS_STATUS"

KODE_WILAYAH_ILO = {"IDN": INDONESIA}  # ILOSTAT memakai ISO3; Silver memakai 9999 untuk Indonesia

# seri_kode = nama berkas tanpa awalan "DF_". `dimensi` = kolom yang membentuk `rincian`.
SERI_ILO = {
    "SDG_0851_SEX_OCU_NB": {"satuan": "rupiah_per_jam", "dimensi": ["SEX", "OCU"]},
    "SDG_0831_SEX_ECO_RT": {"satuan": "persen", "dimensi": ["SEX", "ECO"]},
}

POLA_PERIODE = [
    ("tahun", r"^\d{4}$"),
    ("semester", r"^\d{4}-S[12]$"),
    ("triwulan", r"^\d{4}-Q[1-4]$"),
    ("bulan", r"^\d{4}-(0[1-9]|1[0-2])$"),
]

# Kolom tambahan di luar skema minimal: kode dimensi mentah dan status observasi (mis. B = patahan seri)
KOLOM_TAMBAHAN = ["status_obs", "dim_sex", "dim_ocu", "dim_eco"]
KUNCI = ["seri_kode", "wilayah_kode", "periode", "rincian", "_berkas_raw"]
```

Fungsi-fungsinya:

- `_seri_dari_berkas(berkas)` — `DF_SDG_0851_SEX_OCU_NB.csv` → `SDG_0851_SEX_OCU_NB`.
- `_jenis_periode(periode)` — mencocokkan `POLA_PERIODE`; format tak dikenal → `ValueError("Format periode ILOSTAT tidak dikenal: …")`.
- `_bersihkan_satu_seri(seri, d)` — memvalidasi kolom (`KeyError` bila kolom wajib hilang), memeriksa dimensi tanpa sel kosong, membuang nilai kosong/tak terbaca (dihitung di `ilo_nilai_kosong` dan `ilo_nilai_tak_terbaca`), memetakan `REF_AREA` lewat `KODE_WILAYAH_ILO`, membentuk `rincian`, mengisi kolom wajib + `status_obs` + `dim_*`, lalu memeriksa duplikat.
- `bangun_silver_ilostat(mentah)` — menyaring `sumber == "ilostat"`, menurunkan `seri_kode`, menolak seri yang belum terdaftar di `SERI_ILO`, memanggil `_bersihkan_satu_seri` per seri dan menumpuk hasilnya.

Inti pembentukan `rincian` dan penanganan duplikat:

```python
bagian = [d[k].astype(str).str.strip().str.lower() for k in dimensi]
rincian = bagian[0]
for b in bagian[1:]:
    rincian = rincian + "_" + b
out["rincian"] = rincian
...
out["outlier_ekstrem"] = False  # penanda ekstrem hanya untuk provinsi; Indonesia (9999) tidak ikut
...
dup = out.duplicated(KUNCI, keep=False)
if dup.any():
    beda = out[dup].groupby(KUNCI)["nilai"].nunique()
    if (beda > 1).any():
        contoh = d.loc[out[dup].index].dropna(axis=1, how="all").head(6).to_string()
        raise ValueError(f"{seri}: kunci kembar dengan nilai berbeda. Kemungkinan ada dimensi lain "
                         f"yang belum masuk SERI_ILO['dimensi'] (jalankan cek_ilo.py). Contoh:\n{contoh}")
stat["ilo_duplikat_dibuang"] = int(out.duplicated(KUNCI).sum())
out = out.drop_duplicates(KUNCI, keep="last")
```

Statistik yang dikumpulkan untuk log dan cetakan: `baris_mentah_ilo`, `ilo_nilai_kosong`, `ilo_nilai_tak_terbaca`, `ilo_duplikat_dibuang`, `baris_silver_ilo`, `rincian_ilo`, `status_obs_terisi`.

**Saya:**
Saya tinjau beberapa titik. Pertama, kenapa baris tanpa nilai dibuang, bukan disimpan sebagai `NaN`? Kedua, kenapa duplikat identik cukup dijadikan satu tetapi duplikat bernilai beda harus `raise`, bukan diambil `last` saja? Ketiga, `POLA_PERIODE` punya semester/triwulan/bulan padahal ini ILOSTAT tahunan.

**Claude:**
1. Nilai kosong: aturan baku skema Silver adalah hanya memuat observasi yang ada. Jumlah yang dibuang tidak hilang jejaknya karena dihitung (`ilo_nilai_kosong`, `ilo_nilai_tak_terbaca`) dan masuk dampak baris di log.
2. Duplikat: bila nilainya identik, menjadikannya satu baris tidak mengubah informasi. Bila kunci sama tetapi nilai beda, itu tanda ada dimensi yang belum masuk `SERI_ILO["dimensi"]`; memilih salah satunya akan menimpa nilai secara diam-diam, jadi prosesnya sengaja berhenti dengan contoh baris.
3. `POLA_PERIODE` adalah penjaga: periode yang bukan empat digit tidak diratakan ke tahunan, tetapi diberi `jenis_periode` yang benar agar `skema.py` dan keputusan berikutnya bisa membedakannya. Format di luar keempat pola menghentikan proses.

**Saya:**
Penjelasan 2 masuk akal. Satu tambahan: `keep="last"` pada `drop_duplicates` hanya aman karena sebelumnya sudah dipastikan semua duplikat bernilai identik. Itu harus tetap berlaku jika ada yang mengubah blok pemeriksaan di atasnya. Saya catat sebagai asumsi di dokumentasi nanti.

> **Dasar sumber:** Sprint 1 §5 (kode `ilostat.py` dan daftar "hal penting").
> **Status bukti:** Kode dan penjelasan fungsi [TERBUKTI]; tinjauan dan catatan saya [REKONSTRUKSI].

---

### 2.6 Mengganti isi `src/silver/__init__.py` tanpa menyentuh logika BPS

**Saya:**
Sekarang `src/silver/__init__.py`. Syaratnya: logika BPS tidak boleh berubah. Baris BPS harus tetap 1.362, `sel kosong diharapkan` tetap 16, `outlier ditandai` tetap 24. ILOSTAT hanya ditumpuk, tidak digabung nilainya.

**Claude:**
Bagian BPS tidak diubah logikanya. Hanya `bangun_silver` lama diganti nama menjadi `bangun_silver_bps`, lalu ada `bangun_silver` baru yang menggabungkan BPS dan ILOSTAT. Struktur isi barunya:

```python
from .grid import (bandingkan_format, bentuk_grid, kelengkapan, pilih_kanonik,
                   sel_kosong_diharapkan, tandai_ekstrem)
from .ilostat import KOLOM_TAMBAHAN, bangun_silver_ilostat
from .wilayah import INDONESIA, NAMA_PROVINSI

NIM = "124450102"  # NIM Anda (dipakai pada draf log dan perintah metrics.json)
KODE_LOG_MULAI = 12       # <-- nomor K- berikutnya setelah baris terakhir di log-keputusan.csv
JENIS_PERIODE_TAHUN = "tahun"
SATUAN_BAKU = {"1172": "rupiah_per_jam", "2153": "persen"}  # 2153: persen, lihat K-002

KOLOM_WAJIB = ["sumber", "seri_kode", "wilayah_kode", "nama_wilayah", "periode", "jenis_periode",
               "rincian", "nilai", "satuan", "_berkas_raw", "_sha256_raw"]
KOLOM_URUT = KOLOM_WAJIB + ["outlier_ekstrem"] + KOLOM_TAMBAHAN
KUNCI_URUT = ["sumber", "seri_kode", "wilayah_kode", "periode", "rincian", "_berkas_raw"]
JALUR_SILVER = Path("data/silver/silver.parquet")
JALUR_LAPORAN = Path("reports")
```

Pembungkus gabungan:

```python
def bangun_silver(mentah):
    """Silver gabungan BPS + ILOSTAT. Baris antar-sumber ditumpuk, TIDAK digabung nilainya."""
    s_bps, st_bps = bangun_silver_bps(mentah)
    s_ilo, st_ilo = bangun_silver_ilostat(mentah)
    silver = pd.concat([s_bps, s_ilo], ignore_index=True).reindex(columns=KOLOM_URUT)
    silver["outlier_ekstrem"] = silver["outlier_ekstrem"].astype(bool)
    silver["periode"] = silver["periode"].astype(str)
    silver = silver.sort_values(KUNCI_URUT).reset_index(drop=True)  # urutan tetap -> hasil deterministik

    stat = {**st_bps, **st_ilo}
    stat["baris_silver"] = len(silver)
    stat["baris_indonesia"] = int((silver["wilayah_kode"] == INDONESIA).sum())
    stat["seri_silver"] = int(silver["seri_kode"].nunique())
    stat["rincian_dienkode"] = int(silver["rincian"].nunique())
    return silver, stat
```

Isi `bangun_silver_bps` sama dengan versi lama: membuang nilai kosong/tak terbaca (dihitung di `baris_nilai_kosong` dan `baris_nilai_tak_terbaca`), menolak periode selain `Tahun`, memetakan wilayah berdasarkan kode (bukan nama) terhadap 38 provinsi + `9999`, membentuk `seri_kode = "var" + var_id`, `rincian` lewat `_rincian(turvar)` (nilai `tidak ada` atau kosong menjadi `total`), `satuan` lewat `SATUAN_BAKU`, menghentikan proses bila kunci kembar bernilai beda, lalu memanggil `tandai_ekstrem`.

**Saya:**
Ada dua hal yang saya pertanyakan. Pertama, di `jalankan` kamu menyaring grid, uji silang, dan penghitungan outlier ke `silver[silver["sumber"] == "bps"]`. Apa alasannya? Kalau ILOSTAT ikut, apa yang rusak? Kedua, `sort_values(KUNCI_URUT)`: urutan baris Silver berubah dibanding versi lama. Apa ada yang bergantung pada urutan lama?

**Claude:**
1. `bandingkan_format` menghitung berkas CSV vs JSON per kunci. Tanpa penyaringan ke BPS, dua berkas CSV ILOSTAT dihitung sebagai `hanya_csv` dan mengacaukan uji silang CSV vs JSON yang seharusnya tetap `nilai_berbeda: 0`. Grid dan penghitungan outlier juga memang hanya bermakna untuk provinsi BPS (K-006).
2. Pengurutan menurut kunci membuat keluaran deterministik, `silver.parquet` sama setiap kali dijalankan. Yang bergantung pada urutan hanyalah anggapan kita sendiri tentang keluaran; pemeriksa skema bekerja pada kolom dan kunci, bukan posisi baris.

**Saya:**
Poin 2 saya terima. Satu syarat lagi: draf log jangan menggandakan keputusan lama. Keputusan tentang nilai kosong BPS, duplikat, Indonesia, ekstrem, dan grid sudah tercatat di K-005 sampai K-010.

**Claude:**
Sudah begitu desainnya. `_draf_log` kini hanya memuat keputusan **baru** terkait ILOSTAT; draf lama (nilai kosong, duplikat, Indonesia, ekstrem, grid) kemungkinan sudah tercatat sebagai K-005…K-010 di log Anda dan menempelnya lagi akan menggandakan. Tiga baris draf baru:

1. Seluruh kombinasi dimensi ILOSTAT (SEX × OCU, SEX × ECO) disimpan di kolom `rincian` (huruf kecil, digabung `_`) beserta `dim_sex/dim_ocu/dim_eco`; tidak ada yang dibuang. Alternatif ditolak: hanya menyimpan `SEX_T` + total. Dampak: `stat["rincian_ilo"]`.
2. Status observasi (`OBS_STATUS`, mis. `B` = patahan seri) disimpan di `status_obs`. Alternatif ditolak: membuang kolom status. Dampak: `stat["status_obs_terisi"]`.
3. Baris ILOSTAT (`REF_AREA=IDN`) diberi `wilayah_kode 9999`; baris tanpa nilai tidak disimpan. Alternatif ditolak: mengisi nilai kosong. Dampak: `ilo_nilai_kosong + ilo_nilai_tak_terbaca`.

Fungsi `jalankan` menulis `silver.parquet`, `reports/kelengkapan_panel.csv`, dan `reports/sel_kosong_grid.csv`, lalu mencetak ringkasan (baris mentah BPS/ILOSTAT, nilai kosong dibuang, duplikat dibuang, baris Silver per sumber, seri/rincian unik, uji silang CSV vs JSON, outlier ditandai, sel kosong diharapkan, kelengkapan panel), draf log, dan perintah `metrics.json`.

Ringkasan perubahan agar bisa Anda tinjau:

| Perubahan | Alasan |
| :-- | :-- |
| `bangun_silver` → `bangun_silver_bps` + pembungkus `bangun_silver` baru | Menambah ILOSTAT tanpa menyentuh logika BPS |
| Grid, uji silang, dan hitung outlier dipanggil pada `silver[silver["sumber"] == "bps"]` | Tanpa ini, `bandingkan_format` menghitung 2 berkas CSV ILOSTAT sebagai `hanya_csv` dan mengacaukan uji silang CSV vs JSON |
| Hasil diurutkan berdasarkan kunci | Keluaran deterministik, `silver.parquet` sama setiap kali dijalankan |
| `_draf_log` kini hanya memuat keputusan **baru** ILOSTAT | Draf lama kemungkinan sudah tercatat sebagai K-005…K-010; menempelnya lagi akan menggandakan |
| Perintah `metrics.json` yang dicetak kini berisi `seri_silver`, `rincian_dienkode`, `baris_silver` | Sesuai kriteria selesai Sprint 1 |

> **Dasar sumber:** Sprint 1 §6 (kode lengkap `__init__.py` dan tabel perbedaan).
> **Status bukti:** Kode dan tabel [TERBUKTI]; pertanyaan dan syarat saya [REKONSTRUKSI]. Bahwa Silver akhirnya berisi ILOSTAT 903 baris dan BPS tetap 681 CSV + 681 JSON [TERBUKTI] (panduan Sprint 2 §1).

---

### 2.7 Pemeriksaan mandiri tambahan (`src/silver/cek.py`)

**Saya:**
`skema.py` hanya memeriksa skema dan kunci. Saya mau pemeriksaan mandiri yang membuktikan invarian yang saya pedulikan: kunci tidak kembar, himpunan seri tepat empat, semua baris ILOSTAT berkode wilayah `9999`, dan baris BPS tidak berubah dari 1.362. Untuk yang terakhir, jangan langsung gagal, cukup peringatan, karena bisa saja perubahan BPS di masa depan disengaja. Skrip ini tidak mengubah data.

**Claude:**
```python
"""Pemeriksaan mandiri Sprint 1 (tidak mengubah data):  python -m src.silver.cek [jalur.parquet]"""
from src.common.skema import KUNCI, periksa_silver

SERI_DIHARAPKAN = {"var1172", "var2153", "SDG_0851_SEX_OCU_NB", "SDG_0831_SEX_ECO_RT"}
BARIS_BPS_REFERENSI = 1362  # Silver BPS sebelum Sprint 1 (681 kunci x CSV dan JSON)

def main():
    jalur = Path(sys.argv[1] if len(sys.argv) > 1 else "data/silver/silver.parquet")
    df = pd.read_parquet(jalur)
    try:
        from src.common.manifest import baca
        manifest = baca()
    except FileNotFoundError:
        manifest = None
        print("PERINGATAN MANIFEST.csv tidak ada; lineage tidak diperiksa.")

    gagal = [f"skema: {s}" for s in periksa_silver(df, manifest)]
    if df.duplicated(KUNCI).any():
        gagal.append(f"kunci kembar: {int(df.duplicated(KUNCI).sum())} baris")
    seri = set(df["seri_kode"])
    if seri != SERI_DIHARAPKAN:
        gagal.append(f"seri tidak sesuai harapan. kurang: {sorted(SERI_DIHARAPKAN - seri)}, lebih: {sorted(seri - SERI_DIHARAPKAN)}")
    ilo = df[df["sumber"] == "ilostat"]
    if not ilo.empty and set(ilo["wilayah_kode"]) != {9999}:
        gagal.append(f"baris ILOSTAT punya wilayah_kode selain 9999: {sorted(set(ilo['wilayah_kode']))}")
    n_bps = int((df["sumber"] == "bps").sum())
    if n_bps != BARIS_BPS_REFERENSI:
        print(f"PERINGATAN baris BPS {n_bps} != {BARIS_BPS_REFERENSI}. Pastikan perubahan ini memang disengaja.")
    ...
```

Skrip ini juga mencetak baris per sumber/seri, jumlah rincian unik per sumber, dan sebaran `status_obs`. Bila semua lolos, ia mencetak perintah bukti artefak: `python -m src.common.hasil 124450102 seri_silver=… rincian_dienkode=… baris_silver=…`. Bila ada `GAGAL`, keluar dengan kode 1.

**Saya:**
Bagus. Satu hal yang saya cek di kode: `periksa_silver(df, manifest)` dipanggil dengan manifest supaya `_sha256_raw` juga dicocokkan ke `MANIFEST.csv`, jadi lineage ILOSTAT ikut dibuktikan, bukan hanya skema.

**Claude:**
Tepat. Bila `MANIFEST.csv` tidak ada, skrip mencetak `PERINGATAN` dan melewatkan pemeriksaan lineage, sehingga kegagalan manifest tidak diam-diam dianggap lolos.

> **Dasar sumber:** Sprint 1 §7 (kode `cek.py`).
> **Status bukti:** Kode [TERBUKTI]; permintaan dan pengamatan saya [REKONSTRUKSI]. Hasil eksekusi `cek.py` tidak tersedia di sumber.

---

### 2.8 Eksekusi, verifikasi, dan rencana bila pipeline terhenti di tahap lain

**Saya:**
Urutan eksekusi dan kriteria lolosnya apa? Saya mau kriteria yang bisa dibandingkan dengan angka lama, bukan sekadar "tidak error".

**Claude:**
Dari akar repo (PowerShell maupun Bash perintahnya sama):

```bash
# (jika belum) data mentah + dependensi
python unduh_data.py --kasus 12
pip install -r requirements.txt

# 1. Pipeline penuh
python pipeline.py

# 2. Gerbang skema starter
python -m src.common.skema data/silver/silver.parquet

# 3. Pemeriksaan tambahan Sprint 1
python -m src.silver.cek
```

Hasil yang diharapkan:

- Skema: `LOLOS N baris, 4 seri, 39 wilayah, 6 berkas sumber`. Sebelumnya `2 seri … 4 berkas`; kini +2 seri dan +2 berkas ILOSTAT. Jumlah wilayah tetap 39 (38 provinsi + `9999`).
- `cek.py`: tidak ada baris `GAGAL`; **baris BPS tetap 1.362** (jika `PERINGATAN` muncul, ada yang berubah di bagian BPS).
- Cetakan pipeline menampilkan `uji silang CSV vs JSON` dengan `nilai_berbeda: 0` seperti sebelumnya, dan `sel kosong diharapkan: 16`, `outlier ditandai: 24` (tidak boleh berubah karena ILOSTAT tidak ikut dihitung).

**Saya:**
Bagaimana kalau `pipeline.py` berhenti bukan di Silver? Tahap `gold` dan `validasi` bukan cakupan Sprint 1, dan saya tidak mau pembuktian Silver tersandera galat di tahap lain.

**Claude:**
Jika `pipeline.py` berhenti di tahap `gold` atau `validasi` (modul itu pekerjaan sprint berikutnya dan mungkin belum siap menerima baris ILOSTAT), jalankan Silver saja untuk memverifikasi Sprint 1:

```bash
python -c "from src import ekstraksi, silver; silver.jalankan(ekstraksi.jalankan())"
```

Pembagian tanggung jawabnya: error di tahap `gold` ada di bawah tanggung jawab Anda sendiri (Transformasi & Panel), jadi catat dan kerjakan di Sprint 2; untuk `validasi`, koordinasikan dengan Cerine. Keduanya di luar cakupan Sprint 1.

**Saya:**
Setuju. Kalau terjadi, galat `gold` saya catat sebagai pekerjaan Sprint 2 dan galat `validasi` saya bawa ke Cerine. Verifikasi Sprint 1 saya pegang pada tiga hal: gerbang skema, `cek.py`, dan angka BPS yang tidak bergerak.

**Saya:**
Untuk berjaga-jaga, beri saya tabel gejala dan penyebabnya, supaya kalau ada yang gagal saya tidak menebak.

**Claude:**
*(Rencana kontingensi, belum tentu terjadi.)*

| Gejala | Penyebab umum | Perbaikan |
| :-- | :-- | :-- |
| `KeyError: ... kolom ['OCU'] tidak ada di data mentah` | Nama kolom di CSV berbeda | Lihat keluaran `cek_ilo.py`; ubah `KOL_*` atau `SERI_ILO[...]["dimensi"]` |
| `ValueError: ... kunci kembar dengan nilai berbeda` | Ada dimensi lain yang bervariasi (unit, mata uang, sumber) | Tambahkan kolom itu ke `dimensi` di `SERI_ILO` (ikut membentuk `rincian`), lalu jalankan ulang |
| `ValueError: Format periode ILOSTAT tidak dikenal` | `TIME_PERIOD` bukan `YYYY` | Tambahkan pola di `POLA_PERIODE` sesuai format yang dikenal `skema.py` |
| `ValueError: REF_AREA di luar ['IDN']` | Berkas memuat negara lain | Saring ke `IDN` sebelum Silver atau tambahkan keputusan di log |
| `ValueError: Seri ILOSTAT belum didaftarkan` | Ada berkas ILOSTAT baru | Daftarkan di `SERI_ILO` dengan satuan dan dimensinya |
| `skema.py` → `periode tidak sesuai format` | `jenis_periode` tidak cocok polanya | Periksa `_jenis_periode`; tahunan harus `^\d{4}$` |
| `skema.py` → `berkas sumber tidak cocok dengan MANIFEST.csv` | Berkas mentah diubah/diunduh ulang | Jalankan `python unduh_data.py --kasus 12` |
| `ImportError ... pyarrow` | Dependensi belum terpasang | `pip install -r requirements.txt` |
| Baris BPS bukan 1.362 | Logika BPS ikut berubah | Bandingkan `bangun_silver_bps` dengan versi lama; seharusnya identik |

**Saya:**
Baris terakhir yang paling penting buat saya, karena itu satu-satunya yang menandakan saya merusak sesuatu yang sudah benar. Kalau muncul, saya diff `bangun_silver_bps` dengan versi lama dulu sebelum menyentuh yang lain.

> **Dasar sumber:** Sprint 1 §8 (perintah, hasil yang diharapkan, rencana bila pipeline berhenti di `gold`/`validasi`), §11 (tabel pemecahan masalah).
> **Status bukti:** Perintah dan harapan [TERBUKTI] sebagai instruksi; tabel gejala [RENCANA]. Fakta bahwa pipeline Silver kemudian berjalan tanpa galat [TERBUKTI] oleh panduan katalog §1 ("pipeline Anda berjalan tanpa galat"). Keluaran `cek.py`/gerbang skema aktual tidak ada di sumber.

---

### 2.9 Bukti artefak `metrics.json`

**Saya:**
Sekarang `metrics.json`. Saya tidak akan mengetik angka dari panduan. Ambil dari cetakan pipeline.

**Claude:**
Ambil perintah yang dicetak di akhir `pipeline.py` (blok `--- PERINTAH metrics.json ---`, NIM sudah terisi), atau dari `cek.py`:

```bash
python -m src.common.hasil 124450102 seri_silver=4 rincian_dienkode=<angka_dari_cetakan> baris_silver=<angka_dari_cetakan>
```

Jangan mengarang angkanya, salin dari cetakan. Perintah ini menulis `results/124450102/metrics.json` (berisi `metrik`, `seed`, `data_hash` dari MANIFEST, dan `perangkat`).

**Saya:**
Dari cetakan saya: `seri_silver=4`, `rincian_dienkode=121`, `baris_silver=2265`. Saya cocokkan dengan perhitungan saya: 1.362 baris BPS + 903 baris ILOSTAT = 2.265, dan 121 = 1 (`total` BPS) + 84 + 36, jadi seluruh kombinasi `SEX × OCU` dan `SEX × ECO` punya observasi. Tidak ada kombinasi yang hilang diam-diam.

**Claude:**
Cocok. Hitungan itu sekaligus bukti bahwa tidak ada kombinasi rincian ILOSTAT yang kosong sama sekali dan bahwa baris BPS tidak berubah. Perintahnya:

```bash
python -m src.common.hasil 124450102 seri_silver=4 rincian_dienkode=121 baris_silver=2265
```

**Saya:**
Satu pertanyaan sebelum commit: definisi `rincian_dienkode` sebagai jumlah `rincian` unik di seluruh Silver masih asumsi dari Claude. Saya catat itu di `AI_LOG.md` sebagai hal yang saya verifikasi/akui sebagai asumsi, dan di checklist tetap tertulis harus dicocokkan dengan panduan/dosen.

**Claude:**
Itu pencatatan yang tepat. Bila definisi resmi berbeda, perubahannya satu baris pada `stat["rincian_dienkode"]` di `bangun_silver`, lalu `metrics.json` dibuat ulang dengan perintah yang sama.

Commit dan kirim:

```bash
git add src/silver/__init__.py src/silver/ilostat.py src/silver/cek.py log-keputusan.csv results/124450102/metrics.json
git commit -m "Sprint 1: Silver BPS + ILOSTAT, rincian ILOSTAT disimpan apa adanya"
git push
```

Kemudian **kirim dari Papan Tim di Workbench** sebagai bukti artefak (itu langkah manual di platform; commit saja belum cukup).

**Saya:**
Dicatat: `cek_ilo.py` tidak ikut `git add`, dan pengiriman lewat Papan Tim saya lakukan manual setelah push.

> **Dasar sumber:** Sprint 1 §9; angka `4, 121, 2265` dikonfirmasi oleh `1_20_PANDUAN_SPRINT2_GOLD.md` §10 ("Angka Sprint 1 (4, 121, 2265) diambil dari `metrics.json` Anda saat ini") dan §1 (Silver 2.265 baris: BPS 681 CSV + 681 JSON, ILOSTAT 903).
> **Status bukti:** [TERBUKTI] untuk ketiga angka dan komposisi baris; penelusuran aritmetika saya adalah turunan langsung dari angka-angka itu. Perintah commit [TERBUKTI]; pelaksanaan pengiriman Papan Tim tidak terdokumentasi di sumber.

---

### 2.10 Dokumentasi pendamping Sprint 1

**Saya:**
Apa saja dokumentasi yang harus ikut sebelum Sprint 1 saya anggap tutup?

**Claude:**
Empat hal:

1. **`log-keputusan.csv`**: tempel 3 baris draf yang dicetak pipeline (periksa isi dan nomor K-nya dulu).
2. **`docs/data-dictionary.md`**: tambahkan kolom baru: `status_obs` (string, nullable; `B` = patahan seri), `dim_sex`, `dim_ocu`, `dim_eco` (string, nullable; kode SDMX mentah), dan jelaskan format `rincian` ILOSTAT (`<sex>_<ocu|eco>`, huruf kecil).
3. **`AI_LOG.md`**: catat pemakaian AI untuk tugas ini (tanggal, NIM, tools, tujuan) **dan apa yang Anda ubah/verifikasi sendiri** (mis. nama kolom hasil `cek_ilo.py`, angka `rincian_dienkode`).
4. **`sprint/sprint-1/124450102.md`**: catatan progres sprint, merujuk ke bukti `metrics.json`.

**Saya:**
Untuk log, saya periksa dulu ketiga baris sebelum menempel: kodenya berurutan dari `K-012`, kolom `dampak` terisi angka dari cetakan (jumlah rincian ILOSTAT, jumlah `status_obs` terisi, jumlah nilai kosong/tak terbaca), dan tidak ada yang menduplikasi K-005 sampai K-010. Hasilnya log saya berakhir di `K-014`.

Untuk `AI_LOG.md`, yang saya tulis sebagai verifikasi mandiri: nama kolom SDMX dan satu-nilai metadata dari `cek_ilo.py`; angka `rincian_dienkode` yang saya turunkan dari 1 + 84 + 36; invarian BPS = 1.362; dan fakta bahwa definisi `rincian_dienkode` masih asumsi. Itu sesuai ketentuan bahwa setiap entri wajib memuat apa yang diubah atau diverifikasi secara kritis oleh mahasiswa.

**Claude:**
Itu yang diminta ketentuan `AI_LOG.md`. Untuk `data-dictionary.md`, pastikan format `rincian` ILOSTAT (`<sex>_<ocu|eco>`) dituliskan dengan contoh `sex_t_ocu_skill_total` dan `sex_m_eco_sector_agr`, supaya Gold tahu cara memfilternya tanpa mem-parsing string, atau memakai `dim_*`.

> **Dasar sumber:** Sprint 1 §10 (dokumentasi), §3 asumsi 6 dan panduan katalog §1 ("K-012..K-014 dipakai Sprint 1") untuk batas `K-014`; konteks §8 (aturan `AI_LOG.md`, `data-dictionary.md`).
> **Status bukti:** Daftar dokumen [TERBUKTI] sebagai instruksi; log berakhir di `K-014` [TERBUKTI] oleh panduan katalog. Isi aktual `AI_LOG.md`, `data-dictionary.md`, dan `sprint/sprint-1/124450102.md` tidak ada di sumber; kalimat saya [REKONSTRUKSI].

---

### 2.11 Penutupan Sprint 1: checklist dan butir terbuka

**Saya:**
Beri checklist akhir Sprint 1 supaya saya bisa menandai mana yang sudah dan mana yang masih terbuka.

**Claude:**
- [ ] `cek_ilo.py` dijalankan; nama kolom dan dimensi tambahan sudah dipastikan
- [ ] `src/silver/ilostat.py` dibuat; `src/silver/__init__.py` diganti; `NIM` sudah `124450102`
- [ ] `python pipeline.py` menulis `data/silver/silver.parquet`
- [ ] `python -m src.common.skema data/silver/silver.parquet` → **LOLOS**, 4 seri, 39 wilayah, 6 berkas
- [ ] `python -m src.silver.cek` → tanpa `GAGAL`, kunci tidak kembar, baris BPS = 1.362
- [ ] Definisi `rincian_dienkode` sudah dicocokkan dengan panduan/dosen
- [ ] `results/124450102/metrics.json` dibuat dengan angka dari cetakan, di-commit, di-push
- [ ] Bukti dikirim dari **Papan Tim**
- [ ] `log-keputusan.csv`, `data-dictionary.md`, `AI_LOG.md`, catatan sprint diperbarui

**Saya:**
Status dari sisi saya, jujur per butir. Yang sudah terbukti angka dan keluarannya: Silver BPS + ILOSTAT terbentuk (2.265 baris, 4 seri, 121 rincian), `metrics.json` Sprint 1 memuat tiga angka itu, dan log berakhir di `K-014`. Yang masih terbuka: pencocokan definisi `rincian_dienkode` dengan dosen. Dan satu pekerjaan yang saya geser ke tahap berikutnya: kolom `dim_*` dan `status_obs` baru benar-benar dimanfaatkan di Gold. Sebelum itu saya masih punya pekerjaan persiapan Tahap 4, yaitu memverifikasi katalog seri, karena satuan `var2153` di katalog awal `tidak_ada` dan seri ILOSTAT tidak punya kolom satuan.

> **Dasar sumber:** Sprint 1 §12 (checklist verbatim); status angka dari panduan Sprint 2.
> **Status bukti:** Checklist [TERBUKTI]; penilaian status saya [REKONSTRUKSI] dengan klaim hasil dibatasi pada bukti yang ada.

---

### 2B. Lanjutan Sprint 1 — Verifikasi Katalog Seri (persiapan Tahap 4)

> **Catatan penempatan.** Panduan ini berjudul "Tahap 4 (Persiapan) — Verifikasi Katalog Seri" dan tidak menyebut nomor sprint. Ia diletakkan di antara Sprint 1 dan Sprint 2 karena (a) merujuk `cek_ilo.py` dan "K-012..K-014 dipakai Sprint 1", (b) memulai penomoran log di `K-015`, dan (c) `katalog.py` sudah dirujuk panduan Sprint 2 (`BATAS_WAJAR` "sama dengan `katalog.py`").

**Tugas (sebagaimana diterima):** kode SDG, satuan, dan nama seri di katalog awal belum tentu benar. Periksa setiap seri (`var1172`, `var2153`, `SDG_0851_SEX_OCU_NB`, `SDG_0831_SEX_ECO_RT`) terhadap judul tabel dan metadata di berkas mentah; tetapkan ulang satuan `tidak_ada` atau yang tidak cocok dengan besaran angkanya; jangan rata-ratakan periode semesteran atau bulanan ke tahunan di Silver.

**Selesai bila:** (1) setiap seri punya **satu** satuan dan kode SDG yang **tercatat sumbernya**, (2) setiap koreksi katalog tertulis di `log-keputusan.csv`.

#### 2B.1 Memahami berkas mana yang menjadi katalog awal

**Saya:**
Tugas berikutnya: memverifikasi katalog seri. Saya bingung dulu soal bahan: katalog awal itu yang mana, dan apakah saya harus mencari berkas tambahan?

**Claude:**
**Anda tidak perlu mencari berkas apa pun.** Berkas yang Anda kirim sudah cukup untuk bagian "katalog awal":

- **`KASUS.md`** adalah katalog awal yang harus diperiksa (tabel di bawah).
- **`kasus.json`** hanya daftar 23 paket kasus (nomor, judul, klaster). Tidak ada data seri di dalamnya, jadi tidak dipakai.
- Metadata BPS dan ILOSTAT yang dipakai sebagai pembanding **sudah ada di `data/raw/`**. Skrip di Langkah 1 membacanya sendiri.

Isi katalog awal (dari `KASUS.md`):

| Seri | Kode SDG di katalog | Satuan di katalog | Periode di katalog |
| :-- | :-: | :-- | :-- |
| `var1172` (BPS) | 8.5.1 | `rupiah_per_jam` | 2015–2025 |
| `var2153` (BPS) | 8.3.1 | **`tidak_ada`** | 2018–2025 |
| `SDG_0851_SEX_OCU_NB` (ILOSTAT) | 8.5.1 | *(tidak dicantumkan)* | 2007–2023 |
| `SDG_0831_SEX_ECO_RT` (ILOSTAT) | 8.3.1 | *(tidak dicantumkan)* | 2016–2023 |

Dan apa artinya bagi tugas Anda:

| Seri | Yang perlu diputuskan | Kondisi |
| :-- | :-- | :-- |
| `var2153` | Satuan `tidak_ada` harus diganti | Sudah diganti `persen` di Silver dan tercatat di **K-002**; tinggal dibuktikan dari judul/besaran angka |
| `var1172` | Apakah `rupiah_per_jam` cocok dengan besaran angkanya | Dibuktikan oleh unit di metadata BPS + nilai (kisaran ribuan sampai puluhan ribu) |
| Kedua seri ILOSTAT | Katalog tidak punya kolom satuan, jadi satuan harus **ditetapkan** dan dicatat | Bukti: `UNIT_MEASURE=LC` + `NOTE_INDICATOR=IDR` (0851) dan `UNIT_MEASURE=PT` + `RT` (0831) dari keluaran `cek_ilo.py` Anda |
| Keempat seri | Apakah kode SDG benar menurut metadata sumber | Dicek otomatis oleh `katalog.py` |

**Saya:**
Dua catatan. Pertama, untuk `var2153` saya tidak mau puas dengan "sudah diganti di K-002"; saya tetap mau bukti dari judul dan besaran angka di berkas mentah. Kedua, soal periode: apakah ada seri yang sub-tahunan dan perlu aturan khusus?

**Claude:**
Soal periode: tidak ada yang perlu diratakan. ILOSTAT: `FREQ` hanya `A` (tahunan). BPS: pembersih sudah berhenti dengan galat bila periode bukan "Tahun", dan pipeline Anda berjalan tanpa galat. `katalog.py` juga menolak Silver yang memuat `jenis_periode` selain `tahun`. Untuk `var2153`, pembuktian dari judul seri dan besaran angka (29,57 sampai 95,76, di dalam rentang 0 sampai 100) memang bagian dari yang diperiksa skrip.

> **Dasar sumber:** `1_8_3PANDUAN_TAHAP4_KATALOG_SERI.md` §1.
> **Status bukti:** Kedua tabel Claude [TERBUKTI] verbatim; kalimat saya [REKONSTRUKSI].

---

#### 2B.2 Pengumpulan bukti dari berkas mentah (`cek_katalog.py`)

**Saya:**
Saya mau bukti diambil langsung dari metadata mentah, bukan disalin dari `KASUS.md`, karena `KASUS.md` justru objek yang diperiksa. Untuk BPS saya butuh `label` (judul tabel) dan `unit` dari `var[]` di JSON, dan apakah ada kode SDG di metadata. Untuk ILOSTAT, judul resmi dataflow (kata *hourly* untuk 0851, *informal* untuk 0831) dan kolom unit di CSV. Dan satuan serta besaran nilai Silver saat ini sebagai pembanding.

**Claude:**
Simpan di **akar repo** (folder yang sama dengan `pipeline.py`). Jangan di-commit. Struktur skripnya:

```python
RAW = Path("data/raw")
BPS = {
    "var1172": ("bps/2026-10-17/json/sdg8_upah.json", "bps/2026-10-17/sdg8_upah.csv"),
    "var2153": ("bps/2026-10-17/json/sdg8_informal.json", "bps/2026-10-17/sdg8_informal.csv"),
}
ILO = {
    "SDG_0851_SEX_OCU_NB": "ilostat/2026-10-20/data/DF_SDG_0851_SEX_OCU_NB.csv",
    "SDG_0831_SEX_ECO_RT": "ilostat/2026-10-20/data/DF_SDG_0831_SEX_ECO_RT.csv",
}
DSD = "ilostat/2026-10-20/dsd/{}.json"
DATAFLOW = "ilostat/2026-10-20/metadata/dataflow.json"
POLA_SDG = re.compile(r"\b8\.\d{1,2}\.\d\b")
```

Fungsinya:

- `bagian_bps(seri, js, csv)` — membaca halaman JSON WebAPI, mencetak setiap `var` (memuat `label` dan `unit`), `turvar`/`tahun`/`turtahun`/`labelvervar`/`subject`, mencari pola kode SDG `8.x.y` di seluruh metadata JSON selain `datacontent`, lalu memeriksa CSV: bentuk, kolom, dan kolom ber-nilai-unik ≤ 15.
- `bagian_ilo(seri, csv)` — mencari item dataflow yang `id`-nya memuat kode seri (judul resmi + kode SDG), membaca DSD, dan mencetak nilai unik `FREQ`, `MEASURE`, `UNIT_MEASURE_TYPE`, `UNIT_MEASURE`, `UNIT_MULT`, `DECIMALS`, `NOTE_INDICATOR`, `SOURCE`.
- `bagian_silver()` — satuan, `jenis_periode`, `n`, min/median/maks per `seri_kode` dari `silver.parquet`.

Keluarannya dicetak ke layar dan ditulis ke `bukti_katalog.txt` (UTF-8). Empat hal yang perlu Anda baca: (1) baris `var :` pada `BPS var1172`/`var2153` memuat `label` dan `unit`; (2) baris `kode SDG (pola 8.x.y) di metadata JSON` berisi kode atau `TIDAK ADA`; (3) baris `dataflow :` ILOSTAT memuat judul resmi; (4) bagian `SILVER SAAT INI`: satuan dan min/median/maks per seri.

**Saya:**
Bagaimana kalau saya mau memeriksa tanpa skrip? Saya mau punya jalur cadangan yang bisa saya tunjukkan ke Yulia atau Cerine tanpa menjalankan skrip panjang.

**Claude:**
Dua perintah ini sudah cukup (PowerShell, dari akar repo):

```powershell
python -c "import json;d=json.load(open('data/raw/bps/2026-10-17/json/sdg8_upah.json',encoding='utf-8'));d=d[0] if isinstance(d,list) else d;print(d.get('var'))"
python -c "import json;d=json.load(open('data/raw/ilostat/2026-10-20/metadata/dataflow.json',encoding='utf-8'));[print(x.get('id'),'|',x.get('name') or x.get('names')) for x in d['data']['dataflows'] if '0851' in x.get('id','') or '0831' in x.get('id','')]"
```

(Ganti `sdg8_upah.json` dengan `sdg8_informal.json` untuk `var2153`.)

**Saya:**
Saya pakai skrip utama dan menyimpan `bukti_katalog.txt` untuk dasar pengisian katalog, dan kedua perintah satu baris itu saya jadikan pemeriksaan silang untuk satu seri BPS dan satu dataflow ILOSTAT.

> **Dasar sumber:** Katalog §3 (kode `cek_katalog.py`, empat hal yang dibaca, alternatif tanpa skrip).
> **Status bukti:** Kode [TERBUKTI]; keluaran `bukti_katalog.txt` **tidak ada di sumber**. Kalimat saya [REKONSTRUKSI].

---

#### 2B.3 Pemasangan pencatat katalog (`src/silver/katalog.py`)

**Saya:**
Sekarang pencatat katalognya. Satu prinsip yang saya pegang: nilai awal di `katalog.py` hanyalah hipotesis. Kode SDG dan satuan harus lolos uji terhadap metadata mentah dan besaran angka di Silver, dan bila tidak, hipotesisnya yang diubah, bukan buktinya.

**Claude:**
Berkas ini sudah **terisi dari `KASUS.md`** (kolom `*_awal`) dan dari bukti yang sudah ada. Kode SDG dan satuan di dalamnya adalah *hipotesis yang akan diuji*, bukan keputusan final. `judul_sumber`, `satuan_sumber`, statistik besaran, dan **bukti kode SDG** dibaca otomatis dari berkas mentah. Konstanta dan struktur intinya:

```python
KODE_LOG_MULAI_KATALOG = 15  # <-- nomor K- berikutnya setelah log Anda (K-012..K-014 dipakai Sprint 1)
ISI = "ISI"                  # penanda yang HARUS diganti; pemeriksa menolak bila masih ada
RAW = Path("data/raw")
JALUR_SILVER = Path("data/silver/silver.parquet")
JALUR_KATALOG = Path("docs/katalog_seri.csv")

# Besaran wajar per satuan (batas lebar; hanya menangkap salah satuan/skala, bukan outlier biasa).
BATAS_WAJAR = {"rupiah_per_jam": (1_000, 200_000), "persen": (0, 100)}

KATALOG = {
    "var1172": dict(sumber="bps", berkas_bukti="bps/2026-10-17/json/sdg8_upah.json",
        kode_sdg="8.5.1", bukti_sdg=ISI, satuan="rupiah_per_jam",
        alasan_satuan="Unit pada metadata var JSON BPS (lihat satuan_sumber) dan nilai 8.525-42.354 sesuai rupiah per jam",
        kode_sdg_awal="8.5.1", satuan_awal="rupiah_per_jam", dilog={}),
    "var2153": dict(sumber="bps", berkas_bukti="bps/2026-10-17/json/sdg8_informal.json",
        kode_sdg="8.3.1", bukti_sdg=ISI, satuan="persen",
        alasan_satuan="Nilai 29,57-95,76 berada dalam 0-100 dan judul seri berupa proporsi; unit di katalog awal kosong (K-002)",
        kode_sdg_awal="8.3.1", satuan_awal="tidak_ada", dilog={"satuan": "K-002"}),
    "SDG_0851_SEX_OCU_NB": dict(sumber="ilostat", berkas_bukti="ilostat/2026-10-20/data/DF_SDG_0851_SEX_OCU_NB.csv",
        kode_sdg="8.5.1", bukti_sdg=ISI, satuan="rupiah_per_jam",
        alasan_satuan="UNIT_MEASURE=LC (mata uang lokal), NOTE_INDICATOR 'IDR: Indonesian rupiah', judul dataflow berupa hourly earnings",
        kode_sdg_awal="8.5.1", satuan_awal="-", dilog={}),
    "SDG_0831_SEX_ECO_RT": dict(sumber="ilostat", berkas_bukti="ilostat/2026-10-20/data/DF_SDG_0831_SEX_ECO_RT.csv",
        kode_sdg="8.3.1", bukti_sdg=ISI, satuan="persen",
        alasan_satuan="UNIT_MEASURE=PT (persen), UNIT_MEASURE_TYPE=RT (rate); nilai 0-100",
        kode_sdg_awal="8.3.1", satuan_awal="-", dilog={}),
}
```

Arti isiannya: `satuan`/`kode_sdg` = yang **ditetapkan**; `bukti_sdg` dibiarkan `ISI` dan **diisi otomatis** dari metadata berkas mentah (JSON BPS atau dataflow ILOSTAT), manual hanya bila metadata mentah tidak memuat kode SDG; `*_awal` = nilai di `KASUS.md` (`"-"` = katalog awal tidak mencantumkan nilai itu); `dilog` = koreksi yang sudah tercatat (mis. `{"satuan": "K-002"}`) dan tidak dibuat ulang.

Fungsi-fungsi pendukung:

- `_judul_unit_bps(berkas, seri)` — mencari `var[]` yang `val`-nya sama dengan nomor seri, mengembalikan `(label, unit)`; bila tidak ketemu: `"(var tidak ditemukan di JSON)"`.
- `_judul_unit_ilo(berkas, seri)` — judul dari `dataflow.json`, dan unit dari kolom `UNIT_MEASURE`, `UNIT_MEASURE_TYPE`, `UNIT_MULT`.
- `_kode_sdg_sumber(k, seri)` — mencari pola indikator SDG (`POLA_SDG`) di metadata mentah: JSON BPS (tanpa `datacontent`) atau `dataflow.json` + DSD ILOSTAT; mengembalikan himpunan kode dan kutipan bukti.
- `_draf_log(koreksi)` — membentuk baris draf log. Untuk `awal == "-"` keputusannya "Satuan … ditetapkan untuk seri (katalog awal tidak mencantumkan satuan)", alternatif ditolak "Membiarkan satuan seri tidak tercatat"; untuk lainnya "Koreksi katalog: …".
- `main()` — memeriksa: himpunan seri Silver sama dengan `KATALOG`; kode SDG di metadata sumber sama dengan `kode_sdg`; tidak ada `ISI` tersisa; **satu satuan per seri** di Silver sama dengan katalog; `jenis_periode == {"tahun"}`; nilai di dalam `BATAS_WAJAR`. Menulis `docs/katalog_seri.csv` (kolom `seri_kode, sumber, judul_sumber, kode_sdg, bukti_sdg, satuan_sumber, satuan, alasan_satuan, berkas_bukti, n_baris, nilai_min, nilai_median, nilai_maks`) dan mencetak draf log.

**Saya:**
Dua hal yang saya pertanyakan. Pertama, kalau metadata mentah BPS ternyata tidak memuat kode SDG sama sekali, `bukti_sdg` otomatis tidak terisi dan pemeriksa menolak. Apa yang sah sebagai jalan keluarnya? Kedua, batas `rupiah_per_jam` 1.000 sampai 200.000 itu sangat lebar. Apakah itu memang bisa menangkap salah satuan?

**Claude:**
1. Bila metadata mentah tidak memuat kode SDG, isi `bukti_sdg` secara manual hanya dalam kasus itu, misalnya `"KASUS.md, tabel Seri utama (katalog awal; metadata JSON tidak memuat kode SDG)"`, dan tulis keterbatasannya di log. Artinya kodenya tetap tercatat sumbernya, tetapi sumbernya adalah katalog awal, bukan sumber primer, dan itu dinyatakan jujur.
2. Batas itu memang sengaja lebar: ia hanya menangkap kesalahan satuan atau skala (misalnya nilai dalam ribuan rupiah per bulan atau proporsi 0–1 alih-alih persen), bukan outlier biasa. Besaran upah yang diamati (8.525 sampai 42.354) dan informal (29,57 sampai 95,76) jauh di dalam batas, sehingga uji ini dikerjakan oleh tiga hal sekaligus: unit di metadata, judul tabel, dan besaran angka.

**Saya:**
Cukup. Dan nomor log: karena `K-014` penutup Sprint 1, `KODE_LOG_MULAI_KATALOG = 15` sudah benar, jadi tidak saya ubah.

> **Dasar sumber:** Katalog §4 (kode `katalog.py`, tabel "yang mungkin perlu Anda ubah").
> **Status bukti:** Kode dan penjelasan [TERBUKTI]; pertanyaan saya [REKONSTRUKSI]. Keberadaan `katalog.py` sebagai berkas yang kemudian dirujuk [TERBUKTI] (Sprint 2 §6: `BATAS_WAJAR` "sama dengan `katalog.py`").

---

#### 2B.4 Menjalankan pemeriksa dan membaca pesan galat

**Saya:**
Jalankan `python -m src.silver.katalog`. Apa hasil yang saya harapkan, dan bagaimana membaca tiap kemungkinan pesan gagal?

**Claude:**
```powershell
python -m src.silver.katalog
```

Hasil yang diharapkan: tabel 4 seri, `Ditulis: docs/katalog_seri.csv`, draf baris log, dan `LOLOS katalog seri konsisten dengan Silver`.

| Pesan | Artinya | Tindakan |
| :-- | :-- | :-- |
| `metadata sumber menyebut kode SDG [...] bukan '...'` | **Kode SDG di katalog awal salah** menurut sumber primer | Ubah `kode_sdg` ke yang disebut sumber (biarkan `kode_sdg_awal` apa adanya). Ini otomatis menjadi koreksi di draf log |
| `masih ada isian 'ISI' pada ['bukti_sdg']` | Metadata mentah tidak memuat kode SDG | Isi `bukti_sdg` manual seperti di tabel atas |
| `satuan di Silver [...] != katalog '...'` | Satuan yang Anda tetapkan beda dengan yang dipakai Silver | Ubah `SATUAN_BAKU` (BPS, `src/silver/__init__.py`) atau `SERI_ILO[...]["satuan"]` (ILOSTAT, `src/silver/ilostat.py`), lalu ulangi Langkah 0 |
| `ada nilai di luar (a, b) untuk satuan ...` | Satuan tidak cocok dengan besaran angka | Tinjau ulang satuan; ini uji "tidak cocok dengan besaran angkanya" |
| `jenis_periode [...]` | Ada periode non-tahunan di Silver | Jangan diratakan; tentukan aturan periodenya dulu dan catat di log |

**Saya:**
Bagian "Langkah 0" di baris ketiga merujuk ke perintah regenerasi Silver. Supaya jelas, perintahnya?

**Claude:**
Langkah 0 pada panduan ini adalah memastikan Silver terbaru ada:

```powershell
python -c "from src import ekstraksi, silver; silver.jalankan(ekstraksi.jalankan())"
```

Urutan lengkap panduan ini:

| # | Langkah | Perintah / berkas |
| :-: | :-- | :-- |
| 0 | Pastikan Silver terbaru ada | `python -c "from src import ekstraksi, silver; silver.jalankan(ekstraksi.jalankan())"` |
| 1 | Kumpulkan bukti dari berkas mentah | simpan `cek_katalog.py`, lalu `python cek_katalog.py` |
| 2 | Pasang pencatat katalog | simpan `src/silver/katalog.py` (sudah terisi dari `KASUS.md`) |
| 3 | Jalankan pemeriksa | `python -m src.silver.katalog` |
| 4 | Tempel draf log, commit | `log-keputusan.csv`, `docs/katalog_seri.csv` |

> **Dasar sumber:** Katalog §2 (ringkasan langkah), §5 (tabel pesan).
> **Status bukti:** [TERBUKTI] sebagai instruksi; hasil eksekusi pemeriksa tidak ada di sumber.

---

#### 2B.5 Log keputusan, dokumentasi, dan commit untuk katalog

**Saya:**
Aturan pencatatan log untuk katalog ini bagaimana? Saya tidak mau menggandakan K-002 dan tidak mau ada koreksi yang tidak tercatat.

**Claude:**
Pemeriksa mencetak draf baris untuk setiap nilai yang berbeda dari katalog awal:

- Untuk kedua seri ILOSTAT: satuan **ditetapkan** (katalog awal tidak mencantumkan satuan). Ini keputusan yang layak dicatat.
- Untuk `var2153`: koreksi satuan `tidak_ada → persen` **tidak dibuat ulang** karena sudah di K-002. Buka log Anda dan pastikan K-002 memang menyebut satuan tersebut beserta alasannya.
- Bila `katalog.py` menemukan kode SDG yang berbeda dari katalog awal, draf koreksinya ikut muncul.

Tempel draf di akhir log setelah memeriksa isinya. Pastikan nomor K- tidak bentrok.

**Saya:**
Konkretnya: dua baris draf ILOSTAT mulai dari `K-015` (satuan `rupiah_per_jam` untuk 0851 dan `persen` untuk 0831), dengan bukti `UNIT_MEASURE`/`NOTE_INDICATOR` yang tadi saya simpan dari `cek_ilo.py`. K-002 saya buka dulu untuk memastikan ia menyebut `persen`, alasannya, dan statusnya sebagai koreksi atas `tidak_ada`.

**Claude:**
Itu benar. Lalu dokumentasi: salin satuan dan kode SDG final dari `docs/katalog_seri.csv` ke `docs/data-dictionary.md`; catat pemakaian AI di `AI_LOG.md`, termasuk apa yang Anda verifikasi sendiri (membaca `unit`/judul di berkas mentah, mencocokkan besaran).

Commit:

```powershell
git status
git add src/silver/katalog.py docs/katalog_seri.csv log-keputusan.csv docs/data-dictionary.md AI_LOG.md
# hanya bila Silver diubah karena koreksi satuan:
git add src/silver/__init__.py src/silver/ilostat.py
git commit -m "Tahap 4: verifikasi katalog seri, satuan dan kode SDG bersumber, keputusan tercatat di log"
git push
```

**Jangan di-commit:** `cek_katalog.py` dan `bukti_katalog.txt`. Tugas ini tidak menyebut `metrics.json`.

**Saya:**
Jelas: tidak ada `metrics.json` untuk tugas ini, dan kedua berkas bukti sementara tetap di luar `git add`. Berkas `src/silver/__init__.py` dan `ilostat.py` hanya saya tambahkan kalau pemeriksa memaksa koreksi satuan.

> **Dasar sumber:** Katalog §6 (log, dokumentasi, commit).
> **Status bukti:** Instruksi [TERBUKTI]. Bahwa penomoran draf dimulai `K-015` [TERBUKTI] dari `KODE_LOG_MULAI_KATALOG = 15`. Dua baris draf ILOSTAT adalah turunan logis aturan di atas; **isi akhir `log-keputusan.csv`, termasuk apakah ada `K-017`, tidak ada di sumber**: sumber hanya menyatakan K-018..K-020 ada sebelum Sprint 2.

---

#### 2B.6 Pemecahan masalah dan checklist katalog

**Saya:**
Kalau ada galat di tengah jalan, apa yang harus saya cek?

**Claude:**
*(Rencana kontingensi.)*

| Gejala | Penyebab umum | Perbaikan |
| :-- | :-- | :-- |
| `FileNotFoundError` saat `cek_katalog.py` | Jalur atau tanggal unduhan berbeda | Sesuaikan konstanta `BPS`, `ILO`, `DSD`, `DATAFLOW` di awal skrip |
| `var : ` kosong untuk seri BPS | JSON tidak memuat daftar `var` | Pakai judul di CSV/`KASUS.md` dan besaran angka sebagai dasar; catat keterbatasannya di log |
| `judul_sumber` = `(var tidak ditemukan di JSON)` | `var[].val` tidak sama dengan nomor seri | Lihat baris `var :` di keluaran Langkah 1 |
| `ModuleNotFoundError: src.silver.katalog` | Dijalankan bukan dari akar repo | `cd` ke akar repo, lalu `python -m src.silver.katalog` |
| `silver.parquet belum ada` | Langkah 0 belum dijalankan | Jalankan perintah Langkah 0 |

Checklist akhir:

- [ ] `cek_katalog.py` dijalankan; label/unit BPS dan judul dataflow ILOSTAT sudah dibaca
- [ ] `python -m src.silver.katalog` → **LOLOS**; `docs/katalog_seri.csv` tertulis
- [ ] Setiap seri: satu satuan, satu kode SDG, sumber bukti tercatat
- [ ] `var2153`: `tidak_ada` sudah diganti `persen`; K-002 diperiksa
- [ ] Draf log (satuan ILOSTAT ditetapkan, dan koreksi lain bila ada) ditempel di `log-keputusan.csv`
- [ ] Tidak ada periode semesteran/bulanan yang diratakan
- [ ] `docs/data-dictionary.md` dan `AI_LOG.md` diperbarui; `cek_katalog.py` dan `bukti_katalog.txt` **tidak** di-commit

**Saya:**
Butir yang paling saya jaga adalah yang kelima dan ketujuh, karena mudah terlewat: log harus benar-benar ditempel setelah diperiksa, dan dua berkas sementara tidak boleh ikut commit.

> **Dasar sumber:** Katalog §7 (pemecahan masalah), §8 (checklist).
> **Status bukti:** [RENCANA]/instruksi; penyelesaian butir-butir checklist tidak terdokumentasi di sumber, kecuali bahwa `katalog.py` ada dan dirujuk Sprint 2.

---

## 3. Sprint 2

**Tugas Sprint 2 (sebagaimana diterima):** bentuk panel provinsi × periode × indikator dari Silver untuk seri utama `var1172` dan `var2153` dengan aturan sel dari tugas pembersihan (K-018 s.d. K-020). Satuan diseragamkan per indikator dan tidak dicampur dalam satu kolom nilai. Versi asli selalu disimpan; upah riil dan logaritma menjadi kolom tambahan. Simpan ke `data/gold/` (Parquet) lewat `src/gold/`.

**Selesai bila:** (1) `python pipeline.py` menulis panel Gold tanpa langkah tangan, (2) kunci panel `(provinsi, periode, indikator)` tidak kembar, (3) setiap sel Gold dapat ditelusuri ke baris Silver asalnya, (4) `results/124450102/metrics.json` diperbarui dengan `seri_panel` dan `baris_gold` **beserta metrik Sprint 1**, lalu di-commit dan dikirim dari Papan Tim.

---

### 3.1 Menyerahkan kode Gold yang ada dan meminta diagnosis

**Saya:**
Sprint 2: panel Gold. Sebelum menulis apa pun, saya mau kamu membedah kondisi `src/gold/` yang sekarang. Saya lampirkan `src/gold/__init__.py`, `aturan_gold.py` (hasil tugas pembersihan Bunga, implementasi K-018 sampai K-020), `tabel_nasional.py` (Tahap 6 milik Yulia), `src/validasi/__init__.py`, `pipeline.py`, dan ringkasan Silver saya: 2.265 baris, BPS 681 CSV + 681 JSON, ILOSTAT 903. Satu hal mengganggu: `python pipeline.py` jalan, tapi `panel_provinsi_sdg8.parquet` tidak pernah terbentuk di `data/gold/`, yang ada hanya `panel.parquet` sisa kode lama.

**Claude:**
Itu gejala yang konsisten dengan isi `src/gold/__init__.py` Anda. Hasil pembedahannya:

| Komponen | Kondisi | Konsekuensi |
| :-- | :-- | :-- |
| `src/gold/__init__.py` | Ada **dua** fungsi `jalankan`; yang kedua menimpa yang pertama. Hasilnya `jalankan` hanya membangun tabel nasional, argumen `silver` diabaikan, dan panel tidak pernah ditulis. | **Ganti isi** (Langkah 3) |
| `src/gold/aturan_gold.py` | Tiga fungsi aturan (`pilih_rincian_panel`, `pilih_periode_panel`, `pilih_snapshot_panel`) adalah implementasi K-018 s.d. K-020. | **Dipakai ulang**, tidak diubah |
| `aturan_gold.bangun_gold_dari_silver` dan `simpan_log_keputusan` | `simpan_log_keputusan` **menghapus semua baris `tahap == gold` di `log-keputusan.csv`** lalu menulis ulang tanpa `id`, `tanggal`, `nim`. Memanggilnya akan merusak K-018 s.d. K-020. | **Jangan dipanggil** |
| `aturan_gold.tambah_kolom_turunan_upah` | Mengisi `upah_riil` dengan nilai nominal (tanpa deflator). Menyesatkan. | **Jangan dipakai**; diganti `deflator.py` |
| `src/gold/tabel_nasional.py` | Tabel nasional (Tahap 6). Membaca `data/silver/silver.parquet`. | Tidak diubah; tetap dipanggil dari `jalankan` |
| `data/gold/panel.parquet` | Sisa keluaran kode lama. | Tidak ditulis lagi; hapus (Langkah 5) |
| `src/validasi/__init__.py` | Menerima `gold` berupa kamus (`list(gold.keys())`). | `jalankan` Gold tetap mengembalikan kamus |
| `pipeline.py`, `src/silver/*`, `src/common/*` | Tidak perlu diubah. | Tidak disentuh |
| Silver | 2.265 baris: BPS 681 CSV + 681 JSON, ILOSTAT 903. **Urut tetap** menurut kunci. | Indeks baris Silver dapat dipakai sebagai `silver_row_id` yang stabil |

Intinya: tambahkan modul panel dan deflator, ganti isi `src/gold/__init__.py`, tambahkan pemeriksa mandiri, lalu buktikan lewat `metrics.json`.

**Saya:**
Dua temuan itu penting dan saya tidak mau kejadian merusak log terulang. `simpan_log_keputusan` yang menghapus baris `gold` di log itu berbahaya karena K-018 sampai K-020 hasil kerja Bunga ada di sana. Aturannya jadi tegas: log hanya berubah lewat draf yang saya periksa dan tempel sendiri, tidak ada fungsi yang menulis log otomatis. Soal `tambah_kolom_turunan_upah`, setuju ditolak: upah riil yang berisi angka nominal itu salah secara substansi dan bertentangan dengan K-009. Tapi `tabel_nasional.py` jangan sampai ikut hilang waktu `__init__.py` diganti: itu Tahap 6 milik Yulia.

**Claude:**
Keduanya sudah tercakup: `jalankan` yang baru tetap memanggil `bangun_tabel_nasional_gold()`, tidak lagi memanggil `bangun_gold_dari_silver`/`simpan_log_keputusan`, dan hanya **mencetak** draf log. Berkas yang dibuat/diubah:

| Berkas | Aksi | Commit? |
| :-- | :-- | :-: |
| `src/gold/deflator.py` | **Baru**, IHK → upah riil | Ya |
| `src/gold/panel.py` | **Baru**, pembangun panel | Ya |
| `src/gold/__init__.py` | **Ganti isi** | Ya |
| `src/gold/cek.py` | **Baru**, pemeriksaan mandiri | Ya |
| `data/ref/ihk_tahunan.csv` | **Baru** (masukan IHK, lihat Langkah 0) | Ya |
| `log-keputusan.csv` | Tambah 4 baris (K-021 s.d. K-024) | Ya |
| `docs/data-dictionary.md`, `AI_LOG.md`, `sprint/sprint-2/124450102.md` | Perbarui | Ya |
| `results/124450102/metrics.json` | Dibuat ulang oleh perintah resmi | Ya |
| `cek_silver.py` | Skrip inspeksi sekali pakai | **Tidak** |

> **Dasar sumber:** Sprint 2 §1 (tabel kondisi dan tabel berkas).
> **Status bukti:** Tabel Claude [TERBUKTI] verbatim. Gejala "panel tidak terbentuk" di kalimat saya [REKONSTRUKSI] yang konsisten dengan temuan dua `jalankan`. Isi `cek_silver.py` tidak ada di sumber; hanya statusnya (skrip sekali pakai, tidak di-commit) yang tercatat.

---

### 3.2 Merancang aturan sel dan mempertanyakan Langkah 0 (CSV kanonik lebih dulu)

**Saya:**
Sebelum kode: aturan sel dari tugas pembersihan harus dipakai apa adanya, tapi saya mau lihat efek tiap aturan pada Silver saya, angka demi angka, supaya setiap pengurangan baris bisa saya pertanggungjawabkan.

**Claude:**
Panel memakai tiga fungsi di `aturan_gold.py` apa adanya, dengan **satu langkah tambahan di depannya**:

| Urutan | Aturan | Sumber | Efek pada Silver Anda (perkiraan) |
| :-: | :-- | :-- | :-- |
| 0 | Hanya berkas CSV (kanonik) | K-005, K-010 (langkah baru, dicatat sebagai K-021) | 2.265 → 1.584 (681 baris JSON dilepas) |
| 1 | Rincian `total` | K-018 | 1.584 → 681 (903 baris ILOSTAT tidak terpilih) |
| 2 | Utamakan `jenis_periode = tahun` | K-019 | 681 → 681 |
| 3 | Satu baris per `wilayah_kode × periode × seri_kode`; `outlier_ekstrem` dan `status_obs` dipertahankan | K-020 | 681 → 681 |
| 4 | Keluarkan baris nasional `9999` | K-006 | 681 → 662 (19 baris nasional) |
| 5 | Tambahkan 16 sel kosong Papua 2022–2023 sebagai baris tanpa nilai | K-008 | 662 → **678** |

**Saya:**
Langkah 0 ini yang saya pertanyakan. Itu bukan bagian aturan K-018 sampai K-020. Kenapa ditambahkan sendiri di depan? Bukankah `pilih_periode_panel` sudah memilih satu baris per sel, jadi CSV vs JSON sudah teratasi di situ?

**Claude:**
CSV dan JSON BPS memuat kunci yang sama. Pada kode saat ini, pemilihan di antara keduanya terjadi di `pilih_periode_panel` lewat pengurutan yang hanya berdasar prioritas periode, tanpa jaminan urutan stabil untuk baris yang seri. Nilainya identik (0 beda, K-005), tetapi `silver_row_id` dan `silver_berkas_raw` bisa berpindah ke JSON antar-eksekusi. Dengan CSV dipilih eksplisit lebih dulu, pilihan itu deterministik. Efek sampingnya: pada cetakan, K-019 dan K-020 akan menunjukkan `tidak terpilih 0`, karena duplikat sudah hilang di langkah 0. Itu wajar. (Opsional: minta Bunga menambahkan `kind="stable"` pada `sort_values` di `pilih_periode_panel`.)

**Saya:**
Itu argumen yang cukup, dan relevan langsung dengan syarat saya: setiap sel Gold harus tertelusur ke satu baris Silver yang sama setiap kali pipeline dijalankan. Ada dua konsekuensi yang saya tetapkan. Satu, langkah 0 harus tercatat sebagai keputusan sendiri di log (`K-021`), bukan menumpang di K-018 sampai K-020. Dua, `aturan_gold.py` itu milik Bunga, jadi saya tidak mengedit isinya. Saran `kind="stable"` saya sampaikan ke Bunga sebagai permintaan opsional. Dan karena itu, di cetakan nanti `tidak terpilih 0` pada K-019 dan K-020 sudah saya antisipasi, bukan anomali.

**Claude:**
Benar. Itu sebabnya draf log nanti memuat baris pertama untuk `sumber_kanonik_csv`, dengan kolom `baris_sebelum`, `baris_sesudah`, dan `jumlah_baris_tidak_terpilih` terisi 2.265 → 1.584 dan 681.

> **Dasar sumber:** Sprint 2 §2.1 (tabel aturan sel dan penjelasan "Mengapa langkah 0 diperlukan").
> **Status bukti:** Tabel dan penjelasan Claude [TERBUKTI]; sikap saya [REKONSTRUKSI]. Bahwa K-018..K-020 ada sebelum Sprint 2 [TERBUKTI]; apakah Bunga menerima saran `kind="stable"` tidak terdokumentasi.

---

### 3.3 Memutuskan bentuk panel: panjang sebagai sumber kebenaran, lebar sebagai turunan

**Saya:**
Bentuk panelnya. Tiga syarat dari kriteria selesai: kunci `(provinsi, periode, indikator)` tidak kembar, setiap sel traceable ke baris Silver asalnya, dan satuan tidak dicampur dalam satu kolom nilai. Dokumen konteks menyebut format lebar untuk Gold, tapi format lebar menyulitkan keterlacakan karena satu baris memuat dua seri sekaligus. Saran saya: panjang sebagai sumber kebenaran, lebar hanya turunan untuk analisis dan SQL Yulia. Pendapatmu?

**Claude:**
Setuju, dan bentuknya begini. Format **panjang**: satu baris = satu sel `(provinsi, tahun, seri)`, supaya setiap baris menunjuk tepat satu baris Silver. Agar satuan tidak tercampur, tiap besaran punya **kolom sendiri**, bukan satu kolom `nilai`.

| Kolom | Tipe | Satuan | Isi |
| :-- | :-- | :-- | :-- |
| `wilayah_kode`, `nama_wilayah` | int, str | — | 38 provinsi (kode BPS × 100) |
| `periode`, `tahun` | str, int | — | `"2023"` dan `2023` |
| `seri_kode`, `indikator` | str | — | `var1172` / `upah_per_jam`; `var2153` / `proporsi_informal` |
| `satuan` | str | — | satuan indikator baris itu (`rupiah_per_jam` atau `persen`) |
| `upah_nominal_rp_jam` | float | rupiah per jam | nilai asli Silver; hanya terisi pada `var1172` |
| `informal_persen` | float | persen | nilai asli Silver; hanya terisi pada `var2153` |
| `upah_riil_rp_jam` | float | rupiah per jam, harga konstan tahun dasar | `nominal × 100 / ihk_dasar100`; hanya `var1172` |
| `log_upah_nominal`, `log_upah_riil` | float | ln(rupiah) | transformasi, hanya `var1172` |
| `ihk_dasar100`, `ihk_cakupan`, `ihk_sumber` | float, str, str | indeks | IHK terpakai (tahun dasar = 100), `provinsi` atau `nasional`, sumbernya |
| `status_sel` | str | — | `terisi` atau `belum_disurvei` |
| `outlier_ekstrem`, `status_obs` | bool, str | — | dibawa dari Silver (K-020) |
| `silver_row_id`, `silver_berkas_raw`, `silver_sha256_raw` | Int64, str, str | — | **keterlacakan** ke baris Silver (kosong pada sel `belum_disurvei`) |

Kunci panel: `(wilayah_kode, periode, seri_kode)`. Karena `indikator` berpasangan satu-satu dengan `seri_kode`, `(wilayah_kode, periode, indikator)` juga tidak kembar, dan keduanya diperiksa.

Selain itu ditulis **panel lebar** (`panel_provinsi_sdg8_lebar.parquet`, satu baris = provinsi × tahun) untuk analisis dan SQL Tahap 5. Itu turunan; sumber kebenaran tetap panel panjang. Beri tahu Yulia nama kolom ini bila ia memuatnya ke SQLite.

Keluaran:

| Berkas | Isi |
| :-- | :-- |
| `data/gold/panel_provinsi_sdg8.parquet` | Panel panjang, 678 baris (perkiraan) |
| `data/gold/panel_provinsi_sdg8_lebar.parquet` | Turunan lebar, 390 baris (provinsi × tahun upah) |
| `data/gold/tabel_nasional_gold.*` | Tetap dibuat `tabel_nasional.py` |

**Saya:**
Saya cek angkanya secara independen terhadap profil Tahap 2 supaya tidak hanya percaya perkiraan. Upah: 34 provinsi × 11 tahun (2015–2025) = 374, ditambah empat provinsi pemekaran pada 2024 dan 2025 = 8, jadi 382 sel terisi. Informal: 34 × 8 tahun (2018–2025) = 272, ditambah 8 = 280. Totalnya 382 + 280 = 662, persis angka `kelengkapan_panel.csv`. Lalu 16 sel kosong (8 per seri: empat provinsi × 2022 dan 2023) menghasilkan 678 baris. Panel lebar 390 = 382 terisi + 8 sel upah kosong. Semua cocok dengan 19 baris nasional yang dikeluarkan (11 upah + 8 informal) dari 681.

**Claude:**
Hitungannya konsisten, termasuk 681 − 19 = 662. Itu juga alasan panel lebar berukuran 390: grid upah memuat sel kosong Papua 2022–2023 sebagai baris, sama seperti panel panjang.

> **Dasar sumber:** Sprint 2 §2.2–2.3 (kolom, kunci, keluaran); hitungan saya diturunkan dari cakupan seri (konteks §1.3), kelengkapan grid (konteks §6.2), 16 sel kosong (8 per seri; konteks §6.2), dan "sel terisi 382 + 280 = 662" (Sprint 2 §9).
> **Status bukti:** Tabel Claude [TERBUKTI]; verifikasi aritmetika saya adalah turunan dari angka sumber ([TERBUKTI] sebagai aritmetika, [REKONSTRUKSI] sebagai ucapan). Angka 678 dan 390 masih **perkiraan** panduan, bukan hasil eksekusi.

---

### 3.4 Mengonfirmasi delapan asumsi

**Claude:**
Materi yang saya terima tidak mendefinisikan beberapa hal. Kode memakai asumsi berikut. **Cocokkan dengan teks tugas/dosen**:

1. **`seri_panel`** = jumlah `seri_kode` unik di panel → **2**.
2. **`baris_gold`** = jumlah baris panel panjang termasuk 16 sel `belum_disurvei` → **678** (662 terisi + 16 kosong). Bila dosen menghitung hanya sel terisi, angkanya 662; ubah `stat["baris_gold"]` di `panel.py` (satu baris).
3. **Sel kosong tetap menjadi baris** (nilai kosong, `status_sel = belum_disurvei`), tidak diimputasi (K-008). Ini juga membuat panel seimbang untuk 38 provinsi pada tahun yang diharapkan.
4. **Cakupan:** 38 provinsi saja. Baris nasional `9999` dan ILOSTAT tidak masuk panel (K-006; rekonsiliasi nasional adalah Tahap 6 dan sudah ditangani `tabel_nasional.py`). Rincian jabatan ILO tetap di Silver.
5. **Satuan:** hanya `rupiah_per_jam` dan `persen`. Tidak ada seri yang memakai "per 1.000" atau "orang".
6. **Deflator IHK:** tidak ada IHK di `data/raw/`, jadi masukannya `data/ref/ihk_tahunan.csv` (Langkah 0). Tahun dasar default **2022** (`TAHUN_DASAR` di `deflator.py`). Provinsi tanpa IHK sendiri memakai IHK nasional dan ditandai.
7. **Nomor log** berikutnya: **K-021** (log Anda berakhir di K-020). Ubah `KODE_LOG_MULAI_GOLD` bila berbeda.
8. **Transformasi:** hanya logaritma natural (`log_upah_*`). Normalisasi (z-score, min–max) tidak ditambahkan karena catatan panel tidak memintanya. Bila analisis nanti membutuhkannya, tambahkan sebagai kolom baru; jangan menimpa kolom asli.

**Saya:**
Tanggapan saya per nomor.

1. `seri_panel = 2`: setuju.
2. `baris_gold = 678`: saya ikuti, karena K-008 menyatakan sel kosong tetap ada dan tidak diimputasi; membuang 16 sel itu justru menghilangkan jejak bahwa sel tersebut ada tetapi belum disurvei. Tapi definisinya (678 vs 662) harus dicocokkan dengan teks tugas atau dosen; angka yang masuk `metrics.json` tetap dari cetakan.
3. Sel kosong sebagai baris: setuju, dan saya tambahkan syarat uji: sel-sel itu harus sama persis dengan `reports/sel_kosong_grid.csv` milik Bunga.
4. Cakupan 38 provinsi: setuju. ILOSTAT dan `9999` tidak masuk panel; rekonsiliasi nasional bukan wilayah kerja saya di sprint ini.
5. Satuan: setuju. Dua satuan saja.
6. Deflator: tahun dasar 2022 saya terima sebagai default, tetapi saya memandangnya sebagai konstanta yang bisa diubah (`TAHUN_DASAR`), bukan keputusan analitik final. IHK-nya sendiri belum ada, saya bahas di langkah berikutnya.
7. Nomor log: log saya memang berakhir di K-020, jadi mulai K-021 benar.
8. Transformasi: hanya `ln`. Normalisasi tidak diminta; kalau perlu, kolom baru, bukan menimpa.

**Claude:**
Catatan jujur tentang pengujian: kode diuji dengan data sintetis berstruktur sama dengan Silver Anda (38 provinsi, CSV + JSON, `9999`, ILOSTAT, celah Papua), memakai `aturan_gold.py` dan `wilayah.py` asli: panel 678 baris, 662 terisi, 16 kosong, pemeriksa lolos, dan terbukti menolak panel yang sengaja dirusak. Yang **belum** teruji: berkas Silver dan IHK asli Anda, serta penulisan Parquet dengan `pyarrow` di mesin Anda (di sini diganti pickle). Karena itu angka pada cetakan Anda adalah patokan, bukan angka di panduan ini.

**Saya:**
Dipahami. Angka di panduan ini patokan; yang saya salin ke `metrics.json` dan yang saya pertanggungjawabkan adalah angka dari cetakan di mesin saya.

> **Dasar sumber:** Sprint 2 §3 (delapan asumsi dan catatan jujur pengujian).
> **Status bukti:** Asumsi dan catatan Claude [TERBUKTI] verbatim; tanggapan saya [REKONSTRUKSI]. Hasil pencocokan definisi `baris_gold` dengan dosen tidak terdokumentasi.

---

### 3.5 Langkah 0 — Masukan IHK untuk upah riil

**Saya:**
Sekarang upah riil. K-009 mengharuskan indeks harga dengan sumber tercatat, dan tidak ada IHK di `data/raw/`, jadi masukannya harus saya ambil sendiri dari tabel resmi BPS dan disimpan sebagai referensi terpisah, bukan dicampur ke Bronze yang immutable. Rancang format berkasnya: kolom apa saja, apa yang wajib, bagaimana pipeline berperilaku kalau saya belum selesai mengisinya, dan bagaimana indeks dengan basis berbeda diseragamkan.

**Claude:**
Rancangannya begitu, dengan satu penegasan: angka IHK harus Anda ambil dari tabel resmi BPS; saya tidak mengisinya dari ingatan. Catatan panel mewajibkan upah riil di Gold dan K-009 mewajibkan indeks harga yang **sumbernya tercatat**, sehingga angkanya tidak boleh diperkirakan atau dikarang. Buat `data/ref/ihk_tahunan.csv` (folder `data/ref/` belum ada, buat dulu) dengan kolom:

```csv
wilayah_kode,tahun,ihk,sumber
9999,2015,<angka dari tabel BPS>,<judul tabel BPS dan tanggal akses>
9999,2016,<angka dari tabel BPS>,<judul tabel BPS dan tanggal akses>
```

| Kolom | Aturan |
| :-- | :-- |
| `wilayah_kode` | `9999` untuk IHK nasional; kode provinsi (kode BPS × 100) bila Anda punya IHK per provinsi |
| `tahun` | empat digit, 2015–2025 |
| `ihk` | angka indeks apa adanya dari sumber (basisnya bebas; kode me-rebase ke tahun dasar = 100) |
| `sumber` | judul tabel dan tanggal akses, **wajib terisi** |

Hal yang perlu dijaga:

- Isi **angka dari sumber resmi** (tabel IHK/inflasi tahunan BPS). Jangan memperkirakan atau mengarang nilai.
- BPS pernah mengganti tahun dasar IHK. Bila sumber Anda menyajikan deretan terpisah per tahun dasar, pastikan 2015–2025 berasal dari deretan yang **sudah disambung**, dan tulis itu di kolom `sumber`.
- Minimal harus ada baris `9999` untuk setiap tahun dan tahun dasar (2022). Baris provinsi bersifat tambahan.
- Berkas ini di-commit, dan `sha256`-nya dicetak ke draf log K-024.
- **Bila IHK belum ada**, lewati langkah ini. Pipeline tetap berjalan, `upah_riil_rp_jam` dibiarkan kosong, ada peringatan di layar, dan draf log menyatakan upah riil belum dihitung. Isi IHK nanti lalu jalankan ulang; tidak ada kode yang perlu diubah.

**Saya:**
Masuk akal, dan saya tidak akan mengisi angka dari sumber lain selain tabel resmi BPS. Yang saya catat dari penjelasanmu: pertama, kolom `sumber` wajib berisi judul tabel dan tanggal akses; kedua, risiko penyambungan tahun dasar IHK untuk rentang 2015–2025, jadi kalau tabelnya terpisah per tahun dasar, itu harus tertulis di `sumber`; ketiga, ada jalur aman: kalau IHK belum siap, pipeline tetap jalan dengan upah riil kosong dan peringatan, tidak diganti nilai nominal.

**Claude:**
Tepat. Dengan jalur itu, K-024 akan menyatakan upah riil belum dihitung; setelah IHK masuk, jalankan ulang dan ganti barisnya.

> **Dasar sumber:** Sprint 2 §4 (Langkah 0 IHK).
> **Status bukti:** Instruksi [TERBUKTI] verbatim; penegasan Claude agar angka tidak dikarang mencerminkan aturan "jangan memperkirakan atau mengarang nilai" ([REKONSTRUKSI] sebagai dialog). **Tidak ada bukti di sumber** bahwa `data/ref/ihk_tahunan.csv` sudah diisi atau dari tabel BPS mana; status IHK harus dianggap belum terbukti.

---

### 3.6 Membangun `src/gold/deflator.py` (IHK → upah riil)

**Saya:**
Tulis `deflator.py`. Persyaratan saya: nilai nominal tidak boleh berubah; setiap wilayah di-rebase sendiri supaya IHK tahun dasar = 100; provinsi tanpa deretan IHK sendiri memakai IHK nasional dan harus ditandai; tanpa berkas IHK, upah riil dibiarkan kosong, tidak diisi angka nominal; dan pembacaan berkasnya harus menolak data yang cacat.

**Claude:**
```python
JALUR_IHK = Path("data/ref/ihk_tahunan.csv")
TAHUN_DASAR = 2022  # harga konstan 2022; ubah bila deretan IHK Anda memakai tahun lain
KOLOM_IHK = ["wilayah_kode", "tahun", "ihk", "sumber"]
KOLOM_HASIL = ["ihk_dasar100", "ihk_cakupan", "ihk_sumber"]


def muat_ihk(jalur: Path = JALUR_IHK) -> pd.DataFrame | None:
    """Baca dan periksa berkas IHK. None bila berkas tidak ada."""
    jalur = Path(jalur)
    if not jalur.exists():
        return None
    d = pd.read_csv(jalur)
    kurang = [k for k in KOLOM_IHK if k not in d.columns]
    if kurang:
        raise ValueError(f"{jalur}: kolom {kurang} tidak ada. Kolom wajib: {KOLOM_IHK}")
    d = d[KOLOM_IHK].copy()
    d["wilayah_kode"] = d["wilayah_kode"].astype(int)
    d["tahun"] = d["tahun"].astype(int)
    d["ihk"] = pd.to_numeric(d["ihk"], errors="raise")
    if (d["ihk"] <= 0).any():
        raise ValueError(f"{jalur}: ada nilai ihk <= 0")
    if d.duplicated(["wilayah_kode", "tahun"]).any():
        raise ValueError(f"{jalur}: ada pasangan (wilayah_kode, tahun) kembar")
    return d


def _rebase(ihk: pd.DataFrame, tahun_dasar: int) -> pd.DataFrame:
    dasar = ihk.loc[ihk["tahun"] == tahun_dasar].set_index("wilayah_kode")["ihk"]
    tanpa_dasar = sorted(set(ihk["wilayah_kode"]) - set(dasar.index))
    if tanpa_dasar:
        print(f"PERINGATAN IHK: wilayah {tanpa_dasar} tidak punya IHK tahun dasar {tahun_dasar}; deretan itu diabaikan.")
    ihk = ihk[ihk["wilayah_kode"].isin(dasar.index)].copy()
    ihk["ihk_dasar100"] = ihk["ihk"] / ihk["wilayah_kode"].map(dasar) * 100
    return ihk
```

`tambah_riil(panel, ihk, tahun_dasar)` menambahkan `ihk_dasar100`, `ihk_cakupan`, `ihk_sumber`, `upah_riil_rp_jam`, dan `log_upah_riil` pada baris upah. Prioritasnya: IHK provinsi bila ada (`ihk_cakupan = "provinsi"`), selain itu IHK nasional `9999` (`ihk_cakupan = "nasional"`); kolom IHK dikosongkan untuk baris bukan upah (`seri_kode != "var1172"`). Rumusnya:

```python
p["upah_riil_rp_jam"] = p["upah_nominal_rp_jam"] * 100 / p["ihk_dasar100"]
p["log_upah_riil"] = np.log(p["upah_riil_rp_jam"].where(p["upah_riil_rp_jam"] > 0))
```

Perilaku penting: nilai nominal tidak pernah diubah; tahun dasar tiap wilayah di-rebase sendiri; provinsi tanpa deretan sendiri memakai IHK nasional dengan penanda `ihk_cakupan = nasional`; tanpa berkas IHK, kolom riil kosong (bukan diisi nominal).

**Saya:**
Tiga skenario yang saya uji secara mental. Pertama, empat provinsi pemekaran Papua hampir pasti tidak punya IHK sendiri untuk 2024–2025. Apakah mereka mendapat upah riil dari IHK nasional dan ditandai `nasional`, bukan dibuang? Kedua, kalau satu deretan IHK tidak memuat tahun dasar 2022? Ketiga, kenapa `_rebase` dilakukan per wilayah, bukan satu faktor global?

**Claude:**
1. Betul: provinsi tanpa deretan IHK sendiri memakai IHK nasional, dan `ihk_cakupan = "nasional"` menandai bahwa deflatornya bukan provinsi, sehingga analis bisa mengecualikan atau menimbang sel-sel itu.
2. Deretan itu diabaikan dengan `PERINGATAN IHK: wilayah [...] tidak punya IHK tahun dasar 2022`. Perbaikannya menambahkan baris 2022 atau mengubah `TAHUN_DASAR` ke tahun yang ada di semua deretan.
3. Setiap deretan IHK punya basis sendiri (angka apa adanya dari sumber, basisnya bebas), jadi menyamakan tahun dasar = 100 harus dilakukan per wilayah agar `nominal × 100 / ihk_dasar100` bermakna sebagai harga konstan tahun dasar.

**Saya:**
Poin 1 yang paling penting bagi saya, karena `upah_riil_rp_jam` provinsi pemekaran tidak boleh tampak sama andalnya dengan provinsi yang punya IHK sendiri. Kolom `ihk_cakupan` dan `ihk_sumber` itu cukup. Saya catat di kamus data bahwa `ihk_cakupan = nasional` berarti proksi.

> **Dasar sumber:** Sprint 2 §5 (kode `deflator.py`, "Perilaku penting"), §12 (tabel gejala IHK).
> **Status bukti:** Kode dan perilaku [TERBUKTI]; skenario saya [REKONSTRUKSI]. Bahwa provinsi pemekaran tidak punya IHK sendiri adalah **dugaan saya dalam dialog**, bukan fakta di sumber; sumber hanya menyatakan aturan bila deretan sendiri tidak ada.

---

### 3.7 Membangun `src/gold/panel.py`

**Saya:**
Sekarang inti sprint: `panel.py`. Syarat saya: (1) seleksi Silver memakai tiga fungsi aturan Bunga lewat Langkah 0 CSV dulu; (2) grid sel diharapkan berdasarkan tahun berdirinya provinsi, memakai `BERDIRI` di `wilayah.py`, supaya sel kosong Papua muncul sebagai baris `belum_disurvei`, bukan hilang; (3) penggabungan ke grid harus gagal keras bila satu sel punya dua baris Silver, dan bila ada observasi Silver yang jatuh di luar grid; (4) satuan dan besaran divalidasi dengan batas yang sama dengan `katalog.py`; (5) log tidak disentuh.

**Claude:**
Konstanta dan konfigurasi:

```python
EKSTENSI_KANONIK = ".csv"  # K-005: CSV kanonik, JSON hanya uji silang
KUNCI_PANEL = ["wilayah_kode", "periode", "seri_kode"]

SERI_PANEL = {
    "var1172": dict(indikator="upah_per_jam", satuan="rupiah_per_jam", kolom="upah_nominal_rp_jam"),
    "var2153": dict(indikator="proporsi_informal", satuan="persen", kolom="informal_persen"),
}
BATAS_WAJAR = {"rupiah_per_jam": (1_000, 200_000), "persen": (0, 100)}  # sama dengan katalog.py
KOLOM_NILAI = [v["kolom"] for v in SERI_PANEL.values()]
```

Fungsi seleksi (K-005, K-018..K-020, K-006):

```python
def _seleksi_silver(silver):
    """Terapkan K-018..K-020 pada Silver. CSV kanonik dipilih eksplisit dulu agar pilihan CSV vs JSON deterministik."""
    s = silver.reset_index(drop=True).copy()
    s["silver_row_id"] = np.arange(len(s))  # urutan Silver tetap (diurutkan menurut kunci), jadi id stabil
    stat = {"baris_silver": len(s)}

    kan = s[s["_berkas_raw"].str.endswith(EKSTENSI_KANONIK)]
    stat["baris_bukan_kanonik"] = len(s) - len(kan)
    logs: list[dict] = []
    a = pilih_rincian_panel(kan, logs=logs)
    b = pilih_periode_panel(a, logs=logs)
    c = pilih_snapshot_panel(b, logs=logs)

    c = c[(c["sumber"] == "bps") & c["seri_kode"].isin(SERI_PANEL)]
    stat["baris_bps_pilihan"] = len(c)
    stat["baris_nasional_dikeluarkan"] = int((c["wilayah_kode"] == INDONESIA).sum())  # K-006
    c = c[c["wilayah_kode"] != INDONESIA]
    return c, logs, stat
```

Validasi satuan dan besaran (`_periksa_satuan`) menolak seri yang hilang, satuan tak sesuai `SERI_PANEL`, atau nilai di luar `BATAS_WAJAR`. Grid yang diharapkan:

```python
def _grid_diharapkan(d):
    """Sel provinsi x tahun yang diharapkan ada (tahun pertama..terakhir seri, mulai tahun provinsi berdiri)."""
    bagian = []
    for seri in SERI_PANEL:
        thn = d.loc[d["seri_kode"] == seri, "periode"].astype(int)
        g = pd.MultiIndex.from_product([KODE_PROVINSI, range(thn.min(), thn.max() + 1)],
                                       names=["wilayah_kode", "tahun"]).to_frame(index=False)
        g = g[g["tahun"] >= g["wilayah_kode"].map(BERDIRI).fillna(0)]
        g["seri_kode"] = seri
        bagian.append(g)
    return pd.concat(bagian, ignore_index=True)
```

Pembangun utama `bangun_panel(silver, tahun_dasar=TAHUN_DASAR, ihk=None)` mengembalikan `(panel, log aturan, statistik)`. Langkah intinya: seleksi → `_periksa_satuan` → `merge` ke grid dengan `validate="one_to_one"` → pemeriksaan `n_silver == n_panel` per seri (observasi Silver di luar grid → `ValueError`) → pengisian `nama_wilayah`, `periode`, `indikator`, `satuan` → **satu kolom nilai per satuan** → `log_upah_nominal` → `status_sel` → `tambah_riil` → urut kolom `KOLOM_PANEL` dan baris → pemeriksaan kunci kembar:

```python
for seri, cfg in SERI_PANEL.items():  # satu kolom nilai per satuan, tidak dicampur
    p[cfg["kolom"]] = p["nilai"].where(p["seri_kode"] == seri)
p["log_upah_nominal"] = np.log(p["upah_nominal_rp_jam"].where(p["upah_nominal_rp_jam"] > 0))
p["status_sel"] = np.where(p["nilai"].notna(), "terisi", "belum_disurvei")  # K-008: tidak diimputasi
...
if p.duplicated(KUNCI_PANEL).any():
    raise ValueError(f"Kunci panel kembar: {int(p.duplicated(KUNCI_PANEL).sum())} baris")
stat.update(baris_gold=len(p), seri_panel=int(p["seri_kode"].nunique()),
            sel_terisi=int((p["status_sel"] == "terisi").sum()),
            sel_kosong=int((p["status_sel"] != "terisi").sum()),
            riil_terisi=int(p["upah_riil_rp_jam"].notna().sum()),
            ihk_ada=ihk is not None, tahun_dasar=tahun_dasar)
```

`bentuk_lebar(panel)` membuat turunan lebar (satu baris = provinsi × tahun) dengan kolom `wilayah_kode, nama_wilayah, periode, tahun, upah_nominal_rp_jam, upah_riil_rp_jam, log_upah_nominal, log_upah_riil, informal_persen`, lewat `outer merge` dari baris `var1172` dan `var2153`.

**Saya:**
Saya tinjau tiga hal. Pertama, `silver_row_id = np.arange(len(s))` dipasang **sebelum** filter CSV. Itu benar, karena yang harus dirujuk adalah posisi baris di `silver.parquet` utuh, bukan posisi setelah penyaringan. Kedua, `validate="one_to_one"` plus pemeriksaan `n_silver != n_panel`: dua jaring pengaman yang berbeda, satu untuk duplikasi sel, satu untuk observasi yang jatuh di luar grid, misalnya provinsi baru sebelum tahun berdirinya di `wilayah.BERDIRI`. Ketiga, kenapa tidak ada kolom `nilai` generik di panel akhir?

**Claude:**
Ketiga-tiganya disengaja. `nilai` hanya dipakai di dalam fungsi; kolom akhirnya per besaran (`upah_nominal_rp_jam` dan `informal_persen`) supaya satuan tidak pernah berbagi kolom, sesuai tugas. Tentang `silver_row_id`: ia berlaku untuk `silver.parquet` hasil eksekusi pipeline yang sama, karena stabilitasnya bersandar pada urutan Silver yang diurutkan menurut kunci dan ditulis dengan `index=False` (lihat `bangun_silver` Sprint 1).

**Saya:**
Itu menghubungkan Sprint 1 ke Sprint 2: pengurutan menurut `KUNCI_URUT` yang waktu itu saya pertanyakan ternyata prasyarat keterlacakan Gold. Saya catat di kamus data bahwa `silver_row_id` hanya valid terhadap `silver.parquet` dari eksekusi yang sama.

> **Dasar sumber:** Sprint 2 §6 (kode `panel.py` dan "Hal yang dilakukan kode ini").
> **Status bukti:** Kode [TERBUKTI]; tinjauan saya [REKONSTRUKSI]. Hubungan urutan Silver Sprint 1 ↔ `silver_row_id` Sprint 2 [TERBUKTI] oleh kedua panduan ("Urut tetap menurut kunci").

---

### 3.8 Mengganti isi `src/gold/__init__.py`

**Saya:**
Ganti seluruh isi `src/gold/__init__.py`. Hapus dua `jalankan` lama. Satu `jalankan(silver)` yang membangun panel panjang, panel lebar, tetap memanggil `bangun_tabel_nasional_gold()` milik Yulia, mengembalikan kamus supaya `validasi` tetap jalan, dan **hanya mencetak** draf log.

**Claude:**
Ringkasan isi barunya:

```python
from src.gold.tabel_nasional import bangun_tabel_nasional_gold
from src.silver import NIM

from .panel import bangun_panel, bentuk_lebar

KODE_LOG_MULAI_GOLD = 21  # <-- nomor K- berikutnya setelah K-020 di log-keputusan.csv
JALUR_PANEL = Path("data/gold/panel_provinsi_sdg8.parquet")
JALUR_LEBAR = Path("data/gold/panel_provinsi_sdg8_lebar.parquet")


def jalankan(silver: pd.DataFrame) -> dict:
    """Bangun dan tulis Gold Tahap 4; kembalikan kamus {nama_tabel: DataFrame}."""
    panel, logs, stat = bangun_panel(silver)
    lebar = bentuk_lebar(panel)
    JALUR_PANEL.parent.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(JALUR_PANEL, index=False)
    lebar.to_parquet(JALUR_LEBAR, index=False)
    tabel_nasional = bangun_tabel_nasional_gold()  # Tahap 6, membaca data/silver/silver.parquet
    ...
    return {"panel_provinsi_sdg8": panel, "panel_provinsi_sdg8_lebar": lebar,
            "tabel_nasional_gold": tabel_nasional}
```

Cetakannya mencakup: baris Silver masuk (dan yang bukan CSV kanonik dilepas), setiap aturan `K-018..K-020` (`baris_sebelum → baris_sesudah`, `tidak terpilih`), baris nasional yang dikeluarkan (K-006), ukuran panel panjang (terisi/belum_disurvei), ukuran panel lebar, status upah riil (atau `PERINGATAN` bila IHK tidak ada), ukuran tabel nasional, draf log, dan perintah `metrics.json` (dengan metrik Sprint 1 ikut disertakan).

Perubahan dari versi lama:

| Perubahan | Alasan |
| :-- | :-- |
| Satu fungsi `jalankan(silver)` | Versi lama punya dua definisi; yang terakhir menimpa dan mengabaikan `silver` |
| Tidak lagi memanggil `bangun_gold_dari_silver` / `simpan_log_keputusan` | Fungsi itu menghapus baris `gold` di log lalu menulis ulang tanpa `id`, `tanggal`, `nim` |
| `bangun_tabel_nasional_gold()` tetap dipanggil | Menjaga keluaran Tahap 6 milik Yulia |
| Draf log 13 kolom dicetak, bukan ditulis otomatis | Log hanya berubah bila Anda memeriksa dan menempelnya |
| Kamus `{nama_tabel: DataFrame}` dikembalikan | `validasi.jalankan` memakai `gold.keys()` |

**Saya:**
Draf log di panduan Sprint 1 itu 9 kolom, yang ini disebut 13 kolom. Kenapa berbeda, dan apa isinya?

**Claude:**
Format log yang berlaku sekarang 13 kolom: `id, tanggal, nim, tahap, seri_kode, keputusan, alternatif_ditolak, alasan, dampak_baris, aturan, baris_sebelum, baris_sesudah, jumlah_baris_tidak_terpilih`. Kolom `aturan` dan tiga kolom hitung baris dipakai oleh keputusan Gold berbasis aturan sel (K-018 dan seterusnya). Sebelum menempel, cocokkan urutan kolom dengan header log Anda.

Empat baris draf yang dicetak (K-021 s.d. K-024):

1. **K-021**: sumber kanonik CSV dipilih eksplisit sebelum aturan K-018..K-020, sehingga baris JSON tidak masuk panel. Alternatif ditolak: membiarkan `pilih_periode_panel` memilih CSV atau JSON lewat pengurutan yang tidak dijamin stabil. Aturan `sumber_kanonik_csv`; baris 2.265 → 1.584; tidak terpilih 681 (angka dari cetakan).
2. **K-022**: panel memuat 38 provinsi (baris Indonesia `9999` dikeluarkan) pada grid sel yang diharapkan; sel kosong Papua 2022–2023 tetap menjadi baris dengan nilai kosong dan `status_sel = belum_disurvei`. Alternatif ditolak: membuang sel kosong atau mengisinya dengan imputasi. Mengikuti K-006 dan K-008. Aturan `grid_provinsi_periode`.
3. **K-023**: satuan tidak dicampur: upah nominal di `upah_nominal_rp_jam` (`rupiah_per_jam`), proporsi informal di `informal_persen` (`persen`); nilai asli tidak diubah, `log_upah_nominal` dan `log_upah_riil` ditambahkan sebagai kolom turunan. Alternatif ditolak: satu kolom nilai untuk kedua seri; menimpa nilai asli dengan hasil transformasi. Aturan `satuan_per_kolom`.
4. **K-024**: bila IHK ada, upah riil = upah nominal × 100 / IHK (tahun dasar 2022 = 100) dari `data/ref/ihk_tahunan.csv` (dengan `sha256` berkas); provinsi tanpa IHK sendiri memakai IHK nasional dan ditandai `ihk_cakupan`. Alternatif ditolak: mendeflasi di Silver; memakai nilai nominal sebagai upah riil. Bila IHK tidak ada, K-024 menyatakan upah riil belum dihitung (kolom dibiarkan kosong; alternatif ditolak: mengisi dengan angka nominal atau IHK karangan). Aturan `upah_riil_ihk`.

**Saya:**
Saya periksa draf ini sebagai satu kesatuan. K-021 harus konsisten dengan keputusan saya di §3.2, K-022 dengan K-006 dan K-008, K-023 dengan kriteria "satuan tidak dicampur dan versi asli selalu disimpan", dan K-024 dengan K-009. Satu hal yang saya akan perhatikan saat menempel: K-024 versi mana yang tercetak sangat bergantung pada apakah `data/ref/ihk_tahunan.csv` ada saat pipeline dijalankan.

> **Dasar sumber:** Sprint 2 §7 (kode `__init__.py`, tabel perubahan), §11 butir 1 (format log 13 kolom).
> **Status bukti:** Kode, tabel, dan empat baris draf [TERBUKTI]; dialog [REKONSTRUKSI]. Perbedaan 9 kolom (draf Sprint 1/katalog) dan 13 kolom (draf Sprint 2) adalah fakta dari kode kedua panduan; alasan penambahan kolom adalah penjelasan Claude dalam rekonstruksi.

---

### 3.9 Pemeriksaan mandiri panel (`src/gold/cek.py`)

**Saya:**
Saya butuh pemeriksa yang membuktikan tiga kriteria selesai, bukan sekadar "file terbentuk": kunci tidak kembar, setiap sel terisi cocok dengan baris Silver asalnya (kunci, rincian, berkas, SHA-256, dan nilainya), dan sel kosong persis sama dengan laporan grid Bunga. Satuan tidak boleh tercampur, dan jumlah `outlier_ekstrem` harus sama dengan Silver. Pemeriksa tidak boleh mengubah data.

**Claude:**
`python -m src.gold.cek` memuat `silver.parquet`, `panel_provinsi_sdg8.parquet`, `reports/sel_kosong_grid.csv` (bila ada), dan `MANIFEST.csv` (bila ada), lalu menjalankan `periksa(silver, panel, kosong, manifest)` dengan lima kelompok pemeriksaan:

1. **Kunci tidak kembar**, untuk `KUNCI_PANEL` dan untuk `["wilayah_kode", "periode", "indikator"]`.
2. **Satu satuan per kolom nilai**: `satuan` per seri sesuai `SERI_PANEL`; kolom nilai seri lain kosong pada baris seri ini; kolom turunan upah (`upah_riil_rp_jam`, `log_upah_nominal`, `log_upah_riil`) kosong pada baris bukan upah.
3. **Keterlacakan**: setiap sel `terisi` punya `silver_row_id` dalam rentang; baris Silver yang ditunjuk cocok pada `wilayah_kode`, `periode`, `seri_kode`, `sumber == "bps"`, `rincian == "total"`, `satuan`, `_berkas_raw`, `_sha256_raw`, dan nilainya (`np.isclose`); tidak ada dua sel yang menunjuk baris Silver yang sama; semua berasal dari berkas `.csv`; dan `sha256` sesuai `MANIFEST.csv`.
4. **Sel kosong**: tanpa `silver_row_id` dan tanpa nilai (tidak diimputasi), dan himpunan `(seri_kode, wilayah_kode, periode)` sama persis dengan `reports/sel_kosong_grid.csv`.
5. **Penanda ekstrem** dibawa dari Silver: jumlah `outlier_ekstrem` panel sama dengan jumlah pada Silver BPS CSV provinsi untuk dua seri panel.

Bila ada `GAGAL`, keluar dengan kode 1; bila lolos, mencetak perintah bukti artefak lengkap (`seri_silver`, `rincian_dienkode`, `baris_silver`, `seri_panel`, `baris_gold`). Bila `upah_riil_rp_jam` kosong semua, mencetak `PERINGATAN` bahwa berkas IHK belum ada.

**Saya:**
Saya periksa logikanya di dua tempat. Pertama, pemeriksa memuat Silver dan panel dari berkas, bukan dari memori, jadi ia memeriksa artefak yang benar-benar tersimpan. Kedua, poin 4 membandingkan dua sumber independen: sel kosong yang saya hasilkan dari grid dan laporan `sel_kosong_grid.csv` yang dibuat tahap Silver. Kalau keduanya sepakat pada 16 sel, itu bukti yang tidak bergantung pada kode saya sendiri.

**Claude:**
Tepat. Karena `sel_kosong_grid.csv` ditulis oleh tahap Silver, ketidakcocokan paling sering berarti laporan lama; perbaikannya menjalankan ulang `python pipeline.py` lalu `cek.py`.

> **Dasar sumber:** Sprint 2 §8 (kode `cek.py` dan "Yang diperiksa").
> **Status bukti:** Kode [TERBUKTI]; pembacaan saya [REKONSTRUKSI]. Keluaran `cek.py` aktual tidak ada di sumber.

---

### 3.10 Eksekusi dan verifikasi terhadap patokan

**Saya:**
Urutan eksekusinya, dan patokan angka yang akan saya bandingkan dengan cetakan saya. Saya tidak mau memaksa angka agar cocok dengan panduan.

**Claude:**
Dari akar repo (PowerShell maupun Bash perintahnya sama):

```bash
# 0. hapus sisa keluaran kode lama
git rm --ignore-unmatch data/gold/panel.parquet
Remove-Item data/gold/panel.parquet -ErrorAction SilentlyContinue   # PowerShell; di Bash: rm -f data/gold/panel.parquet

# 1. pipeline penuh
python pipeline.py

# 2. gerbang skema Silver (starter)
python -m src.common.skema data/silver/silver.parquet

# 3. pemeriksaan panel Gold
python -m src.gold.cek
```

Hasil yang diharapkan (patokan; angka pasti ikut cetakan Anda):

```text
baris Silver masuk     : 2265 (bukan CSV kanonik dilepas: 681)
aturan rincian_sebanding_panel    : 1584 -> 681 (tidak terpilih 903)
aturan prioritas_jenis_periode    : 681 -> 681 (tidak terpilih 0)
aturan satu_nilai_per_sel_snapshot: 681 -> 681 (tidak terpilih 0)
baris nasional (9999)  : 19 dikeluarkan dari panel (K-006)
panel panjang          : 678 baris, 2 seri (terisi 662, belum_disurvei 16)
```

- `pipeline.py` selesai tanpa galat pada tahap `gold` dan `validasi`.
- `python -m src.gold.cek` tidak mencetak `GAGAL`, lalu mencetak perintah `metrics.json`.
- Dengan IHK terpasang, `upah riil` menunjukkan 382 sel terisi (jumlah sel upah terisi). Tanpa IHK, muncul `PERINGATAN`.
- Jika `baris_gold` bukan 678, jangan dipaksa: bandingkan dengan `reports/kelengkapan_panel.csv` (sel terisi 382 + 280 = 662 provinsi) dan lihat Bagian 12.

**Saya:**
Tiga hal yang saya baca dari patokan ini. Satu, `1584 -> 681 (tidak terpilih 903)`: 903 itu persis jumlah baris ILOSTAT, jadi aturan K-018 membuang seluruh ILOSTAT dan menyisakan BPS rincian `total`. Dua, dua aturan berikutnya `tidak terpilih 0`, sesuai yang kita antisipasi dari Langkah 0. Tiga, bila `baris_gold` saya bukan 678, saya tidak menyesuaikan kode; saya telusuri lewat `kelengkapan_panel.csv`.

**Claude:**
Pembacaan Anda benar. Untuk penelusuran satu sel secara manual (contoh DKI Jakarta 2023):

```python
import pandas as pd
s = pd.read_parquet("data/silver/silver.parquet")
g = pd.read_parquet("data/gold/panel_provinsi_sdg8.parquet")
r = g[(g.wilayah_kode == 3100) & (g.periode == "2023") & (g.seri_kode == "var1172")].iloc[0]
print(r[["upah_nominal_rp_jam", "silver_row_id", "silver_berkas_raw"]])
print(s.iloc[int(r.silver_row_id)])   # baris Silver asal: nilai, berkas, sha256 harus cocok
```

Catatan: `silver_row_id` hanya berlaku untuk `silver.parquet` hasil eksekusi pipeline yang sama.

**Saya:**
Ini yang saya jalankan sendiri untuk bukti keterlacakan, terpisah dari `cek.py`. DKI Jakarta 2023 pilihan yang tepat karena angka upahnya ada di profil Tahap 2 (Rp42.354, puncak upah per jam seluruh data), jadi saya punya angka pembanding independen: nilai di Gold harus sama dengan baris Silver yang ditunjuk dan dengan angka profil.

> **Dasar sumber:** Sprint 2 §9 (perintah, patokan, penelusuran manual); konteks §6.1 (DKI Jakarta 2023 = Rp42.354).
> **Status bukti:** Perintah dan patokan [TERBUKTI]; saya tidak menyatakan hasil aktual karena **keluaran eksekusi tidak ada di sumber**. Angka 42.354 [TERBUKTI] di konteks (puncak upah 2023, DKI Jakarta).

---

### 3.11 Bukti artefak `metrics.json` dan commit

**Saya:**
`src.common.hasil` menimpa `metrics.json`, kan? Berarti kalau saya hanya memasukkan `seri_panel` dan `baris_gold`, metrik Sprint 1 hilang.

**Claude:**
Betul, perintah itu **menimpa** `metrics.json`, jadi metrik Sprint 1 harus ikut. Bentuknya:

```bash
python -m src.common.hasil 124450102 seri_silver=4 rincian_dienkode=121 baris_silver=2265 seri_panel=2 baris_gold=678
```

Angka Sprint 1 (4, 121, 2265) diambil dari `metrics.json` Anda saat ini. Angka `seri_panel` dan `baris_gold` **salin dari cetakan**, jangan diketik dari panduan ini. Hasilnya harus memuat lima kunci di `metrik`.

**Saya:**
Nilai Sprint 1 saya cocokkan dengan `metrics.json` yang ada. `seri_panel` dan `baris_gold` saya ambil dari cetakan `pipeline.py` atau `cek.py`; kalau berbeda dari 2 dan 678, yang dipakai adalah cetakan saya. Setelah perintah selesai, saya periksa isi berkasnya: lima kunci `seri_silver`, `rincian_dienkode`, `baris_silver`, `seri_panel`, `baris_gold`.

**Claude:**
Commit dan kirim:

```bash
git status
git add src/gold/__init__.py src/gold/panel.py src/gold/deflator.py src/gold/cek.py data/ref/ihk_tahunan.csv log-keputusan.csv results/124450102/metrics.json docs/data-dictionary.md AI_LOG.md sprint/sprint-2/124450102.md
git commit -m "Sprint 2: panel Gold provinsi x periode x indikator (var1172, var2153), satuan per kolom, keterlacakan ke Silver"
git push
```

Periksa `git status`: bila `data/gold/*.parquet` tidak ada di `.gitignore` dan tim biasa meng-commit keluaran, tambahkan juga `data/gold/panel_provinsi_sdg8.parquet` dan `data/gold/panel_provinsi_sdg8_lebar.parquet`. **Jangan** meng-commit `cek_silver.py`. Lalu **kirim dari Papan Tim di Workbench** sebagai bukti artefak; commit saja belum cukup.

**Saya:**
Satu koreksi untuk daftar `git add` kalau IHK saya tunda: `data/ref/ihk_tahunan.csv` tidak ada, jadi saya tidak menyertakannya, dan K-024 harus versi "upah riil belum dihitung". Saya tidak akan menambahkan berkas kosong demi memenuhi daftar. Kalau IHK sudah terisi, berkasnya masuk commit bersama `sha256`-nya di K-024.

> **Dasar sumber:** Sprint 2 §10 (`metrics.json`, commit, Papan Tim), §4 (jalur IHK ditunda).
> **Status bukti:** Instruksi [TERBUKTI]; angka `4, 121, 2265` [TERBUKTI]; `seri_panel=2` dan `baris_gold=678` adalah **patokan**, bukan hasil terbukti. Apakah `metrics.json` Sprint 2 benar-benar dibuat dan dikirim tidak terdokumentasi.

---

### 3.12 Dokumentasi pendamping dan koordinasi dengan Yulia dan Cerine

**Saya:**
Dokumentasi apa yang harus saya perbarui, dan siapa yang perlu saya beri tahu? Panel ini dipakai tahap lain.

**Claude:**
1. **`log-keputusan.csv`**: tempel 4 baris draf yang dicetak pipeline (K-021 s.d. K-024). Format log 13 kolom: `id, tanggal, nim, tahap, seri_kode, keputusan, alternatif_ditolak, alasan, dampak_baris, aturan, baris_sebelum, baris_sesudah, jumlah_baris_tidak_terpilih`. Periksa isi dan nomor `K-` dulu. Bila IHK belum ada, K-024 menyatakan upah riil belum dihitung; setelah IHK masuk, jalankan ulang dan ganti barisnya.
2. **`docs/data-dictionary.md`**: salin tabel kolom Bagian 2.2 (tipe, satuan, aturan isi, nullable). Tambahkan penjelasan: `satuan` per kolom nilai, `status_sel`, dan rumus `upah_riil_rp_jam = upah_nominal_rp_jam × 100 / ihk_dasar100`.
3. **`AI_LOG.md`**: catat pemakaian AI (tanggal, NIM, tools, tujuan) **dan apa yang Anda verifikasi sendiri**: misalnya angka 678 vs `kelengkapan_panel.csv`, sumber dan tahun dasar IHK, dan hasil uji manual satu sel.
4. **`sprint/sprint-2/124450102.md`**: catatan progres sprint, merujuk ke `metrics.json`.
5. **Koordinasi:** beri tahu **Yulia** (nama berkas dan kolom panel untuk SQL Tahap 5) dan **Cerine** (rentang nilai untuk skema validasi Tahap 8: upah 1.000–200.000, informal 0–100, kunci unik, 38 provinsi pada 2024–2025).

**Saya:**
Untuk `AI_LOG.md` verifikasi mandiri saya sudah jelas: pencocokan 678 dengan `kelengkapan_panel.csv` (382 + 280 + 16), uji manual satu sel DKI Jakarta 2023, penolakan fungsi `tambah_kolom_turunan_upah` dan `simpan_log_keputusan`, dan status IHK (sumber dan tahun dasar, atau ditunda).

Untuk Cerine, saya menemukan ketidakcocokan rentang. Dokumen konteks Tahap 8 menulis aturan upah `5.000 ≤ nilai ≤ 100.000`, sedangkan `BATAS_WAJAR` saya dan katalog memakai `1.000–200.000`. Mana yang benar untuk skema Pandera?

**Claude:**
Keduanya tidak bertentangan karena tujuannya berbeda. `BATAS_WAJAR` (1.000–200.000) dengan sengaja lebar: ia hanya menangkap salah satuan atau skala, bukan outlier biasa, dan itu yang diminta tugas Anda. Rentang Tahap 8 yang lebih sempit (5.000–100.000) adalah aturan integritas untuk skema validasi milik Cerine. Nilai yang diamati (8.525 s.d. 42.354) berada di dalam keduanya. Panduan meminta Anda menyampaikan 1.000–200.000 sebagai rentang dari sisi Gold; keputusan rentang akhir skema validasi ada pada Cerine.

**Saya:**
Itu cukup untuk koordinasi: saya kirim ke Cerine kedua rentang itu beserta alasannya, lalu biarkan ia memutuskan, dan nilai yang diamati saya sertakan sebagai bukti kedua rentang terpenuhi. Plus: kunci unik panel `(wilayah_kode, periode, seri_kode)` dan `(wilayah_kode, periode, indikator)`, serta 38 provinsi pada 2024–2025. Ke Yulia: nama berkas `panel_provinsi_sdg8.parquet` dan `panel_provinsi_sdg8_lebar.parquet`, kolom-kolom panel lebar (`wilayah_kode`, `nama_wilayah`, `periode`, `tahun`, `upah_nominal_rp_jam`, `upah_riil_rp_jam`, `log_upah_nominal`, `log_upah_riil`, `informal_persen`), dan catatan bahwa panel lebar adalah turunan, sumber kebenaran tetap panel panjang.

> **Dasar sumber:** Sprint 2 §11 (dokumentasi dan koordinasi), §2.2 (kolom panel lebar); konteks §9 butir Tahap 8 (rentang upah `5.000–100.000`, informal `0–100`); statistik upah dari konteks §6.1.
> **Status bukti:** Daftar dokumentasi [TERBUKTI]. Perbedaan rentang 5.000–100.000 vs 1.000–200.000 [TERBUKTI] sebagai fakta dua dokumen; jawaban Claude tentang tujuan masing-masing rentang adalah **interpretasi rekonstruksi**. Isi dokumen yang diperbarui dan balasan Yulia/Cerine tidak ada di sumber.

---

### 3.13 Rencana kontingensi: tabel pemecahan masalah Sprint 2

**Saya:**
Terakhir, kalau saat dijalankan ada galat, saya mau peta gejala–penyebab–perbaikan supaya saya mulai dari akar yang paling mungkin.

**Claude:**
*(Rencana kontingensi, belum tentu terjadi.)*

| Gejala | Penyebab umum | Perbaikan |
| :-- | :-- | :-- |
| `FileNotFoundError: data/silver/silver.parquet` pada `cek.py` | Pipeline belum dijalankan | `python pipeline.py` |
| `ValueError: var1172: satuan di Silver ... != rupiah_per_jam` | Satuan Silver berubah | Periksa `SATUAN_BAKU` di `src/silver/__init__.py` |
| `ValueError: ... ada nilai di luar 1000..200000` | Nilai bukan rupiah per jam | Tinjau satuan (uji besaran, sama dengan `katalog.py`) |
| `ValueError: ... observasi Silver tetapi ... masuk grid` | Ada provinsi/tahun di luar grid yang diharapkan | Periksa `BERDIRI` di `src/silver/wilayah.py` dan tahun seri |
| `MergeError: ... one_to_one` | Satu sel punya dua baris Silver | Cek hasil langkah 0 dan aturan K-018 s.d. K-020 |
| `ValueError: ... data/ref/ihk_tahunan.csv: kolom [...] tidak ada` | Nama kolom IHK salah | Pakai persis `wilayah_kode,tahun,ihk,sumber` |
| `PERINGATAN IHK: wilayah [...] tidak punya IHK tahun dasar 2022` | Deretan IHK itu tidak memuat 2022 | Tambahkan baris 2022, atau ubah `TAHUN_DASAR` ke tahun yang ada di semua deretan |
| `upah_riil_rp_jam` kosong semua | `data/ref/ihk_tahunan.csv` tidak ada | Langkah 0 |
| `GAGAL sel kosong Gold != reports/sel_kosong_grid.csv` | Laporan lama (ditulis tahap Silver) | Jalankan ulang `python pipeline.py` lalu `cek.py` |
| `GAGAL ... berkas non-CSV` | Aturan CSV kanonik terlewat | Pastikan `_seleksi_silver` memfilter `.csv` |
| `GAGAL sha256 ... tidak cocok dengan MANIFEST.csv` | Berkas mentah diubah/diunduh ulang | `python unduh_data.py --kasus 12`, lalu ulangi pipeline |
| `ImportError ... pyarrow` | Dependensi belum terpasang | `pip install -r requirements.txt` |
| Tahap `validasi` gagal | Format kembalian `gold` berubah | `jalankan` harus mengembalikan kamus (lihat Langkah 3); selaraskan dengan Cerine |
| `log-keputusan.csv` kehilangan `id` K-018..K-020 | `simpan_log_keputusan` ikut terpanggil | Pastikan tidak ada pemanggilan `bangun_gold_dari_silver`; pulihkan log dengan `git checkout log-keputusan.csv` |
| `baris_gold` bukan 678 | Silver berubah (mis. sel kosong atau provinsi) | Bandingkan dengan `reports/kelengkapan_panel.csv`; angka cetakan yang dipakai di `metrics.json` |

**Saya:**
Dua baris yang saya tandai karena menyangkut hal yang saya larang di awal: kehilangan `id` K-018 s.d. K-020 (pulihkan dengan `git checkout log-keputusan.csv` sebelum apa pun) dan kegagalan `validasi` (itu urusan format kembalian kamus yang harus saya selaraskan dengan Cerine).

> **Dasar sumber:** Sprint 2 §12.
> **Status bukti:** [RENCANA]; tidak ada bukti bahwa gejala-gejala ini terjadi.

---

### 3.14 Penutupan Sprint 2: checklist dan penilaian status

**Saya:**
Checklist akhir Sprint 2, lalu saya nilai status sendiri secara jujur.

**Claude:**
- [ ] `data/ref/ihk_tahunan.csv` dibuat dari sumber resmi (atau ditunda dan tercatat di K-024)
- [ ] `deflator.py`, `panel.py`, `cek.py` dibuat; `src/gold/__init__.py` diganti (satu `jalankan`)
- [ ] `data/gold/panel.parquet` lama dihapus
- [ ] `python pipeline.py` menulis `panel_provinsi_sdg8.parquet` tanpa langkah tangan
- [ ] `python -m src.gold.cek` → tanpa `GAGAL`; kunci tidak kembar; sel terisi tertelusur ke Silver
- [ ] Satuan tidak tercampur: `upah_nominal_rp_jam` (rupiah) dan `informal_persen` (persen) terpisah; nilai asli tidak diubah
- [ ] Definisi `seri_panel` dan `baris_gold` dicocokkan dengan teks tugas/dosen
- [ ] `results/124450102/metrics.json` memuat lima kunci (`seri_silver`, `rincian_dienkode`, `baris_silver`, `seri_panel`, `baris_gold`) dengan angka dari cetakan, di-commit, di-push
- [ ] Bukti dikirim dari **Papan Tim**
- [ ] `log-keputusan.csv` (K-021…), `data-dictionary.md`, `AI_LOG.md`, catatan sprint diperbarui; `cek_silver.py` tidak di-commit

**Saya:**
Penilaian saya berdasarkan apa yang bisa saya buktikan: desain dan seluruh kode Sprint 2 (`deflator.py`, `panel.py`, `__init__.py`, `cek.py`) sudah ditetapkan, aturan sel dan alasan Langkah 0 sudah saya putuskan, dan empat keputusan log (K-021 s.d. K-024) sudah dirumuskan. Yang butirannya masih menunggu bukti eksekusi: angka patokan 678/662/16 dan upah riil 382 sel terisi, keluaran `cek.py` tanpa `GAGAL`, uji manual DKI Jakarta 2023, kelengkapan IHK dari tabel resmi BPS beserta tahun dasar dan sumber penyambungannya, pencocokan definisi `baris_gold` dengan dosen, serta pengiriman `metrics.json` dari Papan Tim. Itu daftar yang saya bawa ke penutupan sprint, dan saya tidak akan menyatakannya selesai sebelum cetakan di mesin saya cocok.

> **Dasar sumber:** Sprint 2 §13 (checklist verbatim).
> **Status bukti:** Checklist [TERBUKTI]; penilaian [REKONSTRUKSI] yang sengaja membatasi klaim pada bukti. Seluruh butir pelaksanaan Sprint 2 berstatus **belum terbukti** di sumber.

---

## 4. Rekapitulasi Hasil Pengerjaan

**Legenda status** (berdasarkan bukti yang tersedia di keempat berkas sumber):

| Label | Arti |
| :-- | :-- |
| **Terbukti** | Ada bukti eksplisit di sumber bahwa pekerjaan dilakukan atau hasilnya ada |
| **Diminta, hasil tidak terdokumentasi** | Claude meminta/menyediakan; sumber tidak memuat hasil eksekusi atau isi akhirnya |
| **Rencana** | Langkah atau antisipasi yang belum terbukti terjadi |

### 4.1 Berkas `.md` yang diminta Claude

| Berkas | Tujuan | Sprint | Isi yang diminta | Status |
| :-- | :-- | :-: | :-- | :-- |
| `docs/data-dictionary.md` | Kamus data teknis Silver dan Gold | 1, katalog, 2 | S1: kolom `status_obs`, `dim_sex`, `dim_ocu`, `dim_eco` + format `rincian` ILOSTAT (`<sex>_<ocu\|eco>`); katalog: satuan dan kode SDG final dari `docs/katalog_seri.csv`; S2: tabel kolom panel (tipe, satuan, aturan isi, nullable), `satuan` per kolom, `status_sel`, rumus `upah_riil_rp_jam = upah_nominal_rp_jam × 100 / ihk_dasar100` | Diminta, hasil tidak terdokumentasi |
| `AI_LOG.md` | Transparansi pemakaian AI + verifikasi kritis mahasiswa | 1, katalog, 2 | Tanggal, NIM, tools, tujuan, dan apa yang diubah/diverifikasi sendiri (kolom hasil `cek_ilo.py`, angka `rincian_dienkode`, baca `unit`/judul mentah, angka 678 vs `kelengkapan_panel.csv`, sumber dan tahun dasar IHK, uji manual satu sel) | Diminta, hasil tidak terdokumentasi |
| `sprint/sprint-1/124450102.md` | Catatan progres Sprint 1, merujuk bukti `metrics.json` | 1 | Catatan progres | Diminta, hasil tidak terdokumentasi |
| `sprint/sprint-2/124450102.md` | Catatan progres Sprint 2, merujuk `metrics.json` | 2 | Catatan progres | Diminta, hasil tidak terdokumentasi |

Catatan: berkas `.md` bukan satu-satunya keluaran; panduan juga meminta berkas kode, data, dan bukti (tabel 4.2).

### 4.2 Seluruh berkas yang diminta/dihasilkan

| Berkas | Tujuan | Sprint | Commit? | Status |
| :-- | :-- | :-: | :-: | :-- |
| `cek_ilo.py` | Inspeksi kolom/dimensi/unit berkas ILOSTAT mentah sebelum menulis pembersih | 1 | Tidak | Kode tersedia; keluaran lengkap tidak ada; nilai `UNIT_MEASURE`/`NOTE_INDICATOR`/`RT` dari keluarannya dikutip panduan katalog (terindikasi dijalankan) |
| `src/silver/ilostat.py` | Pembersih ILOSTAT: rincian = SEX×OCU / SEX×ECO, `dim_*`, `status_obs`, `IDN → 9999` | 1 | Ya | **Terbukti** (Silver memuat 903 baris ILOSTAT; `SERI_ILO` dirujuk panduan katalog) |
| `src/silver/__init__.py` | `bangun_silver_bps` + `bangun_silver` gabungan, urut deterministik, draf log, perintah `metrics.json` | 1 | Ya | **Terbukti** (Silver 2.265 baris, 4 seri; `SATUAN_BAKU` dirujuk katalog) |
| `src/silver/cek.py` | Pemeriksaan mandiri: skema, kunci, seri, wilayah ILOSTAT, BPS = 1.362 | 1 | Ya | Diminta, hasil tidak terdokumentasi |
| `log-keputusan.csv` (K-012..K-014) | Tiga keputusan ILOSTAT: simpan semua kombinasi; simpan `OBS_STATUS`; `IDN → 9999` dan nilai kosong tak disimpan | 1 | Ya | **Terbukti** (katalog: "K-012..K-014 dipakai Sprint 1") |
| `results/124450102/metrics.json` (Sprint 1) | Bukti artefak Workbench | 1 | Ya | **Terbukti**: `seri_silver=4`, `rincian_dienkode=121`, `baris_silver=2265`; pengiriman Papan Tim tidak terdokumentasi |
| `cek_katalog.py`, `bukti_katalog.txt` | Bukti judul/unit/kode SDG dari metadata mentah | Jembatan | **Tidak** | Kode tersedia; keluaran tidak ada |
| `src/silver/katalog.py` | Katalog seri: satu satuan dan kode SDG per seri + sumber bukti; tulis `docs/katalog_seri.csv`; draf log | Jembatan | Ya | **Terbukti ada** (dirujuk Sprint 2); hasil pemeriksa tidak terdokumentasi |
| `docs/katalog_seri.csv` | Katalog final seri (judul, kode SDG, bukti, satuan, statistik besaran) | Jembatan | Ya | Diminta, isi tidak ada |
| `log-keputusan.csv` (K-015…) | Penetapan satuan ILOSTAT (dua baris) dan koreksi bila ada | Jembatan | Ya | Penomoran mulai K-015 terbukti; isi akhir dan keberadaan K-017 tidak ada di sumber |
| `data/ref/ihk_tahunan.csv` | Masukan IHK resmi BPS (`wilayah_kode,tahun,ihk,sumber`) untuk upah riil | 2 | Ya (bila ada) | **Belum terbukti**; jalur tunda ada |
| `src/gold/deflator.py` | `muat_ihk`, `_rebase`, `tambah_riil` (tahun dasar default 2022) | 2 | Ya | Disediakan; pelaksanaan belum terbukti |
| `src/gold/panel.py` | `_seleksi_silver`, `_periksa_satuan`, `_grid_diharapkan`, `bangun_panel`, `bentuk_lebar` | 2 | Ya | Disediakan; pelaksanaan belum terbukti |
| `src/gold/__init__.py` | Satu `jalankan(silver)`; tulis panel panjang/lebar; kembalikan kamus; cetak draf log | 2 | Ya | Disediakan; pelaksanaan belum terbukti |
| `src/gold/cek.py` | Pemeriksaan: kunci, satuan, keterlacakan, sel kosong, outlier | 2 | Ya | Disediakan; hasil tidak ada |
| `data/gold/panel_provinsi_sdg8.parquet` | Panel panjang (patokan 678 baris) | 2 | Sesuai praktik tim | Patokan; belum terbukti |
| `data/gold/panel_provinsi_sdg8_lebar.parquet` | Turunan lebar (patokan 390 baris) | 2 | Sesuai praktik tim | Patokan; belum terbukti |
| `log-keputusan.csv` (K-021..K-024) | Sumber kanonik CSV; grid 38 provinsi + 16 sel kosong; satuan per kolom; upah riil (atau belum dihitung) | 2 | Ya | Draf disediakan; penempelan belum terbukti |
| `results/124450102/metrics.json` (Sprint 2) | Lima kunci: `seri_silver`, `rincian_dienkode`, `baris_silver`, `seri_panel`, `baris_gold` | 2 | Ya | Patokan `4, 121, 2265, 2, 678`; belum terbukti |
| `cek_silver.py` | Inspeksi Silver sekali pakai | 2 | **Tidak** | Disebut di tabel berkas; isi tidak ada |

### 4.3 Peta hubungan: instruksi Claude → tindakan saya → berkas → hasil/evaluasi

| # | Instruksi/rekomendasi Claude | Tindakan dan keputusan saya | Berkas | Hasil / evaluasi |
| :-: | :-- | :-- | :-- | :-- |
| 1 | Petakan kondisi kode; ekstraksi tidak diubah, `skema.py`/`pipeline.py` tidak disentuh | Memeriksa bahwa lineage ILOSTAT sudah dibawa tahap 1 | — | Cakupan sprint terdefinisi |
| 2 | Kodekan SEX×OCU dan SEX×ECO ke `rincian`, simpan `dim_*`, `status_obs` | Menolak memilih rincian di Silver; menuntut bukti kolom tambahan lolos gerbang skema | `ilostat.py` | Total rincian 121 (terbukti) |
| 3 | Enam asumsi untuk dikonfirmasi | Menjawab per butir; angka tidak diketik dari panduan | — | `4, 121, 2265` dari cetakan (terbukti) |
| 4 | Inspeksi dulu (`cek_ilo.py`) | Menjalankan; memeriksa kolom, dimensi, metadata satu-nilai | `cek_ilo.py` | `LC/IDR`, `PT/RT` tercatat untuk katalog |
| 5 | Pembersih ILOSTAT | Menanyakan alasan membuang nilai kosong, `raise` vs `keep="last"`, pola periode | `ilostat.py` | Semantik keputusan terdokumentasi |
| 6 | Ganti `__init__.py`, saring grid ke BPS, urut deterministik | Menuntut invarian BPS (1.362, 16, 24) dan draf log tanpa duplikasi K-005..K-010 | `__init__.py` | Silver 2.265 baris (terbukti) |
| 7 | `cek.py` | Menetapkan: kunci/seri/wilayah = gagal; BPS ≠ 1.362 = peringatan | `cek.py` | Hasil tidak ada |
| 8 | Jalankan; bila pipeline berhenti di `gold`/`validasi`, jalankan Silver saja | Memisahkan tanggung jawab (`gold` saya, `validasi` Cerine) | — | Pipeline Silver berjalan tanpa galat (terbukti) |
| 9 | `metrics.json` dari cetakan | Memverifikasi 1.362 + 903 = 2.265 dan 121 = 1 + 84 + 36 | `metrics.json` | Terbukti |
| 10 | Dokumentasi: log, kamus, `AI_LOG`, sprint | Mencatat definisi `rincian_dienkode` sebagai asumsi | log K-012..K-014 | Log berakhir K-014 (terbukti) |
| 11 | Verifikasi katalog dari metadata mentah | Menolak menyalin dari `KASUS.md`; hipotesis diuji, bukan dianggap final | `cek_katalog.py`, `katalog.py` | `katalog.py` ada (terbukti); hasil tidak ada |
| 12 | Draf log katalog mulai K-015 | Memeriksa K-002 agar tidak digandakan | log | Penomoran terbukti |
| 13 | Diagnosis `src/gold/` | Menolak `simpan_log_keputusan` dan `tambah_kolom_turunan_upah`; menjaga `tabel_nasional.py` | — | Cakupan Sprint 2 terdefinisi |
| 14 | Langkah 0: CSV kanonik lebih dulu | Mempertanyakan, menerima dengan syarat dicatat sebagai K-021; saran `kind="stable"` ke Bunga | `panel.py` | Keputusan terdokumentasi |
| 15 | Panel panjang + turunan lebar | Menurunkan 382/280/662/678/390 dari profil Tahap 2 | `panel.py`, `bentuk_lebar` | Aritmetika konsisten; hasil eksekusi belum ada |
| 16 | Delapan asumsi | Menjawab per butir; 678 vs 662 menunggu pencocokan dosen | — | Menunggu bukti |
| 17 | IHK dari tabel BPS bersumber | Menegaskan sumber resmi dan jalur tunda | `data/ref/ihk_tahunan.csv` | **Belum terbukti** |
| 18 | `deflator.py`, `panel.py`, `__init__.py` Gold, `cek.py` | Menguji skenario provinsi tanpa IHK, tahun dasar hilang, rebase per wilayah | `src/gold/*` | Belum terbukti dieksekusi |
| 19 | Jalankan, bandingkan patokan, telusuri satu sel | Tidak memaksa angka; menelusuri DKI Jakarta 2023 | — | Hasil tidak ada |
| 20 | `metrics.json` lima kunci; koordinasi Yulia dan Cerine | Menemukan beda rentang 5.000–100.000 vs 1.000–200.000; meneruskan keduanya ke Cerine | `metrics.json`, pesan koordinasi | Belum terbukti |

### 4.4 Keputusan teknis dan log yang terkait

| Kode | Isi | Sprint | Status |
| :-: | :-- | :-: | :-- |
| K-012 | Semua kombinasi dimensi ILOSTAT disimpan di `rincian` + `dim_*` | 1 | Draf; berada dalam K-012..K-014 yang terbukti terpakai |
| K-013 | `OBS_STATUS` disimpan di `status_obs` | 1 | idem |
| K-014 | `IDN → 9999`; baris tanpa nilai tidak disimpan | 1 | idem (urutan K-012/013/014 mengikuti urutan draf `_draf_log`) |
| K-015, K-016 | Satuan ILOSTAT ditetapkan (`rupiah_per_jam`, `persen`) | Jembatan | Perkiraan turunan aturan `_draf_log`; isi akhir tidak terbukti |
| K-017 | Tidak teridentifikasi dari sumber | — | Tidak diketahui |
| K-018..K-020 | `pilih_rincian_panel`, `pilih_periode_panel`, `pilih_snapshot_panel` (tugas pembersihan, Bunga) | sebelum 2 | Terbukti ada |
| K-021 | Sumber kanonik CSV dipilih eksplisit | 2 | Draf |
| K-022 | Panel 38 provinsi, 16 sel `belum_disurvei` tidak diimputasi | 2 | Draf |
| K-023 | Satuan per kolom; nilai asli tidak diubah; log sebagai kolom turunan | 2 | Draf |
| K-024 | Upah riil dengan IHK bersumber (atau "belum dihitung") | 2 | Draf; tergantung ketersediaan IHK |

> Pemetaan K-012 → K-014 ke isi baris mengikuti urutan penambahan baris pada `_draf_log` Sprint 1 (`tambah(...)` dipanggil tiga kali dari `KODE_LOG_MULAI = 12`). Panduan hanya menyatakan bahwa K-012..K-014 dipakai Sprint 1.

### 4.5 Ringkasan status

| Kategori | Butir |
| :-- | :-- |
| **Selesai dan terbukti** | Silver BPS + ILOSTAT (2.265 baris, 4 seri, 121 rincian); `ilostat.py` dan `__init__.py` Silver; log K-012..K-014; `metrics.json` Sprint 1; `katalog.py` ada |
| **Diminta/disediakan, hasil tidak terdokumentasi** | `cek.py` (Silver), `cek_ilo.py` (keluaran penuh), `cek_katalog.py`, hasil `katalog.py`, `docs/katalog_seri.csv`, K-015.., dokumen pendamping, seluruh keluaran Sprint 2 |
| **Rencana/antisipasi** | Tabel pemecahan masalah Sprint 1, katalog, dan Sprint 2; IHK dan upah riil; pengiriman Papan Tim; pencocokan definisi `rincian_dienkode` dan `baris_gold` dengan dosen |

---

## 5. Refleksi Perkembangan

### 5.1 Peningkatan kompleksitas tugas

**Sprint 1** bersifat *menambah dan menjaga*: menambah satu sumber baru (ILOSTAT) ke Silver tanpa mengubah satu pun baris BPS. Kompleksitasnya terletak pada pemodelan data (dua dimensi dikodekan ke satu kolom tanpa kunci kembar, 84 + 36 kombinasi, 903 baris) dan pada pembuktian invarian (BPS tetap 1.362; `sel kosong` 16 dan `outlier` 24 tidak berubah).

**Jembatan katalog** bersifat *mengaudit*: katalog awal (`KASUS.md`) diperlakukan sebagai hipotesis yang diuji terhadap metadata mentah, besaran angka, dan `FREQ`, bukan dipercaya. Ini pergeseran dari "membuat" ke "membuktikan sumber".

**Sprint 2** bersifat *mentransformasi dengan akuntabilitas penuh*: dari Silver 2.265 baris menjadi panel 38 provinsi × tahun dengan enam aturan sel berurutan (2.265 → 1.584 → 681 → 681 → 681 → 662 → 678), upah riil yang bergantung pada data eksternal bersumber (IHK), dan keterlacakan tiap sel ke satu baris Silver (`silver_row_id`, `silver_berkas_raw`, `silver_sha256_raw`). Kompleksitasnya naik dari satu modul menjadi sistem: `deflator.py`, `panel.py`, `__init__.py`, `cek.py`, ditambah kontrak dengan tahap lain (`validasi` menerima kamus, `tabel_nasional.py` tetap dipanggil, panel lebar untuk SQL).

### 5.2 Keputusan teknis penting dan alasannya

| Keputusan | Alasan inti |
| :-- | :-- |
| Simpan semua kombinasi ILOSTAT di Silver; pilih rincian sebanding di Gold | Silver menyimpan fakta mentah; pemilihan adalah analitik (K-009 dan prinsip Medallion) |
| Tumpuk BPS dan ILOSTAT, tidak digabung nilainya | Gabungan lintas sumber bukan tugas Silver |
| Saring grid/uji silang/outlier ke BPS | `bandingkan_format` akan menghitung CSV ILOSTAT sebagai `hanya_csv`; outlier hanya bermakna untuk provinsi (K-006) |
| Urutkan Silver menurut kunci | Hasil deterministik; prasyarat `silver_row_id` stabil di Gold |
| Galat keras pada kunci kembar bernilai beda, kode wilayah asing, periode non-tahunan | Mencegah nilai tertimpa atau diratakan diam-diam |
| Satuan ILOSTAT dan `var2153` ditetapkan lewat bukti metadata + besaran angka | Satu satuan per seri dengan sumber tercatat |
| Panel panjang sebagai sumber kebenaran; lebar sebagai turunan | Setiap baris menunjuk satu baris Silver; satuan tidak berbagi kolom |
| CSV kanonik dipilih eksplisit sebelum K-018..K-020 | Deterministik dan keterlacakan stabil |
| Sel kosong Papua tetap menjadi baris `belum_disurvei` | K-008: tidak mengimputasi data yang tak pernah diamati |
| Upah riil kosong bila IHK tak bersumber (bukan diisi nominal) | K-009: indeks harga wajib bersumber |
| Tidak memanggil `simpan_log_keputusan`; log hanya berubah lewat draf yang diperiksa | Fungsi itu menghapus baris `gold` dan menulis ulang tanpa `id/tanggal/nim` |

### 5.3 Penyelesaian masalah

Masalah yang **teridentifikasi dan dianalisis** (bukan sekadar dijalankan): (1) dua `jalankan` di `src/gold/__init__.py` yang membuat panel tidak pernah ditulis; (2) fungsi `simpan_log_keputusan` yang merusak log; (3) `tambah_kolom_turunan_upah` yang menyesatkan; (4) pilihan CSV vs JSON yang tidak dijamin stabil; (5) NIM Zoland yang tertanam di kode lama; (6) potensi kontaminasi uji silang CSV vs JSON oleh berkas ILOSTAT; (7) perbedaan rentang validasi (5.000–100.000 vs 1.000–200.000). Pola pendekatannya konsisten: **gejala → penyebab pada kode → keputusan (ganti/tolak/pertahankan) → bukti penutup (angka, pemeriksa, atau log)**.

Batasan yang jujur: pada sumber yang tersedia, tidak ada sesi *debugging* bertahap yang benar-benar terjadi (tidak ada galat yang dilaporkan). Tabel pemecahan masalah di ketiga panduan adalah antisipasi dan karenanya ditandai [RENCANA], bukan ditulis seolah-olah dialami.

### 5.4 Peran saya dalam mengarahkan proses

Berdasarkan struktur panduan (yang selalu menyisakan keputusan, konfirmasi, dan verifikasi untuk mahasiswa), kontribusi yang direkonstruksi:

- **Menetapkan batas tanggung jawab**: `skema.py` tidak disentuh; galat `gold` milik saya, `validasi` ke Cerine; `aturan_gold.py` milik Bunga; `tabel_nasional.py` milik Yulia.
- **Menetapkan invarian yang harus bertahan**: BPS 1.362; 16 sel kosong; 24 outlier; kunci unik; sel terisi tertelusur; sel kosong cocok dengan laporan grid.
- **Menuntut bukti, bukan klaim**: angka `metrics.json` dari cetakan; satuan dari metadata mentah; aritmetika 382 + 280 = 662 dan 678 = 662 + 16 diperiksa sendiri.
- **Mempertanyakan dan mengoreksi**: alasan membuang nilai kosong, `raise` vs `keep="last"`, penyaringan grid ke BPS, urutan baris Silver, perlunya Langkah 0 dan pencatatannya sebagai K-021, bentuk panel panjang vs lebar, ketidakcocokan rentang validasi.
- **Menjaga integritas dokumentasi**: `AI_LOG.md` memuat verifikasi mandiri; log tidak ditulis otomatis; berkas sementara tidak di-commit.
- **Mengakui yang belum selesai**: definisi `rincian_dienkode` dan `baris_gold`, IHK bersumber, pengiriman Papan Tim, dan seluruh bukti eksekusi Sprint 2.

### 5.5 Keterbatasan dokumen ini

1. Percakapan adalah **rekonstruksi** atas panduan; ucapan "Saya" bukan kutipan asli.
2. Bukti hasil eksekusi Sprint 2 tidak ada; seluruh angka Sprint 2 adalah patokan panduan.
3. Isi `AI_LOG.md`, `data-dictionary.md`, catatan sprint, `docs/katalog_seri.csv`, keluaran `cek_*.py`, dan data IHK tidak tersedia, sehingga hanya statusnya yang dilaporkan.
4. Penempatan panduan katalog (di antara Sprint 1 dan 2) adalah kesimpulan dari dependensi isi, bukan pernyataan eksplisit sumber.

---

## 6. Lampiran: Pemeriksaan Silang terhadap Sumber

### 6.1 Cakupan terhadap berkas sumber

| Bagian sumber | Direpresentasikan di |
| :-- | :-- |
| Sprint 1 §1 kondisi + berkas | §2.1 |
| Sprint 1 §2 cara rincian disimpan | §2.2 |
| Sprint 1 §3 asumsi + catatan jujur | §2.3 |
| Sprint 1 §4 `cek_ilo.py` | §2.4 |
| Sprint 1 §5 `ilostat.py` | §2.5 |
| Sprint 1 §6 `__init__.py` + tabel perbedaan | §2.6 |
| Sprint 1 §7 `cek.py` | §2.7 |
| Sprint 1 §8 eksekusi + §11 pemecahan masalah | §2.8 |
| Sprint 1 §9 `metrics.json` | §2.9 |
| Sprint 1 §10 dokumentasi | §2.10 |
| Sprint 1 §12 checklist | §2.11 |
| Katalog §1 (katalog awal, tabel keputusan, periode) | §2B.1 |
| Katalog §2–3 (langkah, `cek_katalog.py`, alternatif PowerShell) | §2B.2 |
| Katalog §4 (`katalog.py`, tabel yang diubah) | §2B.3 |
| Katalog §5 (pemeriksa, tabel pesan) | §2B.4 |
| Katalog §6 (log, dokumentasi, commit) | §2B.5 |
| Katalog §7–8 (pemecahan masalah, checklist) | §2B.6 |
| Sprint 2 §1 kondisi + berkas | §3.1 |
| Sprint 2 §2.1 aturan sel + Langkah 0 | §3.2 |
| Sprint 2 §2.2–2.3 desain, kolom, keluaran | §3.3 |
| Sprint 2 §3 asumsi + catatan jujur | §3.4 |
| Sprint 2 §4 IHK | §3.5 |
| Sprint 2 §5 `deflator.py` | §3.6 |
| Sprint 2 §6 `panel.py` | §3.7 |
| Sprint 2 §7 `__init__.py` Gold + draf log K-021..K-024 | §3.8 |
| Sprint 2 §8 `cek.py` | §3.9 |
| Sprint 2 §9 eksekusi + penelusuran manual | §3.10 |
| Sprint 2 §10 `metrics.json` + commit | §3.11 |
| Sprint 2 §11 dokumentasi + koordinasi | §3.12 |
| Sprint 2 §12 pemecahan masalah | §3.13 |
| Sprint 2 §13 checklist | §3.14 |
| Konteks proyek (identitas, tim, arsitektur, K-001..K-011, temuan profil, peta jalan, aturan dokumen) | §1 |

### 6.2 Hal yang sengaja tidak diklaim

- Isi keluaran `cek_ilo.py`, `cek_katalog.py`, `python -m src.silver.cek`, `python -m src.gold.cek`, dan cetakan `pipeline.py`.
- Nilai IHK, tahun dasar yang akhirnya dipakai, dan sumber tabel BPS-nya.
- Angka akhir `baris_gold`, `seri_panel`, dan jumlah sel upah riil terisi sebagai hasil eksekusi.
- Isi `K-015` s.d. `K-017` dan keberadaan koreksi kode SDG.
- Balasan Yulia, Cerine, dan Bunga atas koordinasi.
- Hasil pencocokan definisi `rincian_dienkode` dan `baris_gold` dengan dosen.
- Pengiriman bukti dari Papan Tim.

### 6.3 Ketidakkonsistenan antarsumber yang ditemukan

| Hal | Sumber A | Sumber B | Penanganan |
| :-- | :-- | :-- | :-- |
| Rentang upah validasi | Konteks Tahap 8: `5.000 ≤ nilai ≤ 100.000` | Katalog/Sprint 2: `BATAS_WAJAR` `1.000–200.000` | Dicatat sebagai pertanyaan koordinasi ke Cerine (§3.12) |
| Format log | Draf Sprint 1/katalog: 9 kolom | Draf Sprint 2: 13 kolom | Dicatat di §3.8; cocokkan header log sebelum menempel |
| Awalan nama berkas vs kronologi | `1_8_3` (katalog) < `1_9_2` (Sprint 1) | Isi katalog merujuk output Sprint 1 | Urutan mengikuti dependensi isi |
| Nama kolom panel Gold | Konteks §3.3 dan §9: `upah_per_jam_nominal` / `upah_nominal_per_jam`, `upah_per_jam_riil` / `upah_riil_per_jam`, `proporsi_informal_persen` (rencana, wide format, `wilayah_kode, nama_wilayah, periode`) | Sprint 2 §2.2: `upah_nominal_rp_jam`, `upah_riil_rp_jam`, `informal_persen` (panel panjang; lebar sebagai turunan) | Nama final mengikuti Sprint 2; konteks memuat tiga variasi nama untuk besaran yang sama, jadi nama kolom final perlu diinformasikan ke Yulia dan Cerine (§3.12) |
| Bentuk panel Gold | Konteks §3.3/§9: format lebar sebagai keluaran Gold | Sprint 2 §2.2: panjang sebagai sumber kebenaran, lebar turunan | Diputuskan di §3.3; kedua bentuk ditulis |
| Jalur metrik | Konteks §4: `results/<NIM>/metrics.json` per anggota | Sprint 1–2: `results/124450102/metrics.json` | Sama; hanya notasi |
| Nama aturan panel | Sprint 2 §9 menyebut `rincian_sebanding_panel`, `prioritas_jenis_periode`, `satu_nilai_per_sel_snapshot` | Sprint 2 §2.1 menyebut K-018/K-019/K-020 | Dipetakan berurutan sebagai K-018 → K-019 → K-020 |

*Akhir dokumen rekonstruksi.*
