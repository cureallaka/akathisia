"""P5q engine v8: metrics and the generated block of the report (HANDOFF-2026-10-08h T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v8/report.py           # runs/P5Q/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v8/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3e), --run <run id> (default P5Q).

Engine v6's report (report6, imported unchanged) and engine v7's additions (report7's helpers) over engine v8's outputs:
everything P5r's report covered (strata by question, state, class, sign and lane; the VIA table per construct; late
withdrawal; the gap register; judging; spend; storage; the F4 trace; the transmitter classes, P5R's, reused; the
TRANSMITTER_SIGN step; SIGNED paths through both a population and a region), plus the context rule: the expression
record (source file, licence as read, gene mapping, statuses, the place table); paths kept and excluded by the rule in
pass 1 and pass 2, by question, state, class, sign and lane; the excluded (node, tissue) pairs, by tissue and the most
frequent; per construct and lane, the populations and regions on SIGNED paths in P5R's VIA table that are not in this
run's; and the fate of PILOT-SYNTHESIS-2026-10-08.md §4's three chains and of the brief's F5 chain (P5R's listed and
exemplar records carrying each, checked by the rule; this run's records carrying each). Reads only generated files
(each checked against its sha256 in its outputs.json), the run's judging files and ledger, and the stores' records
through the engine. No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import json
import os
import sys

import v8path  # first: the import path
from graph import LABEL, MM, dumps_doc, load_registry, read_jsonl
from graph3 import quarantine_path
from graph8 import CARRY_RUNS8, Graph8, carried8, load_inputs8
from starts3 import ATTRIBUTION, load_gtopdb
import expression

run2, report2, report4, report6, report7 = v8path.run2, v8path.report2, v8path.report4, v8path.report6, v8path.report7
run8 = v8path.load("run8", os.path.join(v8path.HERE, "run.py"))
count, table, split_rows, spend_of = report2.count, report2.table, report2.split_rows, report4.spend_of
sha, load, output_path, jd, signs = report6.sha, report6.load, report6.output_path, report6.jd, report6.signs
BEGIN = "<!-- BEGIN GENERATED (engine/v8/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = ("# Mechanism Map P5q: engine v8 (a tissue-context rule from Human Protein Atlas expression), one exploratory run "
         "on store r3e (EXPLORATORY)\n")
BOX = "A14"
REGISTRY = "engine-x-v8.json"
PREV = "P5R"
TS = "TRANSMITTER_SIGN"


def input_files(r3, run, mm=MM):
    return report6.input_files(r3, run, mm) + ("registry/engine-x-v7.json", "registry/engine-x-v8.json", "runs/P5S/queue.json",
                                               "runs/P5S/judging/verdicts.jsonl", "runs/P5R/queue.json", "runs/P5R/judging/verdicts.jsonl",
                                               "runs/P5R/transmitter-classes.json", "runs/P5R/outputs.json", "runs/P5R/summary.json",
                                               f"runs/{run}/expression.json")


# ---------------------------------------------------------------- metrics: engine v8's additions
def expression_metrics(doc):
    if not doc:
        return None
    return {"source": doc["source"], "licence": doc["licence"], "thresholds": doc["thresholds"], "targets": doc["targets"],
            "brain_tissues": doc["brain_tissues"], "gene_mapping": doc["gene_mapping"], "counts": doc["counts"],
            "places": doc["places"]}


def via_lost(cur_summary, prev_summary):
    """Per construct and lane: populations and regions on SIGNED paths in the previous run's VIA table (summary.json)
    that this run's VIA table lacks, and the counts in each."""
    out = {}
    for end in sorted(set(prev_summary["constructs"]) | set(cur_summary["constructs"])):
        pl = prev_summary["constructs"].get(end, {}).get("lanes", {})
        cl = cur_summary["constructs"].get(end, {}).get("lanes", {})
        lanes = {}
        for ln in sorted(set(pl) | set(cl), key=lambda x: (x != "HEADLINE", x)):
            p, c = pl.get(ln, {}), cl.get(ln, {})
            row = {}
            for kind in ("populations", "regions"):
                a, b = set(p.get(kind, ())), set(c.get(kind, ()))
                row[kind] = {"prev": len(a), "now": len(b), "lost": sorted(a - b), "new": sorted(b - a)}
            lanes[ln] = row
        out[end] = lanes
    return out


