import json, os, sys
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import get_report, attach_trend, to_csv, badge_svg

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        rep = attach_trend(get_report())
        if "format=csv" in self.path:
            body, ctype = to_csv(rep).encode(), "text/csv"
        elif "badge=" in self.path:
            nid = int(self.path.split("badge=")[1].split("&")[0])
            row = next((r for r in rep["subnets"] if r["netuid"] == nid), None)
            if not row:
                self.send_response(404); self.end_headers(); return
            body, ctype = badge_svg(row).encode(), "image/svg+xml"
        else:
            body, ctype = json.dumps(rep).encode(), "application/json"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "s-maxage=300, stale-while-revalidate=600")
        self.end_headers(); self.wfile.write(body)
