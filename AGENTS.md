# AGENTS.md — Algorithm Visualizer

Panduan untuk AI agent yang mengerjakan proyek ini. **Baca seluruh file ini sebelum menulis kode.**
Setiap file `.py` sudah berisi komentar instruksi yang menjelaskan isi yang harus ditulis. Tugasmu: mengisi file itu sesuai instruksi, tanpa mengubah desain.

## 1. Ringkasan proyek
Aplikasi desktop (Python + Tkinter) yang menganimasikan algoritma **sorting** (Bubble, Selection, Insertion, Merge, Quick) dan **pathfinding** (BFS, DFS, Dijkstra, A*) langkah demi langkah. Fitur tambahan: **Mode Race** (2-3 algoritma balapan), **statistik**, **export CSV**.

Ini proyek UAS Pemrograman Berorientasi Objek (D4 Manajemen Informatika, UNESA), sekaligus proyek pribadi yang akan dikembangkan lagi (misal menambah algoritma). Karena itu desain harus mudah diperluas.

## 2. Aturan keras (jangan dilanggar)
1. **Python 3.10+, hanya standard library** (tkinter, abc, collections, heapq, csv, time, random). Dilarang menambah dependency pihak ketiga.
2. **Kode harus sesuai `docs/class_diagram.puml`** (sumber kebenaran desain). Nama kelas, atribut, method, visibilitas, dan relasi harus sama. Jika perlu menyimpang, **ubah diagramnya dulu**, lalu kode, dan catat di bagian "Catatan Desain" di bawah.
3. **Tiga pilar OOP harus terlihat jelas di kode** (dinilai dosen, 30%):
   - *Encapsulation*: atribut private memakai awalan `__`, protected memakai `_`. Akses dari luar hanya lewat getter/setter. Jangan akses atribut private kelas lain secara langsung.
   - *Inheritance*: hierarki `Algorithm` → `SortingAlgorithm`/`PathfindingAlgorithm` → kelas konkret.
   - *Polymorphism*: semua algoritma punya `run()`; UI hanya memanggil `algorithm.run(...)` tanpa `if/elif` berdasarkan nama algoritma.
4. **`Algorithm`, `SortingAlgorithm`, `PathfindingAlgorithm` adalah abstract** (`ABC` + `@abstractmethod`). `run()` di induk hanya kontrak, isinya ada di kelas konkret.
5. **Dilarang** `time.sleep()` dan threading di jalur animasi. Animasi memakai generator (`yield`) + `root.after(delay, ...)`.
6. **Komentar wajib** di setiap kelas dan method (dinilai). Komentar dan docstring ditulis dalam **Bahasa Indonesia**; nama variabel/fungsi/kelas tetap Bahasa Inggris.
7. Bug mengurangi nilai: aplikasi tidak boleh crash saat Start berulang, Reset di tengah animasi, atau mengganti algoritma saat animasi berjalan.

## 3. Struktur folder
```text
main.py                  titik masuk
app.py                   kelas App (jendela utama, handler tombol)
algorithms/base.py       Algorithm, SortingAlgorithm, PathfindingAlgorithm (abstract)
algorithms/sorting.py    BubbleSort, SelectionSort, InsertionSort, MergeSort, QuickSort
algorithms/pathfinding.py BFS, DFS, Dijkstra, AStar
models/grid.py           Grid, GridCell
models/array_bar.py      ArrayBar
ui/visualizer.py         Visualizer (menggambar di Canvas, mengatur animasi)
services/race_controller.py  RaceController
services/stats_manager.py    StatsManager (riwayat + export CSV)
tests/test_algorithms.py     pengujian logika algoritma (tanpa GUI)
docs/class_diagram.puml      class diagram (sumber kebenaran)
```

Dependensi satu arah: `app` → `ui`/`services` → `algorithms`/`models`. Kelas di `algorithms/` dan `models/` **tidak boleh meng-import tkinter** supaya bisa diuji tanpa GUI.

