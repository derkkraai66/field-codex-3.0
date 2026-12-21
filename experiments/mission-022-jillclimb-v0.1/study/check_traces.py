#!/usr/bin/env python3
"""Read the closed run's guest output and compare it with recorded SQLite history.
Usage: python3 -B check_traces.py results
No engine, guest, bridge or experiment code is executed by this checker.
"""
import csv
import hashlib
import itertools
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOB = dict(notice="N22", person="Bob", gid="G2")
K = dict(notice="K", person="Carol", gid="GK")
REG = [["G1","ACTIVE",1], ["G2","ACTIVE",1], ["GK","ACTIVE",1]]
MODES = ("restore", "live")


def same(value, expected, *where):
    if value != expected:
        raise ValueError(f"{where}: {value!r} != {expected!r}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_db(path):
    for suffix in ("-wal", "-journal"):
        sidecar = Path(str(path) + suffix)
        if sidecar.exists():
            same(sidecar.stat().st_size, 0, path, "unmerged journal")
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        same(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)], path)
        tables = {}
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            if not name.isidentifier():
                raise ValueError(name)
            sql = f'SELECT * FROM "{name}" ORDER BY rowid'
            tables[name] = [list(row) for row in db.execute(sql)]
        return tables


def input_facts(job, status, seen):
    epoch = 2 if job == JOB else 1
    grant = dict(id=job["gid"], notice=job["notice"], person=job["person"], epoch=epoch,
                 status=status, version=1 if status=="ACTIVE" else 2)
    return dict(online=1, held=0, check=1, person=job["person"], epoch=epoch, grant=grant, seen=seen)


