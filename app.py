#!/usr/bin/env python3
"""SubnetPulse — Bittensor subnet health & risk radar (Track 2 prototype).

Data: Taosis public API (no key, 1,000 calls/day/IP, read-only GET).
Docs: https://taosis.com/api-docs  Base: https://taosis.com/api/backend
Fallback: bundled sample_snapshot.json (labelled, never passed off as live).

Usage:
  python3 app.py                 # dashboard at http://127.0.0.1:8765
  python3 app.py --cli           # top/bottom table in terminal
  python3 app.py --cli --netuid 64
  python3 app.py --json          # full report JSON to stdout
  python3 app.py --offline --cli # force bundled snapshot
No API key, no wallet, no signing. Read-only.
"""
from __future__ import annotations
import argparse, csv, io, json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from scoring import build_report

BASE = os.environ.get("TAOSIS_BASE", "https://taosis.com/api/backend")
HERE = os.path.dirname(os.path.abspath(__file__))
_cache = {"at": 0.0, "report": None}

def fetch_rows(timeout=30):
    req = urllib.request.Request(BASE + "/markets/subnets?spark=0",
                                 headers={"User-Agent": "SubnetPulse/0.1 (hackathon prototype)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r), r.headers.get("X-RateLimit-Remaining")

def get_report(offline=False, ttl=300):
    now = time.time()
    if not offline and _cache["report"] and now - _cache["at"] < ttl:
        return _cache["report"]
    fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if not offline:
        try:
            rows, remaining = fetch_rows()
            rep = build_report(rows, source=f"live: {BASE}/markets/subnets?spark=0",
                               fetched_at=fetched)
            rep["rate_limit_remaining"] = remaining
            _cache.update(at=now, report=rep)
            return rep
        except Exception as e:  # honest fallback, labelled in output
            print(f"[warn] live fetch failed ({e}); using bundled snapshot", file=sys.stderr)
    with open(os.path.join(HERE, "sample_snapshot.json")) as f:
        snap = json.load(f)
    rep = build_report(snap["rows"],
                       source=f"OFFLINE snapshot captured {snap['captured_at']} (not live)",
                       fetched_at=fetched)
    return rep

HISTORY = os.path.join(HERE, "history.json")
def load_history():
    try:
        with open(HISTORY) as f: return json.load(f)
    except Exception:
        return {"snapshots": []}
def attach_trend(rep):
    """Attach score delta vs the most recent stored snapshot (real history)."""
    hist = load_history().get("snapshots", [])
    prev = hist[-1] if hist else None
    rep["history_snapshots"] = len(hist)
    rep["trend_baseline_at"] = prev["at"] if prev else None
    for r in rep["subnets"]:
        old = (prev or {}).get("scores", {}).get(str(r["netuid"]))
        r["prev_score"] = old
        r["score_delta"] = round(r["score"] - old, 1) if (old is not None and r["score"] is not None) else None
    movers = [r for r in rep["subnets"] if r["score_delta"] is not None]
    rep["top_movers"] = [{"netuid": r["netuid"], "name": r["name"], "score": r["score"],
                          "score_delta": r["score_delta"]}
                         for r in sorted(movers, key=lambda x: -abs(x["score_delta"]))[:10]]
    return rep
def save_snapshot(rep):
    hist = load_history()
    hist["snapshots"].append({"at": rep["fetched_at"], "source": rep["source"],
        "scores": {str(r["netuid"]): r["score"] for r in rep["subnets"] if r["score"] is not None}})
    with open(HISTORY, "w") as f: json.dump(hist, f, indent=1)
    return len(hist["snapshots"])
def to_csv(rep):
    buf = io.StringIO(); w = csv.writer(buf)
    w.writerow(["netuid","name","score","prev_score","score_delta","coverage_pct","pool_tao","price_tao","apr","emission_pct","change_7d","prune_rank","alerts"])
    for r in rep["subnets"]:
        w.writerow([r["netuid"],r["name"],r["score"],r.get("prev_score"),r.get("score_delta"),r["coverage_pct"],
                    r["pool_tao"],r["price_tao"],r["apr"],r["emission_pct"],r["change_7d"],r["prune_rank"],
                    "; ".join(a["level"]+": "+a["message"] for a in r["alerts"])])
    return buf.getvalue()
def badge_svg(r):
    score = r["score"] if r["score"] is not None else "—"
    color = "#2ea043" if (r["score"] or 0) >= 70 else "#d29922" if (r["score"] or 0) >= 50 else "#f85149"
    label = f"SN{r['netuid']} health"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="170" height="20">'
            f'<rect width="170" height="20" rx="3" fill="#24292f"/>'
            f'<rect x="105" width="65" height="20" rx="3" fill="{color}"/>'
            f'<text x="8" y="14" fill="#fff" font-family="Verdana" font-size="11">{label}</text>'
            f'<text x="118" y="14" fill="#fff" font-family="Verdana" font-size="11">{score}/100</text></svg>')

def print_cli(rep, netuid=None, top=15):
    print(f"SubnetPulse — {rep['subnet_count']} subnets | {rep['source']} | {rep['fetched_at']}")
    print(f"Subnets with critical alerts: {rep['critical_alert_subnets']}\n")
    rows = rep["subnets"]
    if netuid is not None:
        rows = [r for r in rows if r["netuid"] == netuid]
        if not rows:
            print(f"netuid {netuid} not found"); return 1
    else:
        rows = rows[:top] + ([{"netuid": "…", "name": "bottom 5", "score": None,
                               "components": [], "alerts": []}] + rep["subnets"][-5:]
                              if len(rep["subnets"]) > top + 5 else [])
    for r in rows:
        if r["score"] is None and not r["components"]:
            print(f"  {r['name']}"); continue
        print(f"SN{r['netuid']:<4} {str(r['name'])[:22]:<22} score {r['score']:>5} "
              f"(coverage {r['coverage_pct']}%)  pool {r['pool_tao']:,.0f}τ  "
              f"α {r['price_tao']:.5f}τ  APR {((r['apr'] or 0)*100):.1f}%  "
              f"7d {((r['change_7d'] or 0)*100):+.1f}%"
              + (f"  Δ{r['score_delta']:+.1f} vs {rep.get('trend_baseline_at','')[:10]}" if r.get("score_delta") is not None else ""))
        for c in r["components"]:
            print(f"      {c['name']:<24} {c['score']:>5}  {c['reason']}")
        for a in r["alerts"]:
            print(f"      [{a['level'].upper()}] {a['message']}")
    return 0

DASH = """<!doctype html><html lang=en><meta charset=utf-8>
<title>SubnetPulse — Bittensor Health & Risk Radar</title>
<meta name=viewport content="width=device-width,initial-scale=1">
<style>body{font-family:system-ui;margin:2rem auto;max-width:980px;padding:0 1rem;background:#0b0c0e;color:#e8e8e8}
table{border-collapse:collapse;width:100%}td,th{padding:.45rem .6rem;border-bottom:1px solid #2a2d33;text-align:left}
tr[data-netuid]{cursor:pointer}tr[data-netuid]:hover{background:#171a1f}.crit{color:#ff6b6b}.warn{color:#ffb454}
.score{font-weight:700}.muted{color:#9aa0a6}input{background:#171a1f;color:#eee;border:1px solid #333;padding:.5rem;border-radius:.4rem;width:16rem}
#detail{background:#12141a;border:1px solid #2a2d33;border-radius:.6rem;padding:1rem;margin:1rem 0;white-space:pre-wrap}</style>
<h1>SubnetPulse</h1><p class=muted>Bittensor subnet health &amp; risk radar — explainable score, deregistration / APR-collapse / owner-selling alerts. Read-only, no wallet.</p>
<p id=meta class=muted>loading…</p><input id=q placeholder="filter name or netuid…">
<div id=detail hidden></div><table><thead><tr><th>Subnet<th>Score<th>Pool τ<th>α price τ<th>APR<th>7d<th>Δ score<th>Alerts</thead><tbody id=tb></tbody></table>
<script>
let DATA=null;
fetch('/api/report').then(r=>r.json()).then(d=>{DATA=d;
 meta.textContent=d.subnet_count+' subnets · '+d.source+' · '+d.fetched_at+' · critical-alert subnets: '+d.critical_alert_subnets;
 render('');});
function render(q){tb.innerHTML=DATA.subnets.filter(s=>!q||String(s.netuid).includes(q)||(s.name||'').toLowerCase().includes(q))
 .map(s=>`<tr data-netuid="${s.netuid}"><td>SN${s.netuid} ${s.name||''}<td class=score>${s.score??'—'} <span class=muted>(${s.coverage_pct}%)</span>
 <td>${s.pool_tao?Math.round(s.pool_tao).toLocaleString():'—'}<td>${s.price_tao?.toFixed(5)??'—'}
 <td>${s.apr!=null?(s.apr*100).toFixed(1)+'%':'—'}<td>${s.change_7d!=null?(s.change_7d*100).toFixed(1)+'%':'—'}
 <td>${s.score_delta!=null?(s.score_delta>0?'+':'')+s.score_delta:'—'}
 <td>${s.alerts.map(a=>`<span class=${a.level=='critical'?'crit':'warn'}>${a.level}</span>`).join(' ')}</tr>`).join('');
 document.querySelectorAll('tr[data-netuid]').forEach(tr=>tr.onclick=()=>show(+tr.dataset.netuid));}
function show(id){const s=DATA.subnets.find(x=>x.netuid==id);detail.hidden=false;
 detail.textContent=`SN${s.netuid} ${s.name} — score ${s.score} (coverage ${s.coverage_pct}%)\\n`+
 s.components.map(c=>`• ${c.name}: ${c.score} (w${c.weight}) — ${c.reason}`).join('\\n')+
 (s.alerts.length?'\\n'+s.alerts.map(a=>'['+a.level.toUpperCase()+'] '+a.message).join('\\n'):'\\nNo alerts.');}
q.oninput=e=>render(e.target.value.toLowerCase());
</script></html>"""

class Handler(BaseHTTPRequestHandler):
    offline = False
    def do_GET(self):
        if self.path.startswith("/badge/"):
            try: nid = int(self.path.split("/")[2].split(".")[0])
            except Exception: nid = -1
            rep = attach_trend(get_report(offline=self.offline))
            row = next((r for r in rep["subnets"] if r["netuid"] == nid), None)
            if not row: self.send_response(404); self.end_headers(); return
            body, ctype = badge_svg(row).encode(), "image/svg+xml"
        elif self.path.startswith("/api/report.csv"):
            body, ctype = to_csv(attach_trend(get_report(offline=self.offline))).encode(), "text/csv"
        elif self.path.startswith("/api/report"):
            body = json.dumps(attach_trend(get_report(offline=self.offline))).encode()
            ctype = "application/json"
        elif False:
            body = json.dumps(get_report(offline=self.offline)).encode()
            ctype = "application/json"
        elif self.path in ("/", "/index.html"):
            body, ctype = DASH.encode(), "text/html; charset=utf-8"
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cli", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--offline", action="store_true"); ap.add_argument("--netuid", type=int)
    ap.add_argument("--top", type=int, default=15); ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--csv", action="store_true"); ap.add_argument("--snapshot", action="store_true")
    ap.add_argument("--watch", help="comma netuids, e.g. 64,40,1")
    a = ap.parse_args()
    if a.cli or a.json or a.netuid is not None or a.csv or a.snapshot or a.watch:
        rep = attach_trend(get_report(offline=a.offline))
        if a.snapshot:
            print(f"snapshot saved ({save_snapshot(rep)} total) at {rep['fetched_at']}"); return 0
        if a.watch:
            ids = {int(x) for x in a.watch.split(",") if x.strip()}
            rep["subnets"] = [r for r in rep["subnets"] if r["netuid"] in ids]
            rep["subnet_count"] = len(rep["subnets"])
        if a.csv:
            print(to_csv(rep), end=""); return 0
        if a.json:
            print(json.dumps(rep, indent=1)); return 0
        return print_cli(rep, netuid=a.netuid, top=a.top)
    Handler.offline = a.offline
    print(f"SubnetPulse dashboard: http://127.0.0.1:{a.port}  (Ctrl-C to stop)")
    HTTPServer(("127.0.0.1", a.port), Handler).serve_forever()
    return 0

if __name__ == "__main__":
    sys.exit(main())
