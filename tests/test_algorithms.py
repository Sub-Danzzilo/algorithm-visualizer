# =====================================================================
# tests/test_algorithms.py — Pengujian logika algoritma (tanpa GUI)
# =====================================================================
"""Pengujian standard library untuk seluruh logika non-GUI."""

import csv
import os
import tempfile
import unittest
from typing import Any, cast

from algorithms.base import Algorithm, PathfindingAlgorithm, SortingAlgorithm
from algorithms.pathfinding import AStar, BFS, DFS, Dijkstra
from algorithms.sorting import BubbleSort, InsertionSort, MergeSort, QuickSort, SelectionSort
from models.grid import Grid, GridCell
from services.race_controller import RaceController
from services.stats_manager import StatsManager, StatsManagerError

SORTING_CLASSES = (BubbleSort, SelectionSort, InsertionSort, MergeSort, QuickSort)
PATHFINDING_CLASSES = (BFS, DFS, Dijkstra, AStar)
SORTING_EVENTS = {"compare", "swap", "overwrite", "sorted", "done"}
PATHFINDING_EVENTS = {"frontier", "visit", "path", "no_path", "done"}


def collect(generator) -> list:
    """Habiskan generator dan kembalikan seluruh event yang dihasilkan."""
    return list(generator)


def make_grid(rows: int, cols: int, walls=()) -> Grid:
    """Buat grid dengan Start di kiri atas dan End di kanan bawah."""
    grid = Grid(rows, cols)
    grid.set_start(0, 0)
    grid.set_end(rows - 1, cols - 1)
    for row, col in walls:
        grid.set_wall(row, col)
    return grid


class AbstractClassTest(unittest.TestCase):
    """Kelas abstract tidak boleh dibuat objeknya secara langsung."""

    def test_abstract_classes_raise_type_error(self) -> None:
        """Algorithm, SortingAlgorithm, dan PathfindingAlgorithm harus abstract."""
        # Cast disengaja: pengujian negatif ini memang mencoba menginstansiasi
        # kelas abstract dan mengharapkan TypeError saat runtime.
        for cls in (Algorithm, SortingAlgorithm, PathfindingAlgorithm):
            with self.subTest(cls=cls.__name__):
                with self.assertRaises(TypeError):
                    cast(type[Any], cls)("Uji")


class SortingTest(unittest.TestCase):
    """Hasil sorting harus sama dengan ``sorted()`` pada semua kasus umum."""

    CASES = {
        "acak": [5, 2, 9, 1, 7, 3],
        "terurut": [1, 2, 3, 4, 5],
        "terbalik": [5, 4, 3, 2, 1],
        "duplikat": [3, 1, 3, 2, 1, 3],
        "satu elemen": [42],
        "kosong": [],
    }

    def test_sorting_results_match_sorted(self) -> None:
        """Setiap algoritma mengurutkan data dan menutup dengan event done."""
        for cls in SORTING_CLASSES:
            for case_name, values in self.CASES.items():
                with self.subTest(algo=cls.__name__, kasus=case_name):
                    algorithm = cls()
                    data = list(values)
                    events = collect(algorithm.run(data))
                    self.assertEqual(data, sorted(values))
                    self.assertEqual(events[-1], ("done",))
                    for event in events:
                        self.assertIn(event[0], SORTING_EVENTS)

    def test_sorting_statistics_and_rerun(self) -> None:
        """Statistik naik, reset menolkan, dan run kedua memberi hasil sama."""
        for cls in SORTING_CLASSES:
            with self.subTest(algo=cls.__name__):
                algorithm = cls()
                collect(algorithm.run([4, 1, 3, 2]))
                self.assertGreater(algorithm.get_comparisons(), 0)
                self.assertGreater(algorithm.get_steps(), 0)
                algorithm.reset_stats()
                self.assertEqual(algorithm.get_comparisons(), 0)
                self.assertEqual(algorithm.get_swaps(), 0)
                self.assertEqual(algorithm.get_steps(), 0)
                first_events = collect(algorithm.run([4, 1, 3, 2]))
                first_comparisons = algorithm.get_comparisons()
                second_events = collect(algorithm.run([4, 1, 3, 2]))
                self.assertEqual(first_events, second_events)
                self.assertEqual(algorithm.get_comparisons(), first_comparisons)

    def test_sorted_events_are_in_range(self) -> None:
        """Event ``sorted`` tidak boleh menunjuk indeks di luar data."""
        for cls in SORTING_CLASSES:
            with self.subTest(algo=cls.__name__):
                data = [3, 2, 1]
                for event in collect(cls().run(data)):
                    if event[0] == "sorted":
                        self.assertTrue(0 <= event[1] < len(data))