def chain_metrics(cur_paths, prev_paths, rule):
    """Per chain (run8.CHAINS): this run's listed and exemplar records carrying it, by question|state|end|lane; the
    previous run's, with the rule's check on each (kept, excluded, and the (node, tissue) pairs they fail on)."""
    out = {}
    for name, ch in run8.CHAINS.items():
        now = collections.Counter(f"{p['question']}|{p['state']}|{p['end']}|{p['lane']}" for p in cur_paths if run8.carries(p, ch))
        prev, kept, fails = collections.Counter(), collections.Counter(), collections.Counter()
        for p in prev_paths or ():
            if not run8.carries(p, ch):
                continue
            k = f"{p['question']}|{p['state']}|{p['end']}|{p['lane']}"
            prev[k] += 1
            f = rule.check(p["nodes"]) if rule is not None else []
            if f:
                fails.update(f"{n}|{t}" for n, t in f)
            else:
                kept[k] += 1
        out[name] = {"definition": ch, "now": {"records": sum(now.values()), "by_question_state_end_lane": dict(sorted(now.items()))},
                     "prev": None if prev_paths is None else {
                         "records": sum(prev.values()), "kept_by_rule": sum(kept.values()),
                         "excluded_by_rule": sum(prev.values()) - sum(kept.values()),
                         "by_question_state_end_lane": {k: {"records": n, "kept_by_rule": kept.get(k, 0)} for k, n in sorted(prev.items())},
                         "fails": dict(sorted(fails.items()))}}
    return out


def prev_paths_of(mm):
    """The previous run's paths.jsonl (listed and exemplar records) where its outputs.json puts it, when its sha256 matches."""
    man = load(run2.runs_dir(PREV, mm), "outputs.json")
    row = (man or {}).get("outputs", {}).get("paths.jsonl")
    if not row:
        return None
    p = output_path(row, mm)
    return read_jsonl(p) if sha(p) == row["sha256"] else None


def pass2_extras8(manifest, mm, rule):
    files = {}
    for name in ("summary.json", "paths.jsonl"):
        row = manifest["outputs"][name]
        p = output_path(row, mm)
        if sha(p) != row["sha256"]:
            return None
        files[name] = read_jsonl(p) if name.endswith(".jsonl") else json.load(open(p, encoding="utf-8"))
    summ = files["summary.json"]
    prev_summary = load(run2.runs_dir(PREV, mm), "summary.json")
    return {"context": summ.get("context"),
            "via_vs_p5r": via_lost(summ, prev_summary) if prev_summary else None,
            "chains": chain_metrics(files["paths.jsonl"], prev_paths_of(mm), rule)}


def metrics(run="P5Q", r3="store/r3e", mm=MM, inp=None, base=None, prev_base=None):
    base = base or run2.runs_dir(run, mm)
    prev_base = prev_base or run2.runs_dir(PREV, mm)
    reg = load_registry(REGISTRY)
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    items = load(base, os.path.join("judging", "items.jsonl"), True) or []
    ledger, manifest, tc = load(base, "ledger.json"), load(base, "outputs.json"), report7.classes_of(prev_base)
    xdoc = load(base, "expression.json")
    rule = expression.ContextRule(xdoc) if xdoc else None
    inp = inp or load_inputs8(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    cls = {r["cl_id"]: r["class"] for r in (tc or {}).get("classes", [])}
    g = Graph8(inp, 2, cls)
    m = {"label": LABEL, "schema": "mechmap/p5q/metrics/v1", "registry": REGISTRY,
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run, mm)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    m["expression"] = expression_metrics(xdoc)
    m["transmitter_classes"] = tc
    m["transmitter_signed_statements_pass2"] = {"statements": len(g.ts_sign),
                                                "by_class": dict(sorted(collections.Counter(g.ts_class.values()).items()))}
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"],
                       "markers_accepted": starts["markers_accepted"], "carried_verdicts": starts["carried_verdicts"]}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("strata", "strata_counts", "listed_candidate_paths", "transmitter_sign",
                                                 "transmitter_signed_statements", "context", "chains")}
        m["pass1"]["unsigned_to_signed_paths_exact"] = sum(v.get("paths_exact", 0) for k, v in q["pass1"]["transmitter_sign"].items()
                                                           if k.split("|")[2] == "SIGNED")
        m["queue"] = {k: q[k] for k in ("leftovers", "leftovers_gated", "leftovers_reachable", "leftovers_on_kept_candidate_paths",
                                        "leftovers_dropped", "gated_usable", "gated_reachable", "gated_reachable_by_route",
                                        "gated_on_kept_candidate_paths", "queued", "queued_by_part", "queued_by_route_relation",
                                        "queued_by_walk_hops")}
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route, by_part = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
        by_part[queued.get(v.get("stmt_id"), {}).get("part")][v.get("final_state")] += 1
    carried, _cs = carried8(mm)
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "not_judged_by_reason": count([r for r in items if r.get("not_judged")], lambda r: [r["not_judged"]]),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "by_queue_part": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_part.items(), key=lambda kv: str(kv[0]))},
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "carried_from": list(CARRY_RUNS8), "carried": dict(sorted(collections.Counter(str(v) for v in carried.values()).items())),
                    "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    m["spend"] = spend_of(ledger, reg["cap_usd"])
    m["pass2"], m["storage"] = (None, None) if not manifest else report6.pass2_metrics(manifest, mm, g)
    if m["pass2"] is not None:
        m["pass2"].update(report7.pass2_extras(manifest, mm) or {})
        m["pass2"].update(pass2_extras8(manifest, mm, rule) or {})
    return m


