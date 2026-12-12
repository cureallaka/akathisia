"""P5x engine: the run (HANDOFF-2026-10-06c P6, P7; registry/engine-x-v1.json). EXPLORATORY: no nulls, no time
slice, no gate queries; never reported as V-B, V-C or V-D; nothing is ranked. Offline: no network or model call.

    py -B discovery/mechmap/engine/run.py pass1     # candidate paths -> MM/work/p5x/; runs/P5X/queue.json
    py -B discovery/mechmap/engine/run.py pass2     # runs/P5X/paths.jsonl, shortcut-paths.jsonl, convergence.json,
                                                    #   gap-register.jsonl, ambiguity.json
    py -B discovery/mechmap/engine/run.py --check   # exit 1 unless every tracked output regenerates byte for byte

Starts (engine-x-v1 `starts`):
  Q1  ACUTE: A-seed drugs with an ANTAGONIZES, INVERSE_AGONIZES or PARTIAL_AGONIZES statement on DRD2 or on a family
      or complex containing it (L0).
  Q2  the Q1 drugs in ADAPTED (L0), and LATE_WITHDRAWAL paths from the objects of their lasting adaptations (states.py).
  Q3  ACUTE: ADORA2A (L1, the molecular target), and the A-seed drugs with a drug-target statement on ADORA2A or on a
      family or complex containing it (L0).
Ends: every construct in bridge-v1.json (all mappings) and the separability endpoints.
Pass 1 uses admitted and GATED statements; every GATED statement on a candidate path is queued, ordered by the number
of candidate paths it lies on (more first), then stmt_id, at most QUEUE_CAP. Pass 2 uses admitted and CLEARED
statements only, and only its paths are reported: full paths and SHORTCUT paths in separate tables.
The gap register also lists every quarantined UNMAPPED_READOUT phrase P3a recorded (MM/work/store-r3/quarantine.jsonl,
read for names, relations and PMIDs only), one row per phrase after NFKC, lower case and collapsed spaces.
"""
import collections
import hashlib
import json
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graph import LABEL, MM, Graph, dumps_doc, gate_open, jsonl_text, load_inputs, read_jsonl, route_name  # noqa: E402
from levels import LEVEL_NAMES, Levels  # noqa: E402
from search import PATH_CAP, Searcher, Start, path_sort_key  # noqa: E402
from states import multiply, withdrawal_starts  # noqa: E402

DRD2 = "uniprot:P14416"
ADORA2A = "uniprot:P29274"
Q1_RELATIONS = ("ANTAGONIZES", "INVERSE_AGONIZES", "PARTIAL_AGONIZES")
QUEUE_CAP = 300  # engine-x-v1 inputs.on_demand_gating; P6
RUNS = os.path.join(MM, "runs", "P5X")
WORK = os.path.join(MM, "work", "p5x")
QUARANTINE = os.path.join(MM, "work", "store-r3", "quarantine.jsonl")
TRACKED_PASS1 = ("queue.json",)
TRACKED_PASS2 = ("paths.jsonl", "shortcut-paths.jsonl", "convergence.json", "gap-register.jsonl", "ambiguity.json")


# ---------------------------------------------------------------- starts and ends
def ends_of(bridge):
    ends = {m["construct"] for c in bridge["c_terms"] for m in c["mappings"].values()}
    return sorted(ends | {s["construct"] for s in bridge["separability_endpoints"]})


def starts_of(graph, levels, a_seeds):
    focus_d2 = graph.families_containing(DRD2) | {DRD2}
    focus_a2a = graph.families_containing(ADORA2A) | {ADORA2A}
    q1 = sorted(d for d in a_seeds if any(e.relation in Q1_RELATIONS and e.dst in focus_d2 for e in graph.edges_from(d)))
    q3 = sorted(d for d in a_seeds if any(levels.is_drug_target(e) and e.dst in focus_a2a for e in graph.edges_from(d)))
    starts = [Start("Q1", "ACUTE", d, 0, focus_d2) for d in q1]
    starts += [Start("Q2", "ADAPTED", d, 0, focus_d2) for d in q1]
    lasting, unknown, other = withdrawal_starts(graph, q1)
    for edge, obj, sign in lasting:
        starts.append(Start("Q2", "LATE_WITHDRAWAL", obj, levels.level_reached(obj, edge, "DRUG"), None, edge, sign))
    starts.append(Start("Q3", "ACUTE", ADORA2A, 1, focus_a2a))
    starts += [Start("Q3", "ACUTE", d, 0, focus_a2a) for d in q3]
    adapt = {"lasting": len(lasting), "unknown_reversal": len(unknown), "other_reversal": len(other),
             "unknown_edges": unknown}
    return sorted(starts, key=Start.key), {"Q1": q1, "Q3_ligands": q3}, adapt


