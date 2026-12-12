"""P5x engine self-test on SYNTHETIC graphs (engine/fixtures/cases.json; HANDOFF-2026-10-06c T1). No network, no
store read; the registered rules come from registry/vocab-v3.json and templates-v3.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/selftest.py      # -> "selftest PASS", else the failed checks and exit 1
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import report  # noqa: E402
import run  # noqa: E402
from graph import LABEL, Graph, Inputs, classify, load_registry  # noqa: E402
from levels import Levels  # noqa: E402
from search import Searcher, Start  # noqa: E402
from states import withdrawal_starts  # noqa: E402

CASES = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VOCAB = load_registry("vocab-v3.json")
TEMPL = load_registry("templates-v3.json")
ROUTE_STATES = {"R1-ChEMBL": "TRAVERSE", "R1-UniProt-CA": "TRAVERSE", "R1-SIGNOR": "GATED", "R2": "GATED", "R3": "GATED"}
ROUTE_CODES = {"UCA": ("R1", "uniprot_rest"), "CHEMBL": ("R1", "chembl_rest"), "SIGNOR": ("R1", "signor_getdata"),
               "R2": ("R2", "indra_db_rest"), "R2X": ("R2", "indra_db_rest"), "R3": ("R3", "r3_extract"), "R3N": ("R3", "r3_extract")}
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
                    "region": c.get("ctx"), "cell_population": None, "compartment": None, "preparation": None},
        "system_state": {"state": c.get("state", "GENERIC"), "regimen": None},
        "timescale": {"onset": "UNKNOWN", "reversal": c.get("rev", "NOT_APPLICABLE")},
        "polarity": c.get("pol", "SUPPORTS"),
        "evidence": {"pmid": "9" + c["id"][-2:].replace("g", "0"), "verification": c.get("ver", "V3")},
        "extraction": {"route": route, "tool": tool},
        "labels": {"claim_type": c.get("claim", "FINDING")}, "side": c.get("side", "B"),
    }


def world(name, cleared=None):
    case = CASES[name]
    stmts = case["statements"]
    return Inputs(
        vocab=VOCAB, route_states=ROUTE_STATES,
        r2_admitted={c["id"] for c in stmts if c.get("route") == "R2"},
        r3_gate={c["id"]: ("CLEARED" if c.get("route") == "R3" else "NOT_CLEARED") for c in stmts if c.get("route") in ("R3", "R3N")},
        p5x_cleared=set(case.get("cleared_in_pass2", []) if cleared is None else cleared),
        records=[record(c) for c in stmts], entities={e["id"]: e for e in case.get("entities", [])},
        a_seeds=sorted(case.get("a_seeds", [])), bridge=case.get("bridge") or {"c_terms": [], "separability_endpoints": []})


def search(name, start, ends, pass_no=1, path_cap=None, hop_cap=None):
    g = Graph(world(name), pass_no)
    lv = Levels(VOCAB, TEMPL)
    kw = {} if path_cap is None else {"path_cap": path_cap}
    s = Searcher(g, lv, ends, hop_cap=hop_cap, **kw)
    return s.paths(start), s, g, lv


def main():
    # ---- the V-B chain D2 -> Gi/o -| AC5 -> cAMP -> PKA -> DARPP-32@T34 -> (ACTIVE_FORM +1) DARPP-32 -| PP1
    (paths, capped), *_ = search("vb_chain", Start("QT", "ACUTE", "chembl:T-HAL", 0), {"uniprot:T-PP1"})
    eq(len(paths), 1, "vb chain: one path (the T75 state has no ACTIVE_FORM, so it leads nowhere)")
    p = paths[0]
    eq(p["nodes"], ["chembl:T-HAL", "uniprot:T-D2", "fam:T:GIO", "uniprot:T-AC5", "chebi:T-CAMP", "fam:T:PKA",
                    "uniprot:T-D32@T34:p", "uniprot:T-D32", "uniprot:T-PP1"], "vb chain nodes")
    eq(p["net_sign"], "-1", "vb chain from the antagonist: net sign")
    eq(p["hops"], 7, "vb chain: 8 statements, PHOSPHORYLATES + ACTIVE_FORM count as one hop")
    eq(p["levels"], ["L0", "L1", "L2", "L2", "L2", "L2", "L2", "L2", "L2"], "vb chain levels")
    eq(p["shortcut"], False, "vb chain is a full path")
    eq(p["label"], LABEL, "path label")
    (paths, _), *_ = search("vb_chain", Start("QT", "ACUTE", "uniprot:T-D2", 1), {"uniprot:T-PP1"})
    eq([(x["net_sign"], x["hops"]) for x in paths], [("+1", 6)], "vb chain from D2: D2 activity raises PP1 activity")

    # ---- levels: order, a refused decrease, a refused repeat, SHORTCUTs, the place rule
    ends = {"construct:T-C1", "uniprot:T-END2", "var:uniprot:T-Z|CL:T-POP|activity", "var:chebi:T-DA|UBERON:T-REG2|level",
            "var:uniprot:T-Q|CL:T-POP|level"}
    (paths, _), *_ = search("levels", Start("QT", "ACUTE", "chembl:T-DRUG", 0), ends)
    eq(sorted({x["end"] for x in paths}), ["construct:T-C1"], "levels: decrease (L3>L2), repeat (L3>L3), place change "
       "without a projection relation and a statement whose context place differs from the var place all refused")
    full = [x for x in paths if not x["shortcut"]]
    short = [x for x in paths if x["shortcut"]]
    eq(len(full), 1, "levels: one full path")
    eq(full[0]["levels"], ["L0", "L1", "L2", "L3", "L4", "L5", "L6"], "levels: full path climbs L0..L6 (EXCITES changes place)")
    eq(sorted(tuple(x["skips"]) for x in short), [("L0>L4",), ("L0>L6",)], "levels: two SHORTCUT paths with their skips")

    # ---- family rule
    fends = {"uniprot:T-E1", "uniprot:T-E2", "uniprot:T-E3"}
    (paths, _), *_ = search("family", Start("QT", "ACUTE", "chembl:T-D", 0), fends)
    eq(sorted(x["end"] for x in paths), ["uniprot:T-E1", "uniprot:T-E2", "uniprot:T-E3"], "family -> each member")
    eq(sorted(s["kind"] for x in paths for s in x["steps"] if s["kind"].startswith("FAMILY")), ["FAMILY_DOWN", "FAMILY_DOWN"],
       "family -> member steps recorded")
    (paths, _), *_ = search("family", Start("QT", "ACUTE", "chembl:T-DD", 0), fends)
    eq(sorted(x["end"] for x in paths), ["uniprot:T-E1", "uniprot:T-E3"], "member -> family allowed; member -> family -> sibling refused")
    up = [x for x in paths if x["end"] == "uniprot:T-E3"][0]
    eq((up["hops"], [s["kind"] for s in up["steps"]]), (2, ["STATEMENT", "FAMILY_UP", "STATEMENT"]), "family step: no hop, sign +1")

    # ---- states (P4)
    sends = {"uniprot:T-" + x for x in ("ACU", "ADA", "NAI", "GEN", "LW", "EW")}
    for st, exp in (("ACUTE", ["ACU", "GEN", "NAI"]), ("ADAPTED", ["ADA", "GEN", "NAI"])):
        (paths, _), *_ = search("states", Start("QT", st, "chembl:T-A", 0), sends)
        eq(sorted(x["end"][len("uniprot:T-"):] for x in paths if not x["shortcut"]), exp, f"state rule {st}")
    g = Graph(world("states"), 2)
    lv = Levels(VOCAB, TEMPL)
    lasting, unknown, other = withdrawal_starts(g, ["chembl:T-A"])
    eq([(e.stmt_id, obj, s) for e, obj, s in lasting], [("S-st-08", "uniprot:T-R1", "+1")], "LATE_WITHDRAWAL start from a MONTHS_PLUS adaptation")
    eq([e.stmt_id for e in unknown], ["S-st-09"], "UNKNOWN reversal starts no path (gap register)")
    eq([e.stmt_id for e in other], ["S-st-10"], "a reversal within weeks starts no path")
    e0, obj, sgn = lasting[0]
    ws = Start("Q2", "LATE_WITHDRAWAL", obj, lv.level_reached(obj, e0, "DRUG"), None, e0, sgn)
    paths, _ = Searcher(g, lv, sends).paths(ws)
    eq(sorted(x["end"][len("uniprot:T-"):] for x in paths), ["GEN", "LW"], "LATE_WITHDRAWAL path uses LATE_WITHDRAWAL and GENERIC only")
    eq({(x["origin_stmt_id"], x["steps"][0]["kind"], x["net_sign"]) for x in paths}, {("S-st-08", "ADAPTATION", "+1")},
       "LATE_WITHDRAWAL path carries its adaptation and the adaptation's sign")

    # ---- signs: STATE_DEPENDENT, UNKNOWN, 0; parallel statements; FORMS_COMPLEX both ways
    pends = {"uniprot:T-PE", "uniprot:T-PZ", "uniprot:T-PU"}
    (paths, _), *_ = search("signs", Start("QT", "ACUTE", "chembl:T-P", 0), pends)
    eq({x["net_sign"] for x in paths}, {"UNKNOWN"}, "a partial agonist's STATE_DEPENDENT sign is UNKNOWN (no tone variable)")
    (paths, _), *_ = search("signs", Start("QT", "ACUTE", "uniprot:T-PR", 1), pends)
    got = sorted((x["end"], x["net_sign"], tuple(x["stmt_ids"])) for x in paths)
    eq(got, [("uniprot:T-PE", "+1", ("S-sg-02", "S-sg-06")), ("uniprot:T-PE", "-1", ("S-sg-07",)),
             ("uniprot:T-PU", "UNKNOWN", ("S-sg-05",)), ("uniprot:T-PZ", "0", ("S-sg-03", "S-sg-04"))],
       "parallel same-sign statements merge into one path; opposite signs do not; UNKNOWN and 0 propagate; FORMS_COMPLEX reversed")

    # ---- hop cap and path cap
    (paths, _), *_ = search("hops", Start("QT", "ACUTE", "uniprot:T-H0", 2), {"uniprot:T-H8"})
    eq([x["hops"] for x in paths], [8], "hop cap: 8 hops allowed")
    (paths, _), *_ = search("hops", Start("QT", "ACUTE", "uniprot:T-H0", 2), {"uniprot:T-H9"})
    eq(paths, [], "hop cap: 9 hops refused")
    (paths, capped), *_ = search("pathcap", Start("QT", "ACUTE", "uniprot:T-A0", 2), {"uniprot:T-G0"})
    eq((len(paths), capped), (8, False), "path cap: 8 paths under the cap")
    (paths, capped), *_ = search("pathcap", Start("QT", "ACUTE", "uniprot:T-A0", 2), {"uniprot:T-G0"}, path_cap=5)
    eq((len(paths), capped), (5, True), "path cap: stops at the cap and records it")

    # ---- classification (P2), scope rule, pass 2 dropping uncleared statements
    case = CASES["classify"]
    for pass_no, key in ((1, "expect_pass1"), (2, "expect_pass2")):
        inp = world("classify")
        got = {c["id"]: (lambda a: a[0] or a[1])(classify(record(c), inp, pass_no)) for c in case["statements"] if c["id"] in case[key]}
        eq(got, case[key], f"classification, pass {pass_no}")

    # ---- the run: starts, queue order, pass 2, outputs, labels, --check
    inp1 = world("run")
    tracked1, work1, res1 = run.pass1_outputs(inp1, TEMPL)
    q = json.loads(tracked1["queue.json"])
    eq([(r["stmt_id"], r["candidate_paths"]) for r in q["queue"]], [("S-rn-g3", 3), ("S-rn-g4", 3), ("S-rn-g2", 2), ("S-rn-g1", 1)],
       "queue: GATED statements on candidate paths, by path count then stmt_id")
    eq(res1["drugs"], {"Q1": ["chembl:T-Q1"], "Q3_ligands": ["chembl:T-Q3"]}, "starts: Q1 drugs and Q3 ligands")
    saved = run.QUEUE_CAP
    run.QUEUE_CAP = 2
    eq([r["stmt_id"] for r in run.queue_doc(res1)["queue"]], ["S-rn-g3", "S-rn-g4"], "queue: at most the cap")
    run.QUEUE_CAP = saved
    tmp = tempfile.mkdtemp(prefix="p5x-selftest-")
    try:
        qpath = os.path.join(tmp, "quarantine.jsonl")
        with open(qpath, "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in CASES["run"]["quarantine"]))
        tracked2, res2 = run.pass2_outputs(world("run"), TEMPL, quarantine=qpath)
        full = [json.loads(l) for l in tracked2["paths.jsonl"].splitlines()]
        short = [json.loads(l) for l in tracked2["shortcut-paths.jsonl"].splitlines()]
        eq(sorted((x["question"], x["start"]) for x in full), [("Q1", "chembl:T-Q1"), ("Q3", "chembl:T-Q3"), ("Q3", "uniprot:P29274")],
           "pass 2 full paths")
        eq(sorted(x["net_sign"] for x in short if x["question"] == "Q1"), ["+1", "-1"], "pass 2 shortcut paths (opposite signs apart)")
        q1 = [x for x in full if x["question"] == "Q1"][0]
        ok("S-rn-g4" not in q1["stmt_ids"] and "S-rn-g3" in q1["stmt_ids"], "pass 2 drops the uncleared parallel statement, keeps the cleared one")
        eq((q1["net_sign"], q1["levels"][-1], q1["weakest_link"]["verification"]), ("+1", "L6", "V3"), "pass 2 Q1 full path")
        eq(json.loads(tracked2["ambiguity.json"])["shortcut"], [{"question": "Q1", "state": "ACUTE", "start": "chembl:T-Q1",
           "end": "construct:T-C2", "net_signs": {"+1": 1, "-1": 1}}], "ambiguity: a start-end pair reached with opposite signs")
        conv = json.loads(tracked2["convergence.json"])
        eq([r["node"] for r in conv["full"]], ["chebi:T-CAMP2", "construct:T-C1", "uniprot:T-AC", "var:chebi:T-GABA|UBERON:T-GP|release",
           "var:chebi:T-MOT|whole-organism|level", "var:uniprot:T-AC|CL:T-POP|activity"], "convergence: nodes shared by Q1 and Q3 paths")
        gaps = [json.loads(l) for l in tracked2["gap-register.jsonl"].splitlines()]
        kinds = [r["kind"] for r in gaps]
        eq(sorted(set(kinds)), ["ADAPTATION_REVERSAL_UNKNOWN", "LEVEL", "NO_START", "UNMAPPED_READOUT"], "gap register row kinds")
        eq([(r["stmt_id"], r["of_q1_drug"]) for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"], [("S-rn-10", True)],
           "gap register: the Q1 drug's adaptation with UNKNOWN reversal")
        ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
        eq([(r["phrase"], r["records"], r["sides"], r["pmids"]) for r in ur], [("locomotor activity", 2, {"OBJECT": 1, "SUBJECT": 1}, ["1", "2"])],
           "gap register: unmapped readout phrases, normalised, other quarantine reasons ignored")
        q2 = [r for r in gaps if r["kind"] == "LEVEL" and r["question"] == "Q2"][0]
        eq((q2["furthest_level_full"], q2["missing_transition"], q2["furthest_level_with_shortcuts"]), ("L2", "L2>L3", "L5"),
           "gap register: furthest level by full steps, the missing transition, and with shortcuts")
        for name, text in list(tracked1.items()) + list(tracked2.items()):
            if name.endswith(".jsonl"):
                ok(all(json.loads(l)["label"] == LABEL for l in text.splitlines()), f"label on every row of {name}")
            else:
                eq(json.loads(text)["label"], LABEL, f"label of {name}")
        # --check: regenerate and compare byte for byte; a changed byte is caught
        base = os.path.join(tmp, "runs")
        run.write_all(tracked1, base)
        run.write_all(tracked2, base)
        again1 = run.pass1_outputs(world("run"), TEMPL)[0]
        again2 = run.pass2_outputs(world("run"), TEMPL, quarantine=qpath)[0]
        eq(run.compare({**again1, **again2}, base), [], "--check: outputs regenerate byte for byte")
        with open(os.path.join(base, "paths.jsonl"), "a", encoding="utf-8", newline="\n") as f:
            f.write("\n")
        eq(run.compare(again2, base), ["paths.jsonl"], "--check: a changed output is reported stale")
        run.write_all(tracked2, base)
        m = report.metrics(base=base, inp=world("run"))
        eq(m["label"], LABEL, "label of metrics.json")
        eq({r["construct"]: r["usable_c_terms"] for r in m["interpretation"]},
           {"construct:T-C1": ["c:T-TERM M1"], "construct:T-C2": [], "construct:T-SEP": ["separability endpoint (G1)"]},
           "interpretation: constructs beside usable C-terms only")
        text = report.render(m)
        ok(report.BEGIN in text and report.END in text and LABEL in text, "report: generated block with the label")
        eq(report.render(m, "# t\n\nprose above\n" + text[text.index(report.BEGIN):] + "prose below\n").count("prose"), 2,
           "report: prose outside the markers is kept")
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
