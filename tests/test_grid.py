
"""Pengujian untuk model Grid dan GridCell."""

import random
import unittest

from models.grid import Grid


class TestGrid(unittest.TestCase):
    """Menguji perilaku Grid yang digunakan pada fitur pathfinding."""

    def test_set_wall_menolak_start(self):
        """Start tidak boleh diubah menjadi tembok."""
        grid = Grid(5, 5)
        grid.set_start(0, 0)

        with self.assertRaises(ValueError):
            grid.set_wall(0, 0)

    def test_set_wall_menolak_end(self):
        """End tidak boleh diubah menjadi tembok."""
        grid = Grid(5, 5)
        grid.set_end(4, 4)

        with self.assertRaises(ValueError):
            grid.set_wall(4, 4)

    def test_hapus_tembok_kembali_kosong(self):
        """Sel kembali kosong setelah status tembok dihapus."""
        grid = Grid(5, 5)
        grid.set_wall(2, 2)

        grid.get_cell(2, 2).set_wall(False)

        self.assertEqual(
            grid.get_cell(2, 2).get_state(),
            "empty"
        )

    def test_tembok_acak_melindungi_start_dan_end(self):
        """Tembok acak tidak boleh mengenai Start dan End."""
        grid = Grid(5, 5)
        grid.set_start(0, 0)
        grid.set_end(4, 4)

        grid.randomize_walls(
            density=0.5,
            rng=random.Random(42)
        )

        self.assertFalse(grid.get_start().is_wall())
        self.assertFalse(grid.get_end().is_wall())

        self.assertEqual(grid.get_start().get_state(), "start")
        self.assertEqual(grid.get_end().get_state(), "end")

    def test_density_nol_tidak_membuat_tembok(self):
        """Kepadatan nol tidak menghasilkan tembok."""
        grid = Grid(5, 5)

        grid.randomize_walls(
            density=0,
            rng=random.Random(42)
        )

        for row in range(grid.get_rows()):
            for col in range(grid.get_cols()):
                self.assertFalse(grid.get_cell(row, col).is_wall())

    def test_density_tidak_valid_ditolak(self):
        """Kepadatan di luar rentang 0 sampai 0.5 harus ditolak."""
        grid = Grid(5, 5)

        with self.assertRaises(ValueError):
            grid.randomize_walls(density=-0.1)

        with self.assertRaises(ValueError):
            grid.randomize_walls(density=0.6)

    def test_tembok_acak_dengan_seed_sama_hasilnya_sama(self):
        """Seed yang sama menghasilkan pola tembok yang sama."""
        grid_pertama = Grid(5, 5)
        grid_kedua = Grid(5, 5)

        grid_pertama.randomize_walls(
            density=0.3,
            rng=random.Random(42)
        )

        grid_kedua.randomize_walls(
            density=0.3,
            rng=random.Random(42)
        )

        for row in range(5):
            for col in range(5):
                self.assertEqual(
                    grid_pertama.get_cell(row, col).is_wall(),
                    grid_kedua.get_cell(row, col).is_wall()
                )


if __name__ == "__main__":
    unittest.main()
