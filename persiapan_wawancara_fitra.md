# Persiapan Wawancara Tubes: Fitra (NIM 124450102)

**Komponen:** Transformasi & Panel (Silver → Gold, Tahap 4) · **Peran tambahan:** Integrator Sistem
**Kasus:** 12 — Upah dan Pekerjaan Informal (SDG 8) · Capstone Data Wrangling, Sains Data ITERA
**Dasar:** `percakapan_claude.md` (rekonstruksi percakapan, bukan transkrip)

---

## 0. Baca ini dulu

1. **Kalimat "Saya" di sumber adalah rekonstruksi.** Jangan hafal sebagai naskah. Jawablah dengan pemahaman sendiri, lalu cocokkan dengan repo Anda.
2. **Angka Sprint 2 (678, 662, 16, 382, 280, 390) adalah patokan dari panduan, bukan hasil yang terbukti.** Sumber tidak memuat keluaran eksekusi Sprint 2. Jangan menyebutnya sebagai hasil sebelum Anda sendiri menjalankan `pipeline.py` dan melihat cetakannya.
3. **Angka Sprint 1 (4 seri, 121 rincian, 2.265 baris Silver)** tercatat sebagai dari cetakan Anda di sumber. Tetap jalankan ulang sebelum wawancara untuk memastikan.
4. Tanda `[TIDAK ADA DI SUMBER]` berarti informasi itu tidak tercatat di berkas. Isi dari pengalaman Anda, atau katakan terus terang bahwa Anda belum memeriksanya.
5. **Aturan utama:** kalau ditanya sesuatu yang belum Anda jalankan, katakan "belum saya jalankan, ini rencana saya." Itu lebih kuat daripada jawaban yang terdengar pasti tetapi tidak bisa dibuktikan.

---

## 1. Pitch 30 detik

> Saya memegang tahap Silver ke Gold. Silver menggabungkan BPS dan ILOSTAT tanpa menggabungkan nilainya, lalu Gold membentuk panel 38 provinsi × tahun untuk dua indikator SDG 8: upah rata-rata per jam dan proporsi informal. Setiap sel Gold bisa ditelusuri ke satu baris Silver lewat `silver_row_id`, dan sel yang belum disurvei dibiarkan kosong tanpa diimputasi. Upah riil saya hitung dengan IHK bersumber, dan kalau IHK belum ada, kolomnya dibiarkan kosong, bukan diisi nominal. Verifikasi saya ada di `src/gold/cek.py`, yang memeriksa kunci, satuan, keterlacakan, dan sel kosong.

---

## 2. Peta tanggung jawab

| Bagian | Pemilik | Yang harus Anda tahu |
| :-- | :-- | :-- |
| Ekstraksi, lineage `_berkas_raw` / `_sha256_raw`, `MANIFEST.csv` | Zoland | Tahap 1. Saya tidak mengubahnya. |
| Profil, pembersihan, `aturan_gold.py` (K-018 s.d. K-020) | Bunga | Saya memakai fungsinya apa adanya, tidak mengedit isinya. |
| `src/common/skema.py` (gerbang skema) | Starter | Tidak boleh diubah. |
| `src/gold/` (panel, deflator, `__init__`, cek) | **Saya** | Galat `gold` adalah tanggung jawab saya. |
| Validasi Pandera, dokumentasi | Cerine | Galat `validasi` dikoordinasikan dengan dia. |
| SQLite, `tabel_nasional.py` (Tahap 6) | Yulia | Tetap dipanggil dari `jalankan` Gold. |

---

## 3. Angka yang perlu dihafal, beserta statusnya

