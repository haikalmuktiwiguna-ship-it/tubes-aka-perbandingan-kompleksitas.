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

| Requirement | Menu | Isi |
|---|---|---|
| 1. Antarmuka utama | Menu utama | Menampilkan algoritma yang dipilih, input size, status hasil uji, dan daftar menu |
| 2. User dapat memilih iteratif atau rekursif | **[1]** | Iteratif saja, rekursif saja, atau keduanya |
| 3. User dapat menentukan input size | **[2]** | Ketik angka n sendiri (satu atau beberapa), rentang dengan step, atau bawaan 1, 10, 20, …, 1000. Menu [3] juga menanyakan n sebelum pengujian (Enter = pakai pengaturan aktif) |
| 4. Tabel perbandingan running time iteratif vs rekursif | **[3]** | Tabel waktu, jumlah perbandingan, selisih, rasio, algoritma tercepat, dan kesimpulan. Bisa satu skenario atau ketiganya sekaligus. Disimpan juga sebagai CSV |
| 5. Visualisasi grafik running time | **[4]** | Grafik ASCII di terminal dan PNG di folder `hasil/` (bisa dibuka di jendela). Bila ketiga skenario diuji, dibuat juga grafik gabungan |

Deskripsi tugas poin 5 (analisis efisiensi dan kelas kompleksitas) ada di menu **[5]**:
analisis teoritis (rekurens, Teorema Master), kelas kompleksitas empiris dari hasil uji, dan kesimpulan.

Menu tambahan: **[6] Demo pengurutan** langkah demi langkah dengan data yang diketik sendiri, termasuk pohon rekursi Merge Sort.

Alur yang disarankan: [1] pilih algoritma → [2] tentukan n → [3] tabel → [4] grafik → [5] analisis.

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
