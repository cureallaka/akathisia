"""P5u engine v5 self-test on SYNTHETIC graphs (engine/v5/fixtures/cases.json and engines v4's, v3's and v2's fixtures;
HANDOFF-2026-10-08e T1). No network, no store read; the registered rules come from registry/vocab-v3.json,
templates-v3.json and engine-x-v4.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/v5/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 re-runs every check of engine v4's self-test (engine/v4/selftest.py, imported unchanged; it re-runs v3's, which
re-run v2's, which hold v1's) with engine v5's graph, search, run and report in v4's place. A check may differ from an
earlier engine's only where engine-x-v5 changes a rule: EXPECTED_V2_DIFFERENCES_V5, EXPECTED_V3_DIFFERENCES_V5 and
EXPECTED_V4_DIFFERENCES name each one and the change, and the set of checks that fail must equal them exactly.
Part 2 (fixtures/cases.json) covers every engine-x-v5 change: a bare population subject of CONTRIBUTES_TO read as its
activity and joining the marker bridge into a construct (the P5v F4 case), with and without a region context; a bare
region read as its activity at either end; a population's activity and firing rate in a region merged into the
population's activity with the region kept as context, the place rule taking the population as the place (I5-1);
FORMS_COMPLEX and EXPRESSED_IN still context; the SUFFICIENCY and NECESSITY flags on paths; the P5Y+P5Z+P5V carry;
the run's counts of paths through populations and regions; and the report.
"""
import collections
import json
import os
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v5path  # noqa: E402  (first: the import path; engine v4's run and report as run4 and report4)
import graph4  # noqa: E402
import graph5  # noqa: E402
import search4  # noqa: E402
import search5  # noqa: E402
import starts3  # noqa: E402
from graph import LABEL, load_registry  # noqa: E402
from levels2 import Levels2  # noqa: E402

run5 = v5path.load("run5", os.path.join(HERE, "run.py"))
report5 = v5path.load("report5", os.path.join(HERE, "report.py"))
st4 = v5path.load("selftest4", os.path.join(v5path.V4, "selftest.py"))
st3, st2 = st4.st3, st4.st2

V5 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VOCAB = load_registry("vocab-v3.json")
TEMPL = load_registry("templates-v3.json")
D2, FOS = "uniprot:P14416", "uniprot:P01100"
FAILED = []
N = [0]

# Checks of the earlier self-tests whose expectation engine-x-v5 changes (check message prefix -> the change).
EXPECTED_V2_DIFFERENCES_V5 = {
    "bare-node reading: PROJECTS_TO at both ends; EXCITES and INHIBITS_FIRING as subject": "engine-x-v5 bare_as_activity "
        "replaces engine v2's list of relations: the reading is graph5's (read_counts), so v2's own counter finds nothing "
        "left to read (check_bare_v2)",
    "any other statement touching a bare node stays UNLEVELLED_NODE": "engine-x-v5 bare_as_activity: a bare node is read "
        "as its activity in every step, so none is UNLEVELLED_NODE (check_bare_v2)",
}
EXPECTED_V3_DIFFERENCES_V5 = {}
EXPECTED_V4_DIFFERENCES = {}


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


# ---------------------------------------------------------------- part 1: engine v4's checks under v5
def shims():
    g4 = types.SimpleNamespace(**{k: getattr(graph4, k) for k in dir(graph4) if not k.startswith("__")})
    g4.Graph4 = graph5.Graph5
    s4 = types.SimpleNamespace(**{k: getattr(search4, k) for k in dir(search4) if not k.startswith("__")})
    s4.Searcher4 = search5.Searcher5
    return g4, s4


def unexpected(failed, expected):
    return [f for f in failed if not any(f.startswith(p) for p in expected)]


def hit(failed, expected):
    return sorted(p for p in expected if any(f.startswith(p) for f in failed))


