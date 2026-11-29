"""Program utama ScamShield (antarmuka terminal).
Jalankan: python main.py [path_dataset.csv]
"""
import os
import sys

from scamshield import (DaftarHitam, DaftarPutih, PemberitahuKonsol, PemuatDataset, PenganalisPesan,
                        PenilaiMetode, PraProses, RiwayatCSV, ScamShieldError, StrategiAturan,
                        StrategiGabungan, StrategiKNN)

DIR_DATA = "data"
FILE_HITAM = os.path.join(DIR_DATA, "daftar_hitam.txt")
FILE_PUTIH = os.path.join(DIR_DATA, "daftar_putih.txt")
FILE_RIWAYAT = os.path.join(DIR_DATA, "riwayat.csv")
FILE_STATISTIK = os.path.join(DIR_DATA, "statistik.txt")

BANTUAN = ("Perintah: tempel pesan | /lapor | /putih <domain> | /impor hitam|putih <file> | "
           "/ekspor hitam|putih <file> | /statistik | /evaluasi | /keluar")


def tampilkan(h):
    print(f"\nSkor risiko: {h.skor}/100 ({h.tingkat.value}) | Jenis: {h.jenis}")
    for a in h.alasan:
        print(f"  - {a}")
    if h.pesan.domain:
        print("  Domain:", ", ".join(h.pesan.domain))
    if h.mirip:
        print("  Pesan paling mirip di dataset:")
        for i, t in enumerate(h.mirip, 1):
            print(f"   {i}. [{t.label}] {t.teks[:70]} (kemiripan {t.kemiripan:.0%})")
    print("  Langkah yang disarankan:")
    for s in h.tindakan:
        print(f"   * {s}")


def pilih_daftar(nama, hitam, putih):
    if nama not in ("hitam", "putih"):
        raise ValueError
    return (hitam, FILE_HITAM) if nama == "hitam" else (putih, FILE_PUTIH)


def main():
    os.makedirs(DIR_DATA, exist_ok=True)
    path = sys.argv[1] if len(sys.argv) > 1 else "combined_sms_spam_ham.csv"

    data = PemuatDataset(path).muat()
    knn = StrategiKNN()
    knn.latih(data.teks_latih, data.y_latih)

    hitam, putih = DaftarHitam(), DaftarPutih()
    for daftar, berkas in ((hitam, FILE_HITAM), (putih, FILE_PUTIH)):
        if os.path.exists(berkas):
            daftar.impor_txt(berkas)
    hitam.daftarkan(PemberitahuKonsol())  # observer didaftarkan setelah muat awal

    aturan = StrategiAturan(hitam, putih)
    gabungan = StrategiGabungan([(aturan, 1.0), (knn, 0.4)])
    riwayat = RiwayatCSV(FILE_RIWAYAT)
    app = PenganalisPesan(gabungan, hitam, putih, riwayat)

    print(f"Model dilatih dari {len(data.teks_latih)} pesan.\n{BANTUAN}")
    terakhir = None
    while True:
        teks = input("\n> ").strip()
        try:
            if teks == "/keluar":
                break
            elif teks == "/lapor":
                if terakhir is None:
                    print("Belum ada pesan yang diperiksa.")
                else:
                    baru = app.laporkan(terakhir)
                    hitam.ekspor_txt(FILE_HITAM)
                    print(f"{len(baru)} domain baru dilaporkan." if baru else "Tidak ada domain baru.")
            elif teks.startswith("/putih "):
                putih.tambah(teks.split(maxsplit=1)[1])
                putih.ekspor_txt(FILE_PUTIH)
                print("Domain ditambahkan ke daftar putih.")
            elif teks.startswith("/impor "):
                _, nama, berkas = teks.split(maxsplit=2)
                daftar, simpan = pilih_daftar(nama, hitam, putih)
                print(f"{daftar.impor_txt(berkas)} domain diimpor.")
                daftar.ekspor_txt(simpan)
            elif teks.startswith("/ekspor "):
                _, nama, berkas = teks.split(maxsplit=2)
                pilih_daftar(nama, hitam, putih)[0].ekspor_txt(berkas)
                print(f"Daftar {nama} diekspor ke {berkas}.")
            elif teks == "/statistik":
                print("Tren jenis penipuan:", dict(riwayat.tren_jenis().most_common()) or "belum ada data")
                print("Domain teratas:", riwayat.domain_teratas() or "belum ada data")
                riwayat.ekspor_statistik_txt(FILE_STATISTIK)
                print(f"(Statistik diekspor ke {FILE_STATISTIK})")
            elif teks == "/evaluasi":
                print("Menghitung (butuh beberapa detik)...")
                penilai = PenilaiMetode(data.teks_uji, data.y_uji, PraProses())
                for m in penilai.bandingkan([(aturan, 40), (knn, 50), (gabungan, 40)]):
                    print(f"  {m.nama:<12} precision {m.precision:.1%} | recall {m.recall:.1%} | akurasi {m.akurasi:.1%}")
            elif teks:
                terakhir = app.periksa(teks)
                tampilkan(terakhir)
        except ScamShieldError as e:
            print(f"Error: {e}")
        except ValueError:
            print("Format perintah salah.\n" + BANTUAN)


if __name__ == "__main__":
    try:
        main()
    except ScamShieldError as e:
        print(f"Gagal memulai: {e}")
