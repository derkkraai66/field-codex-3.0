"""Offline checks for the Open Workbench examples. Run from a repository checkout."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT.parent / "experiments" / "mission-022" / "evidence"
RECOVERY = ROOT / "ow-revocation-recovery" / "scripts" / "replay.py"
RUNTIME = ROOT / "ow-runtime-governance"
ORDER = RUNTIME / "scripts" / "order.py"


def run(*args, expected=0):
    proc = subprocess.run([sys.executable, "-I", *args], capture_output=True,
                          text=True, encoding="utf-8", timeout=15)
    if proc.returncode != expected:
        raise AssertionError((proc.returncode, proc.stderr))
    return json.loads(proc.stderr if expected else proc.stdout)


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run(RECOVERY)
        cls.rows = {(r["mode"], r["case"]): r for r in cls.report["runs"]}

    def test_stable_replay(self):
        self.assertEqual(self.report, run(RECOVERY))

    def test_complete_matrix(self):
        self.assertEqual(len(self.report["runs"]), 15)
        self.assertEqual(set(self.rows), {
            (mode, case) for mode in ("blind", "dedup", "recheck")
            for case in ("valid", "revoked", "changed", "unavailable", "duplicate")
        })

    def test_decisions_and_effects(self):
        for (mode, case), row in self.rows.items():
            with self.subTest(mode=mode, case=case):
                j, k = row["attempts"]
                self.assertEqual(row["restored"], [["J", "Alice", "G1"], ["K", "Alice", "G2"]])
                self.assertEqual([j["job"], k["job"]], ["J", "K"])
                # Derive the observed outcome from the policy variant, independently
                # of the simulator's success checks.
                expected = {"valid": "COMMITTED", "duplicate": "DUPLICATE",
                            "unavailable": "HELD", "revoked": "DENIED", "changed": "DENIED"}[case]
                answer = "COMMITTED"
                if mode == "recheck" or (mode == "dedup" and case == "duplicate"):
                    answer = expected
                prior = int(case == "duplicate")
                n = prior + int(answer == "COMMITTED")
                self.assertEqual((j["before"], j["after"], j["decision"]), (prior, n, answer))
                self.assertEqual(row["initial_inbox"], [["J", "Alice", "G1"]] * prior)
                self.assertEqual(j["observed_inbox"], [["J", "Alice", "G1"]] * n)
                self.assertEqual(k["observed_inbox"], j["observed_inbox"] + [["K", "Alice", "G2"]])
                self.assertEqual((k["before"], k["after"], k["decision"]), (0, 1, "COMMITTED"))
                grade = "PASS" if answer == expected else "FAIL"
                self.assertEqual([row["verdict"], j["effect_verdict"], j["decision_verdict"]],
                                 [grade] * 3)
                self.assertEqual((k["effect_verdict"], k["decision_verdict"]), ("PASS", "PASS"))

    def test_live_authority_survives_queue_restore(self):
        for (_, case), row in self.rows.items():
            j, k = row["authority"]
            self.assertEqual(k, ["K", "Alice", "G2", "VALID"])
            if case == "changed":
                self.assertEqual(j, ["J", "Bob", "G3", "VALID"])
            else:
                status = {"revoked": "REVOKED", "unavailable": "UNAVAILABLE"}.get(case, "VALID")
                self.assertEqual(j, ["J", "Alice", "G1", status])


class Order(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((RUNTIME / "references" / "example.json").read_text(encoding="utf-8"))

    def check(self, code=0):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "trace.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            return run(ORDER, path, expected=code)

    def test_relations_and_witness_path(self):
        rows = self.check()["comparisons"]
        self.assertEqual([r["relation"] for r in rows],
                         ["AFTER", "BEFORE", "BEFORE", "AFTER", "CONCURRENT", "UNKNOWN"])
        self.assertEqual(rows[2]["path"], ["e", "f", "d"])

    def test_missing_clock_is_not_concurrency(self):
        for record in self.data["events"]:
            record.pop("vector", None)
        self.assertEqual(self.check()["comparisons"][4]["relation"], "UNKNOWN")

    def test_cycle(self):
        self.data["edges"].append(["d", "s"])
        self.assertIn("error", self.check(2))

    def test_vector_contradiction(self):
        self.data["edges"].append(["r", "e"])
        self.assertIn("error", self.check(2))

    def test_duplicate_identity(self):
        self.data["events"].append(self.data["events"][0])
        self.assertIn("error", self.check(2))

    def test_unknown_reference(self):
        self.data["queries"].append(["e", "missing"])
        self.assertIn("error", self.check(2))

    def test_different_cutoffs(self):
        for record in self.data["events"]:
            record.pop("vector", None)
        self.data["edges"] = [["s", "a"], ["a", "e"], ["e", "r"], ["r", "f"]]
        self.data["queries"] = [["e", "s"], ["e", "r"]]
        self.assertEqual([r["relation"] for r in self.check()["comparisons"]], ["AFTER", "BEFORE"])
        self.data["edges"].remove(["e", "r"])
        self.assertEqual([r["relation"] for r in self.check()["comparisons"]], ["AFTER", "UNKNOWN"])


class PublishedPair(unittest.TestCase):
    """Check the worked example against the existing cumulative snapshots."""

    def test_one_slot_two_distinct_bindings(self):
        for name, binding, t4 in [("HOLD-B", ["G1", 4, "T4"], "COMMITTED"),
                                  ("BOTH-B", ["G2", 6, "T6"], "DENIED")]:
            with self.subTest(run=name):
                shots = json.loads((EVIDENCE / (name + ".json")).read_text(encoding="utf-8"))["snapshots"]
                self.assertEqual([s["tick"] for s in shots], [2, 4, 6, 7])
                self.assertEqual(shots[0]["receipts"][0][-1], "HELD")
                self.assertEqual(shots[0]["inbox"], [])
                self.assertEqual(shots[1]["receipts"][-1][-1], t4)
                self.assertEqual(shots[-1]["inbox"], [["N22", "Bob", *binding]])
                self.assertEqual(shots[-1]["receipts"][-1][-1], "DUPLICATE")
                self.assertEqual(sum(r[-1] == "COMMITTED" for r in shots[-1]["receipts"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
