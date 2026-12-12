"""P5s engine v6: metrics and the generated block of the report (HANDOFF-2026-10-08f T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v6/report.py           # runs/P5S/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v6/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5S).

Reads only engine v6's generated files (starts.json, queue.json, outputs.json and the outputs it lists, wherever the
storage rule put them, each checked against its sha256), the run's judging files and ledger, and the stores' records
through the engine. Covers: strata by question, state, class, sign and lane; the VIA table per construct (populations
and regions on SIGNED paths, by lane, with signs); the per-construct summary; late withdrawal; the gap register by
transition; judging; spend; storage; and where the paths resting on the TRACE statements (the brief's F4) appear. No
wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import hashlib
import json
import os
import sys

import v6path  # first: the import path
from graph import LABEL, MM, dumps_doc, load_registry, read_jsonl
from graph3 import quarantine_path
from graph6 import CARRY_RUNS6, MARKER_RUN, Graph6, carried6, load_inputs6
from graph5 import p3e_s_files, s_verdict_files5
from starts3 import ATTRIBUTION, load_gtopdb

run2, report2, report3, report4 = v6path.run2, v6path.report2, v6path.report3, v6path.report4
count, table, split_rows, spend_of = report2.count, report2.table, report2.split_rows, report4.spend_of
BEGIN = "<!-- BEGIN GENERATED (engine/v6/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = ("# Mechanism Map P5s: engine v6 (shortest paths per stratum, the VIA table, a necessity lane), one exploratory run "
         "on store r3e (EXPLORATORY)\n")
BOX = "A12"
REGISTRY = "engine-x-v6.json"
# The brief's F4 (HANDOFF-2026-10-08f §4): haloperidol raises c-Fos in indirect-pathway MSNs (either statement), and
# those neurons contribute to the aversive internal state (the statement or its MULTI_READOUT copy); a path "rests on"
# F4 when it carries at least one statement of each group.
TRACE = {"F4": {"groups": [["S-6d1cc60d30c8f75c", "S-a97108140e82cb30"], ["S-47568158940fe732", "S-2671a4565a6c5803:c2"]]}}


def input_files(r3, run, mm=MM):
    return (("store/v3/statements-b.jsonl.gz", "store/v3/entities.jsonl", "store/v2/admission.jsonl", f"{r3}/statements-b.jsonl",
             f"{r3}/entities.jsonl", f"{r3}/gate.jsonl") + s_verdict_files5(r3, mm) + p3e_s_files(r3, mm)
            + ("registry/routes-v4.json", "registry/engine-x-v6.json", "registry/engine-x-v5.json", "registry/engine-x-v4.json",
               "registry/engine-x-v3.json", "registry/engine-x-v2.json", "registry/engine-x-v1.json", "registry/templates-v3.json",
               "registry/vocab-v3.json", "registry/bridge-v1.json", "runs/P0/engagement/drugs.json",
               "runs/P5Y/judging/verdicts.jsonl", "runs/P5Y/judging/items.jsonl", "runs/P5Z/judging/verdicts.jsonl",
               "runs/P5V/judging/verdicts.jsonl", "runs/P5U/judging/verdicts.jsonl", f"runs/{MARKER_RUN}/marker-ids.json",
               f"runs/{MARKER_RUN}/proxy-review.json", f"runs/{run}/judging/verdicts.jsonl"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def load(base, name, jsonl=False):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        return None
    return read_jsonl(p) if jsonl else json.load(open(p, encoding="utf-8"))


def output_path(row, mm):
    return os.path.join(mm, row["where"])


def rests_on(stmt_ids, trace):
    s = set(stmt_ids)
    return all(s & set(g) for g in trace["groups"])


# ---------------------------------------------------------------- metrics
def pass2_metrics(manifest, mm, g):
    rows = manifest["outputs"]
    files, storage = {}, {}
    for name, row in sorted(rows.items()):
        p = output_path(row, mm)
        on_disk = sha(p)
        storage[name] = {"where": row["where"], "tracked": row["tracked"], "bytes": row["bytes"], "rows": row["rows"],
                         "sha256": row["sha256"], "on_disk_matches": on_disk == row["sha256"]}
        if on_disk is None:
            return None, storage
        files[name] = read_jsonl(p) if name.endswith(".jsonl") else json.load(open(p, encoding="utf-8"))
    strata = [r for name in sorted(files) if name.startswith("strata-") for r in files[name]]
    via, summ, gaps = files["via.jsonl"], files["summary.json"], files["gap-register.jsonl"]
    paths = {p["path_id"]: p for p in files["paths.jsonl"]}
    qsk = lambda r: f"{r['question']}|{r['state']}"  # noqa: E731
    by = collections.defaultdict(collections.Counter)
    for r in strata:
        k = f"{qsk(r)}|{r['class']}|{r['sign_table']}|{r['lane']}"
        by[k]["strata"] += 1
        by[k]["exact" if r["count_status"] == "EXACT" else "more_than_bound"] += 1
        by[k]["paths_in_exact"] += r["count"] or 0
        by[k]["listed"] += r["listed_n"]
        by[k]["listed_through_population"] += r["through_population"]
        by[k]["listed_through_region_activity"] += r["through_region_activity"]
    via_construct = {}
    for end, c in summ["constructs"].items():
        via_construct[end] = {"lane_order": c["lane_order"], "lanes": {
            ln: {"populations": {n["place"]: n["sign_pairs"] for n in c["lanes"][ln]["nodes"].values() if n["level"] == "L3"},
                 "regions": {n["place"]: n["sign_pairs"] for n in c["lanes"][ln]["nodes"].values() if n["level"] == "L4"},
                 "drugs": sorted({d for n in c["lanes"][ln]["nodes"].values() for d in n["drugs"]})} for ln in c["lane_order"]}}
    trace = {}
    for name, t in sorted(TRACE.items()):
        srows = []
        for r in strata:
            for i, p in enumerate(r["listed"]):
                if rests_on([s for ids in p["step_stmt_ids"] for s in ids], t):
                    srows.append({"question": r["question"], "state": r["state"], "start": r["start"], "end": r["end"], "class": r["class"],
                                  "net_sign": r["net_sign"], "lane": r["lane"], "rank_in_stratum": i + 1, "hops": p["hops"],
                                  "count": r["count"], "count_status": r["count_status"], "path_id": p["path_id"]})
        vrows = [{"question": v["question"], "state": v["state"], "start": v["start"], "end": v["end"], "node": v["node"], "lane": v["lane"],
                  "sign_at_node": v["sign_at_node"], "net_sign": v["net_sign"], "exemplar_path_id": v["exemplar_path_id"]}
                 for v in via if rests_on(paths[v["exemplar_path_id"]]["stmt_ids"], t)]
        trace[name] = {"rule": t, "strata": srows, "via": vrows}
    lw = [r for r in strata if r["state"] == "LATE_WITHDRAWAL"]
    level_rows = [r for r in gaps if r["kind"] == "LEVEL"]
    return {
        "strata": len(strata), "by_question_state_class_sign_lane": {k: dict(sorted(v.items())) for k, v in sorted(by.items())},
        "strata_by_net_sign": count(strata, lambda r: [f"{qsk(r)}|{r['net_sign']}"]),
        "count_status": count(strata, lambda r: [r["count_status"]]),
        "listing_incomplete": sum(1 for r in strata if not r["listing_complete"]),
        "moved_in": sum(r["moved_in"] for r in strata),
        "paths_listed_or_exemplar": len(paths),
        "via": {"rows": len(via), "by_question_state_lane_level": count(via, lambda v: [f"{qsk(v)}|{v['lane']}|{v['level']}"]),
                "by_node_type": count(via, lambda v: [v["node_type"]]),
                "unverified_by_start": manifest.get("via_unverified_by_start"), "exemplar_searches": manifest.get("via_exemplar_searches")},
        "via_by_construct": via_construct,
        "summary_by_construct": {end: {ln: {"populations": len(x["populations"]), "regions": len(x["regions"]), "drugs": len(x["drugs"])}
                                       for ln, x in c["lanes"].items()} for end, c in via_construct.items()},
        "late_withdrawal": {"strata": len(lw), "by_start_class_sign_lane": [
                                {"start": k[0], "origin_stmt_id": k[1], "class": k[2], "sign_table": k[3], "lane": k[4], "strata": n}
                                for k, n in sorted(collections.Counter((r["start"], r["origin_stmt_id"] or "", r["class"], r["sign_table"], r["lane"])
                                                                       for r in lw).items())],
                            "via_rows": sum(1 for v in via if v["state"] == "LATE_WITHDRAWAL"),
                            "no_start_rows": [{k: r.get(k) for k in ("start_kind", "missing", "adaptations_lasting", "adaptations_unknown_reversal")}
                                              for r in gaps if r["kind"] == "NO_START"]},
        "gap_register": {"by_kind": count(gaps, lambda r: [r["kind"]]),
                         "missing_transition_by_question_state": count(level_rows, lambda r: [f"{qsk(r)}|{r.get('missing_transition')}"]),
                         "skipped_transitions_on_listed_paths": {f"{r['question']}|{r['state']}|{r['class']}|{r['transition']}": r["paths"]
                                                                 for r in gaps if r["kind"] == "SKIPPED_TRANSITION"}},
        "trace": trace,
        "graph": {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items()))},
    }, storage


def metrics(run="P5S", r3="store/r3e", mm=MM, inp=None, base=None):
    base = base or run2.runs_dir(run, mm)
    reg = load_registry(REGISTRY)
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    items = load(base, os.path.join("judging", "items.jsonl"), True) or []
    ledger, manifest = load(base, "ledger.json"), load(base, "outputs.json")
    inp = inp or load_inputs6(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    g = Graph6(inp, 2)
    m = {"label": LABEL, "schema": "mechmap/p5s/metrics/v1", "registry": REGISTRY,
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run, mm)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"],
                       "markers_accepted": starts["markers_accepted"], "carried_verdicts": starts["carried_verdicts"]}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("strata", "strata_counts", "listed_candidate_paths")}
        m["queue"] = {k: q[k] for k in ("gated_usable", "gated_reachable", "queued", "gated_reachable_by_route", "gated_reachable_by_walk_hops",
                                        "queued_by_route_relation", "queued_by_walk_hops", "relation_to_candidate_paths")}
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route = collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
    carried, _cs = carried6(mm)
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "not_judged_by_reason": count([r for r in items if r.get("not_judged")], lambda r: [r["not_judged"]]),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "carried_from": list(CARRY_RUNS6), "carried": dict(sorted(collections.Counter(str(v) for v in carried.values()).items())),
                    "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    m["spend"] = spend_of(ledger, reg["cap_usd"])
    m["pass2"], m["storage"] = (None, None) if not manifest else pass2_metrics(manifest, mm, g)
    return m


__all__ = ["BEGIN", "END", "TITLE", "TRACE", "block", "input_files", "metrics", "render"]


# ---------------------------------------------------------------- the generated block
def jd(x):
    return json.dumps(x, sort_keys=True)


def signs(d):
    return "; ".join(f"{k} ({', '.join(v)})" for k, v in sorted(d.items())) or "none"


def block(m):
    L = [f"All tables: label {LABEL}. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. "
         "A stratum is (question, state, start, construct, class, net sign, lane); a lane is a set of flags (BRIDGED, "
         "MULTI_READOUT, NECESSITY, SUFFICIENCY), HEADLINE none. Each stratum lists at most 25 paths, shortest first; its count "
         "is exact when enumeration ends within 100,000 steps, else 'more than' that bound.", ""]
    if m.get("queue"):
        qd = m["queue"]
        L += ["## Pass 1 and the queue", "",
              f"Candidate strata: {m['pass1']['strata']}; listed candidate paths: {m['pass1']['listed_candidate_paths']}. "
              f"GATED usable {qd['gated_usable']}, reachable {qd['gated_reachable']}, queued {qd['queued']}; by route "
              f"{jd(qd['gated_reachable_by_route'])}; queued by walk hops {jd(qd['queued_by_walk_hops'])}.", ""]
    j = m["judging"]
    L += [f"## On-demand judging (box {BOX})", "",
          f"Queued {j['queued']}, judged {j['judged']}, not judged {j['not_judged']} {jd(j['not_judged_by_reason'])}; by final state "
          f"{jd(j['by_final_state'])}; arbiter calls {j['arbiter_calls']}; carried from {', '.join(j['carried_from'])}: {jd(j['carried'])}; "
          f"CLEARED usable in pass 2: {j['cleared_used_in_pass2']}.", ""]
    sp = m["spend"]
    L += ["## Spend", "", f"At seat prices: ${sp['cost_usd_seat_prices']} of the ${sp['cap_usd']} cap.", ""]
    p2 = m.get("pass2")
    if not p2:
        return L
    L += ["## Strata", "", f"Strata {p2['strata']}; count status {jd(p2['count_status'])}; listings cut short by the bound "
          f"{p2['listing_incomplete']}; paths filed under another stratum after merging {p2['moved_in']}.", ""]
    cols = ["strata", "exact", "more_than_bound", "paths_in_exact", "listed", "listed_through_population", "listed_through_region_activity"]
    L += table(["question", "state", "class", "sign", "lane"] + [c.replace("_", " ") for c in cols],
               [k.split("|") + [r.get(c, 0) for c in cols] for k, r in p2["by_question_state_class_sign_lane"].items()]) + [""]
    v = p2["via"]
    L += ["## The VIA table", "", f"Rows {v['rows']} (construct, node at L3 or L4, lane, sign at the node, net sign; each with one "
          f"shortest exemplar); by node type {jd(v['by_node_type'])}; exemplar searches {v['exemplar_searches']}; rows found by "
          f"reachability with no simple exemplar within the step bound (walks that revisit a node, or the bound reached), not "
          f"listed: {jd(v['unverified_by_start'])}.", ""]
    L += table(["question", "state", "lane", "level", "rows"], split_rows(v["by_question_state_lane_level"], 4)) + [""]
    L += ["### Per construct: populations and regions on SIGNED paths (HEADLINE lane first; signs: at the node / net)", ""]
    rows = []
    for end, c in p2["via_by_construct"].items():
        for ln in c["lane_order"]:
            x = c["lanes"][ln]
            rows.append([end, ln, signs(x["populations"]), signs(x["regions"]), len(x["drugs"])])
    L += table(["construct", "lane", "populations (signs)", "regions (signs)", "starting drugs"], rows) + [""]
    lw = p2["late_withdrawal"]
    L += ["## Late withdrawal", "", f"Strata {lw['strata']}; VIA rows {lw['via_rows']}; missing starts {jd(lw['no_start_rows'])}.", ""]
    L += table(["start", "origin (adaptation)", "class", "sign", "lane", "strata"],
               [[r["start"], r["origin_stmt_id"] or "none", r["class"], r["sign_table"], r["lane"], r["strata"]] for r in lw["by_start_class_sign_lane"]]) + [""]
    gr = p2["gap_register"]
    L += ["## Gap register", "", f"Rows by kind {jd(gr['by_kind'])}.", ""]
    L += table(["question", "state", "missing transition (furthest level by full steps)", "starts"],
               split_rows(gr["missing_transition_by_question_state"], 3)) + [""]
    L += table(["question", "state", "class", "skipped transition", "listed paths"], split_rows(gr["skipped_transitions_on_listed_paths"], 4)) + [""]
    L += ["## Traced statements", ""]
    for name, t in p2["trace"].items():
        L += [f"{name} (one statement of each group: {'; '.join(', '.join(g) for g in t['rule']['groups'])}): in {len(t['strata'])} "
              f"stratum listings and {len(t['via'])} VIA rows.", ""]
        L += table(["question", "state", "start", "construct", "class", "sign", "lane", "rank", "hops", "count"],
                   [[r["question"], r["state"], r["start"], r["end"], r["class"], r["net_sign"], r["lane"], r["rank_in_stratum"], r["hops"],
                     r["count"] if r["count"] is not None else "more than bound"] for r in t["strata"]]) + [""]
        L += table(["question", "state", "start", "construct", "node", "lane", "sign at node", "net sign"],
                   [[r["question"], r["state"], r["start"], r["end"], r["node"], r["lane"], r["sign_at_node"], r["net_sign"]] for r in t["via"]]) + [""]
    L += ["## Storage", ""]
    L += table(["output", "where", "tracked", "bytes", "rows", "sha256 matches"],
               [[k, r["where"], r["tracked"], r["bytes"], r["rows"], r["on_disk_matches"]] for k, r in m["storage"].items()]) + [""]
    return L


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3e", "run": "P5S"}
    check = "--check" in argv
    rest = [a for a in argv if a != "--check"]
    while rest:
        if rest[0] in ("--r3", "--run") and len(rest) > 1:
            opts[rest[0][2:]] = rest[1].replace("\\", "/").rstrip("/")
            rest = rest[2:]
        else:
            print(__doc__)
            return 2
    base = run2.runs_dir(opts["run"])
    m = metrics(run=opts["run"], r3=opts["r3"])
    mtext = dumps_doc(m)
    rp, mp = os.path.join(base, "REPORT.md"), os.path.join(base, "metrics.json")
    cur = open(rp, encoding="utf-8").read() if os.path.exists(rp) else None
    rtext = render(m, cur)
    if check:
        mcur = open(mp, encoding="utf-8").read() if os.path.exists(mp) else None
        stale = [n for n, a, b in (("metrics.json", mcur, mtext), ("REPORT.md", cur, rtext)) if a != b]
        print("report --check: " + ("OK" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    os.makedirs(base, exist_ok=True)
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(mtext)
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write(rtext)
    print("metrics.json and REPORT.md written;", json.dumps({"judging": m["judging"]["by_final_state"], "spend": m["spend"]["cost_usd_seat_prices"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
