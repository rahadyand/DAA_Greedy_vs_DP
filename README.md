# Greedy vs Dynamic Programming — Pemilihan Paket Bantuan Bencana

Penelitian akademik mata kuliah **Desain dan Analisis Algoritma (DAA)** tentang perbandingan algoritma Greedy dan Dynamic Programming untuk memilih paket bantuan bencana dengan batas berat muatan kendaraan.

## Gambaran proyek

Pemilihan paket dimodelkan sebagai **0/1 Knapsack**: setiap paket dipilih seluruhnya atau tidak dipilih sama sekali. Tujuannya adalah memaksimalkan jumlah skor prioritas tanpa melebihi kapasitas berat kendaraan.

| Algoritma | Pendekatan | Karakteristik |
| --- | --- | --- |
| Greedy | Memprioritaskan rasio skor terhadap berat paket | Cepat, tetapi tidak selalu menghasilkan solusi optimal |
| Dynamic Programming (DP) | Mengevaluasi kombinasi paket berdasarkan kapasitas | Menghasilkan skor optimal untuk model 0/1 Knapsack |

Skor prioritas dibangun dari rating urgensi, kekurangan stok, dan jangkauan. Seluruh dataset merupakan simulasi akademik, bukan data operasional bantuan bencana.

## Hasil eksperimen

Ringkasan arsip benchmark yang telah diverifikasi dalam penelitian:

| Eksperimen | Dataset | Skenario | Observasi waktu | Greedy optimum | Median gap | Gap maksimum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Utama | 4 | 48 | 1.920 | 10 | 0,610% | 5,217% |
| Replikasi | 36 | 432 | 17.280 | 148 | 0,465% | 10,476% |
| **Gabungan** | **40** | **480** | **19.200** | **158 (32,92%)** | **0,478%** | **10,476%** |

Greedy mencapai skor optimal pada 158 dari 480 skenario. Median rasio median waktu DP terhadap Greedy per skenario adalah 16,94 kali pada gabungan eksperimen. Angka waktu bergantung pada perangkat dan protokol benchmark; optimalitas hanya berlaku dalam batas model yang diuji.

![Perbandingan waktu eksekusi solver](Hasil_Pengujian/figures/02_solver_runtime.png)

![Optimality gap algoritma Greedy](Hasil_Pengujian/figures/03_optimality_gap.png)

Baca [ringkasan hasil terverifikasi](Hasil_Pengujian/Ringkasan_Terverifikasi.md) untuk definisi metrik, protokol, dan rincian hasil.

## Struktur repository

~~~text
DAA_Greedy_vs_DP/
├── Artikel/                  # Artikel ilmiah final (PDF)
├── Dataset/                  # Dataset utama, generator, dan kamus data
├── Hasil_Pengujian/           # Data benchmark, replikasi, manifest, dan grafik
│   ├── figures/
│   ├── pilot/
│   ├── primary/
│   └── replications/
├── Source_Code/              # Implementasi algoritma dan eksperimen
│   ├── interface/            # Menu interaktif
│   ├── specification/        # Rancangan algoritma dan rencana uji
│   ├── tests/                # Unit test
│   ├── greedy.py
│   ├── dynamic_programming.py
│   ├── main.py
│   ├── run_experiments.py
│   └── analyze_results.py
├── RUN_PROGRAM.bat           # Launcher Windows
├── Panduan_Demo.md
├── CHEAT_SHEET_PROGRAM.pdf
└── README.md
~~~

## Instalasi dan penggunaan

**Prasyarat:** Python 3.10 atau lebih baru dan Git.

~~~powershell
git clone https://github.com/rahadyand/DAA_Greedy_vs_DP.git
cd DAA_Greedy_vs_DP
python --version
~~~

Solver, menu, runner, dan unit test menggunakan pustaka standar Python. Matplotlib diperlukan untuk analisis dan pembuatan grafik.

~~~powershell
python -m pip install -r Source_Code/requirements.txt
~~~

### Menu interaktif

Di Windows, klik ganda `RUN_PROGRAM.bat` atau jalankan:

~~~powershell
.\RUN_PROGRAM.bat
~~~

Alternatif menggunakan Python:

~~~powershell
python -B Source_Code/interface/interactive_menu.py
~~~

Menu menyediakan contoh 50 kg, dataset 10, 30, 50, dan 100 paket, serta input manual. Pilih metode Greedy, DP, atau keduanya. Untuk dataset dan input manual, pilih skema bobot S1/S2/S3 dan kapasitas dalam kg.

### Antarmuka baris perintah

~~~powershell
python -B Source_Code/main.py --list
python -B Source_Code/main.py --sample --algorithm both
python -B Source_Code/main.py --instance N010-R000-BASE-P25-S1 --algorithm both
~~~

Gunakan `--algorithm greedy` atau `--algorithm dp` untuk menjalankan satu algoritma saja. Contoh instans terakhir memiliki kapasitas 28 kg: Greedy menghasilkan 1.330 poin pada 25 kg, sedangkan DP menghasilkan 1.400 poin pada 28 kg (gap 5%).

## Pengujian dan reproduksi

Jalankan di akar repository menggunakan PowerShell:

~~~powershell
$env:PYTHONPATH = (Resolve-Path "Source_Code").Path
$env:PYTHONDONTWRITEBYTECODE = "1"
python -B -m unittest discover -s Source_Code/tests -v
python -B Source_Code/run_experiments.py --audit-only
~~~

Paket penelitian menyertakan 14 unit test, verifikasi DP dengan enumerasi pada 100 instans acak, dan audit 48 skenario utama.

Ulangi benchmark dan analisis ke direktori terpisah agar arsip penelitian asli tidak tertimpa:

~~~powershell
python -B Source_Code/run_experiments.py --mode pilot --repetitions 5 --output-dir Reproduksi/pilot
python -B Source_Code/run_experiments.py --mode primary --memory --output-dir Reproduksi/primary
python -B Source_Code/run_experiments.py --mode replications --output-dir Reproduksi/replications
python -B Source_Code/analyze_results.py --primary-dir Reproduksi/primary --replication-dir Reproduksi/replications --charts-dir Reproduksi/figures
~~~

Folder `Reproduksi/` diabaikan oleh Git agar data hasil pengulangan tidak tercampur dengan arsip eksperimen historis.

## Dokumentasi dan artikel

- [Artikel ilmiah final (PDF)](Artikel/Artikel_DAA_Greedy_vs_DP.pdf)
- [Panduan demo](Panduan_Demo.md)
- [Cheat sheet program (PDF)](CHEAT_SHEET_PROGRAM.pdf)
- [Desain algoritma](Source_Code/specification/algorithm_design.md)
- [Rencana pengujian](Source_Code/specification/test_plan.md)
- [Kamus data](Dataset/data_dictionary.md)
- [Formulasi skor prioritas](Dataset/priority_scoring.md)
- [Audit akhir source code](FINAL_SOURCE_CODE_AUDIT.md)
- [Catatan perubahan](SOURCE_CODE_CHANGELOG.md)

## Kolaborasi dan kontribusi

- [Panduan kontribusi dan alur kerja Git](CONTRIBUTING.md)
- [Catatan tanggung jawab dan bukti kontribusi tim](CONTRIBUTORS.md)

---

Proyek akademik DAA. Hasil dan keterbatasan penelitian perlu dipertimbangkan sebelum penerapan pada kondisi bantuan bencana nyata.