# ---------------------------------------------------------------- the generated block
CTX_COLS = ["strata", "strata_exact", "unfiltered_exact", "kept_exact", "excluded_exact", "strata_emptied", "strata_more_than_bound",
            "excluded_seen_past_bound"]


def context_table(by):
    return table(["question", "state", "class", "sign", "lane"] + [c.replace("_", " ") for c in CTX_COLS],
                 [k.split("|") + [r.get(c, 0) for c in CTX_COLS] for k, r in by.items()])


def ts_sections(m):
    """engine v7's sections (report7.block's additions), for engine v8's run."""
    new = []
    tc = m.get("transmitter_classes")
    if tc:
        new += ["## Transmitter classes", "", f"P5R's classes, reused (OLS4 hierarchicalAncestors, cl release {tc['cl_release']['version']}; "
                "every CL id that is the subject of a PROJECTS_TO statement in the store). A class gives a projection's usual sign "
                "(GABAergic -1, glutamatergic +1); BOTH and NEITHER leave it UNKNOWN.", ""]
        new += table(["CL id", "label", "class", "sign", "PROJECTS_TO statements", "usable edges (P5R pass 1)"],
                     [[r["cl_id"], r["label"], r["class"], r["sign"] if r["sign"] is not None else "UNKNOWN", r["projects_to_statements"],
                       r["usable_projects_to_edges_pass1"]] for r in tc["classes"]]) + [""]
    p1 = m.get("pass1")
    if p1:
        new += ["## The TRANSMITTER_SIGN step", "", f"Pass 1: transmitter-signed statements {p1['transmitter_signed_statements']}; counted paths "
                f"with the step in SIGNED strata (exact strata only, paths the rule keeps) {p1['unsigned_to_signed_paths_exact']}.", ""]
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
    return new


