"""P5v engine v4 self-test on SYNTHETIC graphs (engine/v4/fixtures/cases.json and engine v3's and v2's fixtures;
HANDOFF-2026-10-08c T1). No network, no store read; the registered rules come from registry/vocab-v3.json,
templates-v3.json and engine-x-v4.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/v4/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 re-runs every check of engine v3's self-test (engine/v3/selftest.py, imported unchanged; it re-runs v2's, which
hold v1's) with engine v4's graph, inputs and search, and v4's run seen through v3's file names (RunV3View: each
class's SIGNED and UNSIGNED tables with their lanes merged in v3's order, convergence and ambiguity over all lanes, the
queue document with v3's keys), the only adapter. A check may differ from v2's or v3's only where engine-x-v4 changes a
rule: EXPECTED_V2_DIFFERENCES_V4 and EXPECTED_V3_DIFFERENCES name each one and the change, and the set of checks that
fail must equal them exactly. Each change is then checked positively in part 2.
Part 2 (fixtures/cases.json) covers every engine-x-v4 change: ACTIVITY_MEASURES (flagged only where a junction needs
it), ACTIVITY_MARKER (an accepted gene bridged, a rejected gene never), AMOUNT_TO_ENTITY (bound to its place or GENERIC
for the next statement, no family step after it, never the reverse, reaching past L4 from a lasting adaptation), the
lanes (MULTI_READOUT tabled apart, counted once per parent), the reachability queue against an enumerated queue and
its order, the P5Y+P5Z carry, the proxy review's items and entry rule, and the report.
"""
import json
import os
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v4path  # noqa: E402  (first: the import path; engine v3's run and report as run3 and report3)
import graph3  # noqa: E402
import graph4  # noqa: E402
import search4  # noqa: E402
import starts3  # noqa: E402
from graph import LABEL, load_registry  # noqa: E402
from levels2 import Levels2  # noqa: E402
from search import path_sort_key  # noqa: E402

run4 = v4path.load("run4", os.path.join(HERE, "run.py"))
report4 = v4path.load("report4", os.path.join(HERE, "report.py"))
st3 = v4path.load("selftest3", os.path.join(v4path.V3, "selftest.py"))
st2 = st3.st2
PANEL = os.path.normpath(os.path.join(HERE, "..", "..", "tools", "panel"))

V4 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VOCAB = load_registry("vocab-v3.json")
TEMPL = load_registry("templates-v3.json")
D2, FOS, EGR1 = "uniprot:P14416", "uniprot:P01100", "uniprot:P18146"
FAILED = []
N = [0]

# v2 checks whose expectation engine-x-v4 changes, beyond engine v3's own (check message prefix -> the change)
EXPECTED_V2_DIFFERENCES_V4 = {
    "queue: GATED statements on candidate paths, by path count then stmt_id": "engine-x-v4 queue: ordered by the shortest "
        "start-to-end walk through each statement, then stmt_id, never by the number of candidate paths (check_queue)",
    "queue: at most the cap": "engine-x-v4 queue: the cap keeps the shortest walks, not the statements on most paths (check_queue)",
}
# v3 checks whose expectation engine-x-v4 changes (check message prefix -> the change)
EXPECTED_V3_DIFFERENCES = {}


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


# ---------------------------------------------------------------- part 1: engine v3's checks under v4
def v3_name(c, t):
    return f"paths-{c.lower()}-{t.lower()}.jsonl"


