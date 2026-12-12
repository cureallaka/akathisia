"""P5u engine v5: metrics and the generated block of the report (HANDOFF-2026-10-08e T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v5/report.py           # runs/P5U/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v5/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5U).

Engine v4's metrics and block (engine/v4/report.py, imported unchanged as report4) computed over engine v5's graph,
inputs and carry (P5Y, P5Z, P5V): report4's module names Graph4, load_inputs4, carried4, CARRY_RUNS and input_files are
bound to v5's for the duration of one call and restored after it. On top: the engine-x-v5 readings and flags in the
graph; paths through a cell-population variable and through a region's activity per question, state, class, sign and
lane; the SUFFICIENCY and NECESSITY flags on paths; and for each construct, the populations and regions its SIGNED paths
pass through. The marker genes are those P5V's proxy review accepted (no review in this run). Reads only generated
files and the stores' records through the engine. No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import contextlib
import json
import os
import sys

import v5path  # first: the import path; engine v4's report as report4
from graph import LABEL, MM, dumps_doc, load_registry
from graph5 import CARRY_RUNS5, MARKER_RUN, Graph5, carried5, load_inputs5, p3e_s_files, s_verdict_files5
from levels2 import CLASSES
from search4 import LANES
from starts3 import load_gtopdb
from states3 import SIGN_TABLES

report4, run2 = v5path.report4, v5path.run2
count, qs, load, table, split_rows, table_file = (report4.count, report4.qs, report4.load, report4.table, report4.split_rows,
                                                  report4.table_file)
BEGIN = "<!-- BEGIN GENERATED (engine/v5/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = ("# Mechanism Map P5u: engine v5 (populations and regions read as their activity in every step), one exploratory "
         "run on store r3e (EXPLORATORY)\n")
TABLES = report4.TABLES
BOX = "A11"


def input_files(r3, run, mm=MM):
    return (("store/v3/statements-b.jsonl.gz", "store/v3/entities.jsonl", "store/v2/admission.jsonl", f"{r3}/statements-b.jsonl",
             f"{r3}/entities.jsonl", f"{r3}/gate.jsonl") + s_verdict_files5(r3, mm) + p3e_s_files(r3, mm)
            + ("registry/routes-v4.json", "registry/engine-x-v5.json", "registry/engine-x-v4.json", "registry/engine-x-v3.json",
               "registry/engine-x-v2.json", "registry/engine-x-v1.json", "registry/templates-v3.json", "registry/vocab-v3.json",
               "registry/bridge-v1.json", "runs/P0/engagement/drugs.json", "runs/P5Y/judging/verdicts.jsonl",
               "runs/P5Y/judging/items.jsonl", "runs/P5Z/judging/verdicts.jsonl", "runs/P5V/judging/verdicts.jsonl",
               f"runs/{MARKER_RUN}/marker-ids.json", f"runs/{MARKER_RUN}/proxy-review.json", f"runs/{run}/judging/verdicts.jsonl"))


@contextlib.contextmanager
def v5_names():
    """report4's module names bound to engine v5's for one call (module docstring)."""
    names = {"Graph4": Graph5, "load_inputs4": load_inputs5, "carried4": carried5, "CARRY_RUNS": CARRY_RUNS5,
             "input_files": input_files}
    saved = {k: getattr(report4, k) for k in names}
    for k, v in names.items():
        setattr(report4, k, v)
    try:
        yield
    finally:
        for k, v in saved.items():
            setattr(report4, k, v)


def through(paths):
    return {"paths": len(paths), "through_population": sum(1 for p in paths if p["through_population"]),
            "through_region_activity": sum(1 for p in paths if p["through_region_activity"]),
            "through_both": sum(1 for p in paths if p["through_population"] and p["through_region_activity"]),
            "sn_flagged": sum(1 for p in paths if p["sn_flags"]), "with_reading": sum(1 for p in paths if p["activity_readings"])}


def v5_metrics(g, split):
    allp = [p for k in TABLES for p in split[k]]
    signed = [p for p in allp if p["sign_table"] == "SIGNED"]
    by_construct = {}
    for end in sorted({p["end"] for p in signed if p["populations"] or p["region_activity"]}):
        ps = [p for p in signed if p["end"] == end]
        by_construct[end] = {
            "signed_paths": len(ps), "through_population": sum(1 for p in ps if p["through_population"]),
            "through_region_activity": sum(1 for p in ps if p["through_region_activity"]),
            "populations": count(ps, lambda p: p["populations"]), "regions": count(ps, lambda p: p["region_activity"]),
            "by_question_state_class_lane": count([p for p in ps if p["populations"] or p["region_activity"]],
                                                  lambda p: [f"{qs(p)}|{p['class']}|{p['lane']}"])}
    pop_or_region = [p for p in allp if p["through_population"] or p["through_region_activity"]]
    return {
        "graph": {"activity_read": dict(sorted(g.read_counts.items())), "population_as_place": len(g.place_set),
                  "population_as_place_usable": sum(1 for s in g.place_set if s in g.usable),
                  "sn_flags": dict(sorted(g.sn_counts.items()))},
        "through_population": through(allp),
        "by_table": {f"{c}|{t}|{ln}": through(split[(c, t, ln)]) for c, t, ln in TABLES if split[(c, t, ln)]},
        "by_question_state_table": {k: through(v) for k, v in sorted(_group(allp, lambda p: f"{qs(p)}|{p['class']}|{p['sign_table']}|{p['lane']}").items())
                                    if through(v)["through_population"] or through(v)["through_region_activity"]},
        "populations_on_paths": count(pop_or_region, lambda p: [f"{p['class']}|{p['sign_table']}|{x}" for x in p["populations"]]),
        "regions_on_paths": count(pop_or_region, lambda p: [f"{p['class']}|{p['sign_table']}|{x}" for x in p["region_activity"]]),
        "by_construct_signed": by_construct,
        "readings": {"paths_by_rule": count(allp, lambda p: [f"{p['class']}|{p['sign_table']}|{r}" for r in p["reading_rules"]]),
                     "paths_with_a_step_resting_only_on_readings": sum(1 for p in allp if any(r["step_only_read"] for r in p["activity_readings"])),
                     "statements_read_on_paths": count([r for p in allp for r in p["activity_readings"]], lambda r: [r["rule"]])},
        "sn": {"paths_by_flag": count(allp, lambda p: [f"{qs(p)}|{p['class']}|{p['sign_table']}|{p['lane']}|{f}" for f in p["sn_flags"]]),
               "paths_by_flag_and_end": count(allp, lambda p: [f"{f}|{p['end']}" for f in p["sn_flags"]]),
               "steps_only_flagged": sum(1 for p in allp for s in p["sn_steps"] if s["only"]),
               "statements_on_paths": count([s for p in allp for st in p["sn_steps"] for s in st["stmt_ids"]], lambda s: [g.sn.get(s)])},
    }


def _group(paths, fn):
    out = collections.defaultdict(list)
    for p in paths:
        out[fn(p)].append(p)
    return out


def metrics(run="P5U", r3="store/r3e", mm=MM, inp=None, base=None):
    base = base or run2.runs_dir(run, mm)
    inp = inp or load_inputs5(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    with v5_names():
        m = report4.metrics(run=run, r3=r3, mm=mm, inp=inp, base=base)
    reg = load_registry("engine-x-v5.json")
    m.update({"schema": "mechmap/p5u/metrics/v1", "registry": "engine-x-v5.json", "markers": {"from": MARKER_RUN, "accepted": sorted(inp.markers)},
              "spend": report4.spend_of(load(base, "ledger.json"), reg["cap_usd"])})
    if m.get("pass2"):
        split = {k: load(base, table_file(*k), True) for k in TABLES}
        m["pass2"]["v5"] = v5_metrics(Graph5(inp, 2), split)
    return m


__all__ = ["BEGIN", "CLASSES", "END", "LANES", "SIGN_TABLES", "TITLE", "block", "input_files", "metrics", "render", "v5_metrics"]


# ---------------------------------------------------------------- the generated block
def jd(x):
    return json.dumps(x, sort_keys=True)


def v5_block(m):
    v = m["pass2"]["v5"]
    gr = v["graph"]
    L = ["### Paths through populations and regions", "",
         f"Statement ends read under engine-x-v5 (rule, side, admission): {jd(gr['activity_read'])}; statements whose place rule takes "
         f"the population as the place: {gr['population_as_place']} (usable {gr['population_as_place_usable']}). A reading is not a "
         f"bridge and never changes a lane. Over all tables: {jd(v['through_population'])}; paths with a step resting only on read "
         f"statements: {v['readings']['paths_with_a_step_resting_only_on_readings']}.", ""]
    cols = ["paths", "through_population", "through_region_activity", "through_both", "sn_flagged", "with_reading"]
    L += table(["question", "state", "class", "sign", "lane"] + [c.replace("_", " ") for c in cols],
               [k.split("|") + [r[c] for c in cols] for k, r in v["by_question_state_table"].items()]) + [""]
    L += table(["class", "sign", "population (cell-population variable on a path)", "paths"], split_rows(v["populations_on_paths"], 3)) + [""]
    L += table(["class", "sign", "region (its activity on a path)", "paths"], split_rows(v["regions_on_paths"], 3)) + [""]
    L += table(["class", "sign", "reading", "paths"], split_rows(v["readings"]["paths_by_rule"], 3)) + [""]
    L += ["### Constructs: the populations and regions their SIGNED paths pass through", ""]
    L += table(["construct", "SIGNED paths", "through a population", "through a region's activity", "populations (paths)",
                "regions (paths)", "by question, state, class, lane"],
               [[k, r["signed_paths"], r["through_population"], r["through_region_activity"], jd(r["populations"]), jd(r["regions"]),
                 jd(r["by_question_state_class_lane"])] for k, r in v["by_construct_signed"].items()]) + [""]
    sn = v["sn"]
    L += ["### SUFFICIENCY and NECESSITY", "",
          f"Usable flagged statements (flag, admission): {jd(gr['sn_flags'])}; flagged statements on paths: {jd(sn['statements_on_paths'])}; "
          f"steps resting only on flagged statements: {sn['steps_only_flagged']}. A necessity or sufficiency finding is read as a "
          f"contribution.", ""]
    L += table(["question", "state", "class", "sign", "lane", "flag", "paths"], split_rows(sn["paths_by_flag"], 6)) + [""]
    L += table(["flag", "construct", "paths"], split_rows(sn["paths_by_flag_and_end"], 2)) + [""]
    return L


def block(m):
    L = [ln.replace("(box A9)", f"(box {BOX})") for ln in report4.block(m)]
    mk = m.get("markers") or {}
    L[1:1] = ["", f"Engine v5 reads a bare cell population or region, and a population's activity in a region, as that population's "
              f"or region's activity in every step: a reading of the statement, listed on each path. Marker genes: those the "
              f"{mk.get('from')} proxy review accepted ({', '.join(mk.get('accepted') or []) or 'none'}); no review in this run."]
    if m.get("pass2") and "## Gap register" in L:
        i = L.index("## Gap register")
        L[i:i] = v5_block(m)
    return L


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3e", "run": "P5U"}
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
    print("metrics.json and REPORT.md written;", json.dumps({"judging": m["judging"], "spend": m["spend"]["cost_usd_seat_prices"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

