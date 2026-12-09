# Perbandingan `log-keputusan.csv`: Capstone vs Kunci Jawaban (K12-Upah)

Dokumen ini membandingkan pencatatan keputusan metodologi (*decision log*) pada **`capstone-data-wrangling/log-keputusan.csv`** (tugas kelompok) dengan **`k12-upah-informalitas-s1/sprint-1/log-keputusan.csv`** (kunci jawaban Sprint 1).

---

## 1. Ringkasan Eksekutif

| Indikator | Capstone (`capstone-data-wrangling`) | Kunci Jawaban (`k12-upah-informalitas-s1`) |
| :--- | :--- | :--- |
| **Jumlah Keputusan** | **17 Entri** (`K-001` s.d. `K-017`) | **14 Entri** (`K-001` s.d. `K-014`) |
| **Penyusun (NIM)** | Multi-kontributor (Kolaborasi 3 anggota tim: `124450065`, `124450097`, `124450102`). | Satu identitas baku (`kunci`). |
| **Kategori Tahap** | Didominasi label `silver` (13 entri), `ekstraksi` (1), `integrasi` (2). | Lebih rinci: `sprint0` (1), `ekstraksi` (1), `silver` (1), `pembersihan` (4), `transformasi` (4), `integrasi` (3). |
| **Gaya Penulisan** | Naratif, panjang, menyertakan angka uji empiris (mis. *"uji silang 681 kunci CSV vs JSON"*). | Padat (*dense*), ringkas, langsung pada prinsip domain data wrangling dan dampak barisnya. |
| **Cakupan Tahapan** | Lebih fokus pada pembersihan dan penyeragaman layer Silver (Sprint 1). | Mencakup hingga keputusan arsitektur penyimpanan (DuckDB) dan persiapan Gold (Sprint 2). |

---

## 2. Pemetaan dan Perbandingan Keputusan per Topik

### A. Penanganan Wilayah dan Pemekaran Provinsi
* **Capstone (`K-001`):**
  * *Keputusan:* Memetakan ke susunan 38 provinsi 2025 (kode 2 digit BPS $\times$ 100 dan 9999 untuk Indonesia). Provinsi induk dibiarkan apa adanya tanpa menggabungkan provinsi pemekaran.
  * *Dampak baris:* `0`.
* **K12-Upah (`K-001` & `K-009`):**
  * *Keputusan (`K-001`):* Menetapkan wilayah kode yang sama, namun secara eksplisit mendefinisikan konsep **`batas_lama`**, yaitu angka provinsi induk dihitung memiliki batas lama hanya sebelum provinsi pemekaran terbit pertama kali. Dampak baris dihitung `52`.
  * *Keputusan Tambahan (`K-009`):* Perubahan nilai provinsi induk saat pemekaran terbit diklasifikasikan sebagai **`patahan_wilayah`**, bukan outlier statistik.

---

### B. Format Sumber BPS (CSV vs JSON) & Multi-Snapshot
* **Capstone (`K-002`, `K-005`, `K-010`):**
  * *Keputusan:* Membaca CSV dan JSON BPS. Keduanya disimpan di Silver, namun CSV dipilih sebagai sumber kanonik untuk analisis grid dan penanda ekstrem. JSON dijadikan uji silang.
  * *Alasan:* Uji silang pada 681 kunci menunjukkan 0 perbedaan angka.
* **K12-Upah (`K-002`):**
  * *Keputusan:* JSON BPS dan CSV SDMX ILOSTAT dibaca utuh; DSD digunakan untuk definisi dan klasifikasi. Pada modul Python (`bangun.pilih_snapshot`), K12 membandingkan snapshot antar-tanggal unduh secara otomatis (`reports/snapshot-bps.csv`).

---

### C. Normalisasi & Encoding Rincian (Dimensi) ILOSTAT
* **Capstone (`K-012`):**
  * *Keputusan:* Menyimpan seluruh kombinasi dimensi ILOSTAT di kolom `rincian` (huruf kecil disambung underscore `_`) dan mempertahankan kolom dimensi mentah terpisah (`dim_sex`, `dim_ocu`, `dim_eco`). Pemilihan rincian yang setara dengan BPS ditunda ke Gold.
  * *Alternatif Ditolak:* Hanya menyimpan kombinasi `SEX_T` + total.
* **K12-Upah (`K-005` & `K-006`):**
  * *Keputusan (`K-005`):* Menerapkan standardisasi semantik berbasis kamus: `jenis_kelamin=MALE/FEMALE, jabatan=<klasifikasi>_<kode>, sektor=<klasifikasi>_<kode>`.
  * *Keputusan (`K-006`):* Menetapkan `OCU_SKILL_TOTAL` dan `ECO_SECTOR_TOTAL` sebagai total utama (diubah menjadi string `"total"`). Total dari klasifikasi lain (seperti `ECO_AGGREGATE_TOTAL`, `OCU_ISCO08_TOTAL`) tetap dijadikan rincian dan diuji kesamaan nilainya agar tidak terjadi kunci kembar (*duplicate primary key*).
  * *Dampak:* Kunci jawaban menyelesaikan inkonsistensi struktur dimensi di tingkat Silver, sehingga layer Gold tidak perlu melakukan parsing string manual.

---

### D. Satuan dan Kode SDG
* **Capstone (`K-015`, `K-016`, `K-017`):**
  * Menetapkan `rupiah_per_jam` untuk upah ILO (`SDG_0851_SEX_OCU_NB`) berdasarkan `UNIT_MEASURE=LC` dan `NOTE_INDICATOR='IDR'` (Dampak: 687 baris).
  * Menetapkan `persen` untuk informalitas ILO (`SDG_0831_SEX_ECO_RT`) berdasarkan `UNIT_MEASURE=PT` (Dampak: 216 baris).
  * Mempertahankan kode SDG 8.5.1 dan 8.3.1.
