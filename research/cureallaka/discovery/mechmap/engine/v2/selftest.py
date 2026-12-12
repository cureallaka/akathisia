"""P5y engine v2 self-test on SYNTHETIC graphs (engine/v2/fixtures/; HANDOFF-2026-10-07 T1). No network, no store
read; the registered rules come from registry/vocab-v3.json and templates-v3.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/v2/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 re-runs every check of engine v1's self-test (fixtures/cases-v1.json is a byte copy of engine/fixtures/cases.json)
under v2; an expectation differs from v1's only where engine-x-v2 changes the rule, and the check names the change.
Part 2 (fixtures/cases.json) covers every engine-x-v2 change: repeats and refusals by level, recorded skips and one path
of each class, the bare-node reading and the PROJECTS_TO sign, null results beside the path, the place-split merge, both
clearance flags, every start basis (a GtoPdb-only start with no edge) and the Q3 start signs, and the withdrawal states.
"""
import csv
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import graph2  # noqa: E402,F401  (puts engine v1's modules on the import path)
import report  # noqa: E402
import run  # noqa: E402
import starts as starts_mod  # noqa: E402
from graph import LABEL, load_registry  # noqa: E402
from graph2 import Graph2, Inputs2, classify2, read_bare  # noqa: E402
from levels2 import Levels2  # noqa: E402
from search import Searcher  # noqa: E402  (v1's search, for the place-split contrast)
from search2 import Searcher2, Start2  # noqa: E402
from states2 import withdrawal_starts  # noqa: E402

V1 = json.load(open(os.path.join(HERE, "fixtures", "cases-v1.json"), encoding="utf-8"))
V2 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VOCAB = load_registry("vocab-v3.json")
TEMPL = load_registry("templates-v3.json")
ROUTE_STATES = {"R1-ChEMBL": "TRAVERSE", "R1-UniProt-CA": "TRAVERSE", "R1-SIGNOR": "GATED", "R2": "GATED", "R3": "GATED"}
ROUTE_CODES = {"UCA": ("R1", "uniprot_rest"), "CHEMBL": ("R1", "chembl_rest"), "SIGNOR": ("R1", "signor_getdata"),
               "R2": ("R2", "indra_db_rest"), "R2X": ("R2", "indra_db_rest"), "R3": ("R3", "r3_extract"), "R3N": ("R3", "r3_extract")}
TABLES = ("paths-full.jsonl", "paths-partial.jsonl", "paths-shortcut.jsonl")
FAILED = []
N = [0]


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


def default_sign(rel):
    s = VOCAB["relations"][rel]["sign"]
    return s if s in ("+1", "-1", "0", "STATE_DEPENDENT") else "+1"


def record(c):
    route, tool = ROUTE_CODES[c.get("route", "UCA")]
    return {
        "stmt_id": c["id"], "subject": {"id": c["s"]}, "relation": c["r"], "object": {"id": c["o"]},
        "sign": c.get("sign", default_sign(c["r"])), "mechanism": {"site": c.get("site"), "via": None},
        "context": {"species": c.get("species", "RAT"), "system": "IN_VIVO", "scope": c.get("scope", "NOT_ASSESSED"),
                    "region": c.get("ctx"), "cell_population": c.get("cell"), "compartment": None, "preparation": None},
        "system_state": {"state": c.get("state", "GENERIC"), "regimen": None},
        "timescale": {"onset": "UNKNOWN", "reversal": c.get("rev", "NOT_APPLICABLE")},
        "polarity": c.get("pol", "SUPPORTS"),
        "evidence": {"pmid": "9" + c["id"][-2:].replace("g", "0"), "verification": c.get("ver", "V3")},
        "extraction": {"route": route, "tool": tool},
        "labels": {"claim_type": c.get("claim", "FINDING")}, "side": c.get("side", "B"),
    }


def world(cases, name, cleared=None, gtopdb=None):
    case = cases[name]
    stmts = case["statements"]
    r3 = [c for c in stmts if c.get("route") in ("R3", "R3N")]
    return Inputs2(
        vocab=VOCAB, route_states=ROUTE_STATES,
        r2_admitted={c["id"] for c in stmts if c.get("route") == "R2"},
        r3_gate={c["id"]: ("CLEARED" if c.get("route") == "R3" else "NOT_CLEARED") for c in r3},
        p5x_cleared=set(case.get("cleared_in_pass2", []) if cleared is None else cleared),
        records=[record(c) for c in stmts], entities={e["id"]: e for e in case.get("entities", [])},
        a_seeds=sorted(case.get("a_seeds", [])), bridge=case.get("bridge") or {"c_terms": [], "separability_endpoints": []},
        r3_source={c["id"]: c.get("src", "P3B") for c in r3}, s_answered={c["id"] for c in stmts if c.get("s_ans")},
        ondemand_s=set(case.get("od_s", [])), gtopdb=gtopdb)


