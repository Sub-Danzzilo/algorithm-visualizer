
"""Pengujian fitur pengaturan jumlah data pada App."""

import unittest

from app import App


class AppDataTest(unittest.TestCase):
    """Pengujian pembuatan data sorting berdasarkan jumlah pilihan."""

    def test_prepare_data_uses_selected_size(self):
        """Jumlah data harus mengikuti nilai __data_size."""
        for size in (10, 30, 80):
            with self.subTest(size=size):
                app = App.__new__(App)
                app._App__data_size = size

                app._App__prepare_data()

                data = app._App__data
                self.assertEqual(len(data), size)
                self.assertTrue(
                    all(5 <= value <= 100 for value in data)
                )


if __name__ == "__main__":
    unittest.main()
