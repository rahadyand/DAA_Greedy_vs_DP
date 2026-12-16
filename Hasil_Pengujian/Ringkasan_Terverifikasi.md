# Ringkasan bukti benchmark

| Run | Dataset | Skenario PASS | Pengukuran | Greedy optimum | Median gap | Maks. gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| daa-primary-v2 | 4 | 48 | 1.920 | 10 | 0,610% | 5,217% |
| daa-replications-v2 | 36 | 432 | 17.280 | 148 | 0,465% | 10,476% |
| Gabungan | 40 | 480 | 19.200 | 158 (32,92%) | 0,478% | 10,476% |

Join hasil, waktu dan pilihan paket pada `run_id` dan `instance_id`. Observasi waktu unik berdasarkan tambahan `algorithm` dan `trial_index`. Set dan skenario utama dan replikasi tidak tumpang tindih. Tiap set menghasilkan 12 kondisi. Setiap kondisi mencakup 20 panggilan terukur untuk tiap solver, dengan dua pemanasan di luar tabel waktu. Pilot dan 96 sampel memori terpisah tidak ikut penggabungan.

Gap adalah 100 × (skor DP − skor Greedy)/skor DP untuk DP positif. Median gap mencakup nol. Rasio 15,67× (utama) dan 16,94× (gabungan) adalah median rasio median waktu DP terhadap Greedy per kondisi. Median dan IQR berasal dari waktu mentah nanodetik dengan kuartil inklusif. Grafik waktu memakai µs. Kondisi utama S1 100 paket membutuhkan median DP 672,40 µs pada 80 kg dan 9.655,25 µs pada 930 kg. Dalam skenario 930 kg, tabel memiliki 94.031 sel, 376.124 byte mentah, dan estimasi 385.124 byte untuk tabel Python. Puncak alokasi terlacak DP adalah 387.044 byte pada profil terpisah. Memori proses tidak diukur.

Pemanggilan dicatat pada CPython 3.10.10 64-bit Windows, Intel Core i5-12450HX. Protokol memakai urutan solver bergantian, satu panggilan per observasi, serta `perf_counter_ns`. Pemasukan data, validasi, I/O, dan gambar berada di luar pengukuran. Ke-14 metode uji lulus di salinan portabel. Uji oracle acak mencakup 100 kasus dengan n=0–12 dan seed 2026112203.

[Bukti utama](primary/run_manifest.json) · [Bukti replikasi](replications/run_manifest.json) · [Tabel artikel](verified_results_tables.csv) · [Grafik kualitas](figures/03_optimality_gap.png) · [Grafik waktu](figures/02_solver_runtime.png)