class PathfindingTest(unittest.TestCase):
    """Validasi jalur, konsistensi jalur terpendek, dan kasus tanpa jalur."""

    def assert_valid_path(self, path: list, grid: Grid) -> None:
        """Pastikan jalur berurutan, bersebelahan, dan tidak melewati tembok."""
        self.assertTrue(path, "Jalur tidak boleh kosong.")
        previous = None
        for cell in path:
            self.assertFalse(grid.get_cell(*cell).is_wall())
            if previous is not None:
                distance = abs(cell[0] - previous[0]) + abs(cell[1] - previous[1])
                self.assertEqual(distance, 1, "Sel jalur harus bersebelahan.")
            previous = cell

    def test_shortest_paths_agree(self) -> None:
        """BFS, Dijkstra, dan A* harus menghasilkan panjang jalur yang sama."""
        grid = make_grid(6, 7)
        lengths = []
        for cls in (BFS, Dijkstra, AStar):
            with self.subTest(algo=cls.__name__):
                algorithm = cls()
                events = collect(algorithm.run(grid))
                path = algorithm.get_path()
                self.assertEqual(events[-1], ("done",))
                self.assertIn("path", [event[0] for event in events])
                self.assertEqual(path[0], (0, 0))
                self.assertEqual(path[-1], (5, 6))
                self.assert_valid_path(path, grid)
                lengths.append(len(path))
        self.assertEqual(len(set(lengths)), 1)

    def test_dfs_returns_valid_path(self) -> None:
        """DFS boleh lebih panjang, tetapi jalurnya harus valid."""
        grid = make_grid(6, 7)
        algorithm = DFS()
        collect(algorithm.run(grid))
        path = algorithm.get_path()
        self.assert_valid_path(path, grid)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (5, 6))

    def test_no_path_when_end_is_walled_in(self) -> None:
        """Tujuan yang tertutup tembok menghasilkan no_path dan jalur kosong."""
        for cls in PATHFINDING_CLASSES:
            with self.subTest(algo=cls.__name__):
                grid = make_grid(5, 5, walls=((3, 4), (4, 3)))
                algorithm = cls()
                events = collect(algorithm.run(grid))
                types = [event[0] for event in events]
                self.assertIn("no_path", types)
                self.assertEqual(algorithm.get_path(), [])
                self.assertEqual(events[-1], ("done",))
                for event in events:
                    self.assertIn(event[0], PATHFINDING_EVENTS)

    def test_missing_start_or_end_raises_value_error(self) -> None:
        """Grid tanpa Start/End harus memunculkan ValueError yang jelas."""
        for cls in PATHFINDING_CLASSES:
            with self.subTest(algo=cls.__name__):
                grid = Grid(3, 3)
                grid.set_start(0, 0)
                with self.assertRaises(ValueError):
                    collect(cls().run(grid))
                empty_grid = Grid(3, 3)
                with self.assertRaises(ValueError):
                    collect(cls().run(empty_grid))


class GridModelTest(unittest.TestCase):
    """Validasi model Grid dan GridCell."""

    def test_invalid_state_is_rejected(self) -> None:
        """State sel di luar daftar sah harus ditolak."""
        cell = GridCell(0, 0)
        with self.assertRaises(ValueError):
            cell.set_state("unknown")

    def test_wall_out_of_bounds_raises(self) -> None:
        """Menembok sel di luar batas harus memunculkan IndexError."""
        grid = Grid(3, 3)
        with self.assertRaises(IndexError):
            grid.set_wall(3, 0)
        with self.assertRaises(IndexError):
            grid.set_wall(-1, 0)

    def test_moving_start_and_end_clears_old_state(self) -> None:
        """Memindahkan start/end harus mengosongkan state sel lama."""
        grid = Grid(4, 4)
        grid.set_start(0, 0)
        grid.set_end(3, 3)
        grid.set_start(1, 2)
        grid.set_end(2, 1)
        self.assertEqual(grid.get_cell(0, 0).get_state(), "empty")
        self.assertEqual(grid.get_cell(3, 3).get_state(), "empty")
        self.assertEqual(grid.get_cell(1, 2).get_state(), "start")
        self.assertEqual(grid.get_cell(2, 1).get_state(), "end")

    def test_start_cannot_be_placed_on_wall(self) -> None:
        """Start/End tidak boleh berada di atas tembok."""
        grid = Grid(3, 3)
        grid.set_wall(1, 1)
        with self.assertRaises(ValueError):
            grid.set_start(1, 1)
        with self.assertRaises(ValueError):
            grid.set_end(1, 1)

    def test_clear_search_keeps_walls_and_endpoints(self) -> None:
        """clear_search hanya menghapus state pencarian."""
        grid = Grid(4, 4)
        grid.set_start(0, 0)
        grid.set_end(3, 3)
        grid.set_wall(1, 1)
        grid.get_cell(0, 1).set_state("visited")
        grid.get_cell(1, 0).set_state("frontier")
        grid.get_cell(2, 2).set_state("path")
        grid.clear_search()
        self.assertEqual(grid.get_cell(1, 1).get_state(), "wall")
        self.assertEqual(grid.get_cell(0, 0).get_state(), "start")
        self.assertEqual(grid.get_cell(3, 3).get_state(), "end")
        self.assertEqual(grid.get_cell(0, 1).get_state(), "empty")
        self.assertEqual(grid.get_cell(1, 0).get_state(), "empty")
        self.assertEqual(grid.get_cell(2, 2).get_state(), "empty")


