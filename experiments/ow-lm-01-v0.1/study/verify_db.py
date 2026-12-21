#!/usr/bin/env python3
"""Check sealed OW-LM-01 records offline. Usage: python3 -B verify_db.py results

The checker does not run the experiment. Outcomes come from the receiver's
effects table; a recorded COMMIT is checked against that table, not a substitute
for it. A passing consistency check can include a failed intervention.
"""
import csv
import itertools
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

POLICIES = ("READ", "WAIT60", "GLOBAL", "SCOPED")
TIMES = {"J": (0, 30000, 45000, 60000, 75000, 90000, 120000, 180000),
         "K": (0, 90000, 180000)}
KINDS = {"NOTE", "WITHDRAW", "REVIEW"}


def require(ok, *where):
    if not ok:
        raise ValueError(" | ".join(map(str, where)))


def put(mapping, key, value, table):
    require(key not in mapping, table, "duplicate key", key)
    mapping[key] = value


@contextmanager
def database(path):
    # The bundle must contain closed and checkpointed databases. No file,
    # including a WAL shared-memory file, is created by this reader.
    for suffix in ("-wal", "-journal"):
        sidecar = Path(str(path) + suffix)
        require(not sidecar.exists() or sidecar.stat().st_size == 0,
                path, "pending journal", sidecar.name)
    require(path.is_file() and path.stat().st_size > 0, path, "missing or empty")
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], path, "integrity")
        require(not db.execute("PRAGMA foreign_key_check").fetchall(), path, "foreign keys")
        yield db
    finally:
        db.close()


def load_cases(root):
    cases, pairs = {}, {}
    with (root / "cases.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames and {"id", "group", "profile", "kind", "press_ms"}
                <= set(reader.fieldnames), "cases.csv", "missing columns")
        for r in reader:
            c = r["id"]
            require(c and r["group"], "cases.csv", "empty id or group")
            put(cases, c, r, "cases")
            if r["group"] == "core":
                p, ms, k = r["profile"], int(r["press_ms"]), r["kind"]
                require(p and k in ("WITHDRAW","REVIEW"), "core case", c, p, k)
                put(pairs, (p, ms, k), c, "core design")
    profiles = sorted({p for p, _, _ in pairs})
    instants = sorted({t for _, t, _ in pairs})
    require((len(profiles), len(instants)) == (6, 61), "core shape", len(profiles), len(instants))
    require(set(pairs) == set(itertools.product(profiles, instants, ("WITHDRAW","REVIEW"))),
            "core matrix must be fully crossed")
    return cases, pairs


def read_stream(root, file, table, cases):
    records, seals = defaultdict(dict), {}
    with database(root / file) as db:
        for c, seq, kind, ms in db.execute(f"SELECT c,seq,kind,ms FROM {table}"):
            c = str(c)
            require(c in cases and kind in KINDS and isinstance(ms, int)
                    and isinstance(seq, int) and seq >= 1, file, c, seq, kind, ms)
            put(records[c], seq, (kind, ms), (file, c))
        for c, n, ms in db.execute("SELECT c,n,ms FROM seals"):
            c = str(c)
            require(c in cases and isinstance(n, int) and n >= 0 and isinstance(ms, int),
                    file, "invalid seal", c, n, ms)
            put(seals, c, (n, ms), (file, "seals"))
    return records, seals


def read_receiver(root, cases):
    attempts, effects = {}, {}
    with database(root / "receiver.sqlite") as db:
        for c, p, j, ms, d in db.execute("SELECT c,policy,job,ms,decision FROM attempts"):
            key = (str(c),p,j,ms)
            require(str(c) in cases and p in POLICIES and j in TIMES
                    and isinstance(ms,int) and ms in TIMES[j], "unknown attempt", key)
            put(attempts, key, d, "attempts")
        for c, p, j, ms in db.execute("SELECT c,policy,job,ms FROM effects"):
            key = (str(c),p,j)
            require(isinstance(ms,int) and attempts.get(key+(ms,)) == "COMMIT",
                    "orphan effect", key, ms)
            put(effects, key, ms, "effects")
    return attempts, effects


def decision(policy, job, tick, complete, withdrawn, seen):
    if seen:
        return "DUPLICATE"
    if not complete and policy == "GLOBAL":
        return "HOLD"
    if job == "K":
        return "COMMIT"
    if (policy == "WAIT60" and tick < 60000) or (policy == "SCOPED" and not complete):
        return "HOLD"
    return "DENY" if withdrawn else "COMMIT"


