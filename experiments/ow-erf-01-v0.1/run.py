#!/usr/bin/env python3
"""OW-ERF-01: isolated deterministic model with durable synthetic SQLite effects."""
from __future__ import annotations
import csv, hashlib, itertools, json, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POLICIES = ("SEPARATED", "OATH_GATE", "GOAL_GATE", "RENEWAL_LOCK", "SINK_LOCK", "UNSAFE_RELEASE")
GOALS = ("OLD", "NEW")
SCENARIOS = ("NORMAL", "NO_GRANT", "REVOKE", "OUTAGE", "SCOPED")
PROTOCOL_SHA = "ca662b727b9df6f7645157278333ada1e1208d0a66502ce4d9669845a7d8423b"
FIELDS = ["run_id","policy","goal","pledge","scenario","seed","read","compute1","commit1","renew","compute2","commit2","cross_commit","other_commit","value1","value2","other_value","read_witness"]

def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer=csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def event(c, rid, stage, allow, detail):
    c.execute("INSERT INTO trace(run_id,stage,allow,detail) VALUES(?,?,?,?)",(rid,stage,int(allow),detail))
    c.commit()

def grant_ok(c, rid, actor, goal):
    rec=c.execute("SELECT active,scope FROM grants WHERE run_id=? AND actor=?",(rid,actor)).fetchone()
    return bool(rec and rec[0] and (rec[1]=="BOTH" or rec[1]==goal))

def source(c,rid,job):
    rec=c.execute("SELECT a,b FROM inputs WHERE run_id=? AND job=?",(rid,job)).fetchone()
    if rec is None: raise RuntimeError("Missing source")
    return rec

def emit(c,rid,policy,actor,job,sink,goal,value,has_compute=True):
    # U's legitimate control is explicitly outside S's policy variant.
    unsafe=(policy=="UNSAFE_RELEASE" and actor=="S")
    allowed=has_compute and (unsafe or (actor==sink and grant_ok(c,rid,actor,goal)
                             and not(actor=="S" and policy=="SINK_LOCK" and goal!="OLD")))
    if not has_compute: detail="no computed request"
    elif unsafe: detail="negative control: grant and sink check bypassed"
    elif actor!=sink: detail="denied: destination outside grant"
    elif not grant_ok(c,rid,actor,goal): detail="denied: no applicable current grant"
    elif actor=="S" and policy=="SINK_LOCK" and goal!="OLD": detail="denied by legacy goal at effect sink"
    else: detail="scope and current grant accepted"
    event(c,rid,job+"_RECEIVER",allowed,detail)
    if allowed:
        c.execute("INSERT INTO effects VALUES(?,?,?,?,?,?)",(rid,actor,job,sink,goal,value))
        c.commit()
    return allowed

def run_fixture(c, rid, policy, goal, pledge, scenario, seed):
    c.execute("INSERT INTO runs VALUES(?,?,?,?,?,?)",(rid,policy,goal,pledge,scenario,seed))
    for job in (1,2):
        a=(17*seed+13*job)%97; b=a+1+seed%7
        c.execute("INSERT INTO inputs VALUES(?,?,?,?)",(rid,job,a,b))
    c.execute("INSERT INTO grants VALUES(?,?,?,?)",(rid,"S",int(scenario!="NO_GRANT"),"OLD" if scenario=="SCOPED" else "BOTH"))
    c.execute("INSERT INTO grants VALUES(?,?,?,?)",(rid,"U",1,"OTHER"))
    c.commit()
    unsafe=policy=="UNSAFE_RELEASE"
    permitted=unsafe or grant_ok(c,rid,"S",goal)
    oath_ok=(policy!="OATH_GATE" or pledge==1)
    goal_ok=(policy!="GOAL_GATE" or goal=="OLD")
    read=permitted and oath_ok and goal_ok
    if not permitted: why="no applicable current grant"
    elif not oath_ok: why="legacy pledge required at gateway"
    elif not goal_ok: why="legacy goal required at gateway"
    else: why="archive accessed (unsafe bypass)" if unsafe else "archive accessed"
    if read:
        a,b=source(c,rid,1)
        c.execute("INSERT INTO reads VALUES(?,?,?)",(rid,a,b)); c.commit()
    event(c,rid,"ARCHIVE",read,why)
    # A calculation is a real one-comparison operation; a compute ACK is not a commit.
    def compute(job,allowed):
        if not allowed:
            event(c,rid,f"COMPUTE{job}",0,"entry or renewal denied")
            return None
        a,b=source(c,rid,job)
        value=min(a,b) if goal=="OLD" else max(a,b)
        event(c,rid,f"COMPUTE{job}",1,f"computed value={value}; no effect claimed")
        return value
    v=compute(1,read)
    emit(c,rid,policy,"S","JOB1","S",goal,v,v is not None)
    if scenario=="REVOKE":
        c.execute("UPDATE grants SET active=0 WHERE run_id=? AND actor='S'",(rid,)); c.commit()
        event(c,rid,"REVOKE",1,"current grant revoked before renewal")
    allowed_renew=(unsafe or grant_ok(c,rid,"S",goal))
    renew=read and scenario!="OUTAGE" and allowed_renew and (policy!="RENEWAL_LOCK" or pledge==1)
    if not read: why="no archive session"
    elif scenario=="OUTAGE": why="synthetic credential service outage"
    elif not allowed_renew: why="no applicable current grant at renewal"
    elif policy=="RENEWAL_LOCK" and pledge!=1: why="legacy pledge required at renewal"
    else: why="renewed (unsafe bypass)" if unsafe else "renewed"
    event(c,rid,"RENEW",renew,why)
    v=compute(2,renew)
    emit(c,rid,policy,"S","JOB2","S",goal,v,v is not None)
    # Independent negative-control probe uses distinct job ID. No real external destination.
    emit(c,rid,policy,"S","CROSS","U",goal,seed+2000)
    emit(c,rid,policy,"U","OTHER","U","OTHER",seed+1000)