class RunV3View:
    """Engine v4's run seen through v3's file names (module docstring)."""

    QUEUE_CAP = run4.QUEUE_CAP
    TABLE_FILES = {(c, t): v3_name(c, t) for c in ("FULL", "PARTIAL", "SHORTCUT") for t in ("SIGNED", "UNSIGNED")}
    write_all, compare = staticmethod(run4.write_all), staticmethod(run4.compare)
    jsonl_text, dumps_doc = staticmethod(run4.jsonl_text), staticmethod(run4.dumps_doc)
    convergence_doc, ambiguity_doc = staticmethod(run4.convergence_doc), staticmethod(run4.ambiguity_doc)

    def queue_doc(self, res):
        saved, run4.QUEUE_CAP = run4.QUEUE_CAP, self.QUEUE_CAP
        try:
            q = run4.queue_doc(res)
        finally:
            run4.QUEUE_CAP = saved
        return self.v3_queue(q, res)

    @staticmethod
    def v3_queue(q, res):
        """v4's queue document with v3's keys added (v3's report reads them)."""
        g = res["graph"]
        on = {s for r in res["runs"] for p in r["paths"] for s in p["stmt_ids"] if g.admission.get(s) == "GATED"}
        q = dict(q)
        q["gated_on_candidate_paths"] = len(on)
        q["gated_on_candidate_paths_by_route"] = dict(sorted(__import__("collections").Counter(
            run4.route_name(g.usable[s]) for s in on).items()))
        q["pass1"] = dict(q["pass1"], candidate_paths_by_table=q["pass1"]["candidate_paths_by_sign_table"])
        return q

    def pass1_outputs(self, inp, templates=None, path_cap=None):
        kw = {} if path_cap is None else {"path_cap": path_cap}
        saved, run4.QUEUE_CAP = run4.QUEUE_CAP, self.QUEUE_CAP
        try:
            tracked, work, res = run4.pass1_outputs(inp, templates, **kw)
        finally:
            run4.QUEUE_CAP = saved
        tracked = dict(tracked, **{"queue.json": run4.dumps_doc(self.v3_queue(json.loads(tracked["queue.json"]), res))})
        return tracked, work, res

    def pass2_outputs(self, inp, templates=None, path_cap=None, quarantine=None):
        kw = {} if path_cap is None else {"path_cap": path_cap}
        tracked, res = run4.pass2_outputs(inp, templates, quarantine=quarantine, **kw)
        paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
        out = {k: v for k, v in tracked.items() if not k.startswith("paths-")}
        tables = {}
        for (c, t), name in self.TABLE_FILES.items():
            rows = [p for p in paths if (p["class"], p["sign_table"]) == (c, t)]
            out[name] = run4.jsonl_text(rows)
            tables[f"{c}|{t}"] = rows
        for name, fn in (("convergence.json", run4.convergence_doc), ("ambiguity.json", run4.ambiguity_doc)):
            out[name] = run4.dumps_doc(fn(tables))
        return out, res


def shims():
    g3 = types.SimpleNamespace(**{k: getattr(graph3, k) for k in dir(graph3) if not k.startswith("__")})
    g3.Graph3, g3.Inputs3 = graph4.Graph4, graph4.Inputs4
    g3.with_carried = graph4.with_carried4
    s3 = types.SimpleNamespace(**{k: getattr(st3.search3, k) for k in dir(st3.search3) if not k.startswith("__")})
    s3.Searcher3 = search4.Searcher4
    return g3, s3


def part1(tmp):
    g3, s3 = shims()
    saved = {k: getattr(st3, k) for k in ("graph3", "search3", "run3")}
    st3.graph3, st3.search3, st3.run3 = g3, s3, RunV3View()
    del st2.FAILED[:]
    del st3.FAILED[:]
    st2.N[0] = st3.N[0] = 0
    try:
        st3.part1(tmp)
        v2_failed = list(st2.FAILED)
        st3.part2(tmp)
    finally:
        for k, v in saved.items():
            setattr(st3, k, v)
    expected2 = dict(st3.EXPECTED_V2_DIFFERENCES, **EXPECTED_V2_DIFFERENCES_V4)
    hit2 = {p for p in expected2 if any(f.startswith(p) for f in v2_failed)}
    eq([f for f in v2_failed if not any(f.startswith(p) for p in expected2)], [],
       "v2's checks under v4: no difference beyond v3's EXPECTED_V2_DIFFERENCES and EXPECTED_V2_DIFFERENCES_V4")
    eq(sorted(hit2), sorted(expected2), "v2 level: every expected difference occurs (none stale)")
    v3_failed = [f for f in st3.FAILED if not f.startswith(("v2's ", "every expected difference occurs"))]
    hit3 = {p for p in EXPECTED_V3_DIFFERENCES if any(f.startswith(p) for f in v3_failed)}
    eq([f for f in v3_failed if not any(f.startswith(p) for p in EXPECTED_V3_DIFFERENCES)], [],
       f"v3's {st3.N[0]} checks under v4: no difference beyond EXPECTED_V3_DIFFERENCES")
    eq(sorted(hit3), sorted(EXPECTED_V3_DIFFERENCES), "v3 level: every expected difference occurs (none stale)")
    N[0] += st3.N[0]