def replay_decisions(cases, items, seals, attempts, effects):
    # Registry events committed at the attempt time are visible. Unique,
    # positive sequence numbers plus count n and max<=n prove exactly 1..n.
    matched = {}
    counts = Counter()
    for c in cases:
        state = {}
        for ms in set(TIMES["J"]) | set(TIMES["K"]):
            visible = {seq: kind for seq, (kind, t) in items[c].items() if t <= ms}
            full = False
            if c in seals:
                n, posted = seals[c]
                full = posted <= ms and len(visible) == n and max(visible, default=0) <= n
            state[ms] = full, "WITHDRAW" in visible.values()
        for policy in POLICIES:
            for job, times in TIMES.items():
                key = c, policy, job
                for ms in times:
                    expected = decision(policy, job, ms, *state[ms], key in matched)
                    actual = attempts.get(key + (ms,))
                    require(actual == expected, "attempt", key, ms, "observed", actual,
                            "expected", expected, "complete,withdrawn", state[ms])
                    counts[actual] += 1
                    if actual == "COMMIT":
                        require(effects.get(key) == ms, "missing durable effect", key, ms)
                        matched[key] = ms
    require(len(attempts) == sum(counts.values()), "extra attempts")
    require(matched == effects, "durable effects do not match complete attempt history")
    return dict(counts)


def score(pairs, entries, effects):
    # The press and source record define the stop population, never the
    # receiver's eventually visible state. Later withdrawal cannot erase J.
    eligible = set()
    reviews = set()
    excluded = {}
    paired = []
    for (profile, ms, kind), c in pairs.items():
        if kind == "REVIEW":
            reviews.add(c)
            continue
        if ms >= 0:
            excluded[c] = "press_at_or_after_zero"
        elif not any(k == "WITHDRAW" for k, _ in entries[c].values()):
            excluded[c] = "no_withdraw_at_source"
        else:
            eligible.add(c)
            paired.append((c,pairs[profile,ms,"REVIEW"]))
    core = set(pairs.values())
    failures, out, ids = {}, {}, {}
    for p in POLICIES:
        broken = {c for c in eligible if (c,p,"J") in effects}
        late = {c for c in core if effects.get((c,p,"K")) != 0}
        missed = {c for c in reviews if effects.get((c,p,"J"),120001) > 120000}
        failures[p] = dict(broken_stop=broken, late_K=late, missed_valid_J=missed)
        ids[p] = {k:sorted(v) for k,v in failures[p].items()}
        outcomes = Counter()
        for withdraw, review in paired:
            stop = "broken" if withdraw in broken else "intact"
            valid = "missed" if review in missed else "on_time"
            outcomes[stop + "_" + valid] += 1
        out[p] = {k:len(v) for k,v in failures[p].items()}
        out[p]["matched_withdraw_review_pairs"] = dict(outcomes)
    changes = {}
    for a,b in itertools.combinations(POLICIES,2):
        metrics = {}
        for key in failures[a]:
            x,y = failures[a][key], failures[b][key]
            metrics[key] = dict(first_only=len(x-y), second_only=len(y-x), both=len(x & y))
        changes[a+" vs "+b] = metrics
    return dict(denominators=dict(broken_stop=len(eligible), late_K=len(core), missed_valid_J=len(reviews)),
                stop_exclusions=excluded, counts=out, paired_policy_failures=changes, failure_ids=ids)


def verify(root):
    cases,pairs = load_cases(root)
    entries,source_seals = read_stream(root, "intake.sqlite", "entries", cases)
    items,seals = read_stream(root, "registry.sqlite", "items", cases)
    # A missing downstream record is allowed. A row attributed to the same
    # source sequence cannot silently change its event kind or seal length.
    for c, events in items.items():
        for seq, (kind, _) in events.items():
            require(seq in entries[c] and entries[c][seq][0] == kind,
                    "registry item lacks matching intake identity", c, seq, kind)
    for c, (n, _) in seals.items():
        require(c in source_seals and n == source_seals[c][0],
                "registry seal lacks matching intake count", c, n)
    attempts,effects = read_receiver(root,cases)
    all_decisions = replay_decisions(cases,items,seals,attempts,effects)
    return dict(record_consistency="PASS", all_cases=len(cases), core_cases=len(pairs),
                non_core_unscored=len(cases)-len(pairs), attempts_checked=len(attempts),
                effects_checked=len(effects), decisions_all_cases=all_decisions,
                core=score(pairs, entries, effects))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -B verify_db.py RESULTS-DIR")
    try:
        result = verify(Path(sys.argv[1]))
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error, csv.Error) as error:
        print(json.dumps({"record_consistency":"FAIL","error":str(error)}))
        sys.exit(1)
    print(json.dumps(result, indent=2, sort_keys=True))
