"""P5z engine v3 self-test on SYNTHETIC graphs (engine/v3/fixtures/cases.json and engine v2's fixtures; HANDOFF-2026-10-08b
T1). No network, no store read; the registered rules come from registry/vocab-v3.json and templates-v3.json; writes
only to a temp dir.

    py -B discovery/mechmap/engine/v3/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 re-runs every check of engine v2's self-test (engine/v2/selftest.py, imported unchanged; it holds v1's checks
too) with engine v3's classes and run in place of v2's. Its output files are read through a v2 view (each class's
SIGNED and UNSIGNED tables merged in v2's order, convergence and ambiguity per class), the only adapter. A check may
differ from v2's only where engine-x-v3 changes a rule: EXPECTED_V2_DIFFERENCES names each one and the change, and the
set of v2 checks that fail under v3 must equal it exactly. Each difference is then checked positively in part 2.
Part 2 (fixtures/cases.json) covers every engine-x-v3 change: association statements as context only, the BINDS start
step and its refusals, SIGNED and UNSIGNED tables, LATE_WITHDRAWAL from a drug statement, MULTI_READOUT counted once in
convergence, the v3 R2 rendering, and P5Y's verdict carry-over with its fallback exception.
"""
import json
import os
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3path  # noqa: E402  (first: the import path, and engine v2's run and report under their own names)
import graph3  # noqa: E402
import search3  # noqa: E402
import starts3  # noqa: E402
from graph import LABEL, load_registry, read_jsonl  # noqa: E402
from levels2 import Levels2  # noqa: E402
from search import path_sort_key  # noqa: E402

run3 = v3path.load("run3", os.path.join(HERE, "run.py"))
report3 = v3path.load("report3", os.path.join(HERE, "report.py"))
st2 = v3path.load("selftest2", os.path.join(v3path.V2, "selftest.py"))
PANEL = os.path.normpath(os.path.join(HERE, "..", "..", "tools", "panel"))

V3 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VOCAB = load_registry("vocab-v3.json")
TEMPL = load_registry("templates-v3.json")
D2, A2A = "uniprot:P14416", "uniprot:P29274"
FAILED = []
N = [0]

# v2 checks whose expectation engine-x-v3 changes (check message prefix -> the change)
EXPECTED_V2_DIFFERENCES = {
    "parallel same-sign statements merge into one path": "changes.association_steps: the FORMS_COMPLEX step to T-PZ is gone",
    "WEEKS and UNKNOWN reversals start nothing": "changes.late_withdrawal: the Q1 drug T-W is now a LATE_WITHDRAWAL start too "
                                                 "(start kind LATE_WITHDRAWAL_STATEMENT); the adaptations still start only T-UP",
}


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


# ---------------------------------------------------------------- part 1: engine v2's checks under v3
class RunV2View:
    """Engine v3's run seen through v2's file names (module docstring)."""

    QUEUE_CAP = run3.QUEUE_CAP
    write_all, compare = staticmethod(run3.write_all), staticmethod(run3.compare)

    @staticmethod
    def pass1_outputs(inp, templates=None, path_cap=None):
        kw = {} if path_cap is None else {"path_cap": path_cap}
        return run3.pass1_outputs(inp, templates, **kw)

    def queue_doc(self, res):
        saved, run3.QUEUE_CAP = run3.QUEUE_CAP, self.QUEUE_CAP
        try:
            return run3.queue_doc(res)
        finally:
            run3.QUEUE_CAP = saved

    @staticmethod
    def pass2_outputs(inp, templates=None, path_cap=None, quarantine=None):
        kw = {} if path_cap is None else {"path_cap": path_cap}
        tracked, res = run3.pass2_outputs(inp, templates, quarantine=quarantine, **kw)
        paths = sorted((p for r in res["runs"] for p in r["paths"]), key=path_sort_key)
        classes = {c: [p for p in paths if p["class"] == c] for c in ("FULL", "PARTIAL", "SHORTCUT")}
        out = dict(tracked)
        for c, rows in classes.items():
            out[f"paths-{c.lower()}.jsonl"] = run3.jsonl_text(rows)
        for name, fn in (("convergence.json", run3.convergence_doc), ("ambiguity.json", run3.ambiguity_doc)):
            out[name] = run3.dumps_doc({**json.loads(tracked[name]), **fn(classes)})
        return out, res