| Angka | Arti | Status |
| :-- | :-- | :-- |
| 1.362 | Baris BPS di Silver (681 kunci × CSV dan JSON) | Invarian Sprint 1; tidak boleh berubah |
| 903 | Baris ILOSTAT di Silver | Dari cetakan Sprint 1 |
| 2.265 | Baris Silver total (1.362 + 903) | Dari cetakan Sprint 1 |
| 4 | Seri unik di Silver (2 BPS + 2 ILOSTAT) | Dari cetakan Sprint 1 |
| 121 | Rincian unik = 1 (`total`) + 84 (SEX×OCU) + 36 (SEX×ECO) | Dari cetakan Sprint 1; definisinya **belum dicocokkan dosen** |
| 39 | Wilayah (38 provinsi + `9999`) | Tetap |
| 1.584 | Silver setelah hanya CSV (2.265 − 681 JSON) | Patokan Sprint 2 |
| 681 | Setelah rincian `total` saja (K-018 membuang 903 ILOSTAT) | Patokan Sprint 2 |
| 19 | Baris nasional `9999` yang dikeluarkan dari panel (11 upah + 8 informal) | Patokan (K-006) |
| 662 | Sel terisi (382 upah + 280 informal) | Patokan; cocok secara aritmetika dengan `kelengkapan_panel.csv` |
| 16 | Sel kosong pemekaran Papua 2022–2023 (8 per seri) | Patokan (K-008) |
| 678 | Baris panel panjang (662 + 16) | Patokan; definisi `baris_gold` **belum dicocokkan dosen** |
| 390 | Baris panel lebar untuk upah (374 + 16 sel kosong) | Patokan |
| 24 | Outlier ekstrem BPS (ditandai, tidak dihapus) | Dari cetakan Sprint 1 (sel kosong dan outlier tidak berubah) |
| 1,202 | Skewness upah BPS | Dari konteks profil |
| 2022 | Tahun dasar IHK (`TAHUN_DASAR`) | Default; konstanta yang bisa diubah |
| 1,5× IQR | Batas outlier pada logaritma upah | K-007 |
| K-001 … K-024 | Keputusan tercatat | K-015 s.d. K-017 **isinya tidak ada di sumber**; periksa log Anda |

**Cara menghitung 678 secara mandiri:** upah 34 provinsi × 11 tahun = 374, ditambah 4 provinsi pemekaran × 4 tahun (2022–2025) = 16, jadi 390. Informal 34 × 8 = 272, ditambah 16 = 288. Total 390 + 288 = 678. Terisi: 382 + 280 = 662. Kosong: 8 + 8 = 16.

---

## 4. Jawaban per pertanyaan

### A. Komponen saya dan keputusan teknis

**1. Tunjukkan satu commit di folder komponen Anda dan jelaskan apa yang berubah.**

Pilih commit Sprint 2, karena ia ada di `src/gold/`. Ambil hash dari `git log --oneline -- src/gold/` di repo Anda, jangan dari dokumen ini.

Pesan commit yang tercatat di sumber: *"Sprint 2: panel Gold provinsi x periode x indikator (var1172, var2153), satuan per kolom, keterlacakan ke Silver"*.

Yang berubah:
- `src/gold/__init__.py`: dua fungsi `jalankan` yang menimpa satu sama lain diganti menjadi satu. Versi lama tidak pernah menulis panel. Versi baru menulis panel panjang dan lebar, tetap memanggil `bangun_tabel_nasional_gold()`, mengembalikan kamus untuk `validasi`, dan hanya mencetak draf log.
- `src/gold/panel.py` (baru): seleksi dengan aturan K-018 s.d. K-020, grid sel yang diharapkan berdasarkan tahun berdiri provinsi, satu kolom nilai per satuan, dan `silver_row_id` untuk keterlacakan.
- `src/gold/deflator.py` (baru): membaca IHK, merebase setiap wilayah ke tahun dasar, dan menghitung `upah_riil_rp_jam`.
- `src/gold/cek.py` (baru): pemeriksa mandiri yang tidak mengubah data.
- `data/ref/ihk_tahunan.csv` hanya di-commit kalau IHK sudah ada. `[TIDAK ADA DI SUMBER: apakah berkas ini sudah ada di repo Anda]`.

Yang tidak dilakukan: tidak memanggil `simpan_log_keputusan` (karena fungsi itu menghapus baris `gold` di log) dan tidak memakai `tambah_kolom_turunan_upah` (karena upah riil berisi nilai nominal).

**2. Apa satu keputusan desain di komponen Anda yang bisa salah? Bagaimana mengujinya?**

Jawaban yang paling defensif: **upah riil untuk provinsi tanpa IHK sendiri memakai IHK nasional (`9999`)**, dan kolom `ihk_cakupan = nasional` menandainya.

Mengapa bisa salah: harga antarprovinsi tidak selalu bergerak bersama. Empat provinsi pemekaran hampir pasti tidak punya deretan IHK sendiri untuk 2024–2025, dan itu dugaan saya, bukan fakta dari sumber. Kalau dugaan itu salah, upah riil provinsi-provinsi itu bisa menyesatkan.

