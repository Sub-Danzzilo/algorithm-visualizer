
"""Pengujian untuk model Grid dan GridCell."""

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


if __name__ == "__main__":
    unittest.main()
