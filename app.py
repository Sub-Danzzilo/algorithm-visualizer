
"""Jendela utama aplikasi dan penghubung UI, algoritma, serta layanan."""

import random
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from algorithms import PATHFINDING_ALGORITHMS, SORTING_ALGORITHMS
from algorithms.base import Algorithm, SortingAlgorithm
from models.grid import Grid
from services import RaceController, StatsManager, StatsManagerError
from ui import Visualizer
from ui.code_panel import CodePanel
from ui.theme import DarkTheme, LightTheme, Theme


MIN_DATA_SIZE = 10
MAX_DATA_SIZE = 80
DEFAULT_DATA_SIZE = 30


class App:
    """Menyusun toolbar, canvas, serta mengatur alur animasi dan statistik."""

    def __init__(self) -> None:
        """Siapkan jendela utama dan seluruh state aplikasi."""
        self.__root = tk.Tk()

        # State tema aplikasi. Tema awal adalah Light.
        self.__theme: Theme = LightTheme()
        self.__style = ttk.Style(self.__root)
        self.__style.theme_use("clam")

        self.__stats = StatsManager()
        self.__mode = "Sorting"
        self.__data_size = DEFAULT_DATA_SIZE
        self.__data: list[int] = []
        self.__grid = self.__prepare_grid()
        self.__race: RaceController | None = None
        self.__running = False
        self.__placing: str | None = None

        # State untuk mengatur interaksi drag tembok.
        self.__last_cell: tuple[int, int] | None = None
        self.__drag_changed = False

        self.__canvas = tk.Canvas(
            self.__root,
            bg=self.__theme.get_color("canvas_bg"),
            width=1000,
            height=440,
            highlightthickness=1,
            highlightbackground=self.__theme.get_color("canvas_border"),
        )

        self.__visualizer = Visualizer(self.__canvas, self.__root)
        self.__visualizer.set_theme(self.__theme)

        self.__current_algo: Algorithm = SORTING_ALGORITHMS["Bubble Sort"]()

    def run_app(self) -> None:
        """Bangun antarmuka, siapkan data awal, lalu jalankan mainloop."""
        self.__build_ui()
        self.__prepare_data()
        self.__refresh_algorithm_choices()
        self.__apply_theme()
        self.__root.update_idletasks()
        self.__refresh_view()
        self.__update_stats_label()
        self.__update_buttons()
        self.__update_hint()
        self.__root.mainloop()

    # ------------------------------------------------------------------
    # Penyusunan antarmuka
    # ------------------------------------------------------------------
    def __build_ui(self) -> None:
        """Susun toolbar, canvas besar, dan label statistik."""
        window_bg = self.__theme.get_color("window_bg")

        self.__root.title("Algorithm Visualizer")
        self.__root.geometry("1040x680")
        self.__root.minsize(920, 620)
        self.__root.configure(bg=window_bg)

        toolbar = tk.Frame(self.__root, bg=window_bg)
        toolbar.pack(fill=tk.X, padx=10, pady=(10, 4))

        tk.Label(
            toolbar,
            text="Mode",
            bg=window_bg,
        ).pack(side=tk.LEFT)

        self.__mode_var = tk.StringVar(value="Sorting")
        self.__mode_combo = ttk.Combobox(
            toolbar,
            textvariable=self.__mode_var,
            state="readonly",
            width=12,
            values=["Sorting", "Pathfinding"],
        )
        self.__mode_combo.pack(side=tk.LEFT, padx=(4, 12))
        self.__mode_combo.bind(
            "<<ComboboxSelected>>",
            self.__on_mode_change,
        )

        tk.Label(
            toolbar,
            text="Algoritma",
            bg=window_bg,
        ).pack(side=tk.LEFT)

        self.__algo_var = tk.StringVar()
        self.__algo_combo = ttk.Combobox(
            toolbar,
            textvariable=self.__algo_var,
            state="readonly",
            width=17,
        )
        self.__algo_combo.pack(side=tk.LEFT, padx=(4, 12))
        self.__algo_combo.bind(
            "<<ComboboxSelected>>",
            self.__on_select_algorithm,
        )

        self.__btn_start = ttk.Button(
            toolbar,
            text="Start",
            command=self.__on_start,
        )
        self.__btn_start.pack(side=tk.LEFT, padx=2)

        self.__btn_pause = ttk.Button(
            toolbar,
            text="Pause",
            command=self.__on_pause,
        )
        self.__btn_pause.pack(side=tk.LEFT, padx=2)

        self.__btn_reset = ttk.Button(
            toolbar,
            text="Reset",
            command=self.__on_reset,
        )
        self.__btn_reset.pack(side=tk.LEFT, padx=2)

        self.__btn_shuffle = ttk.Button(
            toolbar,
            text="Shuffle",
            command=self.__on_shuffle,
        )
        self.__btn_shuffle.pack(side=tk.LEFT, padx=2)

        self.__btn_race = ttk.Button(
            toolbar,
            text="Race",
            command=self.__on_race,
        )
        self.__btn_race.pack(side=tk.LEFT, padx=2)

        self.__btn_export = ttk.Button(
            toolbar,
            text="Export CSV",
            command=self.__on_export,
        )
        self.__btn_export.pack(side=tk.LEFT, padx=2)

        # Tombol untuk mengganti tema aplikasi.
        self.__btn_toggle_theme = ttk.Button(
            toolbar,
            text="Mode Gelap",
            command=self.__on_toggle_theme,
        )
        self.__btn_toggle_theme.pack(side=tk.LEFT, padx=2)

        second_row = tk.Frame(self.__root, bg=window_bg)
        second_row.pack(fill=tk.X, padx=10, pady=(0, 4))

        tk.Label(
            second_row,
            text="Kecepatan",
            bg=window_bg,
        ).pack(side=tk.LEFT)

        self.__speed_scale = tk.Scale(
            second_row,
            from_=200,
            to=1,
            orient=tk.HORIZONTAL,
            length=170,
            showvalue=False,
            bg=window_bg,
            highlightthickness=0,
            command=self.__on_speed_change,
        )
        self.__speed_scale.set(40)
        self.__speed_scale.pack(side=tk.LEFT, padx=(4, 12))

        # Kontrol untuk fitur F3 - Tembok Acak.
        self.__btn_random_walls = ttk.Button(
            second_row,
            text="Tembok Acak",
            command=self.__on_random_walls,
        )
        self.__btn_random_walls.pack(side=tk.LEFT, padx=2)

        self.__density_var = tk.StringVar(value="25%")

        tk.Label(
            second_row,
            text="Kepadatan",
            bg=window_bg,
        ).pack(side=tk.LEFT, padx=(8, 2))

        self.__density_scale = tk.Scale(
            second_row,
            from_=10,
            to=40,
            orient=tk.HORIZONTAL,
            length=110,
            showvalue=False,
            bg=window_bg,
            highlightthickness=0,
            command=self.__on_density_change,
        )
        self.__density_scale.set(25)
        self.__density_scale.pack(side=tk.LEFT, padx=(2, 4))

        self.__density_label = tk.Label(
            second_row,
            textvariable=self.__density_var,
            bg=window_bg,
            width=4,
        )
        self.__density_label.pack(side=tk.LEFT, padx=(0, 8))

        self.__btn_set_start = ttk.Button(
            second_row,
            text="Set Start",
            command=self.__on_set_start,
        )
        self.__btn_set_start.pack(side=tk.LEFT, padx=2)

        self.__btn_set_end = ttk.Button(
            second_row,
            text="Set End",
            command=self.__on_set_end,
        )
        self.__btn_set_end.pack(side=tk.LEFT, padx=2)

        self.__hint_label = tk.Label(
            second_row,
            text="",
            bg=window_bg,
            fg=self.__theme.get_color("muted_text"),
            anchor="e",
        )
        self.__hint_label.pack(side=tk.RIGHT)

        # Kontrol F4 - Slider Jumlah Data.
        data_row = tk.Frame(self.__root, bg=window_bg)
        data_row.pack(fill=tk.X, padx=10, pady=(0, 4))

        tk.Label(
            data_row,
            text="Jumlah Data",
            bg=window_bg,
        ).pack(side=tk.LEFT)

        self.__data_size_scale = tk.Scale(
            data_row,
            from_=MIN_DATA_SIZE,
            to=MAX_DATA_SIZE,
            resolution=1,
            orient=tk.HORIZONTAL,
            length=220,
            showvalue=False,
            bg=window_bg,
            highlightthickness=0,
            command=self.__on_data_size_change,
        )
        self.__data_size_scale.set(self.__data_size)
        self.__data_size_scale.pack(side=tk.LEFT, padx=(4, 8))

        self.__data_size_var = tk.StringVar(
            value=str(self.__data_size),
        )

        self.__data_size_label = tk.Label(
            data_row,
            textvariable=self.__data_size_var,
            bg=window_bg,
            fg=self.__theme.get_color("text"),
            width=4,
        )
        self.__data_size_label.pack(side=tk.LEFT)

        self.__algorithm_info_label = tk.Label(
            self.__root,
            bg=window_bg,
            fg=self.__theme.get_color("muted_text"),
            anchor="w",
            justify=tk.LEFT,
            wraplength=880,
        )
        self.__algorithm_info_label.pack(
            fill=tk.X,
            padx=10,
            pady=(0, 4),
        )

        self.__canvas.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=4,
        )

        # Event klik kiri dan kanan untuk menggambar atau menghapus tembok.
        self.__canvas.bind(
            "<Button-1>",
            lambda event: self.__on_canvas_click(event, True),
        )
        self.__canvas.bind(
            "<Button-3>",
            lambda event: self.__on_canvas_click(event, False),
        )

        # Event gerakan mouse ketika tombol kiri atau kanan ditahan.
        self.__canvas.bind(
            "<B1-Motion>",
            lambda event: self.__on_canvas_drag(event, True),
        )
        self.__canvas.bind(
            "<B3-Motion>",
            lambda event: self.__on_canvas_drag(event, False),
        )

        # Event ketika tombol mouse dilepaskan.
        self.__canvas.bind(
            "<ButtonRelease-1>",
            self.__on_canvas_release,
        )
        self.__canvas.bind(
            "<ButtonRelease-3>",
            self.__on_canvas_release,
        )

        self.__visualizer.set_speed(40)
        self.__visualizer.set_on_step(self.__on_step)
        self.__visualizer.set_on_event(self.__on_event)
        self.__visualizer.set_on_finish(self.__on_finish)

        self.__canvas.bind(
            "<Configure>",
            self.__on_canvas_configure,
        )

        self.__code_panel = CodePanel(
            self.__root,
            self.__theme,
        )
        self.__code_panel.pack(
            fill=tk.X,
            padx=10,
            pady=(0, 4),
        )

        status_frame = tk.Frame(self.__root, bg=window_bg)
        status_frame.pack(
            fill=tk.X,
            padx=10,
            pady=(0, 10),
        )

        self.__stats_label = tk.Label(
            status_frame,
            text="",
            bg=window_bg,
            fg=self.__theme.get_color("text"),
            anchor="w",
            font=("Consolas", 10),
        )
        self.__stats_label.pack(side=tk.LEFT)

    # ------------------------------------------------------------------
    # Pengaturan tema
    # ------------------------------------------------------------------
    def __on_toggle_theme(self) -> None:
        """Ganti tema terang dan gelap saat aplikasi tidak berjalan."""
        if self.__running:
            return

        if self.__theme.get_name() == "Light":
            self.__theme = DarkTheme()
        else:
            self.__theme = LightTheme()

        self.__apply_theme()

        self.__visualizer.set_theme(self.__theme)
        self.__code_panel.set_theme(self.__theme)

        # Gambar ulang tampilan dengan tema baru.
        self.__visualizer.redraw()

        self.__btn_toggle_theme.config(
            text=(
                "Mode Terang"
                if self.__theme.get_name() == "Dark"
                else "Mode Gelap"
            )
        )

    def __apply_theme(self, widget: tk.Misc | None = None) -> None:
        """Terapkan warna tema pada jendela dan seluruh widget."""
        theme = self.__theme

        if widget is None:
            widget = self.__root

            self.__root.configure(
                bg=theme.get_color("window_bg"),
            )

            # Pengaturan gaya untuk seluruh widget ttk.
            self.__style.configure(
                "TButton",
                background=theme.get_color("panel_bg"),
                foreground=theme.get_color("text"),
                bordercolor=theme.get_color("canvas_border"),
                lightcolor=theme.get_color("panel_bg"),
                darkcolor=theme.get_color("canvas_border"),
                padding=5,
            )

            self.__style.map(
                "TButton",
                background=[
                    ("disabled", theme.get_color("window_bg")),
                    ("active", theme.get_color("canvas_border")),
                ],
                foreground=[
                    ("disabled", theme.get_color("muted_text")),
                    ("active", theme.get_color("text")),
                ],
            )

            self.__style.configure(
                "TCombobox",
                fieldbackground=theme.get_color("panel_bg"),
                background=theme.get_color("panel_bg"),
                foreground=theme.get_color("text"),
                arrowcolor=theme.get_color("text"),
                bordercolor=theme.get_color("canvas_border"),
                lightcolor=theme.get_color("panel_bg"),
                darkcolor=theme.get_color("canvas_border"),
            )

            self.__style.map(
                "TCombobox",
                fieldbackground=[
                    ("readonly", theme.get_color("panel_bg")),
                    ("disabled", theme.get_color("window_bg")),
                ],
                foreground=[
                    ("readonly", theme.get_color("text")),
                    ("disabled", theme.get_color("muted_text")),
                ],
                selectbackground=[
                    ("readonly", theme.get_color("canvas_border")),
                ],
                selectforeground=[
                    ("readonly", theme.get_color("text")),
                ],
            )

            # Warna daftar dropdown Combobox.
            self.__root.option_add(
                "*TCombobox*Listbox.background",
                theme.get_color("panel_bg"),
            )
            self.__root.option_add(
                "*TCombobox*Listbox.foreground",
                theme.get_color("text"),
            )
            self.__root.option_add(
                "*TCombobox*Listbox.selectBackground",
                theme.get_color("canvas_border"),
            )
            self.__root.option_add(
                "*TCombobox*Listbox.selectForeground",
                theme.get_color("text"),
            )

        # Atur warna widget saat ini.
        try:
            if isinstance(widget, tk.Tk):
                widget.configure(
                    bg=theme.get_color("window_bg"),
                )

            elif isinstance(widget, tk.Toplevel):
                widget.configure(
                    bg=theme.get_color("window_bg"),
                )

            elif isinstance(widget, tk.Canvas):
                widget.configure(
                    bg=theme.get_color("canvas_bg"),
                    highlightbackground=theme.get_color("canvas_border"),
                )

            elif isinstance(widget, tk.Text):
                widget.configure(
                    bg=theme.get_color("code_bg"),
                    fg=theme.get_color("code_fg"),
                    insertbackground=theme.get_color("text"),
                )

            elif isinstance(widget, tk.Frame):
                widget.configure(
                    bg=theme.get_color("window_bg"),
                )

            elif isinstance(widget, tk.Label):
                widget.configure(
                    bg=theme.get_color("window_bg"),
                    fg=theme.get_color("text"),
                )

            elif isinstance(widget, tk.Scale):
                widget.configure(
                    bg=theme.get_color("window_bg"),
                    fg=theme.get_color("text"),
                    troughcolor=theme.get_color("panel_bg"),
                    activebackground=theme.get_color("canvas_border"),
                    highlightbackground=theme.get_color("window_bg"),
                )

            elif isinstance(widget, tk.Scrollbar):
                widget.configure(
                    bg=theme.get_color("panel_bg"),
                    troughcolor=theme.get_color("canvas_bg"),
                    activebackground=theme.get_color("canvas_border"),
                )

        except tk.TclError:
            # Beberapa widget mungkin tidak mendukung opsi warna tertentu.
            pass

        # Terapkan tema secara rekursif pada semua anak widget.
        try:
            children = widget.winfo_children()
        except tk.TclError:
            children = []

        for child in children:
            self.__apply_theme(child)

    # ------------------------------------------------------------------
    # Data awal
    # ------------------------------------------------------------------
    def __prepare_data(self) -> None:
        """Buat data sorting acak sesuai jumlah yang dipilih."""
        self.__data = [
            random.randint(5, 100)
            for _ in range(self.__data_size)
        ]

    def __prepare_grid(self) -> Grid:
        """Buat grid pathfinding baru beserta penanda Start dan End."""
        grid = Grid(15, 30)
        grid.set_start(7, 2)
        grid.set_end(7, 27)
        return grid

    def __algorithm_registry(self) -> dict:
        """Kembalikan dictionary nama -> kelas sesuai mode aktif."""
        if self.__mode == "Sorting":
            return SORTING_ALGORITHMS
        return PATHFINDING_ALGORITHMS

    def __refresh_algorithm_choices(self) -> None:
        """Isi dropdown algoritma sesuai mode dan pilih yang pertama."""
        registry = self.__algorithm_registry()
        names = list(registry)
        self.__algo_combo["values"] = names
        self.__algo_var.set(names[0])
        self.__current_algo = registry[names[0]]()
        self.__update_algorithm_info()
        self.__show_algorithm_code()

    def __update_algorithm_info(self) -> None:
        """Tampilkan deskripsi serta kompleksitas algoritma aktif."""
        complexity = self.__current_algo.get_complexity()
        description = self.__current_algo.get_description()

        self.__algorithm_info_label.config(
            text=(
                f"{description}\n"
                f"Waktu | Terbaik: {complexity['best']} | "
                f"Rata-rata: {complexity['average']} | "
                f"Terburuk: {complexity['worst']} | "
                f"Ruang tambahan: {complexity['space']}"
            )
        )

    def __refresh_view(self) -> None:
        """Gambar ulang tampilan sesuai mode yang aktif."""
        if self.__mode == "Sorting":
            self.__visualizer.draw_bars(self.__data)
        else:
            self.__visualizer.draw_grid(self.__grid)

    # ------------------------------------------------------------------
    # Handler pilihan mode dan algoritma
    # ------------------------------------------------------------------
    def __on_mode_change(self, event=None) -> None:
        """Ganti mode Sorting/Pathfinding dan sesuaikan kontrol UI."""
        if self.__running:
            self.__mode_var.set(self.__mode)
            return

        self.__mode = self.__mode_var.get()
        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False

        self.__grid.clear_search()
        self.__refresh_algorithm_choices()
        self.__refresh_view()
        self.__update_buttons()
        self.__update_stats_label()
        self.__update_hint()

    def __on_select_algorithm(self, event=None) -> None:
        """Ganti algoritma aktif memakai dictionary registrasi (polimorfik)."""
        if self.__running:
            return

        name = self.__algo_var.get()
        registry = self.__algorithm_registry()

        if name not in registry:
            return

        self.__current_algo = registry[name]()
        self.__update_algorithm_info()
        self.__show_algorithm_code()

        if self.__mode == "Sorting":
            self.__visualizer.draw_bars(self.__data)
        else:
            self.__grid.clear_search()
            self.__visualizer.refresh_grid()

        self.__update_stats_label()

    # ------------------------------------------------------------------
    # Handler tombol utama
    # ------------------------------------------------------------------
    def __on_shuffle(self) -> None:
        """Acak data sorting atau bersihkan grid pathfinding."""
        if self.__running:
            return

        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False

        if self.__mode == "Sorting":
            self.__prepare_data()
            self.__visualizer.draw_bars(self.__data)
        else:
            self.__grid = self.__prepare_grid()
            self.__visualizer.draw_grid(self.__grid)

        self.__current_algo.reset_stats()
        self.__race = None
        self.__update_stats_label()
        self.__update_hint()

    def __on_random_walls(self) -> None:
        """Buat tembok acak sesuai kepadatan yang dipilih."""
        if self.__running or self.__mode != "Pathfinding":
            return

        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False

        try:
            density = float(self.__density_scale.get()) / 100
            self.__grid.randomize_walls(density=density)
        except ValueError as error:
            messagebox.showerror(
                "Tembok Acak",
                str(error),
                parent=self.__root,
            )
            return

        self.__current_algo.reset_stats()
        self.__visualizer.refresh_grid()
        self.__update_stats_label()
        self.__update_hint()

    def __on_start(self) -> None:
        """Reset statistik, buat generator algoritma, lalu mulai animasi."""
        if self.__running:
            return

        if self.__mode == "Sorting":
            if len(self.__data) < 2:
                messagebox.showwarning(
                    "Start",
                    "Data terlalu kecil untuk diurutkan.",
                )
                return

            self.__visualizer.draw_bars(self.__data)
            generator = self.__current_algo.run(list(self.__data))

        else:
            if (
                self.__grid.get_start() is None
                or self.__grid.get_end() is None
            ):
                messagebox.showwarning(
                    "Start",
                    "Tempatkan sel Start dan End pada grid terlebih dahulu.",
                )
                return

            self.__grid.clear_search()
            self.__visualizer.draw_grid(self.__grid)
            generator = self.__current_algo.run(self.__grid)

        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False
        self.__running = True

        self.__visualizer.set_speed(int(self.__speed_scale.get()))
        self.__update_buttons()
        self.__update_hint()
        self.__update_stats_label()
        self.__visualizer.load_generator(generator)

    def __on_pause(self) -> None:
        """Jeda atau lanjutkan animasi yang sedang berjalan."""
        if not self.__running:
            return

        if self.__visualizer.is_paused():
            self.__visualizer.resume()
        else:
            self.__visualizer.pause()

        self.__update_buttons()
        self.__update_hint()

    def __on_reset(self) -> None:
        """Batalkan animasi dan kembalikan tampilan ke kondisi awal."""
        self.__visualizer.reset()
        self.__show_algorithm_code()

        self.__running = False
        self.__race = None
        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False

        self.__current_algo.reset_stats()
        self.__update_buttons()
        self.__update_stats_label()
        self.__update_hint()

    # ------------------------------------------------------------------
    # Callback Visualizer dan label statistik
    # ------------------------------------------------------------------
    def __on_canvas_configure(self, event=None) -> None:
        """Gambar ulang tampilan saat canvas berubah ukuran dan sedang tidak animasi."""
        if self.__running:
            return

        self.__visualizer.redraw()

    def __show_algorithm_code(self) -> None:
        """Tampilkan kode untuk algoritma aktif."""
        self.__code_panel.show_code(self.__current_algo.get_code_lines())

    def __on_event(self, event: tuple) -> None:
        """Sorot baris kode untuk event yang baru digambar."""
        self.__code_panel.highlight(self.__current_algo.get_line_for(event))

    def __on_step(self) -> None:
        """Perbarui label statistik setiap satu event selesai digambar."""
        if self.__race is not None and self.__running:
            parts = [
                f"{algo.get_name()}: {algo.get_steps()}"
                for algo in self.__race.get_racers()
            ]
            self.__stats_label.config(
                text="Balapan | " + " | ".join(parts),
            )
            return

        self.__update_stats_label()

    def __on_finish(self, payload: float | dict) -> None:
        """Catat statistik saat animasi tunggal atau balapan selesai."""
        self.__code_panel.highlight(None)

        if isinstance(payload, dict):
            self.__show_algorithm_code()
            entries = payload.get("racers", [])

            for entry in entries:
                self.__stats.record(
                    entry["algorithm"],
                    entry["elapsed"],
                    len(entry["data"]),
                )

            winner = payload.get("winner")
            winner_name = winner.get_name() if winner is not None else "-"

            self.__running = False
            self.__race = None
            self.__update_buttons()
            self.__update_hint()

            self.__stats_label.config(
                text=(
                    f"Balapan selesai. Pemenang: {winner_name} | "
                    f"{len(entries)} racer tercatat di statistik."
                )
            )
            return

        self.__running = False
        self.__race = None

        size = 0
        if self.__mode == "Sorting":
            size = len(self.__data)
        else:
            size = self.__grid.get_rows() * self.__grid.get_cols()

        self.__stats.record(self.__current_algo, payload, size)
        self.__update_buttons()
        self.__update_hint()
        self.__update_stats_label()

    def __update_stats_label(self) -> None:
        """Tampilkan perbandingan, swap, langkah, dan waktu algoritma aktif."""
        swaps = 0

        if isinstance(self.__current_algo, SortingAlgorithm):
            swaps = self.__current_algo.get_swaps()

        self.__stats_label.config(
            text=(
                f"Perbandingan: {self.__current_algo.get_comparisons()} | "
                f"Swap: {swaps} | Langkah: {self.__current_algo.get_steps()} | "
                f"Waktu: {self.__visualizer.get_elapsed():.4f} s"
            )
        )

    def __update_buttons(self) -> None:
        """Aktif/nonaktifkan kontrol sesuai status animasi dan mode."""
        idle = not self.__running
        normal = tk.NORMAL if idle else tk.DISABLED

        self.__btn_start.config(state=normal)
        self.__btn_shuffle.config(state=normal)
        self.__mode_combo.config(
            state="readonly" if idle else "disabled",
        )
        self.__algo_combo.config(
            state="readonly" if idle else "disabled",
        )

        race_state = (
            tk.NORMAL
            if idle and self.__mode == "Sorting"
            else tk.DISABLED
        )
        self.__btn_race.config(state=race_state)

        self.__btn_pause.config(
            state=tk.NORMAL if self.__running else tk.DISABLED,
            text="Resume" if self.__visualizer.is_paused() else "Pause",
        )

        endpoint_state = (
            tk.NORMAL
            if idle and self.__mode == "Pathfinding"
            else tk.DISABLED
        )
        self.__btn_set_start.config(state=endpoint_state)
        self.__btn_set_end.config(state=endpoint_state)

        # Fitur Tembok Acak hanya tersedia saat mode Pathfinding dan tidak animasi.
        random_walls_state = (
            tk.NORMAL
            if idle and self.__mode == "Pathfinding"
            else tk.DISABLED
        )
        self.__btn_random_walls.config(state=random_walls_state)
        self.__density_scale.config(state=random_walls_state)

        # F4 - Slider Jumlah Data hanya tersedia saat Sorting dan idle.
        data_size_state = (
            tk.NORMAL
            if idle and self.__mode == "Sorting"
            else tk.DISABLED
        )
        self.__data_size_scale.config(state=data_size_state)

        # Tombol tema juga tidak aktif selama animasi atau Race.
        self.__btn_toggle_theme.config(
            state=tk.NORMAL if idle else tk.DISABLED,
        )

        self.__btn_shuffle.config(
            text=(
                "Bersihkan Grid"
                if self.__mode == "Pathfinding"
                else "Shuffle"
            )
        )

    def __update_hint(self) -> None:
        """Perbarui petunjuk singkat di kanan toolbar."""
        if self.__running:
            text = (
                "Animasi berjalan: Pause untuk berhenti sementara, "
                "Reset untuk membatalkan."
            )
        elif self.__mode == "Sorting":
            text = (
                "Pilih algoritma lalu Start. "
                "Tombol Race menjalankan 2-3 algoritma."
            )

            if self.__data_size > 60:
                text += " Peringatan: data >60 dapat memperlambat O(n²)."

        elif self.__placing == "start":
            text = "Klik sel grid untuk menempatkan Start."
        elif self.__placing == "end":
            text = "Klik sel grid untuk menempatkan End."
        else:
            text = (
                "Klik/drag kiri: tembok | Klik/drag kanan: hapus tembok "
                "| Set Start/Set End."
            )

        self.__hint_label.config(text=text)

    # ------------------------------------------------------------------
    # F4 - Pengaturan jumlah data sorting
    # ------------------------------------------------------------------
    def __on_data_size_change(self, value: str) -> None:
        """Buat ulang data saat jumlah data pada slider berubah."""
        if self.__running or self.__mode != "Sorting":
            return

        try:
            new_size = int(float(value))
        except (TypeError, ValueError):
            return

        # Hindari membuat ulang data jika angka bulat tidak berubah.
        if new_size == self.__data_size:
            return

        if not MIN_DATA_SIZE <= new_size <= MAX_DATA_SIZE:
            return

        self.__data_size = new_size
        self.__data_size_var.set(str(new_size))

        self.__prepare_data()
        self.__current_algo.reset_stats()
        self.__race = None

        # draw_bars juga menghentikan state visualisasi dan mereset elapsed.
        self.__visualizer.draw_bars(self.__data)

        self.__update_stats_label()
        self.__update_buttons()
        self.__update_hint()

    # ------------------------------------------------------------------
    # Export, mode race, dan interaksi grid
    # ------------------------------------------------------------------
    def __on_export(self) -> None:
        """Minta path lalu export riwayat statistik ke CSV."""
        try:
            path = filedialog.asksaveasfilename(
                parent=self.__root,
                title="Simpan statistik",
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile=time.strftime(
                    "hasil_%Y%m%d_%H%M%S.csv",
                ),
            )

            if not path:
                return

            saved = self.__stats.export_csv(path)
            messagebox.showinfo(
                "Export CSV",
                f"Statistik disimpan ke:\n{saved}",
                parent=self.__root,
            )

        except StatsManagerError as error:
            messagebox.showwarning(
                "Export CSV",
                str(error),
                parent=self.__root,
            )

        except OSError as error:
            messagebox.showerror(
                "Export CSV",
                f"Gagal menulis file:\n{error}",
                parent=self.__root,
            )

    def __on_race(self) -> None:
        """Susun RaceController dari pilihan pengguna dan mulai balapan."""
        if self.__running:
            return

        if self.__mode != "Sorting":
            messagebox.showinfo(
                "Mode Race",
                "Mode Race hanya tersedia untuk algoritma sorting.",
                parent=self.__root,
            )
            return

        names = self.__ask_race_selection()

        if not names:
            return

        controller = RaceController()

        try:
            for name in names:
                controller.add_racer(SORTING_ALGORITHMS[name]())

            # Race menggunakan data dengan jumlah sesuai slider F4.
            controller.start_race(self.__data)

        except (TypeError, ValueError) as error:
            messagebox.showerror(
                "Mode Race",
                str(error),
                parent=self.__root,
            )
            return

        self.__race = controller
        self.__running = True
        self.__placing = None
        self.__last_cell = None
        self.__drag_changed = False

        self.__visualizer.set_speed(int(self.__speed_scale.get()))
        self.__update_buttons()
        self.__stats_label.config(text="Balapan berjalan...")
        self.__update_hint()
        self.__code_panel.show_code(
            ["Kode tidak ditampilkan saat balapan."],
        )
        self.__visualizer.start_race(controller)

    def __ask_race_selection(self) -> list:
        """Tampilkan dialog pemilihan 2-3 algoritma untuk balapan."""
        dialog = tk.Toplevel(self.__root)
        dialog.title("Mode Race")
        dialog.transient(self.__root)
        dialog.resizable(False, False)
        dialog.configure(
            bg=self.__theme.get_color("window_bg"),
        )
        dialog.grab_set()

        tk.Label(
            dialog,
            text="Pilih 2 atau 3 algoritma (Racer 3 boleh kosong):",
            bg=self.__theme.get_color("window_bg"),
            fg=self.__theme.get_color("text"),
            font=("Segoe UI", 10, "bold"),
        ).pack(padx=14, pady=(12, 6))

        frame = tk.Frame(
            dialog,
            bg=self.__theme.get_color("window_bg"),
        )
        frame.pack(padx=14, pady=4)

        names = list(SORTING_ALGORITHMS)
        options = [""] + names
        combos = []

        for index in range(3):
            tk.Label(
                frame,
                text=f"Racer {index + 1}",
                bg=self.__theme.get_color("window_bg"),
                fg=self.__theme.get_color("text"),
            ).grid(
                row=index,
                column=0,
                sticky="w",
                pady=3,
            )

            combo = ttk.Combobox(
                frame,
                values=options,
                state="readonly",
                width=20,
            )
            combo.grid(
                row=index,
                column=1,
                padx=(8, 0),
                pady=3,
            )
            combo.set(names[index] if index < 2 else "")
            combos.append(combo)

        result: dict[str, list[str] | None] = {"names": None}

        def confirm() -> None:
            """Validasi pilihan lalu tutup dialog."""
            chosen = [
                combo.get()
                for combo in combos
                if combo.get()
            ]

            if len(chosen) != len(set(chosen)):
                messagebox.showwarning(
                    "Mode Race",
                    "Setiap racer harus memakai algoritma berbeda.",
                    parent=dialog,
                )
                return

            if len(chosen) < 2:
                messagebox.showwarning(
                    "Mode Race",
                    "Pilih minimal dua algoritma berbeda.",
                    parent=dialog,
                )
                return

            result["names"] = chosen
            dialog.destroy()

        buttons = tk.Frame(
            dialog,
            bg=self.__theme.get_color("window_bg"),
        )
        buttons.pack(
            padx=14,
            pady=(6, 12),
            fill=tk.X,
        )

        ttk.Button(
            buttons,
            text="Mulai",
            command=confirm,
        ).pack(side=tk.RIGHT)

        ttk.Button(
            buttons,
            text="Batal",
            command=dialog.destroy,
        ).pack(side=tk.RIGHT, padx=(0, 6))

        # Pastikan seluruh widget dialog mengikuti tema yang sedang aktif.
        self.__apply_theme(dialog)

        dialog.wait_window()
        return result["names"] or []

    def __on_set_start(self) -> None:
        """Masuk mode penempatan sel Start."""
        if self.__running or self.__mode != "Pathfinding":
            return

        self.__placing = "start"
        self.__last_cell = None
        self.__update_hint()

    def __on_set_end(self) -> None:
        """Masuk mode penempatan sel End."""
        if self.__running or self.__mode != "Pathfinding":
            return

        self.__placing = "end"
        self.__last_cell = None
        self.__update_hint()

    def __on_speed_change(self, value) -> None:
        """Teruskan nilai slider kecepatan ke Visualizer."""
        try:
            self.__visualizer.set_speed(int(float(value)))
        except (TypeError, ValueError):
            return

    def __on_density_change(self, value: str) -> None:
        """Perbarui label persentase kepadatan tembok."""
        try:
            percentage = int(float(value))
        except (TypeError, ValueError):
            return

        self.__density_var.set(f"{percentage}%")

    def __on_canvas_click(self, event, adding_wall: bool) -> None:
        """Tangani klik kiri/kanan canvas pada mode pathfinding."""
        if self.__mode != "Pathfinding" or self.__running:
            return

        position = self.__visualizer.cell_from_point(
            event.x,
            event.y,
        )

        if position is None:
            return

        row, col = position
        self.__drag_changed = False

        # Bersihkan hasil pencarian lama sebelum memproses klik.
        self.__grid.clear_search()
        self.__current_algo.reset_stats()

        try:
            if self.__placing == "start":
                self.__grid.set_start(row, col)
                self.__placing = None
                self.__last_cell = None

            elif self.__placing == "end":
                self.__grid.set_end(row, col)
                self.__placing = None
                self.__last_cell = None

            else:
                # Simpan sel awal agar tidak diproses ulang saat drag.
                cell = self.__grid.get_cell(row, col)

                if cell.get_state() in ("start", "end"):
                    raise ValueError(
                        "Sel Start dan End tidak boleh menjadi tembok."
                    )

                self.__last_cell = position

                if adding_wall:
                    self.__grid.set_wall(row, col)
                else:
                    cell.set_wall(False)

        except (IndexError, ValueError):
            # Tetap tampilkan grid yang sudah dibersihkan meskipun klik ditolak.
            self.__visualizer.refresh_grid()
            self.__update_stats_label()
            self.__update_hint()
            self.__root.bell()
            return

        # Gambar ulang satu kali setelah klik awal berhasil diproses.
        self.__visualizer.refresh_grid()
        self.__update_stats_label()
        self.__update_hint()

    def __on_canvas_drag(self, event, adding_wall: bool) -> None:
        """Gambar atau hapus tembok saat mouse digerakkan sambil ditekan."""
        if self.__mode != "Pathfinding" or self.__running:
            return

        # Mode penempatan Start/End hanya menggunakan klik.
        if self.__placing is not None:
            return

        position = self.__visualizer.cell_from_point(
            event.x,
            event.y,
        )

        if position is None:
            return

        # Abaikan sel yang sama agar tidak diproses berulang kali.
        if position == self.__last_cell:
            return

        self.__last_cell = position
        row, col = position
        cell = self.__grid.get_cell(row, col)

        # Lewati Start dan End tanpa membunyikan bell saat drag.
        if cell.get_state() in ("start", "end"):
            return

        previous_state = cell.get_state()

        try:
            if adding_wall:
                self.__grid.set_wall(row, col)
            else:
                cell.set_wall(False)

        except (IndexError, ValueError):
            return

        # Gambar ulang hanya sel yang berubah, bukan seluruh grid.
        if cell.get_state() != previous_state:
            self.__visualizer.refresh_cell(row, col)
            self.__current_algo.reset_stats()
            self.__drag_changed = True

    def __on_canvas_release(self, event=None) -> None:
        """Akhiri sesi drag dan perbarui statistik serta petunjuk sekali."""
        if self.__drag_changed:
            self.__update_stats_label()
            self.__update_hint()

        self.__last_cell = None
        self.__drag_changed = False


if __name__ == "__main__":
    app = App()
    app.run_app()
