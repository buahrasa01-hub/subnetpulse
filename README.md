# SubnetPulse — Bittensor Subnet Health & Risk Radar

**2026 Bittensor Global Hackathon (HackQuest) · Track 2: Developer Tools & Infrastructure**
Category from the official track list: *"Monitoring and analytics: Provide real-time
visibility into subnet health, emissions, rankings, and consensus anomalies."*

**Live demo:** https://subnetpulse-buahrasa01.vercel.app · **Demo video:** `subnetpulse-demo.mp4` in this repo · **Pitch:** `PITCH.md`

Explorers show raw numbers. Subnet operators and stakers still have to answer
"is this subnet healthy, and what could kill it?" by eyeballing a dozen fields.
SubnetPulse turns live subnet data into one **explainable** health score (0–100)
plus concrete risk alerts — every point of the score shows its reason.

## What it does

- Scores all live subnets (132 at first run) on 7 weighted components:
  liquidity (pool τ, log scale), emission share, yield stability (APR vs its
  30-day median, incl. APR-collapse flag), price momentum (7d/30d), 24h net
  staking flow relative to pool, holder concentration (top-10 share +
  Nakamoto coefficient), owner alignment (owner net-selling, 30d), and
  deregistration safety (prune-queue rank).
- **Missing data is never faked as zero** — weights renormalise over present
  components and a coverage % is shown next to every score.
- Alerts: deregistration queue top-15 (critical ≤5), APR collapse, owner
  net-sold ≥5%/20% of holdings, not emitting, α −30% in 7d, net outflow
  ≥3% of pool/day, top-10 concentration ≥80%.
- Dashboard (searchable table + click-through score breakdown), CLI table,
  and JSON report. Read-only: no wallet, no signing, no API key.
- **Score trend**: snapshots stored in `history.json`; every score shows its
  delta vs the baseline snapshot, plus top movers (`--snapshot` appends).
- **Watchlist** (`--watch 64,40`), **CSV export** (`--csv`), and embeddable
  **SVG health badges** (`/badge/64.svg`) for subnet READMEs.

## Data source (free, no key)

[Taosis public API](https://taosis.com/api-docs) — read-only JSON,
**no key / no sign-up up to 1,000 calls/day per IP**, base
`https://taosis.com/api/backend`, endpoint used:
`GET /markets/subnets?spark=0` (one call = every subnet; cached 5 min here,
so a dashboard refresh costs 1 call). Taosis reads chain state/index;
TAO/USD comes from CoinGecko (not used in scoring).

Fallbacks if Taosis is unreachable: the app serves a clearly-labelled bundled
snapshot (`sample_snapshot.json`, captured 2026-12-02) and says so in the UI/CLI.
Planned second source: Taostats free tier (1 key, 5 credits/min, 10,000/month)
and/or the official `bittensor` Python SDK against a public finney endpoint —
see `RESEARCH.md`.

## Run it

Requires Python 3.10+ only (standard library, zero dependencies).

```bash
python3 app.py                  # dashboard http://127.0.0.1:8765
python3 app.py --cli            # top 15 + bottom 5 in terminal
python3 app.py --cli --netuid 64
python3 app.py --json > report.json
python3 app.py --offline --cli  # bundled snapshot, no network
python3 app.py --watch 64,40 --cli
python3 app.py --csv > report.csv
python3 app.py --snapshot       # append today's scores to history.json
python3 -m unittest discover -s tests -v
```

## Example (live, 2026-12-02 16:05 UTC)

```
SubnetPulse — 132 subnets | live: https://taosis.com/api/backend/markets/subnets?spark=0
Subnets with critical alerts: 8
SN64   Chutes   score  80.9 (coverage 90%)  pool 188,900τ  α 0.05869τ  APR 34.7%  7d -2.4%
SN40   Ralph    score  37.1 ... [CRITICAL] Deregistration queue #1 — first in line to be pruned
```

## Honest limits

- Score weights are a transparent heuristic, not a forecast or financial advice.
- Owner-selling fields are null for many subnets upstream → coverage <100%
  (shown, not hidden).
- Single data provider in this prototype; cross-checking against Taostats /
  direct chain reads via the Bittensor SDK is the next step (PLAN.md).

## Layout

`app.py` (fetch/cache/CLI/dashboard/trend/CSV/badge) · `scoring.py` (score +
alerts, pure functions) · `api/report.py` (serverless deploy) · `index.html`
· `history.json` (score snapshots) · `tests/test_scoring.py`
· `sample_snapshot.json` (offline fallback) · `PITCH.md` · `RESEARCH.md`