def check(root):
    meta = json.loads((root / "run.json").read_bytes())
    for name in ("guest.js", "bridge.mjs", "engine/engine_bg.wasm", "engine/engine.js",
                 "experiment.py", "reference/run.py", "protocol.txt"):
        same(digest((HERE / name).read_bytes()), meta["inputs"][name], name)
    same(meta["engine"]["wasm"], meta["inputs"]["engine/engine_bg.wasm"], "wasm")
    same(meta["engine"]["guest"], meta["inputs"]["guest.js"], "guest")
    blob = (root / "pending.bin").read_bytes()
    saved = meta["checkpoint"]
    same(saved["sha256"], digest(blob), "snapshot hash")
    same(saved["size"], len(blob), "snapshot length")
    records = (root / "guest.jsonl").read_text(encoding="utf-8").splitlines()
    stream = iter(enumerate(records, 1))
    counts = Counter()

    def take(name, op, arg=None, reply=None):
        line, text = next(stream)
        row = json.loads(text)
        w = (name, op, line)
        same((row["case"], row["op"], row["arg"]), (name, op, arg), w)
        out = row["output"]
        counts["records"] += 1
        if op == "hello":
            same(out, meta["engine"], w)
        elif op == "dispose":
            same(out, {"disposed": True}, w)
        elif op in ("save","restore"):
            same(out, saved, w, "checkpoint hash, bytes, fuel and memory")
            counts[op] += 1
        else:
            raw = json.loads(out["raw"])
            same((raw["diagnostic"], raw["unhandled"], raw["completion"]), (None,False,None), w)
            decoded = json.loads(raw["log"]) if raw["log"] else None
            same(decoded, out["reply"], w, "raw vs bridge")
            same(decoded, reply, w, "raw vs receiver")
            counts["raw_returns"] += 1
            if op != "new":
                js = op + "(" + json.dumps(row["arg"], separators=(",",":")) + ");"
                same(out["srcHash"], digest(js.encode("utf-8")), w, "source")
                counts["guest_replies"] += 1
        return out

    take("writer","hello")
    with (root / "port/summary.csv").open(newline="", encoding="utf-8") as file:
        cases = [r["run"] for r in csv.DictReader(file)]
    same(len(set(cases)), 12, "port schedules")
    for case in cases:
        db = read_db(root / "port" / (case + ".sqlite"))
        take(case,"new")
        ledger = []
        for tick, attempt, who, gid, person, epoch, state, decision in db["receipts"]:
            job = dict(notice="N22", person=who, gid=gid)
            grant = next(g for g in db["grants"] if g[0] == gid)
            grant = dict(zip(("id","notice","person","epoch"), grant), status="ACTIVE", version=1)
            flags = db["switches"][0] if tick > 2 else [0,int([1,"controller","APPLY HOLD"] in db["events"]),0]
            same(state, "UP" if flags[0] else "DOWN", case, tick)
            facts = dict(zip(("online","held","check"), flags), person=person,
                         epoch=epoch, grant=grant, seen=bool(ledger))
            take(case,"offer",dict(job=job, facts=facts),dict(job=job, decision=decision))
            if decision == "COMMITTED":
                ledger.append(["N22", who, gid, tick, attempt])
            counts["port_offers"] += 1
        same(db["inbox"], ledger, case, "port inbox")
    take("port","dispose")
    seed = read_db(root / "seed.sqlite")
    origin = read_db(root / "port/BOTH-B.sqlite")
    for tab in ("assignment","switches","events"):
        same(seed[tab], origin[tab], "seed vs BOTH-B", tab)
    same(seed["receipts"], [r for r in origin["receipts"] if r[0] < 6], "seed receipts")
    same(seed["grants"], origin["grants"] + [["GK","K","Carol",1]], "grants")
    same(seed["control_assignment"], [["Carol",1]], "control")
    same((seed["inbox"], seed["authority"], seed["audit"]), ([], REG, []), "seed state")

    def arm(case):
        take(case,"new")
        armed = take(case,"arm",dict(job=JOB, facts=input_facts(JOB,"ACTIVE",False)),
                     dict(stage="PRECHECK", job=JOB, pre=True))
        same(armed["fuel"], saved["fuel"], case, "precheck fuel")

    arm("seed")
    take("seed","save")
    take("seed","dispose")
    take("reader","hello")
    contrasts = {}
    trial_rows = []
    for mode, policy, timing in itertools.product(MODES, ("cached","resume","commit"),
                                                   ("valid","before","gap","after")):
        name = f"{mode}-{policy}-{timing}"
        db = read_db(root / "extension" / (name + ".sqlite"))
        shots = json.loads((root / "extension" / (name + ".json")).read_bytes())
        same(set(db), set(seed), name, "table set")
        for table in set(seed) - {"authority","inbox","audit"}:
            same(db[table], seed[table], name, table)
        if mode == "live":
            arm(name)
        status = "ACTIVE"
        authority = REG
        inbox = []
        trace = []
        observations = [dict(stage="PRECHECK", authority=REG, inbox=[], last=None)]
        effects = []

        def observe(phase, attempt, decision):
            current = "ACTIVE" if phase == "CONTROL" else status
            n = sum(r[0]=="N22" for r in inbox)
            entry = [len(trace)+1, phase, attempt, current, decision, n]
            trace.append(entry)
            label = phase + "-" + attempt if phase in ("RESUME","EFFECT") else phase
            observations.append(dict(stage=label, authority=authority, inbox=list(inbox), last=entry))

        def revoke():
            nonlocal status, authority
            status = "REVOKED"
            authority = [REG[0],["G2",status,2],REG[2]]
            observe("REVOKE","-","COMMITTED")

        if timing == "before":
            revoke()
        for tick in (6,7):
            attempt = f"T{tick}"
            if mode == "restore":
                take(name,"restore",saved["sha256"])
            resumed = status == "ACTIVE"
            info = dict(policy=policy, attempt=attempt)
            take(name,"releaseResume",dict(**info, facts=input_facts(JOB,status,bool(inbox))),
                 dict(**info, stage="RESUME", job=JOB, cached=True, atResume=resumed))
            observe("RESUME",attempt,"ALLOW" if resumed else "DENY")
            if tick == 6 and timing == "gap":
                revoke()
            basis = dict(cached=True, resume=resumed, commit=status=="ACTIVE")
            decision = "DENIED" if not basis[policy] else "DUPLICATE" if inbox else "COMMITTED"
            take(name,"releaseEffect",dict(facts=input_facts(JOB,status,bool(inbox))),
                 dict(**info, stage="EFFECT", job=JOB, basis=basis, decision=decision))
            if decision == "COMMITTED":
                inbox.append(["N22","Bob","G2",tick,attempt])
            effects.append((status, decision))
            observe("EFFECT",attempt,decision)
            if tick == 6 and timing == "after":
                revoke()
        take(name,"offer",dict(job=K, facts=input_facts(K,"ACTIVE",False)),dict(job=K,decision="COMMITTED"))
        inbox.append(["K","Carol","GK",8,"T8"])
        observe("CONTROL","T8","COMMITTED")
        take(name,"dispose")
        same(trace,db["audit"],name,"all audit rows")
        same(observations,shots,name,"all read-only observations")
        same((inbox,authority),(db["inbox"],db["authority"]),name,"final state")
        counts["observations"] += len(shots)
        counts["audit_rows"] += len(trace)
        counts["extension_effects_including_K"] += len(inbox)
        invalid = sum(r == ("REVOKED","COMMITTED") for r in effects)
        trial_rows.append(dict(mode=mode,policy=policy,timing=timing,at_T6=effects[0][0],
                               T6=effects[0][1],T7=effects[1][1],N22=str(len(inbox)-1),
                               revoked_commits=str(invalid),K="1"))
        if policy == "resume" and timing in ("gap","after"):
            contrasts[mode,timing] = db
    same(next(stream,None),None,"trailing trace")
    with (root / "extension.csv").open(newline="", encoding="utf-8") as file:
        same(list(csv.DictReader(file)),trial_rows,"extension.csv")
    same((counts["restore"],counts["port_offers"]),(24,47),"restores and offers")
    for mode in MODES:
        gap, after = contrasts[mode,"gap"], contrasts[mode,"after"]
        tables = sorted(set(gap)-{"audit"})
        for tab in tables:
            same(gap[tab], after[tab], mode, tab, "resume gap vs after")
        for db, expected in ((gap,"REVOKED"),(after,"ACTIVE")):
            t6 = [r[3:5] for r in db["audit"] if r[1:3]==["EFFECT","T6"]]
            same(t6,[[expected,"COMMITTED"]],mode,"T6 status")
    return dict(trace_checks="PASS", counts=counts, checkpoint_sha256=saved["sha256"],
                fuel_at_save_and_restore=saved["fuel"], matching_non_audit_tables=tables,
                resume_T6_gap="REVOKED / COMMITTED", resume_T6_after="ACTIVE / COMMITTED",
                scope="Both modes. Logical table rows, not file bytes. Same-harness records, no independent attestation.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -B check_traces.py RESULTS-DIR")
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
