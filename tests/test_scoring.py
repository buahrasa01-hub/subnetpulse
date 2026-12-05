import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scoring import score_subnet, build_report, alerts

HEALTHY = {"netuid": 64, "name": "Chutes", "tao_reserve": 188900, "emission_pct": 7.5,
           "apr": 0.35, "apr_median_30d": 0.36, "change_7d": -0.02, "change_30d": -0.12,
           "net_flow_24h": -855, "top10_share": 0.45, "nakamoto": 12,
           "owner_sold_share_30d": 0.0, "prune_rank": 110, "price_tao": 0.059}
RISKY = {"netuid": 40, "name": "Ralph", "tao_reserve": 300, "emission_pct": 0.01,
         "apr_collapsed": True, "change_7d": -0.45, "change_30d": -0.6,
         "net_flow_24h": -40, "top10_share": 0.9, "owner_sold_share_30d": 0.3,
         "prune_rank": 1, "price_tao": 0.0014}

class TestScoring(unittest.TestCase):
    def test_healthy_beats_risky(self):
        self.assertGreater(score_subnet(HEALTHY, 132)["score"],
                           score_subnet(RISKY, 132)["score"])
    def test_missing_data_renormalised_not_zero(self):
        r = score_subnet({"netuid": 1, "name": "Sparse", "tao_reserve": 100000}, 132)
        self.assertLess(r["coverage_pct"], 100)
        self.assertGreater(r["score"], 50)  # liquidity alone, not dragged to ~17
    def test_critical_alerts(self):
        msgs = [a["message"] for a in alerts(RISKY) if a["level"] == "critical"]
        self.assertTrue(any("Deregistration" in m for m in msgs))
        self.assertTrue(any("APR collapsed" in m for m in msgs))
        self.assertTrue(any("Owner net-sold" in m for m in msgs))
    def test_report_excludes_root_and_sorts(self):
        rep = build_report([{"netuid": 0, "name": "root"}, RISKY, HEALTHY], "t", "t")
        self.assertEqual(rep["subnet_count"], 2)
        self.assertEqual(rep["subnets"][0]["netuid"], 64)
        self.assertEqual(rep["critical_alert_subnets"], 1)

if __name__ == "__main__":
    unittest.main()

class TestTrendCsvBadge(unittest.TestCase):
    def test_trend_csv_badge(self):
        import app as A
        rep = A.attach_trend(A.get_report(offline=True))
        self.assertIn("top_movers", rep)
        self.assertTrue(A.to_csv(rep).startswith("netuid,name,score"))
        self.assertIn("<svg", A.badge_svg(rep["subnets"][0]))
        watch = [r for r in rep["subnets"] if r["netuid"] in {64, 40}]
        self.assertEqual(len(watch), 2)