Cara menguji:
- Hitung berapa sel dengan `ihk_cakupan = nasional` (`df.ihk_cakupan.value_counts()`).
- Bandingkan ranking provinsi pada tahun yang sama, nominal dan riil. Kalau ranking berubah banyak, proksi nasional berpengaruh.
- Kalau IHK provinsi tersedia untuk sebagian provinsi, bandingkan deflator nasional dan provinsi di provinsi yang punya keduanya.
- Alternatif yang saya tolak: membiarkan upah riil kosong untuk semua provinsi tanpa IHK sendiri. Itu lebih aman tetapi membuat panel kehilangan banyak sel.

`[BELUM DIUJI]` Saya belum menjalankan uji sensitivitas ini.

**3. Ceritakan satu kegagalan (eksperimen, bug, atau pendekatan yang dibuang) dan pelajarannya.**

Catatan jujur: dokumen tidak mencatat sesi debugging yang benar-benar terjadi. Yang tercatat adalah temuan saat membaca kode Gold yang sudah ada. Ceritakan sebagai temuan dari membaca kode, jangan sebagai galat yang Anda alami sendiri kecuali memang begitu.

Temuan: `python pipeline.py` berjalan tanpa error, tetapi `panel_provinsi_sdg8.parquet` tidak pernah terbentuk. Yang ada hanya `panel.parquet` sisa kode lama. Penyebabnya: ada dua fungsi `jalankan` di `src/gold/__init__.py`, dan yang kedua menimpa yang pertama, sehingga argumen `silver` diabaikan.

Temuan kedua yang lebih berbahaya: `simpan_log_keputusan` menghapus semua baris `tahap == gold` di `log-keputusan.csv` lalu menulis ulang tanpa `id`, `tanggal`, `nim`. Kalau dipanggil, K-018 s.d. K-020 (hasil kerja Bunga) bisa hilang.

Pelajaran:
- "Tidak error" bukan bukti. Periksa bahwa file keluarannya benar-benar ada dan isinya sesuai.
- Sebelum memanggil fungsi yang menulis ke artefak bersama (log), baca dulu apa yang dihapus atau ditulis ulang.
- Log hanya berubah lewat draf yang Anda periksa dan tempel sendiri.

Pendekatan yang dibuang: `tambah_kolom_turunan_upah`, karena mengisi `upah_riil` dengan nilai nominal. Itu salah secara substansi dan bertentangan dengan K-009.

**4. Ubah satu parameter kecil pada komponenmu sekarang dan jalankan. Apa yang kamu harapkan terjadi?**

Parameter yang disarankan: `TAHUN_DASAR` di `src/gold/deflator.py`, dari `2022` menjadi `2015`.

Prediksi saya (verifikasi setelah menjalankan):
- Kolom nominal (`upah_nominal_rp_jam`) tidak berubah sama sekali.
- Untuk setiap baris, `upah_riil_baru = upah_riil_lama × (IHK_2015 / IHK_2022)`. Faktornya sama untuk semua tahun dan wilayah yang memakai IHK nasional yang sama.
- Pada tahun 2015, upah riil sama dengan nominal, karena harga konstan tahun dasar.
- `log_upah_riil` bergeser sebesar konstanta `ln(IHK_2015 / IHK_2022)`.
- Urutan provinsi di setiap tahun tidak berubah, karena faktornya sama untuk semua provinsi.
- Jumlah baris (678, 662, 16) tidak berubah, karena grid tidak bergantung pada tahun dasar.

Cara menjalankan:
```bash
# ubah TAHUN_DASAR = 2015 di src/gold/deflator.py, lalu:
python pipeline.py
python -m src.gold.cek
# kembalikan ke 2022 setelah selesai, dan jalankan ulang
```

Catatan: perubahan ini hanya terlihat kalau `data/ref/ihk_tahunan.csv` sudah ada dan memuat tahun 2015. Kalau belum, upah riil tetap kosong dan tidak ada yang berubah. Juga, `cek.py` tidak memeriksa nilai riil terhadap perhitungan manual, jadi verifikasi nilainya dengan tangan.

`[BELUM DIJALANKAN]` Ini prediksi, bukan hasil.

**5. Bagaimana rekan setimmu membuat komponennya? Apa bedanya dengan milikmu?**