class ReportV2View:
    BEGIN, END, render = report3.BEGIN, report3.END, staticmethod(report3.render)

    def __init__(self, mm):
        self.mm = mm

    def metrics(self, **kw):
        return report3.metrics(mm=self.mm, **kw)


def part1(tmp):
    saved = {k: getattr(st2, k) for k in ("Graph2", "Searcher2", "Start2", "Inputs2", "classify2", "run", "report", "starts_mod")}
    st2.Graph2, st2.Searcher2, st2.Start2, st2.Inputs2 = graph3.Graph3, search3.Searcher3, starts3.Start3, graph3.Inputs3
    st2.classify2, st2.run, st2.report, st2.starts_mod = graph3.classify3, RunV2View(), ReportV2View(os.path.join(tmp, "mm")), starts3
    try:
        st2.part1(tmp)
        st2.part2(tmp)
    finally:
        for k, v in saved.items():
            setattr(st2, k, v)
    failed = list(st2.FAILED)
    hit = {p for p in EXPECTED_V2_DIFFERENCES if any(f.startswith(p) for f in failed)}
    unexpected = [f for f in failed if not any(f.startswith(p) for p in EXPECTED_V2_DIFFERENCES)]
    eq(unexpected, [], f"v2's {st2.N[0]} checks under v3: no difference beyond EXPECTED_V2_DIFFERENCES")
    eq(sorted(hit), sorted(EXPECTED_V2_DIFFERENCES), "every expected difference occurs (none stale)")
    N[0] += st2.N[0]


# ---------------------------------------------------------------- part 2: the engine-x-v3 changes
def world(name, cleared=None, gtopdb=None, drop=()):
    case = dict(V3[name], statements=[c for c in V3[name]["statements"] if c["id"] not in drop])
    saved, st2.Inputs2 = st2.Inputs2, graph3.Inputs3
    try:
        return st2.world({name: case}, name, cleared, gtopdb)
    finally:
        st2.Inputs2 = saved


def searcher(inp, ends, pass_no=2):
    g = graph3.Graph3(inp, pass_no)
    return search3.Searcher3(g, Levels2(VOCAB, TEMPL), ends), g


def rows(text):
    return [json.loads(line) for line in text.splitlines()]


def all_paths(tracked):
    return [p for f in run3.TABLE_FILES.values() for p in rows(tracked[f])]


def check_assoc():
    s, g = searcher(world("v3_assoc"), {"construct:T-K"})
    paths, _ = s.paths(starts3.Start3("Q1", "ACUTE", "chembl:T-AD", 0, binds={D2: "-1"}))
    eq([p["nodes"] for p in paths], [["chembl:T-AD", D2, "uniprot:T-E", "var:uniprot:T-E|CL:T-MSN|activity", "construct:T-K"]],
       "association: no path through the cleared complex D2-T-N (FORMS_COMPLEX is never a step)")
    ok(not [e for lst in g.out.values() for e in lst if e.relation in ("FORMS_COMPLEX", "EXPRESSED_IN")],
       "association: the graph has no FORMS_COMPLEX or EXPRESSED_IN edge")
    eq([(r["stmt_id"], r["relation"]) for r in paths[0]["association_context"]],
       [("S-as-07", "FORMS_COMPLEX"), ("S-as-08", "EXPRESSED_IN")],
       "association context: the cleared complex joining D2 and T-E, and T-E expressed in the path's cell population; "
       "not the complex off the path, the uncleared R3 or the uncleared SIGNOR statement")
    eq(dict(g.context_counts), {"EXPRESSED_IN|CLEARED": 1, "FORMS_COMPLEX|CLEARED": 2},
       "association statements counted by relation and admission")
    tracked1, _, res1 = run3.pass1_outputs(world("v3_assoc"), TEMPL)
    q = json.loads(tracked1["queue.json"])
    eq((q["queued"], q["gated_on_candidate_paths"]), (0, 0), "pass 1: a GATED complex is never on a candidate path, so never queued")
    eq(res1["graph"].context_counts.get("FORMS_COMPLEX|GATED"), 3, "pass 1: the GATED complexes are counted, not context")


