"""ScamShield versi web (Flask) + REST API. Jalankan: python app.py"""
import base64
import os
import sys

import requests
from flask import Flask, jsonify, render_template, request

DASAR = os.path.dirname(os.path.abspath(__file__))


def muat_env():
    path = os.path.join(DASAR, ".env")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            for baris in f:
                if "=" in baris and not baris.lstrip().startswith("#"):
                    k, v = baris.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"'))


muat_env()
ROOT = next(p for p in (DASAR, os.path.join(DASAR, "Scam-Shield"))
            if os.path.isdir(os.path.join(p, "scamshield")))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from scamshield import PemeriksaNomorGetContact, PenyediaTagLokal, ScamShieldEngine  # noqa: E402

app = Flask(__name__)
engine = ScamShieldEngine(
    pemeriksa_nomor=PemeriksaNomorGetContact(PenyediaTagLokal("data/tag_nomor.json")))


def cek_virustotal(url):
    """Tanya reputasi satu link ke REST API VirusTotal."""
    key = os.environ.get("VT_API_KEY")
    if not key:
        return {"url": url, "status": "API key VirusTotal belum diisi"}
    header = {"x-apikey": key}
    uid = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
    try:
        r = requests.get(f"https://www.virustotal.com/api/v3/urls/{uid}", headers=header, timeout=10)
        if r.status_code == 404:  # belum pernah dipindai: minta dipindai
            r = requests.post("https://www.virustotal.com/api/v3/urls",
                              headers=header, data={"url": url}, timeout=10)
            r.raise_for_status()
            return {"url": url, "status": "Link baru, sedang dipindai. Periksa lagi sebentar lagi."}
        if r.status_code == 429:
            return {"url": url, "status": "Kuota VirusTotal habis, coba lagi nanti"}
        r.raise_for_status()
        s = r.json()["data"]["attributes"]["last_analysis_stats"]
    except (requests.RequestException, KeyError, ValueError):
        return {"url": url, "status": "VirusTotal tidak bisa dihubungi"}
    bahaya, curiga, total = s.get("malicious", 0), s.get("suspicious", 0), sum(s.values())
    if not total:
        return {"url": url, "status": "Belum ada hasil pindai"}
    return {"url": url, "berbahaya": bahaya, "mencurigakan": curiga,
            "status": f"{bahaya} berbahaya, {curiga} mencurigakan, dari {total} mesin keamanan"}


def ambil(nama):
    data = request.get_json(silent=True)
    nilai = data.get(nama) if isinstance(data, dict) else None
    return nilai.strip() if isinstance(nilai, str) else ""


@app.get("/")
def halaman():
    return render_template("index.html")


@app.post("/api/cek-pesan")
def cek_pesan():
    teks = ambil("teks")
    if not teks:
        return jsonify(error="Field 'teks' wajib diisi"), 400
    h = engine.analisis_pesan(teks)
    vt = [cek_virustotal(u) for u in h.urls[:3]]
    skor, status = h.skor_risiko, h.status
    if any(v.get("berbahaya", 0) >= 2 for v in vt):
        skor, status = max(skor, 85), "BAHAYA"
    elif any(v.get("berbahaya", 0) or v.get("mencurigakan", 0) for v in vt) and status == "AMAN":
        skor, status = max(skor, 50), "WASPADA"
    return jsonify(skor=skor, status=status, kategori=h.kategori, urls=h.urls,
                   nomor_hp=h.nomor_hp, detail=h.alasan, virustotal=vt)


@app.post("/api/cek-nomor")
def cek_nomor():
    nomor = ambil("nomor")
    if not nomor:
        return jsonify(error="Field 'nomor' wajib diisi"), 400
    h = engine.cek_nomor(nomor)
    return jsonify(skor=h.skor_risiko, status=h.status, nomor=h.nomor, tags=h.tags, detail=h.alasan)


@app.post("/api/tag")
def tambah_tag():
    nomor, tag = ambil("nomor"), ambil("tag")
    if len(PemeriksaNomorGetContact.normalisasi(nomor)) < 8 or not tag:
        return jsonify(error="Isi nomor yang valid dan tag"), 400
    engine.pemeriksa_nomor.laporkan_tag(nomor, tag[:40])
    return jsonify(pesan="Tag tersimpan"), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
