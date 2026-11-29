"""Data class: objek pembawa data (tanpa logika bisnis berat)."""
from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    AMAN = "AMAN"
    WASPADA = "WASPADA"
    BAHAYA = "BAHAYA"


@dataclass(frozen=True)
class Rule:
    """Satu aturan regex: immutable karena aturan tidak boleh berubah saat runtime."""
    pattern: str
    points: int
    reason: str


@dataclass
class DetectionResult:
    """Hasil dari SATU detektor."""
    score: int = 0
    reasons: list[str] = field(default_factory=list)


@dataclass
class AnalysisResult:
    """Hasil akhir gabungan semua detektor + klasifikasi jenis."""
    message: str
    score: int
    scam_type: str
    reasons: list[str] = field(default_factory=list)

    @property
    def status(self) -> Status:
        if self.score < 40:
            return Status.AMAN
        return Status.WASPADA if self.score < 70 else Status.BAHAYA

    def __str__(self) -> str:
        lines = [
            f"Pesan : {self.message}",
            f"Skor  : {self.score}/100 ({self.status.value}) | Jenis: {self.scam_type}",
        ]
        lines += [f"  - {r}" for r in self.reasons]
        return "\n".join(lines) + "\n"