def part1(tmp):
    g4, s4 = shims()
    saved4 = {k: getattr(st4, k) for k in ("graph4", "search4", "run4", "report4")}
    st4.graph4, st4.search4, st4.run4, st4.report4 = g4, s4, run5, report5
    try:
        g3, s3 = st4.shims()  # v4's own shims, now over v5's classes
        saved3 = {k: getattr(st3, k) for k in ("graph3", "search3", "run3")}
        st3.graph3, st3.search3, st3.run3 = g3, s3, st4.RunV3View()
        for m in (st2, st3, st4):
            del m.FAILED[:]
            m.N[0] = 0
        try:
            st3.part1(tmp)
            v2_failed = list(st2.FAILED)
            st3.part2(tmp)
        finally:
            for k, v in saved3.items():
                setattr(st3, k, v)
        exp2 = dict(st3.EXPECTED_V2_DIFFERENCES, **st4.EXPECTED_V2_DIFFERENCES_V4, **EXPECTED_V2_DIFFERENCES_V5)
        eq(unexpected(v2_failed, exp2), [], "v2's checks under v5: no difference beyond the named expected differences")
        eq(hit(v2_failed, exp2), sorted(exp2), "v2 level: every expected difference occurs (none stale)")
        exp3 = dict(st4.EXPECTED_V3_DIFFERENCES, **EXPECTED_V3_DIFFERENCES_V5)
        v3_failed = [f for f in st3.FAILED if not f.startswith(("v2's ", "every expected difference occurs"))]
        eq(unexpected(v3_failed, exp3), [], f"v3's {st3.N[0]} checks under v5: no difference beyond EXPECTED_V3_DIFFERENCES_V5")
        eq(hit(v3_failed, exp3), sorted(exp3), "v3 level: every expected difference occurs (none stale)")
        n3 = st3.N[0]
        st4.part2(tmp)
        v4_failed = list(st4.FAILED)
        eq(unexpected(v4_failed, EXPECTED_V4_DIFFERENCES), [], f"v4's {st4.N[0]} part-2 checks under v5: no difference beyond EXPECTED_V4_DIFFERENCES")
        eq(hit(v4_failed, EXPECTED_V4_DIFFERENCES), sorted(EXPECTED_V4_DIFFERENCES), "v4 level: every expected difference occurs (none stale)")
        N[0] += n3 + st4.N[0]
    finally:
        for k, v in saved4.items():
            setattr(st4, k, v)


# ---------------------------------------------------------------- part 2: the engine-x-v5 changes
FLAG_RELATION = {"SUFFICIENCY": "SUFFICIENT_FOR", "NECESSITY": "NECESSARY_FOR"}


def world(name, cleared=None, markers=(FOS,), drop=()):
    """engine v2's world() over a v5 case, as an Inputs4 with the accepted markers, each case's SUFFICIENCY or
    NECESSITY flag written where its `flag_at` says."""
    stmts = [c for c in V5[name]["statements"] if c["id"] not in drop]
    case = dict(V5[name], statements=stmts)
    saved, st2.Inputs2 = st2.Inputs2, graph4.Inputs4
    try:
        inp = st2.world({name: case}, name, cleared)
    finally:
        st2.Inputs2 = saved
    for c, rec in zip(stmts, inp.records):
        if c.get("flag"):
            where, key = c["flag_at"].rsplit(".", 1) if "." in c["flag_at"] else ("", c["flag_at"])
            h = rec.setdefault(where, {}) if where else rec
            h[key] = FLAG_RELATION[c["flag"]] if key == "readout_relation" else [c["flag"]]
    return graph4.with_markers(inp, markers)


def searcher(inp, ends, pass_no=2, cls=None, graph_cls=None, **kw):
    g = (graph_cls or graph5.Graph5)(inp, pass_no)
    return (cls or search5.Searcher5)(g, Levels2(VOCAB, TEMPL), set(ends), **kw), g


def drug_start(d, question="Q1", state="ACUTE"):
    return starts3.Start3(question, state, d, 0, binds={D2: "-1"})


def summary(p):
    return (p["end"], p["nodes"], [s["stmt_ids"] for s in p["steps"]], p["levels"], p["lane"])


def rows(text):
    return [json.loads(line) for line in text.splitlines()]


def all_paths(tracked):
    return [p for f in run5.TABLE_FILES.values() for p in rows(tracked[f])]