def search(cases, name, start, ends, pass_no=1, path_cap=None, hop_cap=None):
    g = Graph2(world(cases, name), pass_no)
    lv = Levels2(VOCAB, TEMPL)
    kw = {} if path_cap is None else {"path_cap": path_cap}
    s = Searcher2(g, lv, ends, hop_cap=hop_cap, **kw)
    return s.paths(start), s, g, lv


def rows(text):
    return [json.loads(line) for line in text.splitlines()]


def all_paths(tracked):
    return [p for t in TABLES for p in rows(tracked[t])]


# ---------------------------------------------------------------- part 1: engine v1's checks under v2
def part1(tmp):
    # ---- the V-B chain D2 -> Gi/o -| AC5 -> cAMP -> PKA -> DARPP-32@T34 -> (ACTIVE_FORM +1) DARPP-32 -| PP1
    (paths, capped), *_ = search(V1, "vb_chain", Start2("QT", "ACUTE", "chembl:T-HAL", 0), {"uniprot:T-PP1"})
    eq(len(paths), 1, "vb chain: one path (the T75 state has no ACTIVE_FORM, so it leads nowhere)")
    p = paths[0]
    eq(p["nodes"], ["chembl:T-HAL", "uniprot:T-D2", "fam:T:GIO", "uniprot:T-AC5", "chebi:T-CAMP", "fam:T:PKA",
                    "uniprot:T-D32@T34:p", "uniprot:T-D32", "uniprot:T-PP1"], "vb chain nodes")
    eq(p["net_sign"], "-1", "vb chain from the antagonist: net sign")
    eq(p["hops"], 7, "vb chain: 8 statements, PHOSPHORYLATES + ACTIVE_FORM count as one hop")
    eq(p["levels"], ["L0", "L1", "L2", "L2", "L2", "L2", "L2", "L2", "L2"], "vb chain levels")
    eq((p["skips"], p["class"], p["missing_levels"]), ([], "PARTIAL", ["L3", "L4"]),
       "vb chain: no skip (v1's full path); v2 classes it PARTIAL, L3 and L4 missing (changes.path_classes)")
    eq(p["label"], LABEL, "path label")
    (paths, _), *_ = search(V1, "vb_chain", Start2("QT", "ACUTE", "uniprot:T-D2", 1), {"uniprot:T-PP1"})
    eq([(x["net_sign"], x["hops"]) for x in paths], [("+1", 6)], "vb chain from D2: D2 activity raises PP1 activity")

    # ---- levels: order, a refused decrease, the place rule; the L3 repeat is now allowed (changes.repeats)
    ends = {"construct:T-C1", "uniprot:T-END2", "var:uniprot:T-Z|CL:T-POP|activity", "var:chebi:T-DA|UBERON:T-REG2|level",
            "var:uniprot:T-Q|CL:T-POP|level"}
    (paths, _), *_ = search(V1, "levels", Start2("QT", "ACUTE", "chembl:T-DRUG", 0), ends)
    eq(sorted({x["end"] for x in paths}), ["construct:T-C1", "var:uniprot:T-Z|CL:T-POP|activity"],
       "levels: decrease (L3>L2), place change without a projection relation and a statement whose context place differs "
       "from the var place refused; the L3>L3 repeat to T-Z now allowed (changes.repeats)")
    full = [x for x in paths if x["class"] == "FULL"]
    eq(len(full), 1, "levels: one FULL path")
    eq(full[0]["levels"], ["L0", "L1", "L2", "L3", "L4", "L5", "L6"], "levels: FULL path climbs L0..L6 (EXCITES changes place)")
    eq(sorted((x["class"], tuple(x["skips"])) for x in paths if x["class"] != "FULL"),
       [("PARTIAL", ()), ("PARTIAL", ("L0>L4",)), ("SHORTCUT", ("L0>L6",))],
       "levels: v1's two SHORTCUT paths are PARTIAL (L0>L4) and SHORTCUT (L0>L6) in v2; the repeat path to T-Z is PARTIAL")

    # ---- family rule
    fends = {"uniprot:T-E1", "uniprot:T-E2", "uniprot:T-E3"}
    (paths, _), *_ = search(V1, "family", Start2("QT", "ACUTE", "chembl:T-D", 0), fends)
    eq(sorted(x["end"] for x in paths), ["uniprot:T-E1", "uniprot:T-E2", "uniprot:T-E3"], "family -> each member")
    eq(sorted(s["kind"] for x in paths for s in x["steps"] if s["kind"].startswith("FAMILY")), ["FAMILY_DOWN", "FAMILY_DOWN"],
       "family -> member steps recorded")
    (paths, _), *_ = search(V1, "family", Start2("QT", "ACUTE", "chembl:T-DD", 0), fends)
    eq(sorted(x["end"] for x in paths), ["uniprot:T-E1", "uniprot:T-E3"], "member -> family allowed; member -> family -> sibling refused")
    up = [x for x in paths if x["end"] == "uniprot:T-E3"][0]
    eq((up["hops"], [s["kind"] for s in up["steps"]]), (2, ["STATEMENT", "FAMILY_UP", "STATEMENT"]), "family step: no hop, sign +1")

    # ---- states (P4)
    sends = {"uniprot:T-" + x for x in ("ACU", "ADA", "NAI", "GEN", "LW", "EW")}
    for st, exp in (("ACUTE", ["ACU", "GEN", "NAI"]), ("ADAPTED", ["ADA", "GEN", "NAI"])):
        (paths, _), *_ = search(V1, "states", Start2("QT", st, "chembl:T-A", 0), sends)
        eq(sorted(x["end"][len("uniprot:T-"):] for x in paths if not x["skips"]), exp, f"state rule {st}")
    g = Graph2(world(V1, "states"), 2)
    lv = Levels2(VOCAB, TEMPL)
    lasting, unknown, other = withdrawal_starts(g, ["chembl:T-A"])
    eq([(e.stmt_id, obj, s) for e, obj, s in lasting], [("S-st-08", "uniprot:T-R1", "+1")], "LATE_WITHDRAWAL start from a MONTHS_PLUS adaptation")
    eq([e.stmt_id for e in unknown], ["S-st-09"], "UNKNOWN reversal starts no path (gap register)")
    eq([e.stmt_id for e in other], ["S-st-10"], "a reversal within weeks starts no path")
    e0, obj, sgn = lasting[0]
    ws = Start2("Q2", "LATE_WITHDRAWAL", obj, lv.level_reached(obj, e0, "DRUG"), None, e0, sgn)
    paths, _ = Searcher2(g, lv, sends).paths(ws)
    eq(sorted(x["end"][len("uniprot:T-"):] for x in paths), ["GEN", "LW"], "LATE_WITHDRAWAL path uses LATE_WITHDRAWAL and GENERIC only")
    eq({(x["origin_stmt_id"], x["steps"][0]["kind"], x["net_sign"]) for x in paths}, {("S-st-08", "ADAPTATION", "+1")},
       "LATE_WITHDRAWAL path carries its adaptation and the adaptation's sign")
    (paths, _), *_ = search(V1, "states", Start2("Q2", "EARLY_WITHDRAWAL", "chembl:T-A", 0), sends)
    eq(paths, [], "EARLY_WITHDRAWAL (new in v2): the drug's direct actions (GENERIC, ADAPTED) are absent, so T-EW is not reached")

    # ---- signs: STATE_DEPENDENT, UNKNOWN, 0; parallel statements; FORMS_COMPLEX both ways
    pends = {"uniprot:T-PE", "uniprot:T-PZ", "uniprot:T-PU"}
    (paths, _), *_ = search(V1, "signs", Start2("QT", "ACUTE", "chembl:T-P", 0), pends)
    eq({x["net_sign"] for x in paths}, {"UNKNOWN"}, "a partial agonist's STATE_DEPENDENT sign is UNKNOWN (no tone variable)")
    (paths, _), *_ = search(V1, "signs", Start2("QT", "ACUTE", "uniprot:T-PR", 1), pends)
    got = sorted((x["end"], x["net_sign"], tuple(x["stmt_ids"])) for x in paths)
    eq(got, [("uniprot:T-PE", "+1", ("S-sg-02", "S-sg-06")), ("uniprot:T-PE", "-1", ("S-sg-07",)),
             ("uniprot:T-PU", "UNKNOWN", ("S-sg-05",)), ("uniprot:T-PZ", "0", ("S-sg-03", "S-sg-04"))],
       "parallel same-sign statements merge into one path; opposite signs do not; UNKNOWN and 0 propagate; FORMS_COMPLEX reversed")

    # ---- hop cap and path cap
    (paths, _), *_ = search(V1, "hops", Start2("QT", "ACUTE", "uniprot:T-H0", 2), {"uniprot:T-H8"})
    eq([x["hops"] for x in paths], [8], "hop cap: 8 hops allowed")
    (paths, _), *_ = search(V1, "hops", Start2("QT", "ACUTE", "uniprot:T-H0", 2), {"uniprot:T-H9"})
    eq(paths, [], "hop cap: 9 hops refused")
    (paths, capped), *_ = search(V1, "pathcap", Start2("QT", "ACUTE", "uniprot:T-A0", 2), {"uniprot:T-G0"})
    eq((len(paths), capped), (8, False), "path cap: 8 paths under the cap")
    (paths, capped), *_ = search(V1, "pathcap", Start2("QT", "ACUTE", "uniprot:T-A0", 2), {"uniprot:T-G0"}, path_cap=5)
    eq((len(paths), capped), (5, True), "path cap: stops at the cap and records it")

    # ---- classification (P2), scope rule, pass 2 dropping uncleared statements
    case = V1["classify"]
    exp1 = dict(case["expect_pass1"], **{"S-cl-06": "COUNTER", "S-cl-09": "CLEARED"})
    for pass_no, expd in ((1, exp1), (2, case["expect_pass2"])):
        inp = world(V1, "classify")
        got = {}
        for c in case["statements"]:
            if c["id"] in expd:
                adm, reason, _ = classify2(read_bare(record(c))[0], inp, pass_no)
                got[c["id"]] = adm or reason
        eq(got, expd, f"classification, pass {pass_no} (v2: the cleared NULL_RESULT is counter-evidence, changes.null_results; "
                      "the bare PROJECTS_TO statement is read as activity, changes.bare_nodes)")

    # ---- the run: starts, queue order, pass 2, outputs, labels, --check
    tracked1, work1, res1 = run.pass1_outputs(world(V1, "run"), TEMPL)
    q = json.loads(tracked1["queue.json"])
    eq([(r["stmt_id"], r["candidate_paths"]) for r in q["queue"]], [("S-rn-g3", 3), ("S-rn-g4", 3), ("S-rn-g2", 2), ("S-rn-g1", 1)],
       "queue: GATED statements on candidate paths, by path count then stmt_id")
    eq({k: sorted(v) for k, v in res1["drugs"].items()}, {"Q1": ["chembl:T-Q1"], "Q3": ["chembl:T-Q3"]}, "starts: Q1 drugs and Q3 ligands")
    saved = run.QUEUE_CAP
    run.QUEUE_CAP = 2
    eq([r["stmt_id"] for r in run.queue_doc(res1)["queue"]], ["S-rn-g3", "S-rn-g4"], "queue: at most the cap")
    run.QUEUE_CAP = saved
    qpath = os.path.join(tmp, "quarantine.jsonl")
    with open(qpath, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(json.dumps(r) + "\n" for r in V1["run"]["quarantine"]))
    tracked2, res2 = run.pass2_outputs(world(V1, "run"), TEMPL, quarantine=qpath)
    full, partial, short = (rows(tracked2[t]) for t in TABLES)
    eq(sorted((x["question"], x["start"]) for x in full), [("Q1", "chembl:T-Q1"), ("Q3", "chembl:T-Q3"), ("Q3", "uniprot:P29274")],
       "pass 2 FULL paths")
    eq((sorted(x["net_sign"] for x in short if x["question"] == "Q1"), partial), (["+1", "-1"], []),
       "pass 2 SHORTCUT paths (opposite signs apart); no PARTIAL path in this world")
    q1 = [x for x in full if x["question"] == "Q1"][0]
    ok("S-rn-g4" not in q1["stmt_ids"] and "S-rn-g3" in q1["stmt_ids"], "pass 2 drops the uncleared parallel statement, keeps the cleared one")
    eq((q1["net_sign"], q1["levels"][-1], q1["weakest_link"]["verification"]), ("+1", "L6", "V3"), "pass 2 Q1 FULL path")
    eq(json.loads(tracked2["ambiguity.json"])["SHORTCUT"], [{"question": "Q1", "state": "ACUTE", "start": "chembl:T-Q1",
       "end": "construct:T-C2", "net_signs": {"+1": 1, "-1": 1}}], "ambiguity: a start-end pair reached with opposite signs")
    conv = json.loads(tracked2["convergence.json"])
    eq([r["node"] for r in conv["FULL"]], ["chebi:T-CAMP2", "construct:T-C1", "uniprot:T-AC", "var:chebi:T-GABA|UBERON:T-GP|release",
       "var:chebi:T-MOT|whole-organism|level", "var:uniprot:T-AC|CL:T-POP|activity"], "convergence: nodes shared by Q1 and Q3 paths")
    gaps = rows(tracked2["gap-register.jsonl"])
    kinds = {r["kind"] for r in gaps}
    ok({"ADAPTATION_REVERSAL_UNKNOWN", "LEVEL", "NO_START", "UNMAPPED_READOUT", "SKIPPED_TRANSITION"} <= kinds, f"gap register row kinds: {sorted(kinds)}")
    eq([(r["stmt_id"], r["of_q1_drug"]) for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"], [("S-rn-10", True)],
       "gap register: the Q1 drug's adaptation with UNKNOWN reversal")
    ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
    eq([(r["phrase"], r["records"], r["sides"], r["pmids"]) for r in ur], [("locomotor activity", 2, {"OBJECT": 1, "SUBJECT": 1}, ["1", "2"])],
       "gap register: unmapped readout phrases, normalised, other quarantine reasons ignored")
    q2 = [r for r in gaps if r["kind"] == "LEVEL" and r["question"] == "Q2" and r["state"] == "ADAPTED"][0]
    eq((q2["furthest_level_stepwise"], q2["missing_transition"], q2["furthest_level_with_skips"]), ("L2", "L2>L3", "L5"),
       "gap register: furthest level by steps that skip nothing, the missing transition, and with skips")
    eq([(r["question"], r["state"], r["class"], r["transition"], r["paths"]) for r in gaps if r["kind"] == "SKIPPED_TRANSITION"],
       [("Q1", "ACUTE", "SHORTCUT", "L0>L6", 2)], "gap register: skipped transitions by question, state and class")
    for name, text in list(tracked1.items()) + list(tracked2.items()):
        if name.endswith(".jsonl"):
            ok(all(json.loads(line)["label"] == LABEL for line in text.splitlines()), f"label on every row of {name}")
        else:
            eq(json.loads(text)["label"], LABEL, f"label of {name}")
    base = os.path.join(tmp, "runs")
    run.write_all(tracked1, base)
    run.write_all(tracked2, base)
    again1 = run.pass1_outputs(world(V1, "run"), TEMPL)[0]
    again2 = run.pass2_outputs(world(V1, "run"), TEMPL, quarantine=qpath)[0]
    eq(run.compare({**again1, **again2}, base), [], "--check: outputs regenerate byte for byte")
    with open(os.path.join(base, "paths-full.jsonl"), "a", encoding="utf-8", newline="\n") as f:
        f.write("\n")
    eq(run.compare(again2, base), ["paths-full.jsonl"], "--check: a changed output is reported stale")
    run.write_all(tracked2, base)
    m = report.metrics(base=base, inp=world(V1, "run"))
    eq(m["label"], LABEL, "label of metrics.json")
    eq({r["construct"]: r["usable_c_terms"] for r in m["interpretation"]},
       {"construct:T-C1": ["c:T-TERM M1"], "construct:T-C2": [], "construct:T-SEP": ["separability endpoint (G1)"]},
       "interpretation: constructs beside usable C-terms only")
    eq((m["pass2"]["paths"]["FULL"], m["pass2"]["paths"]["SHORTCUT"]), ({"Q1|ACUTE": 1, "Q3|ACUTE": 2}, {"Q1|ACUTE": 2}),
       "metrics: paths per question, state and class")
    text = report.render(m)
    ok(report.BEGIN in text and report.END in text and LABEL in text, "report: generated block with the label")
    eq(report.render(m, "# t\n\nprose above\n" + text[text.index(report.BEGIN):] + "prose below\n").count("prose"), 2,
       "report: prose outside the markers is kept")


# ---------------------------------------------------------------- part 2: the engine-x-v2 changes
def write_gtopdb(case, d):
    os.makedirs(d, exist_ok=True)
    for name, key in (("interactions.csv", "interactions"), ("ligand_id_mapping.csv", "mapping")):
        with open(os.path.join(d, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow([case["preamble"]])
            w.writerows(case[key])


def part2(tmp):
    lv = Levels2(VOCAB, TEMPL)
    # ---- repeats at L2, L3 and L4; refused at L1, L5 and L6; a refused decrease (changes.repeats)
    pairs = ((1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (3, 2), (0, 4), (2, 3))
    eq([lv.transition(a, b) for a, b in pairs], ["REPEAT", "OK", "OK", "OK", "REPEAT", "REPEAT", "DECREASE", "SKIP", "OK"],
       "transitions: L2-L4 repeat; L1, L5 and L6 never; levels never decrease; a skip is allowed")
    ends = {"construct:T-K", "construct:T-K2", "construct:T-K3", "uniprot:T-P9"}
    (paths, _), *_ = search(V2, "v2_levels", Start2("QT", "ACUTE", "chembl:T-D", 0), ends)
    eq(sorted(x["class"] for x in paths), ["FULL", "PARTIAL", "SHORTCUT"], "one path of each class")
    eq(sorted({x["end"] for x in paths}), ["construct:T-K"], "the L3>L2 step to T-P9 (a decrease) is refused")
    by = {x["class"]: x for x in paths}
    f = by["FULL"]
    eq(f["levels"], ["L0", "L1", "L2", "L2", "L3", "L3", "L4", "L4", "L6"], "FULL path repeats at L2, L3 and L4")
    eq([s["transition"] for s in f["steps"]], ["NEXT", "NEXT", "REPEAT", "NEXT", "REPEAT", "NEXT", "REPEAT", "SKIP"], "step transitions")
    eq((f["hops"], f["skips"], f["skipped_levels"], f["missing_levels"]), (8, ["L4>L6"], ["L5"], []),
       "FULL: L5 is optional, and its skip is still recorded")
    pp = by["PARTIAL"]
    eq((pp["nodes"][1], pp["skips"], pp["skipped_levels"], pp["missing_levels"]),
       ("var:chebi:T-G|UBERON:T-U1|release", ["L0>L4", "L4>L6"], ["L1", "L2", "L3", "L5"], ["L1", "L2", "L3"]),
       "PARTIAL: skips recorded, missing levels listed")
    sc = by["SHORTCUT"]
    eq((sc["nodes"], sc["skips"], sc["missing_levels"]), (["chembl:T-D", "construct:T-K"], ["L0>L6"], []),
       "SHORTCUT: nothing between the start and the construct")
    (paths, _), *_ = search(V2, "v2_levels", Start2("QT", "ACUTE", "var:chebi:T-M|whole-organism|level", 5), ends)
    eq([x["end"] for x in paths], ["construct:T-K3"], "an L5>L5 repeat is refused (T-K2 lies behind one)")

    # ---- bare nodes read as activity; PROJECTS_TO gives sign UNKNOWN (changes.bare_nodes)
    inp = world(V2, "v2_bare")
    g = Graph2(inp, 2)
    eq(dict(g.bare_read), {"CLEARED|subject+object": 1, "CLEARED|subject": 2},
       "bare-node reading: PROJECTS_TO at both ends; EXCITES and INHIBITS_FIRING as subject")
    eq(g.excluded["UNLEVELLED_NODE"], 3, "any other statement touching a bare node stays UNLEVELLED_NODE")
    eq(inp.records[0]["subject"]["id"], "UBERON:T-STR", "the store record is never changed")
    s = Searcher2(g, lv, {"construct:T-K"})
    paths, _ = s.paths(Start2("QT", "ACUTE", "var:UBERON:T-STR|UBERON:T-STR|activity", 4))
    eq([(x["nodes"][1], x["levels"], x["steps"][0]["sign"], x["net_sign"]) for x in paths],
       [("var:UBERON:T-GPE|UBERON:T-GPE|activity", ["L4", "L4", "L4", "L6"], "UNKNOWN", "UNKNOWN")],
       "a bare region read as its own activity (L4); the PROJECTS_TO step's sign is UNKNOWN, so is the path's")
    paths, _ = s.paths(Start2("QT", "ACUTE", "var:CL:T-CELL|CL:T-CELL|activity", 3))
    eq([(x["levels"], x["net_sign"]) for x in paths], [(["L3", "L4", "L6"], "+1")], "a bare cell population read as its own activity (L3)")

    # ---- a null result is never an edge and is listed beside the matching step (changes.null_results)
    tracked, res = run.pass2_outputs(world(V2, "v2_null"), TEMPL)
    q1 = [x for x in all_paths(tracked) if x["question"] == "Q1"]
    eq([x["nodes"] for x in q1], [["chembl:T-N", "uniprot:P14416", "uniprot:T-E", "construct:T-K"]], "a null result is never an edge: no path through T-F")
    eq([(c["stmt_id"], c["polarity"], c["state"]) for c in q1[0]["steps"][1]["counter_evidence"]],
       [("S-nu-03", "NULL_RESULT", "GENERIC"), ("S-nu-04", "MIXED", "ADAPTED")],
       "counter-evidence beside the matching step (cleared, same two nodes in the same direction, any state)")
    eq(q1[0]["counter_evidence_stmt_ids"], ["S-nu-03", "S-nu-04"], "the path lists its counter-evidence")
    g = res["graph"]
    eq((g.admission_counts.get("COUNTER"), g.excluded["POLARITY"]), (5, 1), "cleared statements of other polarities are counter-evidence; the uncleared one is excluded")
    eq([(r["stmt_id"], r["polarity"]) for r in rows(tracked["gap-register.jsonl"]) if r["kind"] == "COUNTER_INTO_CONSTRUCT"],
       [("S-nu-09", "NULL_RESULT")], "the gap register lists the cleared null result into a construct")

    # ---- P5x's place-split case merged into one path (changes.parallel_merge)
    ends = {"construct:T-LH", "construct:T-LH2"}
    (paths, _), s, g, _ = search(V2, "v2_merge", Start2("Q1", "ACUTE", "chembl:T-H", 0), ends)
    eq(sorted((x["end"], x["net_sign"], x["stmt_ids"], x["steps"][0]["context_places"]) for x in paths),
       [("construct:T-LH", "+1", ["S-mg-04"], []), ("construct:T-LH", "-1", ["S-mg-01", "S-mg-02", "S-mg-03"], ["CL:T-MSN", "UBERON:T-STR"]),
        ("construct:T-LH2", "-1", ["S-mg-05", "S-mg-06", "S-mg-07"], [])],
       "one path per node sequence and step signs, listing every parallel statement and context place; opposite signs apart")
    lh2 = [x for x in paths if x["end"] == "construct:T-LH2"][0]
    eq((lh2["levels"], lh2["class"], lh2["steps"][0]["stmt_ids"]), (["L0", "L1", "L6"], "PARTIAL", ["S-mg-05", "S-mg-06"]),
       "merged levels: the drug-target statement makes T-D2 L1, although its parallel statement alone would make it L2")
    v1_rows, _ = Searcher(g, lv, ends).paths(Start2("Q1", "ACUTE", "chembl:T-H", 0))
    eq(sum(1 for x in v1_rows if x["end"] == "construct:T-LH" and x["net_sign"] == "-1"), 3, "contrast: v1's search splits them by place")

    # ---- both clearance flags (inputs.clearance_flag)
    (paths, _), s, g, _ = search(V2, "v2_flags", Start2("Q1", "ACUTE", "chembl:T-D", 0), {"construct:T-K"}, pass_no=2)
    eq(dict(sorted(g.flag.items())), {"S-fl-01": "TRAVERSE", "S-fl-02": "CLEARED_J1_J2", "S-fl-03": "CLEARED_J1_S", "S-fl-04": "CLEARED_J1_S",
                                      "S-fl-05": "CLEARED_J1_J2", "S-fl-06": "CLEARED_J1_J2", "S-fl-07": "CLEARED_J1_S",
                                      "S-fl-08": "CLEARED_J1_J2", "S-fl-09": "CLEARED_J1_J2"},
       "flags: gate source P3B_S or an S answer give CLEARED_J1_S; P3B and P3A give CLEARED_J1_J2; on-demand by the verdict's S answer")
    eq(sorted((x["nodes"][2], len(x["nodes"]), x["rests_on_cleared_j1_s"]) for x in paths),
       [("uniprot:T-E", 4, False), ("uniprot:T-E", 5, True), ("uniprot:T-G", 4, False), ("uniprot:T-H", 4, True)],
       "paths resting on a CLEARED_J1_S statement")
    five = [x for x in paths if len(x["nodes"]) == 5][0]
    eq([st["flags"] for st in five["steps"]], [{"S-fl-01": "TRAVERSE"}, {"S-fl-02": "CLEARED_J1_J2"}, {"S-fl-03": "CLEARED_J1_S"},
                                               {"S-fl-04": "CLEARED_J1_S"}], "each statement's flag on its step")
    g1 = Graph2(world(V2, "v2_flags"), 1)
    eq((g1.flag["S-fl-06"], g1.flag["S-fl-07"]), ("GATED", "GATED"), "pass 1: statements not yet judged are GATED")

    # ---- start bases, a GtoPdb-only start with no edge, Q3 start signs (starts)
    gdir = os.path.join(tmp, "gtopdb")
    write_gtopdb(V2["v2_starts"]["gtopdb"], gdir)
    gt = starts_mod.load_gtopdb(gdir)
    tracked1, _, res1 = run.pass1_outputs(world(V2, "v2_starts", gtopdb=gt), TEMPL)
    sd = json.loads(tracked1["starts.json"])
    c = "chembl:CHEMBL990000"
    eq({(r["question"], r["start"]): (r["basis"], r["start_sign"]) for r in sd["starts"] if r["state"] == "ACUTE"},
       {("Q1", c + "01"): (["A_SEED"], None), ("Q1", c + "02"): (["CHEMBL_MECHANISM"], None), ("Q1", c + "03"): (["GTOPDB_ACTION"], None),
        ("Q1", c + "12"): (["GTOPDB_ACTION"], None), ("Q3", "uniprot:P29274"): (["TARGET"], None),
        ("Q3", c + "04"): (["CHEMBL_MECHANISM"], "+1"), ("Q3", c + "05"): (["CHEMBL_MECHANISM"], "-1"),
        ("Q3", c + "06"): (["GTOPDB_ACTION"], "-1"), ("Q3", c + "09"): (["CHEMBL_MECHANISM", "GTOPDB_ACTION"], "UNKNOWN"),
        ("Q3", c + "11"): (["CHEMBL_MECHANISM"], "UNKNOWN")},
       "start bases (A_SEED = v1's rule, any route; no start from a rat interaction, an agonist at DRD2 or a ligand absent from "
       "the statements) and Q3 start signs (+1 agonist, -1 antagonist or inverse agonist, UNKNOWN when mixed or not an action)")
    eq((sd["counts"]["Q1|ACUTE"], sd["counts"]["Q2|EARLY_WITHDRAWAL"]["starts"]),
       ({"A_SEED": 1, "CHEMBL_MECHANISM": 1, "GTOPDB_ACTION": 2, "starts": 4}, 4), "starts by basis; the Q1 drugs start Q2")
    eq((sd["attribution"], sorted(sd["gtopdb"]["files"]), sorted(len(v["sha256"]) for v in sd["gtopdb"]["files"].values())),
       (starts_mod.ATTRIBUTION, ["interactions.csv", "ligand_id_mapping.csv"], [64, 64]), "starts.json: attribution and each file's sha256")
    ok(not [e for e in res1["graph"].edges_from(c + "03") if e.dst == "uniprot:P14416"], "GtoPdb adds no edge")
    tracked2, _ = run.pass2_outputs(world(V2, "v2_starts", gtopdb=gt), TEMPL)
    gp = [x for x in all_paths(tracked2) if x["start"] == c + "03" and x["state"] == "ACUTE"]
    eq([(x["nodes"], x["class"], x["start_basis"]) for x in gp],
       [([c + "03", "var:chebi:T-DA|UBERON:T-STR|release", "construct:T-K"], "PARTIAL", ["GTOPDB_ACTION"])],
       "a GtoPdb-only start reaches the map through its own statements")

    # ---- EARLY_WITHDRAWAL without the drug's direct actions; LATE_WITHDRAWAL; UNKNOWN reversal (starts.Q2)
    tracked, res = run.pass2_outputs(world(V2, "v2_withdrawal"), TEMPL)
    allp = all_paths(tracked)
    eq([(x["nodes"], x["stmt_ids"], x["class"]) for x in allp if x["state"] == "EARLY_WITHDRAWAL"],
       [(["chembl:T-W", "var:chebi:T-DA|UBERON:T-STR|release", "construct:T-K"], ["S-wd-02", "S-wd-05"], "PARTIAL")],
       "EARLY_WITHDRAWAL: the first step is the drug's EARLY_WITHDRAWAL statement; its direct action at DRD2 is absent")
    eq(sorted(x["stmt_ids"] for x in allp if x["question"] == "Q1"), [["S-wd-01", "S-wd-03", "S-wd-04"], ["S-wd-05", "S-wd-11"]],
       "ACUTE paths use the direct action and the ACUTE statement, never the EARLY_WITHDRAWAL one")
    eq([(x["nodes"], x["origin_stmt_id"], x["steps"][0]["kind"], x["steps"][0]["transition"], x["net_sign"], x["start_level"],
         x["class"], x["missing_levels"]) for x in allp if x["state"] == "LATE_WITHDRAWAL"],
       [(["uniprot:T-UP", "var:uniprot:T-UP|CL:T-MSN|activity", "construct:T-K"], "S-wd-06", "ADAPTATION", "START", "+1", "L2",
         "PARTIAL", ["L4"])], "LATE_WITHDRAWAL from a MONTHS_PLUS adaptation, with its sign; from L2 it needs L3 and L4")
    eq(sorted(st.node for st in res["starts"] if st.state == "LATE_WITHDRAWAL"), ["uniprot:T-UP"], "WEEKS and UNKNOWN reversals start nothing")
    gaps = rows(tracked["gap-register.jsonl"])
    eq([(r["stmt_id"], r["of_q1_drug"]) for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"], [("S-wd-09", True)],
       "an UNKNOWN reversal goes to the gap register")
    ok(not [r for r in gaps if r["kind"] == "NO_START"], "a LATE_WITHDRAWAL start exists, so no NO_START row")


def main():
    tmp = tempfile.mkdtemp(prefix="p5y-selftest-")
    try:
        part1(tmp)
        part2(tmp)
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
