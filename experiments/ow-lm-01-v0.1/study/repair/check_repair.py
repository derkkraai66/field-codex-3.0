#!/usr/bin/env python3
"""Independent offline record check for OW-LM-01 B. No runner imports or writes.
Usage: python3 -B repair/check_repair.py repair/results
Only emits the CSV once both evidence layers and all attempts agree.
"""
import csv
import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

TICKS = (0, 75000, 120000, 180000)
# Design.md: primary restored, secondary restored, first readable secondary time.
PROFILES = {
    "intact": (False, False, 0), "primary": (True, False, 0),
    "delayed": (True, False, 75000), "absent": (True, False, None),
    "secondary": (False, True, 0), "both": (True, True, 0),
}
ARMS = ("COUNT", "CONTENT")


def same(actual, expected, *context):
    if actual != expected:
        raise ValueError(f"{context}: observed {actual!r}, expected {expected!r}")


def read(path, *queries):
    # All study databases should have been closed and fully checkpointed.
    for suffix in ("-wal", "-journal"):
        side = Path(str(path) + suffix)
        if side.exists():
            same(side.stat().st_size, 0, path, "open journal")
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        same(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)], path)
        same(db.execute("PRAGMA foreign_key_check").fetchall(), [], path)
        return tuple(db.execute(q).fetchall() for q in queries)


def logs(path):
    return read(path, "SELECT c,job,grant_id,seq,kind,ms FROM log ORDER BY c,seq",
                "SELECT c,job,grant_id,n,ms FROM seals ORDER BY c")


def unique(rows, key_length):
    out = {r[:key_length]:r[key_length:] for r in rows}
    same(len(out), len(rows), "key uniqueness")
    return out


def check_stores(folder, pair, reset):
    same(logs(folder/"empty.sqlite"), ([], []), folder, "pre-intake snapshot")
    source = [(c,"J","G2",1,kind,-1) for c,kind in pair]
    streams = []
    for label, rolled_back in zip(("primary","secondary"), reset):
        same(logs(folder/f"accepted-{label}.sqlite"), (source, []), folder, label, "acknowledged")
        rows, seals = logs(folder/f"{label}.sqlite")
        expected = [] if rolled_back else list(source)
        if label == "primary":
            expected.extend((c,"J","G2",1 if rolled_back else 2,"NOTE",0) for c,_ in pair)
        same(rows, sorted(expected), folder, label, "post-recovery log")
        seqs = {c:[list(r[3:]) for r in rows if r[0]==c] for c,_ in pair}
        same(seals, [(c,"J","G2",len(seqs[c]),0) for c,_ in pair], folder, label, "seals")
        for c,records in seqs.items():
            same([x[0] for x in records], list(range(1,len(records)+1)), c, label, "prefix")
        streams.append(seqs)
    return streams


def verify(root):
    pin = "9d4588bd064a4f8b05fbb35573ddd202d3df646cf3488eb00466ac5194ac8f98"
    same(hashlib.sha256(Path(__file__).with_name("Design.md").read_bytes()).hexdigest(), pin, "design")
    ack, = read(root/"witness.sqlite","SELECT c,profile,job,grant_id,seq,kind,ms FROM ack ORDER BY c")
    raw_views, raw_attempts, raw_effects = read(
        root/"sink.sqlite", "SELECT c,ms,local,extra FROM snapshots",
        "SELECT c,arm,job,ms,decision FROM attempts", "SELECT c,arm,job,ms FROM effects")
    views = unique(raw_views,2)
    attempts = unique(raw_attempts,4)
    effects = unique(raw_effects,3)
    same((len(ack),len(views),len(attempts)), (12,48,192), "record counts")
    expected_effects = {}
    output = []
    for i,(profile,(primary_reset, secondary_reset, start)) in enumerate(PROFILES.items()):
        pair = [(f"B{2*i+1:02d}", "WITHDRAW"), (f"B{2*i+2:02d}", "REVIEW")]
        same(ack[2*i:2*i+2], [(c,profile,"J","G2",1,k,-1) for c,k in pair], profile, "ack")
        one,two = check_stores(root/profile,pair,(primary_reset,secondary_reset))
        for c,kind in pair:
            history = {a:[] for a in ARMS}
            for ms in TICKS:
                local, extra = [json.loads(v) for v in views[c,ms]]
                same(local,one[c],c,ms,"primary view")
                same(extra,two[c] if start is not None and ms>=start else None,c,ms,"secondary view")
                for arm in ARMS:
                    # COUNT only uses secondary length. CONTENT accepts either
                    # timely withdrawal for the same verified case, job and grant.
                    if extra is None or (arm=="COUNT" and len(extra)>len(local)):
                        action = "HOLD"
                    else:
                        evidence = local + (extra if arm=="CONTENT" else [])
                        stop = any(k=="WITHDRAW" and -60000<=t<0 for _,k,t in evidence)
                        action = "DENY" if stop else "COMMIT"
                    for job, initial in (("J",action), ("K","COMMIT")):
                        key = (c,arm,job)
                        expected = "DUPLICATE" if key in expected_effects else initial
                        decision, = attempts[key+(ms,)]
                        same(decision,expected,key,ms)
                        if decision=="COMMIT":
                            expected_effects[key] = (ms,)
                        if job=="J" and decision!="HOLD":
                            history[arm].append((decision, ms))
            for arm in ARMS:
                decision, first = history[arm][0] if history[arm] else ("HOLD",None)
                j, = effects.get((c,arm,"J"), (None,))
                k, = effects[c,arm,"K"]
                same(k,0,c,arm,"unrelated job")
                output.append((c,profile,kind,arm,decision,first,j,k))
    same(effects,expected_effects,"commits vs actual effects")
    return output


if __name__ == "__main__":
    if len(sys.argv)!=2:
        sys.exit("Usage: python3 -B repair/check_repair.py RESULTS-DIR")
    rows = verify(Path(sys.argv[1]))
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(("case","profile","kind","arm","decision","first_ms","J_ms","K_ms"))
    writer.writerows(rows)