def check_bare():
    ends = ("construct:T-K", "construct:T-K2", "construct:T-K3")
    s, g = searcher(world("v5_bare"), ends)
    paths, _ = s.paths(drug_start("chembl:T-H"))
    fos, imsn, gp = "var:uniprot:P01100|CL:T-IMSN|expression", "var:CL:T-IMSN|CL:T-IMSN|activity", "var:UBERON:T-GP|UBERON:T-GP|activity"
    eq(sorted(summary(p) for p in paths),
       [("construct:T-K", ["chembl:T-H", fos, imsn, "construct:T-K"], [["S-b5-01"], [], ["S-b5-02"]], ["L0", "L3", "L3", "L6"], "BRIDGED"),
        ("construct:T-K2", ["chembl:T-H", fos, imsn, "construct:T-K2"], [["S-b5-01"], [], ["S-b5-03"]], ["L0", "L3", "L3", "L6"], "BRIDGED"),
        ("construct:T-K3", ["chembl:T-H", D2, gp, "construct:T-K3"], [["S-b5-00"], ["S-b5-04"], ["S-b5-05"]], ["L0", "L1", "L4", "L6"], "HEADLINE")],
       "BARE_AS_ACTIVITY (F4): c-Fos raised in a population bridges to its activity, and the bare population's "
       "CONTRIBUTES_TO, read as that activity, carries the path into the construct, with a region context (T-K) or none "
       "(T-K2); a bare region is read as its activity as object and as subject (T-K3)")
    k = next(p for p in paths if p["end"] == "construct:T-K")
    eq((k["bridge_names"], k["activity_readings"], k["reading_rules"], k["populations"], k["region_activity"],
        k["through_population"], k["through_region_activity"], k["steps"][2]["context_places"]),
       (["ACTIVITY_MARKER"], [{"step": 2, "stmt_id": "S-b5-02", "side": "subject", "from": "CL:T-IMSN", "rule": "BARE_AS_ACTIVITY",
                               "step_only_read": True}], ["BARE_AS_ACTIVITY"], ["CL:T-IMSN"], [], True, False, ["UBERON:T-NAC"]),
       "the F4 path: the marker bridge, then the reading listed (not a bridge), through the population, the region kept "
       "as the step's context place")
    k3 = next(p for p in paths if p["end"] == "construct:T-K3")
    eq((k3["lane"], k3["bridges"], k3["region_activity"], k3["through_population"], [r["side"] for r in k3["activity_readings"]]),
       ("HEADLINE", [], ["UBERON:T-GP"], False, ["object", "subject"]),
       "a region's activity: a reading is no bridge (HEADLINE lane); counted as a path through a region's activity")
    eq((sorted(g.activity_read["S-b5-06"]), "S-b5-06" in g.place_set, g.place_set.get("S-b5-02"), g.place_set.get("S-b5-03"),
        "S-b5-04" in g.place_set),
       (["object", "subject"], False, {"population": "CL:T-IMSN", "region": "UBERON:T-NAC"},
        {"population": "CL:T-IMSN", "region": None}, False),
       "readings: both ends of a bare EXCITES (v2 read only its subject); no population-as-place for a place-change "
       "relation or a region's activity")
    eq(dict(g.read_counts), {"BARE_AS_ACTIVITY|object|TRAVERSE": 2, "BARE_AS_ACTIVITY|subject|CLEARED": 2,
                             "BARE_AS_ACTIVITY|subject|TRAVERSE": 2}, "read counts by rule, side and admission")
    ok(world("v5_bare").records[2]["subject"]["id"] == "CL:T-IMSN" and world("v5_bare").records[2]["context"]["cell_population"] is None,
       "the input record keeps its bare end and its context")
    s4, g4 = searcher(world("v5_bare"), ends, cls=search4.Searcher4, graph_cls=graph4.Graph4)
    eq((s4.paths(drug_start("chembl:T-H"))[0], g4.excluded["UNLEVELLED_NODE"]), ([], 5),
       "engine v4 on the same graph: the bare population and region statements are UNLEVELLED_NODE and no path forms")
    s45, _ = searcher(world("v5_bare"), ends, cls=search4.Searcher4)
    eq(sorted(p["end"] for p in s45.paths(drug_start("chembl:T-H"))[0]), ["construct:T-K2", "construct:T-K3"],
       "v1's place rule alone refuses the population placed in a region context (T-K): I5-1 is what admits it")
    eq([graph5.read_end(x) for x in ("CL:T-X", "UBERON:T-Y", "pop:T-Z", "var:CL:T-X|UBERON:T-Y|activity", "var:CL:T-X|UBERON:T-Y|firing_rate",
                                     "var:CL:T-X|UBERON:T-Y|level", "var:CL:T-X|CL:T-X|firing_rate", "var:uniprot:T-P|UBERON:T-Y|activity")],
       [("var:CL:T-X|CL:T-X|activity", "BARE_AS_ACTIVITY", None), ("var:UBERON:T-Y|UBERON:T-Y|activity", "BARE_AS_ACTIVITY", None),
        ("pop:T-Z", None, None), ("var:CL:T-X|CL:T-X|activity", "POPULATION_IN_REGION", "UBERON:T-Y"),
        ("var:CL:T-X|CL:T-X|activity", "POPULATION_IN_REGION", "UBERON:T-Y"), ("var:CL:T-X|UBERON:T-Y|level", None, None),
        ("var:CL:T-X|CL:T-X|firing_rate", None, None), ("var:uniprot:T-P|UBERON:T-Y|activity", None, None)],
       "read_end: bare CL:/UBERON: ends and a population's activity or firing rate in a region only (a population's own "
       "firing rate stays v4's ACTIVITY_MEASURES)")


