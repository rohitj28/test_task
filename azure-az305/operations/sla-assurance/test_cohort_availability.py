"""AI-assisted synthetic regression cases."""
import unittest
from cohort_availability import assess_cohorts

class Cohorts(unittest.TestCase):
    def data(self):
        return dict(window_start="2026-01-01T00:00:00Z",
                    window_end="2026-01-01T01:00:00Z", target_percent=99.9,
                    evidence_complete=True, cohorts=[
                        dict(id="A", population=25, evidence_complete=True,
                             outages=[dict(start="2026-01-01T00:00:00Z", end="2026-01-01T01:00:00Z")]),
                        dict(id="B", population=75, evidence_complete=True, outages=[])])
    def test_partial(self):
        self.assertEqual(assess_cohorts(self.data())["observed_weighted_availability_percent"], 75)
    def test_unknown(self):
        d=self.data(); d["cohorts"][0]["evidence_complete"]=False
        self.assertEqual(assess_cohorts(d)["status"], "unknown")
    def test_duplicate(self):
        d=self.data(); d["cohorts"][1]["id"]="A"
        with self.assertRaises(ValueError): assess_cohorts(d)
    def test_invalid_population(self):
        d=self.data(); d["cohorts"][0]["population"]=True
        with self.assertRaises(ValueError): assess_cohorts(d)
    def test_empty(self):
        d=self.data(); d["cohorts"]=[]
        with self.assertRaises(ValueError): assess_cohorts(d)
    def test_breach(self):
        self.assertEqual(assess_cohorts(self.data())["status"], "breached")
    def test_overlapping_outages(self):
        d = self.data()
        d["cohorts"][0]["outages"].append(dict(start="2026-01-01T00:15:00Z", end="2026-01-01T00:45:00Z"))
        self.assertEqual(assess_cohorts(d)["observed_weighted_availability_percent"], 75)

    def test_service_evidence_missing(self):
        d = self.data()
        d["evidence_complete"] = False
        self.assertEqual(assess_cohorts(d)["status"], "unknown")

    def test_invalid_targets(self):
        for target in (True, "99.9", None, float("nan"), float("inf"), -1, 101):
            with self.subTest(target=target):
                d = self.data()
                d["target_percent"] = target
                with self.assertRaises(ValueError):
                    assess_cohorts(d)
