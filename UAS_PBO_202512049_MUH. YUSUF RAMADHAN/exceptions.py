class KatalogError(Exception):
    """Base exception untuk semua kesalahan bisnis pada Sistem Kasir & Katalog UMKM."""
    pass


class InputKosongError(KatalogError):
    """Dipicu jika ada input wajib (seperti nama produk atau detail khusus) yang kosong."""
    def __init__(self, pesan="Input tidak boleh kosong!"):
        super().__init__(pesan)


class HargaTidakValidError(KatalogError):
    """Dipicu jika harga produk bernilai nol atau negatif."""
    def __init__(self, pesan="Harga produk harus lebih besar dari Rp 0!"):
        super().__init__(pesan)


class StokTidakValidError(KatalogError):
    """Dipicu jika stok produk bernilai negatif."""
    def __init__(self, pesan="Stok produk tidak boleh bernilai negatif!"):
        super().__init__(pesan)


class DataTidakDitemukanError(KatalogError):
    """Dipicu jika ID produk yang dicari/diubah/dihapus tidak ada di database."""
    def __init__(self, pesan="Data produk tidak ditemukan di database!"):
        super().__init__(pesan)