def check_bare_v2():
    """The positive side of EXPECTED_V2_DIFFERENCES_V5 on engine v2's own bare-node world."""
    g = graph5.Graph5(graph4.with_markers(st2.world(st2.V2, "v2_bare"), ()), 2)
    eq((dict(g.read_counts), g.excluded["UNLEVELLED_NODE"], len(g.usable), dict(g.bare_read)),
       ({"BARE_AS_ACTIVITY|object|CLEARED": 3, "BARE_AS_ACTIVITY|subject|CLEARED": 4}, 0, 7, {}),
       "engine v2's bare-node world under v5: every bare end read (PROJECTS_TO at both ends, EXCITES, INHIBITS_FIRING and "
       "INHIBITS as subject, INCREASES_AMOUNT and EXCITES as object), none UNLEVELLED_NODE; v2's counter finds nothing left")
    eq(sorted(g.place_set), [], "no population as place in that world (regions only, or place-change relations)")


def check_region():
    s, g = searcher(world("v5_region"), ("construct:T-K",))
    msn = "var:CL:T-MSN|CL:T-MSN|activity"
    p, _ = s.paths(drug_start("chembl:T-P"))
    eq([summary(x) for x in p], [("construct:T-K", ["chembl:T-P", D2, msn, "construct:T-K"], [["S-r5-00"], ["S-r5-01"], ["S-r5-02"]],
                                  ["L0", "L1", "L3", "L6"], "HEADLINE")],
       "POPULATION_IN_REGION: a population's firing rate in a region is the population's activity node (L3)")
    eq((p[0]["activity_readings"][0]["from"], p[0]["activity_readings"][0]["rule"], g.place_set["S-r5-01"], p[0]["populations"]),
       ("var:CL:T-MSN|UBERON:T-STR|firing_rate", "POPULATION_IN_REGION", {"population": "CL:T-MSN", "region": "UBERON:T-STR"}, ["CL:T-MSN"]),
       "the region is kept with the reading and as the place set's region")
    q, _ = s.paths(drug_start("chembl:T-Q"))
    eq([summary(x) for x in q],
       [("construct:T-K", ["chembl:T-Q", "var:uniprot:T-R|UBERON:T-STR|density", "uniprot:T-R", msn, "construct:T-K"],
         [["S-r5-03"], [], ["S-r5-04"], ["S-r5-02"]], ["L0", "L4", "L2", "L3", "L6"], "BRIDGED")],
       "I5-1: after an AMOUNT_TO_ENTITY landing in the striatum, the population's activity in the striatum is entered "
       "without a change of place; the same population's activity in another region (S-r5-05) is refused")
    eq((q[0]["steps"][2]["context_places"], q[0]["bridge_names"]), (["UBERON:T-STR"], ["AMOUNT_TO_ENTITY"]),
       "the step keeps the region as its context place")
    s4, _ = searcher(world("v5_region"), ("construct:T-K",), cls=search4.Searcher4)
    eq(s4.paths(drug_start("chembl:T-Q"))[0], [], "v1's place rule alone refuses that step (a change of place)")
    sv4, _ = searcher(world("v5_region"), ("construct:T-K",), cls=search4.Searcher4, graph_cls=graph4.Graph4)
    eq((sv4.paths(drug_start("chembl:T-P"))[0], sv4.paths(drug_start("chembl:T-Q"))[0]), ([], []),
       "engine v4: the population's activity in a region is a separate region-level node, joined to nothing")
    eq((sorted(g.context), "S-r5-06" in g.activity_read, "S-r5-08" in g.activity_read, g.context["S-r5-06"]["object"],
        g.context["S-r5-08"]["object"], sorted(r["stmt_id"] for r in q[0]["association_context"])),
       (["S-r5-06", "S-r5-07", "S-r5-08"], False, False, "CL:T-MSN", "UBERON:T-STR", ["S-r5-06", "S-r5-08"]),
       "FORMS_COMPLEX and EXPRESSED_IN stay context, their bare places never read; a path lists those joining two of its "
       "nodes (T-R in the population and in the region), not the complex with T-S (off the path)")
    eq(search5.place_after5("UBERON:T-STR", g.out["uniprot:T-R"][1], g.place_set), False,
       "place_after5: a population placed in another region is a change of place")
    rec = {"stmt_id": "S-x", "relation": "INHIBITS", "subject": {"id": "uniprot:T-R"}, "object": {"id": "var:CL:T-MSN|UBERON:T-STR|activity"}}
    eq([graph5.read_activity(dict(rec, context=c))[2] for c in ({"cell_population": "CL:T-MSN", "region": None},
                                                                  {"cell_population": "CL:T-OTHER", "region": "UBERON:T-STR"},
                                                                  {"cell_population": None, "region": "UBERON:T-CTX"})]
       + [graph5.read_activity(dict(rec, relation="PROJECTS_TO", context={}))[2]],
       [{"population": "CL:T-MSN", "region": "UBERON:T-STR"}, None, {"population": "CL:T-MSN", "region": "UBERON:T-CTX"}, None],
       "I5-1: the population is the step's place when the context names no population or the same one, never another; "
       "the context region, else the variable's, is the region; never for a place-change relation")


