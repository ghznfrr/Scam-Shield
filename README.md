# ScamShield
hgfhgfhgfh wawaawawaw
**ScamShield** adalah aplikasi berbasis Python (antarmuka terminal/CLI) yang membantu masyarakat umum menilai apakah sebuah pesan WhatsApp atau SMS merupakan penipuan.

Pengguna menempelkan teks pesan, lalu aplikasi memberikan **skor risiko 0-100**, **status** (Aman / Waspada / Bahaya), **jenis penipuan**, dan **alasan penilaiannya**. Setiap hasil juga disimpan ke file riwayat.

## Latar Belakang

Pesan penipuan lewat WhatsApp dan SMS (phishing, pinjol ilegal, hadiah palsu, dan impersonasi) semakin meyakinkan sehingga orang awam sulit membedakannya dari pesan asli. ScamShield dibuat untuk membantu pengguna memeriksa pesan mencurigakan sebelum mereka mengklik tautan, mentransfer uang, atau membagikan data pribadi.

## Fitur

- **Input pesan teks.** Pengguna menempelkan pesan di terminal. Pesan kosong ditolak dengan pesan error yang jelas.
- **Deteksi berbasis aturan (regex).** Tujuh aturan mengenali pola umum penipuan: tautan pendek/mencurigakan, bahasa mendesak, permintaan transfer uang, permintaan data sensitif (OTP/password), klaim hadiah, mengaku dari bank/instansi, dan tawaran pinjaman cepat.
- **Klasifikasi TF-IDF + KNN.** Pesan diubah menjadi vektor TF-IDF (unigram dan bigram), lalu dibandingkan dengan dataset berlabel memakai K-Nearest Neighbors (k=5, jarak cosine). Hasilnya menyumbang hingga 40 poin pada skor akhir.
- **Skor risiko dan status.** Skor aturan dan skor KNN digabung (maksimum 100).
- **Jenis penipuan.** Untuk pesan dengan skor 40 ke atas, pesan dikelompokkan ke salah satu jenis: Phishing, Hadiah palsu, Pinjol, atau Impersonasi (atau "Tidak diketahui").
- **Penjelasan alasan.** Aturan yang aktif dan tingkat kemiripan dengan pesan spam di dataset ditampilkan sebagai alasan.
- **Riwayat pemeriksaan.** Setiap hasil dicatat ke `riwayat.csv` (waktu, pesan, skor, status, jenis, alasan).

### Tingkat Risiko

| Skor   | Status  |
|--------|---------|
| 0-39   | AMAN    |
| 40-69  | WASPADA |
| 70-100 | BAHAYA  |

## Cara Kerja Singkat

```
Pesan masuk
   │
   ▼
Validasi pesan
   │
   ├──► RuleBasedDetector : cocokkan aturan regex  ──┐
   │                                                  ├──► Skor gabungan (maks 100)
   └──► MLDetector        : TF-IDF + KNN (dataset) ──┘            │
                                                                  ▼
                                      ScamTypeClassifier (jika skor ≥ 40)
                                                                  │
                                                                  ▼
                              AnalysisResult → ditampilkan + disimpan ke riwayat.csv
```

## Struktur Proyek

```
scamshield/
├── main.py                      # entry point CLI, merangkai semua class
├── combined_sms_spam_ham.csv    # dataset pelatihan
├── riwayat.csv                  # dibuat otomatis saat aplikasi dipakai
└── spamguard/                   # package utama
    ├── __init__.py              # API publik package
    ├── exceptions.py            # hierarki exception khusus
    ├── models.py                # data class: Rule, DetectionResult, AnalysisResult, Status
    ├── detectors.py             # BaseDetector (abstract), RuleBasedDetector, MLDetector
    ├── classifier.py            # ScamTypeClassifier
    ├── config.py                # daftar aturan, jenis penipuan, dan ambang skor
    ├── storage.py               # HistoryStore (file handling CSV)
    └── analyzer.py              # SpamAnalyzer (integrasi antar-class)
```

## Penerapan Konsep OOP

