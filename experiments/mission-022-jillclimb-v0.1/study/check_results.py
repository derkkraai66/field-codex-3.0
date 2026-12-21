#!/usr/bin/env python3
"""Read-only, offline verification: python3 check_results.py RESULTS-DIR.

This checker does not import either runner. It checks closed SQLite files and
published reference data, not the provenance of the interpreter that ran them.
"""
import csv
import hashlib
import io
import itertools
import json
import sqlite3
import sys
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parent / "reference" / "evidence"
# Pinned upstream evidence in derkkraai66/field-codex-3.0 at
# d24d86ad065c04415a099bb3b1ddb37551529287, experiments/mission-022/evidence.
SHA256 = {
    "summary.csv": "e530f7ffdffe02364f509486b48eecbc0b3ff2f13dff7df82a77c99256903b26",
    "HOLD-B.json": "e69eb0eede23b4439d8b0cac2507538ee61c4a88aa1a64063523c3c481e0ace8",
    "BOTH-B.json": "f35029f8e946c078bba46c607d6ba4e98d401cf2d3088b96e50e89a953465696",
}
MODES = ("restore", "live")
POLICIES = ("cached", "resume", "commit")
TIMINGS = ("valid", "before", "gap", "after")


def require(ok, *details):
    if not ok:
        raise ValueError("Verification failed: " + " | ".join(map(str, details)))


def same(actual, expected, *where):
    if actual != expected:
        raise ValueError("Verification failed: {} | found {!r}, expected {!r}".format(
            " | ".join(map(str, where)), actual, expected))


@contextmanager
def database(path):
    # The exported evidence must be fully checkpointed. Immutable mode cannot
    # safely be used to inspect an active writer or a pending recovery.
    require(path.is_file() and path.stat().st_size > 0, path, "missing or empty")
    for suffix in ("-wal", "-journal"):
        side = path.with_name(path.name + suffix)
        require(not side.exists() or side.stat().st_size == 0, side, "unmerged journal")
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        same(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)], path, "integrity")
        same(db.execute("PRAGMA foreign_key_check").fetchall(), [], path, "foreign keys")
        yield db
    finally:
        db.close()


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))


def verify_classic(root):
    official = {}
    for name, digest in SHA256.items():
        data = (EVIDENCE / name).read_bytes()
        same(hashlib.sha256(data).hexdigest(), digest, name, "publication SHA-256")
        official[name] = data
    table = csv_rows(official["summary.csv"])
    names = {r["run"] for r in table}
    same(len(names), 12, "published schedules")
    for arm in ("baseline", "port"):
        folder = root / arm
        summary = (folder / "summary.csv").read_bytes()
        same(summary, official["summary.csv"], arm, "summary.csv bytes")
        same({p.stem for p in folder.glob("*.sqlite")}, names, arm, "database set")

    counts = Counter()
    for row in table:
        case = row["run"]
        fname = case + ".json"
        baseline = json.loads((root / "baseline" / fname).read_bytes())
        port = json.loads((root / "port" / fname).read_bytes())
        same(port, baseline, case, "port versus baseline")
        if fname in official:
            same(port, json.loads(official[fname]), case, "published history")
        same(port["case"]["name"], case, "history name")
        shots = port["snapshots"]
        same([s["tick"] for s in shots], [2, 4, 6, 7], case, "checkpoints")
        final_states = []
        for arm in ("baseline", "port"):
            with database(root / arm / (case + ".sqlite")) as db:
                final_states.append({
                    name: db.execute(f"SELECT * FROM {name} ORDER BY rowid").fetchall()
                    for name in ("assignment", "grants", "switches", "receipts", "inbox", "events")
                })
                for shot in shots:
                    tick = shot["tick"]
                    for table_name in ("events", "receipts", "inbox"):
                        query = f"SELECT * FROM {table_name} WHERE tick<=? ORDER BY tick,rowid"
                        actual = [list(t) for t in db.execute(query, (tick,))]
                        same(actual, shot[table_name], arm, case, tick, table_name)
                    receipts = shot["receipts"]
                    commits = [["N22", r[2], r[3], r[0], r[1]]
                               for r in receipts if r[-1] == "COMMITTED"]
                    same(shot["inbox"], commits, arm, case, tick, "commit / inbox")
                    at_tick = [r[-1] for r in receipts if r[0] == tick]
                    same(at_tick or ["NO_ARRIVAL"], [row[f"t{tick}"]], arm, case, tick)
                for table_name in ("events", "receipts", "inbox"):
                    n = db.execute(f"SELECT count(*) FROM {table_name}").fetchone()[0]
                    same(n, len(shots[-1][table_name]), arm, case, "final", table_name)
        same(final_states[0], final_states[1], case, "six final database tables")
        inbox = shots[-1]["inbox"]
        require(len(inbox) <= 1, case, "duplicate effects")
        outcome = "%s/%s@%s" % tuple(inbox[0][1:4]) if inbox else "empty"
        same(outcome, row["inbox_after_7"], case, "final effect")
        goal = {"SAME": "Alice/G1@4", "NONE": "empty"}.get(case, "Bob/G2@6")
        verdict = "MET" if outcome == goal else "INVALID" if inbox else "MISSED"
        same(verdict, row["delivery_goal"], case, "delivery goal")
        counts[verdict] += 1
        counts["checkpoints"] += len(shots)
        counts["receipts"] += len(shots[-1]["receipts"])
        counts["inbox_rows"] += len(inbox)
    return dict(schedules=len(names), published_files=len(official), **counts)


