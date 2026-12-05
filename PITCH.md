# SubnetPulse — Pitch (Track 2: Developer Tools & Infrastructure)

## Problem
Bittensor has 130+ live subnets. Explorers dump raw fields; operators and
dTAO stakers still cannot answer "is this subnet healthy, and what could kill
it?" without eyeballing a dozen numbers. The killers are quiet: a subnet
slides to the front of the deregistration queue, validator APR collapses vs
its 30-day median, the owner net-sells, holders concentrate, stake flows out.

## Product
SubnetPulse scores every live subnet 0–100 across 8 weighted, explainable
components (liquidity, emission share, yield stability, momentum, net flow,
holder concentration, owner alignment, deregistration safety). Every point
shows its reason. Missing data is never faked as zero — weights renormalise
and coverage % is printed next to every score.

On top: concrete risk alerts (deregistration queue, APR collapse, owner
selling, outflow, concentration), score trend vs stored snapshots with top
movers, watchlists, CSV/JSON export, and embeddable SVG health badges any
subnet can put in its README. Read-only: no wallet, no signing, no API key.

## Who it's for
Subnet operators (early warning before deregistration), stakers choosing
where to delegate, and builders who need a health signal via JSON/badge.

## Why now / differentiation
Explorers show numbers; SubnetPulse shows judgement with receipts — the
alert layer and transparent scoring do not exist in raw explorers. Zero
dependencies (Python stdlib), one free public API call for the whole network,
labelled offline fallback instead of silent stale data.

## Go-to-market
Free public dashboard + badges (distribution into every subnet README) →
paid alert tier (Telegram/webhook on score drops, queue entry, owner sells)
for operators/stakers → API tier for dashboards and bots.

## Roadmap
Second data source cross-check (Taostats / direct chain reads via Bittensor
SDK), daily snapshot history with trend charts, anomaly detection on score
velocity, Telegram alerts.

## Honest limits
Heuristic triage tool, not financial advice. Single provider today
(mitigated by labelled fallback + roadmap). Owner-selling data is sparse
upstream — shown as reduced coverage, never hidden.
