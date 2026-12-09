"""AI-assisted synthetic regression tests."""
import unittest
from restoration_gate import evaluate

class RestorationTests(unittest.TestCase):
    def fixture(self):
        return dict(as_of="2026-01-01T01:00:00Z", mitigation_at="2026-01-01T00:50:00Z",
                    source_failure_domains={"client-a": "zone-a", "client-b": "zone-b"},
                    required_paths=["private-dns"], monitoring_fresh=True, owner_confirmed=True,
                    probes=[dict(path="private-dns", source=s, at=f"2026-01-01T00:{minute}:30Z", ok=True)
                            for minute in range(55, 60) for s in ("client-a", "client-b")])
    def test_ready(self):
        r = evaluate(self.fixture())
        self.assertEqual(r["decision"], "eligible_for_manual_review")
        self.assertFalse(r["closure_authorized"])
    def test_duplicate_source(self):
        d = self.fixture()
        d["probes"][1]["source"] = "client-a"
        self.assertEqual(evaluate(d)["decision"], "hold")
    def test_failed_probe(self):
        d = self.fixture()
        d["probes"][0]["ok"] = False
        self.assertEqual(evaluate(d)["decision"], "hold")
    def test_future(self):
        d = self.fixture()
        d["probes"][0]["at"] = "2026-01-01T01:01:00Z"
        with self.assertRaises(ValueError):
            evaluate(d)
    def test_stale_monitoring(self):
        d = self.fixture()
        d["monitoring_fresh"] = False
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_blank_source(self):
        d = self.fixture()
        d["probes"][1]["source"] = " "
        with self.assertRaises(ValueError):
            evaluate(d)
    def test_unexpected_path(self):
        d = self.fixture()
        d["probes"][1]["path"] = "unknown"
        with self.assertRaises(ValueError):
            evaluate(d)
    def test_non_boolean_status(self):
        d = self.fixture()
        d["probes"][0]["ok"] = 1
        with self.assertRaises(ValueError):
            evaluate(d)
    def test_missing_required_path_evidence(self):
        d = self.fixture()
        d["required_paths"].append("hybrid-vpn")
        self.assertEqual(evaluate(d)["decision"], "hold")
    def test_pre_mitigation_probe(self):
        d = self.fixture()
        d["probes"][0]["at"] = "2026-01-01T00:49:59Z"
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_shared_failure_domain(self):
        d = self.fixture()
        d["source_failure_domains"]["client-b"] = "zone-a"
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_unknown_failure_domain(self):
        d = self.fixture()
        del d["source_failure_domains"]["client-b"]
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_missing_inventory(self):
        d = self.fixture()
        del d["source_failure_domains"]
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_single_success_pair(self):
        d = self.fixture()
        d["probes"] = d["probes"][-2:]
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_missing_middle_bucket(self):
        d = self.fixture()
        del d["probes"][4:6]
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_short_observation_window(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T00:56:00Z"
        self.assertEqual(evaluate(d)["decision"], "hold")

    def test_custom_policy(self):
        self.assertEqual(evaluate(self.fixture(), observation_minutes=4, sampling_minutes=2)["decision"], "eligible_for_manual_review")

    def test_invalid_policy(self):
        for observation, sampling in [(0, 1), (5, 2), (True, 1), (1441, 1), (5, 0)]:
            with self.subTest(observation=observation, sampling=sampling):
                with self.assertRaises(ValueError):
                    evaluate(self.fixture(), observation_minutes=observation, sampling_minutes=sampling)

    def test_extended_failure_lookback(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T00:30:00Z"
        d["probes"] = [dict(path="private-dns", source=s, at=f"2026-01-01T00:{minute}:30Z", ok=True)
                       for minute in range(40, 60) for s in ("client-a", "client-b")]
        self.assertEqual(evaluate(d, observation_minutes=20, sampling_minutes=5)["decision"], "eligible_for_manual_review")
        d["probes"][0]["ok"] = False
        self.assertIn("private-dns: failed probe", evaluate(d, observation_minutes=20, sampling_minutes=5)["reasons"])

    def test_invalid_path_collection(self):
        for paths in ("private-dns", {"private-dns": True}, [["private-dns"]], ["private-dns", "private-dns"]):
            with self.subTest(paths=paths):
                d = self.fixture()
                d["required_paths"] = paths
                with self.assertRaises(ValueError):
                    evaluate(d)

    def test_invalid_probe_collection(self):
        d = self.fixture()
        d["probes"] = {}
        with self.assertRaises(ValueError):
            evaluate(d)


    def test_malformed_probe_records(self):
        for record in (None, [], "probe", {}, {"path": "private-dns"}):
            with self.subTest(record=record):
                d = self.fixture()
                d["probes"][0] = record
                with self.assertRaisesRegex(ValueError, "probe must be an object"):
                    evaluate(d)

    def test_invalid_probe_timestamps(self):
        for value in (None, 123, [], "invalid", "2026-01-01T00:55:30"):
            with self.subTest(value=value):
                d = self.fixture()
                d["probes"][0]["at"] = value
                with self.assertRaises(ValueError):
                    evaluate(d)

    def test_cutoff_boundary(self):
        d = self.fixture()
        d["probes"][-1]["at"] = d["as_of"]
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_owner_confirmation_missing(self):
        d = self.fixture()
        del d["owner_confirmed"]
        result = evaluate(d)
        self.assertIn("owner confirmation missing", result["reasons"])
        self.assertFalse(result["closure_authorized"])

    def test_invalid_reporting_timestamps(self):
        for field in ("as_of", "mitigation_at"):
            for value in (None, 123, [], "invalid", "2026-01-01T01:00:00"):
                with self.subTest(field=field, value=value):
                    d = self.fixture()
                    d[field] = value
                    with self.assertRaises(ValueError):
                        evaluate(d)

    def test_equivalent_offset_cutoff(self):
        d = self.fixture()
        d["as_of"] = "2026-01-01T02:00:00+01:00"
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_invalid_evidence_envelope(self):
        for value in (None, [], {}, "evidence"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "required fields"):
                    evaluate(value)
        for field in ("as_of", "mitigation_at", "required_paths", "probes"):
            d = self.fixture()
            del d[field]
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, "required fields"):
                    evaluate(d)

    def test_invalid_inventory_keys(self):
        for key in ("", " client-c", 123):
            d = self.fixture()
            d["source_failure_domains"][key] = "zone-c"
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "failure domain inventory"):
                    evaluate(d)

    def test_multiple_paths_independent_coverage(self):
        d = self.fixture()
        d["required_paths"].append("hybrid-vpn")
        d["probes"] += [dict(p, path="hybrid-vpn") for p in d["probes"]]
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")
        d["probes"][-1]["ok"] = False
        self.assertEqual(evaluate(d)["reasons"], ["hybrid-vpn: failed probe"])

    def test_unhashable_probe_path(self):
        d = self.fixture()
        d["probes"][0]["path"] = []
        with self.assertRaisesRegex(ValueError, "unexpected probe path"):
            evaluate(d)

    def test_exact_bucket_start(self):
        d = self.fixture()
        for probe in d["probes"]:
            probe["at"] = probe["at"].replace(":30Z", ":00Z")
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_boundary_cannot_cover_previous_bucket(self):
        d = self.fixture()
        d["probes"][1]["at"] = "2026-01-01T00:56:00Z"
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: insufficient sustained coverage"])

    def test_pre_window_evidence_cannot_fill_first_bucket(self):
        d = self.fixture()
        d["probes"][1]["at"] = "2026-01-01T00:54:59.999999Z"
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: insufficient sustained coverage"])

    def test_reversed_probe_order(self):
        d = self.fixture()
        expected = evaluate(d)
        d["probes"].reverse()
        self.assertEqual(evaluate(d), expected)

    def test_final_cutoff_does_not_create_extra_bucket(self):
        d = self.fixture()
        d["probes"][-2]["at"] = d["as_of"]
        d["probes"][-1]["at"] = d["as_of"]
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_failed_probe_at_lookback_start(self):
        d = self.fixture()
        d["probes"].append(dict(path="private-dns", source="client-a",
                                at="2026-01-01T00:50:00Z", ok=False))
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: failed probe"])

    def test_failed_probe_before_lookback(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T00:40:00Z"
        d["probes"].append(dict(path="private-dns", source="client-a",
                                at="2026-01-01T00:49:59.999999Z", ok=False))
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_conflicting_duplicate_probe_holds(self):
        d = self.fixture()
        d["probes"].append(dict(d["probes"][0], ok=False))
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: failed probe"])

    def test_unknown_source_with_complete_coverage(self):
        d = self.fixture()
        d["probes"].append(dict(d["probes"][0], source="unregistered"))
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: unknown source failure domain"])

    def test_mitigation_after_cutoff_rejected(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T01:00:01Z"
        with self.assertRaisesRegex(ValueError, "mitigation after cutoff"):
            evaluate(d)

    def test_truthy_flags_do_not_authorize_review(self):
        d = self.fixture()
        d["monitoring_fresh"] = 1
        d["owner_confirmed"] = "true"
        result = evaluate(d)
        self.assertEqual(result["reasons"], ["monitoring stale", "owner confirmation missing"])
        self.assertFalse(result["closure_authorized"])

    def test_duplicate_successes_cannot_replace_independence(self):
        d = self.fixture()
        d["probes"] = [p for p in d["probes"] if p["source"] == "client-a"] * 20
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: insufficient independent sources"])

    def test_empty_probe_inventory_holds(self):
        d = self.fixture()
        d["probes"] = []
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: insufficient independent sources"])

    def test_future_probe_on_secondary_path_rejected(self):
        d = self.fixture()
        d["required_paths"].append("hybrid-vpn")
        d["probes"].append(dict(path="hybrid-vpn", source="client-a",
                                at="2026-01-01T01:00:00.000001Z", ok=True))
        with self.assertRaisesRegex(ValueError, "future probe"):
            evaluate(d)

    def test_exact_mitigation_at_observation_start(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T00:55:00Z"
        self.assertEqual(evaluate(d)["decision"], "eligible_for_manual_review")

    def test_mitigation_one_microsecond_late_holds(self):
        d = self.fixture()
        d["mitigation_at"] = "2026-01-01T00:55:00.000001Z"
        self.assertEqual(evaluate(d)["reasons"], ["observation window incomplete"])

    def test_non_boolean_owner_false_holds(self):
        d = self.fixture()
        d["owner_confirmed"] = False
        self.assertEqual(evaluate(d)["reasons"], ["owner confirmation missing"])

    def test_aliases_in_same_domain_per_bucket_hold(self):
        d = self.fixture()
        d["source_failure_domains"]["alias-a"] = "zone-a"
        d["probes"][1]["source"] = "alias-a"
        self.assertEqual(evaluate(d)["reasons"], ["private-dns: insufficient sustained coverage"])

    def test_missing_secondary_path_evidence_holds(self):
        d = self.fixture()
        d["required_paths"].append("hybrid-vpn")
        self.assertEqual(evaluate(d)["reasons"], ["hybrid-vpn: insufficient independent sources"])

    def test_invalid_sampling_boolean(self):
        with self.assertRaisesRegex(ValueError, "invalid observation policy"):
            evaluate(self.fixture(), sampling_minutes=True)
