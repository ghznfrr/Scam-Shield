# ScamShield

**ScamShield** adalah aplikasi desktop berbasis Python yang membantu masyarakat umum menilai apakah sebuah pesan WhatsApp atau SMS merupakan penipuan.

Aplikasi ini menganalisis teks pesan yang ditempel pengguna, memberikan skor risiko beserta jenis penipuannya, menjelaskan alasan penilaiannya, dan memberi langkah tindakan yang perlu dilakukan. Dengan begitu, pengguna tidak hanya tahu bahwa sebuah pesan berbahaya, tetapi juga tahu apa yang harus dilakukan selanjutnya.

## Latar Belakang

Pesan penipuan lewat WhatsApp dan SMS (phishing, pinjol ilegal, hadiah palsu, dan impersonasi) semakin meyakinkan sehingga orang awam sulit membedakannya dari pesan asli. ScamShield dibuat untuk membantu pengguna memeriksa pesan mencurigakan sebelum mereka mengklik tautan, mentransfer uang, atau membagikan data pribadi.

## Fitur

### Analisis Pesan
- **Input Pesan Teks.** Pengguna menempelkan teks pesan yang mencurigakan. Sistem membersihkan dan menormalisasi teks sebelum dianalisis.
- **Klasifikasi KNN dengan TF-IDF.** Pesan diubah menjadi vektor TF-IDF, lalu dicari pesan yang paling mirip pada basis data berlabel (normal dan penipuan) menggunakan algoritma K-Nearest Neighbors.
- **Skor Risiko dan Jenis Penipuan.** Skor risiko 0-100 dihasilkan dari gabungan aturan dan hasil KNN. Pesan juga dikelompokkan ke jenis penipuan: phishing, hadiah palsu, pinjol ilegal, atau impersonasi.
- **Penjelasan Alasan.** Aplikasi menampilkan aturan yang aktif (misalnya tautan pendek, permintaan transfer mendesak, atau mengaku dari bank) serta tiga pesan paling mirip dari dataset beserta tingkat kemiripannya.
- **Deteksi Pola Mencurigakan.** Aplikasi mengidentifikasi tautan pendek, nomor rekening, nomor telepon, dan kata-kata yang menekan korban untuk bertindak cepat.
- **Panduan Tindakan.** Setelah hasil keluar, aplikasi menampilkan langkah yang disarankan sesuai jenis penipuan dan tingkat risikonya, misalnya tidak mengklik tautan, tidak membagikan kode OTP, atau melapor ke pihak berwenang.

### Daftar Hitam dan Daftar Putih
- **Daftar Hitam Tautan.** Tautan mencurigakan yang dilaporkan pengguna disimpan dalam bentuk domain yang sudah dinormalisasi. Pencocokan dilakukan pada domain dan subdomain. Aplikasi juga mengenali domain yang menyerupai entri daftar hitam (misalnya berbeda satu huruf) sehingga tautan baru dari pelaku yang sama tetap terdeteksi.
- **Daftar Putih.** Pengguna dapat mengelola daftar domain tepercaya.
- **Impor dan Ekspor.** Daftar hitam dan daftar putih dapat diimpor dan diekspor dalam format `.txt`.

### Evaluasi dan Statistik
- **Perbandingan Metode Deteksi.** Metode berbasis aturan, KNN TF-IDF, dan gabungan keduanya dibandingkan, lengkap dengan nilai precision dan recall.
- **Security Analytics.** Aplikasi menampilkan statistik tren penipuan, domain yang paling sering dilaporkan, dan riwayat pemeriksaan. Semuanya dapat diekspor ke `.txt`.

## Cara Kerja Singkat

```
Pesan masuk
   │
   ▼
Pembersihan dan normalisasi teks
   │
   ├──► Pemeriksaan aturan (tautan, nomor, kata mendesak, daftar hitam/putih)
   │
   ├──► TF-IDF + KNN (mencari pesan paling mirip di dataset)
   │
   ▼
Skor risiko 0-100 + jenis penipuan + alasan + panduan tindakan
```

Tingkat risiko:

| Skor | Status |
|------|--------|
| 0-39 | Aman |
| 40-69 | Waspada |
| 70-100 | Bahaya |

## Teknologi

- Python 3
- scikit-learn (TF-IDF dan KNN)
- pandas
- SQLite (penyimpanan daftar hitam, daftar putih, dan riwayat)

## Instalasi

```bash
pip install pandas scikit-learn
```

## Menjalankan Aplikasi

```bash
python main.py
```

> Sesuaikan nama file di atas dengan file utama proyekmu.

## Dataset

Model dilatih dari dataset berlabel `combined_sms_spam_ham.csv` yang menggabungkan:

- **SMS Spam Collection** (UCI) untuk pesan berbahasa Inggris.
- **dataset_sms_spam_v2** (agtbaskara) untuk pesan berbahasa Indonesia, dengan kategori `normal`, `promo`, dan `penipuan`.

## Batasan

- ScamShield adalah alat bantu, bukan jaminan. Hasil analisis bisa keliru, terutama untuk pola penipuan baru yang belum ada di dataset.
- Aplikasi hanya menganalisis teks yang ditempel pengguna. Aplikasi tidak membaca WhatsApp atau SMS secara otomatis.
- Jika ragu, hubungi langsung lembaga terkait lewat kanal resmi, dan jangan membalas atau mengklik tautan dari pesan tersebut.

## Pengembangan Selanjutnya

- Menambah contoh pesan penipuan berbahasa Indonesia ke dataset.
- Memungkinkan pengguna mengoreksi hasil yang salah untuk memperbaiki model.
- Integrasi dengan bot atau notifikasi agar pemeriksaan lebih cepat dilakukan.