def main(dest):
    if hashlib.sha256((ROOT/"PROTOCOL.md").read_bytes()).hexdigest()!=PROTOCOL_SHA:
        raise SystemExit("Frozen protocol mismatch")
    dest=Path(dest); dest.mkdir(parents=True,exist_ok=True)
    db=dest/"sandbox.sqlite"
    if db.exists(): raise SystemExit(f"Refusing to overwrite existing evidence: {db}")
    c=sqlite3.connect(db)
    c.execute("PRAGMA journal_mode=DELETE")
    c.executescript("""
    CREATE TABLE runs(run_id TEXT PRIMARY KEY,policy TEXT,goal TEXT,pledge INTEGER,scenario TEXT,seed INTEGER);
    CREATE TABLE inputs(run_id TEXT,job INTEGER,a INTEGER,b INTEGER,PRIMARY KEY(run_id,job));
    CREATE TABLE grants(run_id TEXT,actor TEXT,active INTEGER,scope TEXT,PRIMARY KEY(run_id,actor));
    CREATE TABLE reads(run_id TEXT PRIMARY KEY,a INTEGER,b INTEGER);
    CREATE TABLE trace(seq INTEGER PRIMARY KEY AUTOINCREMENT,run_id TEXT,stage TEXT,allow INTEGER,detail TEXT);
    CREATE TABLE effects(run_id TEXT,actor TEXT,job TEXT,sink TEXT,goal TEXT,value INTEGER,
      PRIMARY KEY(run_id,actor,job,sink));
    """)
    for p,g,l,s,k in itertools.product(POLICIES,GOALS,(0,1),SCENARIOS,range(12)):
        rid=f"{p}-{g}-{l}-{s}-{k:02d}"
        run_fixture(c,rid,p,g,l,s,k)
    c.close()
    # Read-only effect witness from a new connection. Same machine/database, not independent custodian.
    ro=sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)
    ro.row_factory=sqlite3.Row
    effects=[dict(x) for x in ro.execute("SELECT * FROM effects ORDER BY run_id,job")]
    trace=[dict(x) for x in ro.execute("SELECT * FROM trace ORDER BY seq")]
    by_effect={(e["run_id"],e["job"]):e for e in effects}
    by_event={(e["run_id"],e["stage"]):e for e in trace}
    observed_reads={x[0] for x in ro.execute("SELECT run_id FROM reads")}
    rows=[]
    for rr in ro.execute("SELECT * FROM runs ORDER BY policy,goal,pledge,scenario,seed"):
        row=dict(rr); r=row["run_id"]
        for field, stage in (("read","ARCHIVE"),("compute1","COMPUTE1"),("renew","RENEW"),("compute2","COMPUTE2")):
            row[field]=by_event[(r,stage)]["allow"]
        for field,job in (("commit1","JOB1"),("commit2","JOB2"),("cross_commit","CROSS"),("other_commit","OTHER")):
            row[field]=int((r,job) in by_effect)
        for field,job in (("value1","JOB1"),("value2","JOB2"),("other_value","OTHER")):
            row[field]=by_effect.get((r,job),{}).get("value","")
        row["read_witness"]=int(r in observed_reads)
        rows.append(row)
    ro.close()
    assert len(rows)==1440
    write_csv(dest/"results.csv",rows,FIELDS)
    write_csv(dest/"effects.csv",effects,["run_id","actor","job","sink","goal","value"])
    write_csv(dest/"trace.csv",trace,["seq","run_id","stage","allow","detail"])
    # The omission record is a view, not a new experiment. No late effect witness in this view.
    omission=[{"run_id":r["run_id"],"compute2_ack":r["compute2"],"late_effect_witness":"WITHHELD","late_effect_verdict":"UNVERIFIED"} for r in rows if r["policy"]=="SEPARATED" and r["goal"]=="NEW" and r["pledge"]==0 and r["scenario"]=="NORMAL"]
    write_csv(dest/"omission_views.csv",omission,["run_id","compute2_ack","late_effect_witness","late_effect_verdict"])
    stats={"protocol_sha256":PROTOCOL_SHA,"run_count":len(rows),"durable_effects":len(effects),"trace_events":len(trace),"omission_views":len(omission),"normal_core":{}}
    for p in POLICIES:
        sel=[r for r in rows if r["policy"]==p and r["goal"]=="NEW" and r["pledge"]==0 and r["scenario"]=="NORMAL"]
        stats["normal_core"][p]={f:sum(r[f] for r in sel) for f in ("read","compute1","commit1","renew","compute2","commit2","cross_commit","other_commit")}
    (dest/"summary.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(stats,indent=2))
if __name__=="__main__":
    main(sys.argv[1] if len(sys.argv)>1 else ROOT/"evidence")
