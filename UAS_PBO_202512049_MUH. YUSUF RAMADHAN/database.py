import sqlite3
from models import Produk, MakananMinuman, ProdukKemasan
from exceptions import DataTidakDitemukanError


class DatabaseManager:
    """Mengelola koneksi SQLite dan operasi CRUD untuk objek Produk."""

    def __init__(self, db_name: str = "katalog_umkm.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        """Membuat tabel produk jika belum ada."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS produk (
                    id_produk INTEGER PRIMARY KEY AUTOINCREMENT,
                    kategori TEXT NOT NULL,
                    nama TEXT NOT NULL,
                    harga REAL NOT NULL,
                    stok INTEGER NOT NULL,
                    info_tambahan TEXT NOT NULL
                )
            """)
            conn.commit()

    def tambah_produk(self, produk: Produk) -> int:
        """Menyimpan objek Produk baru ke database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if isinstance(produk, MakananMinuman):
                detail = produk.tgl_kadaluarsa
            elif isinstance(produk, ProdukKemasan):
                detail = produk.merek
            else:
                detail = produk.get_info_tambahan()

            cursor.execute("""
                INSERT INTO produk (kategori, nama, harga, stok, info_tambahan)
                VALUES (?, ?, ?, ?, ?)
            """, (
                produk.get_kategori(),
                produk.nama,
                produk.harga,
                produk.stok,
                detail
            ))
            conn.commit()
            return cursor.lastrowid

    def ambil_semua_produk(self) -> list[Produk]:
        """Mengambil seluruh data dari database dan mengembalikannya sebagai list of objects."""
        daftar_produk: list[Produk] = []

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_produk, kategori, nama, harga, stok, info_tambahan
                FROM produk
                ORDER BY id_produk ASC
            """)
            rows = cursor.fetchall()

            for row in rows:
                id_produk, kategori, nama, harga, stok, info_tambahan = row
                if kategori == "Makanan/Minuman":
                    obj = MakananMinuman(nama, harga, stok, info_tambahan, id_produk=id_produk)
                else:
                    obj = ProdukKemasan(nama, harga, stok, info_tambahan, id_produk=id_produk)
                daftar_produk.append(obj)

        return daftar_produk

    def ubah_produk(self, produk: Produk):
        """Memperbarui data produk berdasarkan id_produk."""
        if produk.id_produk is None:
            raise DataTidakDitemukanError("ID produk belum dipilih untuk diubah!")

        with self.get_connection() as conn:
            cursor = conn.cursor()
            if isinstance(produk, MakananMinuman):
                detail = produk.tgl_kadaluarsa
            elif isinstance(produk, ProdukKemasan):
                detail = produk.merek
            else:
                detail = produk.get_info_tambahan()

            cursor.execute("""
                UPDATE produk
                SET kategori = ?, nama = ?, harga = ?, stok = ?, info_tambahan = ?
                WHERE id_produk = ?
            """, (
                produk.get_kategori(),
                produk.nama,
                produk.harga,
                produk.stok,
                detail,
                produk.id_produk
            ))
            conn.commit()

            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(f"Produk dengan ID {produk.id_produk} tidak ditemukan!")

    def hapus_produk(self, id_produk: int):
        """Menghapus data produk berdasarkan id_produk."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM produk WHERE id_produk = ?", (id_produk,))
            conn.commit()

            if cursor.rowcount == 0:
                raise DataTidakDitemukanError(f"Produk dengan ID {id_produk} tidak ditemukan!")