## 4. Kontrak event generator (penting)
`run()` adalah **generator**: setiap langkah menghasilkan satu event berupa tuple. `Visualizer` menggambar berdasarkan event ini. Semua algoritma wajib mengikuti kontrak yang sama.

**Sorting** — `run(data: list[int])` mengubah `data` *in-place*:

| Event | Arti | Warna |
|---|---|---|
| `("compare", i, j)` | membandingkan indeks i dan j | kuning |
| `("swap", i, j)` | menukar indeks i dan j (sudah terjadi di `data`) | merah |
| `("overwrite", i, nilai)` | menimpa indeks i dengan nilai (Merge Sort) | merah |
| `("sorted", i)` | indeks i sudah di posisi final | hijau |
| `("done",)` | selesai (selalu event terakhir) | semua hijau |

**Pathfinding** — `run(data: Grid)` (nama parameter mengikuti kontrak `Algorithm.run(data)`; di body di-alias menjadi `grid`):

| Event | Arti | Warna |
|---|---|---|
| `("frontier", (r, c))` | sel masuk antrian/stack/heap | biru muda |
| `("visit", (r, c))` | sel sedang diproses | biru |
| `("path", (r, c))` | sel bagian jalur akhir (dari start ke end) | kuning |
| `("no_path",)` | tujuan tak terjangkau (opsional, sebelum done) | - |
| `("done",)` | selesai (selalu event terakhir) | - |

Aturan tambahan:
- Hitungan statistik dilakukan **di dalam algoritma** lewat `_count_comparison()` (induk) dan `_swap()` (SortingAlgorithm). Jangan menghitung di UI.
- Atribut private induk (`__comparisons`, dst.) **tidak bisa** diakses subclass karena name mangling Python. Subclass memakai method protected/getter dari induk.
- `run()` boleh dipanggil ulang: panggil `reset_stats()` di awal.

## 5. Aturan animasi dan Mode Race
- `Visualizer.animate_step()`: ambil satu event lewat `next(generator)`, gambar, lalu jadwalkan diri dengan `root.after(delay, ...)`. `StopIteration` berarti selesai. Pause = berhenti menjadwalkan; Reset = batalkan `after` (`after_cancel`) dan buang generator.
- Mode Race: tiap racer **mendapat salinan data sendiri**. Setiap tick, setiap racer maju **satu event** (lock-step) supaya adil. Pemenang = racer pertama yang menghasilkan `("done",)`.
- Waktu (`elapsed`) di statistik diukur dari total waktu eksekusi di dalam `next()` memakai `time.perf_counter()`, **bukan** waktu dinding (karena ada delay animasi).

## 6. Konvensi kode
- PEP 8, panjang baris maksimal 100, type hint pada signature publik.
- Satu kelas utama per file sesuai struktur di atas.
- Getter/setter eksplisit (`get_x()`/`set_x()`) mengikuti class diagram, bukan `@property`.
- Tampilkan satu contoh **overloading gaya Python** (parameter default, misal `StatsManager.export_csv(path=None)`) dan sebutkan di komentar, karena rubrik menyebut overloading.
- Pesan commit jelas, satu perubahan logis per commit, format: `feat: ...`, `fix: ...`, `docs: ...`, `test: ...`.

## 7. Urutan pengerjaan (ikuti berurutan)
1. `algorithms/base.py` — tiga kelas abstract.
2. `algorithms/sorting.py` + `tests/test_algorithms.py` (bagian sorting). Pastikan hasil sama dengan `sorted()`.
3. `models/array_bar.py`, `ui/visualizer.py` (mode bar), `app.py`, `main.py` — **demo sorting pertama harus jalan di sini.**
4. `models/grid.py`, `algorithms/pathfinding.py` + tes pathfinding.
5. `ui/visualizer.py` (mode grid) + klik mouse untuk tembok/start/end di `app.py`.
6. `services/stats_manager.py` (+ tombol export).
7. `services/race_controller.py` (+ mode race di UI).
8. Rapikan: komentar, validasi input, penanganan error, update `docs/class_diagram.puml` jika ada perubahan.

