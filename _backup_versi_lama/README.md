# Analisis Perbandingan Kompleksitas Algoritma

Tugas Besar Analisis Kompleksitas Algoritma — Python

**Studi kasus:** pengurutan (sorting) data bilangan bulat secara menaik.

| Jenis | Algoritma | Terbaik | Rata-rata | Terburuk | Memori tambahan |
|---|---|---|---|---|---|
| Iteratif | Insertion Sort | Θ(n) | Θ(n²) | Θ(n²) | O(1) |
| Rekursif | Merge Sort | Θ(n log n) | Θ(n log n) | Θ(n log n) | O(n) |

Merge Sort: T(n) = 2T(n/2) + Θ(n). Dengan Teorema Master (a = 2, b = 2, d = 1, a = b^d) hasilnya Θ(n log n).

**Kenapa sorting?** Sorting adalah langkah awal di banyak pengolahan data (pencarian, ranking, statistik).
Insertion Sort mewakili pendekatan iteratif yang sederhana, sedangkan Merge Sort mewakili pendekatan
rekursif *divide and conquer*. Keduanya menyelesaikan masalah yang sama, tetapi kelas kompleksitasnya
berbeda, jadi cocok untuk dibandingkan.

## Cara menjalankan

```bash
pip install -r requirements.txt    # matplotlib, untuk grafik PNG
python main.py
```

Tanpa matplotlib program tetap jalan; grafik hanya muncul dalam bentuk ASCII di terminal.

## Menu aplikasi dan kaitannya dengan Application Requirement

| Requirement | Di program |
|---|---|
| 1. Antarmuka utama | Menu utama yang menampilkan pengaturan aktif (algoritma dan input size) |
| 2. User dapat memilih iteratif atau rekursif | Menu **[1] Pilih algoritma**: iteratif saja, rekursif saja, atau keduanya |
| 3. User dapat menentukan input size | Menu **[3]** dan **[4]** langsung meminta angka n sebelum pengujian (Enter = pakai pengaturan aktif). Menu **[2] Tentukan input size** juga tersedia: bawaan 1, 10, 20, …, 1000, rentang dengan step, daftar sendiri, atau satu n |
| 4. Tabel perbandingan running time iteratif vs rekursif | Menu **[3]**: tabel waktu, jumlah perbandingan, selisih, rasio, dan algoritma tercepat (juga disimpan sebagai CSV) |
| 5. Visualisasi grafik running time | Menu **[3]**: grafik ASCII di terminal dan PNG (bisa dibuka di jendela). Menu **[4]**: grafik gabungan tiga skenario |

Menu tambahan:
- **[5] Demo pengurutan** langkah demi langkah, termasuk pohon rekursi Merge Sort.
- **[6] Analisis kompleksitas teoritis** kedua algoritma.

## Cara kelas kompleksitas ditentukan secara empiris

- Waktu diukur dengan `time.perf_counter()`. Tiap ukuran dijalankan beberapa kali, lalu diambil mediannya.
- Selain waktu, program menghitung **jumlah perbandingan**. Angka ini tidak terpengaruh kondisi laptop.
- Uji rasio: untuk model f(n) yang benar, nilai y / f(n) hampir konstan. Program mencoba O(1), O(log n), O(n), O(n log n), O(n²), dan O(n³), lalu memilih model dengan koefisien variasi terkecil.
- Program juga menampilkan kemiringan grafik log-log: sekitar 1 berarti linear atau n log n, sekitar 2 berarti kuadratik.

## Struktur file

| File | Isi |
|---|---|
| `main.py` | Menu terminal |
| `algoritma.py` | Insertion Sort (iteratif), Merge Sort (rekursif), dan pembangkit data |
| `benchmark.py` | Pengukuran running time, estimasi kompleksitas, dan ekspor CSV |
| `visualisasi.py` | Grafik PNG (matplotlib) dan grafik ASCII |
| `test_algoritma.py` | Unit test (`python -m unittest test_algoritma.py`) |
