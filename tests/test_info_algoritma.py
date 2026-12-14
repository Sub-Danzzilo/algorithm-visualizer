import unittest

from algorithms import PATHFINDING_ALGORITHMS, SORTING_ALGORITHMS
from models.grid import Grid


class TestCodeHighlight(unittest.TestCase):
    def assert_valid_mapping(self, algorithm, events, required_event):
        lines = algorithm.get_code_lines()
        self.assertIsInstance(lines, list)
        self.assertTrue(lines)
        self.assertTrue(all(isinstance(line, str) for line in lines))

        found_required_event = False
        for event in events:
            index = algorithm.get_line_for(event)

            if event[0] == required_event:
                found_required_event = True
                self.assertIsNotNone(index, f"Event {required_event} belum dipetakan")

            if index is not None:
                self.assertIsInstance(index, int)
                self.assertGreaterEqual(index, 0)
                self.assertLess(index, len(lines))

        self.assertTrue(found_required_event, f"Event {required_event} tidak muncul")

    def test_sorting_code_highlight(self):
        for name, algorithm_class in SORTING_ALGORITHMS.items():
            with self.subTest(algorithm=name):
                algorithm = algorithm_class()
                events = algorithm.run([5, 2, 4, 1, 3])
                self.assert_valid_mapping(algorithm, events, "compare")

    def test_pathfinding_code_highlight(self):
        for name, algorithm_class in PATHFINDING_ALGORITHMS.items():
            with self.subTest(algorithm=name):
                grid = Grid(5, 5)
                grid.set_start(0, 0)
                grid.set_end(4, 4)

                algorithm = algorithm_class()
                events = algorithm.run(grid)
                self.assert_valid_mapping(algorithm, events, "visit")


class TestAlgorithmComplexity(unittest.TestCase):
    def test_all_algorithms_expose_complexity_and_description(self):
        keys = {"best", "average", "worst", "space"}
        for registry in (SORTING_ALGORITHMS, PATHFINDING_ALGORITHMS):
            for name, algorithm_class in registry.items():
                with self.subTest(algorithm=name):
                    algorithm = algorithm_class()
                    complexity = algorithm.get_complexity()
                    self.assertIsInstance(complexity, dict)
                    self.assertEqual(keys, set(complexity))
                    for value in complexity.values():
                        self.assertIsInstance(value, str)
                        self.assertTrue(value.strip())
                    description = algorithm.get_description()
                    self.assertIsInstance(description, str)
                    self.assertTrue(description.strip())
