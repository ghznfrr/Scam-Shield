"""Hierarki exception khusus aplikasi (Exception)."""


class SpamGuardError(Exception):
    """Base exception untuk semua error di aplikasi ini."""


class DataLoadError(SpamGuardError):
    """Dataset tidak ditemukan / formatnya salah."""


class ModelNotTrainedError(SpamGuardError):
    """Detektor ML dipakai sebelum dilatih."""


class InvalidMessageError(SpamGuardError):
    """Pesan kosong atau bukan string."""


class StorageError(SpamGuardError):
    """Gagal menulis/membaca file riwayat."""