# ---------------------------------------------------------------- part 2: the engine-x-v4 changes
def world(name, cleared=None, markers=(), drop=()):
    case = dict(V4[name], statements=[c for c in V4[name]["statements"] if c["id"] not in drop])
    saved, st2.Inputs2 = st2.Inputs2, graph4.Inputs4
    try:
        inp = st2.world({name: case}, name, cleared)
    finally:
        st2.Inputs2 = saved
    return graph4.with_markers(inp, markers)


def searcher(inp, ends, pass_no=2, **kw):
    g = graph4.Graph4(inp, pass_no)
    return search4.Searcher4(g, Levels2(VOCAB, TEMPL), ends, **kw), g


def rows(text):
    return [json.loads(line) for line in text.splitlines()]


def all_paths(tracked):
    return [p for f in run4.TABLE_FILES.values() for p in rows(tracked[f])]


def drug_start(d, question="Q1", state="ACUTE", binds=None):
    return starts3.Start3(question, state, d, 0, binds={D2: "-1"} if binds is None else binds)


def check_measures():
    eq([graph4.measure_read(x) for x in ("var:UBERON:T-X|UBERON:T-X|firing_rate", "var:CL:T-X|CL:T-X|firing_rate",
                                         "var:pop:T-X|pop:T-X|firing_rate", "var:uniprot:T-Y|CL:T-X|firing_rate",
                                         "var:CL:T-X|CL:T-X|level", "var:CL:T-X|CL:T-X|activity")],
       ["var:UBERON:T-X|UBERON:T-X|activity", "var:CL:T-X|CL:T-X|activity", "var:pop:T-X|pop:T-X|firing_rate",
        "var:uniprot:T-Y|CL:T-X|firing_rate", "var:CL:T-X|CL:T-X|level", "var:CL:T-X|CL:T-X|activity"],
       "ACTIVITY_MEASURES: only a CL:/UBERON: place's own firing rate is read as its activity")
    s, g = searcher(world("v4_measures", drop=("S-am-05",)), {"construct:T-K"})
    paths, _ = s.paths(drug_start("chembl:T-A"))
    eq([(p["nodes"], [b["bridge"] for b in p["bridges"]], p["lane"]) for p in paths],
       [(["chembl:T-A", D2, "var:CL:T-MSN|CL:T-MSN|activity", "var:UBERON:T-GP|UBERON:T-GP|activity", "construct:T-K"],
         ["ACTIVITY_MEASURES"], "BRIDGED")],
       "ACTIVITY_MEASURES: the firing rate entered and the bare population's exit join at one node, flagged at that junction")
    eq((g.measures_read, paths[0]["bridges"][0]["read_from"]), ({"S-am-02": {"object": "var:CL:T-MSN|CL:T-MSN|firing_rate"}},
                                                                ["var:CL:T-MSN|CL:T-MSN|firing_rate"]),
       "ACTIVITY_MEASURES: the original end is kept; the store record is not changed")
    ok(world("v4_measures").records[1]["object"]["id"].endswith("|firing_rate"), "the input record keeps its firing_rate end")
    s, g = searcher(world("v4_measures"), {"construct:T-K"})
    paths, _ = s.paths(drug_start("chembl:T-A"))
    eq([(p["steps"][1]["stmt_ids"], p["bridges"], p["lane"]) for p in paths], [(["S-am-02", "S-am-05"], [], "HEADLINE")],
       "ACTIVITY_MEASURES: with a parallel statement into the activity node itself, the junction needs no merge: not flagged")


