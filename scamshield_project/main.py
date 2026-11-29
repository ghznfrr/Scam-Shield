"""Entry point CLI: merakit semua class."""
from spamguard import (HistoryStore, MLDetector, RuleBasedDetector,
                       ScamTypeClassifier, SpamAnalyzer, SpamGuardError)
from spamguard.config import RULES, TYPES

DATASET = "combined_sms_spam_ham.csv"


def build_analyzer() -> SpamAnalyzer:
    ml = MLDetector()
    acc = ml.train(DATASET)
    print(f"Akurasi model: {acc:.1%}\n")
    return SpamAnalyzer(
        detectors=[RuleBasedDetector(RULES), ml],
        classifier=ScamTypeClassifier(TYPES),
        store=HistoryStore("riwayat.csv"),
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
