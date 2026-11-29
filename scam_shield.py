import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

# 1. Latih model dari dataset
df = pd.read_csv("combined_sms_spam_ham.csv").dropna(subset=["text"])
y = (df["spam_ham_label"] == "spam").astype(int)
X_train, X_test, y_train, y_test = train_test_split(df["text"], y, test_size=0.2, random_state=42)

model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2), KNeighborsClassifier(n_neighbors=5, metric="cosine"))
model.fit(X_train, y_train)
print(f"Akurasi model: {model.score(X_test, y_test):.1%}\n")

# 2. Aturan sederhana: (pola regex, poin, alasan)
RULES = [
    (r"bit\.ly|tinyurl|s\.id|cutt\.ly|\.xyz|\.top", 20, "ada tautan pendek/mencurigakan"),
    (r"\b(segera|sekarang juga|24 jam|diblokir|buruan)\b", 15, "bahasa mendesak"),
    (r"\b(transfer|kirim uang|top up)\b", 15, "minta transfer uang"),
    (r"\b(otp|password|kode verifikasi)\b", 20, "minta data sensitif"),
    (r"\b(selamat|anda menang|hadiah|undian)\b", 15, "mengaku menang hadiah"),
    (r"\b(bank|bri|bca|mandiri|bni|petugas)\b", 10, "mengaku dari bank/instansi"),
    (r"\b(pinjaman|tanpa jaminan|cair|bunga)\b", 10, "tawaran pinjaman cepat"),
]

# 3. Jenis penipuan berdasarkan kata kunci
TYPES = {
    "Phishing": ["verifikasi", "diblokir", "otp", "password", "login"],
    "Hadiah palsu": ["selamat", "menang", "hadiah", "undian", "klaim"],
    "Pinjol": ["pinjaman", "cair", "tanpa jaminan", "bunga"],
    "Impersonasi": ["mama", "papa", "nomor baru", "petugas", "bank", "transfer"],
}


def cek(pesan):
    teks = pesan.lower()
    skor, alasan = 0, []
    for pola, poin, ket in RULES:
        if re.search(pola, teks):
            skor += poin
            alasan.append(ket)

    prob = model.predict_proba([pesan])[0][1]
    skor = min(100, skor + round(prob * 40))
    if prob > 0.6:
        alasan.append(f"mirip pesan spam di dataset ({prob:.0%})")

    jenis = "-"
    if skor >= 40:
        cocok = {j: sum(k in teks for k in kata) for j, kata in TYPES.items()}
        terbaik = max(cocok, key=cocok.get)
        jenis = terbaik if cocok[terbaik] > 0 else "Tidak diketahui"

    status = "AMAN" if skor < 40 else "WASPADA" if skor < 70 else "BAHAYA"
    print(f"Pesan : {pesan}")
    print(f"Skor  : {skor}/100 ({status}) | Jenis: {jenis}")
    for a in alasan:
        print(f"  - {a}")
    print()


# 4. Input dari user (ketik "keluar" untuk berhenti)
while True:
    pesan = input("Tempel pesan: ").strip()
    if pesan.lower() == "keluar":
        break
    if pesan:
        cek(pesan)