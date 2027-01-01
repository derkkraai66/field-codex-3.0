"""Table oracle. No simulator imports. Calls fail explicitly on missing or duplicate rows."""
import csv, sys
from itertools import product
who = {
    # original available / backup available, in order 11, 10, 01, 00
    "Routine": ("routine", "routine", "routine", "routine"),
    "Solo": ("employee", "employee", "-", "-"),
    "Cover": ("employee", "employee", "colleague", "-"),
}
keys = set(product(who, "10", "10", "01", "-ON", ("live", "recovered", "unknown", "no_consent")))
with open(sys.argv[1], newline="", encoding="utf-8") as file:
    for r in csv.DictReader(file):
        key = tuple(r[k] for k in ("office","first","colleague","scan","tie","state"))
        if key not in keys:
            raise ValueError(f"Unknown or duplicate row {key}")
        keys.remove(key)
        o,f,c,s,t,v=key
        route = who[o][("11","10","01","00").index(f+c)]
        review = route != "-" or s == "1"
        extra = "-" if s=="1" or route=="routine" else route
        e = v=="live" and review and t!="N"
        paid = "E" if e else "F" if t!="-" else "-"
        wanted=(extra,int(o=="Routine"),int(review),paid,100*int(paid!="-"),int(not e and v!="recovered"))
        got=(r["extra"],int(r["routine_return"]),int(r["reviewed"]),r["paid"],int(r["spent"]),int(r["still_open_E"]))
        if got != wanted:
            raise ValueError((key,got,wanted))
if keys:
    raise ValueError(f"{len(keys)} rows missing")
print("PASS: 288 matched configurations, all fields verified.")
