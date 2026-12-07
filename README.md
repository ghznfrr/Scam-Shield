# 🛡️ ScamShield

**ScamShield** adalah aplikasi deteksi penipuan digital berbasis AI (*Natural Language Processing*) dan aturan heuristik untuk membantu pengguna memeriksa pesan mencurigakan (WhatsApp, SMS, email), tautan (*link* phishing), serta reputasi nomor telepon ala GetContact sebelum mengklik, membalas, atau melakukan transfer.

---

## ✨ Fitur Utama

- **Deteksi Pesan Spam (`XLM-RoBERTa`)**: Menganalisis pola pesan spam multibahasa menggunakan model *transformer* dari Hugging Face.
- **Deteksi Penipuan / Scam**: Menggabungkan skor prediksi model teks dengan pendeteksian indikator manipulasi psikologis, urgensi (*"segera"*, *"24 jam"*, *"diblokir"*), dan permintaan data sensitif (*OTP*, *PIN*, *transfer*).
- **Deteksi Link Phishing (`URLBERT`)**: Mengekstrak URL dari pesan secara otomatis dan memeriksanya menggunakan model klasifikasi URL serta daftar *whitelist* (`domain_aman.txt`) dan *blacklist* (`domain_bahaya.txt`).
- **Cek Reputasi Nomor Telepon**: Menormalisasi format nomor Indonesia (`08...`, `+62...`, `62...`) dan mengecek tag kontak yang tersimpan di database lokal (`tags_nomor.json`), lengkap dengan fitur tambah tag baru.
- **Dual Interface (Web & Desktop)**:
  - **Web App (`app_streamlit.py`)**: Antarmuka responsif dengan kartu skor risiko, indikator visual 3 tingkat, contoh pesan siap uji, panduan darurat jika terlanjur tertipu, serta riwayat sesi yang dapat diunduh ke `.csv`.
  - **Desktop App (`app_gui.py`)**: Antarmuka desktop ringan berbasis Tkinter dengan pemrosesan *multi-threading* agar UI tetap responsif saat memuat model.

---

## 📂 Struktur Proyek

```text
scam-shield/
├── app_gui.py                  # Antarmuka desktop (Tkinter)
├── app_streamlit.py            # Antarmuka web (Streamlit)
├── main.py                     # Titik masuk utama untuk versi desktop
├── requirements.txt            # Daftar dependensi Python
├── data/
│   ├── domain_aman.txt         # Daftar domain tepercaya (whitelist)
│   ├── domain_bahaya.txt       # Daftar domain phishing/berbahaya (blacklist)
│   └── tags_nomor.json         # Database lokal tag nomor telepon
└── scamshield/
    ├── __init__.py
    ├── cek_nomor.py            # Normalisasi & pemeriksaan reputasi nomor
    ├── detektor_phishing.py    # Ekstraksi URL/HP & klasifikasi link phishing
    ├── detektor_scam.py        # Analisis indikator penipuan & urgensi
    ├── detektor_spam.py        # Klasifikasi teks spam berbasis Hugging Face
    ├── engine.py               # Koordinator utama yang menggabungkan seluruh detektor
    └── models.py               # Struktur data hasil deteksi (dataclass)
```

---

## 🚀 Instalasi & Cara Menjalankan

### 1. Clone Repositori
```bash
git clone https://github.com/username-kamu/Scam-Shield.git
cd Scam-Shield/scam-shield
```

### 2. Pasang Dependensi
Pastikan Python 3.10+ sudah terpasang, lalu instal paket yang dibutuhkan:
```bash
pip install transformers torch streamlit pandas
```
*(Disarankan untuk menambahkan `streamlit` dan `pandas` ke dalam `requirements.txt` agar instalasi via `pip install -r requirements.txt` mencakup versi web).*

### 3. Jalankan Aplikasi

**Versi Web (Streamlit):**
```bash
python -m streamlit run app_streamlit.py
```
Aplikasi akan terbuka otomatis di browser pada alamat `http://localhost:8501`.

**Versi Desktop (Tkinter):**
```bash
python main.py
```

> **Catatan:** Pada saat pertama kali dijalankan, aplikasi akan mengunduh bobot model AI dari Hugging Face (`nahiar/spam-detection-xlm-roberta-v1` dan `CrabInHoney/urlbert-tiny-v4-phishing-classifier`), sehingga memerlukan koneksi internet. Setelah tersimpan di *cache* lokal, proses analisis berikutnya akan berjalan jauh lebih cepat.

---

## 📊 Cara Membaca Skor Risiko

Setiap pesan maupun nomor telepon akan dinilai pada rentang **0 hingga 100**:

| Rentang Skor | Status | Keterangan |
| :---: | :---: | :--- |
| **0 – 39** | 🟢 **Aman** | Tidak ditemukan indikator spam, scam, atau tautan berbahaya yang menonjol. |
| **40 – 69** | 🟡 **Waspada** | Ditemukan beberapa sinyal mencurigakan; disarankan melakukan verifikasi manual. |
| **70 – 100** | 🔴 **Bahaya** | Indikasi kuat penipuan, phishing, atau nomor berisiko tinggi. Hindari interaksi. |

---

## 🗂️ Kustomisasi Database Lokal

Kamu dapat memperbarui basis pengetahuan lokal di dalam folder `data/` tanpa mengubah kode inti:
- **`data/domain_aman.txt`**: Tambahkan satu domain resmi per baris (contoh: `bca.co.id`) agar tidak terdeteksi sebagai *false positive*.
- **`data/domain_bahaya.txt`**: Tambahkan domain penipuan yang diketahui untuk langsung ditandai berisiko 100%.
- **`data/tags_nomor.json`**: Menyimpan daftar tag nomor telepon dalam format JSON dengan awalan kode negara `62` (dapat juga ditambah langsung melalui UI aplikasi).
