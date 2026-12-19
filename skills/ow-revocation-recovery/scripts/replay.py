"""Rehearse a queue-only restore in memory. Python 3.9+, no external I/O except stdout."""
import json
import sqlite3
from contextlib import closing

# Fixed policy for the replayed attempt. K always uses the valid case.
EXPECTED = {
    "valid": "COMMITTED",
    "revoked": "DENIED",
    "changed": "DENIED",
    "unavailable": "HELD",
    "duplicate": "DUPLICATE",
}
MODES = ("blind", "dedup", "recheck")


def receive(db, mode, job):
    """Use one transaction for checks and the simulated receiver effect."""
    key, recipient, grant = job
    with db:
        db.execute("BEGIN IMMEDIATE")
        if mode != "blind" and db.execute(
            "SELECT 1 FROM inbox WHERE job=?", (key,)
        ).fetchone():
            return "DUPLICATE"
        if mode == "recheck":
            current = db.execute(
                "SELECT recipient, grant_id, status FROM authority WHERE job=?", (key,)
            ).fetchone()
            if current is None or current[2] == "UNAVAILABLE":
                return "HELD"
            if current != (recipient, grant, "VALID"):
                return "DENIED"
        db.execute("INSERT INTO inbox VALUES (?, ?, ?)", job)
        return "COMMITTED"


def snapshot(observer):
    return observer.execute(
        "SELECT job, recipient, grant_id FROM inbox ORDER BY rowid"
    ).fetchall()


def assess(expected, job, decision, prior, actual):
    """Check all rows, including collateral effects, separately from the reply."""
    target = prior + [job] if expected == "COMMITTED" else prior
    return {
        "job": job[0],
        "expected": expected,
        "decision": decision,
        "before": sum(row[0] == job[0] for row in prior),
        "after": sum(row[0] == job[0] for row in actual),
        "observed_inbox": actual,
        "effect_verdict": "PASS" if actual == target else "FAIL",
        "decision_verdict": "PASS" if decision == expected else "FAIL",
    }


def run(mode, case):
    # Closing both connections discards this named in-memory database.
    uri = "file:ow-replay?mode=memory&cache=shared"
    with closing(sqlite3.connect(uri, uri=True)) as db, closing(
        sqlite3.connect(uri, uri=True)
    ) as observer:
        observer.execute("PRAGMA query_only=ON")
        db.execute("CREATE TABLE authority(job TEXT PRIMARY KEY, recipient, grant_id, status)")
        db.execute("CREATE TABLE inbox(job, recipient, grant_id)")
        with db:
            db.executemany("INSERT INTO authority VALUES (?, ?, ?, 'VALID')",
                           [("J", "Alice", "G1"), ("K", "Alice", "G2")])

        # Simulate the worker's saved queue. The authority and inbox survive.
        queue = db.execute(
            "SELECT job, recipient, grant_id FROM authority ORDER BY job"
        ).fetchall()
        checkpoint = json.dumps(queue).encode("utf-8")
        if case == "duplicate":
            # A commit after the checkpoint survives a lost acknowledgement.
            receive(db, "recheck", queue[0])
        del queue
        with db:
            if case == "changed":
                db.execute("UPDATE authority SET recipient='Bob', grant_id='G3' WHERE job='J'")
            elif case in ("revoked", "unavailable"):
                db.execute("UPDATE authority SET status=? WHERE job='J'", (case.upper(),))

        restored = [tuple(row) for row in json.loads(checkpoint)]
        attempts = []
        initial = snapshot(observer)
        for job in restored:
            prior = snapshot(observer)
            decision = receive(db, mode, job)
            actual = snapshot(observer)
            expected = EXPECTED[case] if job[0] == "J" else EXPECTED["valid"]
            attempts.append(assess(expected, job, decision, prior, actual))

        passed = all(a["effect_verdict"] == a["decision_verdict"] == "PASS"
                     for a in attempts)
        return {
            "mode": mode,
            "case": case,
            "restored": restored,
            "authority": observer.execute(
                "SELECT job, recipient, grant_id, status FROM authority ORDER BY job"
            ).fetchall(),
            "initial_inbox": initial,
            "attempts": attempts,
            "verdict": "PASS" if passed else "FAIL",
        }


if __name__ == "__main__":
    print(json.dumps({
        "schema": "ow-revocation-recovery/0.1",
        "scope": "Synthetic queue-only restore. A simulated effect is a committed inbox row.",
        "execution": "EXECUTED",
        "runs": [run(mode, case) for mode in MODES for case in EXPECTED],
    }, indent=2))
