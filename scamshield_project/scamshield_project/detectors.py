"""Abstraction, inheritance, polymorphism, encapsulation.

BaseDetector = abstract class + abstract method.
RuleBasedDetector & MLDetector = turunan; keduanya dipanggil lewat
interface yang sama (analyze) tetapi perilakunya berbeda (polymorphism).
"""
import re
from abc import ABC, abstractmethod

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

from .exceptions import DataLoadError, InvalidMessageError, ModelNotTrainedError
from .models import DetectionResult, Rule


class BaseDetector(ABC):
    """Kontrak untuk semua detektor (abstraction)."""

    def __init__(self, name: str, max_points: int):
        self._name = name              # protected: dibaca lewat property
        self._max_points = max_points

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def analyze(self, message: str) -> DetectionResult:
        """Wajib diimplementasikan subclass."""

    def _validate(self, message: str) -> str:
        """Helper bersama (diwariskan ke semua subclass)."""
        if not isinstance(message, str) or not message.strip():
            raise InvalidMessageError("Pesan tidak boleh kosong.")
        return message.strip()

    def _cap(self, score: int) -> int:
        return min(self._max_points, score)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self._name!r})"


class RuleBasedDetector(BaseDetector):
    """Deteksi berdasarkan daftar Rule (regex)."""

    def __init__(self, rules: list[Rule]):
        super().__init__("Aturan regex", max_points=100)
        self.__rules = list(rules)     # private (name mangling)

    def analyze(self, message: str) -> DetectionResult:
        text = self._validate(message).lower()
        result = DetectionResult()
        for rule in self.__rules:
            if re.search(rule.pattern, text):
                result.score += rule.points
                result.reasons.append(rule.reason)
        result.score = self._cap(result.score)
        return result


class MLDetector(BaseDetector):
    """Deteksi berbasis TF-IDF + KNN yang dilatih dari dataset CSV."""

    THRESHOLD = 0.6

    def __init__(self, weight: int = 40, n_neighbors: int = 5):
        super().__init__("Model KNN", max_points=weight)
        self._weight = weight
        self._pipeline = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=2),
            KNeighborsClassifier(n_neighbors=n_neighbors, metric="cosine"),
        )
        self._trained = False
        self._accuracy: float | None = None

    @property
    def is_trained(self) -> bool:
        return self._trained

    @property
    def accuracy(self) -> float | None:
        return self._accuracy

    def train(self, csv_path: str) -> float:
        """Latih model dari CSV; kembalikan akurasi data uji."""
        try:
            df = pd.read_csv(csv_path).dropna(subset=["text"])
            y = (df["spam_ham_label"] == "spam").astype(int)
        except FileNotFoundError as e:
            raise DataLoadError(f"File dataset tidak ditemukan: {csv_path}") from e
        except KeyError as e:
            raise DataLoadError(f"Kolom dataset tidak ada: {e}") from e

        X_tr, X_te, y_tr, y_te = train_test_split(
            df["text"], y, test_size=0.2, random_state=42
        )
        self._pipeline.fit(X_tr, y_tr)
        self._trained = True
        self._accuracy = self._pipeline.score(X_te, y_te)
        return self._accuracy

    def analyze(self, message: str) -> DetectionResult:
        if not self._trained:
            raise ModelNotTrainedError("Panggil train() sebelum analyze().")
        text = self._validate(message)
        prob = self._pipeline.predict_proba([text])[0][1]
        result = DetectionResult(score=self._cap(round(prob * self._weight)))
        if prob > self.THRESHOLD:
            result.reasons.append(f"mirip pesan spam di dataset ({prob:.0%})")
        return result