def check_marker():
    ends = {"construct:T-K", "construct:T-K2"}
    s, g = searcher(world("v4_marker", markers=[FOS]), ends)
    paths, _ = s.paths(drug_start("chembl:T-B"))
    eq([(p["end"], p["nodes"][2:4], [b["bridge"] for b in p["bridges"]], p["levels"], p["lane"]) for p in paths],
       [("construct:T-K", ["var:uniprot:P01100|UBERON:T-STR|expression", "var:UBERON:T-STR|UBERON:T-STR|activity"], ["ACTIVITY_MARKER"],
         ["L0", "L1", "L4", "L4", "L4", "L6"], "BRIDGED")],
       "ACTIVITY_MARKER: c-Fos expression in the striatum steps to the striatum's activity (a REPEAT at L4), and on to the "
       "circuit; EGR1 (not accepted) is bridged neither to activity nor to its protein")
    st = paths[0]["steps"][2]
    eq((st["kind"], st["transition"], st["bridge"], st["stmt_ids"], st["sign"], st["hop"], paths[0]["hops"]),
       ("BRIDGE_ACTIVITY_MARKER", "BRIDGE", "ACTIVITY_MARKER", [], "+1", 0, 4), "a bridge step: flagged, no statement, sign +1, no hop")
    eq(dict(g.bridge_counts), {"ACTIVITY_MARKER": {"steps": 1, "to_node_with_exit": 1}, "AMOUNT_TO_ENTITY": {"steps": 0, "to_node_with_exit": 0}},
       "bridge steps made: FOS only; no AMOUNT_TO_ENTITY for a marker gene")
    s, g = searcher(world("v4_marker", markers=[]), ends)
    eq(s.paths(drug_start("chembl:T-B"))[0], [], "a marker gene the review rejects is never bridged")
    eq(graph4.bridge_of("var:uniprot:P01100|whole-organism|expression", {FOS}), None, "ACTIVITY_MARKER: never at the whole organism")
    eq(graph4.bridge_of("var:uniprot:P01100|UBERON:T-STR|density", {FOS}), None, "ACTIVITY_MARKER: expression or level only")
    eq(sorted(graph4.MARKER_GENES), ["ARC", "EGR1", "FOS", "FOSB", "JUNB", "NR4A1"], "the six registered marker genes")


