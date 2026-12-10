# Pemetaan Proposal ke Repo

Dokumen ini menghubungkan subbab proposal (draf v17, 10 Desember 2026) dengan kode, data, dan output di repo.

| Subbab | Langkah di proposal | File | Bagian / fungsi | Output |
|---|---|---|---|---|
| 2.2.1–2.2.2 | Neraca energi rotor, model aliran uap | `overspeed.py` | `simulasi()` | Lintasan putaran |
| 2.2.3 | Metode energi ASME PTC 20.2 | `overspeed.py` | `puncak_rumus()` | Putaran puncak |
| 2.2.4 | Metode energi dan simulasi dinamik | `simulasi_tesis.ipynb` | Lampiran A | Selisih numerik vs metode energi |
| 2.3 | Process safety time | `overspeed.py` | `pst()` | PST |
| 3.4 | Data penelitian | `data/`, `analisis_soe.ipynb` | Seluruh notebook SOE | Median, rentang Td bagian SOE |
| 3.5 langkah 2 | Mengukur Td dan Tv | `analisis_soe.ipynb` | Bagian 2–3 | `figures/5_soe_*.png` |
| 3.5 langkah 3–4 | Putaran puncak; mencari waktu respons yang diizinkan | `simulasi_tesis.ipynb` | Bagian 4 | Tabel 4.1, Gambar 2 |
| 3.5 langkah 5 | Membagi dan membandingkan | `simulasi_tesis.ipynb` | Bagian 5 | Tabel 5.1 |
| 3.6.2 | Pemodelan dan penentuan PST | `simulasi_tesis.ipynb` | Bagian 3 | Gambar 1 |
| 3.6.3 | Waktu respons yang diizinkan (dua skenario beban, dua titik awal trip; skenario dasar trip 110% pada daya terpasang) | `simulasi_tesis.ipynb` | Bagian 4 | Tabel 4.1 |
| 3.6.4 | Pembagian waktu dan performance standard | `simulasi_tesis.ipynb` | Bagian 5 | Usulan batas uji per elemen |
| 3.6.6 | Verifikasi dengan data unit | `analisis_soe.ipynb` + notebook utama | Bagian 2 notebook utama | Margin |
| 3.6.7 | Sensitivitas dan Monte Carlo | `simulasi_tesis.ipynb` | Bagian 6–7 | Gambar 3–4, tabel peluang |
| 3.6.8 | Validasi model | `simulasi_tesis.ipynb` | Lampiran A | Selisih numerik vs metode energi |

## Data yang masih ditunggu dari unit

| Data | Dipakai untuk | Pengganti sementara |
|---|---|---|
| GD² atau momen inersia rotor (H) | Parameter utama model | Rentang literatur 3,0–4,5 s |
| Rekaman putaran saat trip (resolusi ms) | Validasi model, estimasi H dari kemiringan awal | Belum ada |
| Rekaman posisi katup saat trip | Mengukur Tv nyata | 0,5 s dari manual |
| Batas putaran pabrikan | Batas aman | 120% (API 612) |
| Waktu relai output dan hidrolik | Elemen Td | Asumsi 10 ms dan 30 ms |
