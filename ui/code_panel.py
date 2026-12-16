
"""Panel untuk menampilkan dan menyorot kode algoritma."""

import tkinter as tk

from ui.theme import LightTheme, Theme


class CodePanel(tk.Frame):
    """Tampilkan kode bernomor dengan satu baris yang bisa disorot."""

    def __init__(
        self,
        master: tk.Misc,
        theme: Theme | None = None,
    ) -> None:
        super().__init__(master)

        self.__lines: list[str] = []
        self.__theme = theme or LightTheme()

        self.__text = tk.Text(
            self,
            height=7,
            wrap=tk.NONE,
            font="TkFixedFont",
            padx=8,
            pady=4,
            state=tk.DISABLED,
        )

        self.__scrollbar = tk.Scrollbar(
            self,
            orient=tk.VERTICAL,
            command=self.__text.yview,
        )

        self.__text.configure(
            yscrollcommand=self.__scrollbar.set,
        )

        self.__scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.__text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.set_theme(self.__theme)

    def set_theme(self, theme: Theme) -> None:
        """Terapkan warna tema pada panel kode."""
        self.__theme = theme

        self.configure(
            bg=theme.get_color("panel_bg"),
        )

        self.__text.configure(
            bg=theme.get_color("code_bg"),
            fg=theme.get_color("code_fg"),
            insertbackground=theme.get_color("text"),
        )

        self.__text.tag_configure(
            "hl",
            background=theme.get_color("code_highlight"),
            foreground=theme.get_color("code_fg"),
        )

        self.__scrollbar.configure(
            bg=theme.get_color("panel_bg"),
            troughcolor=theme.get_color("canvas_bg"),
        )

    def show_code(self, lines: list[str]) -> None:
        """Isi panel dengan baris kode yang diberi nomor."""
        self.__lines = list(lines)

        content = "\n".join(
            f"{number:>2}  {line}"
            for number, line in enumerate(self.__lines, start=1)
        )

        self.__text.configure(state=tk.NORMAL)
        self.__text.delete("1.0", tk.END)
        self.__text.insert("1.0", content)
        self.__text.configure(state=tk.DISABLED)
        self.__text.yview_moveto(0)

    def highlight(self, line_index: int | None) -> None:
        """Sorot baris berdasarkan indeks yang dimulai dari nol."""
        self.__text.tag_remove("hl", "1.0", tk.END)

        if line_index is None or not 0 <= line_index < len(self.__lines):
            return

        row = line_index + 1
        self.__text.tag_add("hl", f"{row}.0", f"{row}.end")
        self.__text.see(f"{row}.0")

    def clear(self) -> None:
        """Kosongkan isi panel."""
        self.show_code([])
