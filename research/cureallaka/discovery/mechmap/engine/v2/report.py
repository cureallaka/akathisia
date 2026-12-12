"""P5y engine v2: metrics and the generated block of the report (HANDOFF-2026-10-07 T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/v2/report.py           # runs/P5Y/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/v2/report.py --check   # exit 1 when either is stale
Options: --r3 <store dir under MM> (default store/r3b), --run <run id> (default P5Y).

Reads only generated files (runs/<RUN>: starts.json, queue.json, the pass-2 outputs, judging/verdicts.jsonl,
ledger.json), the pass-2 graph's admission, flag and exclusion counts, and bridge-v1.json (constructs beside their
usable C-terms, for reading only; never used in the search). No wall-clock timestamp. Prose outside the markers is kept.
"""
import collections
import hashlib
import json
import os
import sys

import graph2  # puts engine v1's modules on the import path
from graph import LABEL, MM, dumps_doc, load_registry, read_jsonl
from graph2 import S_VERDICTS, Graph2, load_inputs2, quarantine_path, verdicts_path
from levels2 import CLASSES
from run import TABLE_FILES, ends_of, runs_dir
from starts import ATTRIBUTION, load_gtopdb

BEGIN = "<!-- BEGIN GENERATED (engine/v2/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = "# Mechanism Map P5y: engine v2, one exploratory run on store r3b (EXPLORATORY)\n"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def load(base, name, jsonl=False):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        return None
    return read_jsonl(p) if jsonl else json.load(open(p, encoding="utf-8"))


def qs(p):
    return f"{p['question']}|{p['state']}"


def count(rows, fn):
    return dict(sorted(collections.Counter(k for r in rows for k in fn(r)).items()))


def usable_cterms(bridge):
    out = collections.defaultdict(list)
    for c in bridge["c_terms"]:
        for mid, m in sorted(c["mappings"].items()):
            if not m.get("unusable"):
                out[m["construct"]].append(f"{c['c_term']} {mid}")
    for s in bridge["separability_endpoints"]:
        out[s["construct"]].append(f"separability endpoint ({s['for_gate']})")
    return out


def input_files(r3, run):
    return (("store/v3/statements-b.jsonl.gz", "store/v3/entities.jsonl", "store/v2/admission.jsonl", f"{r3}/statements-b.jsonl",
             f"{r3}/entities.jsonl", f"{r3}/gate.jsonl") + tuple(S_VERDICTS.get(r3, ()))
            + ("registry/routes-v4.json", "registry/engine-x-v2.json", "registry/engine-x-v1.json", "registry/templates-v3.json",
               "registry/vocab-v3.json", "registry/bridge-v1.json", "runs/P0/engagement/drugs.json", f"runs/{run}/judging/verdicts.jsonl"))