def context_sections(m):
    new = []
    x = m.get("expression")
    if x:
        s, lic, gm, c = x["source"], x["licence"], x["gene_mapping"], x["counts"]
        new += ["## The context rule: the expression record", "",
                f"Human Protein Atlas {s['file']} ({s['member']}): sha256 {s['sha256']}, {s['bytes']} bytes, Last-Modified {s['last_modified']}, "
                f"{s['rows']} rows, {s['tissues']} tissues, {s['gene_names']} gene names ({s['gene_names_ambiguous']} given to more than one "
                f"gene). Licence as read on {lic.get('page')}: {lic.get('licence')} (the registry says CC BY-SA 3.0; brief correction C2); "
                f"only per-node flags and the sha256 are kept. EXPRESSED: nTPM at least {x['thresholds']['min_ntpm']} and at least "
                f"{x['thresholds']['min_fraction_of_highest']} of the gene's highest tissue; ANY_BRAIN: EXPRESSED in one of "
                f"{', '.join(x['brain_tissues'])}.", "",
                f"Gene mapping: {gm['proteins']} proteins, by source {jd(gm['by_via'])}; UniProt queried for {gm['uniprot_queried']} "
                f"{jd(gm['uniprot_batches'])}. Tested nodes {c['tested_nodes']} {jd(c['by_kind'])}.", ""]
        new += table(["target", "EXPRESSED", "NOT_EXPRESSED", "UNKNOWN_EXPRESSION"],
                     [[t, r.get("EXPRESSED", 0), r.get("NOT_EXPRESSED", 0), r.get("UNKNOWN_EXPRESSION", 0)]
                      for t, r in c["by_target_status"].items()]) + [""]
        new += [f"Place table: {c['places']} places, by tissue {jd(c['places_by_tissue'])}, by rule {jd(c['places_by_how'])}.", ""]
        new += table(["place", "label", "tissue", "how"], [[p, r["label"], r["tissue"], r["how"]] for p, r in x["places"].items()]) + [""]
    p1 = m.get("pass1")
    if p1 and p1.get("context"):
        ctx = p1["context"]
        new += ["## Paths kept and excluded by the context rule", "",
                "Counts of v2 merge groups (paths) in engine v7's strata (the rule off), each checked by the rule; exact where engine "
                "v7's enumeration ends within the step bound; 'emptied': exact strata the rule leaves with no path; past the bound, "
                "the excluded paths seen before it are a lower bound.", "",
                f"Pass 1 totals {jd(ctx['totals'])}.", ""]
        new += context_table(ctx["by_question_state_class_sign_lane"]) + [""]
    p2 = m.get("pass2")
    if p2 and p2.get("context"):
        ctx = p2["context"]
        new += [f"Pass 2 totals {jd(ctx['totals'])}; nodes missing from the expression record {len(ctx['rule_missing']['nodes'])}, places "
                f"missing from the place table (read as ANY_BRAIN) {len(ctx['rule_missing']['places'])}.", ""]
        new += context_table(ctx["by_question_state_class_sign_lane"]) + [""]
        ex = ctx["excluded_nodes"]
        new += ["## Excluded nodes by tissue", "", f"Pass 2, exact strata: {ex['pairs']} (node, tissue) pairs; an excluded path counts once "
                "for each pair it fails on.", ""]
        new += table(["tissue", "pairs", "path failures"], [[t, r.get("pairs", 0), r.get("path_failures", 0)] for t, r in ex["by_tissue"].items()]) + [""]
        new += table(["node", "symbol", "kind", "tissue", "excluded paths", "by lane"],
                     [[r["node"], r["symbol"], r["kind"], r["tissue"], r["paths"], jd(r["by_lane"])] for r in ex["top"]]) + [""]
    if p2 and p2.get("via_vs_p5r"):
        new += ["## Populations and regions on SIGNED paths: P5R and this run", "",
                "Per construct and lane: how many populations and regions P5R's VIA table had and this run's has, and those P5R had "
                "that the rule removed (or this run adds).", ""]
        rows = []
        for end, lanes in p2["via_vs_p5r"].items():
            for ln, r in lanes.items():
                po, rg = r["populations"], r["regions"]
                rows.append([end, ln, f"{po['prev']} / {po['now']}", ", ".join(po["lost"]) or "none", f"{rg['prev']} / {rg['now']}",
                             ", ".join(rg["lost"]) or "none", ", ".join(po["new"] + rg["new"]) or "none"])
        new += table(["construct", "lane", "populations P5R / now", "populations lost", "regions P5R / now", "regions lost", "new"], rows) + [""]
    if p2 and p2.get("chains"):
        new += ["## The synthesis chains and the F5 chain", "",
                "PILOT-SYNTHESIS-2026-10-08.md §4's three chains (by their stmt_ids) and the brief's F5 chain (by its node sequence): "
                "P5R's listed and exemplar records carrying each, checked by the rule, and this run's records carrying each.", ""]
        rows = []
        for name, r in p2["chains"].items():
            pv = r["prev"] or {}
            rows.append([name, pv.get("records"), pv.get("kept_by_rule"), pv.get("excluded_by_rule"),
                         ", ".join(f"{k} ({n})" for k, n in (pv.get("fails") or {}).items()) or "none", r["now"]["records"],
                         ", ".join(f"{k} ({n})" for k, n in r["now"]["by_question_state_end_lane"].items()) or "none"])
        new += table(["chain", "P5R records", "kept by the rule", "excluded", "fails on (node|tissue: paths)", "records now",
                      "now by question|state|construct|lane"], rows) + [""]
    return new


def block(m):
    L = [x.replace("(box A12)", f"(box {BOX})") for x in report6.block(m)]
    if m.get("queue"):
        qd = m["queue"]
        i = L.index("## Pass 1 and the queue") + 2
        L[i] += (f" The queue starts with P5R's {qd['leftovers']} queued, unjudged statements ({qd['leftovers_gated']} still GATED, "
                 f"{qd['leftovers_on_kept_candidate_paths']} on a candidate path the context rule keeps, {qd['leftovers_dropped']} dropped), "
                 f"then GATED statements on kept candidate paths ({qd['gated_on_kept_candidate_paths']}); queued by part "
                 f"{jd(qd['queued_by_part'])}.")
    j = m["judging"]
    i = next(k for k, x in enumerate(L) if x.startswith(f"## On-demand judging (box {BOX})")) + 2
    L[i] += f" By queue part {jd(j['by_queue_part'])}."
    new = ts_sections(m) + context_sections(m)
    k = L.index("## Storage") if "## Storage" in L else len(L)
    return L[:k] + new + L[k:]


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3e", "run": "P5Q"}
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


__all__ = ["BEGIN", "END", "TITLE", "block", "chain_metrics", "input_files", "metrics", "render", "via_lost"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
