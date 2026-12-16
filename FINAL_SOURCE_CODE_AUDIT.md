# Audit akhir paket kode sumber DAA

**READY FOR SOURCE CODE SUBMISSION**

Audit dilakukan pada 2 Desember 2026 (WIB), menggunakan Windows dan CPython 3.10.10. Paket dirakit di `11 Final Submission/Source_Code_DAA_Final/`, kemudian disalin ke subfolder sementara di luar proyek dengan spasi, `&` dan `!` pada jalurnya. Uji portabilitas membuktikan bahwa loader dan runner menggunakan Dataset dan Reproduksi dari salinan itu. Uji ekstraksi memakai direktori sementara yang kedua.

## Hasil pemeriksaan yang dilakukan

| Pemeriksaan | Perintah atau masukan | Harapan | Observasi | Status |
| --- | --- | --- | --- | --- |
| Inventaris perubahan 5.1 | Bandingkan CRC, nama dan byte dari dua arsip sebelumnya. | Perubahan dapat ditelusuri. | 94 menjadi 99 berkas. Lima baru, dua README diperbarui, nol penghapusan. Seluruh 99 berkas cocok dengan folder portabel sebelum 5.2. | **PASS** |
| Launcher Windows dari folder salinan | PowerShell `.\RUN_PROGRAM.bat`, masukkan `1, Enter, 8`. Ulangi dari CWD lain lewat `cmd.exe /d /s /c` dan jalur absolut BAT. | Menu menerima input dan keluar kode 0. | Menu tampil, contoh keluar 160/220. Panggilan BAT dari luar CWD juga menjalankan demo manual. Interpreter `python` dipakai. | **PASS** |
| Menu interaktif | `python -B "Source_Code/interface/interactive_menu.py"`. Jalankan opsi 1–8, S1–S3, ketiga mode, Enter setelah hasil, dan batal dengan `/k`. | Semua jalur berjalan dan menampilkan hasil sesuai mode. | Semua opsi teruji, termasuk panduan, kembali, keluar dan satu baris waktu per solver. | **PASS** |
| Demo A manual | `6,2,S1,3,50,A,30,1,3,1,B,50,3,1,2,Enter,8`. | 160 dan 220 poin. | Greedy A, 30 kg, 160 poin. DP B, 50 kg, 220 poin. Gap 27,27%. | **PASS** |
| Demo B dan C | `2,S1,3,28,Enter,8`. Ulangi DP saja dengan `2,S1,2,28` lalu `2,S1,2,56`. | B membandingkan skor dan gap. C mengubah pilihan DP dengan kapasitas berbeda. | B 1.330 dan 1.400 poin, gap 5,00%. C 1.400 dan 2.200 poin, ID berubah. | **PASS** |
| Empat dataset dan skenario | Menu `2,S1,3,28`; `3,S2,1,137`; `4,S3,2,331`; `5,S1,3,620`. `python -B "Source_Code/run_experiments.py" --audit-only`. | Semua ukuran dapat dipakai dan audit data lulus. | Empat ukuran menghasilkan keluaran. Audit memvalidasi 48 kondisi dan 4 set. | **PASS** |
| Masukan salah dan pemulihan | Menu `9` atau `x`, jumlah `dua` atau `0`, skenario S9, mode 9, kapasitas 28.5 atau -1, ID kosong/duplikat, berat nonangka, rating 9. Masukkan nilai sah, atau batal dengan `/k`. | Pesan Indonesia muncul dan isian bisa diulang. | Semua penolakan dan percobaan ulang tervalidasi. Kapasitas 0 menghasilkan gap N/A. | **PASS** |
| Perintah CLI terdokumentasi | `python --version` dan `python -B "Source_Code/main.py"` dengan `--list`, `--sample --algorithm both`, dan `--instance N010-R000-BASE-P25-S1` pada ketiga mode. | Daftar, skor, berat dan gap cocok. | 48 ID, skor contoh 160/220, skor P25 1.330/1.400, gap 5,00%. | **PASS** |
| Unit test asli | Set `$env:PYTHONPATH = (Resolve-Path "Source_Code").Path`. Jalankan `python -B -m unittest discover -s "Source_Code/tests" -v`. | Semua fixture dan pemeriksaan algoritma lulus. | 14 lulus pada salinan. Suite mencakup uji oracle atas 100 instans acak. | **PASS** |
| Dependensi pada host yang tersedia | `python -m pip install -r "Source_Code/requirements.txt"` dari salinan. | Matplotlib 3.10.0 dapat dipakai untuk analisis. | Perintah selesai dengan kode 0. Pin sudah terpasang dan enam grafik berhasil dibuat. | **PASS** |
| Mengunduh dependensi ke venv kosong | `python -m venv`, lalu Python di venv menjalankan `-m pip install --retries 0 --timeout 8 --disable-pip-version-check -r "Source_Code/requirements.txt"`. | Indeks memberi Matplotlib 3.10.0. | pip keluar kode 1 dan tidak memperoleh distribusi. Pemeriksaan langsung indeks PyPI juga gagal karena DNS pada host (getaddrinfo 11001). Semua 14 tes lulus di venv tersebut. Pada mesin tanpa Matplotlib, tahap analisis grafik memerlukan akses ke indeks atau wheel yang kompatibel. | **FAIL** |
| Reproduksi pilot, utama, replikasi | Jalankan tiga perintah runner dari README ke `Reproduksi/{pilot,primary,replications}`. | Run baru tersimpan terpisah dengan jumlah yang diharapkan. | 48/48 pilot (480 waktu), 48/48 utama (1.920 waktu), 432/432 replikasi (17.280 waktu), dan 96 pengamatan memori berstatus PASS. | **PASS** |
| Analisis, generator, dan retest arsip | Jalankan perintah `analyze_results.py` dari README. Verifikasi input/hasil dari arsip dengan `verify_run`, bandingkan input replikasi dan keluaran deterministik. | Ringkasan, sensitivitas, grafik dan pilihan paket sesuai. | Enam PNG baru dibuka. Ke-45 CSV input replikasi dan semua ID serta skor deterministik cocok dengan arsip. Waktu tersimpan di run baru. | **PASS** |
| Proteksi arsip dan proyek asli | Coba runner dengan `--output-dir Hasil_Pengujian/primary` di salinan. Bandingkan hash arsip dan sumber. | Runner menolak menimpa hasil. | Kode 2 dengan pesan `result files already exist`. Hash arsip salinan cocok dengan paket, dan 276 hash berkas asal tetap identik. | **PASS** |
| Dokumentasi dan PDF | Buka 2 halaman cheat sheet hasil render, baca demo A–C, cek tautan relatif. | Panduan menyebut folder paket yang tepat dan memberi input yang dapat diulang. | PDF berjumlah dua halaman. Jalur dan angka demo cocok dengan hasil uji. | **PASS** |
| ZIP dan uji setelah ekstraksi | Cek CRC dan isi `Source_Code_DAA_Final.zip`, ekstrak di lokasi baru, cocokkan byte, jalankan BAT yang tercantum pada langkah cepat dan suite tes. | Akar dan berkas lengkap, launcher membuka menu. | 99 berkas, isi cocok. Launcher dari folder hasil ekstraksi menjalankan demo manual 50 kg dengan skor 160/220, dan 14 tes lulus. | **PASS** |
| Klik ganda File Explorer | Klik ganda `RUN_PROGRAM.bat` melalui UI Windows. | Jendela menu terbuka. | Skrip yang sama dijalankan di Windows melalui PowerShell dan cmd dari folder ekstraksi. Aksi klik ganda GUI belum diamati. | **NOT RUN** |
| Interpreter `py -3` dengan instalasi terdaftar | Periksa `py -3 -V` pada host. | `py` memilih Python 3.10+. | `py` pada host tidak menemukan instalasi terdaftar. Launcher berhasil lewat `python` di PATH. | **NOT RUN** |

