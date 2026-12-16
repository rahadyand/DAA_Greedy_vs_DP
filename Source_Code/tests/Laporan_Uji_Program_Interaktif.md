# Laporan uji program interaktif

**Lingkungan:** Windows, CPython 3.10.10. Uji 2 Desember 2026. Kolom masukan di bawah dibaca per baris dan diakhiri Enter. `[Enter]` berarti baris kosong. Waktu demo sengaja dibandingkan dari format dan unitnya karena nilainya berubah antar eksekusi.

## Baseline sebelum penambahan menu

Solver asli dipanggil langsung melalui `main.SOLVERS`. Baseline menyimpan ID, skor, berat, sisa kapasitas, utilisasi, dan gap untuk contoh bawaan, masukan manual S1, serta lima kondisi penelitian. Keluaran menu dibandingkan dengan baseline untuk 12 pemanggilan solver. Solver, CLI lama, loader, rumus skor dan seluruh hasil penelitian tetap pada berkas asli. Modul baru berada di subfolder `interface` agar tidak ikut menjadi anggota inventaris kode benchmark di direktori induk.

## Hasil pengujian

| Pemeriksaan | Perintah atau masukan | Harapan | Observasi | Status |
| --- | --- | --- | --- | --- |
| Unit test proyek | Dari akar proyek, set `PYTHONPATH` ke hasil `(Resolve-Path "05 Source Code").Path`, lalu `python -B -m unittest discover -s "06 Tests" -v`. | Suite asli lulus. | 14 lulus. | **PASS** |
| Unit test paket | Dari akar Final_Project_DAA, set `PYTHONPATH` ke hasil `(Resolve-Path "Source_Code").Path`, lalu `python -B -m unittest discover -s "Source_Code/tests" -v`. | Suite asli lulus pada salinan. | 14 lulus. | **PASS** |
| CLI dan jalur benchmark lama | `python -B "05 Source Code/main.py" --sample`, lalu `python -B "05 Source Code/run_experiments.py" --audit-only`. Audit juga dijalankan pada salinan paket. | Skor lama tetap 160 dan 220, data penelitian valid. | CLI sesuai. Audit lulus 48 skenario dan 4 set pada kedua struktur. | **PASS** |
| Regenerasi dari arsip | `python -B "09 Article Source Package/build_article_outputs.py" --output-dir "$target"` dengan target sementara kosong. | Tabel dan gambar terverifikasi identik. | Satu tabel dan enam gambar cocok byte demi byte dari data arsip. Benchmark waktu tidak diulang. | **PASS** |
| Menu 1 | `1, [Enter], 8`. | Greedy A+B 160, DP B+C 220. | Sama dengan baseline pada 50 kg. | **PASS** |
| Menu 2 dan demo B | `2, S1, 3, 28, [Enter], 8`. | P25 dan dua solver cocok dengan baseline. | Greedy 1.330 poin, 25 kg, 89,29%. DP 1.400 poin, 28 kg, 100,00%. Gap 5,00%. | **PASS** |
| Menu 3 dan Greedy saja | `3, 2, 1, 137, [Enter], 8`. | S2, Greedy saja, baseline P50. | 5.600 poin, 135 kg, sisa 2 kg. | **PASS** |
| Menu 4 dan DP saja | `4, S3, 2, 331, [Enter], 8`. | S3, DP saja, baseline P50. | 10.170 poin, 331 kg, sisa 0 kg. | **PASS** |
| Menu 5 dan perbandingan | `5, S1, 3, 620, [Enter], 8`. | Skor dan paket per solver cocok baseline. | Greedy 20.090 poin dan 617 kg. DP 20.150 poin dan 620 kg. | **PASS** |
| Menu 6 dan demo A | `6,2,S1,3,50,A,30,1,3,1,B,50,3,1,2,[Enter],8`. | Rating S1 menghasilkan 160 dan 220. | Greedy A, 30 kg, 160 poin. DP B, 50 kg, 220 poin. Gap 27,27%. | **PASS** |
| Menu 6 dengan bobot alternatif | Ulangi A dengan S2 dan S3. | Rumus bobot asli diterapkan. | S2 180/200 poin, gap 10,00%. S3 160/210 poin, gap 23,81%. | **PASS** |
| Demo C | `2,S1,2,28,[Enter],2,S1,2,56,[Enter],8`. | DP 1.400 dan 2.200 poin pada kapasitas berbeda. | ID berubah dari P002/P004/P006/P008 ke P002/P003/P005/P006/P008/P010. Kedua muatan penuh. | **PASS** |
| Menu 7, kembali dan keluar | `7,[Enter],8`. | Panduan tampil, menu terbuka kembali lalu selesai. | Semua langkah terlihat dengan kode 0. | **PASS** |
| Masukan salah lalu perbaikan | Coba menu `9` dan `x`, jumlah `dua` dan `0`, S9, mode 0, kapasitas `abc`, `-1`, `2666666` pada dua paket DP, ID kosong dan duplikat, berat `2.5` dan `0`, serta rating 0 dan 6. Setelah masing-masing penolakan masukkan nilai A yang sah. | Setiap kesalahan diberi pesan dan prompt diulang. | Pesan Indonesia tampil, lalu A tetap menghasilkan 160/220. | **PASS** |
| Pembatalan dan akhir input | Uji `/k` saat jumlah, skenario, rating dan layar panduan. Jalankan lagi lalu tutup stdin saat isian. | Kembali ke menu atau berhenti dengan bersih. | Empat pembatalan kembali. EOF memberi pesan penutup dan kode 0. | **PASS** |
| Penyebut nol | `2,S1,3,0,[Enter],8`. | Pilihan kosong, dua utilisasi N/A, gap N/A. | Kedua skor nol, semua metrik sesuai. | **PASS** |
| Keluaran satu panggilan | Pelaksanaan semua skenario pembanding. | Satu baris waktu dalam ms per solver. | 12 baris sesuai pemanggilan baseline, dengan penjelasan benchmark berulang. | **PASS** |
| Eksekusi langsung dan BAT Windows | `python -B "05 Source Code/interface/interactive_menu.py"`, `python -B "Source_Code/interface/interactive_menu.py"`, serta `.\RUN_PROGRAM.bat` di akar masing-masing. BAT juga dipanggil melalui `cmd.exe /d /s /c` dari CWD sementara. | Modul tampil di kedua struktur dan mampu membuka dataset. | Skor dan ID cocok. Launcher memakai fallback `python` yang terpasang. | **PASS** |
| Relokasi | Salin launcher, kode dan data ke jalur `Pindah & Uji (!) Program`. Salin paket ke `Paket Baru & Arsip (!)`. Jalankan BAT dari CWD lain. | Jalur dengan spasi dan karakter khusus berfungsi. | Demo A dan C cocok dengan baseline. | **PASS** |
| Pemulihan struktur data | Uji salinan dengan folder Dataset dihilangkan. Pilih `2,[Enter],8`. | Pesan jelas, kembali ke menu. | Program menyebut folder dataset yang harus diperiksa dan keluar dengan kode 0. | **PASS** |
| BAT ketika startup atau runtime gagal | Uji launcher dengan modul hilang, tanpa Python yang bisa ditemukan, dan dengan program uji yang keluar dengan kode 7. | Pesan Indonesia diikuti jeda, kode galat tetap tersedia. | Ketiga cabang menampilkan pesan dan `pause`. Kode 1, 1, dan 7. | **PASS** |
| Pemeriksaan dependensi opsional | `python -m pip install --dry-run --no-index -r .../requirements.txt` pada dua struktur. | Lingkungan grafik memenuhi pin. | Matplotlib 3.10.0 sudah tersedia pada host. | **PASS** |
| Integritas sumber penelitian | Hitung ulang SHA-256 berkas yang dicatat sebelum perubahan. | Solver asli, dataset, benchmark, naskah, gambar, dan ZIP lama tetap. | 261 hash identik. | **PASS** |
| PDF cheat sheet | Buka dengan parser dan tinjau kedua halaman hasil render Poppler. | Tepat dua halaman, isi terbaca dan data demo sesuai. | Dua halaman tampil dan diperiksa. | **PASS** |
| Jalur interpreter `py -3` yang berhasil | `py -3 -V`. | Memakai `py` jika ia menemukan Python 3.10+. | Launcher Windows `py` pada host melaporkan `No installed Python found!`. Jalur fallback `python` diuji. | **NOT RUN** |
| Klik ganda grafis di File Explorer | Aktivasi lewat antarmuka grafis. | Perilaku sama seperti pemanggilan BAT Windows. | Uji Windows dilakukan melalui PowerShell dan cmd dengan masukan otomatis. File Explorer tidak digunakan dalam pengujian ini. | **NOT RUN** |

Untuk latihan, gunakan [Panduan_Demo.md](../../Panduan_Demo.md) dari paket distribusi. Temuan uji tidak memerlukan revisi pada naskah atau benchmark.

