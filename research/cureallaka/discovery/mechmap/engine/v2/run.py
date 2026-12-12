"""P5y engine v2: the run (HANDOFF-2026-10-07 P2-P8; registry/engine-x-v2.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/v2/run.py pass1 --r3 store/r3b   # starts.json and queue.json in runs/P5Y/;
                                                                    #   candidate paths in MM/work/p5y/
    py -B discovery/mechmap/engine/v2/run.py pass2 --r3 store/r3b   # runs/P5Y/paths-full.jsonl, paths-partial.jsonl,
                                                                    #   paths-shortcut.jsonl, convergence.json,
                                                                    #   ambiguity.json, gap-register.jsonl
    py -B discovery/mechmap/engine/v2/run.py --check --r3 store/r3b # exit 1 unless every tracked output regenerates
                                                                    #   byte for byte
Options: --r3 <store dir under MM> (default store/r3b), --run <run id> (default P5Y).

Starts (starts.py), ends (v1: every construct in bridge-v1.json and the separability endpoints), pass 1 over admitted
and GATED statements, the queue (every GATED statement on a pass-1 candidate path, by the number of candidate paths it
lies on, then stmt_id, at most QUEUE_CAP), pass 2 over admitted and CLEARED statements only; only pass-2 paths are
reported, in three tables (FULL, PARTIAL, SHORTCUT), never mixed and never ranked. The gap register lists, per start,
the furthest level reached and the missing transition; per question, state and class, the skipped transitions and the
missing levels; a LATE_WITHDRAWAL question with no start; every adaptation with UNKNOWN reversal of a Q1 drug or on a
reported path; the cleared statements of other polarities into a construct; and the R3 store's quarantined
UNMAPPED_READOUT phrases (work/store-<r3>/quarantine.jsonl, read for names, relations and PMIDs only).
"""
import collections
import hashlib
import json
import os
import sys
import unicodedata

import graph2  # puts engine v1's modules on the import path
from graph import LABEL, MM, dumps_doc, gate_open, jsonl_text, read_jsonl, route_name
from graph2 import Graph2, load_inputs2, quarantine_path
from levels import LEVEL_NAMES
from levels2 import CLASSES, Levels2
from search import PATH_CAP, path_sort_key
from search2 import Searcher2
from starts import load_gtopdb, start_counts, starts_doc, starts_of
from states2 import multiply

QUEUE_CAP = 300  # engine-x-v1 inputs.on_demand_gating, kept by engine-x-v2; P7
TRACKED_PASS1 = ("starts.json", "queue.json")
TRACKED_PASS2 = ("paths-full.jsonl", "paths-partial.jsonl", "paths-shortcut.jsonl", "convergence.json", "ambiguity.json",
                 "gap-register.jsonl")
TABLE_FILES = {"FULL": "paths-full.jsonl", "PARTIAL": "paths-partial.jsonl", "SHORTCUT": "paths-shortcut.jsonl"}


def runs_dir(run, mm=MM):
    return os.path.join(mm, "runs", run)


def work_dir(run, mm=MM):
    return os.path.join(mm, "work", run.lower())


