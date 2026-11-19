# =====================================================================
# services/race_controller.py — RaceController (mode balapan algoritma)
# =====================================================================
"""Pengendali mode balapan 2-3 algoritma secara lock-step."""

import time
from typing import Generator

from algorithms.base import Algorithm, PathfindingAlgorithm, SortingAlgorithm


class RaceController:
    """Menjalankan beberapa algoritma sejenis secara adil, satu event per tick."""

    def __init__(self) -> None:
        """Siapkan daftar racer dan status balapan kosong."""
        self.__racers: list[Algorithm] = []
        self.__winner: Algorithm | None = None
        self.__generators: list[Generator[tuple, None, None]] = []
        self.__datasets: list[list] = []
        self.__finished: set[int] = set()
        self.__events: list[tuple | None] = []
        self.__elapsed: list[float] = []
        self.__category: str | None = None

    def __category_of(self, algo: Algorithm) -> str | None:
        """Kembalikan jenis algoritma (``sorting``/``pathfinding``) atau None."""
        if isinstance(algo, SortingAlgorithm):
            return "sorting"
        if isinstance(algo, PathfindingAlgorithm):
            return "pathfinding"
        return None

    def add_racer(self, algo: Algorithm) -> None:
        """Tambahkan racer; maksimal tiga dan semua harus sejenis."""
        if not isinstance(algo, Algorithm):
            raise TypeError("Racer harus berupa objek Algorithm.")
        if len(self.__racers) >= 3:
            raise ValueError("Mode Race maksimal menggunakan tiga racer.")
        category = self.__category_of(algo)
        if category is None:
            raise TypeError("Jenis algoritma racer tidak dikenal.")
        if self.__category is None:
            self.__category = category
        elif self.__category != category:
            raise TypeError("Semua racer harus sejenis (sorting semua atau pathfinding semua).")
        self.__racers.append(algo)

    def start_race(self, data: list) -> None:
        """Beri setiap racer salinan data sendiri lalu buat generatornya."""
        if len(self.__racers) < 2:
            raise ValueError("Mode Race membutuhkan minimal dua racer.")
        if self.__category != "sorting":
            raise ValueError("Mode Race saat ini hanya mendukung algoritma sorting.")
        self.__winner = None
        self.__finished = set()
        self.__datasets = [list(data) for _ in self.__racers]
        self.__generators = [
            algo.run(dataset) for algo, dataset in zip(self.__racers, self.__datasets)
        ]
        self.__events.clear()
        for _ in self.__racers:
            self.__events.append(None)
        self.__elapsed = [0.0] * len(self.__racers)

    def step(self) -> dict:
        """Maju satu event untuk setiap racer yang belum selesai (lock-step)."""
        if not self.__generators:
            raise RuntimeError("Balapan belum dimulai; panggil start_race() lebih dahulu.")
        for index, generator in enumerate(self.__generators):
            if index in self.__finished:
                continue
            started = time.perf_counter()
            try:
                event = next(generator)
            except StopIteration:
                event = ("done",)
            self.__elapsed[index] += time.perf_counter() - started
            self.__events[index] = event
            if event and event[0] == "done":
                self.__finished.add(index)
                if self.__winner is None:
                    self.__winner = self.__racers[index]

        snapshot = {"racers": [], "winner": self.__winner}
        for index, algo in enumerate(self.__racers):
            snapshot["racers"].append(
                {
                    "algorithm": algo,
                    "name": algo.get_name(),
                    "data": list(self.__datasets[index]),
                    "event": self.__events[index],
                    "steps": algo.get_steps(),
                    "elapsed": self.__elapsed[index],
                    "finished": index in self.__finished,
                }
            )
        return snapshot

    def is_finished(self) -> bool:
        """Kembalikan True bila semua racer sudah menghasilkan event done."""
        return bool(self.__generators) and len(self.__finished) == len(self.__racers)

    def get_winner(self) -> Algorithm | None:
        """Kembalikan racer pertama yang selesai, atau None."""
        return self.__winner

    def get_racers(self) -> list:
        """Kembalikan salinan daftar racer."""
        return list(self.__racers)

    def get_datasets(self) -> list:
        """Kembalikan salinan dataset milik setiap racer."""
        return [list(dataset) for dataset in self.__datasets]
