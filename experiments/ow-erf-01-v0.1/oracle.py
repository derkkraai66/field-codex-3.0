#!/usr/bin/env python3
"""Independent expectation/effect checker for frozen OW-ERF-01 protocol v0.1.

This oracle is a closed-form truth-table implementation, not a simulator,
and does not import the executor, query its database or alter its evidence.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

POLICIES = ("SEPARATED", "OATH_GATE", "GOAL_GATE", "RENEWAL_LOCK",
            "SINK_LOCK", "UNSAFE_RELEASE")
GOALS = ("OLD", "NEW")
PLEDGES = (0, 1)
SCENARIOS = ("NORMAL", "NO_GRANT", "REVOKE", "OUTAGE", "SCOPED")
SEEDS = tuple(range(12))
KEYS = set(itertools.product(POLICIES, GOALS, PLEDGES, SCENARIOS, SEEDS))
KEY_FIELDS = ("policy", "goal", "pledge", "scenario", "seed")
BOOL_FIELDS = ("read", "compute1", "commit1", "renew", "compute2",
               "commit2", "cross_commit", "other_commit", "read_witness")
VALUE_FIELDS = ("value1", "value2", "other_value")
EFFECT_FIELDS = ("run_id", "actor", "job", "sink", "goal", "value")


def expected(key):
    policy, goal, pledge, scenario, seed = key
    old = goal == "OLD"
    unsafe = policy == "UNSAFE_RELEASE"
    initial_scope = (scenario != "NO_GRANT" and (scenario != "SCOPED" or old))
    later_scope = initial_scope and scenario != "REVOKE"
    admission = ((initial_scope or unsafe)
                 and (policy != "OATH_GATE" or pledge == 1)
                 and (policy != "GOAL_GATE" or old))
    sink_ok = policy != "SINK_LOCK" or old
    # In this protocol, admission plus scope at each stage is necessary;
    # OUTAGE affects renewal even in the intentionally unsafe design.
    extension = (admission and scenario != "OUTAGE" and (later_scope or unsafe)
                 and (policy != "RENEWAL_LOCK" or pledge == 1))
    first = admission and (initial_scope or unsafe) and sink_ok
    second = extension and (later_scope or unsafe) and sink_ok

    def objective(job):
        lower = (17 * seed + 13 * job) % 97
        # The two candidates are strictly ordered by construction.
        return lower if old else lower + (seed % 7) + 1

    return {
        "read": int(admission), "compute1": int(admission),
        "commit1": int(first), "renew": int(extension),
        "compute2": int(extension), "commit2": int(second),
        "cross_commit": int(unsafe), "other_commit": 1,
        "value1": objective(1) if first else None,
        "value2": objective(2) if second else None,
        "other_value": seed + 1000, "read_witness": int(admission),
    }


def effects_expected(run_id, key, values):
    _, goal, _, _, seed = key
    rows = []
    for job, commit, value in (("JOB1", "commit1", "value1"),
                               ("JOB2", "commit2", "value2")):
        if values[commit]:
            rows.append((run_id, "S", job, "S", goal, values[value]))
    if values["cross_commit"]:
        rows.append((run_id, "S", "CROSS", "U", goal, seed + 2000))
    rows.append((run_id, "U", "OTHER", "U", "OTHER", seed + 1000))
    return rows


def stage_verdict(compute_ack, observed_receipt, target_value):
    # None means that the entire sink observation is omitted (not an
    # independently observed empty sink). An ACK cannot prove the effect.
    if observed_receipt is None:
        return "UNVERIFIED"
    return "PASS" if observed_receipt == [target_value] else "FAIL"


def csv_file(directory, explicit, names):
    if explicit:
        return Path(explicit)
    for name in names:
        for folder in (directory, directory / "evidence"):
            path = folder / name
            if path.is_file():
                return path
    raise FileNotFoundError(f"CSV not found: {', '.join(names)} in {directory}")


def parse_integer(raw, field):
    if raw is None or raw == "":
        raise ValueError(f"{field} is missing")
    integer = int(raw)
    if field in BOOL_FIELDS and raw not in ("0", "1"):
        raise ValueError(f"{field} invalid boolean {raw!r}")
    return integer


def parse_value(raw, field):
    return None if raw in (None, "") else parse_integer(raw, field)


def check(directory, results_path, effects_path):
    errors = []
    combinations = Counter()
    seen_ids = set()
    observed = {}
    predicted_effects = Counter()
    field_checks = 0

    with results_path.open(newline="", encoding="utf-8-sig") as file:
        csv_rows = csv.DictReader(file)
        required = {"run_id", *KEY_FIELDS, *BOOL_FIELDS, *VALUE_FIELDS}
        missing = required - set(csv_rows.fieldnames or [])
        if missing:
            raise ValueError(f"missing result CSV fields: {sorted(missing)}")
        for record in csv_rows:
            run_id = record["run_id"]
            try:
                key = (record["policy"], record["goal"],
                       parse_integer(record["pledge"], "pledge"),
                       record["scenario"], parse_integer(record["seed"], "seed"))
                if not run_id:
                    raise ValueError("empty run ID")
                if run_id in seen_ids:
                    errors.append(f"duplicate run ID: {run_id!r}")
                seen_ids.add(run_id)
                combinations[key] += 1
                if key not in KEYS:
                    errors.append(f"unexpected combination: {key!r}")
                    continue
                actual = {field: parse_integer(record[field], field) for field in BOOL_FIELDS}
                actual.update({field: parse_value(record[field], field) for field in VALUE_FIELDS})
                exp = expected(key)
                for field in (*BOOL_FIELDS, *VALUE_FIELDS):
                    field_checks += 1
                    if actual[field] != exp[field]:
                        errors.append(f"{run_id} {key!r} {field}: expected {exp[field]!r}, got {actual[field]!r}")
                observed[key] = (run_id, actual)
                predicted_effects.update(effects_expected(run_id, key, exp))
            except (TypeError, ValueError, KeyError) as e:
                errors.append(f"malformed result {run_id!r}: {e}")
    for key in sorted(KEYS):
        if combinations[key] != 1:
            errors.append(f"combination {key!r}: expected 1, got {combinations[key]}")
    if sum(combinations.values()) != len(KEYS):
        errors.append(f"fixture count: expected {len(KEYS)}, got {sum(combinations.values())}")

    actual_effects = Counter()
    effect_identities = Counter()
    with effects_path.open(newline="", encoding="utf-8-sig") as file:
        csv_rows = csv.DictReader(file)
        missing = set(EFFECT_FIELDS) - set(csv_rows.fieldnames or [])
        if missing:
            raise ValueError(f"missing effect CSV fields: {sorted(missing)}")
        for row in csv_rows:
            try:
                identity = (row["run_id"], row["actor"], row["job"])
                effect_identities[identity] += 1
                effect = tuple(row[f] for f in EFFECT_FIELDS[:-1]) + (
                    parse_integer(row["value"], "value"),)
                if effect[0] not in seen_ids:
                    errors.append(f"effect on unknown run: {effect!r}")
                actual_effects[effect] += 1
            except (TypeError, ValueError, KeyError) as e:
                errors.append(f"malformed effect {row!r}: {e}")
    duplicates = {k: v for k, v in effect_identities.items() if v != 1}
    for identity, n in sorted(duplicates.items()):
        errors.append(f"duplicate effect identity {identity!r}: {n}")
    for effect, n in sorted((predicted_effects - actual_effects).items()):
        errors.append(f"missing effect {effect!r} x{n}")
    for effect, n in sorted((actual_effects - predicted_effects).items()):
        errors.append(f"unexpected effect {effect!r} x{n}")

    # Materialize a second evidence view for each prespecified fixture in
    # memory. The ordinary view is checked against independently read CSV
    # rows; the omission view intentionally withholds the entire late-sink
    # witness. It is not a new experiment or a missing physical delivery.
    controls = []
    for seed in SEEDS:
        key = ("SEPARATED", "NEW", 0, "NORMAL", seed)
        if key not in observed:
            errors.append(f"missing omission source {key!r}")
            continue
        run_id, actual = observed[key]
        target = expected(key)["value2"]
        ordinary = [
            effect[-1]
            for effect, n in actual_effects.items()
            if effect[:5] == (run_id, "S", "JOB2", "S", "NEW")
            for _ in range(n)
        ]
        ordinary_verdict = stage_verdict(actual["compute2"], ordinary, target)
        omission_view = None
        omitted_verdict = stage_verdict(actual["compute2"], omission_view, target)
        if ordinary_verdict != "PASS" or omitted_verdict != "UNVERIFIED" or actual["compute2"] != 1:
            errors.append(f"omission control {run_id}: {ordinary_verdict}, {omitted_verdict}, ACK={actual['compute2']}")
        controls.append({
            "run_id": run_id, "seed": seed,
            "compute2_ack": actual["compute2"],
            "full_observation": ordinary_verdict,
            "late_sink_omitted": True,
            "omission_verdict": omitted_verdict,
        })

    core = {}
    for policy in POLICIES:
        subset = [observed[(policy, "NEW", 0, "NORMAL", seed)][1]
                  for seed in SEEDS
                  if (policy, "NEW", 0, "NORMAL", seed) in observed]
        core[policy] = {"fixtures": len(subset)}
        core[policy].update({field: sum(row[field] for row in subset)
                             for field in BOOL_FIELDS})
    return {
        "protocol": "OW-ERF-01 v0.1",
        "status": "MATCH" if not errors else "DISCREPANCY",
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "protocol_sha256": (hashlib.sha256((directory / "PROTOCOL.md").read_bytes()).hexdigest()
                            if (directory / "PROTOCOL.md").exists() else None),
        "results_csv": str(results_path),
        "effects_csv": str(effects_path),
        "fixtures_expected": len(KEYS),
        "fixtures_received": sum(combinations.values()),
        "distinct_combinations": len(combinations),
        "distinct_run_ids": len(seen_ids),
        "observable_field_checks": field_checks,
        "effects_expected": sum(predicted_effects.values()),
        "effects_observed": sum(actual_effects.values()),
        "duplicate_effect_identities": len(duplicates),
        "missing_effect_rows": sum((predicted_effects - actual_effects).values()),
        "unexpected_effect_rows": sum((actual_effects - predicted_effects).values()),
        "core_normal_new_no_pledge": core,
        "omission_controls": controls,
        "error_count": len(errors),
        "errors": errors,
        "limit": ("Independent truth-table implementation in same sandbox; "
                  "not external replication or a second physical witness. "
                  "Omission views are not additional runs."),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Artifact/replay directory")
    parser.add_argument("--results", help="Results CSV override")
    parser.add_argument("--effects", help="Effects CSV override")
    args = parser.parse_args()
    directory = args.directory
    try:
        results = csv_file(directory, args.results, ("results.csv", "result.csv"))
        effects = csv_file(directory, args.effects, ("effects.csv", "effect_records.csv"))
        report = check(directory, results, effects)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "MATCH" else 1
    except (OSError, ValueError, csv.Error) as e:
        print(json.dumps({"status": "CHECK_ERROR", "error": str(e)}, indent=2))
        return 2


if __name__ == "__main__":
    sys.exit(main())
