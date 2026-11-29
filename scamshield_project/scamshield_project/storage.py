"""File handling: simpan & baca riwayat analisis (CSV)."""
import csv
from datetime import datetime
from pathlib import Path

from .exceptions import StorageError
from .models import AnalysisResult


class HistoryStore:
    FIELDS = ["waktu", "pesan", "skor", "status", "jenis", "alasan"]

    def __init__(self, path: str = "riwayat.csv"):
        self._path = Path(path)

    def save(self, r: AnalysisResult) -> None:
        try:
            new_file = not self._path.exists()
            with self._path.open("a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=self.FIELDS)
                if new_file:
                    w.writeheader()
                w.writerow({
                    "waktu": datetime.now().isoformat(timespec="seconds"),
                    "pesan": r.message, "skor": r.score,
                    "status": r.status.value, "jenis": r.scam_type,
                    "alasan": "; ".join(r.reasons),
                })
        except OSError as e:
            raise StorageError(f"Gagal menulis riwayat: {e}") from e

    def load(self) -> list[dict]:
        if not self._path.exists():
            return []
        try:
            with self._path.open(newline="", encoding="utf-8") as f:
                return list(csv.DictReader(f))
        except OSError as e:
            raise StorageError(f"Gagal membaca riwayat: {e}") from e
