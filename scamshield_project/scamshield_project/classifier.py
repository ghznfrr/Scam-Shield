"""Klasifikasi jenis penipuan berdasarkan kata kunci."""


class ScamTypeClassifier:
    def __init__(self, types: dict[str, list[str]]):
        self.__types = types

    def classify(self, message: str) -> str:
        text = message.lower()
        hits = {t: sum(k in text for k in kws) for t, kws in self.__types.items()}
        best = max(hits, key=hits.get)
        return best if hits[best] > 0 else "Tidak diketahui"