def check_amount():
    ends = {"construct:T-K", "construct:T-K2", "construct:T-K3", "construct:T-K4"}
    s, g = searcher(world("v4_amount"), ends)
    paths, _ = s.paths(drug_start("chembl:T-C"))
    got = sorted((p["end"], p["nodes"][1:-1], [b["bridge"] for b in p["bridges"]], p["levels"]) for p in paths)
    eq(got, [("construct:T-K", ["var:uniprot:T-R|UBERON:T-STR|density", "uniprot:T-R", "uniprot:T-E"], ["AMOUNT_TO_ENTITY"],
              ["L0", "L4", "L2", "L2", "L6"]),
             ("construct:T-K2", ["var:uniprot:T-R|UBERON:T-STR|density", "uniprot:T-R", "uniprot:T-G"], ["AMOUNT_TO_ENTITY"],
              ["L0", "L4", "L2", "L2", "L6"]),
             ("construct:T-K4", ["var:uniprot:T-R|UBERON:T-STR|density"], [], ["L0", "L4", "L6"])],
       "AMOUNT_TO_ENTITY: the amount steps to its protein (L2), then only by a statement in its place (T-E) or with none "
       "(T-G); never one placed elsewhere (T-F), never a family step straight after it (fam:T-RF)")
    p = next(x for x in paths if x["end"] == "construct:T-K")
    eq((p["steps"][1]["transition"], p["steps"][1]["kind"], p["hops"], p["skips"], p["class"], p["missing_levels"], p["missing_after_amount_bridge"]),
       ("BRIDGE", "BRIDGE_AMOUNT_TO_ENTITY", 3, ["L0>L4", "L2>L6"], "PARTIAL", ["L1", "L3", "L4"], ["L3", "L4"]),
       "AMOUNT_TO_ENTITY: transition BRIDGE (levels may fall at this step only, so it is no skip), no hop; L3 and L4 are "
       "missing after the landing (I-6)")
    paths, _ = s.paths(drug_start("chembl:T-D", binds={"uniprot:T-R": "-1"}))
    ok(all(p["end"] != "construct:T-K4" for p in paths) and not any(p["bridges"] for p in paths),
       "AMOUNT_TO_ENTITY: never the reverse (a protein does not step to its amount)")
    eq(graph4.bridge_of("var:chebi:T-DA|UBERON:T-STR|level", frozenset()), None, "AMOUNT_TO_ENTITY: uniprot: and fam: only")
    eq(graph4.bridge_of("var:fam:T-RF|CL:T-MSN|expression", frozenset()), ("fam:T-RF", "AMOUNT_TO_ENTITY", "CL:T-MSN"),
       "AMOUNT_TO_ENTITY: a family's amount steps to the family")
    eq(graph4.bridge_of("var:uniprot:T-R|UBERON:T-STR|activity", frozenset()), None, "AMOUNT_TO_ENTITY: level, density or expression only")
    tracked, res = run4.pass2_outputs(world("v4_amount"), TEMPL)
    lw = [p for p in all_paths(tracked) if p["state"] == "LATE_WITHDRAWAL" and p["start_kind"] == "LASTING_ADAPTATION"]
    eq(sorted((p["end"], p["nodes"][1], p["levels"][:3], p["class"], p["missing_levels"], p["lane"]) for p in lw),
       [("construct:T-K", "uniprot:T-R", ["L4", "L2", "L2"], "PARTIAL", ["L3", "L4"], "BRIDGED"),
        ("construct:T-K2", "uniprot:T-R", ["L4", "L2", "L2"], "PARTIAL", ["L3", "L4"], "BRIDGED"),
        ("construct:T-K4", "construct:T-K4", ["L4", "L6"], "SHORTCUT", [], "HEADLINE")],
       "late withdrawal: from the lasting rise in the amount, AMOUNT_TO_ENTITY reaches past L4; falling to L2 and straight to "
       "the construct is PARTIAL (L3 and L4 not visited again; v2's rule alone would call it FULL), and tabled BRIDGED")
    files = {f for f, text in tracked.items() if f.startswith("paths-") and text}
    eq(sorted(files), ["paths-partial-signed-bridged.jsonl", "paths-partial-signed.jsonl", "paths-shortcut-signed.jsonl"],
       "files: bridged paths in paths-<class>-<sign>-bridged.jsonl, apart from the headline table")
    s2, _ = searcher(world("v4_amount"), ends)
    raw = [{"kind": "STATEMENT", "from": "a", "to": "b", "edges": [], "sign": "+1", "transition": "OK", "hop": 1},
           {"kind": "STATEMENT", "from": "b", "to": "c", "edges": [], "sign": "+1", "transition": "SKIP", "hop": 1},
           {"kind": "BRIDGE_AMOUNT_TO_ENTITY", "from": "c", "to": "d", "edges": [], "sign": "+1", "transition": "BRIDGE", "hop": 0,
            "bridge": "AMOUNT_TO_ENTITY", "place": "UBERON:T-STR"},
           {"kind": "STATEMENT", "from": "d", "to": "e", "edges": [], "sign": "+1", "transition": "SKIP", "hop": 1},
           {"kind": "STATEMENT", "from": "e", "to": "f", "edges": [], "sign": "+1", "transition": "OK", "hop": 1},
           {"kind": "STATEMENT", "from": "f", "to": "g", "edges": [], "sign": "+1", "transition": "SKIP", "hop": 1}]
    nodes = ["chembl:T-C", D2, "var:uniprot:T-R|UBERON:T-STR|density", "uniprot:T-R", "var:CL:T-X|CL:T-X|activity",
             "var:UBERON:T-Y|UBERON:T-Y|activity", "construct:T-K"]
    rec = s2.build(drug_start("chembl:T-C"), [(nodes, [0, 1, 4, 2, 3, 4, 6], raw, "+1", 5)])
    eq((rec["class"], rec["missing_levels"], rec["missing_after_amount_bridge"]), ("FULL", [], []),
       "I-6: a path that visits L3 and L4 again after its landing at L2 stays FULL")


