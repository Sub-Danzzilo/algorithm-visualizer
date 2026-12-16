
# =====================================================================
# ui/visualizer.py — Visualizer (menggambar di Canvas + mengatur animasi)
# =====================================================================
"""Penggambar dan pengendali animasi berbasis ``root.after`` (tanpa thread)."""

import time
import tkinter as tk
from typing import Callable, Generator, Optional

from models.array_bar import (
    COMPARE_COLOR,
    DEFAULT_COLOR,
    SORTED_COLOR,
    SWAP_COLOR,
    ArrayBar,
)
from models.grid import Grid
from ui.theme import LightTheme, Theme


class Visualizer:
    """Menggambar data ke canvas dan menjalankan generator event."""

    def __init__(self, canvas: tk.Canvas, root: tk.Tk) -> None:
        """Simpan canvas/root dan siapkan seluruh state animasi."""
        self.__canvas = canvas
        self.__root = root
        self.__theme: Theme = LightTheme()
        self.__speed = 40
        self.__generator: Optional[Generator] = None
        self.__after_id: Optional[str] = None
        self.__paused = False
        self.__bars: list = []
        self.__grid: Optional[Grid] = None
        self.__initial_data: list = []
        self.__bar_items: list = []
        self.__sorted_indices = set()
        self.__highlighted: list = []
        self.__slot = 1.0
        self.__bar_width = 1
        self.__layout_height = 1
        self.__plot_height = 1
        self.__max_value = 1
        self.__grid_items: list = []
        self.__grid_geometry: Optional[tuple] = None
        self.__elapsed = 0.0
        self.__no_path_visible = False
        self.__on_step: Optional[Callable[[], None]] = None
        self.__on_event: Optional[Callable[[tuple], None]] = None
        self.__on_finish: Optional[Callable[[float | dict], None]] = None
        self.__race = None
        self.__race_panels: list = []
        self.__handlers = {
            "compare": self.__handle_compare,
            "swap": self.__handle_swap,
            "overwrite": self.__handle_overwrite,
            "sorted": self.__handle_sorted,
            "done": self.__handle_done,
            "frontier": self.__handle_frontier,
            "visit": self.__handle_visit,
            "path": self.__handle_path,
            "no_path": self.__handle_no_path,
        }

    # ------------------------------------------------------------------
    # Pengaturan tema
    # ------------------------------------------------------------------
    def set_theme(self, theme: Theme) -> None:
        """Ganti tema aktif dan gambar ulang tampilan jika tidak beranimasi."""
        self.__theme = theme

        if self.__generator is None and self.__race is None:
            self.redraw()

    def get_theme(self) -> Theme:
        """Kembalikan tema yang sedang digunakan."""
        return self.__theme

    # ------------------------------------------------------------------
    # Utilitas canvas
    # ------------------------------------------------------------------
    def __canvas_width(self) -> int:
        """Lebar canvas aktual dengan fallback ukuran yang dikonfigurasi."""
        width = self.__canvas.winfo_width()
        if width <= 1:
            try:
                width = int(self.__canvas.cget("width"))
            except (TypeError, ValueError):
                width = 800
        return max(width, 1)

    def __canvas_height(self) -> int:
        """Tinggi canvas aktual dengan fallback ukuran yang dikonfigurasi."""
        height = self.__canvas.winfo_height()
        if height <= 1:
            try:
                height = int(self.__canvas.cget("height"))
            except (TypeError, ValueError):
                height = 400
        return max(height, 1)

    def __cancel_after(self) -> None:
        """Batalkan callback ``after`` yang masih terjadwal, bila ada."""
        if self.__after_id is not None:
            try:
                self.__root.after_cancel(self.__after_id)
            except tk.TclError:
                pass
            self.__after_id = None

    def __stop_animation(self) -> None:
        """Hentikan animasi berjalan dan kosongkan state sementaranya."""
        self.__cancel_after()
        self.__generator = None
        self.__race = None
        self.__paused = False
        self.__elapsed = 0.0
        self.__race_panels = []
        self.__no_path_visible = False

    # ------------------------------------------------------------------
    # Menggambar batang sorting
    # ------------------------------------------------------------------
    def draw_bars(self, data: list) -> None:
        """Buat ulang seluruh batang dari data dan gambar ke canvas."""
        self.__stop_animation()
        self.__grid = None
        self.__grid_items = []
        self.__grid_geometry = None
        self.__race_panels = []
        self.__initial_data = list(data)
        self.__bars = [
            ArrayBar(value, self.__theme.get_color("bar_default"))
            for value in data
        ]
        self.__bar_items = []
        self.__sorted_indices = set()
        self.__highlighted = []
        self.__layout_bars()

    def __layout_bars(self) -> None:
        """Hitung geometri dan gambar ulang batang tanpa mengubah nilainya."""
        self.__canvas.delete("all")
        self.__canvas.configure(
            background=self.__theme.get_color("canvas_bg"),
        )

        if not self.__bars:
            return

        width = self.__canvas_width()
        self.__slot = width / len(self.__bars)
        self.__bar_width = max(1, int(self.__slot * 0.78))
        self.__layout_height = self.__canvas_height()
        self.__plot_height = max(1, self.__layout_height - 20)
        self.__max_value = max(
            (bar.get_value() for bar in self.__bars),
            default=0,
        )

        if self.__max_value <= 0:
            self.__max_value = 1

        self.__bar_items = []

        for index, bar in enumerate(self.__bars):
            item = bar.draw(
                self.__canvas,
                self.__bar_x(index),
                self.__bar_pixel_height(index),
                self.__bar_width,
            )
            self.__bar_items.append(item)
            self.__update_bar(index)

    def __bar_pixel_height(self, index: int) -> int:
        """Hitung tinggi piksel batang pada indeks tertentu."""
        value = max(0, self.__bars[index].get_value())
        return max(1, int(value / self.__max_value * self.__plot_height))

    def __bar_x(self, index: int) -> float:
        """Kembalikan koordinat kiri batang pada slot tertentu."""
        return self.__slot * index + (self.__slot - self.__bar_width) / 2

    def __bar_box(self, index: int) -> tuple:
        """Kembalikan koordinat kotak batang ``(x0, y0, x1, y1)``."""
        bar_height = self.__bar_pixel_height(index)
        x0 = self.__bar_x(index)
        return (
            x0,
            self.__layout_height - bar_height,
            x0 + self.__bar_width,
            self.__layout_height,
        )

    def __update_bar(self, index: int) -> None:
        """Perbarui koordinat dan warna satu item batang tanpa membuat ulang."""
        if not 0 <= index < len(self.__bar_items):
            return

        self.__canvas.coords(
            self.__bar_items[index],
            *self.__bar_box(index),
        )
        self.__canvas.itemconfig(
            self.__bar_items[index],
            fill=self.__bars[index].get_color(),
        )

    def __clear_highlights(self) -> None:
        """Kembalikan warna batang yang sedang disorot ke warna dasarnya."""
        for index in self.__highlighted:
            if 0 <= index < len(self.__bars):
                color = (
                    SORTED_COLOR
                    if index in self.__sorted_indices
                    else self.__theme.get_color("bar_default")
                )
                self.__bars[index].set_color(color)
                self.__update_bar(index)

        self.__highlighted = []

    # ------------------------------------------------------------------
    # Menggambar grid pathfinding
    # ------------------------------------------------------------------
    def draw_grid(self, grid: Grid) -> None:
        """Ganti grid aktif lalu gambar seluruh selnya."""
        self.__stop_animation()
        self.__bars = []
        self.__bar_items = []
        self.__race_panels = []
        self.__grid = grid
        self.__render_grid()

    def __get_grid_color(self, state: str) -> str:
        """Ambil warna grid berdasarkan state sel dan tema aktif."""
        colors = {
            "empty": "grid_empty",
            "wall": "grid_wall",
            "start": None,
            "end": None,
            "frontier": None,
            "visited": None,
            "path": None,
        }

        semantic_colors = {
            "start": "#2ECC71",
            "end": "#E74C3C",
            "frontier": "#AED6F1",
            "visited": "#4F8EF7",
            "path": "#F2C037",
        }

        role = colors.get(state)

        if role is not None:
            return self.__theme.get_color(role)

        return semantic_colors.get(
            state,
            self.__theme.get_color("grid_empty"),
        )

    def __render_grid(self) -> None:
        """Gambar ulang grid tersimpan berdasarkan state sel saat ini."""
        if self.__grid is None:
            return

        self.__canvas.delete("all")
        self.__canvas.configure(
            background=self.__theme.get_color("canvas_bg"),
        )

        width = self.__canvas_width()
        height = self.__canvas_height()
        margin = 16
        rows = self.__grid.get_rows()
        cols = self.__grid.get_cols()

        cell = max(
            4,
            min(
                (width - 2 * margin) // cols,
                (height - 2 * margin) // rows,
            ),
        )

        origin_x = (width - cell * cols) // 2
        origin_y = (height - cell * rows) // 2
        self.__grid_geometry = (cell, origin_x, origin_y)
        self.__grid_items = []

        for row in range(rows):
            row_items = []

            for col in range(cols):
                grid_cell = self.__grid.get_cell(row, col)
                x0 = origin_x + col * cell
                y0 = origin_y + row * cell

                item = self.__canvas.create_rectangle(
                    x0,
                    y0,
                    x0 + cell,
                    y0 + cell,
                    fill=self.__get_grid_color(grid_cell.get_state()),
                    outline=self.__theme.get_color("grid_outline"),
                )

                row_items.append(item)

            self.__grid_items.append(row_items)

        if self.__no_path_visible:
            self.__draw_no_path_notice()

    def refresh_grid(self) -> None:
        """Gambar ulang grid setelah tembok/start/end diubah pengguna."""
        if self.__grid is not None:
            self.draw_grid(self.__grid)

    def refresh_cell(self, row: int, col: int) -> None:
        """Perbarui tampilan satu sel tanpa menggambar ulang seluruh canvas."""
        if self.__grid is None:
            return

        if not self.__grid.in_bounds(row, col):
            return

        if row >= len(self.__grid_items):
            return

        if col >= len(self.__grid_items[row]):
            return

        cell = self.__grid.get_cell(row, col)
        state = cell.get_state()
        item = self.__grid_items[row][col]

        self.__canvas.itemconfig(
            item,
            fill=self.__get_grid_color(state),
            outline=self.__theme.get_color("grid_outline"),
        )

    def redraw(self) -> None:
        """Gambar ulang tampilan aktif saat ukuran canvas berubah."""
        if self.__bars:
            self.__layout_bars()
        elif self.__grid is not None:
            self.__render_grid()
        else:
            self.__canvas.configure(
                background=self.__theme.get_color("canvas_bg"),
            )

    def cell_from_point(self, x: float, y: float) -> Optional[tuple]:
        """Terjemahkan koordinat piksel canvas menjadi ``(row, col)`` grid."""
        if self.__grid is None or self.__grid_geometry is None:
            return None

        cell, origin_x, origin_y = self.__grid_geometry
        col = int((x - origin_x) // cell)
        row = int((y - origin_y) // cell)

        if self.__grid.in_bounds(row, col):
            return row, col

        return None

    def __paint_cell(self, position: tuple, state: str) -> None:
        """Ubah state satu sel dan warnanya di canvas."""
        if self.__grid is None:
            return

        row, col = position

        if not self.__grid.in_bounds(row, col):
            return

        cell = self.__grid.get_cell(row, col)
        cell.set_state(state)

        self.__canvas.itemconfig(
            self.__grid_items[row][col],
            fill=self.__get_grid_color(state),
            outline=self.__theme.get_color("grid_outline"),
        )

    def __restore_endpoints(self) -> None:
        """Kembalikan warna sel Start dan End setelah pencarian selesai."""
        if self.__grid is None:
            return

        endpoints = (
            (self.__grid.get_start(), "start"),
            (self.__grid.get_end(), "end"),
        )

        for cell, state in endpoints:
            if cell is None:
                continue

            cell.set_state(state)

            self.__canvas.itemconfig(
                self.__grid_items[cell.get_row()][cell.get_col()],
                fill=self.__get_grid_color(state),
                outline=self.__theme.get_color("grid_outline"),
            )

    # ------------------------------------------------------------------
    # Handler event sorting
    # ------------------------------------------------------------------
    def __handle_compare(self, event: tuple) -> None:
        """Warnai dua batang yang sedang dibandingkan dengan kuning."""
        if not self.__bars:
            return

        self.__clear_highlights()

        for index in (event[1], event[2]):
            if 0 <= index < len(self.__bars):
                self.__bars[index].set_color(COMPARE_COLOR)
                self.__update_bar(index)
                self.__highlighted.append(index)

    def __handle_swap(self, event: tuple) -> None:
        """Tukar posisi dua batang dan warnai merah sesaat."""
        if not self.__bars:
            return

        first, second = event[1], event[2]

        if not (
            0 <= first < len(self.__bars)
            and 0 <= second < len(self.__bars)
        ):
            return

        self.__clear_highlights()
        self.__bars[first], self.__bars[second] = (
            self.__bars[second],
            self.__bars[first],
        )

        for index in (first, second):
            self.__bars[index].set_color(SWAP_COLOR)
            self.__update_bar(index)
            self.__highlighted.append(index)

    def __handle_overwrite(self, event: tuple) -> None:
        """Timpa nilai satu batang (Merge Sort) dan warnai merah."""
        if not self.__bars:
            return

        index, value = event[1], event[2]

        if not 0 <= index < len(self.__bars):
            return

        self.__clear_highlights()
        self.__bars[index].set_value(value)
        self.__bars[index].set_color(SWAP_COLOR)
        self.__update_bar(index)
        self.__highlighted.append(index)

    def __handle_sorted(self, event: tuple) -> None:
        """Tandai satu batang sebagai sudah berada di posisi final."""
        if not self.__bars:
            return

        index = event[1]

        if not 0 <= index < len(self.__bars):
            return

        self.__clear_highlights()
        self.__sorted_indices.add(index)
        self.__bars[index].set_color(SORTED_COLOR)
        self.__update_bar(index)

    def __handle_done(self, event: tuple) -> None:
        """Warnai seluruh batang hijau atau pulihkan penanda grid."""
        if self.__bars:
            for index in range(len(self.__bars)):
                self.__sorted_indices.add(index)
                self.__bars[index].set_color(SORTED_COLOR)
                self.__update_bar(index)

            self.__highlighted = []
        else:
            self.__restore_endpoints()

    # ------------------------------------------------------------------
    # Handler event pathfinding
    # ------------------------------------------------------------------
    def __handle_frontier(self, event: tuple) -> None:
        """Warnai sel yang baru masuk antrian/stack/heap."""
        self.__paint_cell(event[1], "frontier")

    def __handle_visit(self, event: tuple) -> None:
        """Warnai sel yang sedang diproses."""
        self.__paint_cell(event[1], "visited")

    def __handle_path(self, event: tuple) -> None:
        """Warnai sel jalur akhir, kecuali penanda Start dan End."""
        if self.__grid is None:
            return

        position = event[1]
        start = self.__grid.get_start()
        end = self.__grid.get_end()

        if start is not None and (
            start.get_row(),
            start.get_col(),
        ) == position:
            return

        if end is not None and (
            end.get_row(),
            end.get_col(),
        ) == position:
            return

        self.__paint_cell(position, "path")

    def __handle_no_path(self, event: tuple) -> None:
        """Tampilkan keterangan bahwa tujuan tidak dapat dijangkau."""
        if self.__grid is None:
            return

        self.__no_path_visible = True
        self.__draw_no_path_notice()

    def __draw_no_path_notice(self) -> None:
        """Gambar teks pemberitahuan no_path di atas grid."""
        self.__canvas.create_text(
            self.__canvas_width() // 2,
            24,
            text="Tidak ada jalur ke tujuan",
            fill=self.__theme.get_color("error_text"),
            font=("Segoe UI", 13, "bold"),
        )

    # ------------------------------------------------------------------
    # Animasi
    # ------------------------------------------------------------------
    def load_generator(self, generator: Generator) -> None:
        """Simpan generator baru lalu mulai animasi dari event pertama."""
        self.__cancel_after()
        self.__generator = generator
        self.__race = None
        self.__paused = False
        self.__elapsed = 0.0
        self.__sorted_indices = set()
        self.animate_step()

    def animate_step(self) -> None:
        """Ambil satu event, gambar, lalu jadwalkan langkah berikutnya."""
        if self.__paused or self.__generator is None:
            return

        started = time.perf_counter()

        try:
            event = next(self.__generator)
        except StopIteration:
            self.__finish(self.__elapsed)
            return

        self.__elapsed += time.perf_counter() - started
        self.__dispatch(event)

        if self.__on_event is not None:
            self.__on_event(event)

        if self.__on_step is not None:
            self.__on_step()

        if event[0] == "done":
            # Kontrak menyebut done selalu event terakhir; selesaikan langsung.
            self.__finish(self.__elapsed)
            return

        self.__after_id = self.__root.after(
            self.__speed,
            self.animate_step,
        )

    def __dispatch(self, event: tuple) -> None:
        """Teruskan event ke handler yang sesuai lewat dictionary."""
        if not event:
            return

        handler = self.__handlers.get(event[0])

        if handler is not None:
            handler(event)

    def __finish(self, payload: float | dict) -> None:
        """Akhiri animasi dan panggil callback penyelesaian."""
        self.__generator = None
        self.__after_id = None

        if self.__on_finish is not None:
            self.__on_finish(payload)

    def set_speed(self, value: int) -> None:
        """Ubah jeda animasi dalam milidetik (dibatasi 1-1000 ms)."""
        try:
            delay = int(value)
        except (TypeError, ValueError):
            return

        self.__speed = max(1, min(1000, delay))

    def pause(self) -> None:
        """Hentikan penjadwalan animasi tanpa membuang generator."""
        if self.__generator is None and self.__race is None:
            return

        self.__paused = True
        self.__cancel_after()

    def resume(self) -> None:
        """Lanjutkan animasi yang sebelumnya dijeda."""
        if not self.__paused:
            return

        self.__paused = False

        if self.__generator is not None:
            self.__after_id = self.__root.after(
                self.__speed,
                self.animate_step,
            )
        elif self.__race is not None:
            self.__after_id = self.__root.after(
                self.__speed,
                self.__animate_race_step,
            )

    def is_paused(self) -> bool:
        """Kembalikan True bila animasi sedang dijeda."""
        return self.__paused

    def reset(self) -> None:
        """Batalkan animasi, buang generator, dan gambar ulang kondisi awal."""
        self.__stop_animation()
        self.__sorted_indices = set()
        self.__highlighted = []

        if self.__grid is not None:
            self.__grid.clear_search()
            self.draw_grid(self.__grid)
        elif self.__initial_data:
            self.draw_bars(self.__initial_data)
        else:
            self.__canvas.delete("all")
            self.__canvas.configure(
                background=self.__theme.get_color("canvas_bg"),
            )
            self.__bars = []
            self.__bar_items = []

    def get_elapsed(self) -> float:
        """Kembalikan total waktu eksekusi generator (bukan waktu dinding)."""
        return self.__elapsed

    def set_on_step(self, callback: Optional[Callable[[], None]]) -> None:
        """Daftarkan callback yang dipanggil setiap satu event selesai digambar."""
        self.__on_step = callback

    def set_on_event(self, callback: Optional[Callable[[tuple], None]]) -> None:
        """Daftarkan callback yang menerima event setelah digambar."""
        self.__on_event = callback

    def set_on_finish(self, callback: Optional[Callable[[float | dict], None]]) -> None:
        """Daftarkan callback akhir animasi; menerima elapsed atau snapshot race."""
        self.__on_finish = callback

    # ------------------------------------------------------------------
    # Mode Race
    # ------------------------------------------------------------------
    def draw_race(self, controller) -> None:
        """Gambar satu panel batang berdampingan untuk setiap racer."""
        self.__stop_animation()
        self.__bars = []
        self.__bar_items = []
        self.__grid = None
        self.__grid_items = []
        self.__grid_geometry = None
        self.__race_panels = []
        self.__canvas.delete("all")
        self.__canvas.configure(
            background=self.__theme.get_color("canvas_bg"),
        )

        racers = controller.get_racers()
        datasets = controller.get_datasets()

        if not racers or not datasets:
            return

        width = self.__canvas_width()
        height = self.__canvas_height()
        panel_width = width / len(racers)
        top = 40
        bottom = height - 48

        for index, (algo, dataset) in enumerate(zip(racers, datasets)):
            panel_x = index * panel_width

            if index > 0:
                self.__canvas.create_line(
                    panel_x,
                    8,
                    panel_x,
                    height - 8,
                    fill=self.__theme.get_color("canvas_border"),
                )

            label = self.__canvas.create_text(
                panel_x + panel_width / 2,
                18,
                text=algo.get_name(),
                font=("Segoe UI", 10, "bold"),
                fill=self.__theme.get_color("race_title"),
            )

            count = max(len(dataset), 1)
            slot = (panel_width - 24) / count
            bar_width = max(1, int(slot * 0.75))
            max_value = max(dataset, default=0) or 1
            rects = []
            positions = []

            for bar_index, value in enumerate(dataset):
                x = (
                    panel_x
                    + 12
                    + bar_index * slot
                    + (slot - bar_width) / 2
                )
                bar_height = max(
                    1,
                    int(value / max_value * (bottom - top)),
                )

                rect = self.__canvas.create_rectangle(
                    x,
                    bottom - bar_height,
                    x + bar_width,
                    bottom,
                    fill=self.__theme.get_color("bar_default"),
                    outline="",
                )

                rects.append(rect)
                positions.append(x)

            info = self.__canvas.create_text(
                panel_x + panel_width / 2,
                height - 22,
                text="0 langkah | 0.000 s",
                font=("Segoe UI", 9),
                fill=self.__theme.get_color("race_info"),
            )

            self.__race_panels.append(
                {
                    "rects": rects,
                    "positions": positions,
                    "bar_width": bar_width,
                    "top": top,
                    "bottom": bottom,
                    "max_value": max_value,
                    "label": label,
                    "info": info,
                    "name": algo.get_name(),
                }
            )

    def start_race(self, controller) -> None:
        """Gambar balapan lalu mulai memajukan controller per tick."""
        self.draw_race(controller)
        self.__race = controller
        self.__paused = False
        self.__after_id = self.__root.after(
            self.__speed,
            self.__animate_race_step,
        )

    def __animate_race_step(self) -> None:
        """Minta satu snapshot langkah dari RaceController lalu gambar."""
        if self.__paused or self.__race is None:
            return

        snapshot = self.__race.step()
        self.__update_race(snapshot)

        if self.__on_step is not None:
            self.__on_step()

        if self.__race.is_finished():
            self.__race = None
            self.__after_id = None

            if self.__on_finish is not None:
                self.__on_finish(snapshot)

            return

        self.__after_id = self.__root.after(
            self.__speed,
            self.__animate_race_step,
        )

    def __update_race(self, snapshot: dict) -> None:
        """Perbarui batang dan keterangan setiap panel dari snapshot controller."""
        entries = snapshot.get("racers", [])
        winner = snapshot.get("winner")

        for panel, entry in zip(self.__race_panels, entries):
            data = entry["data"]
            colors = self.__race_event_colors(data, entry["event"])

            for index, rect in enumerate(panel["rects"]):
                if index >= len(data):
                    break

                value = data[index]
                bar_height = max(
                    1,
                    int(
                        value
                        / panel["max_value"]
                        * (panel["bottom"] - panel["top"])
                    ),
                )
                x = panel["positions"][index]

                self.__canvas.coords(
                    rect,
                    x,
                    panel["bottom"] - bar_height,
                    x + panel["bar_width"],
                    panel["bottom"],
                )
                self.__canvas.itemconfig(rect, fill=colors[index])

            text = f"{entry['steps']} langkah | {entry['elapsed']:.3f} s"
            is_winner = winner is not None and winner is entry["algorithm"]

            if is_winner:
                text += " | PEMENANG"
                self.__canvas.itemconfig(
                    panel["label"],
                    text=f"{panel['name']} (Pemenang)",
                )

            self.__canvas.itemconfig(
                panel["info"],
                text=text,
                fill=(
                    self.__theme.get_color("race_winner")
                    if is_winner
                    else self.__theme.get_color("race_info")
                ),
            )

    def __race_event_colors(self, data: list, event) -> list:
        """Tentukan warna batang panel race dari event terakhir racer."""
        colors = [
            self.__theme.get_color("bar_default")
        ] * len(data)

        if not event:
            return colors

        kind = event[0]

        if kind in ("compare", "swap") and len(event) >= 3:
            color = COMPARE_COLOR if kind == "compare" else SWAP_COLOR

            for index in (event[1], event[2]):
                if 0 <= index < len(colors):
                    colors[index] = color

        elif kind == "overwrite" and len(event) >= 2:
            if 0 <= event[1] < len(colors):
                colors[event[1]] = SWAP_COLOR

        elif kind == "sorted" and len(event) >= 2:
            if 0 <= event[1] < len(colors):
                colors[event[1]] = SORTED_COLOR

        elif kind == "done":
            colors = [SORTED_COLOR] * len(data)

        return colors
