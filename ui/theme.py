
"""Pengaturan palet warna untuk tema terang dan gelap."""

from abc import ABC, abstractmethod


class Theme(ABC):
    """Kelas dasar abstrak untuk semua tema aplikasi."""

    @abstractmethod
    def _palette(self) -> dict[str, str]:
        """Mengembalikan kumpulan warna berdasarkan peran."""
        raise NotImplementedError

    @abstractmethod
    def get_name(self) -> str:
        """Mengembalikan nama tema."""
        raise NotImplementedError

    def get_color(self, role: str) -> str:
        """Mengambil warna berdasarkan nama perannya."""
        palette = self._palette()

        if role not in palette:
            raise KeyError(
                f"Warna dengan peran '{role}' tidak ditemukan "
                f"pada tema {self.get_name()}."
            )

        return palette[role]


class LightTheme(Theme):
    """Palet warna untuk mode terang."""

    def _palette(self) -> dict[str, str]:
        return {
            "window_bg": "#EEF2F7",
            "panel_bg": "#FFFFFF",
            "canvas_bg": "#FFFFFF",
            "canvas_border": "#CBD5E1",
            "text": "#10234A",
            "muted_text": "#475569",
            "grid_empty": "#FFFFFF",
            "grid_outline": "#CBD5E1",
            "grid_wall": "#37474F",
            "bar_default": "#4F8EF7",
            "race_title": "#1E293B",
            "race_info": "#475569",
            "race_winner": "#B45309",
            "error_text": "#B91C1C",
            "code_bg": "#F8FAFC",
            "code_fg": "#1E293B",
            "code_highlight": "#FEF3C7",
        }

    def get_name(self) -> str:
        return "Light"


class DarkTheme(Theme):
    """Palet warna untuk mode gelap."""

    def _palette(self) -> dict[str, str]:
        return {
            "window_bg": "#111827",
            "panel_bg": "#1F2937",
            "canvas_bg": "#0F172A",
            "canvas_border": "#475569",
            "text": "#F8FAFC",
            "muted_text": "#CBD5E1",
            "grid_empty": "#1E293B",
            "grid_outline": "#475569",
            "grid_wall": "#64748B",
            "bar_default": "#60A5FA",
            "race_title": "#F8FAFC",
            "race_info": "#CBD5E1",
            "race_winner": "#FBBF24",
            "error_text": "#FCA5A5",
            "code_bg": "#111827",
            "code_fg": "#E5E7EB",
            "code_highlight": "#854D0E",
        }

    def get_name(self) -> str:
        return "Dark"