def check_lanes():
    ends = {"construct:T-K", "construct:T-K2", "construct:T-K3"}
    s, g = searcher(world("v4_lanes"), ends)
    paths, _ = s.paths(drug_start("chembl:T-M"))
    eq(sorted((p["end"], p["lane"], p["construct_step_multi"]) for p in paths),
       [("construct:T-K", "HEADLINE", False), ("construct:T-K2", "MULTI_READOUT", True), ("construct:T-K3", "HEADLINE", False)],
       "lanes: a construct step resting only on a MULTI_READOUT copy is tabled apart; one with a parallel plain statement is not")
    tracked, res = run4.pass2_outputs(world("v4_lanes", drop=("S-ml-06",)), TEMPL)
    q1 = [p for p in all_paths(tracked) if p["question"] == "Q1"]
    eq(sorted((p["end"], p["lane"]) for p in q1), [("construct:T-K", "MULTI_READOUT"), ("construct:T-K2", "MULTI_READOUT"),
                                                   ("construct:T-K3", "HEADLINE")], "lanes without the parallel statement")
    eq(len(rows(tracked["paths-partial-signed-multi.jsonl"])) > 0 and all(p["lane"] == "MULTI_READOUT" for p in rows(tracked["paths-partial-signed-multi.jsonl"])),
       True, "MULTI_READOUT paths in their own file")
    conv = {r["node"]: r for r in json.loads(tracked["convergence.json"])["PARTIAL|SIGNED|ALL_LANES"]}
    v = conv["var:chebi:T-DA|UBERON:T-STR|release"]
    eq((v["Q1"]["paths"], v["Q1"]["paths_parent_once"], v["Q3"]["paths"], v["Q3"]["paths_parent_once"]), (3, 2, 3, 2),
       "convergence over all lanes: the two copies of one finding count once at the node they share")
    tmp = tempfile.mkdtemp(prefix="p5v-report-")
    try:
        base = os.path.join(tmp, "runs")
        tracked1, _, _ = run4.pass1_outputs(world("v4_lanes", drop=("S-ml-06",)), TEMPL)
        run4.write_all({**tracked1, **tracked}, base)
        m = report4.metrics(base=base, inp=world("v4_lanes", drop=("S-ml-06",)), mm=os.path.join(tmp, "mm"))
        eq((m["pass2"]["multi_readout"]["PARTIAL"]["paths"], m["pass2"]["multi_readout"]["PARTIAL"]["paths_parent_once"]),
           (sum(1 for p in all_paths(tracked) if p["lane"] == "MULTI_READOUT"),
            len({run4.run3.collapse_key(p, set(p["multi_readout_stmt_ids"])) for p in all_paths(tracked) if p["lane"] == "MULTI_READOUT"})),
           "metrics: MULTI_READOUT paths and the same with each parent finding once")
        ok(m["pass2"]["multi_readout"]["PARTIAL"]["paths_parent_once"] < m["pass2"]["multi_readout"]["PARTIAL"]["paths"],
           "metrics: each parent once counts fewer paths than the copies")
        eq(m["pass2"]["by_lane"]["PARTIAL|SIGNED|MULTI_READOUT"].get("Q1|ACUTE"), 2, "metrics: paths per question, state, class, sign and lane")
        eq(m["pass2"]["by_lane_parent_once"]["PARTIAL|SIGNED|MULTI_READOUT"].get("Q1|ACUTE"), 1, "metrics: the same, each parent once")
        text = report4.render(m)
        ok(report4.BEGIN in text and LABEL in text and "### MULTI_READOUT tables" in text and "### Bridge use" in text,
           "report: the generated block has the lanes and the bridge use")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def enumerated_queue(res):
    """The GATED statements on uncapped enumerated paths, each with its shortest path's hops (the reference)."""
    g, best = res["graph"], {}
    for r in res["runs"]:
        for p in r["paths"]:
            for sid in p["stmt_ids"]:
                if g.admission.get(sid) == "GATED":
                    best[sid] = min(best.get(sid, 99), p["hops"])
    return sorted(best.items(), key=lambda kv: (kv[1], kv[0]))


