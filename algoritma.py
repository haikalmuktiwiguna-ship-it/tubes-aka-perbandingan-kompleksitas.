from __future__ import annotations
import random

def insertion_sort_iteratif(data: list[int]) -> tuple[list[int], int]:
    arr = list(data)            # salin agar data asli tidak berubah
    perbandingan = 0
    for i in range(1, len(arr)):                # n - 1 kali
        kunci = arr[i]
        j = i - 1
        while j >= 0:                           # paling banyak i kali
            perbandingan += 1
            if arr[j] > kunci:
                arr[j + 1] = arr[j]             # geser ke kanan
                j -= 1
            else:
                break
        arr[j + 1] = kunci
    return arr, perbandingan

def _merge(kiri: list[int], kanan: list[int]) -> tuple[list[int], int]:
    hasil: list[int] = []
    i = j = perbandingan = 0
    while i < len(kiri) and j < len(kanan):
        perbandingan += 1
        if kiri[i] <= kanan[j]:
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil, perbandingan


def merge_sort_rekursif(data: list[int]) -> tuple[list[int], int]:
    """Mengurutkan list secara menaik dengan memanggil dirinya sendiri."""
    if len(data) <= 1:                          # basis rekursi
        return list(data), 0
    tengah = len(data) // 2
    kiri, c1 = merge_sort_rekursif(data[:tengah])    # T(n/2)
    kanan, c2 = merge_sort_rekursif(data[tengah:])   # T(n/2)
    gabung, c3 = _merge(kiri, kanan)                  # Theta(n)
    return gabung, c1 + c2 + c3

SKENARIO = {
    "terbaik": "Data sudah terurut menaik (best case Insertion Sort)",
    "rata": "Data acak (average case)",
    "terburuk": "Data terurut terbalik/menurun (worst case Insertion Sort)",
}


def generate_data(n: int, skenario: str = "rata", seed: int | None = 42) -> list[int]:
    rng = random.Random(seed)
    if skenario == "terbaik":
        return list(range(1, n + 1))
    if skenario == "terburuk":
        return list(range(n, 0, -1))
    if skenario == "rata":
        return [rng.randint(1, 10 * max(n, 1)) for _ in range(n)]
    raise ValueError(f"Skenario tidak dikenal: {skenario}")


ALGORITMA = {
    "Iteratif (Insertion Sort)": insertion_sort_iteratif,
    "Rekursif (Merge Sort)": merge_sort_rekursif,
}

KOMPLEKSITAS_TEORITIS = {
    "Iteratif (Insertion Sort)": {"terbaik": "Θ(n)", "rata": "Θ(n²)", "terburuk": "Θ(n²)"},
    "Rekursif (Merge Sort)": {"terbaik": "Θ(n log n)", "rata": "Θ(n log n)", "terburuk": "Θ(n log n)"},
}
