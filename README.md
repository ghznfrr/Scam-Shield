# ScamShield

Aplikasi desktop untuk memeriksa pesan mencurigakan (WhatsApp, SMS, email), link, dan nomor telepon sebelum mengklik, membalas, atau transfer.

## Fitur

- **Cek pesan**: skor risiko, status, kategori, saran tindakan, dan detail analisis.
- **Cek link**: model URLBERT, daftar domain aman/berbahaya, dan REST API VirusTotal (maksimal 3 link per pesan).
- **Cek nomor**: reputasi berdasarkan tag yang tersimpan lokal, bisa menambah tag.
- **Riwayat**: 50 pemeriksaan terakhir, tersimpan di komputer sendiri.

## Cara menjalankan

Butuh Python 3.10+ dan internet (model AI diunduh saat pertama kali jalan).

```bash
git clone https://github.com/ghznfrr/Scam-Shield.git
cd Scam-Shield
python -m venv .venv
source .venv/bin/activate        # Windows CMD: .venv\Scripts\activate
pip install -r requirements.txt
python app_gui.py
```

Di Ubuntu/WSL, pasang Tkinter dulu: `sudo apt install python3-tk python3-pil.imagetk`

## VirusTotal

Buat API key gratis di virustotal.com, salin `.env.contoh` menjadi `.env`, lalu isi:

```
VT_API_KEY=key_kamu
```

Jangan unggah `.env` ke GitHub. Link yang ditemukan di pesan dikirim ke VirusTotal, jadi jangan uji link yang memuat data pribadi.

## REST API

GUI memanggil API ini secara internal. Untuk mengaksesnya dari program lain, jalankan `python app.py`, lalu kirim JSON ke `http://127.0.0.1:5000`.

| Method | Alamat | Isi |
|---|---|---|
| POST | `/api/cek-pesan` | `{"teks": "..."}` |
| POST | `/api/cek-nomor` | `{"nomor": "08..."}` |
| POST | `/api/tag` | `{"nomor": "08...", "tag": "Penipu"}` |

## Skor risiko pesan

| Status | Arti |
|---|---|
| AMAN | Tidak ada tanda menonjol |
| WASPADA | Ada sinyal mencurigakan, cek lewat kontak resmi |
| BAHAYA | Indikasi kuat penipuan, jangan diikuti |

Status ditentukan dari skor dan jenis temuan. Hasilnya perkiraan, bukan jaminan.

## Struktur

```
app_gui.py              tampilan desktop (Tkinter + Pillow)
layanan.py                  REST API (Flask) dan VirusTotal
Scam-Shield/scamshield/ mesin deteksi
Scam-Shield/data/       daftar domain dan tag nomor
```
