# =====================================================================
# services/stats_manager.py — StatsManager (riwayat statistik + export CSV)
# =====================================================================
"""Penyimpanan riwayat statistik dan export CSV."""

import csv
import time

from algorithms.base import Algorithm, SortingAlgorithm


class StatsManagerError(Exception):
    """Kesalahan pengelolaan statistik, misalnya export saat riwayat kosong."""


class StatsManager:
    """Menyimpan riwayat hasil algoritma dan mengekspornya ke CSV."""

    FIELDS = (
        "timestamp",
        "nama",
        "jenis",
        "perbandingan",
        "swap",
        "langkah",
        "waktu",
        "ukuran",
    )
    HEADER = (
        "Waktu Dicatat",
        "Algoritma",
        "Jenis",
        "Perbandingan",
        "Swap",
        "Langkah",
        "Waktu (detik)",
        "Ukuran Data",
    )

    def __init__(self) -> None:
        """Mulai dengan riwayat kosong."""
        self.__history = []

    def record(self, algo: Algorithm, elapsed: float, size: int = 0) -> None:
        """Simpan satu baris statistik dari algoritma yang selesai berjalan.

        Parameter ``size`` bersifat opsional (contoh parameter default gaya
        Python) karena algoritma tidak menyimpan ukuran inputnya sendiri.
        """
        if not isinstance(algo, Algorithm):
            raise TypeError("Statistik hanya dapat dicatat dari objek Algorithm.")
        is_sorting = isinstance(algo, SortingAlgorithm)
        row = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "nama": algo.get_name(),
            "jenis": "sorting" if is_sorting else "pathfinding",
            "perbandingan": algo.get_comparisons(),
            "swap": algo.get_swaps() if is_sorting else 0,
            "langkah": algo.get_steps(),
            "waktu": round(float(elapsed), 6),
            "ukuran": int(size),
        }
        self.__history.append(row)

    def get_history(self) -> list:
        """Kembalikan salinan riwayat agar data asli tidak dapat diubah luar."""
        return [dict(row) for row in self.__history]

    def clear(self) -> None:
        """Hapus seluruh riwayat."""
        self.__history.clear()

    def export_csv(self, path: str | None = None) -> str:
        """Tulis riwayat ke CSV dan kembalikan path akhir.

        Jika ``path`` bernilai None, nama file dibuat otomatis dengan pola
        ``hasil_YYYYMMDD_HHMMSS.csv``. Ini adalah contoh overloading gaya
        Python melalui parameter default.
        """
        if not self.__history:
            raise StatsManagerError(
                "Riwayat statistik masih kosong. Jalankan algoritma terlebih dahulu."
            )
        if path is None:
            path = time.strftime("hasil_%Y%m%d_%H%M%S.csv")
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(self.HEADER)
            for row in self.__history:
                writer.writerow([row[field] for field in self.FIELDS])
        return str(path)
