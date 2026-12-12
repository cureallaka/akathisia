"""P5r engine v7: metrics and the generated block of the report (HANDOFF-2026-10-08g T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v7/report.py           # runs/P5R/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v7/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5R).

Engine v6's report (engine/v6/report.py, loaded as report6 and imported unchanged) over engine v7's outputs: everything
P5s's report covered (strata by question, state, class, sign and lane; the VIA table per construct; late withdrawal; the
gap register; judging; spend; storage; the F4 trace), plus the transmitter classes, the TRANSMITTER_SIGN step's use
(pass 1 and pass 2: strata and counted paths with the step, by question, state, sign and lane; listed paths and steps
by population and class) and the SIGNED paths through both a cell population and a region, by construct and lane.
Reads only generated files (each output checked against its sha256 in outputs.json), the run's judging files and
ledger, and the stores' records through the engine. No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import json
import os
import sys

import v7path  # first: the import path
from graph import LABEL, MM, dumps_doc, load_registry, read_jsonl
from graph3 import quarantine_path
from graph7 import CARRY_RUNS7, Graph7, carried7, load_inputs7
from starts3 import ATTRIBUTION, load_gtopdb

run2, report2, report4, report6 = v7path.run2, v7path.report2, v7path.report4, v7path.report6
count, table, split_rows, spend_of = report2.count, report2.table, report2.split_rows, report4.spend_of
sha, load, output_path, jd, signs = report6.sha, report6.load, report6.output_path, report6.jd, report6.signs
BEGIN = "<!-- BEGIN GENERATED (engine/v7/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = ("# Mechanism Map P5r: engine v7 (a transmitter sign for a population's projection), the 81 unjudged statements, "
         "one exploratory run on store r3e (EXPLORATORY)\n")
BOX = "A13"
REGISTRY = "engine-x-v7.json"
TS = "TRANSMITTER_SIGN"


def input_files(r3, run, mm=MM):
    return report6.input_files(r3, run, mm) + ("registry/engine-x-v7.json", "runs/P5S/queue.json", "runs/P5S/judging/verdicts.jsonl",
                                               f"runs/{run}/transmitter-classes.json")


def classes_of(base):
    d = load(base, "transmitter-classes.json")
    if not d:
        return None
    return {"cl_release": d["cl_release"], "source": d["source"],
            "classes": [{k: r[k] for k in ("cl_id", "label", "class", "sign", "projects_to_statements", "usable_projects_to_edges_pass1")}
                        for r in d["classes"]]}


# ---------------------------------------------------------------- metrics: engine v7's additions
def ts_strata(strata):
    """"<question>|<state>|<sign table>|<lane>" -> strata with a TRANSMITTER_SIGN path, counted paths with the step (exact
    strata), strata past the bound listing one, listed paths with the step."""
    c = collections.defaultdict(collections.Counter)
    for r in strata:
        if not (r.get("transmitter_sign_paths") or r.get("listed_transmitter_sign")):
            continue
        k = f"{r['question']}|{r['state']}|{r['sign_table']}|{r['lane']}"
        c[k]["strata"] += 1
        if r.get("transmitter_sign_paths") is not None:
            c[k]["paths_exact"] += r["transmitter_sign_paths"]
        else:
            c[k]["strata_more_than_bound"] += 1
        c[k]["listed"] += r.get("listed_transmitter_sign", 0)
    return {k: dict(sorted(v.items())) for k, v in sorted(c.items())}


def ts_steps(paths):
    """TRANSMITTER_SIGN steps on the listed and exemplar paths, by population, class and region reached."""
    c = collections.Counter()
    for p in paths.values():
        for b in p.get("bridges") or ():
            if b["bridge"] == TS:
                c[(b["population"], str(b["transmitter_class"]), b["to"])] += 1
    return [{"population": k[0], "class": k[1], "to": k[2], "path_steps": n} for k, n in sorted(c.items())]


def both_layers(strata):
    """SIGNED listed paths through both a cell population and a region's activity, by construct and lane."""
    by = collections.defaultdict(lambda: {"strata": 0, "listed": 0, "listed_transmitter_sign": 0, "populations": set(),
                                          "regions": set(), "drugs": set(), "questions_states": set()})
    for r in strata:
        if r["sign_table"] != "SIGNED":
            continue
        hit = [p for p in r["listed"] if p["populations"] and p["region_activity"]]
        if not hit:
            continue
        x = by[(r["end"], r["lane"])]
        x["strata"] += 1
        x["listed"] += len(hit)
        x["listed_transmitter_sign"] += sum(1 for p in hit if TS in p["bridge_names"])
        for p in hit:
            x["populations"].update(p["populations"])
            x["regions"].update(p["region_activity"])
        x["drugs"].add(r["start"])
        x["questions_states"].add(f"{r['question']}|{r['state']}")
    out = {}
    for (end, lane), x in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1] != "HEADLINE", kv[0][1])):
        out.setdefault(end, {})[lane] = {k: (sorted(v) if isinstance(v, set) else v) for k, v in x.items()}
    return out


