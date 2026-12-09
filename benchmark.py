"""
benchmark.py
Mengukur running time kedua algoritma untuk berbagai ukuran input dan
menentukan kelas kompleksitas secara empiris (curve fitting).
"""

from __future__ import annotations

import csv
import math
import statistics
import time
from pathlib import Path

from algoritma import ALGORITMA, generate_data

# Ukuran input bawaan: 1, 10, 20, 30, ..., 1000  (sesuai deskripsi tugas)
UKURAN_BAWAAN = [1] + list(range(10, 1001, 10))
# Versi ringkas untuk tabel di terminal / laporan
UKURAN_RINGKAS = [1, 10, 20, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

NAMA_SKENARIO = {"terbaik": "Best Case", "rata": "Average Case", "terburuk": "Worst Case"}


def ukur_waktu(fungsi, data: list[int], ulang: int = 5) -> tuple[float, int]:
    """Menjalankan `fungsi(data)` sebanyak `ulang` kali.
    Mengembalikan (median waktu dalam milidetik, jumlah perbandingan)."""
    waktu = []
    perbandingan = 0
    for _ in range(ulang):
        mulai = time.perf_counter()
        _, perbandingan = fungsi(data)
        waktu.append((time.perf_counter() - mulai) * 1000)
    return statistics.median(waktu), perbandingan


def kunci_algo(nama: str) -> str:
    return "iteratif" if nama.startswith("Iteratif") else "rekursif"


def jalankan_benchmark(ukuran: list[int], skenario: str = "rata", ulang: int = 5,
                       callback=None, pilihan: tuple[str, ...] = ("iteratif", "rekursif")) -> list[dict]:
    """Benchmark algoritma yang dipilih ("iteratif" dan/atau "rekursif") pada
    setiap ukuran input. Data yang sama dipakai agar perbandingan adil."""
    hasil = []
    for idx, n in enumerate(ukuran, 1):
        data = generate_data(n, skenario)
        baris = {"n": n}
        for nama, fungsi in ALGORITMA.items():
            kunci = kunci_algo(nama)
            if kunci not in pilihan:
                continue
            t, c = ukur_waktu(fungsi, data, ulang)
            baris[f"waktu_{kunci}_ms"] = t
            baris[f"perbandingan_{kunci}"] = c
        hasil.append(baris)
        if callback:
            callback(idx, len(ukuran), n)
    return hasil


# ---------------------------------------------------------------------------
# Penentuan kelas kompleksitas secara empiris
# ---------------------------------------------------------------------------
MODEL = {
    "O(1)": lambda n: 1.0,
    "O(log n)": lambda n: math.log2(n) if n > 1 else 1.0,
    "O(n)": lambda n: float(n),
    "O(n log n)": lambda n: n * math.log2(n) if n > 1 else 1.0,
    "O(n²)": lambda n: float(n * n),
    "O(n³)": lambda n: float(n ** 3),
}


def estimasi_kompleksitas(ns: list[int], ys: list[float]) -> tuple[str, float, dict]:
    """Menentukan kelas kompleksitas dengan uji rasio: untuk model f(n) yang
    benar, nilai y / f(n) akan hampir konstan saat n membesar.
    Keseragaman diukur dengan koefisien variasi (CV = simpangan baku / rata-rata);
    model dengan CV terkecil dipilih. Mengembalikan (model, skor, semua_CV),
    dengan skor = 1 - CV (makin mendekati 1 makin cocok)."""
    pasangan = [(n, y) for n, y in zip(ns, ys) if n >= 50 and y > 0]  # n kecil terlalu berisik
    if len(pasangan) < 3:
        return "-", 0.0, {}
    cv = {}
    for nama, f in MODEL.items():
        rasio = [y / f(n) for n, y in pasangan]
        rata = statistics.fmean(rasio)
        cv[nama] = statistics.pstdev(rasio) / rata if rata else float("inf")
    terbaik = min(cv, key=cv.get)
    return terbaik, 1 - cv[terbaik], cv


def kemiringan_loglog(ns: list[int], ys: list[float]) -> float:
    """Kemiringan garis log(y) vs log(n): ≈1 → linear, ≈2 → kuadratik."""
    p = [(math.log(n), math.log(y)) for n, y in zip(ns, ys) if n >= 50 and y > 0]
    if len(p) < 2:
        return float("nan")
    xs, ys_ = zip(*p)
    mx, my = statistics.fmean(xs), statistics.fmean(ys_)
    return sum((x - mx) * (y - my) for x, y in p) / sum((x - mx) ** 2 for x in xs)


def ringkasan_kompleksitas(hasil: list[dict]) -> dict:
    ns = [b["n"] for b in hasil]
    out = {}
    for kunci in ("iteratif", "rekursif"):
        if f"waktu_{kunci}_ms" not in hasil[0]:
            continue
        for jenis, kol in (("waktu", f"waktu_{kunci}_ms"), ("perbandingan", f"perbandingan_{kunci}")):
            ys = [b[kol] for b in hasil]
            model, r2, _ = estimasi_kompleksitas(ns, ys)
            out[(kunci, jenis)] = {"model": model, "r2": r2, "slope": kemiringan_loglog(ns, ys)}
    return out


# ---------------------------------------------------------------------------
# Format tabel & ekspor
# ---------------------------------------------------------------------------
def format_tabel(hasil: list[dict], hanya: list[int] | None = None) -> str:
    """Tabel running time. Kolom menyesuaikan algoritma yang dipilih;
    bila keduanya dipilih, ditambah kolom selisih, rasio, dan yang tercepat."""
    ada_it = "waktu_iteratif_ms" in hasil[0]
    ada_re = "waktu_rekursif_ms" in hasil[0]
    kolom = [("n", 7)]
    if ada_it:
        kolom += [("Iteratif (ms)", 14), ("Cmp Iteratif", 13)]
    if ada_re:
        kolom += [("Rekursif (ms)", 14), ("Cmp Rekursif", 13)]
    if ada_it and ada_re:
        kolom += [("Selisih (ms)", 13), ("Rasio I/R", 10), ("Tercepat", 9)]
    garis = "+" + "+".join("-" * (w + 2) for _, w in kolom) + "+"
    baris = [garis, "|" + "|".join(f" {k:^{w}} " for k, w in kolom) + "|", garis]
    for b in hasil:
        if hanya and b["n"] not in hanya:
            continue
        sel = [f"{b['n']:>7}"]
        if ada_it:
            sel += [f"{b['waktu_iteratif_ms']:>14.4f}", f"{b['perbandingan_iteratif']:>13}"]
        if ada_re:
            sel += [f"{b['waktu_rekursif_ms']:>14.4f}", f"{b['perbandingan_rekursif']:>13}"]
        if ada_it and ada_re:
            ti, tr = b["waktu_iteratif_ms"], b["waktu_rekursif_ms"]
            sel += [f"{ti - tr:>13.4f}", f"{ti / max(tr, 1e-9):>9.2f}x",
                    f"{'Iteratif' if ti < tr else 'Rekursif':<9}"]
        baris.append("| " + " | ".join(sel) + " |")
    baris.append(garis)
    return "\n".join(baris)


def simpan_csv(hasil: list[dict], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(hasil[0].keys()))
        w.writeheader()
        w.writerows(hasil)
    return path