def check_sn():
    ends = ("construct:T-K", "construct:T-K2", "construct:T-K3")
    s, g = searcher(world("v5_sn"), ends)
    paths, _ = s.paths(drug_start("chembl:T-S"))
    got = sorted((p["end"], p["sn_flags"], p["sn_steps"], p["reading_rules"]) for p in paths)
    eq(got, [("construct:T-K", ["SUFFICIENCY"], [{"step": 2, "flag": "SUFFICIENCY", "stmt_ids": ["S-s5-02"], "only": False}], []),
             ("construct:T-K2", ["NECESSITY"], [{"step": 2, "flag": "NECESSITY", "stmt_ids": ["S-s5-04"], "only": True}], ["BARE_AS_ACTIVITY"]),
             ("construct:T-K3", ["SUFFICIENCY"], [{"step": 2, "flag": "SUFFICIENCY", "stmt_ids": ["S-s5-05"], "only": True}], [])],
       "SUFFICIENCY and NECESSITY flags carried onto paths (written under derivation.flags, labels.flags or as the "
       "readout relation); a flagged statement beside an unflagged one on one step is not `only`")
    eq((g.sn, dict(g.sn_counts)), ({"S-s5-02": "SUFFICIENCY", "S-s5-04": "NECESSITY", "S-s5-05": "SUFFICIENCY"},
                                   {"NECESSITY|CLEARED": 1, "SUFFICIENCY|CLEARED": 2}), "flags per usable statement")
    eq([graph5.sn_flag(r) for r in ({"flags": ["SUFFICIENCY"]}, {"flags": "NECESSITY"}, {"labels": {"flags": ["MULTI_READOUT"]}},
                                    {"derivation": {"readout_relation": "NECESSARY_FOR"}}, {"derivation": {"flags": ["NECESSITY", "SUFFICIENCY"]}}, {})],
       ["SUFFICIENCY", "NECESSITY", None, "NECESSITY", "NECESSITY+SUFFICIENCY", None], "sn_flag: wherever the store records it")