* **K12-Upah (`K-007`, `K-008`):**
  * Keputusan serupa: `var1172` dan upah ILO nominal bersatuan `rupiah_per_jam` (tidak dideflasi di Silver).
  * Koreksi satuan `var2153` dari `tidak_ada` $\rightarrow$ `persen` (Dampak: 288 baris).

---

### E. Penanganan Anomali, Outlier, dan Patahan Seri
* **Capstone (`K-007`, `K-011`, `K-013`):**
  * *Keputusan:* Calon anomali dikelompokkan menjadi 24 outlier asli (ditandai di kolom `outlier_ekstrem` via IQR 1.5x dengan log-transformasi pada upah), 1 patahan seri ILOSTAT 2021 (`OBS_STATUS=B`), dan 0 galat input. Tidak ada nilai yang dihapus atau di-winsorize.
* **K12-Upah (`K-003`, `K-004`, `K-012`):**
  * *Keputusan (`K-004`):* Calon anomali diuji dalam 3 arah (ke bawah/antarprovinsi, pada perubahan antartahun, dan ke samping/time-series).
  * *Keputusan (`K-012`):* Menetapkan bahwa angka BPS 2015–2019 yang mengalami perubahan penimbang dicatat di **cakupan metadata**, bukan dianggap sebagai patahan seri (karena `var.note` BPS menyebut revisi tersebut justru membuat angka sebanding).

---

### F. Penyimpanan dan Integrasi Lanjut (Gold Readiness)
* **Capstone (`K-003`, `K-004`, `K-009`):**
  * Merumuskan kandidat pasangan pembanding P1 (Upah BPS vs ILO) dan P2 (Informalitas BPS vs ILO).
  * Menunda deflasi inflasi upah ke layer Gold sebagai kolom terpisah dengan indeks harga ber-provenans.
* **K12-Upah (`K-011`, `K-013`, `K-014`):**
  * *Keputusan Arsitektur (`K-013`):* Memilih **DuckDB** (`data/gold/gudang.duckdb`) sebagai storage engine dengan *primary key*, *check constraints*, dan *foreign key* ke tabel seri (mengalahkan alternatif SQLite / PostgreSQL).
  * *Keputusan Metodologi (`K-014`):* Menegaskan bahwa perbedaan persentase informalitas antara BPS ($\pm 58\%$) dan ILO ($\pm 80\%$) adalah **selisih definisi operasional**, bukan galat data, sehingga kedua seri tidak boleh dipaksakan sama.

---

## 3. Matriks Perbandingan Entri Lengkap

| No | Topik Keputusan | Entri Capstone | Entri K12-Upah | Perbedaan Konseptual |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Skema Provinsi 2025** | `K-001` | `K-001`, `K-009` | K12 menambahkan aturan formal `batas_lama` dan penanda `patahan_wilayah`. |
| 2 | **Audit Multi-Format BPS** | `K-002`, `K-005` | `K-002` | Capstone menyimpan CSV dan JSON di Silver; K12 langsung memilih snapshot terbaru via pipeline. |
| 3 | **Penetapan Pasangan P1 & P2** | `K-003`, `K-004` | `K-011`, `K-014` | K12 mempertegas analisis selisih metodologi vs selisih definisi. |
| 4 | **Perlakuan Kode 9999 (Nasional)** | `K-006`, `K-014` | `K-001` | Kedua belah pihak sepakat memisahkan agregat nasional dari grid kuartil provinsi. |
| 5 | **Deteksi Outlier & Patahan** | `K-007`, `K-011`, `K-013` | `K-003`, `K-004` | Capstone menggunakan flag kolom; K12 menggunakan profiling 3 arah dan pencatatan laporan. |
| 6 | **Sel Kosong Papua Baru** | `K-008` | `K-010` | Capstone melabeli 16 sel kosong; K12 memperlakukan tahun sebelum seri terbit di luar grid. |
| 7 | **Upah Nominal vs Riil** | `K-009` | `K-007` | Sama-sama mempertahankan nilai nominal di Silver dan menunda deflasi ke Gold. |
| 8 | **Encoding Dimensi ILOSTAT** | `K-012` | `K-005`, `K-006` | Capstone menggabungkan string mentah; K12 melakukan resolusi semantik dan normalisasi ke `"total"`. |
| 9 | **Penetapan Satuan Seri** | `K-015`, `K-016` | `K-008` | Keduanya sepakat: upah = `rupiah_per_jam`, informalitas = `persen`. |
| 10 | **Storage Engine Gold** | *(Belum tercatat)* | `K-013` | K12 sudah mencatat keputusan penggunaan DuckDB untuk layer Gold. |

---

## 4. Pelajaran yang Dapat Diambil untuk Capstone

1. **Kelengkapan Taksonomi Tahap:**  
   Gunakan label tahap yang lebih spesifik (`pembersihan`, `transformasi`, `integrasi`) daripada melabeli hampir semuanya dengan `silver`.
2. **Kalkulasi Dampak Baris (`dampak_baris`):**  
   Pada beberapa entri Capstone, dampak baris diisi `0`. Mengadopsi cara K12 (menghitung jumlah baris data yang terpengaruh oleh keputusan tersebut, misal jumlah baris yang satuannya dikoreksi atau baris berstatus B) membuat log keputusan lebih kuantitatif.
3. **Dokumentasikan Catatan Metodologi:**  
   Catat keputusan revisi penimbang Sakernas 2015–2019 dan selisih definisi informalitas BPS vs ILO di log keputusan Anda untuk memperkuat justifikasi analitis saat sidang/presentasi capstone.