# ---------------------------------------------------------------- one pass
def run_pass(inp, pass_no, templates=None, path_cap=PATH_CAP):
    graph = Graph(inp, pass_no)
    levels = Levels(inp.vocab, templates)
    ends = ends_of(inp.bridge)
    searcher = Searcher(graph, levels, ends, path_cap=path_cap)
    starts, drugs, adapt = starts_of(graph, levels, inp.a_seeds)
    runs = []
    for st in starts:
        paths, capped = searcher.paths(st)
        runs.append({"start": st, "paths": paths, "capped": capped, "reach": searcher.reach(st)})
    return {"graph": graph, "levels": levels, "ends": ends, "starts": starts, "drugs": drugs, "adapt": adapt, "runs": runs}


def start_row(r):
    st = r["start"]
    full = sum(1 for p in r["paths"] if not p["shortcut"])
    return {"question": st.question, "state": st.state, "start": st.node, "start_level": LEVEL_NAMES[st.level],
            "origin_stmt_id": st.origin.stmt_id if st.origin else None, "paths_full": full,
            "paths_shortcut": len(r["paths"]) - full, "capped": r["capped"], **r["reach"]}


def graph_summary(res):
    g = res["graph"]
    return {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
            "excluded_by_reason": dict(g.excluded), "ends": res["ends"], "starts": res["drugs"],
            "adaptations_of_q1_drugs": {k: v for k, v in res["adapt"].items() if k != "unknown_edges"}}


# ---------------------------------------------------------------- pass 1: the queue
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
    return {
        "label": LABEL, "schema": "mechmap/p5x/queue/v1", "registry": "engine-x-v1.json", "pass": 1, "cap": QUEUE_CAP,
        "order": "candidate paths the statement lies on (more first), then stmt_id",
        "gated_on_candidate_paths": len(counts), "queued": len(rows),
        "gated_on_candidate_paths_by_route": dict(sorted(collections.Counter(
            route_name(g.usable[s]) for s in counts).items())),
        "queue": rows,
        "pass1": {"graph": graph_summary(res), "by_start": [start_row(r) for r in res["runs"]],
                  "candidate_paths": sum(len(r["paths"]) for r in res["runs"])},
    }


def pass1_outputs(inp, templates=None, path_cap=PATH_CAP):
    res = run_pass(inp, 1, templates, path_cap)
    cands = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    tracked = {"queue.json": dumps_doc(queue_doc(res))}
    work = {"pass1-paths.jsonl": jsonl_text(p for p in cands if not p["shortcut"]),
            "pass1-shortcut-paths.jsonl": jsonl_text(p for p in cands if p["shortcut"])}
    return tracked, work, res


# ---------------------------------------------------------------- pass 2: the outputs
def node_signs(p):
    """(node, cumulative sign on arrival, level) along a path; the start carries the path's first sign."""
    out = []
    sign = "+1"
    steps = p["steps"]
    k = 0
    if p["origin_stmt_id"]:
        sign = steps[0]["sign"]
        k = 1
    out.append((p["nodes"][0], sign, p["levels"][0]))
    for i, st in enumerate(steps[k:]):
        sign = multiply(sign, st["sign"])
        out.append((p["nodes"][i + 1], sign, p["levels"][i + 1]))
    return out


def convergence_doc(paths_by_table):
    doc = {"label": LABEL, "schema": "mechmap/p5x/convergence/v1", "between": ["Q1", "Q3"],
           "rule": "nodes on both a Q1 and a Q3 pass-2 path, with the cumulative sign on arrival; full and SHORTCUT tables apart"}
    for table, paths in paths_by_table.items():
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


def ambiguity_doc(paths_by_table):
    doc = {"label": LABEL, "schema": "mechmap/p5x/ambiguity/v1",
           "rule": "start-end pairs (per question and state) reached with both +1 and -1 net signs; full and SHORTCUT tables apart"}
    for table, paths in paths_by_table.items():
        by = collections.defaultdict(collections.Counter)
        for p in paths:
            by[(p["question"], p["state"], p["start"], p["end"])][p["net_sign"]] += 1
        rows = [{"question": q, "state": s, "start": a, "end": b, "net_signs": dict(sorted(c.items()))}
                for (q, s, a, b), c in sorted(by.items()) if c["+1"] and c["-1"]]
        doc[table] = rows
        doc["pairs_" + table] = len(by)
    return doc


