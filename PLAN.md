# PLAN — 2026 Bittensor Global Hackathon (HackQuest)

## Konsep terpilih: SubnetPulse (Track 2)
- **Track 2: Developer Tools & Infrastructure — pool $3.000**
  (1st $1.500, 2nd $1.000, 5× $100 community). Kategori resmi: monitoring &
  analytics subnet health/emissions/rankings/anomalies.
- Produk: skor kesehatan subnet 0–100 yang terjelaskan per komponen +
  alert risiko (deregistrasi, APR collapse, owner selling, konsentrasi,
  outflow) dari data live, dashboard + CLI + JSON, tanpa kunci/wallet.
- Kenapa ini: build kecil tapi nyata & jalan malam ini juga (132 subnet live);
  Track 3 butuh key/akun inference subnet; Track 1 (bangun subnet + testnet
  NetUID) terlalu berat untuk peluang menang realistis.
- Status prototipe: SELESAI & teruji lokal (lihat README; 4 unit test lulus,
  CLI/dashboard/JSON/offline jalan dengan data live 2 Des 2026).

## Fakta lomba (halaman resmi HackQuest, dicek 2 Des 2026)
- Periode 27 Nov 2026 – **12 Jan 2027, 23:59 UTC+8 = 22:59 WIB** (roster lock).
- Tim 1–5 orang, 18+, worldwide; 1 orang 1 tim 1 proyek.
- Deliverables: overview + track, **GitHub repo open-source + prototipe jalan**,
  **demo video**, pitch singkat (deck/tulisan GTM). Testnet NetUID hanya Track 1.
- Payout: USDC on-chain ≤30 hari setelah pengumuman, **KYC/sanctions check**,
  penerima wajib sediakan wallet address valid.
- Proyek lama boleh hanya dengan disclosure; yang dinilai kode baru selama hackathon.
- URL: https://hackquest.io/en//hackathons/2026-Bittensor-Global-Hackathon

## Sisa langkah (belum dikerjakan — jalur parent/Bayu)
1. **Registrasi HackQuest** + buat tim/proyek Track 2 (login — parent).
   Belum terdaftar; jangan klaim terdaftar sebelum bukti layar.
2. **GitHub repo publik**: push folder ini (README sudah siap); tambah LICENSE (MIT).
3. Penguat sebelum submit (opsional, urut nilai):
   a. Sumber kedua: kunci Taostats free (daftar akun) untuk cross-check,
      atau mode SDK bittensor untuk baca chain langsung.
   b. Riwayat skor (snapshot harian → tren/alert perubahan), watchlist netuid,
      ekspor CSV, badge skor per subnet untuk README subnet lain.
   c. Deploy dashboard publik (mis. Vercel/Render free) — URL live untuk juri.
4. **Demo video** 2–3 menit: masalah → dashboard live → klik SN64 (skor 80,9)
   → SN40 alert kritis deregistrasi → CLI/JSON → penutup. Naskah dari README.
5. **Pitch singkat**: pengguna (operator subnet, staker dTAO), beda dari
   explorer mentah (skor terjelaskan + alert), GTM (free tier → alert berbayar),
   roadmap (sumber kedua, riwayat, notifikasi Telegram).
6. Submit sebelum **12 Jan 2027 22:59 WIB** — target internal 10 Jan.
7. Bila menang: **KYC payout** + wallet USDC (jaringan sesuai instruksi
   penyelenggara saat itu; verifikasi dari sumber resmi, jangan tebak).

## Risiko jujur
- Ketergantungan satu API pihak ketiga (Taosis) — mitigasi di langkah 3a.
- Skor heuristik: posisikan sebagai alat triase, bukan nasihat finansial.
- Kompetisi Track 2 bisa berisi tool yang lebih matang; keunggulan kita:
  alert risiko yang tidak ditampilkan explorer + transparansi skor/coverage.
