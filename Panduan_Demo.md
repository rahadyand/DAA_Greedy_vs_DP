# Panduan demo program interaktif DAA

Siapkan Python 3.10 atau lebih baru. Buka folder proyek atau ekstrak `Source_Code_DAA_Final.zip`, lalu klik ganda `RUN_PROGRAM.bat`. Tekan **Enter** setelah setiap masukan. Setelah hasil tampil, tekan **Enter** untuk kembali ke menu. Pada prompt isian, ketik **`/k`** untuk membatalkan. Pilihan **8** menutup program.

Jika launcher bermasalah, gunakan salah satu perintah berikut dari akar folder yang sesuai.

| Lokasi | PowerShell |
| --- | --- |
| Proyek penelitian | `python -B "05 Source Code/interface/interactive_menu.py"` |
| Paket Source_Code_DAA_Final | `python -B "Source_Code/interface/interactive_menu.py"` |

## Alur presentasi sekitar 4 menit

| Waktu | Aksi | Kalimat untuk dosen |
| --- | --- | --- |
| 0:00–0:25 | Buka launcher dan tunjukkan menu. | “Kami membandingkan solver asli dengan input yang sama. Waktu di sini diukur sekali untuk setiap solver.” |
| 0:25–1:50 | Jalankan A dengan dua paket manual. | “Skor dihitung dari rating dengan bobot S1. Greedy mengambil rasio tertinggi, tetapi DP menemukan nilai total lebih tinggi.” |
| 1:50–2:50 | Jalankan B pada dataset 10 paket. | “Perbedaan terlihat pada dua ID yang saling menggantikan, berat total, dan gap skor lima persen.” |
| 2:50–3:45 | Jalankan C pada 28 lalu 56 kg. | “Paket, bobot skor, dan solver tetap. Batas muatan yang lebih longgar mengubah himpunan yang optimum.” |
| 3:45–4:15 | Ringkas hasil, lalu ketik 8. | “DP memberi optimum untuk model skor ini. Kesimpulan performa artikel berasal dari benchmark berulang.” |

## A — Masukan manual pada 50 kg

Pilih `6`, masukkan jumlah `2`, pilih `S1`, pilih algoritma `3`, lalu masukkan kapasitas `50`. Masukkan setiap baris di bawah dengan menekan Enter pada masing-masing kolom, dari kiri ke kanan.

| ID | Berat (kg) | Urgensi | Kekurangan stok | Jangkauan | Skor S1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 30 | 1 | 3 | 1 | 160 |
| B | 50 | 3 | 1 | 2 | 220 |

| Solver | ID | Berat (kg) | Skor | Sisa (kg) | Utilisasi |
| --- | --- | ---: | ---: | ---: | ---: |
| Greedy | A | 30 | 160 | 20 | 60,00% |
| DP | B | 50 | 220 | 0 | 100,00% |

**Gap 27,27%.** Skor S1 memakai 50 × urgensi + 30 × kekurangan stok + 20 × jangkauan. Rasio A = 160/30 lebih tinggi daripada B = 220/50. Setelah mengambil A, sisa 20 kg. DP membandingkan solusi yang mungkin dan memilih B. Siapkan opsi **1** sebagai cadangan. Contoh teori bawaan memakai tiga paket dan skor langsung. Pada contoh itu Greedy mengambil A+B dan DP memilih B+C, dengan skor total yang sama seperti demonstrasi manual.

## B — Dataset penelitian 10 paket pada 28 kg

Pilih `2`, `S1`, algoritma `3`, lalu kapasitas `28`. Kondisi ini sama dengan `N010-R000-BASE-P25-S1` pada benchmark.

| Solver | ID terpilih | Berat (kg) | Skor | Sisa (kg) | Utilisasi |
| --- | --- | ---: | ---: | ---: | ---: |
| Greedy | P004, P005, P006, P008 | 25 | 1.330 | 3 | 89,29% |
| DP | P002, P004, P006, P008 | 28 | 1.400 | 0 | 100,00% |

**Gap 5,00%.** “DP mengganti P005 pada pilihan Greedy dengan P002. Dengan tiga paket lain yang sama, DP memakai 3 kg tambahan dan meraih 70 poin lebih banyak.”

## C — Perubahan kapasitas dengan DP

Jalankan `2`, `S1`, algoritma `2`, kapasitas `28`. Tekan Enter, ulangi dengan kapasitas `56`. Kandidat dan rating tetap sama.

| Kapasitas | ID terpilih | Berat (kg) | Skor | Sisa (kg) | Utilisasi |
| --- | --- | ---: | ---: | ---: | ---: |
| 28 kg | P002, P004, P006, P008 | 28 | 1.400 | 0 | 100,00% |
| 56 kg | P002, P003, P005, P006, P008, P010 | 56 | 2.200 | 0 | 100,00% |

“Kapasitas tambahan membuat kombinasi enam paket itu layak. P004 keluar, dan P003, P005, serta P010 masuk.” Mode DP saja menampilkan hasil DP. Gap tersedia dalam mode 3.

## Jawaban singkat untuk dosen

| Pertanyaan | Jawaban |
| --- | --- |
| Apa aturan Greedy yang asli? | Solver mengurutkan skor/berat menurun melalui perkalian silang integer. Jika seri, ID yang lebih kecil diprioritaskan. Periksa paket satu per satu dan ambil yang muat. |
| Mengapa Greedy bisa gagal? | Keputusan awal menggunakan kapasitas yang mungkin diperlukan kombinasi dengan skor total lebih besar. Pada A, rasio A unggul tetapi skor B lebih besar. |
| Bagaimana DP mencapai optimum? | Setiap keadaan membandingkan mengambil atau melewati paket pada kapasitas tertentu. Keduanya merujuk baris sebelumnya agar paket diambil paling banyak sekali. Rekonstruksi membaca pilihan dari tabel. |
| Di mana menu memanggil solver? | `interface/interactive_menu.py`, fungsi `show_results`, mengambil solver dari `main.SOLVERS`. Peta itu menuju `greedy.solve_greedy` dan `dynamic_programming.solve_dp`. |
| Mengapa waktu berbeda dari artikel? | Menu mengukur satu panggilan dalam ms, termasuk validasi yang dilakukan di dalam solver. Benchmark artikel memakai 20 panggilan per solver per skenario dan merangkum median dari input yang sudah divalidasi. Waktu juga bergantung pada beban mesin. |

Ketiga kasus di atas dijalankan melalui menu. Utamakan ID, skor, berat, utilisasi, dan gap saat demo. Nilai waktu yang muncul akan bervariasi.
