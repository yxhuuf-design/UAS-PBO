from abc import ABC, abstractmethod
from exceptions import InputKosongError, HargaTidakValidError, StokTidakValidError


class Produk(ABC):
    """Abstract Base Class untuk seluruh produk di katalog UMKM."""

    def __init__(self, nama: str, harga: float, stok: int, id_produk: int = None):
        self._id_produk = id_produk
        self.nama = nama      # Memanggil setter untuk validasi
        self.harga = harga    # Memanggil setter untuk validasi
        self.stok = stok      # Memanggil setter untuk validasi

    # --- Getter & Setter (Encapsulation) ---
    @property
    def id_produk(self):
        return self._id_produk

    @id_produk.setter
    def id_produk(self, value):
        self._id_produk = value

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, value: str):
        if not value or not str(value).strip():
            raise InputKosongError("Nama produk tidak boleh kosong!")
        self._nama = str(value).strip()

    @property
    def harga(self):
        return self._harga

    @harga.setter
    def harga(self, value: float):
        if value <= 0:
            raise HargaTidakValidError("Harga produk harus lebih besar dari Rp 0!")
        self._harga = float(value)

    @property
    def stok(self):
        return self._stok

    @stok.setter
    def stok(self, value: int):
        if value < 0:
            raise StokTidakValidError("Stok produk tidak boleh bernilai negatif!")
        self._stok = int(value)

    # --- Abstract Methods (Abstraction) ---
    @abstractmethod
    def hitung_harga_akhir(self) -> float:
        """Menghitung harga akhir sesuai kategori produk (pajak/diskon)."""
        pass

    @abstractmethod
    def get_kategori(self) -> str:
        """Mengembalikan nama kategori produk."""
        pass

    @abstractmethod
    def get_info_tambahan(self) -> str:
        """Mengembalikan atribut spesifik dari subclass."""
        pass

    # --- Dunder Method ---
    def __str__(self) -> str:
        return (
            f"[{self.get_kategori()}] {self.nama} | "
            f"Harga: Rp{self.harga:,.0f} | Akhir: Rp{self.hitung_harga_akhir():,.0f} | "
            f"Stok: {self.stok}"
        )


class MakananMinuman(Produk):
    """Subclass 1: Produk Makanan atau Minuman (kena PPN 10%)."""

    def __init__(self, nama: str, harga: float, stok: int, tgl_kadaluarsa: str, id_produk: int = None):
        super().__init__(nama, harga, stok, id_produk)
        self.tgl_kadaluarsa = tgl_kadaluarsa

    @property
    def tgl_kadaluarsa(self):
        return self._tgl_kadaluarsa

    @tgl_kadaluarsa.setter
    def tgl_kadaluarsa(self, value: str):
        if not value or not str(value).strip():
            raise InputKosongError("Tanggal kadaluarsa wajib diisi untuk Makanan/Minuman!")
        self._tgl_kadaluarsa = str(value).strip()

    def get_kategori(self) -> str:
        return "Makanan/Minuman"

    def hitung_harga_akhir(self) -> float:
        # Polymorphism: Makanan/Minuman dikenakan PPN 10%
        return self.harga * 1.10

    def get_info_tambahan(self) -> str:
        return f"Exp: {self.tgl_kadaluarsa}"


class ProdukKemasan(Produk):
    """Subclass 2: Produk Kemasan (diskon 5% jika stok >= 10)."""

    def __init__(self, nama: str, harga: float, stok: int, merek: str, id_produk: int = None):
        super().__init__(nama, harga, stok, id_produk)
        self.merek = merek

    @property
    def merek(self):
        return self._merek

    @merek.setter
    def merek(self, value: str):
        if not value or not str(value).strip():
            raise InputKosongError("Merek wajib diisi untuk Produk Kemasan!")
        self._merek = str(value).strip()

    def get_kategori(self) -> str:
        return "Produk Kemasan"

    def hitung_harga_akhir(self) -> float:
        # Polymorphism: Diskon 5% jika stok tersedia >= 10 pcs
        if self.stok >= 10:
            return self.harga * 0.95
        return self.harga

    def get_info_tambahan(self) -> str:
        return f"Merek: {self.merek}"