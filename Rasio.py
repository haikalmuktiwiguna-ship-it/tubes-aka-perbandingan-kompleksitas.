import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HASIL = Path(__file__).resolve().parent / "hasil"
SERI = [("terbaik", "Best case", "-", "#2e7d5b"),
        ("rata", "Average case", "--", "#7b4a9e"),
        ("terburuk", "Worst case", ":", "#444444")]


def angka(x, _=None):
    """Format angka gaya Indonesia: 0,05 dan 1.000."""
    return f"{x:,.0f}".replace(",", ".") if x >= 1 else f"{x:g}".replace(".", ",")


fig, ax = plt.subplots(figsize=(13.2, 6.7))
for nama, label, gaya, warna in SERI:
    with open(HASIL / f"running_time_{nama}.csv") as f:
        data = [r for r in csv.DictReader(f) if int(r["n"]) >= 8]
    n = [int(r["n"]) for r in data]
    rasio = [float(r["waktu_iteratif_ms"]) / float(r["waktu_rekursif_ms"]) for r in data]
    ax.plot(n, rasio, linestyle=gaya, color=warna, linewidth=2.2, label=label)

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(8, 1300)
ax.set_ylim(0.04, 60)
for sumbu, titik in ((ax.xaxis, [10, 20, 50, 100, 200, 500, 1000]),
                     (ax.yaxis, [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 40])):
    sumbu.set_major_locator(FixedLocator(titik))
    sumbu.set_minor_locator(NullLocator())
    sumbu.set_major_formatter(FuncFormatter(angka))

ax.axhline(1, color="#666666", linewidth=1.8)
ax.text(1270, 1.15, "impas (rasio = 1)", ha="right", color="#666666", fontsize=11)
ax.text(1270, 2.9, "Merge Sort lebih cepat", ha="right", style="italic", fontsize=12)
ax.text(1270, 0.48, "Insertion Sort lebih cepat", ha="right", style="italic", fontsize=12)

ax.set_xlabel("Ukuran input (n), skala log", fontsize=13)
ax.set_ylabel("Waktu iteratif / waktu rekursif, skala log", fontsize=13)
ax.tick_params(labelsize=12)
ax.grid(color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=12)

fig.tight_layout()
fig.savefig(HASIL / "grafik_rasio.png", dpi=150)
print("Tersimpan:", HASIL / "grafik_rasio.png")