def check_binds():
    vb = starts3.binds_of
    eq(vb({"CHEMBL_MECHANISM": [{"stmt_id": "x", "relation": "ANTAGONIZES", "target": D2}]}, VOCAB, "ACUTE"), {D2: "-1"},
       "binds: a ChEMBL antagonist -1")
    eq(vb({"GTOPDB_ACTION": [{"target": "DRD2", "action": "Agonist", "ligand_id": "1"}]}, VOCAB, "ACUTE"), {D2: "+1"}, "binds: a GtoPdb agonist +1")
    eq(vb({"GTOPDB_ACTION": [{"target": "DRD2", "action": "Partial agonist", "ligand_id": "1"}]}, VOCAB, "ACUTE"), {D2: "UNKNOWN"},
       "binds: a partial agonist's STATE_DEPENDENT sign is unresolved (no tone variable)")
    eq(vb({"CHEMBL_MECHANISM": [{"stmt_id": "x", "relation": "INVERSE_AGONIZES", "target": D2}],
           "GTOPDB_ACTION": [{"target": "DRD2", "action": "Antagonist", "ligand_id": "1"}]}, VOCAB, "ACUTE"), {D2: "-1"},
       "binds: agreeing actions keep their sign")
    eq(vb({"CHEMBL_MECHANISM": [{"stmt_id": "x", "relation": "ANTAGONIZES", "target": D2}],
           "GTOPDB_ACTION": [{"target": "DRD2", "action": "Agonist", "ligand_id": "1"}]}, VOCAB, "ACUTE"), {D2: "UNKNOWN"},
       "binds: opposite actions give UNKNOWN")
    eq(vb({"CHEMBL_MECHANISM": [{"stmt_id": "x", "relation": "BINDS", "target": A2A}],
           "GTOPDB_ACTION": [{"target": "ADORA2A", "action": "Allosteric modulator", "ligand_id": "1"}]}, VOCAB, "ACUTE"), {A2A: "UNKNOWN"},
       "binds: a BINDS row or an unmapped action names the target with no action sign")
    eq(vb({"A_SEED": [{"stmt_id": "x", "relation": "ANTAGONIZES", "target": D2}]}, VOCAB, "ACUTE"), {}, "binds: A_SEED names no target")
    ends = {"construct:T-K", "construct:T-K2", "construct:T-K3"}
    s, g = searcher(world("v3_binds"), ends)
    paths, _ = s.paths(starts3.Start3("Q1", "ACUTE", "chembl:T-B", 0, binds={D2: "-1"}))
    got = sorted((p["end"], p["steps"][0]["stmt_ids"], p["steps"][0]["sign"], p["net_sign"], p["sign_table"]) for p in paths)
    eq(got, [("construct:T-K", ["S-bd-01", "S-bd-02"], "-1", "-1", "SIGNED"),
             ("construct:T-K2", ["S-bd-01", "S-bd-02"], "-1", "UNKNOWN", "UNSIGNED"),
             ("construct:T-K3", ["S-bd-01", "S-bd-02"], "-1", "0", "UNSIGNED")],
       "binds: the BINDS start step to its basis target takes the action's sign (-1) and joins the antagonism; no path through "
       "T-X (a BINDS target the basis does not name); NECESSARY_FOR gives UNKNOWN and TRANSLOCATES 0, both UNSIGNED")
    paths, _ = s.paths(starts3.Start3("Q1", "ACUTE", "chembl:T-B", 0, binds={}))
    eq(sorted({tuple(p["steps"][0]["stmt_ids"]) for p in paths}), [("S-bd-02",)], "binds: with no basis target, BINDS is never a step")
    paths, _ = s.paths(starts3.Start3("QT", "ACUTE", D2, 1, binds={D2: "-1"}))
    ok(paths and all("S-bd-01" not in p["stmt_ids"] for p in paths), "binds: a BINDS statement is never a step off the start drug")
    tracked1, _, _ = run3.pass1_outputs(world("v3_binds"), TEMPL)
    sd = {(r["question"], r["state"], r["start"]): r for r in json.loads(tracked1["starts.json"])["starts"]}
    eq((sd[("Q1", "ACUTE", "chembl:T-B")]["binds"], sd[("Q1", "ACUTE", "chembl:T-C")]["binds"], sd[("Q1", "ACUTE", "chembl:T-C")]["basis"]),
       ({D2: "-1"}, {}, ["A_SEED"]), "starts.json: binds from the CHEMBL_MECHANISM basis; an A_SEED-only drug has none")
    tracked2, _ = run3.pass2_outputs(world("v3_binds"), TEMPL)
    tc = [p for p in all_paths(tracked2) if p["start"] == "chembl:T-C" and p["state"] == "ACUTE" and p["end"] == "construct:T-K"]
    eq([(p["steps"][0]["stmt_ids"], [r["stmt_id"] for r in p["association_context"]]) for p in tc], [(["S-bd-09"], ["S-bd-08"])],
       "binds: T-C steps by its R3 antagonism; its BINDS statement is listed as context beside the path")
    eq({f: sorted({(p["start"], p["end"]) for p in rows(tracked2[f]) if p["state"] == "ACUTE"})
        for f in ("paths-partial-signed.jsonl", "paths-partial-unsigned.jsonl")},
       {"paths-partial-signed.jsonl": [("chembl:T-B", "construct:T-K"), ("chembl:T-C", "construct:T-K")],
        "paths-partial-unsigned.jsonl": [("chembl:T-B", "construct:T-K2"), ("chembl:T-B", "construct:T-K3"),
                                         ("chembl:T-C", "construct:T-K2"), ("chembl:T-C", "construct:T-K3")]},
       "SIGNED and UNSIGNED tables in separate files")
    ok(all(p["sign_table"] == ("SIGNED" if p["net_sign"] in ("+1", "-1") else "UNSIGNED") for p in all_paths(tracked2)),
       "every path's sign table follows its net sign")


