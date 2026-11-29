"""Konfigurasi: aturan & jenis penipuan (dipisah dari logika)."""
from .models import Rule

RULES = [
    Rule(r"bit\.ly|tinyurl|s\.id|cutt\.ly|\.xyz|\.top", 20, "ada tautan pendek/mencurigakan"),
    Rule(r"\b(segera|sekarang juga|24 jam|diblokir|buruan)\b", 15, "bahasa mendesak"),
    Rule(r"\b(transfer|kirim uang|top up)\b", 15, "minta transfer uang"),
    Rule(r"\b(otp|password|kode verifikasi)\b", 20, "minta data sensitif"),
    Rule(r"\b(selamat|anda menang|hadiah|undian)\b", 15, "mengaku menang hadiah"),
    Rule(r"\b(bank|bri|bca|mandiri|bni|petugas)\b", 10, "mengaku dari bank/instansi"),
    Rule(r"\b(pinjaman|tanpa jaminan|cair|bunga)\b", 10, "tawaran pinjaman cepat"),
]

TYPES = {
    "Phishing": ["verifikasi", "diblokir", "otp", "password", "login"],
    "Hadiah palsu": ["selamat", "menang", "hadiah", "undian", "klaim"],
    "Pinjol": ["pinjaman", "cair", "tanpa jaminan", "bunga"],
    "Impersonasi": ["mama", "papa", "nomor baru", "petugas", "bank", "transfer"],
}

SUSPICIOUS_THRESHOLD = 40  # skor minimal agar jenis penipuan ditampilkan
