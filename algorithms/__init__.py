"""Paket algoritma dan registrasi nama yang dipakai App untuk dropdown."""

from .base import Algorithm, PathfindingAlgorithm, SortingAlgorithm
from .pathfinding import AStar, BFS, DFS, Dijkstra
from .sorting import BubbleSort, InsertionSort, MergeSort, QuickSort, SelectionSort

SORTING_ALGORITHMS = {
    "Bubble Sort": BubbleSort,
    "Selection Sort": SelectionSort,
    "Insertion Sort": InsertionSort,
    "Merge Sort": MergeSort,
    "Quick Sort": QuickSort,
}

PATHFINDING_ALGORITHMS = {
    "BFS": BFS,
    "DFS": DFS,
    "Dijkstra": Dijkstra,
    "A*": AStar,
}

__all__ = [
    "Algorithm",
    "SortingAlgorithm",
    "PathfindingAlgorithm",
    "BubbleSort",
    "SelectionSort",
    "InsertionSort",
    "MergeSort",
    "QuickSort",
    "BFS",
    "DFS",
    "Dijkstra",
    "AStar",
    "SORTING_ALGORITHMS",
    "PATHFINDING_ALGORITHMS",
]