- **Zoland (ekstraksi):** membaca BPS dan ILOSTAT, membawa `_berkas_raw` dan `_sha256_raw` dari tahap pertama, dan menyediakan `MANIFEST.csv`. Bedanya: ia menyiapkan dasar data dan lineage, sedangkan saya membangun dari Silver ke panel.
- **Bunga (profil dan pembersihan):** menulis `aturan_gold.py` dengan tiga fungsi pemilih (rincian, periode, snapshot) yang mengikuti K-018 s.d. K-020. Bedanya: aturannya berbentuk fungsi pemilihan baris. Saya memakainya apa adanya dan menambahkan satu langkah di depannya (hanya CSV).
- **Cerine (validasi):** skema Pandera dan rentang nilai. Bedanya: ia memeriksa nilai dengan batas yang lebih ketat; saya memeriksa invarian panel dan keterlacakan.
- **Yulia (integrasi):** SQLite dan `tabel_nasional.py`. Bedanya: ia membandingkan BPS dengan ILOSTAT di level nasional; saya bekerja di level provinsi.

Yang bisa saya bedakan dari pekerjaan saya: saya membangun penghubung dan bukti (panel, deflator, pemeriksa keterlacakan), bukan fungsi aturan. `[SUMBER TERBATAS]` Saya hanya tahu bagian rekan yang tercatat di dokumen. Kalau ditanya detail implementasi mereka, sebut bahwa Anda hanya membaca antarmukanya.

**6. Angka hasil di berkas hasilmu: dari run yang mana, seed berapa, berapa lama?**

- **Run:** angka Sprint 1 (`seri_silver=4`, `rincian_dienkode=121`, `baris_silver=2265`) dicatat sebagai salinan dari cetakan `pipeline.py` di mesin saya. Run mana persisnya: `[TIDAK ADA DI SUMBER]`. Cek timestamp `metrics.json` dan `git log` untuk commit yang memuatnya.
- **Seed:** `metrics.json` memuat field `seed`. Nilai seed tidak tercatat di sumber. Lihat isi berkas Anda. Kode yang saya lihat mengurutkan data secara deterministik, dan tidak ada sampling, tetapi jangan klaim determinisme tanpa menjalankan dua kali dan membandingkan `data_hash` atau isi Parquet.
- **Berapa lama:** `[TIDAK ADA DI SUMBER]`. Ukur sendiri:
  ```bash
  # PowerShell
  Measure-Command { python pipeline.py }
  # Bash
  time python pipeline.py
  ```

**7. Apa yang ada di AI_LOG tim untuk bagianmu? Bagian mana dari keluaran AI yang kamu ubah, dan mengapa?**

Isi `AI_LOG.md` tidak ada di sumber. Yang tercatat sebagai verifikasi saya:
- Nama kolom dan nilai metadata satu-nilai dari `cek_ilo.py` (`UNIT_MEASURE=LC` dengan `NOTE_INDICATOR=IDR`; `UNIT_MEASURE=PT` dengan `UNIT_MEASURE_TYPE=RT`).
- Angka `rincian_dienkode` yang saya turunkan sendiri sebagai 1 + 84 + 36 = 121, dan dicatat sebagai asumsi.
- Invarian BPS = 1.362.
- Angka 678 dicocokkan dengan `kelengkapan_panel.csv` (382 + 280 + 16).
- Uji manual satu sel DKI Jakarta 2023.
- Status IHK: sumber dan tahun dasar, atau ditunda.

Yang saya ubah dari keluaran AI, dalam bentuk keputusan (bukan baris kode, karena sumber tidak mencatat saya menulis ulang kode AI):
- Menolak `simpan_log_keputusan` dan `tambah_kolom_turunan_upah`.
- Mengubah `_draf_log` agar hanya memuat keputusan baru ILOSTAT (supaya K-005 s.d. K-010 tidak digandakan).
- Mengajukan langkah 0 (CSV kanonik) dicatat sebagai K-021, bukan dibiarkan menumpang di K-018 s.d. K-020.
- Menolak mengisi IHK dari ingatan.
- Menganggap `rincian_dienkode` dan `baris_gold` asumsi, belum final.

Peringatan: jangan mengklaim sudah mengedit baris kode tertentu kalau Anda tidak melakukannya. Itu pertanyaan yang sering dicek.

**8. Jika seorang anggota menghilang di Sprint 2, apa yang tim lakukan menurut Kontrak Tim kalian?**

