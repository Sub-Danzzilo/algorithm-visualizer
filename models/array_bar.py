# =====================================================================
# models/array_bar.py — ArrayBar (satu batang pada mode sorting)
# =====================================================================
"""Model satu batang sorting. Hanya memakai objek canvas dari parameter."""

DEFAULT_COLOR = "#4F8EF7"
COMPARE_COLOR = "#F2C037"
SWAP_COLOR = "#E74C3C"
SORTED_COLOR = "#2ECC71"


class ArrayBar:
    """Satu batang yang merepresentasikan sebuah nilai pada canvas."""

    def __init__(self, value: int, color: str = DEFAULT_COLOR) -> None:
        """Simpan nilai dan warna batang."""
        self.__value = int(value)
        self.__color = color

    def get_value(self) -> int:
        """Kembalikan nilai yang direpresentasikan batang."""
        return self.__value

    def get_color(self) -> str:
        """Kembalikan warna batang saat ini."""
        return self.__color

    def set_value(self, value: int) -> None:
        """Ubah nilai batang (dipakai event ``overwrite`` Merge Sort)."""
        self.__value = int(value)

    def set_color(self, color: str) -> None:
        """Ubah warna batang."""
        self.__color = color

    def draw(self, canvas, x: float, height: float, width: float) -> int:
        """Gambar batang di canvas dan kembalikan id item hasilnya.

        ``height`` adalah tinggi batang dalam piksel; batang digambar menempel
        pada dasar canvas. Objek canvas diberikan lewat parameter sehingga
        model ini tidak meng-import tkinter.
        """
        bottom = canvas.winfo_height()
        if bottom <= 1:
            try:
                bottom = int(canvas.cget("height"))
            except (TypeError, ValueError):
                bottom = 400
        bottom = max(bottom, 1)
        bar_height = max(1, int(height))
        bar_width = max(1, int(width))
        top = bottom - bar_height
        return canvas.create_rectangle(
            x,
            top,
            x + bar_width,
            bottom,
            fill=self.__color,
            outline="",
        )