def norm_phrase(s):
    return " ".join(unicodedata.normalize("NFKC", s or "").lower().split())


def unmapped_readouts(path=QUARANTINE):
    """One row per normalised behaviour-measure phrase of P3a's UNMAPPED_READOUT quarantine: the side it stood on, the
    relations, the record count and the PMIDs. Reads names, relations and PMIDs only."""
    if not os.path.exists(path):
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
    on_paths = collections.Counter(sid for p in reported for sid in p["stmt_ids"])
    unknown = {e.stmt_id: (e, True) for e in a["unknown_edges"]}
    g = res["graph"]
    for sid in sorted(on_paths):
        rec = g.usable.get(sid)
        if rec and rec["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN") and (rec.get("timescale") or {}).get("reversal") in (None, "UNKNOWN"):
            unknown.setdefault(sid, (None, False))
    for sid in sorted(unknown):
        rec = g.usable[sid]
        rows.append({"label": LABEL, "kind": "ADAPTATION_REVERSAL_UNKNOWN", "stmt_id": sid, "relation": rec["relation"],
                     "subject": rec["subject"]["id"], "object": rec["object"]["id"],
                     "state": (rec.get("system_state") or {}).get("state"), "pmid": (rec.get("evidence") or {}).get("pmid"),
                     "of_q1_drug": unknown[sid][1], "on_reported_paths": on_paths.get(sid, 0)})
    rows += readouts or []
    return rows


def pass2_outputs(inp, templates=None, path_cap=PATH_CAP, quarantine=QUARANTINE):
    res = run_pass(inp, 2, templates, path_cap)
    paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
    full = [p for p in paths if not p["shortcut"]]
    short = [p for p in paths if p["shortcut"]]
    tables = {"full": full, "shortcut": short}
    tracked = {
        "paths.jsonl": jsonl_text(full),
        "shortcut-paths.jsonl": jsonl_text(short),
        "convergence.json": dumps_doc(convergence_doc(tables)),
        "gap-register.jsonl": jsonl_text(gap_rows(res, paths, unmapped_readouts(quarantine))),
        "ambiguity.json": dumps_doc(ambiguity_doc(tables)),
    }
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
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def print_summary(res, pass_no):
    print(f"pass {pass_no}: usable {len(res['graph'].usable)} by admission {dict(sorted(res['graph'].admission_counts.items()))}")
    print("excluded", json.dumps(res["graph"].excluded, sort_keys=True))
    print("starts", json.dumps(res["drugs"], sort_keys=True), "adaptations", {k: v for k, v in res["adapt"].items() if k != "unknown_edges"})
    for r in res["runs"]:
        row = start_row(r)
        print(row["question"], row["state"], row["start"], row["start_level"], "full", row["paths_full"], "shortcut",
              row["paths_shortcut"], "capped", row["capped"], "furthest", row["furthest_level_full"],
              row["furthest_level_with_shortcuts"], "missing", row["missing_transition"])


def main(argv):
    if not argv or argv[0] not in ("pass1", "pass2", "--check"):
        print(__doc__)
        return 2
    if not (gate_open() and os.path.exists(os.path.join(MM, "store", "r3", "gate.jsonl"))):
        print("BLOCKED: routes-v4.json gate is not OPEN or store/r3/gate.jsonl is missing (T2 condition)")
        return 3
    if argv[0] == "pass1":
        tracked, work, res = pass1_outputs(load_inputs(with_verdicts=False))
        write_all(work, WORK)
        write_all(tracked, RUNS)
        print_summary(res, 1)
        q = json.loads(tracked["queue.json"])
        print("queue: gated on candidate paths", q["gated_on_candidate_paths"], "queued", q["queued"],
              "by route", q["gated_on_candidate_paths_by_route"], "candidate paths", q["pass1"]["candidate_paths"])
        return 0
    if argv[0] == "pass2":
        tracked, res = pass2_outputs(load_inputs())
        write_all(tracked, RUNS)
        print_summary(res, 2)
        print("quarantine sha256", sha256_file(QUARANTINE))
        return 0
    stale = compare(pass1_outputs(load_inputs(with_verdicts=False))[0], RUNS)
    if all(os.path.exists(os.path.join(RUNS, n)) for n in TRACKED_PASS2):
        stale += compare(pass2_outputs(load_inputs())[0], RUNS)
    else:
        stale += [n for n in TRACKED_PASS2 if not os.path.exists(os.path.join(RUNS, n))]
    print("run --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
    return 0 if not stale else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
