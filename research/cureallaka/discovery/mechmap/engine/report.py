"""P5x engine: metrics and the generated block of the report (HANDOFF-2026-10-06c T5). EXPLORATORY; nothing is ranked.

    py -B discovery/mechmap/engine/report.py           # runs/P5X/metrics.json and the generated block of REPORT.md
    py -B discovery/mechmap/engine/report.py --check   # exit 1 when either is stale

Reads only generated files (runs/P5X: queue.json, the pass-2 outputs, judging/verdicts.jsonl, ledger.json), the
pass-2 graph's admission and exclusion counts, and bridge-v1.json (constructs beside their usable C-terms, for
reading only; never used in the search). No wall-clock timestamp. Prose outside the markers is kept as written.
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graph import LABEL, MM, Graph, dumps_doc, load_inputs, load_registry, read_jsonl  # noqa: E402
from run import QUARANTINE, RUNS, ends_of  # noqa: E402

BEGIN = "<!-- BEGIN GENERATED (engine/report.py) -->"
END = "<!-- END GENERATED -->"
TITLE = "# Mechanism Map P5x: exploratory engine run on the D2-MSN slice (EXPLORATORY)\n"
LIST_MAX = 50
INPUTS = ("store/v3/statements-b.jsonl.gz", "store/v2/admission.jsonl", "store/r3/statements-b.jsonl",
          "store/r3/gate.jsonl", "registry/routes-v4.json", "registry/engine-x-v1.json", "registry/templates-v3.json",
          "registry/vocab-v3.json", "registry/bridge-v1.json", "runs/P0/engagement/drugs.json",
          "runs/P5X/judging/verdicts.jsonl")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def load(base, name, jsonl=False):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        return None
    return read_jsonl(p) if jsonl else json.load(open(p, encoding="utf-8"))


def qs(p):
    return f"{p['question']}|{p['state']}"


def usable_cterms(bridge):
    out = collections.defaultdict(list)
    for c in bridge["c_terms"]:
        for mid, m in sorted(c["mappings"].items()):
            if not m.get("unusable"):
                out[m["construct"]].append(f"{c['c_term']} {mid}")
    for s in bridge["separability_endpoints"]:
        out[s["construct"]].append(f"separability endpoint ({s['for_gate']})")
    return out


def metrics(base=RUNS, mm=MM, inp=None):
    q = load(base, "queue.json")
    full = load(base, "paths.jsonl", True)
    short = load(base, "shortcut-paths.jsonl", True)
    conv = load(base, "convergence.json")
    amb = load(base, "ambiguity.json")
    gaps = load(base, "gap-register.jsonl", True)
    verdicts = load(base, os.path.join("judging", "verdicts.jsonl"), True) or []
    ledger = load(base, "ledger.json")
    inp = inp or load_inputs(mm)
    g = Graph(inp, 2)
    queued = {r["stmt_id"]: r for r in (q or {}).get("queue", [])}
    m = {"label": LABEL, "schema": "mechmap/p5x/metrics/v1", "registry": "engine-x-v1.json",
         "inputs_sha256": {k: sha(os.path.join(mm, k)) for k in INPUTS}}
    m["inputs_sha256"]["work/store-r3/quarantine.jsonl (gitignored)"] = sha(QUARANTINE)
    if q:
        m["pass1"] = {"candidate_paths": q["pass1"]["candidate_paths"], "gated_on_candidate_paths": q["gated_on_candidate_paths"],
                      "gated_on_candidate_paths_by_route": q["gated_on_candidate_paths_by_route"], "queued": q["queued"],
                      "graph": q["pass1"]["graph"],
                      "by_start": [{k: r[k] for k in ("question", "state", "start", "paths_full", "paths_shortcut", "capped",
                                                       "furthest_level_full", "furthest_level_with_shortcuts")}
                                   for r in q["pass1"]["by_start"]]}
    by_state = collections.Counter(v.get("final_state") for v in verdicts)
    by_route = collections.defaultdict(collections.Counter)
    for v in verdicts:
        by_route[queued.get(v.get("stmt_id"), {}).get("route")][v.get("final_state")] += 1
    m["judging"] = {"queued": len(queued), "judged": len(verdicts), "not_judged": len(set(queued) - {v.get("stmt_id") for v in verdicts}),
                    "by_final_state": dict(sorted(by_state.items(), key=lambda kv: str(kv[0]))),
                    "by_route": {str(k): dict(sorted(c.items(), key=lambda kv: str(kv[0]))) for k, c in sorted(by_route.items(), key=lambda kv: str(kv[0]))},
                    "arbiter_calls": sum(1 for v in verdicts if v.get("arbiter_called")),
                    "cleared_used_in_pass2": g.admission_counts.get("CLEARED", 0)}
    ph = ((ledger or {}).get("phases") or {}).get("judging")
    m["spend"] = None if not ph else {"phase": "judging", "calls": ph["calls"], "cost_usd_seat_prices": ph["costUsd"],
                                      "openrouter_reported_usd": ph.get("openrouter_cost_usd"), "void_calls": ph.get("void_calls"),
                                      "by_seat": {k: {"calls": v["calls"], "cost_usd": v["costUsd"]} for k, v in sorted(ph["by_seat"].items())},
                                      "cap_usd": load_registry("engine-x-v1.json", os.path.join(mm, "registry"))["cap_usd"]}
    if full is None or short is None:
        m["pass2"] = None
        return m
    tables = {"full": full, "shortcut": short}
    p2 = {"graph": {"statements_usable": len(g.usable), "by_admission": dict(sorted(g.admission_counts.items())),
                    "excluded_by_reason": dict(g.excluded)}}
    for key, fn in (("paths", qs), ("through_focus", lambda p: f"{qs(p)}|{p['through_focus']}"),
                    ("net_signs", lambda p: f"{qs(p)}|{p['net_sign']}"),
                    ("weakest_link", lambda p: f"{(p['weakest_link'] or {}).get('verification')}|{(p['weakest_link'] or {}).get('admission')}"),
                    ("ends", lambda p: p["end"]), ("starts", lambda p: f"{qs(p)}|{p['start']}")):
        p2[key] = {t: dict(sorted(collections.Counter(fn(p) for p in ps).items())) for t, ps in tables.items()}
    p2["skips"] = dict(sorted(collections.Counter(s for p in short for s in p["skips"]).items()))
    p2["convergence"] = {t: {"nodes": len(conv[t]), "opposite_signs": sum(1 for r in conv[t] if r["opposite_signs"])} for t in tables}
    p2["ambiguity"] = {t: {"pairs": amb["pairs_" + t], "ambiguous": len(amb[t])} for t in tables}
    m["pass2"] = p2
    lv = [r for r in gaps if r["kind"] == "LEVEL"]
    ur = [r for r in gaps if r["kind"] == "UNMAPPED_READOUT"]
    m["gap_register"] = {
        "level_rows": len(lv),
        "by_missing_transition": dict(sorted(collections.Counter(f"{qs(r)}|{r['missing_transition']}" for r in lv).items())),
        "furthest_full": dict(sorted(collections.Counter(f"{qs(r)}|{r['furthest_level_full']}" for r in lv).items())),
        "furthest_with_shortcuts": dict(sorted(collections.Counter(f"{qs(r)}|{r['furthest_level_with_shortcuts']}" for r in lv).items())),
        "capped_starts": sum(1 for r in lv if r["capped"]),
        "no_start": [{k: v for k, v in r.items() if k != "label"} for r in gaps if r["kind"] == "NO_START"],
        "adaptation_reversal_unknown": sum(1 for r in gaps if r["kind"] == "ADAPTATION_REVERSAL_UNKNOWN"),
        "unmapped_readout_phrases": len(ur), "unmapped_readout_records": sum(r["records"] for r in ur),
        "unmapped_readout_by_side": dict(sorted(sum((collections.Counter(r["sides"]) for r in ur), collections.Counter()).items())),
    }
    cts = usable_cterms(inp.bridge)
    m["interpretation"] = [{"construct": c, "paths_full": p2["ends"]["full"].get(c, 0), "paths_shortcut": p2["ends"]["shortcut"].get(c, 0),
                            "usable_c_terms": cts.get(c, [])} for c in ends_of(inp.bridge)]
    return m


# ---------------------------------------------------------------- the generated block
def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return out


def split_key(d, n):
    return [k.split("|", n - 1) + [v] for k, v in d.items()]


def block(m):
    L = [f"All tables: label {LABEL}. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked.", ""]
    if m.get("pass1"):
        p = m["pass1"]
        L += ["## Pass 1 (admitted and GATED statements) and the queue", "",
              f"Candidate paths: {p['candidate_paths']}. GATED statements on candidate paths: {p['gated_on_candidate_paths']} "
              f"(by route: {json.dumps(p['gated_on_candidate_paths_by_route'], sort_keys=True)}); queued: {p['queued']}.", ""]
        L += table(["question", "state", "start", "full", "shortcut", "capped", "furthest (full)", "furthest (shortcuts)"],
                   [[r["question"], r["state"], r["start"], r["paths_full"], r["paths_shortcut"], r["capped"],
                     r["furthest_level_full"], r["furthest_level_with_shortcuts"]] for r in p["by_start"]]) + [""]
    j, s = m["judging"], m["spend"]
    L += ["## On-demand judging", "",
          f"Queued {j['queued']}, judged {j['judged']}, not judged {j['not_judged']}; arbiter calls {j['arbiter_calls']}; "
          f"CLEARED statements used in pass 2 (R3 and on-demand): {j['cleared_used_in_pass2']}.", ""]
    L += table(["route", "final state", "statements"], [[r, st, n] for r, c in j["by_route"].items() for st, n in c.items()]) + [""]
    if s:
        L += [f"Spend (seat prices): ${s['cost_usd_seat_prices']} of the ${s['cap_usd']} cap; OpenRouter reported "
              f"${s['openrouter_reported_usd']}; calls {s['calls']}, void {s['void_calls']}.", ""]
        L += table(["seat", "calls", "cost USD"], [[k, v["calls"], v["cost_usd"]] for k, v in s["by_seat"].items()]) + [""]
    else:
        L += ["Spend: no judging phase in the seat ledger.", ""]
    p2 = m.get("pass2")
    if not p2:
        return L + ["Pass 2: not run."]
    L += ["## Pass 2 (admitted and CLEARED statements only)", "",
          f"Usable statements: {p2['graph']['statements_usable']} ({json.dumps(p2['graph']['by_admission'], sort_keys=True)}).", ""]
    L += table(["excluded because", "statements"], [[k, v] for k, v in p2["graph"]["excluded_by_reason"].items() if v]) + [""]
    qstates = sorted(set(p2["paths"]["full"]) | set(p2["paths"]["shortcut"]) | {k.rsplit("|", 1)[0] for k in m["gap_register"]["furthest_full"]})
    L += ["### Paths per question and state (full paths and SHORTCUT paths are separate tables in the files)", ""]
    L += table(["question", "state", "full paths", "shortcut paths"],
               [qs_.split("|") + [p2["paths"]["full"].get(qs_, 0), p2["paths"]["shortcut"].get(qs_, 0)] for qs_ in qstates]) + [""]
    L += table(["table", "question", "state", "through the focus target", "paths"],
               [[t] + r for t, d in p2["through_focus"].items() for r in split_key(d, 3)]) + [""]
    L += table(["table", "question", "state", "net sign", "paths"], [[t] + r for t, d in p2["net_signs"].items() for r in split_key(d, 3)]) + [""]
    L += ["### Weakest link (lowest verification, then GATED-cleared before TRAVERSE)", ""]
    L += table(["table", "verification", "admission", "paths"], [[t] + r for t, d in p2["weakest_link"].items() for r in split_key(d, 2)]) + [""]
    L += table(["level skip (SHORTCUT)", "occurrences"], [[k, v] for k, v in p2["skips"].items()]) + [""]
    L += ["### Convergence (Q1 and Q3) and ambiguity", ""]
    L += table(["table", "shared nodes", "with opposite signs", "start-end pairs", "pairs with opposite net signs"],
               [[t, p2["convergence"][t]["nodes"], p2["convergence"][t]["opposite_signs"], p2["ambiguity"][t]["pairs"],
                 p2["ambiguity"][t]["ambiguous"]] for t in ("full", "shortcut")]) + [""]
    gr = m["gap_register"]
    L += ["## Gap register", "",
          f"Start rows {gr['level_rows']} (capped searches: {gr['capped_starts']}); adaptations with UNKNOWN reversal: "
          f"{gr['adaptation_reversal_unknown']}; unmapped readout phrases {gr['unmapped_readout_phrases']} from "
          f"{gr['unmapped_readout_records']} quarantined records (by side: {json.dumps(gr['unmapped_readout_by_side'], sort_keys=True)}).", ""]
    L += table(["question", "state", "missing transition (full steps)", "starts"], split_key(gr["by_missing_transition"], 3)) + [""]
    L += table(["question", "state", "furthest level with shortcuts", "starts"], split_key(gr["furthest_with_shortcuts"], 3)) + [""]
    for r in gr["no_start"]:
        L += [f"No start: {r['question']} {r['state']} (missing {r['missing']}; lasting {r['adaptations_lasting']}, "
              f"unknown reversal {r['adaptations_unknown_reversal']}, other {r['adaptations_other_reversal']}).", ""]
    L += ["## Interpretation: constructs beside their usable bridge C-terms (for reading only)", ""]
    L += table(["construct", "full paths", "shortcut paths", "usable C-terms"],
               [[r["construct"], r["paths_full"], r["paths_shortcut"], "; ".join(r["usable_c_terms"]) or "none"] for r in m["interpretation"]])
    return L


def render(m, current=None):
    gen = BEGIN + "\n" + "\n".join(block(m)) + "\n" + END
    if current and BEGIN in current and END in current:
        a, rest = current.split(BEGIN, 1)
        return a + gen + rest.split(END, 1)[1]
    return TITLE + "\n" + gen + "\n"


def main(argv):
    m = metrics()
    mtext = dumps_doc(m)
    rp = os.path.join(RUNS, "REPORT.md")
    cur = open(rp, encoding="utf-8").read() if os.path.exists(rp) else None
    rtext = render(m, cur)
    mp = os.path.join(RUNS, "metrics.json")
    if argv[:1] == ["--check"]:
        mcur = open(mp, encoding="utf-8").read() if os.path.exists(mp) else None
        stale = [n for n, a, b in (("metrics.json", mcur, mtext), ("REPORT.md", cur, rtext)) if a != b]
        print("report --check: " + ("OK" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    os.makedirs(RUNS, exist_ok=True)
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(mtext)
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write(rtext)
    print("metrics.json and REPORT.md written;", json.dumps({k: m[k] for k in ("judging",)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
