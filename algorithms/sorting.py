# =====================================================================
# algorithms/sorting.py — Lima algoritma sorting konkret
# =====================================================================
"""Implementasi lima algoritma sorting berbasis generator event.

Semua kelas mewarisi :class:`SortingAlgorithm` dan mengubah list ``data``
secara in-place. Event yang di-yield mengikuti kontrak di AGENTS.md bagian 4.
"""

from typing import Generator

from .base import SortingAlgorithm


class BubbleSort(SortingAlgorithm):
    """Bubble Sort: bandingkan pasangan bersebelahan dan tukar bila terbalik.

    Kompleksitas waktu O(n^2) pada kasus rata-rata dan terburuk, O(n) bila
    data sudah terurut karena pass berhenti saat tidak ada pertukaran.
    Event ``compare`` dihasilkan sebelum setiap perbandingan, ``swap`` setelah
    pertukaran, dan ``sorted`` untuk indeks yang sudah final di kanan.
    """

    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        return {
            "best": "O(n)",
            "average": "O(n^2)",
            "worst": "O(n^2)",
            "space": "O(1)",
        }

    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        return "Membandingkan pasangan bersebelahan dan menukarnya jika urutannya terbalik."

    _LINE_BY_EVENT = {"compare": 5, "swap": 6, "sorted": 8}

    def __init__(self) -> None:
        """Beri nama algoritma untuk ditampilkan di UI."""
        super().__init__("Bubble Sort")

    def get_code_lines(self) -> list[str]:
        """Kembalikan potongan kode Bubble Sort untuk panel."""
        return [
            "def bubble_sort(a):",
            "    n = len(a)",
            "    for i in range(n - 1):",
            "        swapped = False",
            "        for j in range(n - 1 - i):",
            "            if a[j] > a[j + 1]:",
            "                a[j], a[j + 1] = a[j + 1], a[j]",
            "                swapped = True",
            "        # Elemen di kanan sudah berada di posisi akhir.",
            "        if not swapped:",
            "            break",
        ]

    def run(self, data: list) -> Generator[tuple, None, None]:
        """Jalankan Bubble Sort dan hasilkan event langkah demi langkah."""
        self.reset_stats()
        length = len(data)
        for outer in range(length - 1):
            swapped = False
            for inner in range(length - 1 - outer):
                self._count_comparison()
                yield self._event(("compare", inner, inner + 1))
                if data[inner] > data[inner + 1]:
                    self._swap(data, inner, inner + 1)
                    yield self._event(("swap", inner, inner + 1))
                    swapped = True
            yield self._event(("sorted", length - 1 - outer))
            if not swapped:
                # Sisa elemen sudah terurut; tandai semuanya lalu berhenti.
                for index in range(length - 2 - outer, -1, -1):
                    yield self._event(("sorted", index))
                break
        yield self._event(("done",))


class SelectionSort(SortingAlgorithm):
    """Selection Sort: cari nilai minimum di sisa array lalu tukar ke depan.

    Kompleksitas waktu O(n^2) untuk semua kasus, tetapi jumlah pertukaran
    paling sedikit di antara algoritma O(n^2). Event ``compare`` dihasilkan
    saat membandingkan kandidat minimum, ``swap`` saat menukar ke posisi depan,
    dan ``sorted`` untuk indeks yang sudah final.
    """

    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        return {
            "best": "O(n^2)",
            "average": "O(n^2)",
            "worst": "O(n^2)",
            "space": "O(1)",
        }

    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        return "Memilih elemen terkecil dari bagian yang belum terurut dan menempatkannya di depan."

    _LINE_BY_EVENT = {"compare": 4, "swap": 7, "sorted": 8}

    def __init__(self) -> None:
        """Beri nama algoritma untuk ditampilkan di UI."""
        super().__init__("Selection Sort")

    def get_code_lines(self) -> list[str]:
        """Kembalikan potongan kode Selection Sort untuk panel."""
        return [
            "def selection_sort(a):",
            "    for i in range(len(a) - 1):",
            "        minimum = i",
            "        for j in range(i + 1, len(a)):",
            "            if a[j] < a[minimum]:",
            "                minimum = j",
            "        if minimum != i:",
            "            a[i], a[minimum] = a[minimum], a[i]",
            "        # Satu elemen lagi sudah berada di posisi akhir.",
        ]

    def run(self, data: list) -> Generator[tuple, None, None]:
        """Jalankan Selection Sort dan hasilkan event langkah demi langkah."""
        self.reset_stats()
        length = len(data)
        for outer in range(length - 1):
            minimum = outer
            for inner in range(outer + 1, length):
                self._count_comparison()
                yield self._event(("compare", minimum, inner))
                if data[inner] < data[minimum]:
                    minimum = inner
            if minimum != outer:
                self._swap(data, outer, minimum)
                yield self._event(("swap", outer, minimum))
            yield self._event(("sorted", outer))
        if length > 0:
            yield self._event(("sorted", length - 1))
        yield self._event(("done",))


