"""P5r engine v7 self-test on SYNTHETIC graphs (engine/v7/fixtures/cases.json, and engine v5's and v6's fixtures;
HANDOFF-2026-10-08g T1). No network, no store read; the registered rules come from registry/vocab-v3.json and
templates-v3.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/v7/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 runs engine v6's self-test (engine/v6/selftest.py, unchanged, in a subprocess) and requires its PASS. Part 2
covers engine-x-v7: the transmitter class rule and the population reading; a GABAergic population's projection signed
-1 and a glutamatergic one +1; a population with both classes or neither, and a region's projection, left UNKNOWN; the
flag (BRIDGED lane, TRANSMITTER_SIGN in the record's bridges, its own path_id, never merged with a statement-signed
step); the VIA table; engine v7 with no transmitter class equal to engine v6 on every world, byte for byte; the queue's
order (P5S's leftovers first); the carry with P5S; the run's outputs; metrics and the report's generated block.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v7path  # noqa: E402  (first: the import path)
import graph7  # noqa: E402
import search6  # noqa: E402
import search7  # noqa: E402
import transmitter  # noqa: E402
from graph import LABEL, dumps_line  # noqa: E402
from levels2 import Levels2  # noqa: E402

run6 = v7path.run6
run7 = v7path.load("run7", os.path.join(HERE, "run.py"))
report7 = v7path.load("report7", os.path.join(HERE, "report.py"))
st5 = v7path.load("selftest5", os.path.join(v7path.V5, "selftest.py"))
V6 = json.load(open(os.path.join(v7path.V6, "fixtures", "cases.json"), encoding="utf-8"))
V7 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
st5.V5.update({k: v for k, v in V6.items() if not k.startswith("_")})
st5.V5.update({k: v for k, v in V7.items() if not k.startswith("_")})
VOCAB, TEMPL = st5.VOCAB, st5.TEMPL
CLASSES = V7["v7_ts"]["classes"]
FAILED = []
N = [0]

WORLDS = {  # world -> (start drugs, ends): engine v6's worlds and v7's
    "v5_bare": (["chembl:T-H"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v5_region": (["chembl:T-P", "chembl:T-Q"], ["construct:T-K"]),
    "v5_sn": (["chembl:T-S"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v6_ladder": (["chembl:T-D"], ["construct:T-K", "construct:T-K2"]),
    "v6_via": (["chembl:T-V"], ["construct:T-K", "construct:T-K2"]),
    "v7_ts": (["chembl:T-T"], ["construct:T-K", "construct:T-K2", "construct:T-K3", "construct:T-K4"]),
}
GABA, GLU, R1, R2 = ("var:CL:T-GABA|CL:T-GABA|activity", "var:CL:T-GLU|CL:T-GLU|activity",
                     "var:UBERON:T-R1|UBERON:T-R1|activity", "var:UBERON:T-R2|UBERON:T-R2|activity")


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


def searcher7(name, classes=CLASSES, pass_no=2):
    g = graph7.Graph7(st5.world(name), pass_no, classes)
    return search7.Searcher7(g, Levels2(VOCAB, TEMPL), set(WORLDS[name][1])), g


def searcher6(name, pass_no=2):
    g = graph7.Graph6(st5.world(name), pass_no)
    return search6.Searcher6(g, Levels2(VOCAB, TEMPL), set(WORLDS[name][1])), g


def start_of(d):
    return st5.drug_start(d)


def dump(rows):
    """Strata rows and records as text (the ts_paths field engine v7 adds is left out)."""
    return [dumps_line({k: v for k, v in r.items() if k not in ("ts_paths", "key")}) + dumps_line(list(r["key"])) for r in rows]


# ---------------------------------------------------------------- part 1: engine v6's self-test, unchanged
def part1():
    r = subprocess.run([sys.executable, "-B", os.path.join(v7path.V6, "selftest.py")], capture_output=True, text=True)
    out = (r.stdout or "").strip().splitlines()
    ok(r.returncode == 0 and bool(out) and out[-1].startswith("selftest PASS"),
       f"engine v6's self-test passes unchanged: got {out[-1:] if out else r.stderr[-300:]}")


# ---------------------------------------------------------------- part 2: engine-x-v7
def check_classes():
    G, E = transmitter.GABAERGIC_ID, transmitter.GLUTAMATERGIC_ID
    eq([transmitter.classify("CL:X", a) for a in ([G, "CL:0000540"], [E], [G, E], ["CL:0000540"], [])],
       ["GABAERGIC", "GLUTAMATERGIC", "BOTH", "NEITHER", "NEITHER"],
       "class: GABAergic ancestor, glutamatergic ancestor, both, neither, none")
    eq([transmitter.classify(G, []), transmitter.classify(E, ["CL:0000540"])], ["GABAERGIC", "GLUTAMATERGIC"],
       "class: a population that is GABAergic (glutamatergic) neuron itself has that class (I7-1)")
    eq([transmitter.sign_of(c) for c in ("GABAERGIC", "GLUTAMATERGIC", "BOTH", "NEITHER", None)], [-1, 1, None, None, None],
       "sign: GABAergic -1, glutamatergic +1, both and neither UNKNOWN")
    eq([graph7.population_of(n) for n in ("CL:T-A", "var:CL:T-A|CL:T-A|activity", "var:UBERON:T-R|UBERON:T-R|activity",
                                          "var:CL:T-A|UBERON:T-R|activity", "var:CL:T-A|CL:T-A|firing_rate", "uniprot:P14416")],
       ["CL:T-A", "CL:T-A", None, None, None, None],
       "a population subject: a CL id or a bare CL node read as its activity; a region, a placed or other variable is not")
    eq(transmitter.iri("CL:1001474"), "http://purl.obolibrary.org/obo/CL_1001474", "OLS4 IRI of a CL id")


def check_ts_world():
    s, g = searcher7("v7_ts")
    eq(g.ts_sign, {"S-t7-02": "-1", "S-t7-12": "+1"},
       "TS: GABAergic projection -1, glutamatergic +1; both, neither and the region's projection get no sign")
    eq(g.ts_class, {"S-t7-02": "GABAERGIC", "S-t7-12": "GLUTAMATERGIC"}, "TS: the class behind each sign")
    st = start_of("chembl:T-T")
    rows, recs = s.strata(st)
    got = [(r["key"], r["count"], r["ts_paths"]) for r in rows]
    eq(got, [(("construct:T-K", "PARTIAL", "-1", "BRIDGED"), 1, 1), (("construct:T-K", "PARTIAL", "-1", "HEADLINE"), 1, 0),
             (("construct:T-K2", "PARTIAL", "+1", "BRIDGED"), 1, 1), (("construct:T-K3", "PARTIAL", "UNKNOWN", "HEADLINE"), 2, 0),
             (("construct:T-K4", "PARTIAL", "UNKNOWN", "BRIDGED"), 1, 1), (("construct:T-K4", "PARTIAL", "UNKNOWN", "HEADLINE"), 1, 0)],
       "strata: K signed -1 through the GABAergic projection (BRIDGED) and through INHIBITS_FIRING (HEADLINE); K2 +1 "
       "(BRIDGED); K3 UNKNOWN through both-class and no-class populations; K4 UNKNOWN through a region's projection")
    by = {r["key"]: r["listed"] for r in rows}
    ts_rec = by[("construct:T-K", "PARTIAL", "-1", "BRIDGED")][0]
    hl_rec = by[("construct:T-K", "PARTIAL", "-1", "HEADLINE")][0]
    eq((ts_rec["nodes"], [x["sign"] for x in ts_rec["steps"]], [x["stmt_ids"] for x in ts_rec["steps"]]),
       (["chembl:T-T", "uniprot:P14416", GABA, R1, "construct:T-K"], ["-1", "-1", "-1", "+1"],
        [["S-t7-00"], ["S-t7-01"], ["S-t7-02"], ["S-t7-03"]]), "TS path: nodes, step signs (the projection -1), stmt_ids")
    eq((ts_rec["bridged"], ts_rec["bridge_names"], ts_rec["lane"], ts_rec["lane_flags"], ts_rec["transmitter_sign_steps"]),
       (True, ["TRANSMITTER_SIGN"], "BRIDGED", ["BRIDGED"], [2]), "TS path: the flag, the bridge name and the BRIDGED lane")
    b = [x for x in ts_rec["bridges"] if x["bridge"] == "TRANSMITTER_SIGN"]
    eq(b, [{"bridge": "TRANSMITTER_SIGN", "step": 2, "from": GABA, "to": R1, "place": "CL:T-GABA", "population": "CL:T-GABA",
            "transmitter_class": "GABAERGIC", "stmt_ids": ["S-t7-02"]}], "TS path: the bridge entry (step, population, class)")
    eq((ts_rec["steps"][2].get("bridge"), ts_rec["steps"][2].get("transmitter_class"), ts_rec["steps"][2]["transition"] != "BRIDGE"),
       ("TRANSMITTER_SIGN", "GABAERGIC", True), "TS step: flagged, with its class; it keeps its statement transition")
    eq((hl_rec["bridged"], hl_rec["bridge_names"], hl_rec["lane"], hl_rec.get("transmitter_sign_steps", []), [x["stmt_ids"] for x in hl_rec["steps"]][2]),
       (False, [], "HEADLINE", [], ["S-t7-04"]), "the statement-signed path to the same nodes stays HEADLINE, unflagged")
    ok(ts_rec["path_id"] != hl_rec["path_id"] and ts_rec["nodes"] == hl_rec["nodes"],
       "the two paths share nodes and step signs but are never merged: each has its own path_id")
    k2 = by[("construct:T-K2", "PARTIAL", "+1", "BRIDGED")][0]
    eq(([x["sign"] for x in k2["steps"]], k2["bridges"][0]["transmitter_class"], k2["bridges"][0]["population"]),
       (["-1", "-1", "+1", "+1"], "GLUTAMATERGIC", "CL:T-GLU"), "a glutamatergic projection: +1, flagged")
    k3 = by[("construct:T-K3", "PARTIAL", "UNKNOWN", "HEADLINE")]
    eq(sorted((x["nodes"][2], x["steps"][2]["sign"], x["bridge_names"]) for x in k3),
       [("var:CL:T-BOTH|CL:T-BOTH|activity", "UNKNOWN", []), ("var:CL:T-NONE|CL:T-NONE|activity", "UNKNOWN", [])],
       "both classes or neither: the projection stays UNKNOWN and unflagged")
    k4 = by[("construct:T-K4", "PARTIAL", "UNKNOWN", "BRIDGED")][0]
    eq(([x["sign"] for x in k4["steps"]], k4.get("transmitter_sign_steps"), k4["steps"][3]["stmt_ids"], k4["steps"][3].get("bridge")),
       (["-1", "-1", "-1", "UNKNOWN", "+1"], [2], ["S-t7-41"], None),
       "a region's projection stays UNKNOWN and unflagged, after a flagged population projection")
    eq(sorted(recs), sorted(p["path_id"] for r in rows for p in r["listed"]), "records: every listed path")
    v, info = s.via(st)
    eq(sorted((x["end"], x["node"], x["lane"], x["sign_at_node"], x["net_sign"]) for x in v),
       [("construct:T-K", GABA, "BRIDGED", "+1", "-1"), ("construct:T-K", GABA, "HEADLINE", "+1", "-1"),
        ("construct:T-K", R1, "BRIDGED", "-1", "-1"), ("construct:T-K", R1, "HEADLINE", "-1", "-1"),
        ("construct:T-K2", GLU, "BRIDGED", "+1", "+1"), ("construct:T-K2", R2, "BRIDGED", "+1", "+1")],
       "VIA: populations and regions on SIGNED paths by lane, the transmitter-signed ones BRIDGED; none for K3 or K4")
    ok(all(x["exemplar"]["lane"] == x["lane"] for x in v), "VIA: each exemplar's lane is its row's lane")
    eq(info["unverified"], [], "VIA: every row verified by an exemplar")
    s1, _ = searcher7("v7_ts", pass_no=1)
    eq([r["key"] for r in s1.strata(st)[0]], [r["key"] for r in rows], "pass 1 and pass 2 agree on a world with no GATED statement")


def check_off_equals_v6():
    for name, (drugs, _ends) in sorted(WORLDS.items()):
        s7, g7 = searcher7(name, classes={})
        s6, _ = searcher6(name)
        eq(g7.ts_sign, {}, f"{name}: no class, no transmitter sign")
        for d in drugs:
            st = start_of(d)
            r7, rec7 = s7.strata(st)
            r6, rec6 = s6.strata(st)
            eq(dump(r7), dump(r6), f"{name} {d}: engine v7 with no class lists the strata engine v6 lists, byte for byte")
            eq([r["ts_paths"] for r in r7], [0 if r["finished"] else None for r in r7], f"{name} {d}: no TRANSMITTER_SIGN path")
            v7_, i7 = s7.via(st)
            v6_, i6 = s6.via(st)
            eq([dumps_line(x) for x in v7_], [dumps_line(x) for x in v6_], f"{name} {d}: the same VIA table as engine v6")
        if name != "v7_ts":
            s7c, g7c = searcher7(name)
            eq(g7c.ts_sign, {}, f"{name}: no population projection with a class in an engine v6 world")
            for d in drugs:
                eq(dump(s7c.strata(start_of(d))[0]), dump(s6.strata(start_of(d))[0]), f"{name} {d}: with the classes, still engine v6's strata")


def check_queue(tmp):
    walks = {"S-a": 3, "S-b": 2, "S-d": 2, "S-c": 5, "S-e": 1}
    eq(run7.queue_order(["S-c", "S-x", "S-a"], walks, cap=5), ["S-c", "S-x", "S-a", "S-e", "S-b"],
       "queue: P5S's leftovers first in P5S's order (reachable or not), then by walk length, then stmt_id")
    eq(run7.queue_order(["S-c"], walks, cap=300), ["S-c", "S-e", "S-b", "S-d", "S-a"], "queue: no statement twice")
    eq(run7.queue_order([], walks, cap=2), ["S-e", "S-b"], "queue: at most the cap")
    mm = os.path.join(tmp, "mm-queue")
    os.makedirs(os.path.join(mm, "runs", "P5S", "judging"))
    with open(os.path.join(mm, "runs", "P5S", "queue.json"), "w", encoding="utf-8") as f:
        json.dump({"queue": [{"stmt_id": s} for s in ("S-9", "S-1", "S-5", "S-3", "S-2")]}, f)
    with open(os.path.join(mm, "runs", "P5S", "judging", "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(json.dumps({"stmt_id": s, "final_state": "CLEARED"}) + "\n" for s in ("S-9", "S-5")))
    eq(run7.leftovers("P5S", mm), ["S-1", "S-3", "S-2"], "queue: the leftovers are P5S's queued, unjudged statements in P5S's order")


def check_carry(tmp):
    mm = os.path.join(tmp, "mm-carry7")
    for run, rows_ in (("P5Y", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-2", "final_state": "REJECTED"}]),
                       ("P5U", [{"stmt_id": "S-1", "final_state": "INSUFFICIENT"}]),
                       ("P5S", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-5", "final_state": "REJECTED"}])):
        d = os.path.join(mm, "runs", run, "judging")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows_))
    carried, _ = graph7.carried7(mm)
    eq(carried, {"S-1": "CLEARED", "S-2": "REJECTED", "S-5": "REJECTED"}, "carry: engine v6's, then P5S's verdicts deciding over it")
    eq(graph7.CARRY_RUNS7, ("P5Y", "P5Z", "P5V", "P5U", "P5S"), "carry: the five runs")


def check_run_outputs():
    inp = st5.world("v7_ts")
    tr1, wk1, res1 = run7.pass1_outputs(inp, CLASSES, ["S-x", "S-t7-02"], TEMPL)
    q, s = json.loads(tr1["queue.json"]), json.loads(tr1["starts.json"])
    eq((q["schema"], q["registry"], s["schema"], s["carried_verdicts"]["from"], sorted(wk1)),
       ("mechmap/p5r/queue/v1", "engine-x-v7.json", "mechmap/p5r/starts/v1", ["P5Y", "P5Z", "P5V", "P5U", "P5S"],
        ["pass1-paths.jsonl", "pass1-strata.jsonl"]), "run: v7 schemas, the five-run carry, the candidate strata untracked")
    eq([(r["stmt_id"], r["part"]) for r in q["queue"][:2]], [("S-x", "LEFTOVER_P5S"), ("S-t7-02", "LEFTOVER_P5S")],
       "run: the queue starts with the leftovers")
    eq((q["leftovers"], q["pass1"]["transmitter_signed_statements"]), (2, 2), "run: leftovers and transmitter-signed statements counted")
    eq(q["pass1"]["transmitter_sign"], {f"{qs}|{t}|BRIDGED": {"listed": n, "paths_exact": n, "strata": n}
                                        for qs in ("Q1|ACUTE", "Q2|ADAPTED") for t, n in (("SIGNED", 2), ("UNSIGNED", 1))},
       "run: strata with a TRANSMITTER_SIGN path by question, state, sign and lane (Q1 ACUTE and Q2 ADAPTED starts)")
    srows = [json.loads(x) for x in wk1["pass1-strata.jsonl"].splitlines()]
    ok(all("transmitter_sign_paths" in r and "listed_transmitter_sign" in r for r in srows), "run: strata rows carry the TS counts")
    tr2, wk2, res2 = run7.pass2_outputs(inp, "P5R", CLASSES, TEMPL)
    m = json.loads(tr2["outputs.json"])
    shards = sorted({run6.strata_file(st.question, st.state) for st in res2["starts"]})
    eq(sorted(m["outputs"]), sorted(run6.OUTPUTS_PASS2 + tuple(shards)), "run: the manifest lists every pass-2 output")
    eq((m["schema"], m["registry"], wk2), ("mechmap/p5r/outputs/v1", "engine-x-v7.json", {}), "run: manifest schema; nothing over 20 MB")
    ok(all(v["where"].startswith("runs/P5R/") for v in m["outputs"].values()), "run: tracked outputs under runs/P5R/")
    summ = json.loads(tr2["summary.json"])
    eq((summ["schema"], summ["registry"], sorted(summ["constructs"]["construct:T-K"]["lanes"])),
       ("mechmap/p5r/summary/v1", "engine-x-v7.json", ["BRIDGED", "HEADLINE"]), "run: the summary's schema and K's lanes")
    eq(summ["constructs"]["construct:T-K2"]["lanes"]["BRIDGED"]["regions"], ["UBERON:T-R2"], "run: K2's region through the transmitter sign")
    via = [json.loads(x) for x in tr2["via.jsonl"].splitlines()]
    paths = {json.loads(x)["path_id"]: json.loads(x) for x in tr2["paths.jsonl"].splitlines()}
    ok(all(r["label"] == LABEL for r in via) and all(v["exemplar_path_id"] in paths for v in via), "run: VIA rows labelled, exemplars in paths.jsonl")
    ok(any(p.get("transmitter_sign_steps") for p in paths.values()), "run: paths.jsonl carries transmitter-signed paths")
    tr2b, _, _ = run7.pass2_outputs(inp, "P5R", CLASSES, TEMPL)
    eq(tr2b, tr2, "run: pass 2 regenerates byte for byte")


def check_report(tmp):
    """metrics.json and the generated block over the v7 world's outputs, read where the manifest puts them."""
    mm = os.path.join(tmp, "mm-report7")
    base = os.path.join(mm, "runs", "P5R")
    inp = st5.world("v7_ts")
    tr1, wk1, _ = run7.pass1_outputs(inp, CLASSES, ["S-x"], TEMPL)
    saved = run6.MAX_TRACKED_BYTES
    run6.MAX_TRACKED_BYTES = 2000  # push the larger outputs to work/ so the report must follow the manifest
    try:
        tr2, wk2, _ = run7.pass2_outputs(inp, "P5R", CLASSES, TEMPL)
    finally:
        run6.MAX_TRACKED_BYTES = saved
    rows = [{"cl_id": c, "label": c, "class": k, "sign": transmitter.sign_of(k), "projects_to_statements": 1,
             "usable_projects_to_edges_pass1": 1} for c, k in sorted(CLASSES.items())]
    tc = {"cl_release": {"version": "T", "versionIri": None}, "source": "SYNTHETIC", "classes": rows}
    run6.write_all({**tr1, **tr2, "transmitter-classes.json": json.dumps(tc)}, base)
    run6.write_all(wk2, os.path.join(mm, "work", "p5r"))
    ok(bool(wk2), "report test: some output is untracked")
    m = report7.metrics(base=base, inp=inp, mm=mm)
    p2 = m["pass2"]
    eq((m["schema"], m["registry"], m["spend"]["cap_usd"], m["judging"]["carried_from"]),
       ("mechmap/p5r/metrics/v1", "engine-x-v7.json", 2.5, ["P5Y", "P5Z", "P5V", "P5U", "P5S"]), "metrics: schema, registry, the $2.50 cap, the carry")
    eq((m["pass1"]["unsigned_to_signed_paths_exact"], m["transmitter_signed_statements_pass2"]["statements"]), (4, 2),
       "metrics: paths the step turns from UNSIGNED to SIGNED (Q1 and Q2 starts, K and K2), transmitter-signed statements")
    eq(p2["transmitter_sign_strata"], {f"{qs}|{t}|BRIDGED": {"listed": n, "paths_exact": n, "strata": n}
                                       for qs in ("Q1|ACUTE", "Q2|ADAPTED") for t, n in (("SIGNED", 2), ("UNSIGNED", 1))},
       "metrics: pass 2's strata with a TRANSMITTER_SIGN path")
    eq([(r["population"], r["class"], r["to"]) for r in p2["transmitter_sign_steps"]],
       [("CL:T-GABA", "GABAERGIC", R1), ("CL:T-GLU", "GLUTAMATERGIC", R2)], "metrics: TRANSMITTER_SIGN steps by population, class and region")
    both = p2["signed_through_population_and_region"]
    eq({e: {ln: (x["listed"], x["listed_transmitter_sign"], x["populations"], x["regions"]) for ln, x in v.items()} for e, v in both.items()},
       {"construct:T-K": {"HEADLINE": (2, 0, ["CL:T-GABA"], ["UBERON:T-R1"]), "BRIDGED": (2, 2, ["CL:T-GABA"], ["UBERON:T-R1"])},
        "construct:T-K2": {"BRIDGED": (2, 2, ["CL:T-GLU"], ["UBERON:T-R2"])}},
       "metrics: SIGNED paths through both a population and a region, by construct and lane (HEADLINE first)")
    eq(list(both["construct:T-K"]), ["HEADLINE", "BRIDGED"], "metrics: HEADLINE first")
    ok(all(r["on_disk_matches"] for r in m["storage"].values()), "metrics: every output's sha256 matches the manifest")
    text = report7.render(m)
    ok(report7.BEGIN in text and LABEL in text and "## The VIA table" in text and "## Strata" in text and "## Late withdrawal" in text
       and "## Gap register" in text and "## Traced statements" in text and "## Storage" in text and "## Transmitter classes" in text
       and "## The TRANSMITTER_SIGN step" in text and "## SIGNED paths through both a cell population and a region" in text
       and "(box A13)" in text and "(box A12)" not in text, "report: the generated block has every v6 section and v7's")
    ok(text.index("## SIGNED paths through both") < text.index("## Storage"), "report: v7's sections before Storage")
    cur = "# T\n\nprose kept\n\n" + text[text.index(report7.BEGIN):]
    ok(report7.render(m, cur).count("prose kept") == 1, "report: prose outside the markers is kept")


def part2(tmp):
    check_classes()
    check_ts_world()
    check_off_equals_v6()
    check_queue(tmp)
    check_carry(tmp)
    check_run_outputs()
    check_report(tmp)


def main():
    tmp = tempfile.mkdtemp(prefix="mm-v7-selftest-")
    try:
        part1()
        part2(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        for f in FAILED:
            print("FAIL", f)
        print(f"selftest FAIL ({len(FAILED)} of {N[0]} checks)")
        return 1
    print(f"selftest PASS ({N[0]} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
