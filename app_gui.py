"""ScamShield desktop (Tkinter + Pillow, monokrom). Jalankan: python app_gui.py"""
import ctypes
import json
import math
import os
import queue
import threading
import tkinter as tk
from datetime import datetime

from PIL import Image, ImageDraw, ImageFilter, ImageTk

HITAM, ARANG, ABU, MUDA, LATAR, PUTIH = "#111111", "#545454", "#8c8c8c", "#e4e4e4", "#ededed", "#ffffff"
BIRU, MERAH = "#2563eb", "#e5383b"
WARNA = {"AMAN": BIRU, "WASPADA": ARANG, "BAHAYA": MERAH}
TIPS = ["Bank tidak pernah\nminta kode OTP.", "Hadiah dadakan?\nCurigai dulu.",
        "Cek alamat link\nsebelum diklik.", "Nomor baru minta uang?\nTelepon nomor lamanya."]
RIWAYAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "riwayat.json")
CONTOH = {
    "Bank": "Akun BCA Anda akan diblokir. Segera verifikasi di http://klik-bca-verifikasi.xyz dan masukkan OTP.",
    "Hadiah": "SELAMAT! Anda menang hadiah Rp50.000.000. Klaim di http://klaim-hadiah-resmi.xyz",
    "Paket": "Paket Anda tertahan. Klik www.cek-resi-paket.xyz dan bayar biaya admin sekarang.",
    "Pinjol": "Pinjol bunga 0% cair 5 menit tanpa jaminan! Hubungi 085511223344.",
    "Kerabat": "Mah ini aku, nomor baru. Tolong transfer 500rb sekarang, urgent!",
    "Normal": "Halo, nanti malam jadi bahas proyek kelompok jam 8?",
}
SARAN = {
    "BAHAYA": "Jangan klik tautan. Jangan bagikan OTP atau PIN. Blokir pengirim, laporkan ke iasc.ojk.go.id.",
    "WASPADA": "Jangan terburu-buru. Cek lewat kontak resmi instansinya.",
    "AMAN": "Tetap jaga kerahasiaan OTP dan PIN.",
}


