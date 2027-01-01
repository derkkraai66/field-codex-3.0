"""Three deliberately corrupted copies. The audit must reject each one."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from audit import verify

with Path(__file__).with_name("cases.csv").open(newline="", encoding="utf-8") as f:
    reference = list(csv.DictReader(f))
with TemporaryDirectory() as work:
    for fault in ("missing", "unqualified", "displaced"):
        rows = [row.copy() for row in reference]
        index = {(r["case"],r["probe"]):r for r in rows}
        if fault == "missing":
            rows.pop()
        elif fault == "unqualified":
            index["original","review"].update(fits="1", accept="1", booked="B15 B16", after="MMJJ")
        else:
            index["original","either"].update(booked="A15 A16", after="JJFF", E_served="0")
        target = Path(work)/(fault+".csv")
        with target.open("w", newline="", encoding="utf-8") as stream:
            out = csv.DictWriter(stream, fieldnames=reference[0])
            out.writeheader()
            out.writerows(rows)
        try:
            verify(target)
        except ValueError as error:
            if not str(error).startswith("Missing" if fault == "missing" else "Mismatch"):
                raise
            print("Rejected as expected:", fault)
        else:
            raise RuntimeError(f"Undetected corruption: {fault}")
