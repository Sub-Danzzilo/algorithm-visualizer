
# =====================================================================
# models/grid.py — Grid dan GridCell untuk mode pathfinding
# =====================================================================
"""Model grid untuk mode pathfinding. Tidak bergantung pada tkinter."""

import random

VALID_STATES = (
    "empty",
    "wall",
    "start",
    "end",
    "frontier",
    "visited",
    "path",
)


class GridCell:
    """Satu sel grid beserta status tembok dan state visualnya."""

    def __init__(self, row: int, col: int) -> None:
        """Simpan posisi sel; awalnya bukan tembok dan berstate ``empty``."""
        self.__row = row
        self.__col = col
        self.__is_wall = False
        self.__state = "empty"

    def get_row(self) -> int:
        """Kembalikan indeks baris sel."""
        return self.__row

    def get_col(self) -> int:
        """Kembalikan indeks kolom sel."""
        return self.__col

    def get_state(self) -> str:
        """Kembalikan state visual sel saat ini."""
        return self.__state

    def set_state(self, state: str) -> None:
        """Ubah state visual sel; tolak nilai yang tidak dikenal."""
        if state not in VALID_STATES:
            raise ValueError(f"State sel tidak valid: {state!r}.")
        self.__state = state

    def is_wall(self) -> bool:
        """Kembalikan True bila sel adalah tembok."""
        return self.__is_wall

    def set_wall(self, value: bool = True) -> None:
        """Tandai sel sebagai tembok atau hapus tanda temboknya.

        Parameter default ``value=True`` adalah contoh parameter default gaya
        Python untuk memudahkan pemanggilan ``set_wall()``.
        """
        self.__is_wall = bool(value)
        if self.__is_wall:
            if self.__state not in ("start", "end"):
                self.__state = "wall"
        elif self.__state == "wall":
            self.__state = "empty"


class Grid:
    """Matriks GridCell dengan penanda start/end (composition)."""

    def __init__(self, rows: int, cols: int) -> None:
        """Buat grid ``rows`` x ``cols`` berisi sel kosong."""
        if rows <= 0 or cols <= 0:
            raise ValueError("Ukuran grid harus lebih besar dari nol.")
        self.__rows = rows
        self.__cols = cols
        self.__cells = [
            [GridCell(row, col) for col in range(cols)]
            for row in range(rows)
        ]
        self.__start = None
        self.__end = None

    def get_rows(self) -> int:
        """Kembalikan jumlah baris grid."""
        return self.__rows

    def get_cols(self) -> int:
        """Kembalikan jumlah kolom grid."""
        return self.__cols

    def in_bounds(self, row: int, col: int) -> bool:
        """Kembalikan True bila koordinat berada di dalam grid."""
        return 0 <= row < self.__rows and 0 <= col < self.__cols

    def get_cell(self, row: int, col: int) -> GridCell:
        """Kembalikan sel pada koordinat tertentu dengan validasi batas."""
        if not self.in_bounds(row, col):
            raise IndexError(
                f"Sel ({row}, {col}) di luar batas grid "
                f"{self.__rows}x{self.__cols}."
            )
        return self.__cells[row][col]

    def set_wall(self, row: int, col: int) -> None:
        """Jadikan sel sebagai tembok; start/end tidak boleh ditembok."""
        cell = self.get_cell(row, col)
        if cell is self.__start or cell is self.__end:
            raise ValueError("Sel Start atau End tidak boleh dijadikan tembok.")
        cell.set_wall(True)

    def randomize_walls(
        self,
        density: float = 0.25,
        rng: random.Random | None = None,
    ) -> None:
        """Buat tembok secara acak sesuai tingkat kepadatan.

        Parameter density menentukan peluang setiap sel menjadi tembok.
        Posisi Start dan End selalu dilindungi.
        """
        if not 0 <= density <= 0.5:
            raise ValueError(
                "Kepadatan tembok harus berada antara 0 dan 0.5."
            )

        generator = rng if rng is not None else random.Random()

        # Hapus hasil pencarian dan tembok lama.
        self.clear_search()

        for row in self.__cells:
            for cell in row:
                cell.set_wall(False)

        # Buat tembok baru secara acak.
        for row in self.__cells:
            for cell in row:
                if cell is self.__start or cell is self.__end:
                    continue

                if generator.random() < density:
                    self.set_wall(cell.get_row(), cell.get_col())

    def set_start(self, row: int, col: int) -> None:
        """Tempatkan Start pada sel tertentu dan bersihkan Start lama."""
        cell = self.get_cell(row, col)
        if cell.is_wall():
            raise ValueError("Sel Start tidak boleh berada di atas tembok.")
        if cell is self.__end:
            raise ValueError("Start dan End tidak boleh berada di sel yang sama.")
        if cell is self.__start:
            return
        if self.__start is not None:
            self.__start.set_state("empty")
        self.__start = cell
        cell.set_state("start")

    def set_end(self, row: int, col: int) -> None:
        """Tempatkan End pada sel tertentu dan bersihkan End lama."""
        cell = self.get_cell(row, col)
        if cell.is_wall():
            raise ValueError("Sel End tidak boleh berada di atas tembok.")
        if cell is self.__start:
            raise ValueError("Start dan End tidak boleh berada di sel yang sama.")
        if cell is self.__end:
            return
        if self.__end is not None:
            self.__end.set_state("empty")
        self.__end = cell
        cell.set_state("end")

    def get_start(self) -> GridCell | None:
        """Kembalikan sel Start atau None bila belum ditempatkan."""
        return self.__start

    def get_end(self) -> GridCell | None:
        """Kembalikan sel End atau None bila belum ditempatkan."""
        return self.__end

    def clear_search(self) -> None:
        """Hapus state frontier/visited/path, tetapi pertahankan tembok dan penanda."""
        for row in self.__cells:
            for cell in row:
                if cell.get_state() in ("frontier", "visited", "path"):
                    cell.set_state("empty")
        # Penanda start/end bisa ikut terwarnai saat animasi; pulihkan.
        if self.__start is not None:
            self.__start.set_state("start")
        if self.__end is not None:
            self.__end.set_state("end")

    def clear(self) -> None:
        """Kosongkan seluruh grid, termasuk tembok, start, dan end."""
        for row in self.__cells:
            for cell in row:
                cell.set_wall(False)
                cell.set_state("empty")
        self.__start = None
        self.__end = None
