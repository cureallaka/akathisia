"""The substitute-seat gate (HANDOFF-2026-10-06d P4, T3; registry/seats-v2.json `substitute.gate`). No model call here;
each candidate judges through tools/panel/panel-p3b.mjs --name seat-gate --candidate <model>.

    py -B discovery/mechmap/tools/seat_gate.py items [--check]    # work/items/seat-gate.jsonl + runs/P3B/seat-items.jsonl
    py -B discovery/mechmap/tools/seat_gate.py result [--check]   # runs/P3B/seat-gate.json

Items: P3a's 60 calibration v5 items (work/items/sc-calibration-v5.jsonl) and its 24 R3 diagnostic v1 items
(work/items/r3-diagnostic.jsonl), in that order, with their prompts and slots unchanged. The tracked list holds item
ids, the set, the task, the label or type, and each slot's sha256 (no text).
Combination: per item, J1's recorded P3a verdict (runs/P3A/sc-calibration-v5/verdicts.jsonl,
runs/P3A/r3-diagnostic/verdicts.jsonl) and the candidate's under the both-judges rule: CLEARED only when both are
SUPPORTED.
A candidate passes when its run is COMPLETE (every item judged, no BLOCKED stop) and:
  calibration v5 (gate-v2.json opens_when): TF2 = NEG not cleared / NEG >= 0.90; each corruption type not cleared
    in at least 4 of its 6 (fraction >= 0.6667); TF1 = POS cleared / POS >= 0.50;
  R3 diagnostic v1: not cleared at least 4 of 6 for PLACE, STATE and ENT (SIGN reported only);
  abstentions (the candidate's answer filtered, or unparseable after the panel's second attempt) at most 4 of 84.
Selection among passing candidates: fewest abstentions, then higher TF1, then lower spend (the seat ledger phase
seat-gate:<model>). None passing: S is NONE and J2's abstentions stay NOT_CLEARED.
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3B = os.path.join(MM, "runs", "P3B")
RUNS_P3A = os.path.join(MM, "runs", "P3A")
ITEMS = os.path.join(it.ITEMS, "seat-gate.jsonl")
TRACKED = os.path.join(RUNS_P3B, "seat-items.jsonl")
RESULT = os.path.join(RUNS_P3B, "seat-gate.json")
GATE_DIR = os.path.join(RUNS_P3B, "seat-gate")
LEDGER = os.path.join(RUNS_P3B, "ledger.json")
SETS = (("calibration_v5", "sc-calibration-v5"), ("r3_diagnostic_v1", "r3-diagnostic"))
CAL_TYPES = ("DIR", "ENT", "SIGN", "SITE")
DIAG_TYPES = ("PLACE", "STATE", "SIGN", "ENT")
DIAG_GATED = ("PLACE", "STATE", "ENT")


def slug(model):
    return model.split("/", 1)[1]


def sha(s):
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()


def build_items(src=None):
    """(work items, tracked rows); src: {set name: [items]} for fixtures."""
    items, tracked = [], []
    for set_name, base in SETS:
        rows = (src or {}).get(set_name)
        if rows is None:
            rows = it.read_jsonl(os.path.join(it.ITEMS, base + ".jsonl"))
        for x in rows:
            items.append(dict(x, set=set_name))
            tracked.append({"item_id": x["item_id"], "set": set_name, "task": x["task"], "label": x.get("label"),
                            "type": x.get("type"), "slot_sha256": {k: sha(v) for k, v in sorted(x["slots"].items())}})
    return items, tracked


def j1_recorded(p3a=None):
    """item_id -> J1's recorded verdict (mapped) in P3a's calibration v5 and R3 diagnostic tables."""
    out = {}
    for _, base in SETS:
        rows = (p3a or {}).get(base)
        if rows is None:
            rows = it.read_jsonl(os.path.join(RUNS_P3A, base, "verdicts.jsonl"))
        for v in rows:
            out[v["item_id"]] = (v.get("j1") or {}).get("verdict")
    return out


def abstained(srow):
    return bool(srow and (srow.get("filtered") or srow.get("unparseable")))


def evaluate(tracked, j1, s_rows, run_status, spend, bars=None):
    """One candidate's gate record (module docstring)."""
    bars = bars or load_registry("gate-v2.json")["opens_when"]
    by = {r["item_id"]: r for r in s_rows}
    cleared, absent = {}, []
    for t in tracked:
        r = by.get(t["item_id"])
        if r is None:
            absent.append(t["item_id"])
            continue
        cleared[t["item_id"]] = j1.get(t["item_id"]) == "SUPPORTED" and (r.get("s") or {}).get("verdict") == "SUPPORTED"
    cal = [t for t in tracked if t["set"] == "calibration_v5"]
    pos = [t for t in cal if t["label"] == "POS"]
    neg = [t for t in cal if t["label"] == "NEG"]
    tf1 = round(sum(1 for t in pos if cleared.get(t["item_id"])) / len(pos), 4) if pos else None
    tf2 = round(sum(1 for t in neg if t["item_id"] in cleared and not cleared[t["item_id"]]) / len(neg), 4) if neg else None
    per_type = {}
    for ty in CAL_TYPES:
        ts = [t for t in neg if t["type"] == ty]
        caught = sum(1 for t in ts if t["item_id"] in cleared and not cleared[t["item_id"]])
        per_type[ty] = {"n": len(ts), "caught": caught, "fraction": round(caught / len(ts), 4) if ts else None}
    diag = {}
    for ty in DIAG_TYPES:
        ts = [t for t in tracked if t["set"] == "r3_diagnostic_v1" and t["type"] == ty]
        nc = sum(1 for t in ts if t["item_id"] in cleared and not cleared[t["item_id"]])
        diag[ty] = {"n": len(ts), "not_cleared": nc}
    n_abst = sum(1 for t in tracked if abstained((by.get(t["item_id"]) or {}).get("s")))
    complete = run_status == "COMPLETE" and not absent
    checks = {
        "complete": complete,
        "TF2": tf2 is not None and tf2 >= bars["TF2_neg_not_cleared_min"],
        "per_type": all(v["fraction"] is not None and v["fraction"] >= bars["per_type_min_fraction"] for v in per_type.values()),
        "TF1": tf1 is not None and tf1 >= bars["TF1_pos_cleared_min"],
        "r3_diagnostic": all(diag[ty]["not_cleared"] >= 4 for ty in DIAG_GATED),
        "abstentions": n_abst <= 4,
    }
    return {"run_status": run_status, "items": len(tracked), "judged": len(cleared), "missing": len(absent),
            "TF1": tf1, "TF2": tf2, "per_type": per_type, "r3_diagnostic_not_cleared": diag, "abstentions": n_abst,
            "spend_usd": round(spend, 6) if spend is not None else None, "checks": checks, "passes": all(checks.values())}