| Konsep | Penerapan |
|--------|-----------|
| **Abstraction** | `BaseDetector(ABC)` mendefinisikan kontrak detektor lewat abstract method `analyze()`. |
| **Inheritance** | `RuleBasedDetector` dan `MLDetector` mewarisi `BaseDetector` beserta helper `_validate()` dan `_cap()`. |
| **Polymorphism** | `SpamAnalyzer` memanggil `analyze()` pada setiap detektor tanpa peduli jenisnya. Detektor baru cukup ditambahkan ke daftar. |
| **Encapsulation** | Atribut private/protected (`__rules`, `_pipeline`, `_trained`) dengan akses lewat `@property` (`name`, `is_trained`, `accuracy`). |
| **Abstract class / method** | `BaseDetector` dan `analyze()`. |
| **Data class** | `Rule` (frozen), `DetectionResult`, dan `AnalysisResult` (dengan property `status`). |
| **Composition** | `SpamAnalyzer` memiliki daftar detektor, `ScamTypeClassifier`, dan `HistoryStore`. |
| **Exception** | `SpamGuardError` dengan turunan `DataLoadError`, `ModelNotTrainedError`, `InvalidMessageError`, dan `StorageError`. |
| **Module / package** | Kode dipisah per tanggung jawab di dalam package `spamguard`. |
| **File handling** | `HistoryStore` membaca dan menulis `riwayat.csv`. `MLDetector` membaca dataset CSV. |
| **Integrasi antar-class** | `build_analyzer()` di `main.py` merangkai detektor, classifier, dan store ke dalam `SpamAnalyzer`. |

## Teknologi

- Python 3.10 atau lebih baru
- scikit-learn (TF-IDF dan KNN)
- pandas
- Modul bawaan Python: `csv`, `re`, `abc`, `dataclasses`, `pathlib`, `datetime`

## Instalasi

```bash
pip install pandas scikit-learn
```

## Menjalankan Aplikasi

Pastikan `combined_sms_spam_ham.csv` berada di folder yang sama dengan `main.py`, lalu jalankan:

```bash
python main.py
```

Tempel pesan yang ingin diperiksa, lalu tekan Enter. Ketik `keluar` untuk berhenti.

Contoh keluaran:

```
Akurasi model: 97.3%

Tempel pesan: Selamat anda menang hadiah! transfer segera, klaim di bit.ly/abc
Pesan : Selamat anda menang hadiah! transfer segera, klaim di bit.ly/abc
Skor  : 100/100 (BAHAYA) | Jenis: Hadiah palsu
  - ada tautan pendek/mencurigakan
  - bahasa mendesak
  - minta transfer uang
  - mengaku menang hadiah
  - mirip pesan spam di dataset (100%)
```

## Dataset

Model dilatih dari `combined_sms_spam_ham.csv` (kolom `text`, `category`, `spam_ham_label`, `source`, `language`) yang menggabungkan:

- **SMS Spam Collection** (UCI) untuk pesan berbahasa Inggris.
- **dataset_sms_spam_v2** (agtbaskara) untuk pesan berbahasa Indonesia.

Data dibagi 80% latih dan 20% uji. Akurasi pada data uji sekitar 97%.

## Batasan

- ScamShield adalah alat bantu, bukan jaminan. Hasil analisis bisa keliru, terutama untuk pola penipuan baru yang belum ada di dataset.
- Aplikasi hanya menganalisis teks yang ditempel pengguna. Aplikasi tidak membaca WhatsApp atau SMS secara otomatis.
- Dataset didominasi pesan promo dan spam operator, sehingga model KNN lebih peka terhadap pola tersebut daripada penipuan yang menyamar sebagai pesan pribadi.
- Jika ragu, hubungi langsung lembaga terkait lewat kanal resmi, dan jangan membalas atau mengklik tautan dari pesan tersebut.

## Pengembangan Selanjutnya

- Daftar hitam dan daftar putih domain (termasuk impor/ekspor `.txt` dan deteksi domain yang mirip).
- Deteksi nomor rekening dan nomor telepon di dalam pesan.
- Menampilkan tiga pesan paling mirip dari dataset beserta tingkat kemiripannya.
- Panduan tindakan sesuai jenis penipuan dan tingkat risiko.
- Perbandingan metode (aturan, KNN, gabungan) dengan precision dan recall, serta statistik riwayat.
- Penyimpanan riwayat ke SQLite dan antarmuka desktop (GUI).
- Menambah contoh penipuan berbahasa Indonesia ke dataset dan fitur koreksi hasil oleh pengguna.
