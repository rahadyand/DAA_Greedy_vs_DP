# Panduan kontribusi

Repository ini menyimpan proyek penelitian akademik DAA beserta kode sumber, data simulasi dan arsip eksperimennya. Perubahan baru harus dapat ditinjau kembali dan tidak mengubah atribusi pekerjaan lama.

## Alur kolaborasi

1. Gunakan akun GitHub masing-masing. Pemilik repository mengundang anggota sebagai collaborator apabila akses tulis diperlukan.
2. Clone repository, perbarui `main`, kemudian buat branch sesuai pekerjaan.
3. Kerjakan perubahan nyata dan periksa diff sebelum commit.
4. Jalankan pengujian relevan, catat hasil aktual, lalu push branch.
5. Ajukan Pull Request (PR) ke `main`, jelaskan perubahan dan hasil verifikasi.
6. Setelah ditinjau, gabungkan PR dengan merge yang mempertahankan commit individu.

Contoh di PowerShell:

~~~powershell
git clone https://github.com/rahadyand/DAA_Greedy_vs_DP.git
cd DAA_Greedy_vs_DP
git config user.name "Nama sendiri"
git config user.email "Email yang terhubung dengan akun GitHub sendiri"
git switch main
git pull --ff-only origin main
git switch -c improvement/nama-pekerjaan
~~~

Jangan menggunakan akun atau identitas anggota lain. Email noreply GitHub dapat digunakan untuk menjaga privasi.

## Pembagian area kerja

| Area | Branch yang disarankan | Pemeriksaan |
| --- | --- | --- |
| Algoritma, CLI, integrasi dan dokumentasi utama | `improvement/algorithm` | Unit test, contoh CLI, tautan README |
| Dataset dan dokumentasinya | `improvement/dataset` | Audit 48 skenario dan 4 set utama; periksa digest dan lokasi generator |
| Pengujian dan dokumentasi hasil | `improvement/testing` | Unit test, kesesuaian test plan, bukti hasil aktual |

Pembagian di atas adalah area tanggung jawab yang diusulkan untuk pekerjaan lanjutan, bukan pernyataan bahwa semua file lama dibuat oleh anggota tertentu.

## Pemeriksaan sebelum commit

- Jalankan `git status --short` dan periksa file yang akan diubah.
- Gunakan `git add <file>` untuk staging file terkait saja.
- Tinjau `git diff --cached` dan pastikan tidak ada perubahan tak disengaja atau data sensitif.
- Jika mengubah algoritma atau pengujian, jalankan suite unit test.
- Jika memvalidasi data, lakukan audit tanpa menimpa CSV asli.
- Jangan mengubah arsip benchmark historis agar terlihat sebagai pekerjaan baru. Simpan hasil pengulangan di `Reproduksi/`.
- Bila menambah laporan, gunakan hasil pengukuran atau pengujian yang sungguh dilakukan; catat batasan dan kegagalan apabila ada.
- Jangan mengubah commit lama dengan amend, rebase, atau force-push untuk menyesuaikan persentase kontribusi.

### Unit test

~~~powershell
$env:PYTHONPATH = (Resolve-Path "Source_Code").Path
$env:PYTHONDONTWRITEBYTECODE = "1"
python -B -m unittest discover -s Source_Code/tests -v
~~~

### Audit dataset

~~~powershell
python -B Source_Code/run_experiments.py --audit-only
~~~

## Commit message dan PR

Gunakan pesan yang menjelaskan perubahan sebenarnya, misalnya:

- `docs(dataset): update dataset reproducibility instructions`
- `test: add regression coverage for solver input`
- `docs(test): record verified test results`
- `fix(cli): correct validation error message`

Pesan tersebut merupakan contoh, bukan daftar commit yang harus dibuat. Jika tidak ada perubahan yang substantif, tidak perlu membuat commit kosong.

PR sebaiknya menjelaskan tujuan, file yang berubah, hasil pemeriksaan, serta tautan atau artefak pendukung. Apabila pekerjaan dilakukan bersama, kredit co-author diberikan hanya kepada orang yang benar-benar ikut mengerjakan perubahan terkait.

Setelah PR digabungkan, perbarui [catatan kontribusi](CONTRIBUTORS.md) dengan bukti yang dapat diperiksa.
