"""Entry point CLI: merakit semua class."""
from pathlib import Path

from scamshield_project import (HistoryStore, MLDetector, RuleBasedDetector,
                                ScamTypeClassifier, SpamAnalyzer, SpamGuardError)
from scamshield_project.config import RULES, TYPES

BASE_DIR = Path(__file__).resolve().parent
DATASET = BASE_DIR / "combined_sms_spam_ham.csv"
HISTORY = BASE_DIR / "riwayat.csv"


def build_analyzer() -> SpamAnalyzer:
    ml = MLDetector()
    acc = ml.train(DATASET)
    print(f"Akurasi model: {acc:.1%}\n")
    return SpamAnalyzer(
        detectors=[RuleBasedDetector(RULES), ml],
        classifier=ScamTypeClassifier(TYPES),
        store=HistoryStore(HISTORY),
    )


def main() -> None:
    try:
        analyzer = build_analyzer()
    except SpamGuardError as e:
        print(f"Error: {e}")
        return

    print('Ketik "keluar" untuk berhenti.')
    while True:
        pesan = input("Tempel pesan: ").strip()
        if pesan.lower() == "keluar":
            break
        if not pesan:
            continue
        try:
            print(analyzer.analyze(pesan))
        except SpamGuardError as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()