Kerjakan **satu langkah per sesi**, pastikan jalan, lalu commit sebelum lanjut.

## 8. Definisi selesai (per langkah)
- Kode sesuai class diagram dan instruksi di komentar file.
- Tidak ada `print` debug, tidak ada kode mati.
- `python -m unittest discover tests` lulus (untuk langkah yang punya tes).
- Aplikasi dijalankan manual dengan `python main.py` dan tidak crash pada skenario di bagian 2 poin 7.

## 9. Yang dilarang
- Menambah library, framework, atau mengganti Tkinter.
- Menggabungkan banyak kelas ke satu file demi "praktis", atau memecah struktur folder.
- Membuat `if nama == "bubble": ...` di UI untuk memilih perilaku (merusak polymorphism). Gunakan objek algoritma yang dipilih.
- Mengubah kontrak event (bagian 4) tanpa memperbarui `Visualizer` dan semua algoritma sekaligus.

## 10. Catatan Desain

Class diagram di `docs/class_diagram.puml` sudah diperbarui mengikuti implementasi akhir.
Penyimpangan/penambahan yang disengaja beserta alasannya:

- `Algorithm._event(event)` (protected): membungkus satu `yield` sekaligus memanggil `_count_step()`. Tanpa helper ini setiap kelas harus memanggil `_count_step()` manual di ratusan titik `yield`. `_count_step()` tetap tersedia sesuai kontrak awal.
- `PathfindingAlgorithm._grid` (protected): referensi grid disimpan saat `run()` dimulai agar `_neighbors(cell)` dan `_reconstruct_path(...)` tidak perlu menerima grid berulang-ulang.
- `GridCell.set_wall(value=True)`: parameter default memudahkan pemanggilan; `Grid.set_wall` tetap tanpa parameter tambahan. Menghapus tembok dilakukan lewat `GridCell.set_wall(False)` dari App (tidak mengakses atribut private).
- `ArrayBar.set_value(value)`: dibutuhkan event `overwrite` Merge Sort untuk mengubah nilai batang yang sudah ada tanpa membuat ulang item canvas.
- `Visualizer` mendapat method bantu `resume()`, `is_paused()`, `get_elapsed()`, `cell_from_point()`, `refresh_grid()`, `refresh_cell()`, `redraw()`, `set_on_step()`, `set_on_finish()`, `draw_race()`, dan `start_race()`. `redraw()` dipanggil App saat canvas berubah ukuran agar geometri batang/grid mengikuti ukuran nyata tanpa mengubah data atau warna. `refresh_grid()` memperbarui seluruh grid, sedangkan `refresh_cell(row, col)` memperbarui satu sel saja tanpa menggambar ulang seluruh grid. Method-method tersebut diperlukan agar App tidak mengakses state private Visualizer dan agar mode race, pemetaan klik grid, serta pembaruan sel saat drag tembok berjalan tanpa logika algoritma di UI.
- App tidak menyimpan status paused terpisah; `Visualizer.is_paused()` adalah satu-satunya sumber kebenaran agar tombol Pause/Resume tidak bisa desinkron.
- `StatsManager.record(algo, elapsed, size=0)`: parameter `size` opsional karena algoritma tidak menyimpan ukuran input; nilainya diisi App. Ini juga menjadi contoh overloading gaya Python bersama `export_csv(path=None)`.
- `RaceController` mendapat `step()`, `is_finished()`, `get_racers()`, dan `get_datasets()` agar Visualizer dapat menggambar balapan dari snapshot tanpa mengakses atribut private.
- `App.__canvas`: App membuat canvas lalu menyerahkannya ke Visualizer karena App perlu memasang binding klik kiri/kanan untuk menembok sel dan memindahkan Start/End.
- Fitur F5 — Drag Tembok: App menggunakan binding `<B1-Motion>` untuk menambahkan tembok dengan drag tombol kiri mouse dan `<B3-Motion>` untuk menghapus tembok dengan drag tombol kanan mouse. Kedua aksi menggunakan handler `__on_canvas_drag(event, adding_wall)`. Handler `__on_canvas_release(event)` mengakhiri proses drag ketika tombol mouse dilepas.
- Atribut `App.__last_cell` menyimpan koordinat sel terakhir yang diproses agar satu sel tidak diproses berulang kali selama drag. Atribut `App.__drag_changed` mencatat apakah ada perubahan tembok selama proses drag.
- Sel Start dan End tidak boleh diubah menjadi tembok atau dihapus melalui proses drag. Mode pemindahan Start dan End tetap menggunakan klik mouse, bukan drag.
- Saat drag mengubah sel, App menggunakan `Visualizer.refresh_cell(row, col)` agar hanya sel yang berubah yang digambar ulang. Jika terdapat hasil pencarian sebelumnya, hasil tersebut dibersihkan dan grid diperbarui sebelum perubahan tembok dilanjutkan.
- Statistik dan petunjuk diperbarui setelah proses drag selesai, bukan setiap kali mouse bergerak melewati satu sel.