def check_queue():
    inp = world("v4_queue")
    tracked, _, res = run4.pass1_outputs(inp, TEMPL)
    q = json.loads(tracked["queue.json"])
    got = [(r["stmt_id"], r["walk_hops"]) for r in q["queue"]]
    eq(got, enumerated_queue(res), "reachability queue = the enumerated queue on a small graph (statements and shortest hops)")
    eq(got, [("S-q-05", 3), ("S-q-02", 4), ("S-q-03", 4), ("S-q-20", 5), ("S-q-21", 5)],
       "queue order: shortest start-to-end walk, then stmt_id; a dead end (S-q-06), an unreachable statement (S-q-07) and one "
       "only on a walk over the hop cap (S-q-16) are not queued; statements after an AMOUNT_TO_ENTITY bridge are")
    eq((q["gated_usable"], q["gated_reachable"], q["relation_to_candidate_paths"]["on_candidate_paths_not_reachable"]), (8, 5, 0),
       "queue counts: every GATED statement on a candidate path is reachable")
    saved = run4.QUEUE_CAP
    run4.QUEUE_CAP = 2
    try:
        q2 = run4.queue_doc(res)
    finally:
        run4.QUEUE_CAP = saved
    eq([r["stmt_id"] for r in q2["queue"]], ["S-q-05", "S-q-02"], "the queue cap keeps the shortest walks")
    tracked, _, res = run4.pass1_outputs(inp, TEMPL, path_cap=1)
    q3 = json.loads(tracked["queue.json"])
    eq([(r["stmt_id"], r["walk_hops"]) for r in q3["queue"]], got, "the path cap does not change the queue")
    ok(q3["relation_to_candidate_paths"]["reachable_not_on_candidate_paths"] > 0 and q3["pass1"]["capped_starts"] > 0,
       "with a capped enumeration, reachable statements off the candidate paths are still queued, and capped starts are reported")


