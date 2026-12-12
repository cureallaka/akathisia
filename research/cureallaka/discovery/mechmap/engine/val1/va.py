"""P5o: V-A's sample, measure and floors (HANDOFF-2026-10-11b P3, T1 s3 and T3; validation-v1.json `va` with
validation-amendment-1.json `va_database_routes`; review-p5p-2026-10-11.json P5P-D6). Offline: no network call, no
model call. It computes; it never scores or ranks.

    py -B discovery/mechmap/engine/val1/va.py sample [--check]   # T1: runs/P5O/va-sample.json (ids only)
    py -B discovery/mechmap/engine/val1/va.py measure [--check]  # T3: runs/P5O/va.json and runs/P5O/pool.json

sample: the V-A frame (every pool statement on a witness path from any extended start to any construct, by route) is
recomputed in worker processes and must hash to runs/P5P/va-frame.json's frame_sha256; the P5p sampler
(tslice.va_sample, seed 20261011, 60 per route, all of a route with 60 or fewer) draws it. The panel routes are
R1-SIGNOR, R2 and R3; R1-ChEMBL and R1-UniProt-CA carry no sentence and every frame statement of theirs is re-checked
against its database record instead (P5P-D6). Ids only.
measure: per route n, CLEARED, REJECTED, INSUFFICIENT, ABSTAINED, NOT_JUDGED and the precision CLEARED / (judged -
abstained) with a Wilson 95% interval, labelled a precision estimate for the database routes (MATCH / checked) and a
re-clearance rate for R1-SIGNOR, R2 and R3 (the same panel cleared those statements before: an upper bound on
precision, not independent of the clearance). The floors (thresholds-v1.json precision_floors: R1 0.90 for every R1
source, R2 0.70, R3 0.80): a route whose point estimate is below its floor is dropped from the traversed pool; a route
with no estimate (nothing judged) is kept and marked NO_ESTIMATE (the rule acts on a point estimate; I10-11).
Panel outcomes (I10-8, I10-9): G0 routes (R1-SIGNOR, R2) take the row's final_state; R3 (both-judges rule with seat S)
is CLEARED or, when not, REJECTED if a deciding judge (J1, and J2 or S in J2's place) returned NOT_SUPPORTED, else
INSUFFICIENT. ABSTAINED: every seat called on the item returned a content-filter abstention. Items the item builder
did not judge (no sentence, a site statement) and items a cap stop left are NOT_JUDGED and outside the denominator.
Database outcomes: MATCH, MISMATCH (both checked) and NOT_CHECKED (a tool failure or a missing record).
"""
import collections
import hashlib
import json
import math
import os
import sys

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc

RUN_DIR = os.path.join(MM, "runs", "P5O")
P5P = os.path.join(MM, "runs", "P5P")
REG = os.path.join(MM, "registry")
SAMPLE = os.path.join(RUN_DIR, "va-sample.json")
VA_DB = os.path.join(RUN_DIR, "va-db.json")
PANEL_DIR = os.path.join(RUN_DIR, "va-panel")
SCHEMA = "mechmap/p5o/{}/v1"
PANEL_ROUTES = ("R1-SIGNOR", "R2", "R3")
DB_ROUTES = ("R1-ChEMBL", "R1-UniProt-CA")
G0_ROUTES = ("R1-SIGNOR", "R2")
Z95 = 1.959963984540054


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def floor_of(route):
    fl = load_json(os.path.join(REG, "thresholds-v1.json"))["precision_floors"]
    key = "R1" if route.startswith("R1") else route
    return fl[key]


def wilson(k, n, z=Z95):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)]


# ---------------------------------------------------------------- T1: the sample
def frame_ids():
    """route -> sorted stmt_ids of the V-A frame, recomputed (P5p's va_doc, worker processes)."""
    import par
    import tslice as TS
    run = par._run_module()
    fr = run.Frame()
    with par.Workers() as w:
        sids = w.statements(("real",), len(fr.starts))
    return TS.va_frame(fr.pl.graph, sids)