class Aplikasi(tk.Tk):
    def __init__(self):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # biar tajam di Windows
        except (AttributeError, OSError):
            pass
        super().__init__()
        # ukuran desain dasar 1100x700, sisa ruang layar dipakai lewat self.dx dan self.dy
        self.S = min(self.winfo_fpixels("1i") / 96, (self.winfo_screenheight() - 170) / 700,
                     self.winfo_screenwidth() / 1100)
        self.dx, self.dy, self.ukuran, self.tunda, self.pesan_kabar = 0, 0, None, None, ""
        self.title("ScamShield")
        self.geometry(f"{self.p(1100)}x{self.p(700)}+0+0")
        self.minsize(880, 560)
        self.tip = 0
        self.c = tk.Canvas(self, width=self.p(1100), height=self.p(700), bg=LATAR, highlightthickness=0)
        self.c.pack(fill="both", expand=True)
        self.cache, self.antrean, self.web = {}, queue.Queue(), None
        self.halaman, self.n, self.skor, self.hasil, self.sibuk = "pesan", 0, 0.0, None, False
        self.pesan = self.area(14)
        self.rincian, self.info, self.log = self.area(12), self.area(13), self.area(13)
        self.no_cek, self.no_tag, self.tag = self.isian(), self.isian(), self.isian()
        self.no_cek.bind("<Return>", lambda e: self.cek_nomor())
        self.tag.bind("<Return>", lambda e: self.simpan_tag())
        self.tulis(self.rincian, [("Hasil analisis muncul di sini.", "")])
        self.tulis(self.info, [("Masukkan nomor, lalu tekan Periksa.", "")])
        self.buka("pesan")
        self.jalankan(self.muat, self.sudah_muat)
        self.pantau()
        self.after(6000, self.ganti_tip)
        self.c.bind("<Configure>", self.ubah_ukuran)
        try:
            self.state("zoomed")  # Windows
        except tk.TclError:
            self.attributes("-zoomed", True)  # Linux/WSL

    def ubah_ukuran(self, e):
        if (e.width, e.height) == self.ukuran:
            return
        self.ukuran = (e.width, e.height)
        if self.tunda:
            self.after_cancel(self.tunda)
        self.tunda = self.after(150, self.susun_ulang)

    def susun_ulang(self):
        w, h = self.ukuran
        self.S = min(w / 1100, h / 700)
        self.dx, self.dy = w / self.S - 1100, h / self.S - 700
        self.cache = {}
        for t, px in ((self.pesan, 14), (self.rincian, 12), (self.info, 13), (self.log, 13)):
            t.configure(font=self.font(px), spacing3=self.p(4))
            t.tag_configure("j", font=self.font(px + 1, True), spacing1=self.p(10))
        for isian in (self.no_cek, self.no_tag, self.tag):
            isian.configure(font=self.font(15))
        self.buka(self.halaman)
        self.kabar(self.pesan_kabar)

    # ---------- gambar halus ----------
    def p(self, v):
        return int(round(v * self.S))

    def font(self, px, tebal=False):
        return ("Segoe UI", -self.p(px), "bold" if tebal else "normal")

    def bentuk(self, w, h, warna, r, bayang):
        kunci = (w, h, warna, r, bayang)
        if kunci not in self.cache:
            k, m = 2 if w * h > 100000 else 3, 24  # supersampling dan ruang bayangan
            ukuran = ((w + 2 * m) * k, (h + 2 * m) * k)
            kotak = [m * k, m * k, (m + w) * k, (m + h) * k]
            img = Image.new("RGBA", ukuran, (0, 0, 0, 0))
            if bayang:
                b = Image.new("RGBA", ukuran, (0, 0, 0, 0))
                ImageDraw.Draw(b).rounded_rectangle([kotak[0], kotak[1] + 8*k, kotak[2], kotak[3] + 8*k],
                                                    r * k, fill=(0, 0, 0, bayang))
                img = b.filter(ImageFilter.GaussianBlur(9 * k))
            ImageDraw.Draw(img).rounded_rectangle(kotak, r * k, fill=warna)
            self.cache[kunci] = ImageTk.PhotoImage(
                img.resize((self.p(w + 2 * m), self.p(h + 2 * m)), Image.LANCZOS))
        return self.cache[kunci]

    def kartu(self, x, y, w, h, warna=PUTIH, r=20, bayang=34, tag="page"):
        return self.c.create_image(self.p(x - 24), self.p(y - 24), anchor="nw", tags=tag,
                                   image=self.bentuk(w, h, warna, r, bayang))

    def teks(self, x, y, isi, px=13, tebal=False, warna=HITAM, tag="page", anchor="nw"):
        return self.c.create_text(self.p(x), self.p(y), text=isi, font=self.font(px, tebal),
                                  fill=warna, anchor=anchor, tags=tag)

    def tombol(self, x, y, w, label, aksi, warna=HITAM, sorot=ARANG, huruf=PUTIH, h=42, tag="page"):
        self.n += 1
        nama = f"t{self.n}"
        badan = self.kartu(x, y, w, h, warna, h // 2 if h < 36 else 14, 0, (tag, nama))
        r = h // 2 if h < 36 else 14
        self.teks(x + w / 2, y + h / 2, label, 13, True, huruf, (tag, nama), "center")

        def arah(masuk):
            self.c.itemconfig(badan, image=self.bentuk(w, h, sorot if masuk else warna, r, 0))
            self.c.config(cursor="hand2" if masuk else "")

        self.c.tag_bind(nama, "<Enter>", lambda e: arah(True))
        self.c.tag_bind(nama, "<Leave>", lambda e: arah(False))
        self.c.tag_bind(nama, "<ButtonRelease-1>", lambda e: (self.c.config(cursor=""), aksi()))

    def area(self, px):
        t = tk.Text(self.c, bg=PUTIH, fg=HITAM, relief="flat", bd=0, highlightthickness=0,
                    wrap="word", font=self.font(px), spacing3=self.p(4), insertbackground=HITAM)
        t.tag_configure("j", font=self.font(px + 1, True), spacing1=self.p(10))
        for status, warna in WARNA.items():
            t.tag_configure(status, foreground=warna)
        return t

    def isian(self):
        return tk.Entry(self.c, bg=LATAR, fg=HITAM, relief="flat", bd=0,
                        highlightthickness=0, font=self.font(15), insertbackground=HITAM)

    def pasang(self, widget, x, y, w, h):
        self.c.create_window(self.p(x), self.p(y), window=widget, anchor="nw",
                             width=self.p(w), height=self.p(h), tags="page")

    def kolom(self, widget, x, y, w):
        self.kartu(x, y, w, 46, LATAR, 14, 0)
        self.pasang(widget, x + 14, y + 10, w - 28, 26)

    def tulis(self, widget, bagian):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        for isi, gaya in bagian:
            widget.insert("end", isi + "\n", gaya)
        widget.config(state="disabled")

    def logo(self):
        k = 4
        bentuk = [(32, 2), (58, 12), (55, 40), (45, 53), (32, 62), (19, 53), (9, 40), (6, 12)]
        topeng = Image.new("L", (64 * k, 64 * k))
        ImageDraw.Draw(topeng).polygon([(x*k, y*k) for x, y in bentuk], fill=255)
        warna = Image.new("RGBA", (64 * k, 64 * k), BIRU)
        d = ImageDraw.Draw(warna)
        d.polygon([(64*k, 0), (64*k, 64*k), (0, 64*k)], fill=MERAH)
        d.line([(19*k, 31*k), (28*k, 41*k), (46*k, 21*k)], fill=PUTIH, width=6*k, joint="curve")
        for x, y in ((19, 31), (46, 21)):
            d.ellipse([(x-3)*k, (y-3)*k, (x+3)*k, (y+3)*k], fill=PUTIH)
        warna.putalpha(topeng)
        self.gambar_logo = ImageTk.PhotoImage(warna.resize((self.p(58), self.p(58)), Image.LANCZOS))
        self.c.create_image(self.p(32), self.p(32), image=self.gambar_logo, anchor="nw", tags="page")
        self.iconphoto(False, self.gambar_logo)

    def latar(self):
        if "latar" not in self.cache:
            w, h = int(round(1100 + self.dx)), int(round(700 + self.dy))
            img = Image.new("RGBA", (w, h), LATAR)
            kabut = Image.new("RGBA", img.size)
            d = ImageDraw.Draw(kabut)
            d.ellipse([w - 280, -180, w + 120, 220], fill=(37, 99, 235, 85))
            d.ellipse([220, h - 180, 600, h + 200], fill=(229, 56, 59, 70))
            img.alpha_composite(kabut.filter(ImageFilter.GaussianBlur(70)))
            d = ImageDraw.Draw(img)
            for x in range(225, w, 22):
                for y in range(12, h, 22):
                    d.ellipse([x, y, x + 2, y + 2], fill="#cfcfd4")
            self.cache["latar"] = ImageTk.PhotoImage(
                img.resize((self.p(w), self.p(h)), Image.LANCZOS))
        self.c.create_image(0, 0, image=self.cache["latar"], anchor="nw", tags="page")

    def hiasan_sidebar(self):
        data = self.baca()
        for x, status, label, warna in ((22, "AMAN", "Aman", BIRU), (109, "BAHAYA", "Bahaya", MERAH)):
            jumlah = sum(f" {status}" in b.split("%")[0][:40] for b in data)
            self.kartu(x, 376, 79, 82, warna, 16, 0)
            self.teks(x + 39, 406, str(jumlah), 28, True, PUTIH, anchor="center")
            self.teks(x + 39, 440, label, 12, False, PUTIH, anchor="center")
        self.kartu(22, 530, 166, 140, "#222226", 18, 0)
        self.kartu(38, 546, 28, 5, BIRU, 2, 0)
        self.kartu(70, 546, 14, 5, MERAH, 2, 0)
        self.teks(38, 564, "Tips aman", 14, True, PUTIH)
        self.teks(38, 594, TIPS[self.tip], 11, False, "#c9c9d1", ("page", "tip"))

    def ganti_tip(self):
        self.tip = (self.tip + 1) % len(TIPS)
        self.c.itemconfig("tip", text=TIPS[self.tip])
        self.after(6000, self.ganti_tip)

    # ---------- halaman ----------
    def buka(self, nama):
        self.halaman = nama
        self.c.delete("page", "meter")
        self.latar()
        self.kartu(-30, -30, 240, int(760 + self.dy), HITAM, 28, 60)
        self.logo()
        self.teks(34, 102, "ScamShield", 22, True, PUTIH)
        self.teks(34, 132, "Cek dulu, baru klik.", 12, False, ABU)
        for i, (k, label) in enumerate((("pesan", "Cek pesan"), ("nomor", "Cek nomor"),
                                        ("riwayat", "Riwayat"))):
            aktif = k == nama
            self.tombol(22, 184 + i * 54, 166, label, lambda k=k: self.buka(k),
                        PUTIH if aktif else HITAM, PUTIH if aktif else "#2e2e2e",
                        HITAM if aktif else PUTIH)
        self.hiasan_sidebar()
        getattr(self, "hal_" + nama)()

    def judul(self, utama, sub):
        self.kartu(240, 16, 42, 6, BIRU, 3, 0)
        self.kartu(286, 16, 20, 6, MERAH, 3, 0)
        self.teks(240, 30, utama, 28, True)
        self.teks(240, 70, sub, 13, False, ARANG)

    def hal_pesan(self):
        dx, dy = int(self.dx), int(self.dy)
        lebar = 500 + dx
        self.judul("Cek pesan", "Tempel pesan WhatsApp, SMS, email, atau link yang mencurigakan.")
        self.kartu(240, 110, lebar, 400 + dy)
        self.pasang(self.pesan, 260, 128, lebar - 40, 364 + dy)
        self.tombol(240, 530 + dy, 160, "Periksa pesan", self.periksa)
        self.tombol(412, 530 + dy, 100, "Hapus", self.hapus, MUDA, "#d2d2d2", HITAM)
        self.teks(240, 596 + dy, "Coba contoh", 12, False, ARANG)
        for i, (nama, isi) in enumerate(CONTOH.items()):
            self.tombol(240 + i * 84, 620 + dy, 76, nama, lambda t=isi: self.contoh(t),
                        PUTIH, "#d2d2d2", HITAM, 32)
            self.kartu(245 + i * 84, 633 + dy, 6, 6, BIRU if nama == "Normal" else MERAH, 3, 0)
        self.kartu(765 + dx, 30, 305, 250)
        self.meter()
        self.kartu(765 + dx, 300, 305, 370 + dy)
        self.pasang(self.rincian, 783 + dx, 310, 272, 345 + dy)

    def hal_nomor(self):
        dx, dy = int(self.dx), int(self.dy)
        t = dx // 2  # tambahan lebar tiap kolom
        x2 = 670 + t
        self.judul("Cek nomor", "Lihat reputasi nomor, atau tandai nomor penipu.")
        self.kartu(240, 110, 400 + t, 150)
        self.teks(260, 126, "Nomor telepon")
        self.kolom(self.no_cek, 260, 150, 360 + t)
        self.tombol(260, 206, 360 + t, "Periksa", self.cek_nomor)
        self.kartu(240, 285, 400 + t, 385 + dy)
        self.pasang(self.info, 260, 300, 360 + t, 355 + dy)
        self.kartu(x2, 110, 400 + t, 330)
        self.teks(x2 + 20, 126, "Nomor yang mau ditandai")
        self.kolom(self.no_tag, x2 + 20, 150, 360 + t)
        self.teks(x2 + 20, 212, "Tag")
        self.kolom(self.tag, x2 + 20, 236, 360 + t)
        for i, nama in enumerate(("Penipu", "Pinjol", "Spam", "Kurir")):
            self.tombol(x2 + 20 + i * 92, 298, 84, nama, lambda n=nama: self.isi_tag(n),
                        MUDA, "#d2d2d2", HITAM, 32)
        self.tombol(x2 + 20, 368, 360 + t, "Simpan tag", self.simpan_tag)

    def hal_riwayat(self):
        dx, dy = int(self.dx), int(self.dy)
        self.judul("Riwayat", "50 pemeriksaan terakhir, tersimpan di komputer ini.")
        self.kartu(240, 110, 830 + dx, 500 + dy)
        self.pasang(self.log, 262, 128, 786 + dx, 464 + dy)
        self.tulis(self.log, [(b, "BAHAYA" if " BAHAYA" in b[:30] else "AMAN" if " AMAN" in b[:30] else "")
                             for b in self.baca()] or [("Belum ada riwayat.", "")])
        self.tombol(240, 630 + dy, 170, "Hapus riwayat", self.hapus_riwayat)

    def meter(self):
        self.c.delete("meter")
        if self.halaman != "pesan":
            return
        dx = int(self.dx)
        k = 3
        img = Image.new("RGBA", (260 * k, 150 * k))
        d = ImageDraw.Draw(img)

        def busur(persen, warna):
            akhir = 180 + 1.8 * persen
            d.arc([15*k, 15*k, 245*k, 245*k], 180, akhir, fill=warna, width=22*k)
            for sudut in (180, akhir):  # ujung bulat
                a = math.radians(sudut)
                x, y = (130 + 104 * math.cos(a)) * k, (130 + 104 * math.sin(a)) * k
                d.ellipse([x - 11*k, y - 11*k, x + 11*k, y + 11*k], fill=warna)

        busur(100, MUDA)
        h = self.hasil
        if self.skor >= 1:
            busur(self.skor, WARNA[h["status"]] if h else ARANG)
        for i in range(25):  # titik skala biru ke merah
            a, t = math.radians(180 + 7.5 * i), i / 24
            x, y = (130 + 84 * math.cos(a)) * k, (130 + 84 * math.sin(a)) * k
            warna = (int(37 + 192 * t), int(99 - 43 * t), int(235 - 176 * t))
            d.ellipse([x - 2*k, y - 2*k, x + 2*k, y + 2*k], fill=warna)
        self.gambar_meter = ImageTk.PhotoImage(img.resize((self.p(260), self.p(150)), Image.LANCZOS))
        self.c.create_image(self.p(787 + dx), self.p(50), image=self.gambar_meter, anchor="nw", tags="meter")
        self.teks(917 + dx, 160, f"{round(self.skor)}%" if h else "--", 40, True,
                  WARNA[h["status"]] if h else HITAM, "meter", "center")
        if h:
            self.kartu(847 + dx, 206, 140, 34, WARNA[h["status"]], 17, 0, "meter")
        self.teks(917 + dx, 223, h["status"] if h else "Belum diperiksa", 15, True,
                  PUTIH if h else HITAM, "meter", "center")
        self.teks(917 + dx, 256, h["kategori"] if h else "", 11, False, ARANG, "meter", "center")

    def animasi(self, target):
        beda = target - self.skor
        self.skor = target if abs(beda) < 0.6 else self.skor + beda * 0.16
        self.meter()
        if self.skor != target:
            self.after(16, self.animasi, target)

    # ---------- logika (memakai API yang sama dengan versi web) ----------
    def jalankan(self, kerja, selesai):
        def proses():
            try:
                self.antrean.put((selesai, kerja(), None))
            except Exception as e:
                self.antrean.put((selesai, None, e))
        threading.Thread(target=proses, daemon=True).start()

    def pantau(self):
        while not self.antrean.empty():
            selesai, data, galat = self.antrean.get()
            self.sibuk = False
            if galat:
                self.kabar(f"Gagal: {galat}")
            else:
                selesai(data)
        self.after(100, self.pantau)

    def kabar(self, isi):
        self.pesan_kabar = isi
        self.c.delete("kabar")
        self.teks(1070 + self.dx, 682 + self.dy, isi[:120], 12, False, ARANG, "kabar", "ne")

    def muat(self):
        import app
        return app

    def sudah_muat(self, web):
        self.web = web
        self.kabar("Model AI siap.")

    def api(self, alamat, data, selesai, pesan):
        if not self.web:
            return self.kabar("Model AI masih dimuat, tunggu sebentar.")
        if self.sibuk:
            return
        self.sibuk = True
        self.kabar(pesan)

        def kerja():
            r = self.web.app.test_client().post(alamat, json=data)
            hasil = r.get_json()
            if r.status_code >= 400:
                raise ValueError(hasil["error"])
            return hasil

        self.jalankan(kerja, selesai)

    def contoh(self, isi):
        self.pesan.delete("1.0", "end")
        self.pesan.insert("1.0", isi)
        self.periksa()

    def periksa(self):
        isi = self.pesan.get("1.0", "end").strip()
        if not isi:
            return self.kabar("Tempel pesannya dulu.")

        def selesai(h):
            self.hasil = h
            bagian = [("Yang sebaiknya dilakukan", "j"), (SARAN[h["status"]], h["status"])]
            if h["virustotal"]:
                bagian.append(("VirusTotal", "j"))
                bagian += [(f"{v['url']}\n{v['status']}", "") for v in h["virustotal"]]
            bagian.append(("Detail analisis", "j"))
            bagian += [(a, "") for a in h["detail"]]
            self.tulis(self.rincian, bagian)
            self.animasi(h["skor"])
            self.catat(f"Pesan  {h['status']} {h['skor']}%  {' '.join(isi.split())[:60]}")
            self.kabar("Selesai.")

        self.api("/api/cek-pesan", {"teks": isi}, selesai, "Memeriksa pesan...")

    def hapus(self):
        self.pesan.delete("1.0", "end")
        self.hasil, self.skor = None, 0.0
        self.tulis(self.rincian, [("Hasil analisis muncul di sini.", "")])
        self.meter()

    def cek_nomor(self):
        def selesai(h):
            self.tulis(self.info, [(f"{h['status']}  {h['skor']}/100", ("j", h["status"])), (h["nomor"], ""),
                                   ("Tag", "j"), (", ".join(h["tags"]) or "Belum ada tag", ""),
                                   ("Catatan", "j")] + [(a, "") for a in h["detail"]])
            self.catat(f"Nomor  {h['status']}  {h['nomor']}")
            self.kabar("Selesai.")

        self.api("/api/cek-nomor", {"nomor": self.no_cek.get()}, selesai, "Mengecek nomor...")

    def isi_tag(self, nama):
        self.tag.delete(0, "end")
        self.tag.insert(0, nama)

    def simpan_tag(self):
        nomor = self.no_tag.get()

        def selesai(h):
            self.tag.delete(0, "end")
            self.no_cek.delete(0, "end")
            self.no_cek.insert(0, nomor)
            self.cek_nomor()

        self.api("/api/tag", {"nomor": nomor, "tag": self.tag.get()}, selesai, "Menyimpan tag...")

    def baca(self):
        try:
            with open(RIWAYAT, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return []

    def simpan(self, data):
        with open(RIWAYAT, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def catat(self, baris):
        self.simpan(([f"{datetime.now():%d/%m %H:%M}  {baris}"] + self.baca())[:50])
        self.buka(self.halaman)

    def hapus_riwayat(self):
        self.simpan([])
        self.buka("riwayat")


if __name__ == "__main__":
    Aplikasi().mainloop()
