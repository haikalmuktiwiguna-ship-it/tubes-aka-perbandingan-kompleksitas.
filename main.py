"""
main.py — Aplikasi terminal Tugas Besar Analisis Kompleksitas Algoritma
Judul : Analisis Perbandingan Kompleksitas Algoritma
Kasus : Pengurutan data — Iteratif (Insertion Sort) vs Rekursif (Merge Sort)

Jalankan:  python main.py

Pemetaan APPLICATION REQUIREMENT ke program:
  Fitur 1  Antarmuka utama ...................... main()                  -> menu utama
  Fitur 2  User memilih iteratif / rekursif ..... menu_pilih_algoritma()  -> menu [1]
  Fitur 3  User menentukan input size ........... menu_input_size()       -> menu [2]
  Fitur 4  Tabel perbandingan running time ...... menu_tabel()            -> menu [3]
  Fitur 5  Visualisasi grafik running time ...... menu_grafik()           -> menu [4]

Deskripsi Tugas Besar poin 5 (analisis efisiensi + kelas kompleksitas):
  menu_analisis() -> menu [5]
"""

from __future__ import annotations

import os
import time
from pathlib import Path

from algoritma import (ALGORITMA, KOMPLEKSITAS_TEORITIS, SKENARIO, generate_data,
                       insertion_sort_iteratif, merge_sort_rekursif)
from benchmark import (NAMA_SKENARIO, UKURAN_BAWAAN, UKURAN_RINGKAS, format_tabel,
                       jalankan_benchmark, ringkasan_kompleksitas, simpan_csv)
from visualisasi import (grafik_ascii, matplotlib_tersedia, simpan_grafik_gabungan,
                         simpan_grafik_png)

if os.name == "nt":
    os.system("")  # aktifkan warna ANSI di terminal Windows

C, H, K, M, B, D, R = "\033[96m", "\033[92m", "\033[93m", "\033[91m", "\033[1m", "\033[2m", "\033[0m"
# Selalu di folder program (bukan folder tempat terminal dibuka)
FOLDER_HASIL = Path(__file__).resolve().parent / "hasil"

NAMA_PILIHAN = {
    ("iteratif",): "Iteratif saja (Insertion Sort)",
    ("rekursif",): "Rekursif saja (Merge Sort)",
    ("iteratif", "rekursif"): "Iteratif & Rekursif (dibandingkan)",
}

# Pengaturan yang dipilih user lewat menu [1] dan [2]
PENGATURAN = {"algoritma": ("iteratif", "rekursif"), "ukuran": list(UKURAN_BAWAAN)}

# Hasil uji running time terakhir: {skenario: [baris hasil per n]}
# Diisi menu [3], dipakai menu [4] (grafik) dan menu [5] (analisis).
HASIL: dict[str, list[dict]] = {}


