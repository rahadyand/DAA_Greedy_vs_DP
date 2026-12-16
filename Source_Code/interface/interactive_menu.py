"""Menu terminal untuk latihan dan demo 0/1 Knapsack."""

from pathlib import Path
import sys
from time import perf_counter_ns

# Jalankan dari lokasi mana pun, dengan solver di direktori induk.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data_loader import DATA_DIR, WEIGHTS, load_bundle, score
from dynamic_programming import MAX_CELLS
from main import SOLVERS
from metrics import Item, optimality_gap, utilization, verify_solution


MENU = """\n=== Pemilihan Paket Bantuan (0/1 Knapsack) ===
1. Jalankan contoh sederhana
2. Gunakan dataset 10 paket
3. Gunakan dataset 30 paket
4. Gunakan dataset 50 paket
5. Gunakan dataset 100 paket
6. Masukkan data paket secara manual
7. Lihat panduan algoritma
8. Keluar"""

SIZES_BY_MENU = {"2": 10, "3": 30, "4": 50, "5": 100}
ALGORITHMS = {"1": "greedy", "2": "dp", "3": "both"}
ALGORITHM_NAMES = {"greedy": "Greedy", "dp": "Dynamic Programming (DP)"}
CRITERIA_LABELS = ("Urgensi", "Kekurangan stok", "Jangkauan manfaat")
SAMPLE = (Item("A", 10, 60), Item("B", 20, 100), Item("C", 30, 120))


class BackToMenu(Exception):
    """Pengguna membatalkan alur yang sedang berjalan."""


def ask(prompt):
    value = input(prompt).strip()
    if value.lower() == "/k":
        raise BackToMenu
    return value


def choose(prompt, options, error):
    while True:
        value = ask(prompt).upper()
        if value in options:
            return options[value]
        print(error)


def ask_integer(prompt, minimum=0, maximum=None):
    while True:
        raw = ask(prompt)
        if raw.isascii() and raw.isdecimal():
            try:
                value = int(raw)
            except ValueError:
                print("Angka terlalu panjang. Masukkan angka yang lebih pendek.")
                continue
            if minimum <= value and (maximum is None or value <= maximum):
                return value
        limits = f"{minimum} sampai {maximum}" if maximum is not None else f"minimal {minimum}"
        print(f"Masukkan bilangan bulat {limits}.")


def select_scenario():
    print("\nPilih bobot (urgensi / kekurangan stok / jangkauan manfaat)")
    choices = {}
    for number, (scenario, weights) in enumerate(WEIGHTS.items(), start=1):
        print(f"{number}. {scenario} ({' / '.join(map(str, weights))})")
        choices[str(number)] = choices[scenario] = scenario
    return choose("Skenario [1-3 atau S1-S3]: ", choices, "Pilih S1, S2, atau S3.")


def select_algorithm():
    print("\n1. Greedy\n2. Dynamic Programming (DP)\n3. Bandingkan keduanya")
    return choose("Algoritma [1-3]: ", ALGORITHMS, "Pilih algoritma 1, 2, atau 3.")


def select_capacity(count, mode):
    if mode == "greedy":
        return ask_integer("Kapasitas kendaraan (kg, boleh 0): ")
    maximum = MAX_CELLS // (count + 1) - 1
    if maximum < 0:
        print("Jumlah paket melampaui batas tabel DP. Coba dengan jumlah yang lebih kecil.")
        raise BackToMenu
    return ask_integer(f"Kapasitas kendaraan (kg, 0-{maximum} untuk DP): ", maximum=maximum)


def ask_unique_id(existing):
    while True:
        key = ask("ID paket (unik, misalnya A): ")
        if not key or not key.isprintable():
            print("ID paket wajib diisi dengan karakter yang dapat ditampilkan.")
        elif key in existing:
            print("ID paket sudah dipakai. Masukkan ID yang berbeda.")
        else:
            return key


def percent(value):
    return f"{value:.2f}%".replace(".", ",") if value is not None else "N/A"


def show_results(items, capacity, mode, names=None):
    if names is None:
        names = {}
    print(f"\n{len(items)} paket | Kapasitas kendaraan: {capacity} kg")
    lookup = {item.package_id: item for item in items}
    outcomes = {}
    for label in SOLVERS if mode == "both" else (mode,):
        solver = SOLVERS[label]
        start = perf_counter_ns()
        solution = solver(items, capacity)
        elapsed_ms = (perf_counter_ns() - start) / 1_000_000
        verify_solution(items, capacity, solution)
        outcomes[label] = solution
        print(f"\n{ALGORITHM_NAMES[label]}")
        print("Paket terpilih")
        if not solution.selected_ids:
            print("  (kosong)")
        for key in solution.selected_ids:
            item = lookup[key]
            name = f" ({names[key]})" if key in names else ""
            print(f"  {key}{name} | {item.weight_kg} kg | {item.priority_score} poin")
        print(f"Total berat: {solution.total_weight_kg} kg")
        print(f"Total prioritas: {solution.total_priority_score} poin")
        print(f"Sisa kapasitas: {solution.remaining_capacity_kg} kg")
        print(f"Utilisasi: {percent(utilization(solution.total_weight_kg, capacity))}")
        print(f"Waktu demo (1 kali): {elapsed_ms:.3f} ms".replace(".", ","))
    if mode == "both":
        gap = optimality_gap(outcomes["greedy"].total_priority_score,
                             outcomes["dp"].total_priority_score)
        print(f"\nGap optimalitas Greedy: {percent(gap)}")
    print("\nCatatan waktu demo: satu pemanggilan per solver. Artikel memakai benchmark berulang.")


