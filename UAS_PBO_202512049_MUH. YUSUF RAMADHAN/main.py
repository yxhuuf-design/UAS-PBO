import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager
from models import Produk, MakananMinuman, ProdukKemasan
from exceptions import KatalogError, InputKosongError, DataTidakDitemukanError


class AplikasiGUI(tk.Tk):
    """Antarmuka GUI Tkinter berbasis objek untuk Sistem Kasir & Katalog UMKM."""

    def __init__(self):
        super().__init__()
        self.title("Sistem Kasir & Katalog UMKM - PBO")
        self.geometry("920x600")
        self.resizable(True, True)

        self.db = DatabaseManager()
        self.daftar_produk: list[Produk] = []  # Collections of objects di memori
        self.selected_id: int | None = None

        self._buat_widget()
        self.muat_data()

    def _buat_widget(self):
        # Judul
        judul = tk.Label(
            self,
            text="Sistem Kasir & Katalog UMKM",
            font=("Segoe UI", 16, "bold"),
            pady=10
        )
        judul.pack()

        # Frame Form Input
        frame_form = tk.LabelFrame(self, text="Form Data Produk", padx=15, pady=10)
        frame_form.pack(fill="x", padx=20, pady=5)

        # Baris 0: Kategori & Nama
        tk.Label(frame_form, text="Kategori:").grid(row=0, column=0, sticky="w", pady=5)
        self.var_kategori = tk.StringVar(value="Makanan/Minuman")
        self.combo_kategori = ttk.Combobox(
            frame_form,
            textvariable=self.var_kategori,
            values=["Makanan/Minuman", "Produk Kemasan"],
            state="readonly",
            width=25
        )
        self.combo_kategori.grid(row=0, column=1, padx=10, pady=5, sticky="w")
        self.combo_kategori.bind("<<ComboboxSelected>>", self._ubah_label_info)

        tk.Label(frame_form, text="Nama Produk:").grid(row=0, column=2, sticky="w", padx=(20, 0))
        self.entry_nama = tk.Entry(frame_form, width=30)
        self.entry_nama.grid(row=0, column=3, padx=10, pady=5)

        # Baris 1: Harga & Stok
        tk.Label(frame_form, text="Harga Dasar (Rp):").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_harga = tk.Entry(frame_form, width=28)
        self.entry_harga.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        tk.Label(frame_form, text="Stok:").grid(row=1, column=2, sticky="w", padx=(20, 0))
        self.entry_stok = tk.Entry(frame_form, width=30)
        self.entry_stok.grid(row=1, column=3, padx=10, pady=5)

        # Baris 2: Info Tambahan (Dinamis sesuai kategori)
        self.label_info = tk.Label(frame_form, text="Tgl Kadaluarsa:")
        self.label_info.grid(row=2, column=0, sticky="w", pady=5)
        self.entry_info = tk.Entry(frame_form, width=28)
        self.entry_info.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        # Keterangan Aturan Harga
        lbl_aturan = tk.Label(
            frame_form,
            text="*Makanan/Minuman: +PPN 10% | Produk Kemasan: Diskon 5% jika stok >= 10",
            font=("Segoe UI", 8, "italic"),
            fg="#555"
        )
        lbl_aturan.grid(row=2, column=2, columnspan=2, sticky="w", padx=(20, 0))

        # Frame Tombol Aksi
        frame_tombol = tk.Frame(self, pady=10)
        frame_tombol.pack()

        tk.Button(frame_tombol, text="Tambah", width=14, bg="#2e7d32", fg="white", command=self.tambah_data).pack(side="left", padx=6)
        tk.Button(frame_tombol, text="Ubah", width=14, bg="#1565c0", fg="white", command=self.ubah_data).pack(side="left", padx=6)
        tk.Button(frame_tombol, text="Hapus", width=14, bg="#c62828", fg="white", command=self.hapus_data).pack(side="left", padx=6)
        tk.Button(frame_tombol, text="Bersihkan", width=14, command=self.bersihkan_form).pack(side="left", padx=6)

        # Frame Tabel Treeview
        frame_tabel = tk.LabelFrame(self, text="Daftar Produk (Katalog)", padx=10, pady=10)
        frame_tabel.pack(fill="both", expand=True, padx=20, pady=5)

        kolom = ("id", "kategori", "nama", "harga", "harga_akhir", "stok", "info")
        self.tree = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=12)

        self.tree.heading("id", text="ID")
        self.tree.heading("kategori", text="Kategori")
        self.tree.heading("nama", text="Nama Produk")
        self.tree.heading("harga", text="Harga Dasar")
        self.tree.heading("harga_akhir", text="Harga Akhir")
        self.tree.heading("stok", text="Stok")
        self.tree.heading("info", text="Info Tambahan")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("kategori", width=130, anchor="center")
        self.tree.column("nama", width=190)
        self.tree.column("harga", width=110, anchor="e")
        self.tree.column("harga_akhir", width=110, anchor="e")
        self.tree.column("stok", width=65, anchor="center")
        self.tree.column("info", width=180)

        scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.pilih_baris)

        # Status Bar
        self.status_var = tk.StringVar(value="Status: Siap")
        status_bar = tk.Label(self, textvariable=self.status_var, bd=1, relief="sunken", anchor="w", padx=10)
        status_bar.pack(side="bottom", fill="x")

    def _ubah_label_info(self, event=None):
        if self.var_kategori.get() == "Makanan/Minuman":
            self.label_info.config(text="Tgl Kadaluarsa:")
        else:
            self.label_info.config(text="Merek:")

    def _buat_objek_dari_form(self, id_produk: int = None) -> Produk:
        """Membaca form dan membuat instance subclass Produk (MakananMinuman / ProdukKemasan)."""
        kategori = self.var_kategori.get()
        nama = self.entry_nama.get()
        harga_str = self.entry_harga.get().strip()
        stok_str = self.entry_stok.get().strip()
        info = self.entry_info.get()

        if not harga_str or not stok_str:
            raise InputKosongError("Harga dan stok tidak boleh kosong!")

        try:
            harga = float(harga_str)
            stok = int(stok_str)
        except ValueError:
            raise KatalogError("Harga harus berupa angka dan stok harus berupa bilangan bulat!")

        if kategori == "Makanan/Minuman":
            return MakananMinuman(nama, harga, stok, info, id_produk=id_produk)
        return ProdukKemasan(nama, harga, stok, info, id_produk=id_produk)

    def muat_data(self):
        """Memuat seluruh data dari SQLite ke list of objects dan menampilkannya di Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.daftar_produk = self.db.ambil_semua_produk()

        for produk in self.daftar_produk:
            self.tree.insert("", "end", values=(
                produk.id_produk,
                produk.get_kategori(),
                produk.nama,
                f"Rp {produk.harga:,.0f}",
                f"Rp {produk.hitung_harga_akhir():,.0f}",
                produk.stok,
                produk.get_info_tambahan()
            ))

        self.status_var.set(f"Status: Menampilkan {len(self.daftar_produk)} produk dari database.")

    def tambah_data(self):
        """Menambah produk baru menggunakan blok try-except-else-finally."""
        try:
            produk = self._buat_objek_dari_form()
            self.db.tambah_produk(produk)
        except KatalogError as e:
            messagebox.showwarning("Validasi Gagal", str(e))
            self.status_var.set(f"Status: Gagal menambah - {e}")
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
            self.status_var.set("Status: Terjadi kesalahan sistem.")
        else:
            messagebox.showinfo("Sukses", f"Produk berhasil ditambahkan!\n\n{produk}")
            self.bersihkan_form()
            self.muat_data()
        finally:
            print("Proses tambah_data selesai dijalankan.")

    def pilih_baris(self, event=None):
        """Mengisi form saat baris tabel diklik."""
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0])
        id_terpilih = int(item["values"][0])

        # Cari objek yang sesuai di list of objects (self.daftar_produk)
        for produk in self.daftar_produk:
            if produk.id_produk == id_terpilih:
                self.selected_id = produk.id_produk
                self.var_kategori.set(produk.get_kategori())
                self._ubah_label_info()

                self.entry_nama.delete(0, "end")
                self.entry_nama.insert(0, produk.nama)

                self.entry_harga.delete(0, "end")
                self.entry_harga.insert(0, str(int(produk.harga)))

                self.entry_stok.delete(0, "end")
                self.entry_stok.insert(0, str(produk.stok))

                self.entry_info.delete(0, "end")
                if isinstance(produk, MakananMinuman):
                    self.entry_info.insert(0, produk.tgl_kadaluarsa)
                elif isinstance(produk, ProdukKemasan):
                    self.entry_info.insert(0, produk.merek)

                self.status_var.set(f"Status: Memilih produk ID {produk.id_produk} - {produk.nama}")
                break

    def ubah_data(self):
        """Mengubah data produk terpilih menggunakan blok try-except-else-finally."""
        try:
            if self.selected_id is None:
                raise DataTidakDitemukanError("Pilih produk di tabel terlebih dahulu sebelum mengubah!")
            produk = self._buat_objek_dari_form(id_produk=self.selected_id)
            self.db.ubah_produk(produk)
        except KatalogError as e:
            messagebox.showwarning("Validasi Gagal", str(e))
            self.status_var.set(f"Status: Gagal mengubah - {e}")
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
        else:
            messagebox.showinfo("Sukses", f"Data produk berhasil diperbarui!\n\n{produk}")
            self.bersihkan_form()
            self.muat_data()
        finally:
            print("Proses ubah_data selesai dijalankan.")

    def hapus_data(self):
        """Menghapus produk terpilih menggunakan blok try-except-else-finally."""
        try:
            if self.selected_id is None:
                raise DataTidakDitemukanError("Pilih produk di tabel terlebih dahulu sebelum menghapus!")
            konfirmasi = messagebox.askyesno("Konfirmasi Hapus", f"Yakin ingin menghapus produk ID {self.selected_id}?")
            if not konfirmasi:
                return
            self.db.hapus_produk(self.selected_id)
        except KatalogError as e:
            messagebox.showwarning("Gagal Menghapus", str(e))
            self.status_var.set(f"Status: Gagal menghapus - {e}")
        except Exception as e:
            messagebox.showerror("Error Sistem", f"Terjadi kesalahan: {e}")
        else:
            messagebox.showinfo("Sukses", "Produk berhasil dihapus dari database.")
            self.bersihkan_form()
            self.muat_data()
        finally:
            print("Proses hapus_data selesai dijalankan.")

    def bersihkan_form(self):
        self.selected_id = None
        self.entry_nama.delete(0, "end")
        self.entry_harga.delete(0, "end")
        self.entry_stok.delete(0, "end")
        self.entry_info.delete(0, "end")
        self.var_kategori.set("Makanan/Minuman")
        self._ubah_label_info()
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self.status_var.set("Status: Form dibersihkan.")


if __name__ == "__main__":
    app = AplikasiGUI()
    app.mainloop()