`[TIDAK ADA DI SUMBER]` Kontrak Tim tidak termuat dalam dokumen ini. Baca dulu dokumennya sebelum wawancara. Jawaban sementara berdasarkan struktur tanggung jawab yang ada:
- Komponen Silver dan IHK saya bergantung pada keluaran Zoland dan Bunga. Kalau salah satu hilang, saya tidak boleh mengambil alih berkasnya secara diam-diam.
- `jalankan` Gold memanggil `bangun_tabel_nasional_gold()` milik Yulia. Kalau modul itu hilang, pipeline gagal, dan saya harus mengoordinasikan perbaikannya.
- Koordinator tim (Zoland) adalah titik komunikasi pertama.

Sampaikan ini sebagai usulan, dan tegaskan bahwa aturan resminya ada di kontrak.

**9. Perintah apa yang mereproduksi seluruh hasil tim? Pernah dijalankan dari nol di mesin lain?**

Perintah dari sumber:
```bash
git clone <repo>
cd capstone-data-wrangling
python unduh_data.py --kasus 12
pip install -r requirements.txt
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
python -m src.silver.cek
python -m src.gold.cek
```

Status: `[BELUM TERBUKTI]` Sumber tidak mencatat bahwa pipeline pernah dijalankan dari nol di mesin lain. Sebelum wawancara, lakukan ini sendiri di folder baru, lalu katakan hasilnya. Kalau belum, katakan belum.

Hal yang perlu diperhatikan:
- `unduh_data.py` memerlukan internet dan memakai tanggal snapshot (BPS `2026-10-17`, ILOSTAT `2026-10-20`).
- `data/ref/ihk_tahunan.csv` tidak otomatis ada. Kalau tidak di-commit, reproduksi dari nol menghasilkan upah riil kosong, dan pipeline tetap jalan dengan peringatan.

**10. Apa pull request yang kamu review untuk rekanmu? Apa yang kamu komentari?**

`[TIDAK ADA DI SUMBER]` Tidak ada PR yang tercatat secara eksplisit. Satu tinjauan yang tercatat sebagai saran: untuk `pilih_periode_panel` di `aturan_gold.py` (milik Bunga), saya mengusulkan `sort_values(..., kind="stable")` supaya pemilihan antara CSV dan JSON deterministik. Ia sifatnya opsional, dan sumber tidak mencatat apakah diterima. Pastikan dulu bahwa ini memang ada dalam bentuk PR atau komentar sebelum Anda menyebutnya sebagai review.

Kalau ada PR lain yang Anda review, jawab dengan pola: apa yang diubah, apa yang Anda periksa (misalnya menjalankan `cek.py`), dan satu komentar yang berdampak pada kode.

**11. Mengapa berkas di folder dosen tidak boleh diubah? Apa akibatnya untuk komparasi?**

"Folder dosen" yang dimaksud di sumber adalah `src/common/` (starter core, termasuk `skema.py`) dan `data/raw/` (Bronze, immutable dengan `MANIFEST.csv`).

Alasannya: gerbang `skema.py` adalah standar yang sama untuk semua tim. Kalau diubah, angka tim saya tidak lagi bisa dibandingkan dengan tim lain karena aturannya berbeda. Bronze dikunci dengan SHA-256 di `MANIFEST.csv`, sehingga perubahan berkas mentah langsung terdeteksi, dan tanpa itu tim lain tidak bisa mereproduksi hasil kita.

Akibat untuk komparasi: setiap angka (`seri_silver`, `baris_gold`, dan seterusnya) hanya berarti kalau dihitung dengan gerbang dan data yang sama.

**12. Dari protokol evaluasi tim, apa yang membuat perbandingan antar-komponen adil?**

Yang bisa saya rujuk dari sumber:
- Semua tim memakai data mentah yang sama, dikunci dengan `MANIFEST.csv` (`data_hash` di `metrics.json`).
- Setiap tahap melaporkan lima kunci metrik yang sama dalam `results/<NIM>/metrics.json`, dan angkanya dicetak oleh kode, bukan diketik.
- Gerbang skema starter dijalankan oleh semua tim dengan cara yang sama.
- Invarian yang dijaga: BPS 1.362, 16 sel kosong, 24 outlier.
- Setiap keputusan dicatat di log dengan nomor, sehingga perbedaan aturan bisa ditelusuri.

