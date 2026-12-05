"""SubnetPulse scoring — explainable subnet health score (0-100).

Every component returns (score_0_100, weight, reason) or None when the
underlying field is missing. Missing data is never treated as zero:
weights are renormalised over the components that are present and the
coverage percentage is reported alongside the score.
"""
from __future__ import annotations
import math

def _clamp(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))

def _num(row, key):
    v = row.get(key)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None

def components(row: dict, max_prune_rank: int | None = None):
    out = []  # (name, score, weight, reason)

    pool = _num(row, "tao_reserve")
    if pool is not None and pool > 0:
        # log scale: 100 TAO pool -> ~33, 10k -> ~67, 190k -> ~88
        s = _clamp((math.log10(pool) - 1) / 4.5 * 100)
        out.append(("Liquidity", s, 20, f"{pool:,.0f} τ in pool"))

    em = _num(row, "emission_pct")
    if em is not None:
        s = _clamp(em / 8.0 * 100)  # ~8% of emission = top tier
        out.append(("Emission share", s, 15, f"{em:.2f}% of network emission"))

    apr, med = _num(row, "apr"), _num(row, "apr_median_30d")
    if row.get("apr_collapsed"):
        out.append(("Yield stability", 10.0, 15, "APR collapsed vs 30d median"))
    elif apr is not None and med:
        ratio = apr / med
        s = _clamp(100 - abs(1 - ratio) * 120)
        out.append(("Yield stability", s, 15,
                    f"APR {apr*100:.1f}% vs 30d median {med*100:.1f}%"))
    elif apr is not None:
        out.append(("Yield stability", 60.0, 15, f"APR {apr*100:.1f}% (no median)"))

    c7, c30 = _num(row, "change_7d"), _num(row, "change_30d")
    if c7 is not None or c30 is not None:
        vals = [v for v in (c7, c30) if v is not None]
        avg = sum(vals) / len(vals)
        s = _clamp(50 + avg * 150)  # +33% avg -> 100, -33% -> 0
        lbl = " / ".join(f"{v*100:+.1f}%" for v in vals)
        out.append(("Price momentum", s, 10, f"α price {lbl} (7d/30d)"))

    flow = _num(row, "net_flow_24h")
    if flow is not None and pool:
        rel = flow / pool
        s = _clamp(50 + rel * 800)  # +/-6.25% of pool per day saturates
        out.append(("Net flow 24h", s, 10, f"{flow:+,.0f} τ net staking flow"))

    top10, nak = _num(row, "top10_share"), _num(row, "nakamoto")
    if top10 is not None:
        share = top10 if top10 <= 1 else top10 / 100
        s = _clamp(100 - share * 110)
        extra = f", Nakamoto {nak:.0f}" if nak is not None else ""
        out.append(("Holder concentration", s, 10,
                    f"top-10 hold {share*100:.1f}%{extra}"))

    sold = _num(row, "owner_sold_share_30d")
    if sold is not None:
        share = sold if sold <= 1 else sold / 100
        s = _clamp(100 - share * 250)
        out.append(("Owner alignment", s, 10,
                    f"owner net-sold {share*100:.1f}% of holdings (30d)"))

    rank = _num(row, "prune_rank")
    if rank is not None and max_prune_rank:
        # rank 1 = first to be pruned on deregistration; higher = safer
        s = _clamp(rank / max_prune_rank * 100)
        out.append(("Deregistration safety", s, 10,
                    f"prune rank {rank:.0f} of {max_prune_rank} (1 = pruned first)"))
    return out

def alerts(row: dict):
    a = []
    rank = _num(row, "prune_rank")
    if rank is not None and rank <= 5:
        a.append(("critical", f"Deregistration queue #{rank:.0f} — first in line to be pruned"))
    elif rank is not None and rank <= 15:
        a.append(("warn", f"Deregistration queue #{rank:.0f}"))
    if row.get("apr_collapsed"):
        a.append(("critical", "Validator APR collapsed vs its 30-day median"))
    if row.get("emitting") is False:
        a.append(("warn", "Not emitting — subnet receives no emission"))
    sold = _num(row, "owner_sold_share_30d")
    if sold is not None:
        share = sold if sold <= 1 else sold / 100
        if share >= 0.20:
            a.append(("critical", f"Owner net-sold {share*100:.0f}% of holdings in 30d"))
        elif share >= 0.05:
            a.append(("warn", f"Owner net-sold {share*100:.0f}% of holdings in 30d"))
    c7 = _num(row, "change_7d")
    if c7 is not None and c7 <= -0.30:
        a.append(("warn", f"α price {c7*100:.0f}% in 7 days"))
    flow, pool = _num(row, "net_flow_24h"), _num(row, "tao_reserve")
    if flow is not None and pool and flow / pool <= -0.03:
        a.append(("warn", f"Net outflow {flow:,.0f} τ in 24h ({flow/pool*100:.1f}% of pool)"))
    top10 = _num(row, "top10_share")
    if top10 is not None:
        share = top10 if top10 <= 1 else top10 / 100
        if share >= 0.80:
            a.append(("warn", f"Top-10 holders control {share*100:.0f}% of α"))
    return [{"level": lv, "message": m} for lv, m in a]

def score_subnet(row: dict, max_prune_rank: int | None = None) -> dict:
    comps = components(row, max_prune_rank)
    total_w = sum(w for _, _, w, _ in comps)
    score = (sum(s * w for _, s, w, _ in comps) / total_w) if total_w else None
    return {
        "netuid": row.get("netuid"), "name": row.get("name"),
        "score": round(score, 1) if score is not None else None,
        "coverage_pct": round(total_w),  # weights sum to 100 when complete
        "components": [{"name": n, "score": round(s, 1), "weight": w, "reason": r}
                       for n, s, w, r in comps],
        "alerts": alerts(row),
        "price_tao": _num(row, "price_tao"), "pool_tao": _num(row, "tao_reserve"),
        "apr": _num(row, "apr"), "emission_pct": _num(row, "emission_pct"),
        "change_24h": _num(row, "change_24h"), "change_7d": _num(row, "change_7d"),
        "prune_rank": _num(row, "prune_rank"), "holders": row.get("holders"),
        "description": row.get("description"),
    }

def build_report(rows: list[dict], source: str, fetched_at: str) -> dict:
    rows = [r for r in rows if isinstance(r, dict) and r.get("netuid") not in (None, 0)]
    ranks = [r["prune_rank"] for r in rows if isinstance(r.get("prune_rank"), (int, float))]
    max_rank = int(max(ranks)) if ranks else None
    scored = [score_subnet(r, max_rank) for r in rows]
    scored.sort(key=lambda x: (x["score"] is None, -(x["score"] or 0)))
    crit = [s for s in scored if any(a["level"] == "critical" for a in s["alerts"])]
    return {"source": source, "fetched_at": fetched_at, "subnet_count": len(scored),
            "critical_alert_subnets": len(crit), "subnets": scored}
