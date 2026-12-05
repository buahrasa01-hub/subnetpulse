# Riset API/data Bittensor gratis (2 Des 2026)

Verifikasi dari dokumentasi resmi/penyedia + uji live. Tidak ada kunci berbayar dipakai.

## 1. Taosis public API — DIPAKAI (tanpa kunci) ✅ terverifikasi live
- Dok: https://taosis.com/api-docs — "No key and no sign-up up to 1,000 calls
  a day per address"; read-only GET; base `https://taosis.com/api/backend`
  (dari contoh curl di dok: `https://taosis.com/api/backend/markets/subnets`).
- Endpoint kunci: `/markets/subnets?spark=0` (semua subnet: harga α, pool,
  APR + median 30d + flag collapse, emission %, flow 24h/7d, top10/HHI/
  Nakamoto, owner selling, prune_rank), `/markets/dereg` (antre deregistrasi),
  `/markets/stats`, `/markets/tao-usd`, `/network/movers`, `/markets/holders/{id}`,
  `/markets/conviction/{id}`.
- Uji live 2 Des 16:04–16:05 UTC: semua 200; `/markets/stats` →
  133 subnet terlacak, 1.893.601 τ di pool; TAO/USD $182.92;
  header `X-RateLimit-Remaining: 999` (batas 1.000/hari/IP, reset 00:00 UTC, 429 bila lewat).
- Batas/risiko: pihak ketiga (bukan API resmi Bittensor), field owner_*
  sering null, TAO/USD dari CoinGecko. Mitigasi: label sumber + snapshot
  fallback + rencana sumber kedua.

## 2. Taostats API — gratis tapi wajib kunci (belum diambil)
- Dok: https://taostats.io/docs/api-reference — base `https://api.taostats.io`,
  header `Authorization: <key>` (tanpa Bearer).
- Free tier resmi: 1 API key, **5 credits/menit, 10.000 credits/bulan**
  (halaman akun Taostats Pro). Perlu daftar akun (jalur parent/Bayu, bukan malam ini).
- Cocok jadi sumber pembanding/cross-check sebelum submit.

## 3. bittensor.ai API — gratis tapi wajib kunci
- Explorer plan $0: 1 key, 500 req/hari, 10 req/menit; base
  `https://api.bittensor.ai/api/v2`. Tanpa key = 401 (kecuali OpenAPI spec).

## 4. SDK resmi bittensor (Python) — gratis, tanpa kunci
- Dok: https://www.bittensor.com/docs/concepts/client — `bt.Subtensor()`
  default finney mainnet; `subnets.all()`, `subnets.metagraph(netuid)`
  (stake, incentive, emission, validator permit per neuron).
- Beban: dependensi berat (torch di metagraph lama) + endpoint publik bisa
  rate-limit; untuk prototipe malam ini API JSON jauh lebih ringan.
  Rencana: mode `--sdk` opsional sebagai verifikasi on-chain langsung.

## 5. RPC publik
- OnFinality: `wss://bittensor-finney.api.onfinality.io/public-ws` /
  `https://bittensor-finney.api.onfinality.io/public` (tutorial resmi mereka).
- Dwellir: free plan 20 resp/dtk, 100 rb/hari tapi wajib API key.

## Kesimpulan
Track 2 (monitoring/analytics) bisa dibangun penuh tanpa biaya/kunci lewat
Taosis; Taostats free + SDK resmi jadi jalur penguat kredibilitas sebelum submit.
Track 3 (inference subnet, mis. Chutes/Targon) umumnya butuh API key/akun
subnet — lebih banyak gesekan registrasi, jadi Track 2 dipilih.