def check_late_withdrawal():
    tracked, res = run3.pass2_outputs(world("v3_lw"), TEMPL)
    allp = all_paths(tracked)
    lw = sorted((p["start_kind"], p["start"], p["stmt_ids"]) for p in allp if p["state"] == "LATE_WITHDRAWAL")
    eq(lw, [("LASTING_ADAPTATION", "uniprot:T-UP", ["S-lw-08", "S-lw-09", "S-lw-10"]),
            ("LATE_WITHDRAWAL_STATEMENT", "chembl:T-W", ["S-lw-04", "S-lw-05"])],
       "LATE_WITHDRAWAL from the drug's LATE_WITHDRAWAL statement (not its GENERIC antagonism, its EARLY_WITHDRAWAL or ADAPTED "
       "statements), besides the start from the lasting adaptation")
    eq(sorted(p["stmt_ids"] for p in allp if p["state"] == "EARLY_WITHDRAWAL"), [["S-lw-06", "S-lw-07"]],
       "EARLY_WITHDRAWAL unchanged: never the LATE_WITHDRAWAL statement")
    eq(sorted(p["stmt_ids"] for p in allp if p["state"] == "ACUTE"), [["S-lw-01", "S-lw-02", "S-lw-03"]], "ACUTE never uses a withdrawal statement")
    gaps = rows(tracked["gap-register.jsonl"])
    eq(sorted((r["start_kind"], r["start"]) for r in gaps if r["kind"] == "LEVEL" and r["state"] == "LATE_WITHDRAWAL"),
       [("LASTING_ADAPTATION", "uniprot:T-UP"), ("LATE_WITHDRAWAL_STATEMENT", "chembl:T-W")], "gap register: late-withdrawal rows by start kind")
    eq([r for r in gaps if r["kind"] == "NO_START"], [], "both start kinds present: no NO_START row")
    tracked, _ = run3.pass2_outputs(world("v3_lw", drop=("S-lw-08",)), TEMPL)
    eq([(r["start_kind"], r["adaptations_lasting"], r["q1_drugs"]) for r in rows(tracked["gap-register.jsonl"]) if r["kind"] == "NO_START"],
       [("LASTING_ADAPTATION", 0, 1)], "no lasting adaptation: a NO_START row for that start kind only")


