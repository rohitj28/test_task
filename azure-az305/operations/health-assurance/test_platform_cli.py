"""AI-assisted synthetic reference, experimental. Python 3.11+. Offline CLI regression.
Run python -m unittest test_platform_cli.py from this directory.
Rollback: revert this test commit; no infrastructure changes.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REQUIRED = ["private_dns","private_endpoint","dependency"]
SCRIPT = Path(__file__).with_name("platform_gate.py")

class GateCLI(unittest.TestCase):
    def setUp(self):
        self.data = {"now":"2026-01-01T12:00:00+00:00",
                     "approved":{n:["synthetic"] for n in REQUIRED},
                     "samples":[{"check":n,"source":"synthetic","ok":True,
                                 "timestamp":f"2026-01-01T{t}:00+00:00"}
                                for n in REQUIRED for t in ("11:50","11:55","12:00")]}
    def run_gate(self, expected):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"evidence.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            result = subprocess.run([sys.executable,str(SCRIPT),str(path)],
                                    capture_output=True,text=True,timeout=10)
        self.assertEqual(result.returncode,expected,result.stderr)
        output = json.loads(result.stdout)
        self.assertIs(output["candidate"], expected == 0)
        return output
    def test_candidate(self):
        self.run_gate(0)
    def test_missing_check(self):
        self.data["samples"] = [r for r in self.data["samples"] if r["check"] != REQUIRED[0]]
        self.run_gate(2)
    def test_failed_probe(self):
        self.data["samples"][1]["ok"] = False
        self.run_gate(2)
    def test_unapproved_source(self):
        self.data["approved"][REQUIRED[0]] = ["other"]
        self.run_gate(2)
    def test_future_timestamp(self):
        self.data["samples"][0]["timestamp"] = "2026-01-01T12:01:00+00:00"
        self.run_gate(3)
    def test_unknown_check(self):
        self.data["samples"][0]["check"] = "unknown"
        self.run_gate(3)
    def test_non_boolean_probe(self):
        self.data["samples"][0]["ok"] = 1
        self.run_gate(3)
    def test_unapproved_future_sample(self):
        self.data["samples"][0]["source"] = "other"
        self.data["samples"][0]["timestamp"] = "2026-01-01T12:01:00+00:00"
        self.run_gate(3)
    def test_quorum_missing(self):
        self.data["min_sources"] = 2
        self.run_gate(2)
    def test_quorum_success(self):
        self.data["min_sources"] = 2
        for n in REQUIRED:
            self.data["approved"][n].append("second")
        self.data["samples"] += [{**r, "source": "second"} for r in self.data["samples"]]
        self.run_gate(0)
    def test_quorum_duplicate_name(self):
        self.data["min_sources"] = 2
        for n in REQUIRED:
            self.data["approved"][n].append("synthetic")
        self.run_gate(2)
    def test_invalid_config(self):
        self.data["minutes"] = True
        self.run_gate(3)

    def test_boundary_conflict(self):
        self.data["samples"].append({**self.data["samples"][0], "ok": False})
        self.run_gate(2)
    def test_stale_opening(self):
        self.data["samples"][0]["timestamp"] = "2026-01-01T11:44:00+00:00"
        self.run_gate(2)
    def test_naive_clock(self):
        self.data["now"] = "2026-01-01T12:00:00"
        self.run_gate(3)
    def test_empty_evidence(self):
        self.data["samples"] = []
        self.run_gate(2)
    def test_invalid_gap(self):
        self.data["max_gap"] = 1.5
        self.run_gate(3)

    def test_diagnostic_quorum(self):
        self.data["min_sources"] = 2
        output = self.run_gate(2)
        for name in REQUIRED:
            self.assertEqual(output["diagnostics"][name], {
                "reasons": ["independent_quorum_not_met"],
                "stable_sources": 1, "observed_sources": 1})

    def test_diagnostic_failed_probe(self):
        self.data["samples"][1]["ok"] = False
        output = self.run_gate(2)
        self.assertIn("failed_probe_in_window",
                      output["diagnostics"][REQUIRED[0]]["reasons"])
        self.assertEqual(output["diagnostics"][REQUIRED[1]]["reasons"], [])

    def test_diagnostic_candidate(self):
        output = self.run_gate(0)
        for name in REQUIRED:
            self.assertEqual(output["diagnostics"][name], {
                "reasons": [], "stable_sources": 1, "observed_sources": 1})

    def test_equivalent_timezone(self):
        self.data["samples"][0]["timestamp"] = "2026-01-01T13:50:00+02:00"
        self.run_gate(0)

    def test_unapproved_malformed_source(self):
        self.data["samples"].append({**self.data["samples"][0],
                                     "source": "other", "ok": "true"})
        self.run_gate(3)

    def test_invalid_approved_mapping(self):
        self.data["approved"][REQUIRED[0]] = "synthetic"
        self.run_gate(3)

    def test_failure_at_closing_boundary(self):
        self.data["samples"].append({**self.data["samples"][2], "ok": False})
        output = self.run_gate(2)
        self.assertIn("failed_probe_in_window",
                      output["diagnostics"][REQUIRED[0]]["reasons"])

if __name__ == "__main__":
    unittest.main()
