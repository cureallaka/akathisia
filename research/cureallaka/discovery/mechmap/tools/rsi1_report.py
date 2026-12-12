"""RSI-1 report (HANDOFF-2026-10-13 T4): the generated block of runs/RSI-1/REPORT.md. Reads tracked JSON only:
runs/RSI-1/{metrics,diagnosis,dry-run,rules}.json and, for the judging-cost line, runs/P5N/ledger.json (phase r3f)
with runs/P5N/r3f-panel/{run.json,verdicts.jsonl}. Runs under tools/rsi1_guard.py (no network, no closed path).

    py -B discovery/mechmap/tools/rsi1_report.py [--check]   # REPORT.md's generated block; --check exits 1 when stale

No wall-clock time: the block names the last commit that touched its inputs (neither this tool nor REPORT.md is an
input, so committing the report leaves --check current). REPORT.md prose outside the block is hand-written and types
no number (COMMON RULES rule 8).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402

rsi1_guard.install(network=False)

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RUN = os.path.join(MM, "runs", "RSI-1")
P5N = os.path.join(MM, "runs", "P5N")
REPORT = os.path.join(RUN, "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi1_report.py) -->", "<!-- END GENERATED -->"
INPUTS = ["discovery/mechmap/runs/RSI-1/metrics.json", "discovery/mechmap/runs/RSI-1/diagnosis.json",
          "discovery/mechmap/runs/RSI-1/dry-run.json", "discovery/mechmap/runs/RSI-1/rules.json",
          "discovery/mechmap/runs/P5N/ledger.json", "discovery/mechmap/runs/P5N/r3f-panel/run.json",
          "discovery/mechmap/runs/P5N/r3f-panel/verdicts.jsonl"]
COST_CMD = ("py -B -c \"[…])\"")


def rj(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def producing_commit():
    r = subprocess.run(["git", "log", "-1", "--format=%H", "--", *INPUTS], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or None


def judging_cost(m):
    ph = rj(P5N, "ledger.json")["phases"]["r3f"]
    items = rj(P5N, "r3f-panel", "run.json")["items"]
    with open(os.path.join(P5N, "r3f-panel", "verdicts.jsonl"), encoding="utf-8") as f:
        v = [json.loads(x) for x in f if x.strip()]
    r3 = [x for x in v if x.get("route") == "R3"]
    n = m["new_candidates"]["total"]
    per, per_or = ph["costUsd"] / items, ph["openrouter_cost_usd"] / items
    return {"n": n, "items": items, "calls": ph["calls"], "cost": ph["costUsd"], "cost_or": ph["openrouter_cost_usd"],
            "per": per, "per_or": per_or, "total": n * per, "total_or": n * per_or, "r3_rows": len(r3), "rows": len(v),
            "r3_sum": sum(x.get("cost_usd") or 0 for x in r3), "s_called": sum(1 for x in r3 if x.get("s_called")),
            "by_seat": {k: (x["calls"], x["costUsd"]) for k, x in sorted(ph["by_seat"].items())}}


def m1_lines(m1):
    runs = sorted(m1["before"])
    L = ["| run | extracted | admitted before | admitted after | change | admit rate before | admit rate after "
         "| quarantined before | quarantined after |", "|---|---|---|---|---|---|---|---|---|"]
    t = {"e": 0, "ab": 0, "aa": 0, "qb": 0, "qa": 0}
    for r in runs:
        b, a = m1["before"][r], m1["after"][r]
        L.append(f"| {r} | {b['extracted']} | {b['admitted']} | {a['admitted']} | {a['admitted'] - b['admitted']:+d} "
                 f"| {b['admit_rate']} | {a['admit_rate']} | {b['quarantined']} | {a['quarantined']} |")
        for k, x in (("e", b["extracted"]), ("ab", b["admitted"]), ("aa", a["admitted"]), ("qb", b["quarantined"]),
                     ("qa", a["quarantined"])):
            t[k] += x
    L.append(f"| all | {t['e']} | {t['ab']} | {t['aa']} | {t['aa'] - t['ab']:+d} | {round(t['ab'] / t['e'], 4)} "
             f"| {round(t['aa'] / t['e'], 4)} | {t['qb']} | {t['qa']} |")
    d = m1["delta_quarantined_by_reason"]
    reasons = sorted({k for r in runs for k in d[r]})
    L += ["", "Quarantine change by reason (after minus before; reasons with any change):", "",
          "| reason | " + " | ".join(runs) + " | all |", "|---|" + "---|" * (len(runs) + 1)]
    for k in reasons:
        row = [d[r].get(k, 0) for r in runs]
        if any(row):
            L.append(f"| {k} | " + " | ".join(f"{x:+d}" if x else "0" for x in row) + f" | {sum(row):+d} |")
    return L


def block(m, diag, dry, rules, cost, commit):
    m1, m2, m3, m4, nc = m["M1"], m["M2"], m["M3"], m["M4"], m["new_candidates"]
    L = [BEGIN, "", f"Inputs: `runs/RSI-1/{{metrics,diagnosis,dry-run,rules}}.json`, `runs/P5N/ledger.json` (phase r3f), "
         f"`runs/P5N/r3f-panel/{{run.json,verdicts.jsonl}}`; last commit touching them `{commit}`. Resolution "
         f"`{rules['resolution']}`; metrics schema `{m['schema']}`.",
         "", "Rules, in order (" + rules["decision"] + "):", ""]
    for r in sorted(rules["rules"], key=lambda x: x["order"]):
        L.append(f"{r['order']}. `{r['id']}` on {r['applies_to']} ({', '.join(r['kinds'])})")
    L += ["", "**M1, admission** (`py -B discovery/mechmap/tools/rsi1_store.py --check` regenerates metrics.json):", ""]
    L += m1_lines(m1)
    grades = sorted({g for s in ("newly_admitted", "baseline_store_r3e_admitted") for g in m2[s]["by_grade"]})
    L += ["", "**M2, database corroboration** (rule: " + m2["rule"] + f"; R1 triples {m2['r1_triples']}):", "",
          "| set | statements | " + " | ".join(grades) + " | exact share | exact-or-family share |",
          "|---|---|" + "---|" * (len(grades) + 2)]
    for s, name in (("newly_admitted", "newly admitted"), ("baseline_store_r3e_admitted", "baseline, store r3e admitted")):
        x = m2[s]
        L.append(f"| {name} | {x['statements']} | " + " | ".join(str(x["by_grade"].get(g, 0)) for g in grades)
                 + f" | {x['exact_share']} | {x['exact_or_family_share']} |")
    L += ["", f"**M3, regressions** (key {', '.join(m3['key_fields'])}): {m3['regressions']}; r3e same {m3['r3e']['same']} of "
          f"{m3['r3e']['before_admitted']} (changed {len(m3['r3e']['changed'])}, missing {len(m3['r3e']['missing'])}); r3f same "
          f"{m3['r3f']['same']} of {m3['r3f']['before_admitted']} (changed {len(m3['r3f']['changed'])}, missing "
          f"{len(m3['r3f']['missing'])}); projection rows identical {m3['projection_rows_identical']} of {m3['projection_rows_before']}.",
          "", f"**M4, cost**: model calls {m4['model_calls']}; spend ${m4['spend_usd']}; live requests by host "
          f"{kv(m4['live_requests_by_host'])}. Dry run: predicted distinct URLs {kv(dry['predicted_by_host_and_lookup'])}, label "
          f"bound {dry['label_requests_upper_bound']}, with the bound {kv(dry['predicted_with_label_bound_by_host'])}; caps "
          f"{kv(dry['caps'])}; deferred hosts {', '.join(dry['deferred_hosts']) or 'none'}. Points: {m4['points_source']}."]
    L += ["", f"**New candidates** (`store/rsi1/`, RSI1_CANDIDATE, unjudged): {nc['total']}; by run {kv(nc['by_run'])}; by rule "
          f"{kv(nc['by_rules'])}; by relation {kv(nc['by_relation'])}; by subject level {kv(nc['by_subject_level'])}; by object "
          f"level {kv(nc['by_object_level'])}."]
    b, a = m1["before"], m1["after"]
    up = all(a[r]["admitted"] > b[r]["admitted"] for r in b)
    pts = {k: round(100 * (m2["newly_admitted"][k] - m2["baseline_store_r3e_admitted"][k]), 2)
           for k in ("exact_share", "exact_or_family_share")}
    L += ["", f"**Adoption-rule inputs** (`registry/rsi-v1.json` `adoption_rule`; the decision is the orchestrator's): admitted "
          f"rises in every run: {'yes' if up else 'no'}; M2 newly admitted minus baseline, in points: exact {pts['exact_share']:+}, "
          f"exact-or-family {pts['exact_or_family_share']:+}; M3 regressions {m3['regressions']}."]
    sc = diag["by_run_scope"]
    parts = sorted(sc)
    scopes = sorted({k for p in parts for k in sc[p]}, key=lambda k: (-sum(sc[p].get(k, 0) for p in parts), k))
    L += ["", "**Diagnosis by scope** (quarantined rows before the fix, one failing mention each; "
          "`py -B discovery/mechmap/tools/rsi1_diagnose.py report --check`):", "",
          "| scope | " + " | ".join(parts) + " | all |", "|---|" + "---|" * (len(parts) + 1)]
    for k in scopes:
        row = [sc[p].get(k, 0) for p in parts]
        L.append(f"| {k} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
    L += ["", "**Diagnosis by cause** (both runs):", "", "| cause | scope | rows | distinct names |", "|---|---|---|---|"]
    for k, v in sorted(diag["causes"].items(), key=lambda kv_: (-kv_[1]["mentions"], kv_[0])):
        L.append(f"| {k} | {v['scope']} | {v['mentions']} | {v['distinct_names']} |")
    nr = dry["no_registered_name"]
    L += ["", "**Unregistered names** (NO_REGISTERED_NAME; LOOKED_UP = a cached negative from the name's own lookup):"]
    for p in sorted(nr):
        x = nr[p]
        L.append(f"- {p}: rows {x['rows']}, by state {kv(x['by_state'])} (distinct names {kv(x['distinct_by_state'])}); never "
                 f"looked up by route {kv(x['never_looked_up_route'])}; requests under v4 {x['predicted_requests_under_v4']}; a "
                 f"ChEMBL route for them would send {kv(x['hypothetical_chembl_route_for_never_looked_up']['uncached_search_urls_by_host'])} "
                 "uncached searches (not sent).")
    c = cost
    L += ["", f"**Judging cost** (an owner budget request; nothing was judged): {c['n']} newly admitted statements x "
          f"${c['per']:.6f} per item = **${c['total']:.2f}** at seat prices (OpenRouter-billed basis ${c['per_or']:.6f} per item, "
          f"${c['total_or']:.2f}). Per item = the P5N ledger's r3f judging phase, ${c['cost']} over {c['calls']} calls (by seat "
          + ", ".join(f"{k} {n_} calls ${u}" for k, (n_, u) in c["by_seat"].items()) + f"), / {c['items']} items "
          f"(`r3f-panel/run.json`; verdict rows {c['rows']}, route R3 {c['r3_rows']}, their cost_usd sum ${c['r3_sum']:.6f}; seat S "
          f"called on {c['s_called']}). Command: `{COST_CMD}`",
          "", END]
    return "\n".join(L) + "\n"


def render_report(blk):
    if os.path.exists(REPORT):
        with open(REPORT, encoding="utf-8") as f:
            cur = f.read().replace("\r\n", "\n")
        if BEGIN in cur and END in cur:
            pre = cur.split(BEGIN)[0]
            post = cur.split(END, 1)[1].lstrip("\n")
            return pre + blk + ("\n" + post if post else "")
        return cur.rstrip("\n") + "\n\n" + blk
    return "# Mechanism Map RSI-1 — report\n\n" + blk


def main():
    m = rj(RUN, "metrics.json")
    blk = block(m, rj(RUN, "diagnosis.json"), rj(RUN, "dry-run.json"), rj(RUN, "rules.json"), judging_cost(m),
                producing_commit())
    text = render_report(blk)
    if "--check" in sys.argv[1:]:
        ok = os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read().replace("\r\n", "\n") == text
        print("rsi1_report --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi1_report: wrote", os.path.relpath(REPORT, ROOT))


if __name__ == "__main__":
    main()
