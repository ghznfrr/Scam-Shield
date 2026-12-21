const $ = id => document.getElementById(id);
// selalu pakai textContent supaya isi pesan tidak dijalankan sebagai HTML
const el = (tag, teks, kelas) => { const e = document.createElement(tag); if (teks) e.textContent = teks; if (kelas) e.className = kelas; return e; };
const CONTOH = {
  Bank: "PERINGATAN: akun BCA Anda akan diblokir dalam 24 jam. Segera verifikasi di http://klik-bca-verifikasi-akun.xyz dan masukkan kode OTP.",
  Hadiah: "SELAMAT! Akun Anda menang hadiah Rp 50.000.000. Segera klaim di http://klaim-hadiah-resmi-verif.xyz",
  Paket: "Paket Anda tertahan. Klik www.cek-resi-paket.xyz dan selesaikan biaya admin sekarang juga.",
  Pinjol: "Promo pinjol bunga 0% cair 5 menit tanpa jaminan! Daftar sekarang, klaim dana kaget, hubungi 085511223344.",
  Investasi: "Gabung grup VIP kami, modal 1 juta profit 10 juta dalam 3 hari dijamin! Segera transfer sebelum batas waktu habis.",
  Kerabat: "Mah ini aku, nomor baru. Tolong transfer sekarang 500rb, jangan bilang papa ya, urgent!",
  Normal: "Halo, nanti malam jadi bahas proyek kelompok jam 8 di Google Meet?"
};
const TANDA = [
  ["Mendesak atau menakut-nakuti", /\b(segera|batas waktu|darurat|urgent|diblokir|blokir)/i],
  ["Iming-iming hadiah", /\b(hadiah|undian|pemenang|klaim|dana kaget)/i],
  ["Meminta data rahasia", /\b(otp\b|pin\b|password|sandi|verifikasi)/i],
  ["Mengarah ke uang", /\b(transfer|biaya admin|pinjol)/i]
];
const SOROT = /(https?:\/\/\S+|www\.\S+|\b(?:segera|batas waktu|darurat|urgent|diblokir|blokir|hadiah|undian|pemenang|klaim|dana kaget|otp\b|pin\b|password|sandi|verifikasi|transfer|biaya admin|pinjol))/gi;
const SARAN = {
  BAHAYA: ["Jangan klik tautan.", "Jangan bagikan OTP, PIN, atau password.", "Blokir pengirim dan laporkan ke iasc.ojk.go.id."],
  WASPADA: ["Jangan terburu-buru.", "Cek lewat kontak resmi instansinya."],
  AMAN: ["Tetap jaga kerahasiaan OTP dan PIN."]
};

async function kirim(url, data) {
  const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)});
  const j = await r.json();
  if (!r.ok) throw new Error(j.error);
  return j;
}
function kartu(judul, baris) {
  const k = el("div", "", "kartu");
  k.append(el("h3", judul), ...baris.map(b => el("div", "• " + b)));
  return k;
}
const IKON = {Bank: "🏛", Hadiah: "🎁", Paket: "📦", Kerabat: "💬", Pinjol: "💸", Investasi: "📈", Normal: "✅"};
const TINGKAT = {AMAN: "RISIKO RENDAH (AMAN)", WASPADA: "RISIKO SEDANG (WASPADA)", BAHAYA: "RISIKO TINGGI (BAHAYA)"};
function meter(d) {
  $("isi").setAttribute("stroke-dasharray", (d ? d.skor : 0) + " 100");
  $("persen").textContent = d ? d.skor + "%" : "--";
  $("tingkat").textContent = d ? TINGKAT[d.status] : "Belum diperiksa";
  document.querySelector(".panel").className = "panel " + (d ? d.status : "");
  $("jenis").textContent = !d || d.status === "AMAN" ? "" : "⚠ Terindikasi " + (d.kategori === "NORMAL" ? "mencurigakan" : d.kategori);
}
function skor(d) {
  const k = el("div", "", "kartu " + d.status);
  const b = el("div", "", "batang"), i = el("i"); i.style.width = d.skor + "%"; b.append(i);
  k.append(el("div", d.skor + "/100", "skor"), el("h3", d.status), b);
  return k;
}
async function periksa() {
  const teks = $("teks").value.trim(), h = $("hasil");
  if (!teks) return h.replaceChildren(el("p", "Isi pesannya dulu."));
  $("periksa").disabled = true;
  meter(null);
  h.replaceChildren(el("p", "Menganalisis..."));
  try {
    const d = await kirim("/api/cek-pesan", {teks});
    const pesan = el("div", "", "kartu");
    teks.split(SOROT).forEach((p, i) => pesan.append(i % 2 ? el("mark", p) : p));
    const alasan = TANDA.filter(t => t[1].test(teks)).map(t => t[0]);
    meter(d);
    h.replaceChildren(pesan,
      kartu("Kenapa skornya segini?", alasan.length ? alasan : ["Tidak ada kata kunci mencurigakan."]));
    if (d.virustotal.length) h.append(kartu("Cek link di VirusTotal", d.virustotal.map(v => v.url + ": " + v.status)));
    h.append(kartu("Yang sebaiknya kamu lakukan", SARAN[d.status]), kartu("Detail model AI", d.detail));
    const r = baca(); r.unshift(`${d.status} (${d.skor}) - ${teks.slice(0, 60)}`); simpanRiwayat(r.slice(0, 20));
  } catch (e) { h.replaceChildren(el("p", "Gagal memeriksa: " + e.message)); }
  $("periksa").disabled = false;
}
function baca() { try { return JSON.parse(localStorage.getItem("riwayat")) || []; } catch { return []; } }
function simpanRiwayat(r) { try { localStorage.setItem("riwayat", JSON.stringify(r)); } catch {} }
async function cekNomor() {
  try {
    const d = await kirim("/api/cek-nomor", {nomor: $("no").value});
    $("hasilNomor").replaceChildren(skor(d), kartu("Tag", d.tags.length ? d.tags : ["Belum ada tag"]));
  } catch (e) { $("hasilNomor").replaceChildren(el("p", e.message)); }
}
const hitung = () => $("jumlah").textContent = $("teks").value.length;
const awal = $("hasil").innerHTML;
$("teks").oninput = hitung;
$("hapus").onclick = () => { $("teks").value = ""; hitung(); meter(null); $("hasil").innerHTML = awal; };
$("periksa").onclick = periksa;
$("cek").onclick = cekNomor;
$("simpan").onclick = async () => {
  try { await kirim("/api/tag", {nomor: $("no").value, tag: $("tag").value}); $("tag").value = ""; cekNomor(); }
  catch (e) { $("hasilNomor").replaceChildren(el("p", e.message)); }
};
for (const [nama, teks] of Object.entries(CONTOH)) {
  const b = el("button", IKON[nama] + "  " + nama); b.onclick = () => { tab("pesan"); $("teks").value = teks; hitung(); periksa(); }; $("contoh").append(b);
}
function tab(nama) {
  document.querySelectorAll("section").forEach(s => s.hidden = s.id !== nama);
  document.querySelectorAll("nav button").forEach(b => b.classList.toggle("aktif", b.dataset.tab === nama));
  if (nama === "riwayat") $("daftar").replaceChildren(kartu("Riwayat di browser ini", baca()));
}
document.querySelectorAll("nav button").forEach(b => b.onclick = () => tab(b.dataset.tab));