class InsertionSort(SortingAlgorithm):
    """Insertion Sort: sisipkan elemen ke bagian kiri yang sudah terurut.

    Implementasi memakai pertukaran bertetangga agar setiap perpindahan tetap
    terlihat sebagai event ``swap``. Kompleksitas waktu O(n^2) pada kasus
    rata-rata/terburuk dan O(n) untuk data yang sudah terurut.
    """

    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        return {
            "best": "O(n)",
            "average": "O(n^2)",
            "worst": "O(n^2)",
            "space": "O(1)",
        }

    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        return "Menyisipkan setiap elemen ke posisi yang tepat dalam bagian yang sudah terurut."

    _LINE_BY_EVENT = {"compare": 4, "swap": 6}

    def __init__(self) -> None:
        """Beri nama algoritma untuk ditampilkan di UI."""
        super().__init__("Insertion Sort")

    def get_code_lines(self) -> list[str]:
        """Kembalikan potongan kode Insertion Sort untuk panel."""
        return [
            "def insertion_sort(a):",
            "    for i in range(1, len(a)):",
            "        j = i",
            "        while j > 0:",
            "            if a[j - 1] <= a[j]:",
            "                break",
            "            a[j - 1], a[j] = a[j], a[j - 1]",
            "            j -= 1",
            "        # Bagian kiri hingga indeks i sudah terurut.",
        ]

    def run(self, data: list) -> Generator[tuple, None, None]:
        """Jalankan Insertion Sort dan hasilkan event langkah demi langkah."""
        self.reset_stats()
        for current in range(1, len(data)):
            position = current
            while position > 0:
                self._count_comparison()
                yield self._event(("compare", position - 1, position))
                if data[position - 1] <= data[position]:
                    break
                self._swap(data, position - 1, position)
                yield self._event(("swap", position - 1, position))
                position -= 1
        yield self._event(("done",))


class MergeSort(SortingAlgorithm):
    """Merge Sort: bagi data menjadi dua bagian, urutkan, lalu gabungkan.

    Kompleksitas waktu O(n log n) pada semua kasus dengan kebutuhan memori
    tambahan O(n). Karena penggabungan menimpa nilai pada list asli, event yang
    dihasilkan adalah ``overwrite`` (bukan ``swap``), didahului ``compare``.
    """

    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        return {
            "best": "O(n log n)",
            "average": "O(n log n)",
            "worst": "O(n log n)",
            "space": "O(n)",
        }

    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        return "Membagi data menjadi dua bagian, mengurutkan keduanya, lalu menggabungkannya."

    _LINE_BY_EVENT = {"compare": 9, "overwrite": 13, "sorted": 14}

    def __init__(self) -> None:
        """Beri nama algoritma untuk ditampilkan di UI."""
        super().__init__("Merge Sort")

    def get_code_lines(self) -> list[str]:
        """Kembalikan potongan kode Merge Sort untuk panel."""
        return [
            "def merge_sort(a):",
            "    if len(a) < 2:",
            "        return",
            "    mid = (len(a) + 1) // 2",
            "    left, right = a[:mid], a[mid:]",
            "    merge_sort(left)",
            "    merge_sort(right)",
            "    i = j = 0",
            "    for k in range(len(a)):",
            "        if j == len(right) or (i < len(left) and left[i] <= right[j]):",
            "            value, i = left[i], i + 1",
            "        else:",
            "            value, j = right[j], j + 1",
            "        a[k] = value",
            "    # Kedua bagian sudah digabung dalam urutan yang benar.",
        ]

    def __merge(
        self,
        data: list,
        left: int,
        middle: int,
        right: int,
    ) -> Generator[tuple, None, None]:
        """Gabungkan dua bagian terurut ``data[left..middle]`` dan ``data[middle+1..right]``."""
        left_part = data[left:middle + 1]
        right_part = data[middle + 1:right + 1]
        left_index = 0
        right_index = 0
        target = left
        while left_index < len(left_part) and right_index < len(right_part):
            self._count_comparison()
            yield self._event(("compare", left + left_index, middle + 1 + right_index))
            if left_part[left_index] <= right_part[right_index]:
                value = left_part[left_index]
                left_index += 1
            else:
                value = right_part[right_index]
                right_index += 1
            data[target] = value
            yield self._event(("overwrite", target, value))
            target += 1
        while left_index < len(left_part):
            data[target] = left_part[left_index]
            yield self._event(("overwrite", target, data[target]))
            left_index += 1
            target += 1
        while right_index < len(right_part):
            data[target] = right_part[right_index]
            yield self._event(("overwrite", target, data[target]))
            right_index += 1
            target += 1

    def run(self, data: list) -> Generator[tuple, None, None]:
        """Jalankan Merge Sort rekursif dan hasilkan event langkah demi langkah."""
        self.reset_stats()

        def sort_range(left: int, right: int) -> Generator[tuple, None, None]:
            """Urutkan potongan data secara rekursif memakai ``yield from``."""
            if left >= right:
                return
            middle = (left + right) // 2
            yield from sort_range(left, middle)
            yield from sort_range(middle + 1, right)
            yield from self.__merge(data, left, middle, right)

        yield from sort_range(0, len(data) - 1)
        for index in range(len(data)):
            yield self._event(("sorted", index))
        yield self._event(("done",))