def research_demo(size):
    try:
        cases = load_bundle(DATA_DIR, primary=True)
    except OSError:
        print(f"Dataset tidak dapat dibuka. Periksa folder {DATA_DIR.name} dan berkas CSV-nya.")
        return
    except ValueError:
        print(f"Dataset tidak lolos validasi. Pulihkan berkas asli di folder {DATA_DIR.name}.")
        return
    scenario = select_scenario()
    mode = select_algorithm()
    available = {
        case.capacity_rule: case
        for case in cases.values()
        if len(case.items) == size and case.scenario_id == scenario
    }
    example = available["FIX80"]
    print("Pilihan kapasitas dari penelitian (kg): "
          + ", ".join(f"{rule} = {case.capacity_kg}" for rule, case in available.items()))
    print("Anda juga boleh memasukkan kapasitas lain.")
    capacity = select_capacity(size, mode)
    print(f"\nDataset {size} paket | Skenario {scenario}")
    show_results(example.items, capacity, mode, {p.package_id: p.name for p in example.packages})


def manual_demo():
    count = ask_integer("Jumlah paket: ", minimum=1)
    scenario = select_scenario()
    mode = select_algorithm()
    capacity = select_capacity(count, mode)
    items = {}
    print("\nMasukkan rating 1 (terendah) sampai 5 (tertinggi) untuk setiap kriteria.")
    for i in range(count):
        print(f"\nPaket {i + 1} dari {count}")
        key = ask_unique_id(items)
        weight = ask_integer("Berat paket (kg bulat, minimal 1): ", minimum=1)
        ratings = tuple(ask_integer(f"{label} (1-5): ", minimum=1, maximum=5)
                        for label in CRITERIA_LABELS)
        priority = score(ratings, WEIGHTS[scenario])
        items[key] = Item(key, weight, priority)
        print(f"Skor {key} berdasarkan {scenario}: {priority} poin")
    print(f"\nData manual | Skenario {scenario}")
    show_results(tuple(items[key] for key in sorted(items)), capacity, mode)


def show_guide():
    print("""
Greedy
  Urutkan menurut rasio skor terhadap berat. Jika rasio sama, dahulukan ID
  yang lebih kecil. Ambil paket yang muat dan terus periksa paket berikutnya.
  Pemilihan awal bisa menghalangi kombinasi dengan skor total lebih tinggi.

Dynamic Programming (DP)
  Untuk setiap paket dan kapasitas, bandingkan skor saat paket dilewati
  dengan skor saat diambil dari baris sebelumnya. Ini membatasi tiap paket
  agar dipilih paling banyak sekali. Telusuri tabel untuk memperoleh optimum.

Membaca perbandingan
  Utilisasi = total berat / kapasitas x 100%.
  Gap = (skor DP - skor Greedy) / skor DP x 100%.
  N/A muncul saat penyebutnya nol. Waktu demo diukur sekali per solver.
  Artikel menggunakan waktu benchmark dari pemanggilan berulang.""")


def main():
    try:
        while True:
            print(MENU)
            selection = input("Pilih menu [1-8]: ").strip()
            if selection == "8":
                print("Program selesai. Terima kasih.")
                return 0
            if selection not in ("1", "6", "7") and selection not in SIZES_BY_MENU:
                print("Pilihan menu tidak valid. Masukkan angka 1 sampai 8.")
                continue
            print("\nKetik /k kapan saja dalam isian untuk kembali ke menu utama.")
            try:
                if selection == "1":
                    print("Contoh teori siap pakai | Skor langsung | Greedy dan DP")
                    show_results(SAMPLE, 50, "both")
                elif selection == "6":
                    manual_demo()
                elif selection == "7":
                    show_guide()
                else:
                    research_demo(SIZES_BY_MENU[selection])
                ask("\nTekan Enter untuk kembali ke menu utama.")
            except BackToMenu:
                print("\nKembali ke menu utama.")
    except (EOFError, KeyboardInterrupt):
        print("\nProgram selesai.")
        return 0
    except MemoryError:
        print("\nMemori tidak cukup. Coba lagi dengan jumlah paket atau kapasitas lebih kecil.",
              file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError):
        print("\nProgram mengalami galat saat menjalankan solver. Periksa berkas proyek dan instalasi Python.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

