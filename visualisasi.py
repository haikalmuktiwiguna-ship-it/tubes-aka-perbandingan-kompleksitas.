"""
visualisasi.py
Membuat grafik running time:
  * PNG dengan matplotlib (untuk laporan)
  * Grafik ASCII di terminal (cadangan bila matplotlib tidak terpasang)
"""

from __future__ import annotations

from pathlib import Path

from benchmark import NAMA_SKENARIO

WARNA_ITER = "#2a78d6"
WARNA_REK = "#e0742b"


def matplotlib_tersedia() -> bool:
    try:
        import matplotlib  # noqa: F401
        return True
    except ImportError:
        return False


def _plot_seri(ax, hasil: list[dict], pola: str, ms: float = 3) -> None:
    """Menggambar garis untuk algoritma yang ada di hasil."""
    ns = [b["n"] for b in hasil]
    for kunci, gaya, warna, label in (("iteratif", "-o", WARNA_ITER, "Iteratif (Insertion Sort)"),
                                       ("rekursif", "-s", WARNA_REK, "Rekursif (Merge Sort)")):
        kol = pola.format(kunci)
        if kol in hasil[0]:
            ax.plot(ns, [b[kol] for b in hasil], gaya, ms=ms, color=warna, label=label)


def simpan_grafik_png(hasil: list[dict], skenario: str, path: str | Path,
                      tampilkan: bool = False) -> Path | None:
    """Grafik 2 panel: running time (kiri) dan jumlah perbandingan (kanan)."""
    if not matplotlib_tersedia():
        return None
    import matplotlib
    if not tampilkan:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ns = [b["n"] for b in hasil]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    judul = NAMA_SKENARIO.get(skenario, skenario)

    _plot_seri(ax1, hasil, "waktu_{}_ms")
    ax1.set_title(f"Running Time — {judul}")
    ax1.set_xlabel("Ukuran input (n)")
    ax1.set_ylabel("Waktu (milidetik)")

    _plot_seri(ax2, hasil, "perbandingan_{}")
    ax2.set_title(f"Jumlah Perbandingan — {judul}")
    ax2.set_xlabel("Ukuran input (n)")
    ax2.set_ylabel("Jumlah perbandingan")

    for ax in (ax1, ax2):
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    if tampilkan:
        plt.show()
    plt.close(fig)
    return path


def simpan_grafik_gabungan(semua: dict[str, list[dict]], path: str | Path,
                           tampilkan: bool = False) -> Path | None:
    """Satu gambar berisi running time ketiga skenario berdampingan."""
    if not matplotlib_tersedia() or not semua:
        return None
    import matplotlib
    if not tampilkan:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(semua), figsize=(6 * len(semua), 4.8), squeeze=False)
    for ax, (sk, hasil) in zip(axes[0], semua.items()):
        ns = [b["n"] for b in hasil]
        _plot_seri(ax, hasil, "waktu_{}_ms", ms=2.5)
        ax.set_title(NAMA_SKENARIO.get(sk, sk))
        ax.set_xlabel("Ukuran input (n)")
        ax.set_ylabel("Waktu (ms)")
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Perbandingan Running Time Iteratif vs Rekursif")
    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    if tampilkan:
        plt.show()
    plt.close(fig)
    return path


def grafik_ascii(hasil: list[dict], lebar: int = 60, tinggi: int = 18) -> str:
    """Plot sederhana di terminal. I = Iteratif, R = Rekursif, * = tumpang tindih."""
    ns = [b["n"] for b in hasil]
    ti = [b.get("waktu_iteratif_ms") for b in hasil]
    tr = [b.get("waktu_rekursif_ms") for b in hasil]
    y_max = max(v for v in ti + tr if v is not None) or 1e-9
    x_min, x_max = min(ns), max(ns)
    rentang_x = (x_max - x_min) or 1
    kanvas = [[" "] * lebar for _ in range(tinggi)]

    def titik(n, y, simbol):
        kol = round((n - x_min) / rentang_x * (lebar - 1))
        bar = tinggi - 1 - round(y / y_max * (tinggi - 1))
        lama = kanvas[bar][kol]
        kanvas[bar][kol] = "*" if lama not in (" ", simbol) else simbol

    for n, a, b in zip(ns, ti, tr):
        if a is not None:
            titik(n, a, "I")
        if b is not None:
            titik(n, b, "R")

    baris = []
    for i, isi in enumerate(kanvas):
        label = f"{y_max * (tinggi - 1 - i) / (tinggi - 1):9.3f} |" if i % 3 == 0 else "          |"
        baris.append(label + "".join(isi))
    baris.append("          +" + "-" * lebar)
    baris.append(f"           n={x_min}".ljust(lebar - 2) + f"n={x_max}")
    baris.append("  Sumbu Y: waktu (ms)    I = Iteratif   R = Rekursif   * = berimpit")
    return "\n".join(baris)