Pada tabel masukan, setiap koma menandai masukan berikutnya. **Enter** berarti baris kosong untuk kembali ke menu. Detail uji 5.1 tetap tersedia di [laporan historis](Source_Code/tests/Laporan_Uji_Program_Interaktif.md). Uji di atas berasal dari tahap 5.2.

## Isi paket dan provenance

- Paket memuat CLI, menu, dua solver yang tervalidasi, oracle, tes, fixture, empat set data, skenario, generator, runner, script analisis, dependensi, dan panduan. Tidak ada berkas wajib yang hilang.
- Struktur `Source_Code/`, `Dataset/`, dan `Hasil_Pengujian/` dipertahankan. Tahap 5.2 tidak memerlukan perubahan import atau jalur di kode Python. Pilot historis ditambahkan dengan manifest distribusi yang mengikuti skema alias paket. Hash kode dan data historis serta hash manifest sumber terpelihara.
- Arsip `daa-primary-v2` dan `daa-replications-v2` tetap menjadi sumber angka naskah. Benchmark uji ini menghasilkan waktu baru dan ID run baru pada salinan sementara. Keluaran baru berada di `Reproduksi/` pada salinan uji. Arsip kiriman hanya memuat hasil historis terverifikasi, dengan pilot terpisah.
- Daftar isi diperiksa untuk bytecode, cache, venv, file sementara, kredensial, jalur profil pribadi dan duplikasi dokumen. Paket kode menggunakan satu README akar. Artikel, slide, email, bukti demo mentah, paket lama dan run baru dari uji portabilitas berada di luar ZIP kode.

[README](README.md) · [Catatan perubahan](SOURCE_CODE_CHANGELOG.md) · [Ringkasan hasil historis](Hasil_Pengujian/Ringkasan_Terverifikasi.md)