class QuickSort(SortingAlgorithm):
    """Quick Sort: partisi di sekitar pivot lalu urutkan kedua sisi.

    Pivot adalah elemen terakhir dengan skema Lomuto. Kompleksitas waktu
    rata-rata O(n log n), terburuk O(n^2) bila pivot selalu menjadi nilai
    ekstrem. Event ``compare`` dihasilkan saat membandingkan dengan pivot,
    ``swap`` saat memindahkan elemen, dan ``sorted`` saat pivot final.
    """

    def get_complexity(self) -> dict[str, str]:
        """Kembalikan kompleksitas waktu dan ruang tambahan."""
        return {
            "best": "O(n log n)",
            "average": "O(n log n)",
            "worst": "O(n^2)",
            "space": "O(n)",
        }

    def get_description(self) -> str:
        """Kembalikan deskripsi singkat algoritma."""
        return "Mempartisi data dengan pivot terakhir, lalu mengurutkan kedua sisinya secara rekursif."

    _LINE_BY_EVENT = {"compare": 6, "swap": 8, "sorted": 12}

    def __init__(self) -> None:
        """Beri nama algoritma untuk ditampilkan di UI."""
        super().__init__("Quick Sort")

    def get_code_lines(self) -> list[str]:
        """Kembalikan potongan kode Quick Sort untuk panel."""
        return [
            "def quick_sort(a, low, high):",
            "    if low >= high:",
            "        return",
            "    pivot = a[high]",
            "    boundary = low",
            "    for j in range(low, high):",
            "        if a[j] < pivot:",
            "            if boundary != j:",
            "                a[boundary], a[j] = a[j], a[boundary]",
            "            boundary += 1",
            "    if boundary != high:",
            "        a[boundary], a[high] = a[high], a[boundary]",
            "    # Pivot sudah berada di posisi akhir.",
            "    quick_sort(a, low, boundary - 1)",
            "    quick_sort(a, boundary + 1, high)",
        ]

    def __partition(self, data: list, low: int, high: int) -> Generator[tuple, None, int]:
        """Partisi ``data[low..high]`` dan kembalikan indeks akhir pivot."""
        pivot = data[high]
        boundary = low
        for scanner in range(low, high):
            self._count_comparison()
            yield self._event(("compare", scanner, high))
            if data[scanner] < pivot:
                if boundary != scanner:
                    self._swap(data, boundary, scanner)
                    yield self._event(("swap", boundary, scanner))
                boundary += 1
        if boundary != high:
            self._swap(data, boundary, high)
            yield self._event(("swap", boundary, high))
        return boundary

    def run(self, data: list) -> Generator[tuple, None, None]:
        """Jalankan Quick Sort rekursif dan hasilkan event langkah demi langkah."""
        self.reset_stats()

        def sort_range(low: int, high: int) -> Generator[tuple, None, None]:
            """Urutkan potongan data secara rekursif memakai ``yield from``."""
            if low >= high:
                return
            pivot_index = yield from self.__partition(data, low, high)
            yield self._event(("sorted", pivot_index))
            yield from sort_range(low, pivot_index - 1)
            yield from sort_range(pivot_index + 1, high)

        yield from sort_range(0, len(data) - 1)
        yield self._event(("done",))