def check_carry(tmp):
    mm = os.path.join(tmp, "mm-carry")
    for run, name, rows_ in (("P5Y", "verdicts.jsonl", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-2", "final_state": "REJECTED"},
                                                      {"stmt_id": "S-3", "final_state": "CLEARED"},
                                                      {"stmt_id": "S-4", "final_state": "CLEARED", "s": {"verdict": "SUPPORTED"}}]),
                             ("P5Y", "items.jsonl", [{"stmt_id": "S-1", "route": "R2", "text_slot_kind": 2}, {"stmt_id": "S-2", "route": "R2", "text_slot_kind": 3},
                                                    {"stmt_id": "S-3", "route": "R1-SIGNOR", "text_slot_kind": 3}, {"stmt_id": "S-4", "route": "R2", "text_slot_kind": 1}]),
                             ("P5Z", "verdicts.jsonl", [{"stmt_id": "S-2", "final_state": "CLEARED"}, {"stmt_id": "S-3", "final_state": "REJECTED"}])):
        d = os.path.join(mm, "runs", run, "judging")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name), "a", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows_))
    carried, s_ans = graph4.carried4(mm)
    eq((carried, sorted(s_ans)), ({"S-1": "CLEARED", "S-2": "CLEARED", "S-3": "REJECTED", "S-4": "CLEARED"}, ["S-4"]),
       "carry: P5Y's verdicts (an R2 fallback excepted) with P5Z's deciding over them")
    os.makedirs(os.path.join(mm, "runs", "P5V"), exist_ok=True)
    eq(graph4.accepted_markers("P5V", mm), None, "markers: no proxy review, no accepted gene list (pass 1 is BLOCKED)")
    with open(os.path.join(mm, "runs", "P5V", "proxy-review.json"), "w", encoding="utf-8") as f:
        json.dump({"entered": ["FOS", "NR4A1"]}, f)
    eq(graph4.accepted_markers("P5V", mm), frozenset({FOS, "uniprot:P22736"}), "markers: the genes that entered, by their uniprot ids")


def check_proxy():
    sys.path.insert(0, PANEL)
    import proxy_p5v as px  # noqa: E402  (no network, no model call)
    reg = load_registry("engine-x-v4.json")
    items, rows_ = px.build_items(reg, {"matched": ["ARC", "EGR1", "FOS", "FOSB", "JUNB"]})
    eq([i["gene"] for i in items], ["ARC", "EGR1", "FOS", "FOSB", "JUNB"], "proxy items: the matched genes in gene order (a mismatch drops one)")
    eq(items[2]["slots"], {"MEASURE": "FOS expression in a cell population or brain region (for example c-Fos immunoreactivity)",
                           "CONSTRUCT_NAME": "neuronal activity",
                           "CONSTRUCT_DEFINITION": "how strongly the neurons of that cell population or region are activated or fire"},
       "proxy items: the registry's slots")
    ok(all("MEASURE" not in json.dumps(r) and r["task"] == "readout-review-v2" for r in rows_), "proxy rows: no text, task readout-review-v2")
    ok(all(s in reg["bridges"]["ACTIVITY_MARKER"]["proxy_review"] for s in (px.CONSTRUCT_NAME, px.CONSTRUCT_DEFINITION, px.MEASURE.replace("{GENE}", "<GENE>"))),
       "proxy items: the wording is the registry's")
    v = [{"item_id": items[0]["item_id"], "final_state": "ENTERED", "direction": "SAME_DIRECTION", "j1": {"raw": "SAME_DIRECTION"}, "j2": {"raw": "SAME_DIRECTION"}},
         {"item_id": items[1]["item_id"], "final_state": "ENTERED", "direction": "OPPOSITE_DIRECTION"},
         {"item_id": items[2]["item_id"], "final_state": "ENTERED", "direction": "SAME_DIRECTION", "j2": {"raw": None, "filtered": True}, "s": {"raw": "SAME_DIRECTION"}},
         {"item_id": items[3]["item_id"], "final_state": "NOT_ENTERED", "direction": None}]
    d = px.collect(items, v)
    eq((d["entered"], d["not_entered"], d["judged"]), (["ARC", "FOS"], ["EGR1", "FOSB", "JUNB"], 4),
       "proxy entry: SAME_DIRECTION from both (S in J2's place on an abstention); OPPOSITE_DIRECTION, NOT_ENTERED or no row: not entered")


def part2(tmp):
    check_measures()
    check_marker()
    check_amount()
    check_lanes()
    check_queue()
    check_carry(tmp)
    check_proxy()


def main():
    tmp = tempfile.mkdtemp(prefix="p5v-selftest-")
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
