"""Uji kebenaran algoritma.  Jalankan: python -m unittest test_algoritma.py"""

import random
import unittest

from algoritma import generate_data, insertion_sort_iteratif, merge_sort_rekursif
from benchmark import estimasi_kompleksitas


class TestSorting(unittest.TestCase):
    def test_kasus_khusus(self):
        for data in ([], [1], [2, 1], [3, 3, 3], [-5, 0, 5, -1]):
            for f in (insertion_sort_iteratif, merge_sort_rekursif):
                self.assertEqual(f(data)[0], sorted(data))

    def test_acak(self):
        rng = random.Random(0)
        for _ in range(200):
            data = [rng.randint(-100, 100) for _ in range(rng.randint(0, 60))]
            self.assertEqual(insertion_sort_iteratif(data)[0], sorted(data))
            self.assertEqual(merge_sort_rekursif(data)[0], sorted(data))

    def test_data_asli_tidak_berubah(self):
        data = [3, 1, 2]
        insertion_sort_iteratif(data)
        merge_sort_rekursif(data)
        self.assertEqual(data, [3, 1, 2])

    def test_jumlah_perbandingan_insertion(self):
        n = 100
        self.assertEqual(insertion_sort_iteratif(generate_data(n, "terbaik"))[1], n - 1)
        self.assertEqual(insertion_sort_iteratif(generate_data(n, "terburuk"))[1], n * (n - 1) // 2)

    def test_estimasi_model(self):
        ns = list(range(10, 1001, 10))
        self.assertEqual(estimasi_kompleksitas(ns, [n * n for n in ns])[0], "O(n²)")
        self.assertEqual(estimasi_kompleksitas(ns, [3 * n + 7 for n in ns])[0], "O(n)")


if __name__ == "__main__":
    unittest.main()