def sample_doc(frame):
    import tslice as TS
    want = load_json(os.path.join(P5P, "va-frame.json"))
    sha = hashlib.sha256(dumps_doc(frame).encode("utf-8")).hexdigest()
    if sha != want["frame_sha256"]:
        raise SystemExit(f"BLOCKED: the recomputed V-A frame hashes {sha[:12]}, runs/P5P/va-frame.json says "
                         f"{want['frame_sha256'][:12]}")
    drawn = TS.va_sample(frame)
    return {"label": "REGISTERED", "schema": SCHEMA.format("va-sample"),
            "registry": "validation-v1.json va; validation-amendment-1.json va_database_routes; review-p5p-2026-10-11.json P5P-D6",
            "rule": "the V-A frame of runs/P5P/va-frame.json (recomputed; its sha256 checked), drawn by the P5p sampler "
                    "(tslice.va_sample: random.Random(20261011), routes in sorted order, 60 per route without "
                    "replacement, all of a route with 60 or fewer). Panel routes R1-SIGNOR, R2, R3; the database routes "
                    "R1-ChEMBL and R1-UniProt-CA are re-checked in full. Ids only; drawn and written before registration "
                    "and before any V-A judging call",
            "seed": TS.VA_SEED, "per_route": TS.VA_N, "frame_sha256": sha,
            "frame_by_route": {k: len(v) for k, v in frame.items()},
            "panel_sample": {r: drawn[r] for r in PANEL_ROUTES if r in drawn},
            "database_recheck": {r: frame[r] for r in DB_ROUTES if r in frame},
            "counts": {"panel": {r: len(drawn.get(r, ())) for r in PANEL_ROUTES},
                       "database": {r: len(frame.get(r, ())) for r in DB_ROUTES}}}


# ---------------------------------------------------------------- T3: the measure and the floors
def g0_outcome(row):
    seats = [row.get("j1"), row.get("j2")] + ([row.get("arbiter")] if row.get("arbiter_called") else [])
    if all(s and s.get("filtered") for s in seats):
        return "ABSTAINED"
    return row["final_state"]


def r3_outcome(row):
    seats = [row.get("j1"), row.get("j2")] + ([row.get("s")] if row.get("s_called") else [])
    if all(s and s.get("filtered") for s in seats):
        return "ABSTAINED"
    if row["final_state"] == "CLEARED":
        return "CLEARED"
    second = row.get("s") if (row.get("j2") or {}).get("filtered") and row.get("s_called") else row.get("j2")
    deciding = [row.get("j1"), second]
    if any(s and s.get("verdict") == "NOT_SUPPORTED" for s in deciding):
        return "REJECTED"
    return "INSUFFICIENT"


def route_row(route, outcomes, n, label):
    c = collections.Counter(outcomes.values())
    judged = sum(c[x] for x in ("CLEARED", "REJECTED", "INSUFFICIENT", "ABSTAINED"))
    denom = judged - c["ABSTAINED"]
    prec = (c["CLEARED"] / denom) if denom else None
    fl = floor_of(route)
    verdict = "NO_ESTIMATE" if prec is None else ("BELOW_FLOOR" if prec < fl else "AT_OR_ABOVE_FLOOR")
    return {"route": route, "n": n, "judged": judged, "CLEARED": c["CLEARED"], "REJECTED": c["REJECTED"],
            "INSUFFICIENT": c["INSUFFICIENT"], "ABSTAINED": c["ABSTAINED"], "NOT_JUDGED": n - judged,
            "precision": round(prec, 6) if prec is not None else None,
            "wilson95": wilson(c["CLEARED"], denom), "label": label, "floor": fl, "floor_verdict": verdict,
            "consequence": "DROPPED" if verdict == "BELOW_FLOOR" else "KEPT"}


def db_row(route, rows, n):
    c = collections.Counter(r["result"] for r in rows)
    checked = c["MATCH"] + c["MISMATCH"]
    prec = (c["MATCH"] / checked) if checked else None
    fl = floor_of(route)
    verdict = "NO_ESTIMATE" if prec is None else ("BELOW_FLOOR" if prec < fl else "AT_OR_ABOVE_FLOOR")
    return {"route": route, "n": n, "checked": checked, "MATCH": c["MATCH"], "MISMATCH": c["MISMATCH"],
            "NOT_CHECKED": n - checked, "precision": round(prec, 6) if prec is not None else None,
            "wilson95": wilson(c["MATCH"], checked), "label": "PRECISION_ESTIMATE (database record re-check)",
            "floor": fl, "floor_verdict": verdict, "consequence": "DROPPED" if verdict == "BELOW_FLOOR" else "KEPT"}