`[SUMBER TERBATAS]` Bagian protokol evaluasi lengkap ada di konteks proyek (bagian 4), yang tidak termuat di sini. Baca sebelum wawancara.

**13. Bagian mana dari laporan tim yang kamu tulis? Apa klaim utamanya dan apa buktinya?**

`[TIDAK ADA DI SUMBER]` Bagian laporan tidak tercatat. Dokumen yang saya tulis, sesuai sumber: `docs/data-dictionary.md` (kolom panel, satuan per kolom, `status_sel`, rumus upah riil), catatan sprint, dan `AI_LOG.md`.

Klaim utama yang bisa dibuktikan dari bagian saya: **panel Gold dapat dipakai untuk analisis upah riil dengan keterlacakan tiap sel ke baris Silver dan ke berkas mentahnya.** Buktinya:
- `python -m src.gold.cek` tanpa `GAGAL`.
- Penelusuran satu sel secara manual (DKI Jakarta 2023): nilai Gold sama dengan nilai Silver yang ditunjuk `silver_row_id`.
- Angka 678 sama dengan `kelengkapan_panel.csv`.

**14. Apa Definition of Done sprint terakhir, dan bagaimana tim tahu sudah memenuhinya?**

DoD Sprint 2 dari sumber:
1. `python pipeline.py` menulis panel Gold tanpa langkah tangan.
2. Kunci panel `(provinsi, periode, indikator)` tidak kembar.
3. Setiap sel Gold bisa ditelusuri ke baris Silver asalnya.
4. `results/124450102/metrics.json` diperbarui dengan `seri_panel` dan `baris_gold` beserta metrik Sprint 1, lalu di-commit dan dikirim dari Papan Tim.

Cara tahu sudah terpenuhi: `cek.py` tanpa `GAGAL`, `metrics.json` memuat lima kunci dengan angka dari cetakan, dan commit sudah di-push. Pengiriman dari Papan Tim adalah langkah manual di platform, dan `[TIDAK TERDOKUMENTASI]` apakah sudah dilakukan.

**15. Apa yang akan kamu ubah pada komponenmu jika diberi satu sprint lagi?**

Urutan prioritas saya:
1. Mencocokkan definisi `rincian_dienkode` (121) dan `baris_gold` (678) dengan dosen. Sekarang keduanya asumsi.
2. Mencari IHK provinsi untuk menggantikan proksi nasional di provinsi yang tidak punya deretan sendiri, lalu menguji sensitivitasnya (lihat jawaban 2).
3. Mengganti ketergantungan pada urutan baris Silver dengan kolom id eksplisit yang disimpan di Silver, supaya `silver_row_id` tidak rapuh.
4. Menambahkan pemeriksaan nilai upah riil terhadap perhitungan manual di `cek.py`, karena sekarang pemeriksa hanya memeriksa keberadaan kolom dan satuan.
5. Memasukkan `kind="stable"` ke `sort_values` di `aturan_gold.py` jika Bunga setuju.

---

### B. Pertanyaan data dan metodologi (mata kuliah)

**16. Ambil satu baris Gold dan telusuri sampai ke berkas mentahnya lewat `_berkas_raw` dan `_sha256_raw`.**

Rantai penelusurannya:

Gold (`silver_row_id`, `silver_berkas_raw`, `silver_sha256_raw`) → Silver (`silver.parquet`, baris ke-`silver_row_id`) → `_berkas_raw` dan `_sha256_raw` (dibawa dari Tahap 1) → berkas mentah di `data/raw/` → hitung SHA-256 berkas, bandingkan dengan `MANIFEST.csv`.

```python
import hashlib
import pandas as pd

g = pd.read_parquet("data/gold/panel_provinsi_sdg8.parquet")
s = pd.read_parquet("data/silver/silver.parquet")

r = g[(g.wilayah_kode == 3100) & (g.periode == "2023") & (g.seri_kode == "var1172")].iloc[0]
row = s.iloc[int(r.silver_row_id)]

print("Gold   :", r.upah_nominal_rp_jam, r.silver_berkas_raw, r.silver_sha256_raw)
print("Silver :", row.nilai, row._berkas_raw, row._sha256_raw)

# berkas mentah: jalur relatif terhadap akar repo; kalau hanya nama berkas, cari di data/raw/
h = hashlib.sha256(open(row._berkas_raw, "rb").read()).hexdigest()
print("SHA-256 cocok:", h == row._sha256_raw)
```

