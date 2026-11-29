"""Integrasi antar-class lewat composition.

SpamAnalyzer *memiliki* detektor, classifier, dan store (has-a),
bukan mewarisi dari mereka.
"""
from .classifier import ScamTypeClassifier
from .config import SUSPICIOUS_THRESHOLD
from .detectors import BaseDetector
from .models import AnalysisResult
from .storage import HistoryStore


class SpamAnalyzer:
    def __init__(self, detectors: list[BaseDetector],
                 classifier: ScamTypeClassifier, store: HistoryStore | None = None):
        self._detectors = detectors
        self._classifier = classifier
        self._store = store

    def analyze(self, message: str) -> AnalysisResult:
        score, reasons = 0, []
        for d in self._detectors:          # polymorphism: tipe detektor tak penting
            res = d.analyze(message)
            score += res.score
            reasons += res.reasons
        score = min(100, score)

        scam_type = "-"
        if score >= SUSPICIOUS_THRESHOLD:
            scam_type = self._classifier.classify(message)

        result = AnalysisResult(message.strip(), score, scam_type, reasons)
        if self._store:
            self._store.save(result)
        return result
