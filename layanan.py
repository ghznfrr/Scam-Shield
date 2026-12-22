"""Logika ScamShield untuk GUI: engine, VirusTotal, dan tag nomor."""
import base64
import os
import sys

import requests

DASAR = os.path.dirname(os.path.abspath(__file__))
ROOT = next(p for p in (DASAR, os.path.join(DASAR, "Scam-Shield"))
            if os.path.isdir(os.path.join(p, "scamshield")))
sys.path.insert(0, ROOT)

from scamshield import PemeriksaNomorGetContact, PenyediaTagLokal, ScamShieldEngine  # noqa: E402


def muat_env():
    path = os.path.join(DASAR, ".env")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            for baris in f:
                if "=" in baris and not baris.lstrip().startswith("#"):
                    k, v = baris.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"'))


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


class Layanan:
    def __init__(self):
        muat_env()
        os.chdir(ROOT)
        self.engine = ScamShieldEngine(
            pemeriksa_nomor=PemeriksaNomorGetContact(PenyediaTagLokal("data/tag_nomor.json")))

    def cek_pesan(self, teks):
        h = self.engine.analisis_pesan(teks)
        vt = [cek_virustotal(u) for u in h.urls[:3]]
        skor, status = h.skor_risiko, h.status
        if any(v.get("berbahaya", 0) >= 2 for v in vt):
            skor, status = max(skor, 85), "BAHAYA"
        elif any(v.get("berbahaya", 0) or v.get("mencurigakan", 0) for v in vt) and status == "AMAN":
            skor, status = max(skor, 50), "WASPADA"
        return {"skor": skor, "status": status, "kategori": h.kategori,
                "detail": h.alasan, "virustotal": vt}

    def cek_nomor(self, nomor):
        if not nomor.strip():
            raise ValueError("Nomor wajib diisi")
        h = self.engine.cek_nomor(nomor.strip())
        return {"skor": h.skor_risiko, "status": h.status, "nomor": h.nomor,
                "tags": h.tags, "detail": h.alasan}

    def tambah_tag(self, nomor, tag):
        tag = tag.strip()
        if len(PemeriksaNomorGetContact.normalisasi(nomor)) < 8 or not tag:
            raise ValueError("Isi nomor yang valid dan tag")
        self.engine.pemeriksa_nomor.laporkan_tag(nomor, tag[:40])