Catatan: `silver_row_id` hanya valid untuk `silver.parquet` dari eksekusi pipeline yang sama. Kalau Silver dibangun ulang dengan urutan berbeda, id-nya berubah. Itu sebabnya urutan Silver dikunci dengan `sort_values` pada `KUNCI_URUT`.

Contoh DKI Jakarta 2023: angka puncak upah tercatat Rp42.354 di konteks profil. Pastikan nilai Gold dan Silver sama dengan angka itu, dan sebutkan bahwa Anda memeriksanya sendiri.

**17. Keputusan mana di `log-keputusan.csv` yang paling banyak mengubah jumlah baris? Apa alternatif yang kamu tolak?**

Jawaban: **K-018** (`rincian_sebanding_panel`, aturan dari Bunga). Ia mengubah Silver dari 1.584 menjadi 681 baris, membuang 903 baris ILOSTAT.

Alasannya: panel ini provinsi, sedangkan ILOSTAT hanya tersedia tingkat nasional (`REF_AREA = IDN`). Baris ILOSTAT tidak punya wilayah provinsi, sehingga tidak bisa masuk panel provinsi dengan cara apa pun. Hanya rincian `total` BPS yang sebanding dengan panel.

Alternatif yang saya tolak (sesuai pembahasan): membawa `SEX_T + OCU_SKILL_TOTAL` dan `SEX_T + ECO_SECTOR_TOTAL` (kandidat K-003 dan K-004) ke panel provinsi. Itu ditolak karena baris itu nasional dan akan merusak grid provinsi serta keterpisahan panel dan rekonsiliasi nasional (Tahap 6).

`[PERIKSA]` Kolom `alternatif_ditolak` di log Anda adalah rujukan utama. Sesuaikan jawaban dengan teks di sana, jangan dengan jawaban ini.

Yang kedua paling besar: K-021 (dari 2.265 menjadi 1.584, membuang 681 baris JSON). Itu bukan perubahan rincian, melainkan pemilihan sumber kanonik.

**18. Jelaskan selisih terbesar antara seri provinsi dan pembanding nasional. Apakah itu galat atau perbedaan definisi?**

Catatan: rekonsiliasi nasional adalah Tahap 6 milik Yulia, dan angka selisihnya tidak tercatat di sumber. Jawab dari kerangka penjelasannya dan ambil angka dari `tabel_nasional_gold` di repo Anda.

Perbedaan definisi yang tercatat:
- Rentang tahun berbeda: BPS 2015–2025, ILOSTAT 2007–2023.
- Satuan dan sumber berbeda, walau sama-sama rupiah per jam (BPS nominal; ILOSTAT `LC` dengan `IDR`).
- Pembanding ILOSTAT dipilih dengan `SEX_T + OCU_SKILL_TOTAL` (K-003), dan BPS memakai `total`. Cakupan kategorinya tidak identik.
- Patahan seri ILOSTAT 2021 (`OBS_STATUS = B`) dan transisi klasifikasi pekerjaan ISCO-88 ke ISCO-08.

Cara membedakan galat dari definisi:
1. Samakan tahun. Hanya bandingkan tahun yang tersedia di keduanya.
2. Periksa apakah selisihnya muncul tepat di sekitar 2021. Kalau ya, itu indikasi patahan, bukan galat pemrosesan.
3. Periksa satuan dan skala (apakah ada faktor 1.000 atau 100 yang salah).
4. Kalau selisih tetap ada setelah langkah 1 sampai 3, kemungkinan besar perbedaan definisi.

**19. Bagaimana kamu membedakan outlier dari patahan seri karena perubahan metodologi?**

Dari keputusan yang tercatat:
- **Outlier** ditandai dengan IQR 1,5× pada logaritma upah (K-007). Ditandai, tidak dihapus atau di-winsorize. Hasilnya 24 titik (K-011).
- **Patahan** ditandai bukan dari statistik, tetapi dari metadata: `OBS_STATUS = B` di ILOSTAT, dan transisi ISCO-88 ke ISCO-08 pada 2021. Hasilnya 1 patahan (K-011), dan taksonomi K-011 juga mencatat 0 galat input.

Pembeda praktisnya:
- Outlier adalah titik yang tidak wajar dibanding tahun atau provinsi lain, dan nilainya kembali normal di tahun berikutnya.
- Patahan adalah pergeseran level yang bertahan sepanjang deret, berasal dari perubahan definisi atau metodologi, dan biasanya ada di metadata.

