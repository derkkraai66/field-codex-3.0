#!/usr/bin/env python3
"""Check register.json and generate a local-file-compatible classic JS bundle."""
import json
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/"data/register.json"
data=json.loads(src.read_text(encoding="utf-8"))
ids=[e["id"] for e in data["entries"]]
assert len(ids)==len(set(ids)), "Duplicate ID"
collections={c["id"] for c in data["collections"]}
assert len(collections)==len(data["collections"])
for e in data["entries"]:
    assert e["collection"] in collections
    assert e["kind"] in data["kinds"]
    assert e["quality"] in data["qualities"]
    assert e["execution"] in data["statuses"]
    date.fromisoformat(e["date"])
    assert e["verdict"] in [None,"PASS","FAIL","UNVERIFIED"]
    assert e["execution"] == "EXECUTED" or e["verdict"] is None
    if e["execution"] == "NOT_EXECUTED":
        assert not any(e[k] for k in ("observations","interpretations","claims","evidence")), e["id"]
    for field in ("expectations","observations","interpretations","hypotheses","claims","limitations","code","evidence","followup","versions","sources","related","tags"):
        assert isinstance(e[field],list), (e["id"],field)
    assert e["sources"], e["id"]
    assert all(r in ids and r!=e["id"] for r in e["related"]),e["id"]
    for l in e["sources"]+e["code"]+e["evidence"]:
        assert l["url"].startswith("https://"),l
        assert l["label"],l
# prevent accidental HTML-termination if copied inline; classic JS can run under file://
js="window.OW_REGISTER = "+json.dumps(data,ensure_ascii=True,indent=2).replace("</","<\\/")+";\n"
(ROOT/"data/register.js").write_text(js,encoding="utf-8")
print(f"Validated {len(ids)} entries; generated data/register.js")
