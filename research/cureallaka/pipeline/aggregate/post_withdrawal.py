#!/usr/bin/env python3
"""The post-withdrawal intervention ledger, generated through the oracle.

    py -B pipeline/aggregate/post_withdrawal.py           # write both outputs
    py -B pipeline/aggregate/post_withdrawal.py --check   # exit 1 if the export is stale

Every count here is an answer from pipeline/oracle/engine.evaluate to a
corpus-query/v1 spec built in memory (named users only; thread-scoped
identities on a separate anon line) - nothing is counted a second way. This
module only enumerates which keys to ask about.

"Stopped state" = an intervention entry whose causative_agent_status_at_time
is `stopped` (the C5 definition: tried while the causing drug was stopped).

Outputs:
  data/processed/aggregates/post_withdrawal.json  gitignored, every key
  exports/post-withdrawal-v1.json                 tracked, counts only: keys with
      >= 10 stopped-state named users, exposure keys with >= 10 named users
      reporting improved/worsened, every family, the cohort counts.
No wall-clock time: meta carries the last commit that touched the producing
code, so an unchanged rerun is byte-identical. HYPOTHESIS LANE.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.oracle import engine, schema  # noqa: E402

FULL_OUT = REPO_ROOT / "data" / "processed" / "aggregates" / "post_withdrawal.json"
EXPORT = REPO_ROOT / "exports" / "post-withdrawal-v1.json"
EXPORT_MIN_USERS = 10
THRESHOLDS = (10, 25, 50, 100)
IW = ["improved", "worsened"]
STOPPED = ["stopped"]
# The code whose change can change a count (not the oracle's queries, results or renderers).
PRODUCING_CODE = ("pipeline/aggregate/post_withdrawal.py", "pipeline/oracle/engine.py",
                  "pipeline/oracle/rows.py", "pipeline/oracle/schema.py", "pipeline/oracle/stats.py",
                  "pipeline/atlas/features.py", "pipeline/aggregate/aggregate.py",
                  "pipeline/aggregate/load_profiles.py", "pipeline/aggregate/class_map.py",
                  "pipeline/aggregate/analysis2.py")
LANE = ("HYPOTHESIS - Ox/GLM v0.6.0 working set; counts only; not evidence, not public, "
        "not graph-promotable, no ranking")


def ask(rows, measure, cohort=()):
    spec = {"schema": "corpus-query/v1", "query_id": "Q-cure-PW-00",
            "population": {"cohort": list(cohort)}, "measure": measure,
            "contrast": None, "prediction": {"test": "none", "min_n": 0}}
    errs = schema.validate(spec)
    if errs:
        raise ValueError(errs)
    return engine.evaluate(spec, rows, {})


def _split(res):
    if res["verdict"] == "NOT_EVALUABLE":
        return {"not_evaluable": res["reason"]}
    named = {k: v for k, v in res["counts"]["a"].items() if k != "anon_users"}
    return {"named": named, "anon": res["counts"]["anon"]}


def _users(rows, cohort):
    return ask(rows, {"kind": "cohort_size"}, cohort)["cohort_users"]["a"]


def build(rows, progress=None):
    named = [r for r in rows if r["named"]]  # enumeration of keys only
    stopped_keys = sorted({e["key"] for r in named for e in r["interventions"]
                           if e["status"] == "stopped"})
    keys = {}
    for i, k in enumerate(stopped_keys):
        keys[k] = _split(ask(rows, {"kind": "four_class", "key": k, "status_at_time": STOPPED}))
        if progress and i % 200 == 0:
            progress(f"interventions {i}/{len(stopped_keys)}")
    fams = {f: _split(ask(rows, {"kind": "four_class", "family": f, "status_at_time": STOPPED}))
            for f in sorted(FAMILIES)}
    users = [v["named"]["users"] for v in keys.values()]
    cohort = {
        "named_with_intervention": _users(rows, [{"intervention.any": {}}]),
        "named_stopped_state": _users(rows, [{"intervention.any": {"status_at_time": STOPPED}}]),
        "stopped_state_distinct_keys": sum(1 for u in users if u >= 1),
        "stopped_state_keys_min_users": {str(t): sum(1 for u in users if u >= t)
                                         for t in THRESHOLDS},
    }

    expo_all = sorted({e["key"] for r in named for e in r["exposures"]})
    expo_iw = sorted({e["key"] for r in named for e in r["exposures"] if e["response"] in IW})
    ekeys = {}
    for i, k in enumerate(expo_all):
        entry = {"collapse": _split(ask(rows, {"kind": "exposure_response", "key": k}))}
        if k in expo_iw:
            entry["any"] = _split(ask(rows, {"kind": "exposure_response", "key": k,
                                             "count_mode": "any"}))
            entry["users_improved_or_worsened"] = _users(
                rows, [{"exposure.any": {"key": k, "response": IW}}])
        else:
            entry["users_improved_or_worsened"] = 0
        ekeys[k] = entry
        if progress and i % 200 == 0:
            progress(f"exposures {i}/{len(expo_all)}")
    efams = {}
    for f in sorted(FAMILIES):
        c = _split(ask(rows, {"kind": "exposure_response", "family": f}))
        if "not_evaluable" in c:
            efams[f] = {"collapse": c}
            continue
        efams[f] = {"collapse": c,
                    "any": _split(ask(rows, {"kind": "exposure_response", "family": f,
                                             "count_mode": "any"})),
                    "users_improved_or_worsened": _users(
                        rows, [{"exposure.any": {"family": f, "response": IW}}])}
    iw_users = [v["users_improved_or_worsened"] for v in ekeys.values()]
    any_users = [v["collapse"]["named"]["users"] for v in ekeys.values()]
    exposures = {
        "named_users_improved_or_worsened": _users(rows, [{"exposure.any": {"response": IW}}]),
        "distinct_keys_all_entries": len(expo_all),
        "distinct_keys_improved_or_worsened_entries": len(expo_iw),
        "keys_min25_users_improved_or_worsened": sum(1 for u in iw_users if u >= 25),
        "keys_min25_users_any_response": sum(1 for u in any_users if u >= 25),
        "keys": ekeys, "families": efams,
    }
    return {"cohort": cohort,
            "interventions_stopped_state": {"keys": keys, "families": fams},
            "exposures": exposures}


def export_view(full, meta):
    keys = {k: v for k, v in full["interventions_stopped_state"]["keys"].items()
            if v["named"]["users"] >= EXPORT_MIN_USERS}
    ex = dict(full["exposures"])
    ex["keys"] = {k: v for k, v in ex["keys"].items()
                  if v["users_improved_or_worsened"] >= EXPORT_MIN_USERS}
    return {"schema": "post-withdrawal/v1", "meta": meta, "cohort": full["cohort"],
            "interventions_stopped_state": {
                "keys": keys, "families": full["interventions_stopped_state"]["families"]},
            "exposures": ex,
            "export_floor": {"intervention_key_min_stopped_state_named_users": EXPORT_MIN_USERS,
                             "exposure_key_min_named_users_improved_or_worsened": EXPORT_MIN_USERS}}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def code_commit():
    return subprocess.run(["git", "-C", str(REPO_ROOT), "log", "-1", "--format=%H", "--",
                           *PRODUCING_CODE], capture_output=True, text=True,
                          check=True).stdout.strip()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    from pipeline.oracle.rows import data_meta, oracle_rows
    rows = oracle_rows()
    meta = dict(data_meta(rows), producing_code_commit=code_commit(), lane=LANE,
                definition="stopped state = intervention tried while the causative drug's "
                           "status_at_time was stopped; named users; four-class per user "
                           "per key via aggregate.collapse")
    full = build(rows, progress=lambda s: print(s, file=sys.stderr))
    text = dumps(export_view(full, meta))
    if args.check:
        now = EXPORT.read_text(encoding="utf-8") if EXPORT.exists() else None
        if now != text:
            print(f"STALE: {EXPORT.relative_to(REPO_ROOT)} differs from a fresh build")
            return 1
        print("post-withdrawal export matches a fresh build")
        return 0
    FULL_OUT.write_bytes(dumps(dict(full, meta=meta)).encode("utf-8"))
    EXPORT.parent.mkdir(parents=True, exist_ok=True)
    EXPORT.write_bytes(text.encode("utf-8"))
    c = full["cohort"]
    print(f"named_with_intervention {c['named_with_intervention']}; "
          f"named_stopped_state {c['named_stopped_state']}; "
          f"distinct keys {c['stopped_state_distinct_keys']}; "
          f"min users {c['stopped_state_keys_min_users']}")
    print(f"export: {len(export_view(full, meta)['interventions_stopped_state']['keys'])} keys")
    return 0


if __name__ == "__main__":
    sys.exit(main())
