"""P5q engine v8 self-test on SYNTHETIC graphs and a SYNTHETIC expression table (engine/v8/fixtures/cases.json, and
engine v5's to v7's fixtures; HANDOFF-2026-10-08h T1). No network, no store read; the registered rules come from
registry/vocab-v3.json, templates-v3.json and engine-x-v8.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/v8/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 runs engine v7's self-test (engine/v7/selftest.py, unchanged, in a subprocess) and requires its PASS. Part 2
covers engine-x-v8's context rule: the EXPRESSED test at both thresholds (absolute and relative) and ANY_BRAIN; the
gene mapping (store label, UniProt name, ambiguous and missing genes) and the expression record (no nTPM kept); a
family passing through one expressed member and a complex failing on one unexpressed member; an unmapped gene passing
as UNKNOWN_EXPRESSION; the place table; the tissue taken from the first placed node after the protein (and again after
an AMOUNT_TO_ENTITY-like fall); a prolactin-like chain excluded and a D2-like chain kept; ANY_BRAIN when no placed node
follows; the search (kept counts equal to the check's on every stratum, kept records byte for byte engine v7's, the
VIA table without excluded paths, an emptied stratum counted); engine v8 with no rule, or with a rule that keeps
everything, equal to engine v7 on every world; the queue's order; the carry with P5R; the run's outputs; metrics and
the report's generated block.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v8path  # noqa: E402  (first: the import path)
import expression as X  # noqa: E402
import graph8  # noqa: E402
import search7  # noqa: E402
import search8  # noqa: E402
from graph import LABEL, dumps_line  # noqa: E402
from levels2 import Levels2  # noqa: E402

run6, run7 = v8path.run6, v8path.run7
run8 = v8path.load("run8", os.path.join(HERE, "run.py"))
report8 = v8path.load("report8", os.path.join(HERE, "report.py"))
st5 = v8path.load("selftest5", os.path.join(v8path.V5, "selftest.py"))
V6 = json.load(open(os.path.join(v8path.V6, "fixtures", "cases.json"), encoding="utf-8"))
V7 = json.load(open(os.path.join(v8path.V7, "fixtures", "cases.json"), encoding="utf-8"))
V8 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
for _fx in (V6, V7, V8):
    st5.V5.update({k: v for k, v in _fx.items() if not k.startswith("_")})
VOCAB, TEMPL = st5.VOCAB, st5.TEMPL
CASE = V8["v8_ctx"]
FAILED = []
N = [0]

WORLDS = {  # world -> (start drugs, ends): engine v7's worlds and v8's
    "v5_bare": (["chembl:T-H"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v5_region": (["chembl:T-P", "chembl:T-Q"], ["construct:T-K"]),
    "v5_sn": (["chembl:T-S"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v6_ladder": (["chembl:T-D"], ["construct:T-K", "construct:T-K2"]),
    "v6_via": (["chembl:T-V"], ["construct:T-K", "construct:T-K2"]),
    "v7_ts": (["chembl:T-T"], ["construct:T-K", "construct:T-K2", "construct:T-K3", "construct:T-K4"]),
    "v8_ctx": (CASE["drugs"], CASE["ends"]),
}
V7_CLASSES = V7["v7_ts"]["classes"]
D2, MSN, DA = "uniprot:P14416", "var:CL:T-MSN|CL:T-MSN|activity", "var:CL:T-DA|CL:T-DA|activity"
STR, PIT2 = "var:UBERON:T-STR|UBERON:T-STR|activity", "var:UBERON:T-PIT2|UBERON:T-PIT2|activity"
HT, PRL, FAM, CX, UNK, MB = "uniprot:T-HT", "uniprot:T-PRL", "fam:T:FAM", "cx:T:CX", "uniprot:T-UNK", "uniprot:T-MB"
K, K2, K3, K4 = "construct:T-K", "construct:T-K2", "construct:T-K3", "construct:T-K4"
BG, ANY = "basal ganglia", X.ANY_BRAIN


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


# ---------------------------------------------------------------- the fixture's expression record and rule
def fixture_hpa():
    by = collections.defaultdict(list)
    for _gene, name, ntpm in CASE["hpa"]["genes"]:
        by[name].append(ntpm)
    return {n: v[0] for n, v in by.items() if len(v) == 1}, {n: len(v) for n, v in by.items()}


def fixture_doc():
    inp = st5.world("v8_ctx")
    nodes = set()
    for r in inp.records:
        nodes |= {r["subject"]["id"], r["object"]["id"]}
    for e in inp.entities.values():
        if e.get("members"):
            nodes |= {e["id"], *e["members"]}
    ntpm, ng = fixture_hpa()
    facts = {"url": "SYNTHETIC", "file": "SYNTHETIC", "member": "SYNTHETIC", "columns": [], "sha256": "0" * 64, "bytes": 0, "rows": 0,
             "tissues": len(CASE["hpa"]["tissues"]), "gene_names": len(ng), "gene_names_ambiguous": 1, "last_modified": None,
             "tissue_names": CASE["hpa"]["tissues"]}
    doc = X.build_doc(ntpm, ng, facts, nodes, inp.entities, CASE["uniprot_names"], {"batches_ok": 1},
                      {"page": "SYNTHETIC", "read": False, "licence": "SYNTHETIC"}, tuple(CASE["brain_tissues"]))
    built_places = dict(doc["places"])
    doc["places"] = {p: {"label": None, "tissue": t, "how": "FIXTURE"} for p, t in CASE["places"].items()}
    return doc, built_places


def fixture_rule():
    return X.ContextRule(fixture_doc()[0])


def searcher8(name, rule=None, classes=None, pass_no=1):
    g = graph8.Graph8(st5.world(name), pass_no, classes if classes is not None else (V7_CLASSES if name == "v7_ts" else {}))
    return search8.Searcher8(g, Levels2(VOCAB, TEMPL), set(WORLDS[name][1]), rule=rule), g


def searcher7(name, classes=None, pass_no=1):
    g = graph8.Graph8(st5.world(name), pass_no, classes if classes is not None else (V7_CLASSES if name == "v7_ts" else {}))
    return search7.Searcher7(g, Levels2(VOCAB, TEMPL), set(WORLDS[name][1])), g


def start_of(d):
    return st5.drug_start(d)


def dump(rows):
    return [dumps_line({k: v for k, v in r.items() if k != "key"}) + dumps_line(list(r["key"])) for r in rows]


# ---------------------------------------------------------------- part 1: engine v7's self-test, unchanged
def part1():
    r = subprocess.run([sys.executable, "-B", os.path.join(v8path.V7, "selftest.py")], capture_output=True, text=True)
    out = (r.stdout or "").strip().splitlines()
    ok(r.returncode == 0 and bool(out) and out[-1].startswith("selftest PASS"),
       f"engine v7's self-test passes unchanged: got {out[-1:] if out else r.stderr[-300:]}")


# ---------------------------------------------------------------- part 2: engine-x-v8
def check_expressed():
    brain = tuple(CASE["brain_tissues"])
    eq([X.expressed({BG: 62.0, "pituitary gland": 56.6}, BG), X.expressed({BG: 2.4, "pituitary gland": 58560.7}, BG)], [True, False],
       "EXPRESSED: D2-like 62 nTPM passes; prolactin-like 2.4 against 58,560.7 fails the 1% (relative) threshold")
    eq([X.expressed({BG: 0.9, "liver": 0.5}, BG), X.expressed({BG: 1.0, "liver": 0.5}, BG), X.expressed({BG: 1.5, "liver": 200.0}, BG),
        X.expressed({BG: 2.0, "liver": 200.0}, BG)], [False, True, False, True],
       "EXPRESSED: 0.9 nTPM fails the absolute threshold though it is the highest; 1.0 passes; 1.5 of 200 fails the relative one; 2.0 passes")
    eq([X.expressed({}, BG), X.expressed({BG: 0.0}, BG)], [False, False], "EXPRESSED: no nTPM, or zero everywhere, is not expressed")
    eq([X.gene_status({"spinal cord": 40.0, BG: 0.0}, t, brain) for t in (BG, ANY)], [X.NOT_EXPRESSED, X.EXPRESSED],
       "ANY_BRAIN: expressed in one brain tissue (spinal cord) is enough; basal ganglia alone is not")
    eq([X.gene_status({"pituitary gland": 1000.0}, ANY, brain), X.gene_status(None, BG, brain)], [X.NOT_EXPRESSED, X.UNKNOWN],
       "ANY_BRAIN fails for a pituitary-only gene; no HPA row is UNKNOWN_EXPRESSION")
    E, NX, U = X.EXPRESSED, X.NOT_EXPRESSED, X.UNKNOWN
    eq([X.family_status(s) for s in ([E, NX], [NX, NX], [NX, U], [])], [E, NX, U, U],
       "family: any member expressed; all not expressed fails; an unknown member leaves it unknown; no member unknown")
    eq([X.complex_status(s) for s in ([E, E], [E, NX], [E, U], [])], [E, NX, U, U],
       "complex: every member expressed; one unexpressed member fails it; an unknown member leaves it unknown; no member unknown")
    eq(X.mask_of({t: (X.NOT_EXPRESSED if t == BG else X.EXPRESSED) for t in X.TARGETS}), X.ALL & ~X.BIT[BG],
       "mask: every target but the one not expressed")
    eq(X.mask_of({t: X.UNKNOWN for t in X.TARGETS}), X.ALL, "mask: UNKNOWN_EXPRESSION passes everywhere")


def check_record():
    doc, built_places = fixture_doc()
    n = doc["nodes"]
    st = {k: (n[k]["via"], n[k]["status"][BG], n[k]["status"][ANY]) for k in sorted(n)}
    eq(st[D2], ("STORE_LABEL", X.EXPRESSED, X.EXPRESSED), "record: the D2-like protein mapped by its store label, expressed")
    eq(st[PRL], ("STORE_LABEL", X.NOT_EXPRESSED, X.NOT_EXPRESSED), "record: the prolactin-like protein, not expressed in basal ganglia or any brain tissue")
    eq((st[FAM], st["uniprot:T-F2"][1]), (("MEMBERS", X.EXPRESSED, X.EXPRESSED), X.NOT_EXPRESSED),
       "record: a family expressed through one expressed member (the other is not)")
    eq((st[CX], st["uniprot:T-C1"][1]), (("MEMBERS", X.NOT_EXPRESSED, X.NOT_EXPRESSED), X.EXPRESSED),
       "record: a complex not expressed on one unexpressed member (the other is)")
    eq(st[UNK], ("NO_HPA_ROW", X.UNKNOWN, X.UNKNOWN), "record: a label with no HPA row is UNKNOWN_EXPRESSION")
    eq(st["uniprot:T-UNI"], ("UNIPROT", X.EXPRESSED, X.EXPRESSED), "record: no store label, UniProt's gene name used")
    eq(st["uniprot:T-AMB"], ("HPA_AMBIGUOUS", X.UNKNOWN, X.UNKNOWN), "record: a Gene name HPA gives two genes is ambiguous, unknown")
    eq((st[MB][1], n[MB]["status"]["midbrain"]), (X.NOT_EXPRESSED, X.EXPRESSED), "record: the midbrain-only protein")
    eq(doc["gene_mapping"]["by_via"], {"HPA_AMBIGUOUS": 1, "NO_HPA_ROW": 1, "STORE_LABEL": 10, "UNIPROT": 1}, "record: mapping counts")
    eq(sorted(n[PRL]), ["kind", "status", "symbol", "via"], "record: a protein keeps its kind, symbol, mapping and statuses only")
    text = json.dumps(doc)
    ok("58560" not in text and "62.0" not in text and "nTPM\": " not in text, "record: no nTPM value is kept")
    eq(sorted(doc["targets"]), sorted(X.TARGETS), "record: the eight targets")
    eq({p: (r["tissue"], r["how"]) for p, r in built_places.items()},
       {"UBERON:T-STR": (BG, "NAMED"), "CL:T-MSN": (ANY, "ANY_BRAIN_DEFAULT"), "CL:T-DA": (ANY, "ANY_BRAIN_DEFAULT"),
        "UBERON:T-PIT2": (ANY, "ANY_BRAIN_DEFAULT")}, "record: places from their store labels; an unlisted place is ANY_BRAIN")


def check_places():
    eq([X.tissue_of_place(p, lab) for p, lab in (("UBERON:0002435", "striatum"), ("CL:4023026", "direct pathway medium spiny neuron"),
                                                  ("UBERON:0010011", "collection of basal ganglia"), ("UBERON:0002038", "substantia nigra"),
                                                  ("CL:0000700", "dopaminergic neuron"), ("UBERON:4450000", "medial prefrontal cortex"),
                                                  ("UBERON:0001870", "frontal cortex"), ("UBERON:0000955", None))],
       [(BG, "NAMED"), (BG, "CELL_CLASS"), (BG, "NAMED"), ("midbrain", "NAMED"), ("midbrain", "CELL_CLASS"), ("cerebral cortex", "NAMED"),
        (ANY, "ANY_BRAIN_DEFAULT"), (ANY, "ANY_BRAIN_DEFAULT")],
       "place table: named places, MSN and dopaminergic classes, the basal ganglia key itself (I8-4), every other place ANY_BRAIN (I8-3)")
    eq([X.placed_place(x) for x in (MSN, STR, "var:uniprot:P1|UBERON:T-R|amount", "var:uniprot:P1|whole-organism|level", "proj:T-1", D2,
                                    "construct:T-K", "CL:T-MSN")],
       ["CL:T-MSN", "UBERON:T-STR", "UBERON:T-R", None, "proj:T-1", None, None, None],
       "placed nodes: var:s at L3 or L4 and proj:; a whole-organism var:, a protein, a construct or a bare place are not")
    eq(X.places_of({"UBERON:T-Q", "var:uniprot:P1|CL:T-R|level", "uniprot:P1", "construct:T-K"}, {"UBERON:T-E": {"kind": "REGION"},
                                                                                                "uniprot:P1": {"kind": "PROTEIN"}}),
       ["CL:T-R", "UBERON:T-E", "UBERON:T-Q"],
       "place table rows: var: places, bare places (read as the place's activity) and the store's regions and populations")
    eq([X.tested_base(x) for x in (D2, "uniprot:P1@S9:p", "fam:FPLX:PKA@T197:p", "chebi:1@S1:p", FAM, CX, "chebi:1", "GO:1", MSN,
                                   "chembl:T-A", K)],
       [D2, "uniprot:P1", "fam:FPLX:PKA", None, FAM, CX, None, None, None, None, None],
       "tested nodes: proteins, families, complexes, and a state through its base (I8-2); drugs, small molecules, GO terms, var:s and constructs exempt")


def check_sequences():
    r = fixture_rule()
    eq(r.check(["chembl:T-A", HT, PRL, D2, MSN, K]), [(PRL, BG)], "rule: the prolactin-like chain fails on PRL in the next population's tissue")
    eq(r.check(["chembl:T-A", D2, MSN, K]), [], "rule: the D2-like chain is kept")
    eq(r.check(["chembl:T-A", HT, FAM, MSN, K]), [], "rule: a family kept through one expressed member")
    eq(r.check(["chembl:T-A", HT, CX, MSN, K]), [(CX, BG)], "rule: a complex fails on one unexpressed member")
    eq(r.check(["chembl:T-A", HT, UNK, MSN, K]), [], "rule: an unmapped gene passes as UNKNOWN_EXPRESSION")
    eq(r.check(["chembl:T-B", MB, DA, STR, K3]), [], "rule: the tissue is the first placed node's after the protein (midbrain), not the later region's")
    eq(r.check(["chembl:T-B", MB, STR, K3]), [(MB, BG)], "rule: the same protein fails when the first placed node after it is striatal")
    eq(r.check(["chembl:T-C", "uniprot:T-PIT", K4]), [("uniprot:T-PIT", ANY)], "rule: no placed node follows: ANY_BRAIN, a pituitary-only protein fails")
    eq(r.check(["chembl:T-C", "uniprot:T-CTX", K4]), [], "rule: no placed node follows: a cortex-only protein passes ANY_BRAIN")
    eq(r.check(["chembl:T-A", D2, MSN, MB, DA, K3]), [], "rule: after an AMOUNT_TO_ENTITY-like fall, the protein is judged by the next placed node")
    eq(r.check(["chembl:T-A", D2, MSN, MB, STR, K3]), [(MB, BG)], "rule: ... and fails when that node is striatal")
    eq(r.check(["chembl:T-A", "uniprot:T-PRL@S1:p", MSN, K]), [("uniprot:T-PRL@S1:p", BG)], "rule: a protein state is judged by its base")
    eq((r.check(["chembl:T-A", PRL, PIT2, K2]), sorted(r.missing_places)), ([(PRL, ANY)], ["UBERON:T-PIT2"]),
       "rule: a place with no table row is ANY_BRAIN, counted")
    pend, okk = r.step(X.ALL, HT)
    pend, okk2 = r.step(pend, PRL)
    eq((okk, okk2, r.step(pend, MSN), r.at_end(pend)), (True, True, (None, False), False),
       "rule step: the pending mask fails at the population and at the end")


def check_world():
    rule = fixture_rule()
    for pass_no in (1, 2):
        s, _g = searcher8("v8_ctx", rule, pass_no=pass_no)
        s7, _ = searcher7("v8_ctx", pass_no=pass_no)
        got, ctx_got, recs8, recs7 = [], {}, {}, {}
        for d in CASE["drugs"]:
            st = start_of(d)
            ctx = s.context_strata(st)
            rows, recs = s.strata(st)
            run8.check_kept(st, ctx, rows)
            got += [(d, r["key"], r["count"]) for r in rows]
            ctx_got.update({(d,) + k: (v["unfiltered"], v["kept"], v["excluded"], dict(v["fails"])) for k, v in ctx.items()})
            recs8.update(recs)
            recs7.update(s7.strata(st)[1])
        P = "PARTIAL"
        eq(got, [("chembl:T-A", (K, P, "+1", "HEADLINE"), 2), ("chembl:T-A", (K, P, "-1", "HEADLINE"), 1),
                 ("chembl:T-B", (K3, P, "+1", "HEADLINE"), 1), ("chembl:T-C", (K4, P, "-1", "HEADLINE"), 1)],
           f"pass {pass_no} strata: the kept paths only; K2's strata emptied")
        eq(ctx_got, {("chembl:T-A", K, P, "+1", "HEADLINE"): (3, 2, 1, {(PRL, BG): 1}),
                     ("chembl:T-A", K, P, "-1", "HEADLINE"): (2, 1, 1, {(CX, BG): 1}),
                     ("chembl:T-A", K2, P, "+1", "HEADLINE"): (1, 0, 1, {(PRL, ANY): 1}),
                     ("chembl:T-B", K3, P, "+1", "HEADLINE"): (2, 1, 1, {(MB, BG): 1}),
                     ("chembl:T-C", K2, P, "-1", "HEADLINE"): (1, 0, 1, {("uniprot:T-PIT", ANY): 1}),
                     ("chembl:T-C", K4, P, "-1", "HEADLINE"): (2, 1, 1, {("uniprot:T-PIT", ANY): 1})},
           f"pass {pass_no} context: engine v7's strata, unfiltered, kept and excluded, and the (node, tissue) pairs")
        eq(sorted(tuple(p["nodes"][1:-1]) for p in recs8.values()),
           sorted([(D2, MSN), (HT, UNK, MSN), (HT, FAM, MSN), (MB, DA, STR), ("uniprot:T-CTX",)]), f"pass {pass_no}: the listed kept paths")
        ok(all(dumps_line(recs8[k]) == dumps_line(recs7[k]) for k in recs8), f"pass {pass_no}: a kept record is engine v7's, byte for byte")
        ok(all(not rule.check(p["nodes"]) for p in recs8.values()) and len(recs7) == len(recs8) + 6,
           f"pass {pass_no}: no listed path fails the rule; engine v7 lists the six excluded ones too")
    s, _ = searcher8("v8_ctx", rule)
    s7, _ = searcher7("v8_ctx")
    va = sorted((x["end"], x["node"], x["lane"], x["sign_at_node"]) for d in CASE["drugs"] for x in s.via(start_of(d))[0])
    vb = sorted((x["end"], x["node"], x["lane"], x["sign_at_node"]) for d in CASE["drugs"] for x in s7.via(start_of(d))[0])
    eq(sorted(set(vb) - set(va)), [(K2, PIT2, "HEADLINE", "+1")], "VIA: the region reached only through the excluded prolactin-like path is gone")
    ok(set(va) <= set(vb) and (K3, DA, "HEADLINE", "+1") in va, "VIA: every other row as engine v7's (the kept dopaminergic population)")
    pg = s.product(start_of("chembl:T-A"))
    ok(search8.EXCLUDED_KEY not in pg.keys and pg.context_failing_steps > 0, "product: the failing steps' terminal is removed, and counted")


def check_off_equals_v7():
    everything = {"nodes": {}, "places": {}}
    for name, (drugs, _ends) in sorted(WORLDS.items()):
        for label, rule in (("no rule", None), ("a rule that keeps everything", X.ContextRule(everything))):
            s8, _ = searcher8(name, rule, pass_no=2)
            s7, _ = searcher7(name, pass_no=2)
            for d in drugs:
                st = start_of(d)
                r8, rec8 = s8.strata(st)
                r7, rec7 = s7.strata(st)
                eq(dump(r8), dump(r7), f"{name} {d}: engine v8 with {label} lists the strata engine v7 lists, byte for byte")
                eq([dumps_line(x) for x in s8.via(st)[0]], [dumps_line(x) for x in s7.via(st)[0]], f"{name} {d}: {label}, engine v7's VIA table")
                if rule is not None:
                    ctx = s8.context_strata(st)
                    ok(all(c["excluded"] == 0 for c in ctx.values()), f"{name} {d}: {label}: nothing excluded")


def check_queue(tmp):
    walks = {"S-a": 3, "S-b": 2, "S-d": 2, "S-c": 5, "S-e": 1}
    eq(run8.queue_order(["S-c", "S-x", "S-a"], walks, cap=5), ["S-c", "S-x", "S-a", "S-e", "S-b"],
       "queue order: the leftovers first in their order, then by walk length, then stmt_id")
    eq(run8.queue_order([], walks, cap=2), ["S-e", "S-b"], "queue order: at most the cap")
    mm = os.path.join(tmp, "mm-queue")
    os.makedirs(os.path.join(mm, "runs", "P5R", "judging"))
    with open(os.path.join(mm, "runs", "P5R", "queue.json"), "w", encoding="utf-8") as f:
        json.dump({"queue": [{"stmt_id": s} for s in ("S-9", "S-1", "S-5", "S-3")]}, f)
    with open(os.path.join(mm, "runs", "P5R", "judging", "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"stmt_id": "S-5", "final_state": "CLEARED"}) + "\n")
    eq(run8.leftovers("P5R", mm), ["S-9", "S-1", "S-3"], "queue: the leftovers are P5R's queued, unjudged statements in P5R's order")
    inp = st5.world("v8_ctx")
    tr, _wk, _res = run8.pass1_outputs(inp, {}, fixture_rule(), ["S-x", "S-t8-11", "S-t8-31", "S-t8-23"], TEMPL)
    q = json.loads(tr["queue.json"])
    eq([(r["stmt_id"], r["part"]) for r in q["queue"]], [("S-t8-31", "LEFTOVER_P5R"), ("S-t8-21", "REACHABILITY")],
       "queue: a leftover on a kept candidate path first; leftovers only on excluded paths (or none) dropped; then GATED statements "
       "on kept paths (the GATED statements only on excluded paths are not queued)")
    eq((q["leftovers"], q["leftovers_on_kept_candidate_paths"], q["leftovers_dropped"], q["gated_on_kept_candidate_paths"]), (4, 1, 3, 2),
       "queue: leftovers, on kept paths, dropped; GATED statements on kept candidate paths")


def check_carry(tmp):
    mm = os.path.join(tmp, "mm-carry8")
    for run, rows_ in (("P5Y", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-2", "final_state": "REJECTED"}]),
                       ("P5S", [{"stmt_id": "S-1", "final_state": "INSUFFICIENT"}, {"stmt_id": "S-5", "final_state": "REJECTED"}]),
                       ("P5R", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-6", "final_state": "CLEARED"}])):
        d = os.path.join(mm, "runs", run, "judging")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows_))
    carried, _ = graph8.carried8(mm)
    eq(carried, {"S-1": "CLEARED", "S-2": "REJECTED", "S-5": "REJECTED", "S-6": "CLEARED"}, "carry: engine v7's, then P5R's verdicts deciding over it")
    eq(graph8.CARRY_RUNS8, ("P5Y", "P5Z", "P5V", "P5U", "P5S", "P5R"), "carry: the six runs")


def check_run_outputs():
    inp = st5.world("v8_ctx")
    rule = fixture_rule()
    tr1, wk1, _ = run8.pass1_outputs(inp, {}, rule, ["S-t8-31"], TEMPL)
    q, s = json.loads(tr1["queue.json"]), json.loads(tr1["starts.json"])
    eq((q["schema"], q["registry"], s["schema"], s["carried_verdicts"]["from"], sorted(wk1)),
       ("mechmap/p5q/queue/v1", "engine-x-v8.json", "mechmap/p5q/starts/v1", ["P5Y", "P5Z", "P5V", "P5U", "P5S", "P5R"],
        ["pass1-context.jsonl", "pass1-paths.jsonl", "pass1-strata.jsonl"]), "run: v8 schemas, the six-run carry, the candidate strata untracked")
    eq(q["pass1"]["context"]["totals"], {"excluded_exact": 6, "kept_exact": 6, "strata": 6, "strata_emptied": 2, "strata_exact": 6,
                                          "unfiltered_exact": 12}, "run: pass 1's context totals (the D2 drug's Q1 and Q2 starts)")
    eq([(x["node"], x["tissue"], x["paths"]) for x in q["pass1"]["context"]["excluded_nodes"]["top"]],
       [(CX, BG, 2), (PRL, ANY, 2), (PRL, BG, 2)], "run: the excluded (node, tissue) pairs, most frequent first")
    srows = [json.loads(x) for x in wk1["pass1-strata.jsonl"].splitlines()]
    eq(sorted((r["end"], r["net_sign"], r["count"], r["context_unfiltered"], r["context_excluded"]) for r in srows),
       [(K, "+1", 2, 3, 1), (K, "+1", 2, 3, 1), (K, "-1", 1, 2, 1), (K, "-1", 1, 2, 1)], "run: strata rows carry the unfiltered and excluded counts")
    crows = [json.loads(x) for x in wk1["pass1-context.jsonl"].splitlines()]
    eq(sorted((r["start"], r["end"], r["kept"], r["excluded"], r["kept_count_v8"], r["kept_count_v8_status"]) for r in crows if not r["kept"]),
       [("chembl:T-A", K2, 0, 1, 0, "NO_STRATUM"), ("chembl:T-A", K2, 0, 1, 0, "NO_STRATUM")], "run: context rows hold the emptied strata")
    tr2, wk2, _ = run8.pass2_outputs(inp, "P5Q", {}, rule, TEMPL)
    m = json.loads(tr2["outputs.json"])
    shards = sorted({run6.strata_file(st.question, st.state) for st in _["starts"]})
    eq(sorted(m["outputs"]), sorted(run6.OUTPUTS_PASS2 + ("context.jsonl",) + tuple(shards)), "run: the manifest lists every pass-2 output")
    eq((m["schema"], m["registry"], wk2), ("mechmap/p5q/outputs/v1", "engine-x-v8.json", {}), "run: manifest schema; nothing over 20 MB")
    summ = json.loads(tr2["summary.json"])
    eq((summ["schema"], sorted(summ["constructs"]), summ["context"]["rule_missing"]),
       ("mechmap/p5q/summary/v1", [K], {"nodes": ["uniprot:P29274"], "places": ["UBERON:T-PIT2"]}),
       "run: summary schema; constructs on SIGNED paths; the missing place and node (the Q3 ADORA2A start, not in this record) counted")
    tr2b, _, _ = run8.pass2_outputs(inp, "P5Q", {}, rule, TEMPL)
    eq(tr2b, tr2, "run: pass 2 regenerates byte for byte")
    rec = {"nodes": ["chembl:T-A", D2, K], "stmt_ids": ["S-x:p2:c1", "S-y:c3"], "origin_stmt_id": "S-o:p3"}
    eq([run8.carries(rec, c) for c in ({"stmt_ids": ["S-x", "S-y", "S-o"]}, {"stmt_ids": ["S-x", "S-z"]}, {"nodes": ["chembl:T-A", D2, K]})],
       [True, False, True], "chains: a place split (:p<n>) or MULTI_READOUT copy (:c<n>) is read as its statement; the adaptation counts")
    chains = {"X_prl": {"nodes": ["chembl:T-A", HT, PRL, D2, MSN, K]}, "X_d2": {"stmt_ids": ["S-t8-00", "S-t8-01"]}}
    res = run8.run_pass(inp, 2, {}, rule, TEMPL)
    eq({k: (v["listed_records"], v.get("kept_by_rule")) for k, v in run8.chain_fate(res, rule, chains).items()},
       {"X_prl": (0, False), "X_d2": (2, None)}, "run: chain fate (the excluded chain listed nowhere; the D2 one in Q1 and Q2 records)")


def check_report(tmp):
    """metrics.json and the generated block over the v8 world's outputs, with engine v7's run of the world as P5R."""
    mm = os.path.join(tmp, "mm-report8")
    base, prev = os.path.join(mm, "runs", "P5Q"), os.path.join(mm, "runs", "P5R")
    inp = st5.world("v8_ctx")
    doc, _ = fixture_doc()
    rule = X.ContextRule(doc)
    t7, w7, _ = run7.pass2_outputs(inp, "P5R", {}, TEMPL)
    tc = {"cl_release": {"version": "T", "versionIri": None}, "source": "SYNTHETIC", "classes": []}
    run6.write_all({**t7, "transmitter-classes.json": json.dumps(tc)}, prev)
    run6.write_all(w7, os.path.join(mm, "work", "p5r"))
    t1, _w1, _ = run8.pass1_outputs(inp, {}, rule, ["S-t8-31"], TEMPL)
    t2, w2, _ = run8.pass2_outputs(inp, "P5Q", {}, rule, TEMPL)
    run6.write_all({**t1, **t2, "expression.json": json.dumps(doc)}, base)
    run6.write_all(w2, os.path.join(mm, "work", "p5q"))
    chains = {"X_prl": {"nodes": ["chembl:T-A", HT, PRL, D2, MSN, K]}, "X_cx": {"stmt_ids": ["S-t8-22", "S-t8-23"]}}
    saved, run8.CHAINS = run8.CHAINS, chains
    try:
        m = report8.metrics(base=base, prev_base=prev, inp=inp, mm=mm)
    finally:
        run8.CHAINS = saved
    p2 = m["pass2"]
    eq((m["schema"], m["registry"], m["spend"]["cap_usd"], m["judging"]["carried_from"][-1], m["expression"]["counts"]["tested_nodes"]),
       ("mechmap/p5q/metrics/v1", "engine-x-v8.json", 3, "P5R", 15), "metrics: schema, registry, the $3 cap, the carry, the expression record")
    eq(p2["context"]["totals"]["excluded_exact"], 6, "metrics: pass 2's excluded paths (Q1 and Q2 starts)")
    eq(p2["via_vs_p5r"][K2]["HEADLINE"]["regions"], {"prev": 1, "now": 0, "lost": ["UBERON:T-PIT2"], "new": []},
       "metrics: the region P5R's VIA table had that the rule removed")
    eq(p2["via_vs_p5r"][K]["HEADLINE"]["populations"], {"prev": 1, "now": 1, "lost": [], "new": []}, "metrics: a population that survives")
    eq({k: (v["prev"]["records"], v["prev"]["kept_by_rule"], v["prev"]["fails"], v["now"]["records"]) for k, v in p2["chains"].items()},
       {"X_prl": (2, 0, {f"{PRL}|{BG}": 2}, 0), "X_cx": (2, 0, {f"{CX}|{BG}": 2}, 0)},
       "metrics: chains in P5R's records, checked by the rule (Q1 and Q2), and in this run's")
    ok(all(r["on_disk_matches"] for r in m["storage"].values()), "metrics: every output's sha256 matches the manifest")
    text = report8.render(m)
    need = ("## The VIA table", "## Strata", "## Late withdrawal", "## Gap register", "## Traced statements", "## Storage",
            "## Transmitter classes", "## The TRANSMITTER_SIGN step", "## SIGNED paths through both a cell population and a region",
            "## The context rule: the expression record", "## Paths kept and excluded by the context rule", "## Excluded nodes by tissue",
            "## Populations and regions on SIGNED paths: P5R and this run", "## The synthesis chains and the F5 chain", "(box A14)")
    ok(report8.BEGIN in text and LABEL in text and all(x in text for x in need) and "(box A12)" not in text and "(box A13)" not in text,
       "report: the generated block has every v7 section and v8's: " + ", ".join(x for x in need if x not in text))
    ok(text.index("## The synthesis chains") < text.index("## Storage"), "report: v8's sections before Storage")
    cur = "# T\n\nprose kept\n\n" + text[text.index(report8.BEGIN):]
    ok(report8.render(m, cur).count("prose kept") == 1, "report: prose outside the markers is kept")


def part2(tmp):
    check_expressed()
    check_record()
    check_places()
    check_sequences()
    check_world()
    check_off_equals_v7()
    check_queue(tmp)
    check_carry(tmp)
    check_run_outputs()
    check_report(tmp)


def main():
    tmp = tempfile.mkdtemp(prefix="mm-v8-selftest-")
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