def ends_of(bridge):
    ends = {m["construct"] for c in bridge["c_terms"] for m in c["mappings"].values()}
    return sorted(ends | {s["construct"] for s in bridge["separability_endpoints"]})


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, path_cap=PATH_CAP):
    graph = Graph2(inp, pass_no)
    levels = Levels2(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher2(graph, levels, ends, path_cap=path_cap)
    starts, drugs, adapt = starts_of(graph, levels, inp)
    runs = []
    for st in starts:
        paths, capped = searcher.paths(st)
        runs.append({"start": st, "paths": paths, "capped": capped, "reach": searcher.reach2(st)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs}


def by_class(paths):
    c = collections.Counter(p["class"] for p in paths)
    return {k: c.get(k, 0) for k in CLASSES}


def start_row(r):
    st = r["start"]
    return {"question": st.question, "state": st.state, "start": st.node, "start_level": LEVEL_NAMES[st.level],
            "basis": list(st.basis), "start_sign": st.start_sign, "origin_stmt_id": st.origin.stmt_id if st.origin else None,
            "paths": by_class(r["paths"]), "capped": r["capped"], **r["reach"]}


def graph_summary(res):
    g = res["graph"]
    return {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
            "excluded_by_reason": dict(g.excluded), "bare_node_reading": dict(sorted(g.bare_read.items())),
            "usable_by_flag": dict(sorted(collections.Counter(g.flag[s] for s in g.usable).items())),
            "counter_evidence_by_polarity": dict(sorted(collections.Counter(r.get("polarity") for r in g.counter_records.values()).items())),
            "ends": res["ends"], "starts": start_counts(res["starts"]),
            "adaptations_of_q1_drugs": {k: v for k, v in res["adapt"].items() if k != "unknown_edges"}}


# ---------------------------------------------------------------- pass 1: the starts and the queue
def queue_doc(res):
    g = res["graph"]
    counts = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                if g.admission.get(sid) == "GATED":
                    counts[sid] += 1
    order = sorted(counts, key=lambda s: (-counts[s], s))
    rows = []
    for sid in order[:QUEUE_CAP]:
        rec = g.usable[sid]
        ev = rec.get("evidence") or {}
        rows.append({"stmt_id": sid, "route": route_name(rec), "relation": rec["relation"], "pmid": ev.get("pmid"),
                     "verification": ev.get("verification"), "candidate_paths": counts[sid]})
    cands = [p for r in res["runs"] for p in r["paths"]]
    return {
        "label": LABEL, "schema": "mechmap/p5y/queue/v1", "registry": "engine-x-v2.json", "pass": 1, "cap": QUEUE_CAP,
        "order": "candidate paths the statement lies on (more first), then stmt_id",
        "gated_on_candidate_paths": len(counts), "queued": len(rows),
        "gated_on_candidate_paths_by_route": dict(sorted(collections.Counter(route_name(g.usable[s]) for s in counts).items())),
        "queue": rows,
        "pass1": {"graph": graph_summary(res), "by_start": [start_row(r) for r in res["runs"]],
                  "candidate_paths": len(cands), "candidate_paths_by_class": by_class(cands)},
    }


def pass1_outputs(inp, templates=None, path_cap=PATH_CAP):
    res = run_pass(inp, 1, templates, path_cap)
    cands = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tracked = {"starts.json": dumps_doc(starts_doc(res["starts"], res["drugs"], inp, 1)),
               "queue.json": dumps_doc(queue_doc(res))}
    work = {"pass1-" + TABLE_FILES[c]: jsonl_text(p for p in cands if p["class"] == c) for c in CLASSES}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def node_signs(p):
    """(node, cumulative sign on arrival, level) along a path; a LATE_WITHDRAWAL start carries its adaptation's sign
    (v1's run.node_signs)."""
    out = []
    sign, k = "+1", 0
    steps = p["steps"]
    if p["origin_stmt_id"]:
        sign, k = steps[0]["sign"], 1
    out.append((p["nodes"][0], sign, p["levels"][0]))
    for i, st in enumerate(steps[k:]):
        sign = multiply(sign, st["sign"])
        out.append((p["nodes"][i + 1], sign, p["levels"][i + 1]))
    return out


def convergence_doc(tables):
    doc = {"label": LABEL, "schema": "mechmap/p5y/convergence/v1", "between": ["Q1", "Q3"],
           "rule": "nodes on both a Q1 and a Q3 pass-2 path, with the cumulative sign on arrival; FULL, PARTIAL and SHORTCUT tables apart"}
    for table, paths in tables.items():
        by = collections.defaultdict(lambda: {"Q1": collections.Counter(), "Q3": collections.Counter(),
                                              "Q1_paths": set(), "Q3_paths": set(), "levels": set()})
        for p in paths:
            if p["question"] not in ("Q1", "Q3"):
                continue
            for node, sign, lvl in node_signs(p):
                row = by[node]
                row[p["question"]][sign] += 1
                row[p["question"] + "_paths"].add(p["path_id"])
                row["levels"].add(lvl)
        rows = []
        for node in sorted(by):
            row = by[node]
            if not (row["Q1_paths"] and row["Q3_paths"]):
                continue
            signs = set(row["Q1"]) | set(row["Q3"])
            rows.append({"node": node, "levels": sorted(row["levels"]),
                         "Q1": {"paths": len(row["Q1_paths"]), "signs": dict(sorted(row["Q1"].items()))},
                         "Q3": {"paths": len(row["Q3_paths"]), "signs": dict(sorted(row["Q3"].items()))},
                         "opposite_signs": "+1" in signs and "-1" in signs})
        doc[table] = rows
    return doc


def ambiguity_doc(tables):
    doc = {"label": LABEL, "schema": "mechmap/p5y/ambiguity/v1",
           "rule": "start-end pairs (per question and state) reached with both +1 and -1 net signs; FULL, PARTIAL and SHORTCUT tables apart"}
    for table, paths in tables.items():
        by = collections.defaultdict(collections.Counter)
        for p in paths:
            by[(p["question"], p["state"], p["start"], p["end"])][p["net_sign"]] += 1
        doc[table] = [{"question": q, "state": s, "start": a, "end": b, "net_signs": dict(sorted(c.items()))}
                      for (q, s, a, b), c in sorted(by.items()) if c["+1"] and c["-1"]]
        doc["pairs_" + table] = len(by)
    return doc


def norm_phrase(s):
    return " ".join(unicodedata.normalize("NFKC", s or "").lower().split())


def unmapped_readouts(path):
    """v1's rows: one per normalised behaviour-measure phrase of the R3 store's UNMAPPED_READOUT quarantine (the side
    it stood on, the relations, the record count, the PMIDs). Reads names, relations and PMIDs only."""
    if not path or not os.path.exists(path):
        return None
    by = {}
    for r in read_jsonl(path):
        if r.get("reason") != "UNMAPPED_READOUT":
            continue
        st = r.get("statement") or {}
        for side in ("subject", "object"):
            ent = st.get(side)
            if not (isinstance(ent, dict) and ent.get("kind") == "BEHAVIOUR_MEASURE"):
                continue
            ph = norm_phrase(ent.get("name"))
            row = by.setdefault(ph, {"sides": collections.Counter(), "relations": collections.Counter(), "records": 0, "pmids": set()})
            row["sides"][side.upper()] += 1
            row["relations"][str(st.get("relation"))] += 1
            row["records"] += 1
            if r.get("pmid"):
                row["pmids"].add(str(r["pmid"]))
    return [{"label": LABEL, "kind": "UNMAPPED_READOUT", "phrase": ph, "sides": dict(sorted(v["sides"].items())),
             "relations": dict(sorted(v["relations"].items())), "records": v["records"], "pmids": sorted(v["pmids"])}
            for ph, v in sorted(by.items())]


def gap_rows(res, reported, readouts):
    rows = [{"label": LABEL, "kind": "LEVEL", **start_row(r)} for r in res["runs"]]
    a = res["adapt"]
    if not any(r["start"].state == "LATE_WITHDRAWAL" for r in res["runs"]):
        rows.append({"label": LABEL, "kind": "NO_START", "question": "Q2", "state": "LATE_WITHDRAWAL",
                     "missing": "LASTING_ADAPTATION", "adaptations_lasting": a["lasting"],
                     "adaptations_unknown_reversal": a["unknown_reversal"], "adaptations_other_reversal": a["other_reversal"]})
    skips, missing = collections.Counter(), collections.Counter()
    for p in reported:
        for s in p["skips"]:
            skips[(p["question"], p["state"], p["class"], s)] += 1
        for lv in p["missing_levels"]:
            missing[(p["question"], p["state"], p["class"], lv)] += 1
    for (q, s, c, t), n in sorted(skips.items()):
        a_, b_ = (LEVEL_NAMES.index(x) for x in t.split(">"))
        rows.append({"label": LABEL, "kind": "SKIPPED_TRANSITION", "question": q, "state": s, "class": c, "transition": t,
                     "skipped_levels": [LEVEL_NAMES[i] for i in range(a_ + 1, b_)], "paths": n})
    for (q, s, c, lv), n in sorted(missing.items()):
        rows.append({"label": LABEL, "kind": "MISSING_LEVEL", "question": q, "state": s, "class": c, "level": lv, "paths": n})
    on_paths = collections.Counter(sid for p in reported for sid in p["stmt_ids"])
    unknown = {e.stmt_id: True for e in a["unknown_edges"]}
    g = res["graph"]
    for sid in sorted(on_paths):
        rec = g.usable.get(sid)
        if rec and rec["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN") and (rec.get("timescale") or {}).get("reversal") in (None, "UNKNOWN"):
            unknown.setdefault(sid, False)
    for sid in sorted(unknown):
        rec = g.usable[sid]
        rows.append({"label": LABEL, "kind": "ADAPTATION_REVERSAL_UNKNOWN", "stmt_id": sid, "relation": rec["relation"],
                     "subject": rec["subject"]["id"], "object": rec["object"]["id"],
                     "state": (rec.get("system_state") or {}).get("state"), "pmid": (rec.get("evidence") or {}).get("pmid"),
                     "of_q1_drug": unknown[sid], "on_reported_paths": on_paths.get(sid, 0)})
    for sid, rec in sorted(g.counter_records.items()):
        if rec["object"]["id"].startswith("construct:"):
            rows.append({"label": LABEL, "kind": "COUNTER_INTO_CONSTRUCT", "stmt_id": sid, "subject": rec["subject"]["id"],
                         "relation": rec["relation"], "object": rec["object"]["id"], "polarity": rec.get("polarity"),
                         "state": (rec.get("system_state") or {}).get("state"), "flag": g.flag.get(sid),
                         "pmid": (rec.get("evidence") or {}).get("pmid")})
    return rows + (readouts or [])


def pass2_outputs(inp, templates=None, path_cap=PATH_CAP, quarantine=None):
    res = run_pass(inp, 2, templates, path_cap)
    paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tables = {c: [p for p in paths if p["class"] == c] for c in CLASSES}
    tracked = {TABLE_FILES[c]: jsonl_text(tables[c]) for c in CLASSES}
    tracked["convergence.json"] = dumps_doc(convergence_doc(tables))
    tracked["ambiguity.json"] = dumps_doc(ambiguity_doc(tables))
    tracked["gap-register.jsonl"] = jsonl_text(gap_rows(res, paths, unmapped_readouts(quarantine)))
    return tracked, res


# ---------------------------------------------------------------- files
def write_all(files, base):
    os.makedirs(base, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(base, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


def compare(files, base):
    stale = []
    for name, text in files.items():
        p = os.path.join(base, name)
        cur = open(p, encoding="utf-8").read() if os.path.exists(p) else None  # universal newlines: a CRLF checkout is not stale
        if cur != text:
            stale.append(name)
    return stale


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if p and os.path.exists(p) else None


def print_summary(res, pass_no):
    g = res["graph"]
    print(f"pass {pass_no}: usable {len(g.usable)} by admission {dict(sorted(g.admission_counts.items()))}")
    print("excluded", json.dumps(g.excluded, sort_keys=True))
    print("bare-node reading", json.dumps(dict(g.bare_read), sort_keys=True), "flags",
          json.dumps(dict(collections.Counter(g.flag[s] for s in g.usable)), sort_keys=True))
    print("starts", json.dumps(start_counts(res["starts"]), sort_keys=True))
    print("adaptations of Q1 drugs", {k: v for k, v in res["adapt"].items() if k != "unknown_edges"})
    per = collections.Counter()
    for r in res["runs"]:
        for p in r["paths"]:
            per[(r["start"].question, r["start"].state, p["class"])] += 1
    print("paths by question|state|class", json.dumps({"|".join(k): v for k, v in sorted(per.items())}, sort_keys=True))
    print("furthest (stepwise / with skips) by question|state",
          json.dumps(dict(sorted(collections.Counter(f"{r['start'].question}|{r['start'].state}|{r['reach']['furthest_level_stepwise']}"
                                                     f"/{r['reach']['furthest_level_with_skips']}" for r in res["runs"]).items())), sort_keys=True))


def parse(argv):
    if not argv or argv[0] not in ("pass1", "pass2", "--check"):
        return None
    opts = {"cmd": argv[0], "r3": "store/r3b", "run": "P5Y"}
    rest = argv[1:]
    while rest:
        if rest[0] in ("--r3", "--run") and len(rest) > 1:
            opts[rest[0][2:]] = rest[1].replace("\\", "/").rstrip("/")
            rest = rest[2:]
        elif rest[0] == "--check" and opts["cmd"] != "--check":
            return None
        else:
            return None
    return opts


def main(argv):
    o = parse(argv)
    if o is None:
        print(__doc__)
        return 2
    if not (gate_open() and os.path.exists(os.path.join(MM, o["r3"], "gate.jsonl"))):
        print(f"BLOCKED: routes-v4.json gate is not OPEN or {o['r3']}/gate.jsonl is missing")
        return 3
    gt = load_gtopdb()
    if gt is None:
        print("BLOCKED: the GtoPdb bulk files are not in MM/work/cache/gtopdb/ (T2 s1 downloads them)")
        return 3
    runs, work, qpath = runs_dir(o["run"]), work_dir(o["run"]), quarantine_path(o["r3"])

    def inputs(with_verdicts):
        return load_inputs2(r3=o["r3"], run=o["run"], with_verdicts=with_verdicts, gtopdb=gt)

    if o["cmd"] == "pass1":
        tracked, wk, res = pass1_outputs(inputs(False))
        write_all(wk, work)
        write_all(tracked, runs)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: gated on candidate paths", q["gated_on_candidate_paths"], "queued", q["queued"], "by route",
              q["gated_on_candidate_paths_by_route"], "candidate paths", q["pass1"]["candidate_paths"],
              q["pass1"]["candidate_paths_by_class"])
        print("gtopdb sha256", json.dumps(gt["sha256"], sort_keys=True))
        return 0
    if o["cmd"] == "pass2":
        tracked, res = pass2_outputs(inputs(True), quarantine=qpath)
        write_all(tracked, runs)
        print_summary(res, 2)
        print("quarantine sha256", sha256_file(qpath))
        return 0
    stale = compare(pass1_outputs(inputs(False))[0], runs)
    if all(os.path.exists(os.path.join(runs, n)) for n in TRACKED_PASS2):
        stale += compare(pass2_outputs(inputs(True), quarantine=qpath)[0], runs)
    else:
        stale += [n for n in TRACKED_PASS2 if not os.path.exists(os.path.join(runs, n))]
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
