# =====================================================================
# algorithms/pathfinding.py — Empat algoritma pathfinding konkret
# =====================================================================
"""Implementasi BFS, DFS, Dijkstra, dan A* berbasis generator event.

Semua kelas mewarisi :class:`PathfindingAlgorithm`, menyimpan referensi grid
saat ``run()`` dimulai, dan menghasilkan event sesuai kontrak AGENTS.md.
"""

from collections import deque
from heapq import heappop, heappush
from typing import Generator

from models.grid import Grid

from .base import PathfindingAlgorithm


class BFS(PathfindingAlgorithm):
    """Breadth-First Search memakai antrian ``deque``.

    Menjelajah lapis demi lapis sehingga jalur yang ditemukan selalu terpendek
    pada grid tanpa bobot. Kompleksitas waktu O(V + E) dengan V jumlah sel dan
    E jumlah sisi. Event ``frontier`` dihasilkan saat sel masuk antrian dan
    ``visit`` saat sel diambil untuk diproses.
    """

    def __init__(self) -> None:
        """Beri nama algoritma dan siapkan antrian kosong."""
        super().__init__("BFS")
        self.__queue = deque()

    def run(self, data: Grid) -> Generator[tuple, None, None]:
        """Jalankan BFS dan hasilkan event langkah demi langkah."""
        grid = data
        self.reset_stats()
        self._visited = set()
        self._path = []
        self._grid = grid
        start = grid.get_start()
        end = grid.get_end()
        if start is None or end is None:
            raise ValueError("Grid harus memiliki sel Start dan End sebelum dijalankan.")

        start_position = (start.get_row(), start.get_col())
        end_position = (end.get_row(), end.get_col())
        self.__queue = deque([start_position])
        discovered = {start_position}
        came_from = {}
        yield self._event(("frontier", start_position))

        found = False
        while self.__queue:
            current = self.__queue.popleft()
            self._visited.add(current)
            yield self._event(("visit", current))
            if current == end_position:
                found = True
                break
            for neighbor in self._neighbors(current):
                self._count_comparison()
                if neighbor in discovered:
                    continue
                discovered.add(neighbor)
                came_from[neighbor] = current
                self.__queue.append(neighbor)
                yield self._event(("frontier", neighbor))

        if found:
            self._path = self._reconstruct_path(came_from, end_position)
            for cell in self._path:
                yield self._event(("path", cell))
        else:
            yield self._event(("no_path",))
        yield self._event(("done",))


class DFS(PathfindingAlgorithm):
    """Depth-First Search memakai stack (list).

    Menjelajah sedalam mungkin sebelum mundur sehingga jalur yang ditemukan
    valid tetapi **tidak dijamin terpendek**; hasilnya bergantung pada urutan
    tetangga. Kompleksitas waktu O(V + E). Stack diisi kebalikan urutan
    tetangga agar sel atas dikunjungi lebih dahulu.
    """

    def __init__(self) -> None:
        """Beri nama algoritma dan siapkan stack kosong."""
        super().__init__("DFS")
        self.__stack = []

    def run(self, data: Grid) -> Generator[tuple, None, None]:
        """Jalankan DFS dan hasilkan event langkah demi langkah."""
        grid = data
        self.reset_stats()
        self._visited = set()
        self._path = []
        self._grid = grid
        start = grid.get_start()
        end = grid.get_end()
        if start is None or end is None:
            raise ValueError("Grid harus memiliki sel Start dan End sebelum dijalankan.")

        start_position = (start.get_row(), start.get_col())
        end_position = (end.get_row(), end.get_col())
        self.__stack = [start_position]
        discovered = {start_position}
        came_from = {}
        yield self._event(("frontier", start_position))

        found = False
        while self.__stack:
            current = self.__stack.pop()
            self._visited.add(current)
            yield self._event(("visit", current))
            if current == end_position:
                found = True
                break
            for neighbor in reversed(self._neighbors(current)):
                self._count_comparison()
                if neighbor in discovered:
                    continue
                discovered.add(neighbor)
                came_from[neighbor] = current
                self.__stack.append(neighbor)
                yield self._event(("frontier", neighbor))

        if found:
            self._path = self._reconstruct_path(came_from, end_position)
            for cell in self._path:
                yield self._event(("path", cell))
        else:
            yield self._event(("no_path",))
        yield self._event(("done",))