def check_multi():
    tracked, res = run3.pass2_outputs(world("v3_multi"), TEMPL)
    allp = all_paths(tracked)
    eq(sorted((p["question"], p["end"], p["multi_readout"], p["multi_readout_parents"]) for p in allp if p["question"] != "Q2"),
       [("Q1", "construct:T-K", True, ["S-mr-04"]), ("Q1", "construct:T-K2", True, ["S-mr-04"]), ("Q1", "construct:T-K3", False, []),
        ("Q3", "construct:T-K", True, ["S-mr-04"]), ("Q3", "construct:T-K2", True, ["S-mr-04"]), ("Q3", "construct:T-K3", False, [])],
       "MULTI_READOUT copies are used and flagged, with their parent")
    eq(len(res["graph"].multi), 2, "MULTI_READOUT statements found by their :c<n> suffix")
    conv = {r["node"]: r for r in json.loads(tracked["convergence.json"])["PARTIAL|SIGNED"]}
    v = conv["var:chebi:T-DA|UBERON:T-STR|release"]
    eq((v["Q1"]["paths"], v["Q1"]["paths_parent_once"], v["Q3"]["paths"], v["Q3"]["paths_parent_once"]), (3, 2, 3, 2),
       "convergence: the two copies of one finding count once at the node they share")
    eq((conv["construct:T-K"]["Q1"]["paths_parent_once"], conv["construct:T-K2"]["Q1"]["paths_parent_once"]), (1, 1),
       "convergence: each construct keeps its own copy (once per construct)")
    eq(graph3.is_multi({"stmt_id": "S-x", "flags": ["MULTI_READOUT"]}), True, "a store MULTI_READOUT flag is read too")
    eq(graph3.parent_id("S-ab:p1:c2"), "S-ab:p1", "parent of a copy: the :c<n> suffix removed only")
    tmp = tempfile.mkdtemp(prefix="p5z-report-")
    try:
        base = os.path.join(tmp, "runs")
        tracked1, _, _ = run3.pass1_outputs(world("v3_multi"), TEMPL)
        run3.write_all({**tracked1, **tracked}, base)
        m = report3.metrics(base=base, inp=world("v3_multi"), mm=os.path.join(tmp, "mm"))
        eq(m["pass2"]["multi_readout"]["PARTIAL"], {"paths": 6, "statements": 2, "parents": 1},
           "metrics: MULTI_READOUT counts (Q1, Q2 ADAPTED and Q3 paths)")
        eq(m["pass2"]["by_table"]["PARTIAL|SIGNED"]["paths"], {"Q1|ACUTE": 3, "Q2|ADAPTED": 3, "Q3|ACUTE": 3},
           "metrics: paths per class and sign table")
        text = report3.render(m)
        ok(report3.BEGIN in text and LABEL in text and "| PARTIAL SIGNED |" in text, "report: the generated block splits SIGNED and UNSIGNED")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_carry(tmp):
    case = V3["v3_carry"]
    d = os.path.join(tmp, "mm", "runs", "P5Y", "judging")
    os.makedirs(d, exist_ok=True)
    for name, key in (("verdicts.jsonl", "p5y_verdicts"), ("items.jsonl", "p5y_items")):
        with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in case[key]))
    carried, s_ans, dropped = graph3.carried_verdicts(os.path.join(tmp, "mm"), "P5Y")
    eq((carried, sorted(s_ans), sorted(dropped)), ({"S-cy-0A": "CLEARED", "S-cy-0B": "REJECTED", "S-cy-0D": "CLEARED"}, ["S-cy-0D"], ["S-cy-0C"]),
       "carry-over: P5Y verdicts by stmt_id, except an R2 statement judged under the abstract fallback (kind 3); an R1-SIGNOR "
       "kind-3 verdict and an R2 kind-2 verdict carry")
    inp1 = graph3.with_carried(world("v3_carry"), carried, s_ans)
    tracked1, _, res1 = run3.pass1_outputs(inp1, TEMPL)
    q = json.loads(tracked1["queue.json"])
    eq([r["stmt_id"] for r in q["queue"]], ["S-cy-0C"], "pass 1: carried verdicts are not GATED; the fallback statement is queued again")
    g1 = res1["graph"]
    eq((g1.admission.get("S-cy-0A"), "S-cy-0B" in g1.usable, g1.flag.get("S-cy-0D")), ("CLEARED", False, "CLEARED_J1_S"),
       "pass 1: a carried CLEARED is CLEARED (its S answer flags CLEARED_J1_S); a carried REJECTED is not usable")
    p5z = [{"stmt_id": "S-cy-0C", "final_state": "CLEARED"}, {"stmt_id": "S-cy-0D", "final_state": "REJECTED"}]
    c2, s2 = graph3.merge_verdicts(carried, s_ans, p5z)
    eq((c2, sorted(s2)), ({"S-cy-0A": "CLEARED", "S-cy-0B": "REJECTED"}, []), "this run's verdicts decide over a carried one")
    inp2 = graph3.with_carried(world("v3_carry", cleared=["S-cy-0C"]), c2, s2)
    tracked2, _ = run3.pass2_outputs(inp2, TEMPL)
    eq(sorted(p["nodes"][2] for p in all_paths(tracked2) if p["question"] == "Q1"), ["uniprot:T-EA", "uniprot:T-EC"],
       "pass 2: the carried CLEARED and this run's CLEARED statements; not the carried REJECTED, nor the SIGNOR statement this run rejected")
    inp3 = graph3.with_carried(world("v3_carry", cleared=[]), *graph3.merge_verdicts(carried, s_ans, []))
    g3 = graph3.Graph3(inp3, 2)
    eq(sorted(s for s in ("S-cy-0A", "S-cy-0B", "S-cy-0C", "S-cy-0D") if s in g3.usable), ["S-cy-0A", "S-cy-0D"],
       "pass 2 with no verdict of this run: the fallback statement stays uncleared")