def measure_docs():
    sample = load_json(SAMPLE)
    db = load_json(VA_DB)
    verdicts = {r["stmt_id"]: r for r in read_jsonl(os.path.join(PANEL_DIR, "verdicts.jsonl"))}
    rows = []
    for route in PANEL_ROUTES:
        ids = sample["panel_sample"].get(route, [])
        out = {}
        for s in ids:
            v = verdicts.get(s)
            if v is None:
                continue
            out[s] = r3_outcome(v) if route == "R3" else g0_outcome(v)
        rows.append(route_row(route, out, len(ids), "RE_CLEARANCE_RATE (the same panel cleared these statements "
                                                       "before: an upper bound on precision, not independent of the clearance)"))
    for route in DB_ROUTES:
        ids = sample["database_recheck"].get(route, [])
        got = [r for r in db["rows"] if r["stmt_id"] in set(ids)]
        rows.append(db_row(route, got, len(ids)))
    rows.sort(key=lambda r: r["route"])
    va = {"label": "REGISTERED", "schema": SCHEMA.format("va"),
          "registry": "validation-v1.json va; validation-amendment-1.json va_database_routes; thresholds-v1.json precision_floors",
          "rule": __doc__.split("measure:")[1].split("Panel outcomes")[0].strip().replace("\n", " "),
          "outcome_rules": "G0 routes take the row's final_state; R3 CLEARED, else REJECTED when a deciding judge said "
                           "NOT_SUPPORTED, else INSUFFICIENT; ABSTAINED when every seat called was content-filtered",
          "routes": rows,
          "panel_any_seat_filtered": sum(1 for v in verdicts.values()
                                         if any((v.get(k) or {}).get("filtered") for k in ("j1", "j2", "arbiter", "s"))),
          "panel_rows": len(verdicts)}
    dropped = sorted(r["route"] for r in rows if r["consequence"] == "DROPPED")
    frame = sample["frame_by_route"]
    pool = {"label": "REGISTERED", "schema": SCHEMA.format("pool"),
            "registry": "validation-v1.json va consequence; HANDOFF-2026-10-11b P3",
            "rule": "a route whose V-A point estimate is below its floor is dropped from the traversed pool for T4 and T5; "
                    "the registered run removes its records before engine v8 builds the pass-2 graph (regrun.py, I10-1)",
            "dropped_routes": dropped, "kept_routes": sorted(r for r in frame if r not in dropped),
            "frame_statements_by_route": frame,
            "frame_statements_dropped": sum(frame.get(r, 0) for r in dropped)}
    return va, pool


def write_or_check(path, doc, check):
    text = dumps_doc(doc)
    if check:
        return os.path.exists(path) and open(path, encoding="utf-8").read() == text
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True


def main(argv):
    check = "--check" in argv
    if argv[:1] == ["sample"]:
        if not check and os.path.exists(SAMPLE):
            print("runs/P5O/va-sample.json exists: the sample is drawn once (use --check)")
            return 1
        doc = sample_doc(frame_ids())
        ok = write_or_check(SAMPLE, doc, check)
        print(("va sample --check: " + ("identical" if ok else "STALE")) if check else
              "va-sample.json: " + json.dumps(doc["counts"], sort_keys=True))
        return 0 if ok else 1
    if argv[:1] == ["measure"]:
        va, pool = measure_docs()
        a = write_or_check(os.path.join(RUN_DIR, "va.json"), va, check)
        b = write_or_check(os.path.join(RUN_DIR, "pool.json"), pool, check)
        if check:
            print("va measure --check: " + ("identical" if a and b else "STALE"))
            return 0 if a and b else 1
        for r in va["routes"]:
            print(r["route"], r["n"], r.get("judged", r.get("checked")), r["precision"], r["wilson95"], r["floor"],
                  r["floor_verdict"], r["consequence"])
        print("dropped", pool["dropped_routes"])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