class Dijkstra(PathfindingAlgorithm):
    """Dijkstra memakai min-heap berisi tuple ``(jarak, baris, kolom)``.

    Pada grid ini bobot setiap langkah bernilai 1, tetapi struktur kode sudah
    siap bila bobot berbeda ditambahkan nanti. Kompleksitas waktu
    O((V + E) log V). Event ``frontier`` muncul saat sel masuk/relaksasi heap
    dan ``visit`` saat sel final dikeluarkan dari heap.
    """

    def __init__(self) -> None:
        """Beri nama algoritma dan siapkan heap kosong."""
        super().__init__("Dijkstra")
        self.__heap = []

    def run(self, data: Grid) -> Generator[tuple, None, None]:
        """Jalankan Dijkstra dan hasilkan event langkah demi langkah."""
        grid = data
        self.reset_stats()
        self._visited = set()
        self._path = []
        self._grid = grid
        start = grid.get_start()
        end = grid.get_end()
        if start is None or end is None:
            raise ValueError("Grid harus memiliki sel Start dan End sebelum dijalankan.")

        start_position = (start.get_row(), start.get_col())
        end_position = (end.get_row(), end.get_col())
        self.__heap = [(0, start_position[0], start_position[1])]
        best_distance = {start_position: 0}
        came_from = {}
        yield self._event(("frontier", start_position))

        found = False
        while self.__heap:
            distance, row, col = heappop(self.__heap)
            current = (row, col)
            if distance > best_distance.get(current, float("inf")):
                continue
            if current in self._visited:
                continue
            self._visited.add(current)
            yield self._event(("visit", current))
            if current == end_position:
                found = True
                break
            for neighbor in self._neighbors(current):
                self._count_comparison()
                new_distance = distance + 1
                if new_distance >= best_distance.get(neighbor, float("inf")):
                    continue
                best_distance[neighbor] = new_distance
                came_from[neighbor] = current
                heappush(self.__heap, (new_distance, neighbor[0], neighbor[1]))
                yield self._event(("frontier", neighbor))

        if found:
            self._path = self._reconstruct_path(came_from, end_position)
            for cell in self._path:
                yield self._event(("path", cell))
        else:
            yield self._event(("no_path",))
        yield self._event(("done",))


class AStar(PathfindingAlgorithm):
    """A* memakai min-heap dengan prioritas ``g + h``.

    ``g`` adalah jarak nyata dari start dan ``h`` adalah heuristic Manhattan.
    Karena heuristic konsisten pada grid empat arah, jalur pertama yang
    mencapai tujuan sudah optimal. Kompleksitas waktu bergantung pada
    heuristic, umumnya jauh lebih cepat daripada Dijkstra.
    """

    def __init__(self) -> None:
        """Beri nama algoritma dan siapkan heap kosong."""
        super().__init__("A*")
        self.__heap = []

    def __heuristic(self, first: tuple, second: tuple) -> int:
        """Hitung jarak Manhattan antara dua sel."""
        return abs(first[0] - second[0]) + abs(first[1] - second[1])

    def run(self, data: Grid) -> Generator[tuple, None, None]:
        """Jalankan A* dan hasilkan event langkah demi langkah."""
        grid = data
        self.reset_stats()
        self._visited = set()
        self._path = []
        self._grid = grid
        start = grid.get_start()
        end = grid.get_end()
        if start is None or end is None:
            raise ValueError("Grid harus memiliki sel Start dan End sebelum dijalankan.")

        start_position = (start.get_row(), start.get_col())
        end_position = (end.get_row(), end.get_col())
        start_priority = self.__heuristic(start_position, end_position)
        self.__heap = [(start_priority, 0, start_position[0], start_position[1])]
        best_distance = {start_position: 0}
        came_from = {}
        yield self._event(("frontier", start_position))

        found = False
        while self.__heap:
            _priority, distance, row, col = heappop(self.__heap)
            current = (row, col)
            if distance > best_distance.get(current, float("inf")):
                continue
            if current in self._visited:
                continue
            self._visited.add(current)
            yield self._event(("visit", current))
            if current == end_position:
                found = True
                break
            for neighbor in self._neighbors(current):
                self._count_comparison()
                new_distance = distance + 1
                if new_distance >= best_distance.get(neighbor, float("inf")):
                    continue
                best_distance[neighbor] = new_distance
                came_from[neighbor] = current
                priority = new_distance + self.__heuristic(neighbor, end_position)
                heappush(self.__heap, (priority, new_distance, neighbor[0], neighbor[1]))
                yield self._event(("frontier", neighbor))

        if found:
            self._path = self._reconstruct_path(came_from, end_position)
            for cell in self._path:
                yield self._event(("path", cell))
        else:
            yield self._event(("no_path",))
        yield self._event(("done",))
