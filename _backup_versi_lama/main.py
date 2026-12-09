"""
main.py — Aplikasi terminal Tugas Besar Analisis Kompleksitas Algoritma
Judul : Analisis Perbandingan Kompleksitas Algoritma
Kasus : Pengurutan data — Iteratif (Insertion Sort) vs Rekursif (Merge Sort)

Jalankan:  python main.py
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
FOLDER_HASIL = Path("hasil")

# Pengaturan yang dipilih user lewat menu [1] dan [2]
PENGATURAN = {"algoritma": ("iteratif", "rekursif"), "ukuran": list(UKURAN_BAWAAN)}


# ---------------------------------------------------------------------------
# Helper input / tampilan
# ---------------------------------------------------------------------------
def banner() -> None:
    print(f"{C}{B}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║        ANALISIS PERBANDINGAN KOMPLEKSITAS ALGORITMA          ║")
    print("║  Studi kasus: Pengurutan Data (Sorting)                      ║")
    print("║  Iteratif: Insertion Sort   vs   Rekursif: Merge Sort        ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(R)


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


def pilih_skenario() -> str:
    print(f"\n{B}Pilih skenario data:{R}")
    kunci = list(SKENARIO)
    for i, k in enumerate(kunci, 1):
        print(f"  {i}. {NAMA_SKENARIO[k]:<13} — {SKENARIO[k]}")
    return kunci[tanya_int("Pilihan [2]: ", 1, len(kunci), bawaan=2) - 1]


def jeda() -> None:
    input(f"\n{D}Tekan Enter untuk kembali ke menu...{R}")


def progres(i: int, total: int, n: int) -> None:
    panjang = 30
    isi = round(i / total * panjang)
    print(f"\r  [{'█' * isi}{'░' * (panjang - isi)}] {i}/{total}  (n = {n:<5})", end="", flush=True)
    if i == total:
        print()


# ---------------------------------------------------------------------------
# Menu 1 — Demo pengurutan
# ---------------------------------------------------------------------------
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


def menu_demo() -> None:
    print(f"\n{B}=== DEMO PENGURUTAN — {NAMA_PILIHAN[PENGATURAN['algoritma']]} ==={R}")
    print("  1. Masukkan data sendiri")
    print("  2. Bangkitkan data acak")
    if tanya_int("Pilihan [2]: ", 1, 2, bawaan=2) == 1:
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
        data = generate_data(n, pilih_skenario(), seed=None)

    print(f"\nData masukan (n = {len(data)}): {data if len(data) <= 30 else str(data[:30])[:-1] + ', ...]'}")
    for nama, fungsi in ALGORITMA.items():
        if nama.split()[0].lower() not in PENGATURAN["algoritma"]:
            continue
        mulai = time.perf_counter()
        hasil, cmp = fungsi(data)
        ms = (time.perf_counter() - mulai) * 1000
        tampil = hasil if len(hasil) <= 30 else str(hasil[:30])[:-1] + ", ...]"
        print(f"\n{C}{nama}{R}\n  Hasil        : {tampil}\n"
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


# ---------------------------------------------------------------------------
# Menu 2/3/4 — Benchmark
# ---------------------------------------------------------------------------
NAMA_PILIHAN = {
    ("iteratif",): "Iteratif saja (Insertion Sort)",
    ("rekursif",): "Rekursif saja (Merge Sort)",
    ("iteratif", "rekursif"): "Iteratif & Rekursif (dibandingkan)",
}


def ringkas_ukuran(ukuran: list[int]) -> str:
    if ukuran == UKURAN_BAWAAN:
        return "1, 10, 20, ..., 1000  (101 ukuran)"
    if len(ukuran) <= 8:
        return ", ".join(map(str, ukuran))
    return f"{', '.join(map(str, ukuran[:4]))}, ..., {ukuran[-1]}  ({len(ukuran)} ukuran)"


# ---------------------------------------------------------------------------
# FITUR 2 — Pilih algoritma: iteratif / rekursif
# ---------------------------------------------------------------------------
def menu_pilih_algoritma() -> None:
    print(f"\n{B}=== PILIH ALGORITMA ==={R}")
    opsi = list(NAMA_PILIHAN)
    for i, o in enumerate(opsi, 1):
        print(f"  {i}. {NAMA_PILIHAN[o]}")
    PENGATURAN["algoritma"] = opsi[tanya_int("Pilihan [3]: ", 1, 3, bawaan=3) - 1]
    print(f"{H}✔ Algoritma dipilih: {NAMA_PILIHAN[PENGATURAN['algoritma']]}{R}")
    jeda()


# ---------------------------------------------------------------------------
# FITUR 3 — Tentukan input size
# ---------------------------------------------------------------------------
def tanya_daftar_n(prompt: str, boleh_kosong: bool = False) -> list[int] | None:
    """Membaca daftar angka n dari user, misal '1 10 100 500 1000'.
    Jika boleh_kosong dan user hanya menekan Enter, mengembalikan None."""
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


def konfirmasi_input_size() -> list[int]:
    """Ditanyakan sebelum pengujian: user mengetik angka n langsung,
    atau menekan Enter untuk memakai input size yang sedang aktif."""
    print(f"\n{B}Masukkan ukuran input (n){R}")
    print(f"  Ketik satu atau beberapa angka n dipisah spasi, contoh: {C}1 10 100 500 1000{R}")
    print(f"  Tekan Enter untuk memakai: {ringkas_ukuran(PENGATURAN['ukuran'])}")
    ukuran = tanya_daftar_n("  n = ", boleh_kosong=True)
    if ukuran is not None:
        PENGATURAN["ukuran"] = ukuran
        if ukuran[-1] > 5000 and "iteratif" in PENGATURAN["algoritma"]:
            print(f"{K}! n > 5000 pada Insertion Sort (O(n²)) bisa memakan waktu lama.{R}")
    print(f"{H}✔ Input size: {ringkas_ukuran(PENGATURAN['ukuran'])}{R}")
    return PENGATURAN["ukuran"]


def menu_input_size() -> None:
    print(f"\n{B}=== TENTUKAN INPUT SIZE ==={R}")
    print(f"  Saat ini: {ringkas_ukuran(PENGATURAN['ukuran'])}\n")
    print("  1. Bawaan tugas: 1, 10, 20, ..., 1000")
    print("  2. Rentang: n awal, n akhir, dan kelipatan (step)")
    print("  3. Daftar sendiri (contoh: 1 10 50 100 500 1000)")
    print("  4. Satu ukuran saja")
    p = tanya_int("Pilihan [1]: ", 1, 4, bawaan=1)
    if p == 1:
        ukuran = list(UKURAN_BAWAAN)
    elif p == 2:
        awal = tanya_int("  n awal  [10]  : ", 1, bawaan=10)
        akhir = tanya_int("  n akhir [1000]: ", awal, bawaan=max(1000, awal))
        step = tanya_int("  step    [10]  : ", 1, bawaan=10)
        ukuran = list(range(awal, akhir + 1, step))
        if ukuran[-1] != akhir:
            ukuran.append(akhir)
    elif p == 3:
        ukuran = tanya_daftar_n("  Ukuran input dipisah spasi: ")
    else:
        ukuran = [tanya_int("  n = ", 1)]
    PENGATURAN["ukuran"] = ukuran
    print(f"{H}✔ Input size: {ringkas_ukuran(ukuran)}{R}")
    if ukuran[-1] > 5000 and "iteratif" in PENGATURAN["algoritma"]:
        print(f"{K}! n > 5000 pada Insertion Sort (O(n²)) bisa memakan waktu lama.{R}")
    jeda()


# ---------------------------------------------------------------------------
# FITUR 4 & 5 — Tabel perbandingan running time + grafik
# ---------------------------------------------------------------------------
def tampilkan_analisis(hasil: list[dict], skenario: str) -> None:
    print(f"\n{B}TABEL RUNNING TIME — {NAMA_SKENARIO[skenario]} "
          f"(median dari beberapa kali eksekusi){R}")
    ringkas = UKURAN_RINGKAS if len(hasil) > 25 and set(UKURAN_RINGKAS) <= {b["n"] for b in hasil} else None
    print(format_tabel(hasil, ringkas))
    if ringkas:
        print(f"{D}  (ditampilkan sebagian; tabel lengkap ada di file CSV){R}")
    catatan = "  Cmp = jumlah perbandingan antarelemen"
    if len(PENGATURAN["algoritma"]) == 2:
        catatan += "; Rasio I/R = waktu iteratif / waktu rekursif"
    print(f"{D}{catatan}{R}")

    if len(hasil) >= 2:
        print(f"\n{B}GRAFIK RUNNING TIME:{R}")
        print(grafik_ascii(hasil))

    rk = ringkasan_kompleksitas(hasil)
    if rk:
        print(f"\n{B}Kelas kompleksitas — {NAMA_SKENARIO[skenario]}{R}")
        garis = "+---------------------------+-------------+-----------------------------+-----------------------------+"
        print(garis)
        print("| Algoritma                 | Teoritis    | Empiris dari waktu          | Empiris dari perbandingan   |")
        print(garis)
        for nama in ALGORITMA:
            k = "iteratif" if nama.startswith("Iteratif") else "rekursif"
            if (k, "waktu") not in rk:
                continue
            w, c = rk[(k, "waktu")], rk[(k, "perbandingan")]
            print(f"| {nama:<25} | {KOMPLEKSITAS_TEORITIS[nama][skenario]:<11} | "
                  f"{w['model']:<10} skor={w['r2']:.3f}      | {c['model']:<10} skor={c['r2']:.3f}      |")
        print(garis)
        print(f"{D}  Skor = 1 - koefisien variasi rasio y/f(n); makin dekat ke 1 makin cocok.\n"
              f"  Jumlah perbandingan bebas dari gangguan sistem, jadi paling tepat untuk\n"
              f"  menentukan kelas kompleksitas; waktu menunjukkan kinerja nyata.{R}")
    elif len(hasil) < 3:
        print(f"{D}  (Kelas kompleksitas empiris butuh minimal 3 ukuran input >= 50.){R}")

    a = hasil[-1]
    if "waktu_iteratif_ms" in a and "waktu_rekursif_ms" in a:
        lebih = "Iteratif" if a["waktu_iteratif_ms"] < a["waktu_rekursif_ms"] else "Rekursif"
        rasio = max(a["waktu_iteratif_ms"], a["waktu_rekursif_ms"]) / max(
            min(a["waktu_iteratif_ms"], a["waktu_rekursif_ms"]), 1e-9)
        print(f"\n{K}Kesimpulan singkat:{R} pada n = {a['n']}, algoritma {lebih} "
              f"lebih cepat sekitar {rasio:.1f}x.")
        titik_potong = next((b["n"] for b in hasil
                             if b["n"] >= 10 and b["waktu_iteratif_ms"] > b["waktu_rekursif_ms"]), None)
        if skenario != "terbaik" and titik_potong:
            print(f"  Insertion Sort mulai lebih lambat dari Merge Sort sejak sekitar n = {titik_potong}.")


def simpan_hasil(hasil: list[dict], skenario: str) -> None:
    csv_path = simpan_csv(hasil, FOLDER_HASIL / f"running_time_{skenario}.csv")
    print(f"\n{H}✔ Tabel (CSV) disimpan : {csv_path}{R}")
    if len(hasil) < 2:
        return
    png = simpan_grafik_png(hasil, skenario, FOLDER_HASIL / f"grafik_{skenario}.png")
    if png:
        print(f"{H}✔ Grafik disimpan      : {png}{R}")
        if input("Buka jendela grafik sekarang? (y/n) [n]: ").strip().lower() == "y":
            simpan_grafik_png(hasil, skenario, png, tampilkan=True)
    else:
        print(f"{K}! matplotlib belum terpasang — grafik PNG dilewati "
              f"(pip install matplotlib).{R}")


def menu_benchmark() -> None:
    algo = PENGATURAN["algoritma"]
    print(f"\n{B}=== UJI RUNNING TIME ==={R}")
    print(f"  Algoritma  : {NAMA_PILIHAN[algo]}")
    ukuran = konfirmasi_input_size()
    skenario = pilih_skenario()
    ulang = tanya_int("Jumlah pengulangan per ukuran (median diambil) [5]: ", 1, 50, bawaan=5)
    print(f"\nMenjalankan {len(ukuran)} ukuran input ...")
    hasil = jalankan_benchmark(ukuran, skenario, ulang, callback=progres, pilihan=algo)
    tampilkan_analisis(hasil, skenario)
    simpan_hasil(hasil, skenario)
    jeda()


def menu_semua_skenario() -> None:
    algo = PENGATURAN["algoritma"]
    print(f"\n{B}=== UJI 3 SKENARIO SEKALIGUS ==={R}")
    print(f"  Algoritma  : {NAMA_PILIHAN[algo]}")
    ukuran = konfirmasi_input_size()
    if len(ukuran) < 2:
        print(f"{M}Butuh minimal 2 ukuran input untuk grafik. Atur di menu [2].{R}")
        jeda()
        return
    ulang = tanya_int("Jumlah pengulangan per ukuran [3]: ", 1, 50, bawaan=3)
    semua = {}
    for sk in SKENARIO:
        print(f"\n{C}{NAMA_SKENARIO[sk]}{R}")
        semua[sk] = jalankan_benchmark(ukuran, sk, ulang, callback=progres, pilihan=algo)
        simpan_csv(semua[sk], FOLDER_HASIL / f"running_time_{sk}.csv")
        simpan_grafik_png(semua[sk], sk, FOLDER_HASIL / f"grafik_{sk}.png")

    print(f"\n{B}Tabel running time pada n = {ukuran[-1]}{R}")
    kol = [k for k in ("iteratif", "rekursif") if k in algo]
    garis = "+---------------+" + "+".join("-" * 16 for _ in kol) + "+"
    print(garis)
    print("| Skenario      |" + "|".join(f" {k.capitalize() + ' (ms)':>14} " for k in kol) + "|")
    print(garis)
    for sk, h in semua.items():
        print(f"| {NAMA_SKENARIO[sk]:<13} |" + "|".join(f" {h[-1][f'waktu_{k}_ms']:>14.4f} " for k in kol) + "|")
    print(garis)

    print(f"\n{B}Ringkasan kelas kompleksitas (empiris dari jumlah perbandingan){R}")
    for sk, hasil in semua.items():
        rk = ringkasan_kompleksitas(hasil)
        teks = []
        for nama in ALGORITMA:
            k = "iteratif" if nama.startswith("Iteratif") else "rekursif"
            if (k, "perbandingan") in rk:
                teks.append(f"{nama.split()[0]}: {rk[(k, 'perbandingan')]['model']} "
                            f"(teori {KOMPLEKSITAS_TEORITIS[nama][sk]})")
        print(f"  {NAMA_SKENARIO[sk]:<13} | " + "   ".join(teks))

    png = simpan_grafik_gabungan(semua, FOLDER_HASIL / "grafik_semua_skenario.png")
    print(f"\n{H}✔ CSV & grafik tiap skenario disimpan di folder '{FOLDER_HASIL}/'{R}")
    if png:
        print(f"{H}✔ Grafik gabungan: {png}{R}")
    jeda()


# ---------------------------------------------------------------------------
# Menu 5 — Analisis teoritis
# ---------------------------------------------------------------------------
def menu_teori() -> None:
    print(f"""
{B}=== ANALISIS KOMPLEKSITAS TEORITIS ==={R}

