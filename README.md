# Penetapan Performance Standard Kuantitatif Sistem Trip Overspeed Turbin Uap sebagai Safety Critical Element di PLTU

**Repo pendukung tesis: model overspeed, process safety time, waktu respons yang diizinkan, Monte Carlo, dan analisis SOE**

| | |
|---|---|
| **Nama** | Ulil Amrie ZA |
| **NPM** | 2506564292 |
| **Program** | Magister Teknik Kimia, Peminatan Manajemen Keselamatan Proses, Universitas Indonesia |
| **Pembimbing** | Ir. Riezqa Andika, Ph.D. |
| **Tahap** | Proposal tesis (Bab 1–3) |
| **Versi** | v4 (10 Desember 2026) |

### Mulai di sini

| Link | Keterangan |
|---|---|
| [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/sambildzikir/tesis-overspeed-turbin/blob/main/simulasi_tesis.ipynb) | Notebook model utama: simulasi, PST, waktu respons yang diizinkan, pembagian per elemen, Monte Carlo, sensitivitas |
| [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/sambildzikir/tesis-overspeed-turbin/blob/main/analisis_soe.ipynb) | Notebook analisis rekaman SOE (mengukur bagian Td) |
| [**Simulasi interaktif**](https://sambildzikir.github.io/tesis-overspeed-turbin/) | Langsung di browser, dengan slider, tanpa instalasi |

> Nama unit studi kasus tidak disebut. Data mentah unit (ekspor SOE, manual OEM, laporan internal) tidak di-upload, dan nilai dari unit sudah dibulatkan; lihat [Kerahasiaan data](#9-kerahasiaan-data).

---

## Ringkasan

Tesis ini menetapkan **seberapa cepat sistem trip overspeed harus bekerja** agar putaran turbin uap tetap di bawah batas aman saat generator lepas dari jaringan (*load rejection*). Hasilnya dipakai sebagai kriteria Functionality dalam performance standard sistem trip overspeed sebagai safety critical element (SCE), dan sebagai usulan kriteria uji berbasis waktu.

Repo ini berisi model yang dipakai di Bab 3 proposal dan akan dipakai di Bab 4:

1. **Model dinamik rotor dan metode energi** (setara ASME PTC 20.2) untuk menghitung putaran puncak.
2. **Process safety time (PST)** dan **waktu respons yang diizinkan** dengan *back-calculation*.
3. **Pembagian waktu respons ke tiap elemen** sistem trip overspeed sebagai usulan batas uji.
4. **Monte Carlo** 100.000 iterasi untuk ketidakpastian parameter.
5. **Analisis SOE** untuk mengukur bagian waktu tunda dari rekaman unit.

**Hasil sementara dengan parameter unit studi kasus** (H dan τ masih estimasi literatur):

| Beban | Titik awal trip | Puncak | Td + Tv diizinkan | Td + Tv nyata | Margin |
|---|---|---|---|---|---|
| Daya mampu (0,70 pu) | t0 | 108,4% | 2,72 s | 0,83 s | +1,89 s |
| Daya mampu (0,70 pu) | 110 | 117,7% | 1,22 s | 0,83 s | +0,39 s |
| Daya terpasang (1,00 pu) | t0 | 111,9% | 1,77 s | 0,83 s | +0,94 s |
| **Daya terpasang (1,00 pu)** | **110** | **120,9%** | **0,72 s** | **0,83 s** | **−0,11 s** |

- Kesimpulan **bergantung pada skenario titik awal trip**. Jika trip keluar seketika saat generator lepas, marginnya lebar. Jika DEH dan OPC gagal sehingga trip baru keluar di 110%, sistem trip pada beban penuh sedikit terlalu lambat.
- Monte Carlo (beban penuh, skenario 110, tanpa katup lambat): peluang puncak > 120% sekitar **63%**. Pada skenario t0: **0%**.
- Parameter paling berpengaruh adalah **inersia H** dan **beban L**. Karena H belum dari data unit, angka di atas masih sementara.

---

## Daftar isi

1. [Kaitan dengan proposal](#1-kaitan-dengan-proposal)
2. [Cara kerja model](#2-cara-kerja-model)
3. [Parameter dan sumbernya](#3-parameter-dan-sumbernya)
4. [Waktu respons yang diizinkan dan pembagian per elemen](#4-waktu-respons-yang-diizinkan-dan-pembagian-per-elemen)
5. [Monte Carlo](#5-monte-carlo)
6. [Analisis SOE](#6-analisis-soe)
7. [Tutorial](#7-tutorial)
8. [Struktur repo](#8-struktur-repo)
9. [Kerahasiaan data](#9-kerahasiaan-data)
10. [Asumsi dan keterbatasan](#10-asumsi-dan-keterbatasan)
11. [Referensi](#11-referensi)
12. [Pernyataan penggunaan AI](#12-pernyataan-penggunaan-ai)
13. [Riwayat versi](#13-riwayat-versi)

---

## 1. Kaitan dengan proposal

| Proposal | Isi | Di repo |
|---|---|---|
| Subbab 2.2 | Model dinamik dan metode energi ASME PTC 20.2 | `overspeed.py`; notebook Bagian 1 |
| Subbab 2.3 | PST dan waktu respons | `pst()`, `waktu_respons_diizinkan()` |
| Subbab 3.4 | Data penelitian | `data/`; `analisis_soe.ipynb` |
| Subbab 3.5 | Pengolahan data (langkah 2–5) | `analisis_soe.ipynb`; notebook Bagian 4–5 |
| Subbab 3.6.2 | Pemodelan dan penentuan PST | Notebook Bagian 3 |
| Subbab 3.6.3 | Waktu respons yang diizinkan, dua skenario beban dan titik awal trip | Notebook Bagian 4 |
| Subbab 3.6.4 | Pembagian waktu dan performance standard | Notebook Bagian 5 |
| Subbab 3.6.7 | Analisis sensitivitas dan simulasi Monte Carlo | Notebook Bagian 6–7 |
| Subbab 3.6.8 | Validasi model | Notebook Lampiran A |

---

## 2. Cara kerja model

### Urutan kejadian

```mermaid
flowchart LR
    A["t = 0<br/>Generator lepas"] --> B["Skenario 110:<br/>uap penuh sampai<br/>putaran 110%"]
    A --> C["Skenario t0:<br/>perintah trip<br/>seketika"]
    B --> D["Selama Td<br/>katup belum bergerak"]
    C --> D
    D --> E["Selama Tv<br/>katup menutup"]
    E --> F["Uap terperangkap (τ)<br/>masih mendorong rotor"]
    F --> G["Putaran puncak"]
```

### Persamaan

Semua besaran dalam per unit: putaran 1 = 3.000 rpm, daya 1 = daya nominal.

1. **Bukaan katup:** terbuka penuh selama $T_d$ setelah perintah trip, lalu menutup lurus selama $T_v$.
2. **Daya uap dan uap terperangkap:** $\tau\,dP_m/dt = L\,v(t) - P_m$
3. **Gerak rotor** (*swing equation*, daya listrik nol): $2H\,\omega\,d\omega/dt = P_m$

**Metode energi** (setara ASME PTC 20.2):

$$
\omega_{puncak} = \sqrt{1 + \frac{E_{pra} + L\,(T_d + T_v/2 + \tau)}{H}}, \qquad
E_{pra} = \begin{cases} 0 & \text{skenario t0} \\ H\,(1{,}1^2 - 1) = 0{,}21H & \text{skenario 110} \end{cases}
$$

**Process safety time** (waktu sampai batas jika katup tidak menutup):

$$PST = \frac{H\,(\omega_b^2 - 1)}{L}$$

Persamaan 2 dan 3 diselesaikan dengan Runge-Kutta orde 4 (langkah 1 ms). Hasilnya dicek dengan metode energi pada 60 kombinasi acak; selisih terbesar sekitar 0,01 poin persen (Lampiran A).

---

## 3. Parameter dan sumbernya

### Parameter unit studi kasus

Rincian dan status tiap nilai ada di [`data/parameter_unit_template.csv`](data/parameter_unit_template.csv).

| Simbol | Nilai | Status | Sumber |
|---|---|---|---|
| L | 0,70 dan 1,00 pu | Data operasi / asumsi | Daya mampu saat ini (sekitar 70%) dan daya terpasang |
| Td | 0,33 s | Sebagian dari data unit | Jumlah elemen (Bagian 4) |
| Tv | 0,50 s | Data unit | Manual operasi turbin |
| H | 3,5 s (rentang 3,0–4,5) | **Estimasi, diminta ke unit** | Di dalam rentang Kundur (1994, hlm. 134) 2,5–6,0 s; ERCOT (2018) |
| τ | 0,30 s (rentang 0,2–0,5) | **Estimasi** | Gabungan T_CH 0,2–0,3 s dan T_CO ±0,5 s (Kundur, 1994, hlm. 425) |
| Setting trip | 110% | Data unit | Manual operasi turbin |
| Batas aman | 120% | Standar | API 612 (sementara, sampai batas pabrikan tersedia) |

Parameter literatur ada di [`data/parameter_literatur.csv`](data/parameter_literatur.csv).

---

## 4. Waktu respons yang diizinkan dan pembagian per elemen

**Back-calculation:** $T_d$ dan $T_v$ unit diperbesar dengan faktor $k$ yang sama (proporsi tetap) sampai putaran puncak tepat 120%:

$$k = \frac{H(\omega_b^2-1)/L - E_{pra}/L - \tau}{T_d + T_v/2}, \qquad (T_d+T_v)_{izin} = k\,(T_d+T_v)$$

Notebook menghitung $k$ dua cara: rumus di atas dan simulasi dinamik dengan *bisection*. Keduanya harus sama.

![Waktu respons yang diizinkan](figures/2_waktu_respons_diizinkan.png)

**Pembagian ke tiap elemen** (beban penuh, skenario 110, $k$ = 0,871):

| Elemen | Nilai unit | Batas usulan | Status data |
|---|---|---|---|
| Sensor putaran dan logika PLC ETS | 0,040 s | 0,035 s | Konfirmasi unit |
| Relai output ETS ke solenoid AST | 0,010 s | 0,009 s | Asumsi, diminta |
| Solenoid AST sampai oli trip terbuang | 0,25 s | 0,218 s | Rekaman SOE unit (dibulatkan) |
| Oli trip terbuang sampai katup bergerak | 0,030 s | 0,026 s | Asumsi, diminta |
| Katup menutup (Tv) | 0,500 s | 0,435 s | Manual operasi turbin |

Pembagian proporsional ini titik awal. Di Bab 4, batas per elemen dapat diatur mengikuti acuan standar (API 670, DL/T 711) selama jumlah $T_d + T_v/2$ tetap di bawah ruang energi.

---

## 5. Monte Carlo

| Parameter | Sebaran |
|---|---|
| H | Uniform 3,0–4,5 s |
| τ | Uniform 0,2–0,5 s |
| Td | 0,08 s (elemen tetap) + segitiga(0,05; 0,25; 0,40) s dari rekaman SOE |
| Tv | Normal(0,5 s; simpangan baku 10%); dengan peluang katup lambat, Tv uniform 1–5 s |
| L | Tetap per skenario beban |

Untuk setiap sampel dihitung putaran puncak dan waktu respons yang diizinkan. **Persentil ke-5** waktu respons yang diizinkan dipakai sebagai nilai konservatif.

![Monte Carlo](figures/3_monte_carlo.png)

| Beban | Skenario | Peluang > 120% | Td + Tv diizinkan (P5) |
|---|---|---|---|
| Daya mampu | t0 | 0,00% | 2,23 s |
| Daya mampu | 110 | 3,82% | 0,88 s |
| Daya terpasang | t0 | 0,00% | 1,38 s |
| Daya terpasang | 110 | 62,52% | 0,42 s |

![Sensitivitas](figures/4_sensitivitas.png)

---

## 6. Analisis SOE

`analisis_soe.ipynb` memasangkan setiap tag awal (output solenoid AST) dengan tag akhir berikutnya (pressure switch oli trip), lalu menghitung selisihnya dalam milidetik. Hasilnya: median, minimum, maksimum, dan histogram. Median dipakai di Bagian 2 notebook utama; minimum–median–maksimum dipakai sebagai sebaran Td di Monte Carlo.

Repo hanya memuat **data contoh buatan** (`data/contoh_soe_sintetis.csv`). Ekspor SOE unit disimpan di `data/raw/soe_unit.csv` di komputer sendiri; notebook otomatis memakainya jika file itu ada.

---

## 7. Tutorial

### Tutorial A: simulasi interaktif di browser

**Langkah 1 — Di browser:** buka https://sambildzikir.github.io/tesis-overspeed-turbin/

**Langkah 2 — Di halaman simulasi:** pilih **Titik awal trip**, geser slider, atau klik tombol nilai unit. Kartu hasil menampilkan puncak, PST, waktu respons yang diizinkan, dan margin.

**Langkah 3 — Di halaman simulasi:** di bagian **3. Monte Carlo**, klik **Jalankan 100.000 simulasi**.

### Tutorial B: notebook di Google Colab

**Langkah 1 — Di GitHub (web):** klik tombol **Open in Colab** di bagian *Mulai di sini*.

**Langkah 2 — Di Google Colab:** klik **Runtime → Run all**. Tunggu sampai semua sel selesai (sekitar satu menit).

**Langkah 3 — Di Google Colab:** di **Bagian 3**, pilih skenario dan geser slider. Untuk mengubah data unit, ubah nilai di **Bagian 2** lalu jalankan ulang (**Runtime → Run all**).

**Langkah 4 (opsional) — Di Google Colab:** untuk menyimpan perubahan ke repo, klik **File → Save a copy in GitHub**, pilih repo ini dan branch `main`, isi pesan commit, lalu klik **OK**.

### Tutorial C: menjalankan di komputer sendiri

**Langkah 1 — Di GitHub Desktop:** klik **File → Clone repository**, pilih `sambildzikir/tesis-overspeed-turbin`, lalu **Clone**.

**Langkah 2 — Di terminal (di folder repo):** pasang library.

```bash
pip install -r requirements.txt
```

**Langkah 3 — Di terminal:** buka Jupyter, lalu klik `simulasi_tesis.ipynb`.

```bash
jupyter notebook
```

**Langkah 4 — Di File Explorer/Finder:** untuk analisis data unit, simpan ekspor SOE sebagai `data/raw/soe_unit.csv`. File ini tidak akan ikut ter-upload ke GitHub.

---

## 8. Struktur repo

```
tesis-overspeed-turbin/
├── README.md                       Penjelasan dan tutorial (file ini)
├── simulasi_tesis.ipynb            Notebook model utama (Colab)
├── analisis_soe.ipynb              Notebook analisis rekaman SOE (Colab)
├── overspeed.py                    Kode model yang sama dengan notebook, untuk dipakai ulang
├── index.html                      Simulasi interaktif di browser
├── requirements.txt                Library Python
├── .gitignore                      Mencegah data mentah unit ikut ter-upload
├── data/
│   ├── parameter_literatur.csv     Parameter dari literatur dan standar
│   ├── parameter_unit_template.csv Parameter unit studi kasus beserta status datanya
│   ├── contoh_soe_sintetis.csv     Data SOE buatan untuk contoh (bukan data unit)
│   └── raw/                        Data mentah unit (tidak di-upload)
├── figures/                        Grafik hasil notebook
└── docs/
    └── pemetaan_proposal.md        Kaitan subbab proposal dengan kode dan data
```

---

## 9. Kerahasiaan data

Sesuai arahan pembimbing, nama unit tidak disebut dan data rahasia hanya ditampilkan saat sidang.

- **Di-upload:** kode, notebook, grafik, parameter literatur, data contoh buatan, dan parameter unit yang sudah dibulatkan tanpa nama unit.
- **Tidak di-upload** (diblokir `.gitignore`): ekspor SOE, historian, manual OEM, laporan RCFA, dan dokumen internal lain. Simpan di `data/raw/` atau di luar repo.
- Hasil analisis rekaman unit (`analisis_soe.ipynb` dengan data unit) dijalankan di komputer sendiri dan outputnya tidak di-commit.

---

## 10. Asumsi dan keterbatasan

1. Rotor dimodelkan sebagai satu massa berputar; getaran puntir tidak ditinjau.
2. Uap terperangkap diwakili satu konstanta waktu τ. Kondisi check valve ekstraksi gagal menutup ditinjau lewat rentang τ.
3. Rugi gesek dan angin diabaikan, sehingga puncak sedikit lebih tinggi dari kenyataan (konservatif).
4. OPC pada DEH tidak diperhitungkan (konservatif).
5. Penutupan katup dianggap linear. Proporsi Td:Tv dipertahankan saat *back-calculation*.
6. Sebaran Monte Carlo sebagian asumsi. Hasil peluang dibaca sebagai perbandingan skenario.
7. Model belum divalidasi terhadap rekaman putaran saat trip unit; validasi baru antara simulasi numerik dan metode energi.

---

## 11. Referensi

1. ASME PTC 20.2-1965 (R1986). *Overspeed Trip Systems for Steam Turbine-Generator Units*. New York: ASME. Berstatus historis sejak 10 Maret 2003 (tidak lagi disetujui ASME, tetap tersedia sebagai acuan); dipakai karena belum ada standar pengganti untuk metode energinya.
2. API Standard 612. *Steam Turbines – Special-purpose Applications*.
3. API Standard 670. *Machinery Protection Systems*.
4. IEC 61511-1. *Functional Safety: Safety Instrumented Systems for the Process Industry Sector*.
5. Kundur, P. (1994). *Power System Stability and Control*. New York: McGraw-Hill. Dipakai: hlm. 47 (n = 120f/p), 128–134 (swing equation, T_M = 2H, H tipikal 2,5–6,0 s), 425–427 (T_CH 0,2–0,3 s, T_CO ±0,5 s).
6. Taylor, S. L., & Smith, S. S. (2009). Turbine Overspeed Systems and Required Response Times. *Proceedings of the 38th Turbomachinery Symposium*, Texas A&M University.
7. Piras, F., Bucciarelli, F., Checcacci, D., & Ingrasciotta, F. (2021). Steam turbine overspeed scenarios: Comparison between API energy method and dynamic simulation. *Proceedings of the ASME Turbo Expo*. https://doi.org/10.1115/GT2021-59257 [Abstrak]
8. Varga, T., & Abonyi, J. (2010). Novel method for the determination of process safety time. *Chemical and Biochemical Engineering Quarterly*, 24(3), 283–293.
9. Febriardy dkk. (2025). Identification Safety Critical Elements and Establish Performance Standards to Control Major Accident Hazard at The Geothermal Power Plant PT. XYZ.
10. ERCOT (2018). *Inertia: Basic Concepts and Impacts on the ERCOT Grid*.
11. Xie, C., Zhu, L., & Liu, S. (2026). Research and application of load rejection simulation model for steam turbine of coal fired power generation unit. *2026 5th International Conference on Smart Grid and Energy Systems (SGES)*, 379–383. https://doi.org/10.1109/SGES70879.2026.11662885. Dipakai: rentang T_M dan T_CH sebagai pembanding parameter.
12. Winarno, D. B. K. (2021). Technical study of turbine damage for steam power plant. *2021 IEEE Region 10 Symposium (TENSYMP)*. https://doi.org/10.1109/TENSYMP52854.2021.9550925. Dipakai: setelan trip elektrik 110% dan OPC 103% sebagai acuan publik.
13. Amrie ZA, U. (2026). *Simulasi overspeed turbin uap saat load rejection dengan metode Monte Carlo*. https://github.com/sambildzikir/simulasi-overspeed-turbin

Daftar lengkap ada di proposal tesis. Entri bertanda [Abstrak] dirujuk dari abstraknya karena naskah lengkap tidak dapat diakses.

---

## 12. Pernyataan penggunaan AI

Kode, notebook, halaman simulasi interaktif, dan README di repo ini disusun dengan bantuan asisten AI (Claude, Anthropic). Pemilihan topik, arah penelitian, dan data unit ditentukan oleh penulis. Penulis bertanggung jawab penuh atas isi dan interpretasi model ini.

---

## 13. Riwayat versi

| Versi | Tanggal | Perubahan |
|---|---|---|
| v4 | 10 Desember 2026 | Sumber parameter diperbarui: T_CH Kundur dikoreksi ke 0,2–0,3 s; Xie dkk. (2026) untuk H dan τ; Winarno (2021) untuk setelan trip 110%. Referensi Xie dan Winarno ditambah, Piras diberi tanda [Abstrak]. Pemetaan disesuaikan ke draf v17 |
| v3 | 10 Desember 2026 | Status ASME PTC 20.2 (historis sejak 2003) dan nomor halaman Kundur untuk H dan τ ditambahkan di README |
| v2 | 7 Desember 2026 | Repo dibuat publik: nama unit dan rujukan manual OEM dihapus, nilai SOE dibulatkan ke resolusi 50 ms, GitHub Pages diaktifkan |
| v1 | 5 Desember 2026 | Struktur awal repo tesis: model dua skenario titik awal trip, PST, back-calculation waktu respons, pembagian per elemen, Monte Carlo dengan sebaran SOE, sensitivitas, analisis SOE, simulasi interaktif |