# ===========================================================================
# Helper input / tampilan
# ===========================================================================
def banner() -> None:
    print(f"{C}{B}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║        ANALISIS PERBANDINGAN KOMPLEKSITAS ALGORITMA          ║")
    print("║  Studi kasus: Pengurutan Data (Sorting)                      ║")
    print("║  Iteratif: Insertion Sort   vs   Rekursif: Merge Sort        ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(R)


def judul(teks: str) -> None:
    print(f"\n{B}{C}=== {teks} ==={R}")


def jeda() -> None:
    input(f"\n{D}Tekan Enter untuk kembali ke menu utama...{R}")


def tanya_int(prompt: str, minimal: int = 0, maksimal: int | None = None,
              bawaan: int | None = None) -> int:
    while True:
        raw = input(prompt).strip()
        if raw == "" and bawaan is not None:
            return bawaan
        try:
            nilai = int(raw)
        except ValueError:
            print(f"{M}Input harus bilangan bulat.{R}")
            continue
        if nilai < minimal or (maksimal is not None and nilai > maksimal):
            batas = f"{minimal}..{maksimal}" if maksimal is not None else f">= {minimal}"
            print(f"{M}Nilai harus {batas}.{R}")
            continue
        return nilai


def tanya_daftar_n(prompt: str, boleh_kosong: bool = False) -> list[int] | None:
    """Membaca satu atau beberapa angka n dari user, misal '1 10 100 500 1000'.
    Bila boleh_kosong dan user hanya menekan Enter, mengembalikan None."""
    while True:
        raw = input(prompt).replace(",", " ").split()
        if not raw and boleh_kosong:
            return None
        try:
            ukuran = sorted({int(x) for x in raw})
            if ukuran and ukuran[0] > 0:
                return ukuran
        except ValueError:
            pass
        print(f"{M}Format salah. Masukkan bilangan bulat > 0 dipisah spasi. "
              f"Contoh: 1 10 50 100 500 1000{R}")


def ringkas_ukuran(ukuran: list[int]) -> str:
    if ukuran == UKURAN_BAWAAN:
        return "1, 10, 20, ..., 1000  (101 ukuran)"
    if len(ukuran) <= 8:
        return ", ".join(map(str, ukuran))
    return f"{', '.join(map(str, ukuran[:4]))}, ..., {ukuran[-1]}  ({len(ukuran)} ukuran)"


def pilih_skenario(boleh_semua: bool = True) -> list[str]:
    print(f"\n{B}Pilih skenario data:{R}")
    kunci = list(SKENARIO)
    for i, k in enumerate(kunci, 1):
        print(f"  {i}. {NAMA_SKENARIO[k]:<13} — {SKENARIO[k]}")
    if boleh_semua:
        print(f"  4. Semua skenario (best, average, dan worst case)")
    p = tanya_int("Pilihan [2]: ", 1, 4 if boleh_semua else 3, bawaan=2)
    return kunci if p == 4 else [kunci[p - 1]]


def progres(i: int, total: int, n: int) -> None:
    panjang = 30
    isi = round(i / total * panjang)
    print(f"\r  [{'█' * isi}{'░' * (panjang - isi)}] {i}/{total}  (n = {n:<5})", end="", flush=True)
    if i == total:
        print()


def peringatan_n_besar(ukuran: list[int]) -> None:
    if ukuran[-1] > 5000 and "iteratif" in PENGATURAN["algoritma"]:
        print(f"{K}! n > 5000 pada Insertion Sort (O(n²)) bisa memakan waktu lama.{R}")


# ===========================================================================
# FITUR 2 — User memilih algoritma: iteratif / rekursif     (menu [1])
# ===========================================================================
def menu_pilih_algoritma() -> None:
    judul("FITUR 2 — PILIH ALGORITMA")
    print(f"  Saat ini: {NAMA_PILIHAN[PENGATURAN['algoritma']]}\n")
    opsi = list(NAMA_PILIHAN)
    for i, o in enumerate(opsi, 1):
        print(f"  {i}. {NAMA_PILIHAN[o]}")
    baru = opsi[tanya_int("Pilihan [3]: ", 1, 3, bawaan=3) - 1]
    if baru != PENGATURAN["algoritma"]:
        PENGATURAN["algoritma"] = baru
        HASIL.clear()  # hasil lama tidak berlaku lagi
    print(f"{H}✔ Algoritma dipilih: {NAMA_PILIHAN[baru]}{R}")
    jeda()


# ===========================================================================
# FITUR 3 — User menentukan input size (n)                  (menu [2])
# ===========================================================================
def set_ukuran(ukuran: list[int]) -> None:
    if ukuran != PENGATURAN["ukuran"]:
        PENGATURAN["ukuran"] = ukuran
        HASIL.clear()  # hasil lama tidak berlaku lagi
    print(f"{H}✔ Input size: {ringkas_ukuran(ukuran)}{R}")
    peringatan_n_besar(ukuran)


def menu_input_size() -> None:
    judul("FITUR 3 — TENTUKAN INPUT SIZE (n)")
    print(f"  Saat ini: {ringkas_ukuran(PENGATURAN['ukuran'])}\n")
    print("  1. Ketik angka n sendiri    (contoh: 1 10 100 500 1000, atau satu angka saja)")
    print("  2. Rentang dengan step      (n awal, n akhir, kelipatan)")
    print("  3. Bawaan tugas besar       (1, 10, 20, ..., 1000)")
    p = tanya_int("Pilihan [1]: ", 1, 3, bawaan=1)
    if p == 1:
        ukuran = tanya_daftar_n("  n = ")
    elif p == 2:
        awal = tanya_int("  n awal  [10]  : ", 1, bawaan=10)
        akhir = tanya_int("  n akhir [1000]: ", awal, bawaan=max(1000, awal))
        step = tanya_int("  step    [10]  : ", 1, bawaan=10)
        ukuran = list(range(awal, akhir + 1, step))
        if ukuran[-1] != akhir:
            ukuran.append(akhir)
    else:
        ukuran = list(UKURAN_BAWAAN)
    set_ukuran(ukuran)
    jeda()


def konfirmasi_input_size() -> list[int]:
    """Ditanyakan sebelum pengujian: user bisa langsung mengetik angka n,
    atau menekan Enter untuk memakai input size yang sedang aktif."""
    print(f"\n{B}Ukuran input (n){R}")
    print(f"  Ketik angka n dipisah spasi, contoh: {C}1 10 100 500 1000{R}")
    print(f"  atau tekan Enter untuk memakai: {ringkas_ukuran(PENGATURAN['ukuran'])}")
    ukuran = tanya_daftar_n("  n = ", boleh_kosong=True)
    if ukuran is None:
        print(f"{H}✔ Input size: {ringkas_ukuran(PENGATURAN['ukuran'])}{R}")
    else:
        set_ukuran(ukuran)
    return PENGATURAN["ukuran"]


# ===========================================================================
# FITUR 4 — Tabel perbandingan running time iteratif vs rekursif   (menu [3])
# ===========================================================================
def titik_potong(hasil: list[dict]) -> int | None:
    """n terkecil yang sejak itu Insertion Sort selalu lebih lambat dari Merge Sort."""
    potong = None
    for b in reversed(hasil):
        if b["waktu_iteratif_ms"] > b["waktu_rekursif_ms"]:
            potong = b["n"]
        else:
            break
    return potong


def cetak_tabel(hasil: list[dict], skenario: str) -> None:
    print(f"\n{B}TABEL RUNNING TIME — {NAMA_SKENARIO[skenario]}{R} "
          f"{D}(waktu = median dari beberapa kali eksekusi){R}")
    ringkas = (UKURAN_RINGKAS if len(hasil) > 25 and set(UKURAN_RINGKAS) <= {b["n"] for b in hasil}
               else None)
    print(format_tabel(hasil, ringkas))
    if ringkas:
        print(f"{D}  (ditampilkan sebagian; tabel lengkap untuk semua n ada di file CSV){R}")
    catatan = "  Cmp = jumlah perbandingan antarelemen"
    if len(PENGATURAN["algoritma"]) == 2:
        catatan += "; Rasio I/R = waktu iteratif / waktu rekursif"
    print(f"{D}{catatan}{R}")

    a = hasil[-1]
    if "waktu_iteratif_ms" in a and "waktu_rekursif_ms" in a:
        ti, tr = a["waktu_iteratif_ms"], a["waktu_rekursif_ms"]
        lebih = "Iteratif (Insertion Sort)" if ti < tr else "Rekursif (Merge Sort)"
        rasio = max(ti, tr) / max(min(ti, tr), 1e-9)
        print(f"\n{K}Kesimpulan:{R} pada n = {a['n']}, {lebih} lebih cepat sekitar {rasio:.1f}x.")
        tp = titik_potong(hasil)
        if skenario != "terbaik" and tp and tp != hasil[0]["n"]:
            print(f"  Mulai n = {tp}, Insertion Sort selalu lebih lambat daripada Merge Sort.")


def jalankan_uji() -> bool:
    """Menanyakan n, skenario, dan pengulangan, lalu menjalankan benchmark.
    Hasilnya disimpan di HASIL. Mengembalikan False bila dibatalkan."""
    print(f"  Algoritma  : {NAMA_PILIHAN[PENGATURAN['algoritma']]}  {D}(ubah di menu [1]){R}")
    ukuran = konfirmasi_input_size()
    daftar_skenario = pilih_skenario()
    ulang = tanya_int("Jumlah pengulangan per n (diambil median) [5]: ", 1, 50, bawaan=5)

    HASIL.clear()
    for sk in daftar_skenario:
        print(f"\n{C}Menjalankan {NAMA_SKENARIO[sk]} untuk {len(ukuran)} ukuran input ...{R}")
        HASIL[sk] = jalankan_benchmark(ukuran, sk, ulang, callback=progres,
                                       pilihan=PENGATURAN["algoritma"])
        simpan_csv(HASIL[sk], FOLDER_HASIL / f"running_time_{sk}.csv")
    return True


def menu_tabel() -> None:
    judul("FITUR 4 — TABEL PERBANDINGAN RUNNING TIME")
    jalankan_uji()
    for sk, hasil in HASIL.items():
        cetak_tabel(hasil, sk)
    print(f"\n{H}✔ Tabel lengkap (CSV) disimpan di folder '{FOLDER_HASIL}/' "
          f"(running_time_<skenario>.csv){R}")
    print(f"{D}  Lanjutkan ke menu [4] untuk grafik dan menu [5] untuk analisis kompleksitas.{R}")
    jeda()


# ===========================================================================
# FITUR 5 — Visualisasi grafik running time                 (menu [4])
# ===========================================================================
def pastikan_ada_hasil() -> bool:
    if HASIL:
        return True
    print(f"{K}Belum ada hasil uji running time.{R}")
    if input("Jalankan uji sekarang? (y/n) [y]: ").strip().lower() in ("", "y"):
        jalankan_uji()
        return bool(HASIL)
    return False


def menu_grafik() -> None:
    judul("FITUR 5 — GRAFIK RUNNING TIME")
    if not pastikan_ada_hasil():
        jeda()
        return
    if len(next(iter(HASIL.values()))) < 2:
        print(f"{M}Grafik butuh minimal 2 ukuran input. Masukkan beberapa n di menu [2] "
              f"atau [3], contoh: 1 10 100 500 1000{R}")
        jeda()
        return

    tersimpan = []
    for sk, hasil in HASIL.items():
        print(f"\n{B}GRAFIK RUNNING TIME — {NAMA_SKENARIO[sk]}{R}")
        print(grafik_ascii(hasil))
        png = simpan_grafik_png(hasil, sk, FOLDER_HASIL / f"grafik_{sk}.png")
        if png:
            tersimpan.append(png)
    gabungan = None
    if len(HASIL) > 1:
        gabungan = simpan_grafik_gabungan(HASIL, FOLDER_HASIL / "grafik_semua_skenario.png")
        if gabungan:
            tersimpan.append(gabungan)

    if not matplotlib_tersedia():
        print(f"\n{K}! matplotlib belum terpasang — grafik PNG dilewati "
              f"(pip install matplotlib).{R}")
    else:
        print()
        for p in tersimpan:
            print(f"{H}✔ Grafik disimpan: {p}{R}")
        if input("\nBuka jendela grafik sekarang? (y/n) [n]: ").strip().lower() == "y":
            if gabungan:
                simpan_grafik_gabungan(HASIL, gabungan, tampilkan=True)
            else:
                sk, hasil = next(iter(HASIL.items()))
                simpan_grafik_png(hasil, sk, FOLDER_HASIL / f"grafik_{sk}.png", tampilkan=True)
    jeda()


# ===========================================================================
# DESKRIPSI POIN 5 — Analisis efisiensi & kelas kompleksitas  (menu [5])
# ===========================================================================
TEORI = f"""
{B}A. ANALISIS TEORITIS{R}

{C}1. Insertion Sort (ITERATIF){R}
   for i = 1 .. n-1                     -> n-1 kali
       kunci = A[i]; j = i-1
       while j >= 0 and A[j] > kunci    -> t_i kali, 1 <= t_i <= i
           A[j+1] = A[j]; j = j-1
       A[j+1] = kunci

   T(n) = Σ (i=1..n-1) t_i
   • Best case  (sudah urut)    : t_i = 1   -> T(n) = n-1        = {H}Θ(n){R}
   • Average case (acak)        : t_i ≈ i/2 -> T(n) ≈ n²/4       = {H}Θ(n²){R}
   • Worst case (urut terbalik) : t_i = i   -> T(n) = n(n-1)/2   = {H}Θ(n²){R}
   Memori tambahan: O(1) (in-place)

{C}2. Merge Sort (REKURSIF){R}
   MergeSort(A):
       if |A| <= 1: return A            -> basis, Θ(1)
       L = MergeSort(A[0..n/2])         -> T(n/2)
       R = MergeSort(A[n/2..n])         -> T(n/2)
       return Merge(L, R)               -> Θ(n)

   Relasi rekurens: T(n) = 2T(n/2) + cn ,  T(1) = c
   Teorema Master : a = 2, b = 2, d = 1 -> a = b^d -> T(n) = {H}Θ(n log n){R}
   Substitusi     : T(n) = 2^k T(n/2^k) + k·cn, dengan k = log₂ n
                    T(n) = cn + cn log₂ n = {H}Θ(n log n){R}
   Berlaku untuk semua kasus (best, average, worst).
   Memori tambahan: O(n) untuk array gabungan + O(log n) stack rekursi

{C}3. Perbandingan{R}
   • Untuk n kecil atau data hampir urut, Insertion Sort bisa lebih cepat
     karena konstantanya kecil dan tidak ada overhead pemanggilan fungsi.
   • Untuk n besar dengan data acak/terbalik, Merge Sort jauh lebih cepat
     karena n log n tumbuh jauh lebih lambat daripada n².
     Contoh n = 1000: n² = 1.000.000 vs n log₂ n ≈ 9.966  (≈100x lebih sedikit)
"""


def cetak_analisis_empiris(hasil: list[dict], skenario: str) -> None:
    rk = ringkasan_kompleksitas(hasil)
    print(f"\n{C}{NAMA_SKENARIO[skenario]}{R} — {SKENARIO[skenario]}")
    if not rk or all(v["model"] == "-" for v in rk.values()):
        print(f"{D}  Butuh minimal 3 ukuran input dengan n >= 50 untuk menentukan kelas "
              f"kompleksitas secara empiris.{R}")
        return
    garis = "+---------------------------+-------------+--------------------+--------------------+---------+"
    print(garis)
    print("| Algoritma                 | Teoritis    | Empiris (waktu)    | Empiris (perband.) | Slope   |")
    print(garis)
    for nama in ALGORITMA:
        k = "iteratif" if nama.startswith("Iteratif") else "rekursif"
        if (k, "waktu") not in rk:
            continue
        w, c = rk[(k, "waktu")], rk[(k, "perbandingan")]
        sel_w = f"{w['model']:<10} ({w['r2']:.2f})"
        sel_c = f"{c['model']:<10} ({c['r2']:.2f})"
        print(f"| {nama:<25} | {KOMPLEKSITAS_TEORITIS[nama][skenario]:<11} | "
              f"{sel_w:<18} | {sel_c:<18} | {c['slope']:>7.2f} |")
    print(garis)


def menu_analisis() -> None:
    judul("ANALISIS EFISIENSI & KELAS KOMPLEKSITAS")
    print(TEORI)
    print(f"{B}B. ANALISIS EMPIRIS (dari hasil uji running time){R}")
    if not HASIL:
        print(f"{K}  Belum ada hasil uji. Jalankan menu [3] dulu, lalu buka menu ini lagi.{R}")
        jeda()
        return
    ns = [b["n"] for b in next(iter(HASIL.values()))]
    print(f"  Input size: {ringkas_ukuran(ns)}")
    for sk, hasil in HASIL.items():
        cetak_analisis_empiris(hasil, sk)
    print(f"""{D}
  Cara membaca:
  • Empiris = model f(n) yang rasio y/f(n)-nya paling konstan (uji rasio);
    angka dalam kurung = skor kecocokan, makin dekat ke 1 makin cocok.
  • Jumlah perbandingan tidak terpengaruh kondisi laptop, jadi paling tepat untuk
    menentukan kelas kompleksitas. Waktu menunjukkan kinerja nyata.
  • Slope = kemiringan grafik log-log jumlah perbandingan:
    ≈ 1 berarti linear / n log n, ≈ 2 berarti kuadratik.{R}""")

    print(f"\n{B}C. KESIMPULAN KELAS KOMPLEKSITAS{R}")
    algo = PENGATURAN["algoritma"]
    if "iteratif" in algo:
        print(f"  • Iteratif (Insertion Sort): {H}Θ(n){R} pada best case, "
              f"{H}Θ(n²){R} pada average dan worst case.")
    if "rekursif" in algo:
        print(f"  • Rekursif (Merge Sort)    : {H}Θ(n log n){R} pada semua kasus.")
    if len(algo) == 2:
        print("  • Untuk n besar, algoritma rekursif (Merge Sort) lebih efisien, kecuali")
        print("    data sudah terurut, di mana Insertion Sort justru paling cepat.")
    jeda()


# ===========================================================================
# Menu tambahan — Demo pengurutan langkah demi langkah       (menu [6])
# ===========================================================================
def trace_insertion(data: list[int]) -> None:
    arr = list(data)
    print(f"  Awal       : {arr}")
    for i in range(1, len(arr)):
        kunci, j = arr[i], i - 1
        while j >= 0 and arr[j] > kunci:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = kunci
        print(f"  Iterasi {i:<3}: {arr}   (sisipkan {kunci})")


def trace_merge(data: list[int], kedalaman: int = 0) -> list[int]:
    ind = "    " * kedalaman
    if len(data) <= 1:
        print(f"  {ind}{D}basis{R} {data}")
        return list(data)
    print(f"  {ind}bagi  {data}")
    m = len(data) // 2
    kiri = trace_merge(data[:m], kedalaman + 1)
    kanan = trace_merge(data[m:], kedalaman + 1)
    hasil, _ = merge_sort_rekursif(kiri + kanan)
    print(f"  {ind}{H}gabung{R} {kiri} + {kanan} -> {hasil}")
    return hasil


def potong(arr: list[int]) -> str:
    return str(arr) if len(arr) <= 30 else str(arr[:30])[:-1] + ", ...]"


def menu_demo() -> None:
    judul(f"DEMO PENGURUTAN — {NAMA_PILIHAN[PENGATURAN['algoritma']]}")
    print("  1. Masukkan data sendiri")
    print("  2. Bangkitkan data otomatis")
    if tanya_int("Pilihan [1]: ", 1, 2, bawaan=1) == 1:
        while True:
            raw = input("Masukkan bilangan dipisah spasi/koma: ").replace(",", " ").split()
            try:
                data = [int(x) for x in raw]
                if data:
                    break
            except ValueError:
                pass
            print(f"{M}Format salah. Contoh: 5 2 9 1 7{R}")
    else:
        n = tanya_int("Jumlah data n [10]: ", 1, 100_000, bawaan=10)
        data = generate_data(n, pilih_skenario(boleh_semua=False)[0], seed=None)

    print(f"\nData masukan (n = {len(data)}): {potong(data)}")
    for nama, fungsi in ALGORITMA.items():
        if nama.split()[0].lower() not in PENGATURAN["algoritma"]:
            continue
        mulai = time.perf_counter()
        hasil, cmp = fungsi(data)
        ms = (time.perf_counter() - mulai) * 1000
        print(f"\n{C}{nama}{R}\n  Hasil        : {potong(hasil)}\n"
              f"  Perbandingan : {cmp}\n  Waktu        : {ms:.4f} ms")
    assert insertion_sort_iteratif(data)[0] == merge_sort_rekursif(data)[0] == sorted(data)
    print(f"\n{H}✔ Hasil pengurutan sudah dicek benar (sama dengan sorted() bawaan Python).{R}")

    if len(data) <= 16 and input("\nTampilkan langkah demi langkah? (y/n) [y]: ").strip().lower() in ("", "y"):
        if "iteratif" in PENGATURAN["algoritma"]:
            print(f"\n{B}Langkah Insertion Sort (iteratif):{R}")
            trace_insertion(data)
        if "rekursif" in PENGATURAN["algoritma"]:
            print(f"\n{B}Pohon rekursi Merge Sort (rekursif):{R}")
            trace_merge(data)
    jeda()


# ===========================================================================
# FITUR 1 — Antarmuka utama
# ===========================================================================
def status_hasil() -> str:
    if not HASIL:
        return f"{D}belum ada (jalankan menu [3]){R}"
    return ", ".join(NAMA_SKENARIO[sk] for sk in HASIL)


def main() -> None:
    menu = {
        "1": ("Pilih algoritma: iteratif / rekursif / keduanya", menu_pilih_algoritma),
        "2": ("Tentukan input size (n)", menu_input_size),
        "3": ("Tabel perbandingan running time iteratif vs rekursif", menu_tabel),
        "4": ("Grafik running time", menu_grafik),
        "5": ("Analisis efisiensi & kelas kompleksitas", menu_analisis),
        "6": ("Demo pengurutan langkah demi langkah", menu_demo),
        "0": ("Keluar", None),
    }
    while True:
        banner()
        print(f"  {D}Algoritma  :{R} {NAMA_PILIHAN[PENGATURAN['algoritma']]}")
        print(f"  {D}Input size :{R} {ringkas_ukuran(PENGATURAN['ukuran'])}")
        print(f"  {D}Hasil uji  :{R} {status_hasil()}\n")
        if not matplotlib_tersedia():
            print(f"{K}! matplotlib tidak ditemukan: grafik hanya ditampilkan di terminal.{R}\n")
        for k, (label, _) in menu.items():
            print(f"  [{k}] {label}")
        pilihan = input("\nPilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih!")
            break
        if pilihan in menu:
            try:
                menu[pilihan][1]()
            except KeyboardInterrupt:
                print(f"\n{K}Dibatalkan.{R}")
        else:
            print(f"{M}Menu tidak tersedia.{R}")
            time.sleep(0.8)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nKeluar.")