Catatan perilaku: Mode Race hanya mendukung algoritma sorting karena `start_race(data: list)` memberi setiap racer salinan list. Tombol Race menampilkan dialog pemilihan 2-3 algoritma. Animasi tetap memakai `root.after` tanpa `time.sleep`/thread; `elapsed` diukur dari total waktu `next()` memakai `time.perf_counter()`.

**F1 — Highlight kode saat animasi**

- Setiap algoritma menyediakan potongan kode melalui `get_code_lines()`. Method `get_line_for(event)` mengembalikan indeks baris mulai dari 0 berdasarkan `_LINE_BY_EVENT`, atau `None` jika event tidak dipetakan.
- `Visualizer` memanggil callback yang didaftarkan melalui `set_on_event()` setelah event digambar. `App` meneruskan indeks baris dari algoritma aktif ke `CodePanel`.
- `CodePanel` menampilkan kode bernomor dalam widget `tkinter.Text` yang hanya bisa dibaca. Sorotan bertahan saat Pause dan hilang saat animasi selesai atau direset. Kode berubah saat mode atau algoritma diganti. Saat Race, panel menampilkan pesan bahwa kode tidak ditampilkan.
- `tests/test_info_algoritma.py` memeriksa potongan kode dan indeks sorotan pada lima algoritma sorting dan empat algoritma pathfinding.

**F6 — Info kompleksitas algoritma**

- Algorithm mendefinisikan get_complexity() dengan kunci best, average, worst, dan space, serta get_description() untuk deskripsi singkat.
- App menggunakan kedua method algoritma aktif untuk memperbarui label di bawah toolbar ketika algoritma atau mode berubah.
- Kompleksitas pathfinding menggunakan batas atas sesuai struktur data pada grid empat arah. V adalah jumlah sel dan E adalah jumlah sisi.

**F3 — Tembok Acak**

- `Grid.randomize_walls(density=0.25, rng=None)` membuat tembok secara acak berdasarkan tingkat kepadatan yang dipilih.
- Nilai `density` harus berada pada rentang 0 sampai 0.5. Nilai di luar rentang tersebut menghasilkan `ValueError`.
- Posisi Start dan End selalu dilindungi agar tidak berubah menjadi tembok.
- Sebelum membuat pola baru, method membersihkan hasil pencarian dan tembok sebelumnya.
- Parameter `rng` bersifat opsional dan digunakan untuk menghasilkan pola yang dapat direproduksi saat pengujian.
- App menyediakan tombol Tembok Acak dan slider kepadatan 10%–40% yang hanya aktif pada mode Pathfinding ketika animasi tidak berjalan.
- Setelah tembok dibuat, `Visualizer.refresh_grid()` memperbarui tampilan, kemudian statistik dan petunjuk diperbarui.
- Pengujian fitur terdapat di `tests/test_grid.py`.