class StatsManagerTest(unittest.TestCase):
    """Validasi salinan riwayat dan export CSV."""

    def test_history_returns_a_copy(self) -> None:
        """Mengubah hasil get_history tidak boleh mengubah riwayat asli."""
        algorithm = BubbleSort()
        collect(algorithm.run([3, 1, 2]))
        stats = StatsManager()
        stats.record(algorithm, 0.125, size=3)
        copy = stats.get_history()
        copy[0]["nama"] = "Diubah"
        copy.append({"nama": "Palsu"})
        history = stats.get_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["nama"], "Bubble Sort")
        self.assertEqual(history[0]["jenis"], "sorting")
        self.assertEqual(history[0]["swap"], algorithm.get_swaps())
        self.assertEqual(history[0]["ukuran"], 3)

    def test_pathfinding_record_has_zero_swap(self) -> None:
        """Statistik pathfinding memakai jenis pathfinding dan swap nol."""
        algorithm = BFS()
        collect(algorithm.run(make_grid(4, 4)))
        stats = StatsManager()
        stats.record(algorithm, 0.01, size=16)
        row = stats.get_history()[0]
        self.assertEqual(row["jenis"], "pathfinding")
        self.assertEqual(row["swap"], 0)
        self.assertGreater(row["perbandingan"], 0)

    def test_export_csv_writes_header_and_rows(self) -> None:
        """File CSV harus memuat header yang benar dan satu baris data."""
        algorithm = QuickSort()
        collect(algorithm.run([2, 3, 1]))
        stats = StatsManager()
        stats.record(algorithm, 0.05, size=3)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "hasil.csv")
            saved = stats.export_csv(path)
            self.assertEqual(saved, path)
            with open(path, newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
        expected_header = [
            "Waktu Dicatat",
            "Algoritma",
            "Jenis",
            "Perbandingan",
            "Swap",
            "Langkah",
            "Waktu (detik)",
            "Ukuran Data",
        ]
        self.assertEqual(rows[0], expected_header)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "Quick Sort")

    def test_export_empty_history_raises(self) -> None:
        """Export tanpa riwayat harus memunculkan StatsManagerError."""
        with self.assertRaises(StatsManagerError):
            StatsManager().export_csv()


class RaceControllerTest(unittest.TestCase):
    """Validasi balapan lock-step dan salinan data per racer."""

    def test_race_finishes_and_sorts_each_dataset(self) -> None:
        """Semua racer selesai, ada pemenang, dan tiap dataset terurut."""
        controller = RaceController()
        controller.add_racer(BubbleSort())
        controller.add_racer(QuickSort())
        data = [5, 3, 8, 1, 9, 2]
        controller.start_race(data)
        steps = 0
        while not controller.is_finished() and steps < 10000:
            snapshot = controller.step()
            self.assertEqual(len(snapshot["racers"]), 2)
            steps += 1
        self.assertTrue(controller.is_finished())
        self.assertIsNotNone(controller.get_winner())
        for dataset in controller.get_datasets():
            self.assertEqual(dataset, sorted(data))
        self.assertEqual(data, [5, 3, 8, 1, 9, 2], "Data asli tidak boleh berubah.")

    def test_mixed_and_excess_racers_are_rejected(self) -> None:
        """Tipe campur ditolak dan racer keempat ditolak."""
        mixed = RaceController()
        mixed.add_racer(BubbleSort())
        with self.assertRaises(TypeError):
            mixed.add_racer(BFS())

        full = RaceController()
        for _ in range(3):
            full.add_racer(BubbleSort())
        with self.assertRaises(ValueError):
            full.add_racer(BubbleSort())

    def test_start_requires_two_racers(self) -> None:
        """Balapan dengan satu racer harus ditolak."""
        controller = RaceController()
        controller.add_racer(BubbleSort())
        with self.assertRaises(ValueError):
            controller.start_race([3, 1, 2])


if __name__ == "__main__":
    unittest.main()
