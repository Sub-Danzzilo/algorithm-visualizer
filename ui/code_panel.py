"""Panel untuk menampilkan dan menyorot kode algoritma."""

import tkinter as tk


class CodePanel(tk.Frame):
    """Tampilkan kode bernomor dengan satu baris yang bisa disorot."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.__lines: list[str] = []

        self.__text = tk.Text(
            self,
            height=7,
            wrap=tk.NONE,
            font="TkFixedFont",
            padx=8,
            pady=4,
            state=tk.DISABLED,
        )
        scrollbar = tk.Scrollbar(self, orient=tk.VERTICAL, command=self.__text.yview)
        self.__text.configure(yscrollcommand=scrollbar.set)
        self.__text.tag_configure("hl", background="#FDE68A", foreground="#1E293B")

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.__text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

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