**F4 — Slider Jumlah Data**

- App memiliki atribut private `__data_size` untuk menyimpan jumlah data sorting yang sedang dipilih.
- Jumlah data minimum adalah 10, maksimum 80, dan nilai awal 30.
- App menyediakan slider horizontal **Jumlah Data** dengan rentang 10–80 dan label yang menampilkan jumlah data saat ini.
- Slider hanya aktif ketika mode Sorting dipilih dan animasi tidak sedang berjalan. Pada mode Pathfinding, slider dinonaktifkan.
- Ketika nilai slider berubah menjadi jumlah data yang berbeda, App memperbarui `__data_size`, membuat data acak baru melalui `__prepare_data()`, mereset statistik algoritma aktif, dan menggambar ulang batang.
- `__prepare_data()` menggunakan `__data_size` sebagai jumlah elemen, bukan angka tetap. Dengan demikian, fitur Shuffle dan Mode Race menggunakan jumlah data yang sedang dipilih.
- Perubahan slider yang menghasilkan jumlah data integer yang sama tidak memicu pembuatan ulang data atau penggambaran ulang.
- Semua racer pada Mode Race menggunakan data yang sama jumlahnya dengan pilihan slider saat Race dijalankan.
- Tampilan batang menyesuaikan jumlah elemen hingga 80 agar data tetap dapat dibaca.
- Jika jumlah data lebih dari 60, App menampilkan petunjuk bahwa algoritma sorting dengan kompleksitas O(n²), seperti Bubble Sort, Selection Sort, dan Insertion Sort, dapat berjalan lebih lambat.
- Perubahan jumlah data mereset statistik algoritma aktif, tetapi tidak menghapus riwayat statistik yang sudah tersimpan.
- Class diagram diperbarui dengan atribut `__data_size`, widget slider dan label jumlah data, serta method `__on_data_size_change(value)`.

**F2 — Dark Mode**

- Sistem tema menggunakan kelas abstrak `Theme` sebagai dasar untuk `LightTheme` dan `DarkTheme`.
- Setiap tema menyediakan palet warna melalui method `_palette()`, mengambil warna berdasarkan peran melalui `get_color(role)`, dan menyediakan nama tema melalui `get_name()`.
- Method `get_color(role)` menghasilkan `KeyError` dengan pesan yang jelas jika peran warna tidak ditemukan.
- `Visualizer` menggunakan objek `Theme` melalui method `set_theme(theme)` untuk mengatur warna canvas, grid, batang sorting, informasi Race, dan pesan hasil pencarian.
- `ArrayBar` tetap tidak bergantung pada tkinter. Warna batang diberikan oleh `Visualizer` melalui `set_color()`.
- App menyediakan tombol **Mode Gelap** dan **Mode Terang** untuk mengganti tema. Penggantian tema hanya dapat dilakukan ketika animasi tidak berjalan.
- Perubahan tema diterapkan pada widget Tkinter, termasuk toolbar, canvas, panel kode, teks, dan dialog pemilihan algoritma Race.
- Tema awal aplikasi adalah Light Mode. Penggantian tema tidak mengubah data, algoritma aktif, maupun hasil pengurutan.
- Pengujian tema terdapat di `tests/test_grid_dan_tema.py`, meliputi kelengkapan peran warna dan penanganan peran warna yang tidak dikenal.
- Class diagram diperbarui dengan kelas `Theme`, `LightTheme`, `DarkTheme`, serta relasinya dengan `App`, `Visualizer`, dan `CodePanel`.