def metrics(run="P5Y", r3="store/r3b", mm=MM, inp=None, base=None):
    base = base or runs_dir(run, mm)
    starts, q = load(base, "starts.json"), load(base, "queue.json")
    tables = {c: load(base, TABLE_FILES[c], True) for c in CLASSES}
    conv, amb, gaps = load(base, "convergence.json"), load(base, "ambiguity.json"), load(base, "gap-register.jsonl", True)
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    ledger = load(base, "ledger.json")
    inp = inp or load_inputs2(mm, r3=r3, run=run, gtopdb=load_gtopdb())
    g = Graph2(inp, 2)
    m = {"label": LABEL, "schema": "mechmap/p5y/metrics/v1", "registry": "engine-x-v2.json",
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in input_files(r3, run)}}
    m["inputs_sha256"][os.path.relpath(quarantine_path(r3, mm), mm).replace("\\", "/") + " (gitignored)"] = sha(quarantine_path(r3, mm))
    if starts:
        m["starts"] = {"attribution": ATTRIBUTION, "gtopdb": starts["gtopdb"], "pass1_by_question_state_basis": starts["counts"]}
    if q:
        m["pass1"] = {k: q["pass1"][k] for k in ("candidate_paths", "candidate_paths_by_class", "graph")}
        m["pass1"].update({k: q[k] for k in ("gated_on_candidate_paths", "gated_on_candidate_paths_by_route", "queued")})
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    by_route = collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
    m["judging"] = {"queued": len(queued), "judged": len(verdicts),
                    "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "by_final_state": dict(sorted(collections.Counter(str(v.get("final_state")) for v in verdicts).items())),
                    "by_route": {str(k): dict(sorted((str(a), b) for a, b in c.items())) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "cleared_with_s_answer": len(inp.ondemand_s), "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    ph = ((ledger or {}).get("phases") or {}).get("judging")
    m["spend"] = None if not ph else {"phase": "judging", "calls": ph["calls"], "cost_usd_seat_prices": ph["costUsd"],
                                      "openrouter_reported_usd": ph.get("openrouter_cost_usd"), "void_calls": ph.get("void_calls"),
                                      "by_seat": {k: {"calls": v["calls"], "cost_usd": v["costUsd"]} for k, v in sorted(ph["by_seat"].items())},
                                      "cap_usd": load_registry("engine-x-v2.json", os.path.join(mm, "registry"))["cap_usd"]}
    if any(t is None for t in tables.values()) or gaps is None:
        m["pass2"] = None
        return m
    p2 = {"graph": {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
                    "excluded_by_reason": dict(g.excluded), "bare_node_reading": dict(sorted(g.bare_read.items())),
                    "usable_by_flag": dict(sorted(collections.Counter(g.flag[s] for s in g.usable).items())),
                    "counter_evidence_by_polarity": dict(sorted(collections.Counter(r.get("polarity") for r in g.counter_records.values()).items()))}}
    per_class = {
        "paths": lambda p: [qs(p)],
        "resting_on_cleared_j1_s": lambda p: [qs(p)] if p["rests_on_cleared_j1_s"] else [],
        "by_start_basis": lambda p: [f"{qs(p)}|{b}" for b in p["start_basis"]],
        "q3_start_signs": lambda p: [f"{p['start_sign']}"] if p["question"] == "Q3" and p["start_basis"] != ["TARGET"] else [],
        "skipped_levels": lambda p: p["skipped_levels"],
        "skips": lambda p: p["skips"],
        "missing_levels": lambda p: p["missing_levels"],
        "net_signs": lambda p: [f"{qs(p)}|{p['net_sign']}"],
        "through_focus": lambda p: [f"{qs(p)}|{p['through_focus']}"],
        "weakest_link": lambda p: [f"{(p['weakest_link'] or {}).get('verification')}|{(p['weakest_link'] or {}).get('admission')}"],
        "flag_mix": lambda p: sorted(p["flag_mix"]),
        "ends": lambda p: [p["end"]],
        "starts": lambda p: [f"{qs(p)}|{p['start']}"],
    }
    for key, fn in per_class.items():
        p2[key] = {c: count(tables[c], fn) for c in CLASSES}
    p2["counter_evidence"] = {c: {
        "paths_with": sum(1 for p in tables[c] if p["counter_evidence_stmt_ids"]),
        "steps_with": sum(1 for p in tables[c] for s in p["steps"] if s["counter_evidence"]),
        "statements": len({sid for p in tables[c] for sid in p["counter_evidence_stmt_ids"]}),
        "by_polarity": count([ce for p in tables[c] for s in p["steps"] for ce in s["counter_evidence"]], lambda ce: [ce["polarity"]])}
        for c in CLASSES}
    p2["convergence"] = {c: {"nodes": len(conv[c]), "opposite_signs": sum(1 for r in conv[c] if r["opposite_signs"])} for c in CLASSES}
    p2["ambiguity"] = {c: {"pairs": amb["pairs_" + c], "ambiguous": len(amb[c])} for c in CLASSES}
    m["pass2"] = p2
    lv = [r for r in gaps if r["kind"] == "LEVEL"]
    ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
    cc = [r for r in gaps if r["kind"] == "COUNTER_INTO_CONSTRUCT"]
    m["gap_register"] = {
        "level_rows": len(lv), "capped_starts": sum(1 for r in lv if r["capped"]),
        "starts_by_question_state_basis": count(lv, lambda r: [f"{qs(r)}|{b}" for b in r["basis"]]),
        "by_missing_transition": count(lv, lambda r: [f"{qs(r)}|{r['missing_transition']}"]),
        "furthest_stepwise": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_stepwise']}"]),
        "furthest_with_skips": count(lv, lambda r: [f"{qs(r)}|{r['furthest_level_with_skips']}"]),
        "skipped_transitions": {f"{qs(r)}|{r['class']}|{r['transition']}": r["paths"] for r in gaps if r["kind"] == "SKIPPED_TRANSITION"},
        "missing_levels": {f"{qs(r)}|{r['class']}|{r['level']}": r["paths"] for r in gaps if r["kind"] == "MISSING_LEVEL"},
        "no_start": [{k: v for k, v in r.items() if k != "label"} for r in gaps if r["kind"] == "NO_START"],
        "adaptation_reversal_unknown": sum(1 for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"),
        "counter_into_construct": {"statements": len(cc), "by_polarity": count(cc, lambda r: [r["polarity"]]),
                                   "by_object": count(cc, lambda r: [r["object"]]), "by_flag": count(cc, lambda r: [r["flag"]])},
        "unmapped_readout_phrases": len(ur), "unmapped_readout_records": sum(r["records"] for r in ur),
        "unmapped_readout_by_side": dict(sorted(sum((collections.Counter(r["sides"]) for r in ur), collections.Counter()).items())),
    }
    cts = usable_cterms(inp.bridge)
    m["interpretation"] = [{"construct": c, "paths": {k: p2["ends"][k].get(c, 0) for k in CLASSES}, "usable_c_terms": cts.get(c, [])}
                           for c in ends_of(inp.bridge)]
    return m


# ---------------------------------------------------------------- the generated block
def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    return out + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]


def split_rows(d, n):
    return [k.split("|", n - 1) + [v] for k, v in d.items()]


def block(m):
    L = [f"All tables: label {LABEL}. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. "
         "FULL, PARTIAL and SHORTCUT paths are separate tables in the files.", ""]
    st = m.get("starts")
    if st:
        L += ["## Starts by basis (pass 1)", "", f"Start sources: ChEMBL mechanisms in store v3; {st['attribution']}.", ""]
        L += table(["question", "state", "basis", "starts"],
                   [k.split("|") + [b, n] for k, row in st["pass1_by_question_state_basis"].items() for b, n in row.items() if b != "starts"]) + [""]
    if m.get("pass1"):
        p = m["pass1"]
        L += ["## Pass 1 (admitted and GATED statements) and the queue", "",
              f"Candidate paths: {p['candidate_paths']} ({json.dumps(p['candidate_paths_by_class'], sort_keys=True)}). GATED statements "
              f"on candidate paths: {p['gated_on_candidate_paths']} (by route: {json.dumps(p['gated_on_candidate_paths_by_route'], sort_keys=True)}); "
              f"queued: {p['queued']}.", ""]
    j, s = m["judging"], m["spend"]
    L += ["## On-demand judging", "",
          f"Queued {j['queued']}, judged {j['judged']}, not judged {j['not_judged']}; arbiter calls {j['arbiter_calls']}; cleared "
          f"with an S answer {j['cleared_with_s_answer']}; CLEARED statements used in pass 2 (R3 and on-demand): {j['cleared_used_in_pass2']}.", ""]
    L += table(["route", "final state", "statements"], [[r, f, n] for r, c in j["by_route"].items() for f, n in c.items()]) + [""]
    if s:
        L += [f"Spend (seat prices): ${s['cost_usd_seat_prices']} of the ${s['cap_usd']} cap; OpenRouter reported "
              f"${s['openrouter_reported_usd']}; calls {s['calls']}, void {s['void_calls']}.", ""]
        L += table(["seat", "calls", "cost USD"], [[k, v["calls"], v["cost_usd"]] for k, v in s["by_seat"].items()]) + [""]
    else:
        L += ["Spend: no judging phase in the seat ledger.", ""]
    p2 = m.get("pass2")
    if not p2:
        return L + ["Pass 2: not run."]
    gr = p2["graph"]
    L += ["## Pass 2 (admitted and CLEARED statements only)", "",
          f"Usable statements: {gr['statements_usable']} (by admission {json.dumps(gr['by_admission'], sort_keys=True)}; by flag "
          f"{json.dumps(gr['usable_by_flag'], sort_keys=True)}). Read with a bare node: {json.dumps(gr['bare_node_reading'], sort_keys=True)}. "
          f"Counter-evidence statements (never edges): {json.dumps(gr['counter_evidence_by_polarity'], sort_keys=True)}.", ""]
    L += table(["excluded because", "statements"], [[k, v] for k, v in gr["excluded_by_reason"].items() if v]) + [""]
    qstates = sorted({k for c in CLASSES for k in p2["paths"][c]} | {k.rsplit("|", 1)[0] for k in m["gap_register"]["furthest_stepwise"]})
    L += ["### Paths per question, state and class", ""]
    L += table(["question", "state"] + [f"{c} paths" for c in CLASSES] + [f"{c} resting on CLEARED_J1_S" for c in CLASSES],
               [k.split("|") + [p2["paths"][c].get(k, 0) for c in CLASSES] + [p2["resting_on_cleared_j1_s"][c].get(k, 0) for c in CLASSES]
                for k in qstates]) + [""]
    L += table(["class", "skipped level", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["skipped_levels"][c].items()]) + [""]
    L += table(["class", "missing level (PARTIAL)", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["missing_levels"][c].items()]) + [""]
    L += table(["class", "question", "state", "start basis", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["by_start_basis"][c], 3)]) + [""]
    L += table(["class", "Q3 drug start sign", "paths"], [[c, k, v] for c in CLASSES for k, v in p2["q3_start_signs"][c].items()]) + [""]
    L += table(["class", "question", "state", "net sign", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["net_signs"][c], 3)]) + [""]
    L += ["### Counter-evidence beside the paths (cleared statements of other polarities between the same two nodes)", ""]
    L += table(["class", "paths with", "steps with", "statements", "by polarity (step listings)"],
               [[c, v["paths_with"], v["steps_with"], v["statements"], json.dumps(v["by_polarity"], sort_keys=True)]
                for c, v in p2["counter_evidence"].items()]) + [""]
    L += ["### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)", ""]
    L += table(["class", "verification", "admission", "paths"], [[c] + r for c in CLASSES for r in split_rows(p2["weakest_link"][c], 2)]) + [""]
    L += ["### Convergence (Q1 and Q3) and ambiguity", ""]
    L += table(["class", "shared nodes", "with opposite signs", "start-end pairs", "pairs with opposite net signs"],
               [[c, p2["convergence"][c]["nodes"], p2["convergence"][c]["opposite_signs"], p2["ambiguity"][c]["pairs"],
                 p2["ambiguity"][c]["ambiguous"]] for c in CLASSES]) + [""]
    g = m["gap_register"]
    L += ["## Gap register", "",
          f"Start rows {g['level_rows']} (capped searches: {g['capped_starts']}); adaptations with UNKNOWN reversal: "
          f"{g['adaptation_reversal_unknown']}; cleared statements of other polarities into a construct: "
          f"{g['counter_into_construct']['statements']} ({json.dumps(g['counter_into_construct']['by_polarity'], sort_keys=True)}); "
          f"unmapped readout phrases {g['unmapped_readout_phrases']} from {g['unmapped_readout_records']} quarantined records "
          f"(by side: {json.dumps(g['unmapped_readout_by_side'], sort_keys=True)}).", ""]
    L += table(["question", "state", "missing transition (stepwise)", "starts"], split_rows(g["by_missing_transition"], 3)) + [""]
    L += table(["question", "state", "furthest level with skips", "starts"], split_rows(g["furthest_with_skips"], 3)) + [""]
    L += table(["question", "state", "class", "skipped transition", "paths"], split_rows(g["skipped_transitions"], 4)) + [""]
    L += table(["question", "state", "class", "missing level", "paths"], split_rows(g["missing_levels"], 4)) + [""]
    for r in g["no_start"]:
        L += [f"No start: {r['question']} {r['state']} (missing {r['missing']}; lasting {r['adaptations_lasting']}, "
              f"unknown reversal {r['adaptations_unknown_reversal']}, other {r['adaptations_other_reversal']}).", ""]
    L += ["## Interpretation: constructs beside their usable bridge C-terms (for reading only)", ""]
    L += table(["construct"] + [f"{c} paths" for c in CLASSES] + ["usable C-terms"],
               [[r["construct"]] + [r["paths"][c] for c in CLASSES] + ["; ".join(r["usable_c_terms"]) or "none"] for r in m["interpretation"]])
    return L


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    opts = {"r3": "store/r3b", "run": "P5Y"}
    check = "--check" in argv
    rest = [a for a in argv if a != "--check"]
    while rest:
        if rest[0] in ("--r3", "--run") and len(rest) > 1:
            opts[rest[0][2:]] = rest[1].replace("\\", "/").rstrip("/")
            rest = rest[2:]
        else:
            print(__doc__)
            return 2
    base = runs_dir(opts["run"])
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
    print("metrics.json and REPORT.md written;", json.dumps({"judging": m["judging"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