def pass2_extras(manifest, mm):
    files = {}
    for name, row in manifest["outputs"].items():
        if name.startswith("strata-") or name == "paths.jsonl":
            p = output_path(row, mm)
            if sha(p) != row["sha256"]:
                return None
            files[name] = read_jsonl(p)
    strata = [r for name in sorted(files) if name.startswith("strata-") for r in files[name]]
    paths = {p["path_id"]: p for p in files["paths.jsonl"]}
    return {"transmitter_sign_strata": ts_strata(strata), "transmitter_sign_steps": ts_steps(paths),
            "transmitter_sign_paths_listed_or_exemplar": sum(1 for p in paths.values() if p.get("transmitter_sign_steps")),
            "signed_through_population_and_region": both_layers(strata)}


def metrics(run="P5R", r3="store/r3e", mm=MM, inp=None, base=None):
    base = base or run2.runs_dir(run, mm)
    reg = load_registry(REGISTRY)
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    items = load(base, os.path.join("judging", "items.jsonl"), True) or []
    ledger, manifest, tc = load(base, "ledger.json"), load(base, "outputs.json"), classes_of(base)
    inp = inp or load_inputs7(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    cls = {r["cl_id"]: r["class"] for r in (tc or {}).get("classes", [])}
    g = Graph7(inp, 2, cls)
    m = {"label": LABEL, "schema": "mechmap/p5r/metrics/v1", "registry": REGISTRY,
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run, mm)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    m["transmitter_classes"] = tc
    m["transmitter_signed_statements_pass2"] = {"statements": len(g.ts_sign),
                                                "by_class": dict(sorted(collections.Counter(g.ts_class.values()).items()))}
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"],
                       "markers_accepted": starts["markers_accepted"], "carried_verdicts": starts["carried_verdicts"]}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("strata", "strata_counts", "listed_candidate_paths", "transmitter_sign",
                                                 "transmitter_signed_statements")}
        m["pass1"]["unsigned_to_signed_paths_exact"] = sum(v.get("paths_exact", 0) for k, v in q["pass1"]["transmitter_sign"].items()
                                                           if k.split("|")[2] == "SIGNED")
        m["queue"] = {k: q[k] for k in ("leftovers", "leftovers_gated", "leftovers_reachable", "gated_usable", "gated_reachable", "queued",
                                        "queued_by_part", "gated_reachable_by_route", "gated_reachable_by_walk_hops",
                                        "queued_by_route_relation", "queued_by_walk_hops", "relation_to_candidate_paths")}
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route, by_part = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
        by_part[queued.get(v.get("stmt_id"), {}).get("part")][v.get("final_state")] += 1
    carried, _cs = carried7(mm)
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "not_judged_by_reason": count([r for r in items if r.get("not_judged")], lambda r: [r["not_judged"]]),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "by_queue_part": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_part.items(), key=lambda kv: str(kv[0]))},
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "carried_from": list(CARRY_RUNS7), "carried": dict(sorted(collections.Counter(str(v) for v in carried.values()).items())),
                    "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    m["spend"] = spend_of(ledger, reg["cap_usd"])
    m["pass2"], m["storage"] = (None, None) if not manifest else report6.pass2_metrics(manifest, mm, g)
    if m["pass2"] is not None:
        m["pass2"].update(pass2_extras(manifest, mm) or {})
    return m


