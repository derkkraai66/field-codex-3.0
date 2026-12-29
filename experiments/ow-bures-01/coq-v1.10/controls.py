#!/usr/bin/env python3
"""Exercise the local wrapper on upstream fixtures, never using them as new results."""
from pathlib import Path
import runpy
import sys
import tempfile

tools = runpy.run_path(str(Path(__file__).with_name("replay.py")))


def reject(reason, func, *args):
    try:
        func(*args)
    except SystemExit as exc:
        if reason not in str(exc):
            raise
        print("REFUSED as expected:", reason)
    else:
        raise SystemExit("FAIL: accepted " + reason)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I controls.py inputs")
    with tempfile.TemporaryDirectory() as root:
        work = Path(root)
        pkg, logs = tools["unpack"](Path(sys.argv[1]), work)
        m2 = logs / "machine2"
        check = tools["check_transcript"]
        top = m2 / "check_v110.console"
        print("Positive control using the original machine2 log")
        check(pkg, top, m2, "8.20.1")
        reject("reused run identifier", tools["compare_receipts"],
               pkg / "runner_v1_4", logs, m2, "8.20.1")
        altered = work / "altered"
        altered.mkdir()
        (altered / (tools["PACKAGE"] + ".zip")).write_bytes(b"invalid archive")
        reject("SHA-256 mismatch", tools["unpack"], altered, altered)
        for f in m2.glob("RECEIPT*.zip"):
            (altered / f.name).write_bytes(f.read_bytes())
        text = (m2 / "run_v110.console").read_text()
        old = "coqchk -norec X2T_PRINT EXIT 0"
        test_log = altered / "run_v110.console"
        test_log.write_text(text.replace(old, "coqchk -norec X2T_TARGET EXIT 0"))
        reject("kernel recheck coverage", check, pkg, top, altered, "8.20.1")
        test_log.write_text(text.replace("coqchk -norec T2a_TARGET EXIT 0",
                                         "coqchk -norec F3_C3_FULL EXIT 0"))
        reject("build transcript differs", check, pkg, top, altered, "8.20.1")
        print("OW_CONTROLS_PASSED")


if __name__ == "__main__":
    main()