{C}1. Insertion Sort (ITERATIF){R}
   for i = 1 .. n-1                     -> n-1 kali
       kunci = A[i]; j = i-1
       while j >= 0 and A[j] > kunci    -> t_i kali, 1 <= t_i <= i
           A[j+1] = A[j]; j = j-1
       A[j+1] = kunci

   T(n) = Σ (i=1..n-1) t_i
   • Terbaik  (sudah urut)  : t_i = 1  -> T(n) = n-1            = {H}Θ(n){R}
   • Terburuk (urut terbalik): t_i = i -> T(n) = n(n-1)/2       = {H}Θ(n²){R}
   • Rata-rata (acak)       : t_i ≈ i/2 -> T(n) ≈ n²/4          = {H}Θ(n²){R}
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
   Berlaku untuk semua kasus (terbaik, rata-rata, terburuk).
   Memori tambahan: O(n) untuk array gabungan + O(log n) stack rekursi

{C}3. Perbandingan{R}
   • Untuk n kecil atau data hampir urut, Insertion Sort bisa lebih cepat
     karena konstanta kecil dan tanpa overhead pemanggilan fungsi.
   • Untuk n besar dengan data acak/terbalik, Merge Sort jauh lebih cepat
     karena n log n tumbuh jauh lebih lambat daripada n².
     Contoh n = 1000: n² = 1.000.000 vs n log₂ n ≈ 9.966  (≈100x lebih sedikit)
""")
    jeda()


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def main() -> None:
    menu = {
        "1": ("Pilih algoritma (iteratif / rekursif / keduanya)", menu_pilih_algoritma),
        "2": ("Tentukan input size (angka n: rentang / daftar / satu n)", menu_input_size),
        "3": ("Jalankan uji running time -> tabel + grafik", menu_benchmark),
        "4": ("Uji 3 skenario sekaligus (best/average/worst) + grafik gabungan", menu_semua_skenario),
        "5": ("Demo pengurutan langkah demi langkah", menu_demo),
        "6": ("Analisis kompleksitas teoritis", menu_teori),
        "0": ("Keluar", None),
    }
    while True:
        banner()
        print(f"  {D}Algoritma  :{R} {NAMA_PILIHAN[PENGATURAN['algoritma']]}")
        print(f"  {D}Input size :{R} {ringkas_ukuran(PENGATURAN['ukuran'])}\n")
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