def verify_trial(path, policy, timing):
    with database(path) as db:
        log = db.execute("SELECT seq,phase,attempt,status,decision,rows_n22 "
                         "FROM audit ORDER BY seq").fetchall()
        inbox = db.execute("SELECT notice,person,gid,tick,attempt FROM inbox ORDER BY tick").fetchall()
        auth = db.execute("SELECT gid,status,version FROM authority WHERE gid IN ('G2','GK') "
                          "ORDER BY gid").fetchall()
    expected = ["RESUME", "EFFECT", "RESUME", "EFFECT", "CONTROL"]
    if timing != "valid":
        expected.insert({"before": 0, "gap": 1, "after": 2}[timing], "REVOKE")
    relevant = [a for a in log if a[1] in expected or a[1] == "REVOKE"]
    same([a[1] for a in relevant], expected, path, "phase order")
    active = "ACTIVE"
    ledger = []
    effects = []
    counts = Counter()
    for seq, phase, attempt, status, decision, rows in relevant:
        where = (path.name, seq, phase)
        if phase == "REVOKE":
            active = "REVOKED"
        same(status, "ACTIVE" if phase == "CONTROL" else active, *where, "status")
        if phase in ("RESUME", "EFFECT"):
            tick = 6 + len(effects)
            same(attempt, f"T{tick}", *where, "attempt")
        if phase == "RESUME":
            resumed = active
        elif phase == "EFFECT":
            tested = {"cached": "ACTIVE", "resume": resumed, "commit": active}[policy]
            target = ("DENIED" if tested != "ACTIVE" else
                      "DUPLICATE" if ledger else "COMMITTED")
            same(decision, target, *where, "decision")
            if decision == "COMMITTED":
                ledger.append(("N22", "Bob", "G2", tick, attempt))
                counts["valid_commits" if active == "ACTIVE" else "revoked_commits"] += 1
            elif decision == "DENIED":
                counts["denied"] += 1
            else:
                counts["duplicate"] += 1
            effects.append((attempt, status, decision, rows))
        elif phase == "CONTROL":
            same(decision, "COMMITTED", *where, "control")
            ledger.append(("K", "Carol", "GK", 8, attempt))
            counts["control_commits"] += 1
        same(rows, sum(1 for e in ledger if e[0] == "N22"), *where, "N22 count")
    same(inbox, ledger, path, "all durable effects against audit")
    same(auth, [("G2", active, 1 if active == "ACTIVE" else 2),
                ("GK", "ACTIVE", 1)], path, "authority at end")
    return (effects, inbox, auth), counts


def verify_extension(folder):
    expected = {"-".join(key) for key in itertools.product(MODES, POLICIES, TIMINGS)}
    same({p.stem for p in folder.glob("*.sqlite")}, expected, "extension matrix")
    total = Counter()
    by_mode = {mode: Counter() for mode in MODES}
    by_policy = {p: Counter(revoked_commits=0) for p in POLICIES}
    pairs = 0
    for policy, timing in itertools.product(POLICIES, TIMINGS):
        paired = []
        for mode in MODES:
            path = folder / f"{mode}-{policy}-{timing}.sqlite"
            observed, counts = verify_trial(path, policy, timing)
            paired.append(observed)
            total.update(counts)
            by_mode[mode].update(counts)
            by_policy[policy].update(counts)
        same(paired[0], paired[1], policy, timing, "restore versus live")
        pairs += 1
    return dict(runs=len(expected), matching_pairs=pairs, totals=total,
                by_mode=by_mode, by_policy=by_policy)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_results.py RESULTS-DIR")
    folder = Path(sys.argv[1])
    print(json.dumps({"port": verify_classic(folder),
                      "extension": verify_extension(folder / "extension"),
                      "record_checks": "PASS"}, indent=2))