def check_run_and_carry(tmp):
    tracked, res = run5.pass2_outputs(world("v5_bare"), TEMPL)
    paths = all_paths(tracked)
    tc = run5.through_counts(paths)
    eq(sorted((k, v["paths"], v["through_population"], v["through_region_activity"], v["with_reading"]) for k, v in tc.items()
              if k.startswith("Q1|ACUTE")),
       sorted((f"Q1|ACUTE|{p['class']}|{p['sign_table']}|{p['lane']}", n, a, b, c) for (p, n, a, b, c) in _expected_through(paths)),
       "run: paths through populations and regions per question, state, class, sign and lane")
    ok(any(p["through_population"] and p["end"] == "construct:T-K" for p in paths), "run: the F4 path is in the pass-2 tables")
    tr1, _, res1 = run5.pass1_outputs(world("v5_bare"), TEMPL)
    q = json.loads(tr1["queue.json"])
    st = json.loads(tr1["starts.json"])
    eq((q["schema"], q["registry"], st["schema"], st["carried_verdicts"]["from"], st["markers_from"]),
       ("mechmap/p5u/queue/v1", "engine-x-v5.json", "mechmap/p5u/starts/v1", ["P5Y", "P5Z", "P5V"], "P5V"), "run: v5 schemas and the carry")
    ok("activity_read" in q["pass1"]["graph"] and "candidate_through" in q["pass1"], "run: the queue's pass-1 block has the v5 counts")
    mm = os.path.join(tmp, "mm-carry5")
    for run, rows_ in (("P5Y", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-2", "final_state": "REJECTED"}]),
                       ("P5Z", [{"stmt_id": "S-2", "final_state": "CLEARED"}]),
                       ("P5V", [{"stmt_id": "S-1", "final_state": "REJECTED"}, {"stmt_id": "S-3", "final_state": "CLEARED", "s": {"verdict": "SUPPORTED"}}])):
        d = os.path.join(mm, "runs", run, "judging")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows_))
    carried, s_ans = graph5.carried5(mm)
    eq((carried, sorted(s_ans)), ({"S-1": "REJECTED", "S-2": "CLEARED", "S-3": "CLEARED"}, ["S-3"]),
       "carry: P5Y's, then P5Z's, then P5V's verdicts, each deciding over the earlier")


def _expected_through(paths):
    c = collections.defaultdict(lambda: [0, 0, 0, 0])
    first = {}
    for p in paths:
        if (p["question"], p["state"]) != ("Q1", "ACUTE"):
            continue
        k = (p["class"], p["sign_table"], p["lane"])
        first.setdefault(k, p)
        c[k][0] += 1
        c[k][1] += int(bool(p["populations"]))
        c[k][2] += int(bool(p["region_activity"]))
        c[k][3] += int(bool(p["activity_readings"]))
    return [(first[k], *v) for k, v in c.items()]


def check_report(tmp):
    base = os.path.join(tmp, "runs-report")
    inp = world("v5_bare")
    tracked1, _, _ = run5.pass1_outputs(inp, TEMPL)
    tracked2, _ = run5.pass2_outputs(inp, TEMPL)
    run5.write_all({**tracked1, **tracked2}, base)
    m = report5.metrics(base=base, inp=inp, mm=os.path.join(tmp, "mm-report"))
    v5 = m["pass2"]["v5"]
    paths = all_paths(tracked2)
    signed = [p for p in paths if p["sign_table"] == "SIGNED"]
    eq((v5["through_population"]["paths"], v5["through_population"]["through_population"], v5["through_population"]["through_region_activity"]),
       (len(paths), sum(1 for p in paths if p["through_population"]), sum(1 for p in paths if p["through_region_activity"])),
       "metrics: paths, and paths through a population and through a region's activity")
    eq(sorted(v5["by_construct_signed"]),
       sorted({p["end"] for p in signed if p["populations"] or p["region_activity"]}), "metrics: constructs whose SIGNED paths pass a population or region")
    for end, row in v5["by_construct_signed"].items():
        eq(row["populations"], dict(sorted(collections.Counter(x for p in signed if p["end"] == end for x in p["populations"]).items())),
           f"metrics: populations on {end}'s SIGNED paths")
    text = report5.render(m)
    ok(report5.BEGIN in text and LABEL in text and "### Paths through populations and regions" in text
       and "### SUFFICIENCY and NECESSITY" in text, "report: the generated block has the v5 sections")


def part2(tmp):
    check_bare()
    check_bare_v2()
    check_region()
    check_sn()
    check_run_and_carry(tmp)
    check_report(tmp)


def main():
    tmp = tempfile.mkdtemp(prefix="p5u-selftest-")
    try:
        for name, fn in (("part 1", part1), ("part 2", part2)):
            try:
                fn(tmp)
            except Exception as e:  # a crash is a failed check, reported with the others
                import traceback
                FAILED.append(f"{name} crashed: {e!r}\n{traceback.format_exc()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        print(f"selftest FAIL ({len(FAILED)} of {N[0]} checks)")
        for f in FAILED:
            print("  -", f)
        return 1
    print(f"selftest PASS ({N[0]} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