def check_rendering():
    sys.path.insert(0, PANEL)
    import items_p5z as ip  # noqa: E402  (no network at import; the rendering below is pure)
    import items_v4 as iv4  # noqa: E402

    class StubNames:
        registered = {"uniprot:Q0TRA1": ["DRD2", "D2"], "uniprot:Q0TRB1": ["PKA", "cat"]}
        guard_fails = {"cat"}

        def find(self, eid, text, signor_name=None):
            found = [n for n in self.registered.get(eid, []) if n in text]
            keep = [n for n in found if n not in self.guard_fails]
            return {"found": found, "dropped": [{"name": n, "reason": "GUARD"} for n in found if n in self.guard_fails],
                    "shown": keep[0] if keep else None, "surviving": len(keep)}

        def names_in(self, eid, text, signor_name=None):
            return bool(self.find(eid, text)["shown"])

    ents = {"uniprot:Q0TRA1": {"label": "TRA"}, "uniprot:Q0TRB1": {"label": "TRB"}}
    namer = iv4.Namer(StubNames(), ents)
    rec = {"stmt_id": "S-rd-01", "subject": {"id": "uniprot:Q0TRA1"}, "relation": "ACTIVATES", "object": {"id": "uniprot:Q0TRB1"},
           "sign": "+1", "mechanism": {"site": None}, "evidence": {"pmid": "1", "quote": " D2 stimulation raised cat signalling. "},
           "extraction": {"route": "R2", "tool": "indra_db_rest"}}
    text, stmt, erecs, why = ip.r2_render(rec, namer, ents)
    eq((text, stmt, why), ("D2 stimulation raised cat signalling.", 'TRA ("D2") —ACTIVATES→ TRB', None),
       "R2 rendering: TEXT is the statement's own sentence; a registered name in it is shown in quotes; a name failing the guard is not")
    eq([(e["role"], e["found"], e["shown"]) for e in erecs], [("subject", ["D2"], "D2"), ("object", ["cat"], None)], "R2 rendering: names found and shown")
    rec2 = dict(rec, evidence={"pmid": "1", "quote": "Nothing about either."})
    eq(ip.r2_render(rec2, namer, ents)[:2], ("Nothing about either.", "TRA —ACTIVATES→ TRB"),
       "R2 rendering: the sentence is used even when it names neither (never the title and abstract)")
    rec3 = dict(rec, evidence={"pmid": "1", "quote": "  "})
    eq((ip.r2_render(rec3, namer, ents)[3], ip.not_judged_reason(rec3)), ("NO_EVIDENCE_SENTENCE", "NO_EVIDENCE_SENTENCE"),
       "R2 rendering: a statement with no stored sentence is not judged")
    eq(ip.not_judged_reason(rec), None, "R2 rendering: a statement with a sentence is judged")
    eq(ip.item_id("S-x"), ip.item_id("S-x"), "item ids are stable")
    ok(ip.item_id("S-x").startswith("P5Z-") and ip.TASK == "statement-check-v5", "item ids P5Z-*, task statement-check-v5")


def part2(tmp):
    check_assoc()
    check_binds()
    check_late_withdrawal()
    check_multi()
    check_carry(tmp)
    check_rendering()


def main():
    tmp = tempfile.mkdtemp(prefix="p5z-selftest-")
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