Peringatan: kalau IQR dihitung per tahun dan patahan memengaruhi semua provinsi sekaligus di satu tahun, banyak titik akan ditandai outlier sekaligus. Itu sinyal untuk memeriksa metadata, bukan membuang titik. `[PERIKSA]` Pastikan apakah IQR di kode Bunga dihitung per tahun atau untuk seluruh deret.

**20. Bila data mentah diunduh ulang besok dan satu berkas berubah, bagian pipeline mana yang menangkapnya?**

Urutan penangkapan:
1. **Bronze:** `data/raw/` bersifat immutable, dan setiap berkas dicatat ukuran byte dan SHA-256-nya di `MANIFEST.csv`.
2. **Tahap 1 (ekstraksi, Zoland):** setiap baris membawa `_berkas_raw` dan `_sha256_raw`.
3. **Gerbang skema (`skema.py` dengan manifest):** `periksa_silver(df, manifest)` mencocokkan `_sha256_raw` dengan `MANIFEST.csv`. Ini dijalankan oleh `cek.py` (Silver) dan `cek.py` (Gold).
4. **Pemeriksa Gold (`gold/cek.py`):** memeriksa `sha256` setiap sumber terhadap `MANIFEST.csv`.

Catatan penting: kalau `MANIFEST.csv` tidak ada, pemeriksaan lineage hanya menghasilkan `PERINGATAN` dan dilewati. Artinya perlindungan ini bergantung pada keberadaan manifest. Pastikan manifest ikut ada di repo.

Karena jalur berkas memuat tanggal snapshot (`bps/2026-10-17/`), unduhan baru akan masuk ke folder tanggal baru dan tidak menimpa yang lama. Manifest lalu perlu diperbarui dan pemeriksaan dijalankan ulang.

---

## 5. Titik lemah yang sebaiknya Anda akui sendiri

Pewawancara sering bertanya tentang kelemahan. Sebut ini sebelum ditanya:

1. **`rincian_dienkode = 121` dan `baris_gold = 678` belum dicocokkan dengan dosen.** Keduanya asumsi.
2. **Upah riil provinsi tanpa IHK sendiri memakai IHK nasional.** Ini proksi, dan dampaknya belum diuji.
3. **`silver_row_id` bergantung pada urutan baris Silver.** Sudah diamankan dengan pengurutan, tetapi tetap rapuh.
4. **`cek.py` belum memeriksa nilai upah riil terhadap perhitungan manual.** Hanya keberadaan kolom, satuan, dan keterlacakan yang diperiksa.
5. **Ketersediaan IHK belum terbukti.** Tanpa `ihk_tahunan.csv`, kolom riil kosong.
6. **Pipeline Sprint 2 belum terbukti dijalankan dari nol.** Angka 678, 662, 16, 382, 390 adalah patokan.
7. **Pemeriksaan lineage bergantung pada `MANIFEST.csv`.** Kalau tidak ada, hanya peringatan.

---

## 6. Checklist sebelum wawancara

- [ ] `git log --oneline -- src/gold/` dan `git show --stat <hash>` untuk commit Sprint 2 Anda
- [ ] `python pipeline.py`: catat angka cetakan dan waktu eksekusi
- [ ] `python -m src.gold.cek`: pastikan tidak ada `GAGAL`
- [ ] Buka `results/124450102/metrics.json`: catat `seed`, `data_hash`, `perangkat`, dan lima kunci
- [ ] Jalankan penelusuran satu baris (jawaban 16) dan catat hasilnya
- [ ] Lakukan eksperimen `TAHUN_DASAR` (jawaban 4), lalu kembalikan ke 2022
- [ ] Clone repo ke folder baru dan jalankan dari nol (jawaban 9), atau katakan dengan jujur bahwa belum
- [ ] Baca `log-keputusan.csv` K-018 s.d. K-024, terutama kolom `alternatif_ditolak`
- [ ] Baca `AI_LOG.md` dan `sprint/sprint-2/124450102.md` milik Anda
- [ ] Baca Kontrak Tim dan konteks proyek bagian 4 (jawaban 8 dan 12)
- [ ] Pastikan `data/ref/ihk_tahunan.csv` ada atau catat bahwa penundaan ada di K-024