# ---------------------------------------------------------------- the generated block
def block(m):
    L = [x.replace("(box A12)", f"(box {BOX})") for x in report6.block(m)]
    if m.get("queue"):
        qd = m["queue"]
        i = L.index("## Pass 1 and the queue") + 2
        L[i] += (f" The queue starts with P5S's {qd['leftovers']} queued, unjudged statements ({qd['leftovers_gated']} still GATED, "
                 f"{qd['leftovers_reachable']} reachable); queued by part {jd(qd['queued_by_part'])}.")
    j = m["judging"]
    i = next(k for k, x in enumerate(L) if x.startswith(f"## On-demand judging (box {BOX})")) + 2
    L[i] += f" By queue part {jd(j['by_queue_part'])}."
    new = []
    tc = m.get("transmitter_classes")
    if tc:
        new += ["## Transmitter classes", "", f"OLS4 hierarchicalAncestors, cl release {tc['cl_release']['version']}; every CL id that is the "
                "subject of a PROJECTS_TO statement in the store. A class gives a projection's usual sign (GABAergic -1, glutamatergic +1); "
                "BOTH and NEITHER leave it UNKNOWN.", ""]
        new += table(["CL id", "label", "class", "sign", "PROJECTS_TO statements", "usable edges (pass 1)"],
                     [[r["cl_id"], r["label"], r["class"], r["sign"] if r["sign"] is not None else "UNKNOWN", r["projects_to_statements"],
                       r["usable_projects_to_edges_pass1"]] for r in tc["classes"]]) + [""]
    p1 = m.get("pass1")
    if p1:
        new += ["## The TRANSMITTER_SIGN step", "", f"Pass 1: transmitter-signed statements {p1['transmitter_signed_statements']}; counted paths "
                f"with the step in SIGNED strata (paths the step turns from UNSIGNED to SIGNED; exact strata only) "
                f"{p1['unsigned_to_signed_paths_exact']}.", ""]
        new += table(["question", "state", "sign", "lane", "strata", "paths (exact strata)", "strata past bound", "listed"],
                     [k.split("|") + [r.get("strata", 0), r.get("paths_exact", 0), r.get("strata_more_than_bound", 0), r.get("listed", 0)]
                      for k, r in p1["transmitter_sign"].items()]) + [""]
    p2 = m.get("pass2")
    if p2 and "transmitter_sign_strata" in p2:
        ts = m["transmitter_signed_statements_pass2"]
        new += [f"Pass 2: transmitter-signed statements {ts['statements']} {jd(ts['by_class'])}; listed or exemplar paths with the step "
                f"{p2['transmitter_sign_paths_listed_or_exemplar']}.", ""]
        new += table(["question", "state", "sign", "lane", "strata", "paths (exact strata)", "strata past bound", "listed"],
                     [k.split("|") + [r.get("strata", 0), r.get("paths_exact", 0), r.get("strata_more_than_bound", 0), r.get("listed", 0)]
                      for k, r in p2["transmitter_sign_strata"].items()]) + [""]
        new += table(["population", "class", "to (region activity)", "steps on listed or exemplar paths"],
                     [[r["population"], r["class"], r["to"], r["path_steps"]] for r in p2["transmitter_sign_steps"]]) + [""]
        new += ["## SIGNED paths through both a cell population and a region", "",
                "Listed SIGNED paths (at most 25 per stratum) whose nodes include a population variable and a region's activity, by "
                "construct and lane (HEADLINE first).", ""]
        rows = []
        for end, lanes in p2["signed_through_population_and_region"].items():
            for ln, x in lanes.items():
                rows.append([end, ln, x["strata"], x["listed"], x["listed_transmitter_sign"], ", ".join(x["populations"]),
                             ", ".join(x["regions"]), len(x["drugs"]), ", ".join(x["questions_states"])])
        new += table(["construct", "lane", "strata", "listed paths", "with TRANSMITTER_SIGN", "populations", "regions", "starting drugs",
                      "question|state"], rows) + [""]
    k = L.index("## Storage") if "## Storage" in L else len(L)
    return L[:k] + new + L[k:]


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3e", "run": "P5R"}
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


__all__ = ["BEGIN", "END", "TITLE", "block", "both_layers", "input_files", "metrics", "render", "ts_steps", "ts_strata"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