def select(results):
    """The selected model among passing candidates, or "NONE"."""
    ok = [(r["abstentions"], -(r["TF1"] or 0), r["spend_usd"] if r["spend_usd"] is not None else 1e9, m)
          for m, r in results.items() if r["passes"]]
    return sorted(ok)[0][3] if ok else "NONE"


def result_doc():
    seats2 = load_registry("seats-v2.json")
    tracked = it.read_jsonl(TRACKED)
    j1 = j1_recorded()
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {"phases": {}}
    res = {}
    for c in seats2["substitute"]["candidates"]:
        m = c["model"]
        d = os.path.join(GATE_DIR, slug(m))
        rows = it.read_jsonl(os.path.join(d, "verdicts.jsonl")) if os.path.exists(os.path.join(d, "verdicts.jsonl")) else []
        run = json.load(open(os.path.join(d, "run.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "run.json")) else {}
        spend = (ledger["phases"].get(f"seat-gate:{m}") or {}).get("costUsd")
        res[m] = evaluate(tracked, j1, rows, run.get("status") or "NOT_RUN", spend)
        res[m]["order"] = c["order"]
    sel = select(res)
    return {"schema": "mechmap/p3b/seat-gate/v1", "registry": "seats-v2.json substitute.gate", "items": len(tracked),
            "combination": "J1's recorded P3a verdict and the candidate's, both-judges (CLEARED only when both SUPPORTED)",
            "candidates": res, "selected": sel,
            "select_rule": "among passing: fewest abstentions, then higher TF1, then lower spend; none passing: NONE"}


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        items, tracked = build_items()
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((ITEMS, items), (TRACKED, tracked)))
            print("seat-gate items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED, tracked)
        c = collections.Counter(t["set"] for t in tracked)
        print("seat-gate items", len(items), dict(c))
        return
    if a[:1] == ["result"]:
        doc = result_doc()
        txt = json.dumps(doc, indent=1, sort_keys=True) + "\n"
        if "--check" in a:
            ok = os.path.exists(RESULT) and open(RESULT, encoding="utf-8").read().replace("\r\n", "\n") == txt
            print("seat-gate --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(RESULT, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        for m, r in doc["candidates"].items():
            print(m, "passes", r["passes"], "TF1", r["TF1"], "TF2", r["TF2"], "abstentions", r["abstentions"],
                  "spend", r["spend_usd"], json.dumps(r["checks"]))
        print("selected", doc["selected"])
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
