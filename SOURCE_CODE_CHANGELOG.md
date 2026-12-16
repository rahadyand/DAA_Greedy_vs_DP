# Catatan perubahan kode sumber

Audit Master Prompt 5.1 untuk paket dosen. Pembandingnya adalah `11 Final Submission/Final_Project_DAA.zip` (94 berkas) dan `11 Final Submission/Final_Project_DAA_v5.1.zip` (99 berkas). Kedua arsip lolos cek CRC. Perbandingan nama dan isi byte demi byte menunjukkan lima penambahan, dua perubahan, dan nol penghapusan. Semua 99 berkas pada arsip 5.1 cocok dengan folder portabel sebelum perakitan paket ini. Folder proyek tidak memiliki riwayat Git yang dapat dipakai.

Status di kolom ketiga berlaku untuk **perubahan 5.1**. Untuk baris distribusi, jalur relatif terhadap `Final_Project_DAA/` pada kedua arsip. Kolom uji membedakan bukti historis 5.1 dan verifikasi 5.2.

| File path | Purpose | Change status | Verified changes | Test status |
| --- | --- | --- | --- | --- |
| `Source_Code/interface/interactive_menu.py` | Menu interaktif Indonesia | New | Modul baru pada arsip 5.1. Ia memanggil `main.SOLVERS`, `load_bundle`, `score` dan metrik yang telah ada. | 5.1: semua opsi dan skenario demo lulus. 5.2: semua opsi dijalankan ulang dari salinan luar proyek. |
| `RUN_PROGRAM.bat` | Peluncur Windows | New | Launcher baru memakai `%~dp0`, cek interpreter, dan jeda saat gagal. Berkas ini identik dengan launcher di akar proyek. | 5.1: PowerShell, cmd, relokasi, dan jalur galat lulus. 5.2: PowerShell dan cmd dari salinan luar proyek serta hasil ekstraksi lulus. |
| `CHEAT_SHEET_PROGRAM.pdf` | Panduan dua halaman | New | PDF masuk pertama kali pada 5.1. Paket 5.2 menggunakan nama folder paket yang baru dalam salinan PDF. | 5.1: dua halaman dirender. 5.2: dua halaman dibuka, diekstrak dan diperiksa secara visual. |
| `Panduan_Demo.md` | Skrip demo A–C | New | Panduan baru memuat urutan isian, hasil, dan durasi. 5.2 memperbarui rujukan nama folder dan ZIP. | 5.1: ketiga demo lulus. 5.2: A–C diulang dan skor cocok. |
| `Source_Code/tests/Laporan_Uji_Program_Interaktif.md` | Rekam uji menu dan prosedur manual 5.1 | New | Catatan uji ditambahkan pada 5.1. Dipertahankan secara verbatim dalam paket final. | 5.1: rekam hasil pengujian historis. 5.2: prosedur dijalankan ulang dan dicatat terpisah di audit final. |
| `Source_Code/README.md` | Dokumentasi kode dan menu | Updated | Diff 5.1 menambah bagian launcher, opsi, dan tautan panduan. Paket 5.2 menyatukan petunjuk pada satu `README.md` di akar. | 5.1: jalur lama tercatat. 5.2: perintah README akar dijalankan dari salinan luar proyek. |
| `README_Submission.md` | Petunjuk paket tugas lengkap | Updated | Diff 5.1 menambah bagian menjalankan menu. Panduan tersebut digantikan oleh README akar paket kode ini. | 5.2: petunjuk menu diuji melalui README baru. |
| `Source_Code/{greedy,dynamic_programming,brute_force,main,metrics,data_loader,run_experiments,analyze_results}.py` | Solver, CLI, validasi, runner dan analisis | Retained | Semua modul inti byte-identik sebelum dan sesudah 5.1. Penyesuaian jalur portabel loader dan skrip eksperimen sudah ada pada pembanding. | 5.1: CLI asli dan audit data lulus. 5.2: CLI, audit, tiga run, analisis dan pemeriksaan hash lulus. |
| `Source_Code/requirements.txt` | Dependensi analisis | Retained | Pin `matplotlib==3.10.0` identik. Menu, solver, runner, dan tes memakai pustaka standar. | 5.1: dependensi terpasang diperiksa. 5.2: lulus di host terpasang. Pemasangan dari venv kosong tercatat di audit final. |
| `Source_Code/tests/test_*.py`, `Source_Code/specification/*.md` | Suite asli dan fixture | Retained | Semua berkas cocok byte demi byte di kedua arsip. | 5.1: 14 lulus. 5.2: 14 lulus dari salinan dan hasil ekstraksi. |
| `Dataset/` | Input utama, skenario, generator, dan rubrik | Retained | Keempat set, CSV skenario, serta generator dan dokumentasi identik. | 5.1 dan 5.2: empat set dan 48 skenario utama lulus. |
| `Hasil_Pengujian/` | Arsip utama, replikasi, manifest, angka dan grafik | Retained | Semua salinan hasil yang ada identik pada kedua arsip. Paket 5.2 menambahkan pilot historis dari proyek. Tiga CSV pilot byte-identik dengan aslinya. Manifest distribusi pilot memakai alias relatif `Dataset`, menghapus jalur interpreter pribadi, dan mencatat hash manifest sumber. | 5.2: hasil historis dan reproduksi baru diverifikasi terpisah dengan skrip analisis. |
| `Artikel_Ilmiah.{docx,pdf}`, `Slide_Presentasi.{pptx,pdf}`, `Link_Jurnal_Tujuan.txt` | Komponen pengumpulan tugas lengkap | Retained | Kelima berkas identik pada kedua arsip. Disimpan di paket tugas lengkap dan di luar paket kode ini. | Tetap tersedia dalam arsip 5.1. Berkas tidak diedit pada 5.2. |

## Jalur tambahan pada proyek penelitian

| File path | Purpose | Change status | Verified changes | Test status |
| --- | --- | --- | --- | --- |
| `RUN_PROGRAM.bat` | Launcher di akar proyek | New | Salinan byte-identik dari launcher baru yang dibandingkan di kedua arsip. | 5.1: jalur akar diuji. 5.2: launcher salinan diuji ulang. |
| `05 Source Code/interface/interactive_menu.py` | Modul interaktif penelitian | New | Salinan byte-identik dari modul baru pada arsip 5.1. | 5.2: modul yang sama diuji pada jalur portabel. |
| `11 Final Submission/CHEAT_SHEET_PROGRAM.pdf`, `11 Final Submission/Panduan_Demo.md` | Salinan panduan di luar folder portabel | New | Isi cocok dengan tambahan baru pada arsip 5.1. | 5.2: panduan yang disalurkan ke paket diperiksa kembali. |
| `06 Tests/Laporan_Uji_Program_Interaktif.md` | Salinan rekam uji penelitian | New | Cocok dengan tambahan 5.1 setelah menyesuaikan satu tautan relatif ke panduan demo. | 5.2: periksa ulang prosedur dari salinan paket. |
| `05 Source Code/README.md` | README proyek penelitian | Unverified | Bagian menu dan launcher ada. Versi lebih awal dari README pada jalur proyek ini tidak tersedia. Diff arsip hanya memverifikasi README portabel. | 5.2: petunjuk paket final diverifikasi secara terpisah. |

[Audit paket akhir](FINAL_SOURCE_CODE_AUDIT.md)

