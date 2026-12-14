# =====================================================================
# algorithms/base.py — Kelas induk abstract untuk semua algoritma
# =====================================================================
"""Kontrak dasar seluruh algoritma visualizer.

File ini hanya bergantung pada standard library dan tidak boleh meng-import
tkinter supaya logika algoritma dapat diuji tanpa GUI.
"""

from abc import ABC, abstractmethod
from typing import Any, Generator


class Algorithm(ABC):
    """Kelas dasar semua algoritma.

    Menyimpan nama algoritma serta statistik (perbandingan dan langkah).
    Atribut statistik bersifat private; kelas turunan hanya boleh mengubahnya
    melalui method protected seperti ``_count_comparison()`` dan ``_event()``.
    """

    @abstractmethod
    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        ...

    @abstractmethod
    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        ...

    _LINE_BY_EVENT: dict[str, int] = {}

    def __init__(self, name: str) -> None:
        """Inisialisasi nama algoritma dan nolkan seluruh penghitung."""
        self.__name = name
        self.__comparisons = 0
        self.__steps = 0
        self._delay = 0.02  # jeda animasi default (detik); kecepatan UI lewat slider

    def get_name(self) -> str:
        """Kembalikan nama algoritma yang ditampilkan di UI."""
        return self.__name

    def get_comparisons(self) -> int:
        """Kembalikan jumlah perbandingan yang sudah dilakukan."""
        return self.__comparisons

    def get_steps(self) -> int:
        """Kembalikan jumlah langkah/event yang sudah dihasilkan."""
        return self.__steps

    def reset_stats(self) -> None:
        """Nolkan seluruh statistik sebelum menjalankan algoritma lagi."""
        self.__comparisons = 0
        self.__steps = 0

    def _count_comparison(self) -> None:
        """Tambahkan satu perbandingan (dipanggil kelas turunan)."""
        self.__comparisons += 1

    def _count_step(self) -> None:
        """Tambahkan satu langkah animasi (dipanggil otomatis lewat ``_event``)."""
        self.__steps += 1

    def _event(self, event: tuple) -> tuple:
        """Bungkus satu event: naikkan penghitung langkah lalu kembalikan event.

        Helper ini menjaga agar setiap ``yield`` pada kelas turunan otomatis
        tercatat sebagai satu langkah di statistik.
        """
        self._count_step()
        return event

    @abstractmethod
    def get_code_lines(self) -> list[str]:
        """Kembalikan baris kode yang ditampilkan di panel."""
        ...

    def get_line_for(self, event: tuple) -> int | None:
        """Kembalikan indeks baris sesuai jenis event."""
        return self._LINE_BY_EVENT.get(event[0])

    @abstractmethod
    def run(self, data: Any) -> Generator[tuple, None, None]:
        """Kontrak generator algoritma; implementasi ada di kelas konkret."""
        ...


class SortingAlgorithm(Algorithm):
    """Kelas dasar algoritma sorting (tetap abstract).

    Menambahkan penghitung pertukaran (swap) serta helper untuk menukar dua
    elemen list sekaligus mencatat statistiknya.
    """

    def __init__(self, name: str) -> None:
        """Inisialisasi kelas induk dan nolkan penghitung swap."""
        super().__init__(name)
        self.__swaps = 0

    def get_swaps(self) -> int:
        """Kembalikan jumlah pertukaran elemen yang sudah dilakukan."""
        return self.__swaps

    def reset_stats(self) -> None:
        """Nolkan statistik induk sekaligus penghitung swap."""
        super().reset_stats()
        self.__swaps = 0

    def _swap(self, data: list, i: int, j: int) -> None:
        """Tukar ``data[i]`` dan ``data[j]`` lalu tambah penghitung swap."""
        data[i], data[j] = data[j], data[i]
        self.__swaps += 1

    @abstractmethod
    def run(self, data: list) -> Generator[tuple, None, None]:
        """Kontrak generator sorting; bentuknya list dan diubah in-place."""
        ...


class PathfindingAlgorithm(Algorithm):
    """Kelas dasar algoritma pathfinding (tetap abstract).

    Menyimpan sel yang sudah dikunjungi, jalur akhir, dan referensi grid yang
    sedang diproses. Grid disimpan saat ``run()`` dimulai agar method bantu
    tidak perlu menerima grid berulang-ulang.
    """

    def __init__(self, name: str) -> None:
        """Inisialisasi kelas induk serta struktur data pathfinding."""
        super().__init__(name)
        self._visited = set()
        self._path = []
        self._grid = None

    def get_path(self) -> list:
        """Kembalikan salinan jalur akhir dari start ke end."""
        return list(self._path)

    def _neighbors(self, cell: tuple) -> list:
        """Kembalikan tetangga valid dengan urutan tetap atas, kanan, bawah, kiri.

        Sel di luar grid atau berupa tembok tidak dimasukkan. Urutan tetap
        membuat animasi konsisten dan pengujian deterministik.
        """
        if self._grid is None:
            raise RuntimeError("Grid belum disiapkan; jalankan run() lebih dahulu.")
        row, col = cell
        neighbors = []
        for delta_row, delta_col in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            next_row = row + delta_row
            next_col = col + delta_col
            if not self._grid.in_bounds(next_row, next_col):
                continue
            if self._grid.get_cell(next_row, next_col).is_wall():
                continue
            neighbors.append((next_row, next_col))
        return neighbors

    def _reconstruct_path(self, came_from: dict, end: tuple) -> list:
        """Susun jalur dari start ke end memakai peta ``came_from``."""
        path = []
        node = end
        while node is not None:
            path.append(node)
            node = came_from.get(node)
        path.reverse()
        return path

    @abstractmethod
    def run(self, data: Any) -> Generator[tuple, None, None]:
        """Kontrak generator pathfinding; menerima objek Grid."""
        ...