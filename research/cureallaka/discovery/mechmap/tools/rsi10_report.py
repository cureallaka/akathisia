"""RSI-10 report (HANDOFF-2026-10-19d §7 T3; its T3-b by D-092): the generated block of runs/RSI-10/REPORT.md, from the
build the orchestrator adopted (store/rsi10, D-091; rsi10-check, D-093) and registry/targets.json as tools/rsi10_yields.py
wrote it (T3-a). Reads tracked files only; offline: runs under tools/rsi5_guard.py installed with no URL, as
rsi10_yields.py does (it runs no R3 chain).

    py -B discovery/mechmap/tools/rsi10_report.py [--check]   # writes the block; --check exits 1 when REPORT.md is stale

No wall-clock time and no commit id read from git in the block: it names each input by the sha256 of its LF bytes. The
prose and the API card above the block are hand-written and type no number (COMMON RULES rule 8). The tool exits 2 when
the prose runs past PROSE_MAX lines, when a digit in the title, prose or card stands outside an id (ID_PATTERNS), or when
the card lacks a sentence it must carry (CARD_MUST; D-086's sentence must also be in the store manifest's id_grammar).
The block prints entity ids, store labels, rule codes and counts; never a quote and never a mention as written. The
only hand-written text it prints is S10's: the UNSURE flag's reason and the statement notes (new-pairs.json, held
quote-free by rsi10_metrics' QUOTE_RUN test). tools/validate.py's check() is rerun in-process over store/rsi10 in both
modes (D-093's validate item), so its counts carry this tool's command.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

G.install(urls=())
import validate as V  # noqa: E402  (check, CODES; its import reads registry/terms-v1.json only)

MM = os.path.normpath(os.path.join(HERE, ".."))
REPORT = os.path.join(MM, "runs", "RSI-10", "REPORT.md")
BEGIN, END = "<!-- BEGIN GENERATED (tools/rsi10_report.py) -->", "<!-- END GENERATED -->"
CARD = "## API card"
TOOL = "py -B discovery/mechmap/tools/rsi10_report.py --check"
CHECKS = ["py -B discovery/mechmap/tools/rsi10_rules.py --check", "py -B discovery/mechmap/tools/rsi10_pairs.py --check",
          "py -B discovery/mechmap/tools/rsi10_selftest.py", "py -B discovery/mechmap/tools/rsi10_store.py --check",
          "py -B discovery/mechmap/tools/rsi10_metrics.py --check", "py -B discovery/mechmap/tools/rsi10_yields.py --check",
          TOOL]
VALIDATE = "py -B discovery/mechmap/tools/validate.py --projection discovery/mechmap/store/rsi10/statements-b.jsonl"
INPUTS = ["runs/RSI-10/metrics.json", "runs/RSI-10/new-pairs.json", "runs/RSI-10/pairs-t1.json",
          "store/rsi10/manifest.json", "store/rsi10/statements-b.jsonl", "store/rsi10/entities.jsonl",
          "registry/targets.json"]
STMT_KEYS = ("stmt_id", "row", "subject", "relation", "sign", "polarity", "state", "object", "note")
PROSE_MAX = 20
D086 = "a cx: id is a physical complex only when its shape is COMPLEX"
CARD_MUST = (D086, "D-069", "D-073", "D-076", "D-077", "D-085", "D-089", "D-091", "D-093", "C6-004", "UNSURE",
             "S-2174779a187b0f31", "two site rows behind one statement", "items 1–3 and 6 MATCH", "--projection")
# ids a hand-written line may carry; every other digit is a typed number. D-093's item labels are the check's own
# item names, not counts; the counts they stand for are in the block.
ID_PATTERNS = [r"items 1–3 and 6", r"HANDOFF-\d{4}-\d{2}-\d{2}[a-z]?", r"S-[0-9a-f]{16}", r"(?i)rsi\d+[a-z]?",
               r"\bRSI-\d+[a-z]?\b", r"\bD-\d{3}\b", r"\bC\d(?:-\d{3})?\b", r"\bT\d[a-z]?(?:-[a-z0-9]+)?\b",
               r"\b[ABFGMPRS]\d+[a-z]?\b", r"\br\d\b", r"\bv\d+\b", r"\bblocked-\d\b", r"\bC\d_[A-Z_]+"]


def lf(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def rj(rel):
    return json.loads(lf(rel).decode("utf-8"))


def jl(rel):
    return [json.loads(x) for x in lf(rel).decode("utf-8").splitlines() if x.strip()]


def sha16(rel):
    return hashlib.sha256(lf(rel)).hexdigest()[:16]


def kv(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) if d else "none"


def cell(v):
    if isinstance(v, dict):
        v = f"{v['id']} {v.get('label')}" if "id" in v else kv(v)
    return "-" if v is None or v == "" else str(v).replace("|", "/")


def stop(msg):
    sys.exit("rsi10_report: " + msg)


def ruling_of(pair):
    return pair.split("-", 1)[0]


def validate_counts(lines):
    """codes of tools/validate.py's check() over the given statement records, default mode and projection mode."""
    out = []
    for projection in (False, True):
        c = collections.Counter(code for s in lines for code, _ in V.check(s, projection))
        out.append(dict(sorted(c.items())))
    return out


def block():
    m, np_, pt, man, stmts, ents, tg = (jl(p) if p.endswith(".jsonl") else rj(p) for p in INPUTS)
    m1, m2, m3, m4, m5, m6 = (m[k] for k in ("M1", "M2", "M3", "M4", "M5", "M6"))
    ts = tg["targets"]
    ruled = {t["target"]: t for t in ts if isinstance(t.get("ruling"), dict)}
    mine = [t for t in ts if t.get("yield", {}).get("cycle") == "RSI-10"]
    target_of = {}
    for p in pt["pairs"]:
        names = {x.split(" ", 1)[1] for r in p["rows"] for x in r["targets"]}
        if len(names) != 1:
            stop(f"pair {p['pair']} sits in targets {sorted(names)}")
        target_of[p["pair"]] = names.pop()
    r = m1["rows"]
    if r["admitted_rows"] + r["held_rows"] + r["p4_listed_rows"] != r["table_rows"] or r != {
            k: man["counts"][k] for k in r}:
        stop("metrics.json M1.rows and the store manifest's counts disagree or do not partition the table")
    L = [BEGIN, "",
         "Inputs (sha256 of LF bytes, first 16): " + "; ".join(f"`{p}` {sha16(p)}" for p in INPUTS) + ". "
         f"`{CHECKS[3]}` rebuilds store/rsi10 offline; `{m['check']}` rebuilds metrics.json and new-pairs.json; "
         f"`{CHECKS[5]}` rebuilds targets.json; `{TOOL}` rebuilds this block. Rules {m['rules']}, pair list "
         f"{m['pairs_version']}, store {m['store']}, metrics {m['tool']}; store label {man['label']}, inert {man['inert']}.",
         "", "**M1, admission** (store/rsi10's new statements against the manifest's admission record; a statement "
             "counts once, under its ruling):", "",
         "| Ruling | Targets (registry/targets.json) | Verdict | Pairs | Rows admitted | New statements |",
         "|---|---|---|---|---|---|"]
    for ru, b in sorted(m1["by_ruling_manifest"].items()):
        if b["statements"] != m1["by_ruling"][ru]:
            stop(f"M1 by_ruling and by_ruling_manifest disagree on {ru}")
        names = sorted(t for t, e in ruled.items() if e["ruling"]["item"] == ru)
        verdicts = sorted({ruled[t]["ruling"]["verdict"] for t in names})
        L.append(f"| {ru} | {', '.join(names)} | {', '.join(verdicts)} | {len(b['pairs'])} | {b['rows']} | "
                 f"{b['statements']} |")
    behind = []
    for s in m1["statements_behind_2plus_rows"]:
        rows = sorted((pair, k) for ru, by_pair in man["admitted_rows"].items() for pair, by_row in by_pair.items()
                      for k, ids in by_row.items() if s in ids)
        behind.append(f"{s} (pair {', '.join(sorted({p for p, _ in rows}))}; rows "
                      + ", ".join(f"`{k}`" for _, k in rows) + ")")
    L += ["", f"- new statements {m1['new_statements']}, all {man['label']}; admission-table rows {r['table_rows']}: "
              f"admitted {r['admitted_rows']}, held {r['held_rows']}, P4-listed {r['p4_listed_rows']} "
              f"({r['p4_listed_statements']} statements); unexplained new statements "
              f"{len(m1['unexplained_new_statements'])}; the manifest's stmt ids equal the store's: "
              f"{m1['manifest_stmt_ids_equal_store']}",
          f"- statements behind two or more admitted rows ({len(behind)}): " + ("; ".join(behind) or "none"),
          "- given rulings: " + "; ".join(f"{k}: {v}" for k, v in m1["given_rulings"].items()),
          "", "**Held** (store/rsi10/manifest.json `held_by_rule`; a held row stays in the manifest, never in the store):",
          "", "| Rule | Pairs | Rows | Rows by ruling |", "|---|---|---|---|"]
    held_total = 0
    for rule, by_pair in sorted(man["held_by_rule"].items()):
        n = sum(len(v) for v in by_pair.values())
        if (len(by_pair), n) != (m1["held_by_rule"][rule]["pairs"], m1["held_by_rule"][rule]["rows"]):
            stop(f"held rule {rule}: the manifest and metrics.json disagree")
        held_total += n
        by_ru = collections.Counter()
        for pair, v in by_pair.items():
            by_ru[ruling_of(pair)] += len(v)
        L.append(f"| {rule} | {len(by_pair)} | {n} | {kv(dict(sorted(by_ru.items())))} |")
    if held_total != r["held_rows"]:
        stop("held rows do not sum to the manifest's held_rows")
    p4 = collections.Counter(x["reason"] for v in man["p4_listed"].values() for x in v.values())
    L += ["", f"- P4-listed, not added ({man['p4_rule'].split(':', 1)[0]}): pairs {len(man['p4_listed'])}, rows "
              f"{sum(p4.values())}, by reason {kv(dict(sorted(p4.items())))}",
          "", f"**M2, database corroboration** ({m2['rule']}):", "",
          "| Statements | Count | Grades | Exact share | Exact or family share |", "|---|---|---|---|---|"]
    for k, s in [("rsi10_new", m2["rsi10_new"])] + sorted(m2["by_ruling"].items()):
        L.append(f"| {k} | {s['statements']} | {kv(s['by_grade'])} | {s['exact_share']} | {s['exact_or_family_share']} |")
    ps = m3["protected_stores"]
    L += ["", f"**M3, regressions** against {m3['against']}: {m3['regressions']}; "
              + "; ".join(f"{f}: store/rsi9 lines {p['rsi9_lines']} (as pinned {p['rsi9_line_count_as_pinned']}), "
                          f"store/rsi10 lines {p['rsi10_lines']}, prefix lines compared {p['prefix_lines_compared']}, "
                          f"differing {len(p['prefix_lines_differing'])}" for f, p in m3["prefix"].items())
              + f"; protected stores {', '.join(ps['stores'])}: git status entries {len(ps['git_status_porcelain'])}; "
              f"{ps['external']}.",
          "", f"**M4, cost**: model calls {m4['model_calls']}, requests {m4['requests']}, network {m4['network']}, "
              f"spend ${m4['usd']}; points {m4['points']}."]
    s = np_["summary"]
    if (s["verdicts"], s["unsure"], s["wrong_admitted"], s["pairs"]) != (m5["verdicts"], m5["unsure"],
                                                                          m5["wrong_admitted"], m5["pairs"]):
        stop("new-pairs.json's summary and metrics.json M5 disagree")
    L += ["", f"**M5, precision list** (`runs/RSI-10/new-pairs.json`; {np_['unit']}):", "",
          f"- pairs {s['pairs']} ({kv(s['pairs_by_ruling'])}); statements {s['statements']} (store "
          f"{s['admitted_statements_store']}); verdicts {kv(s['verdicts'])}; by ruling "
          + "; ".join(f"{ru} {kv(v)}" for ru, v in s["verdicts_by_ruling"].items())
          + f"; WRONG admitted {len(s['wrong_admitted'])}; flags set on judged pairs {kv(s['flags_set_on_judged'])}; "
          f"statement notes {s['statement_notes']}; errors {len(s['errors'])}",
          "- admitted and flagged: " + ("; ".join(f"{u['pair']} ({ruling_of(u['pair'])}, {target_of[u['pair']]}) "
                                                  f"UNSURE, S10's reason: \"{u['reason']}\"" for u in s["unsure"])
                                        or "none"),
          "- statement notes (S10's findings, not verdicts): "
          + ("; ".join(f"{p['pair']} {x['stmt_id']}: \"{x['note']}\"" for p in np_["pairs"] for x in p["statements"]
                       if x.get("note")) or "none"),
          "", "| Pair | Ruling | Target | Verdict | Statement | Subject | Relation, sign | Object | Context |",
          "|---|---|---|---|---|---|---|---|---|"]
    for p in np_["pairs"]:
        for x in p["statements"]:
            ctx = "; ".join(f"{k} {cell(v)}" for k, v in x.items() if k not in STMT_KEYS)
            L.append(f"| {p['pair']} | {p['ruling']} | {target_of[p['pair']]} | {p['verdict']} | {x['stmt_id']} | "
                     f"{cell(x['subject'])} | {x['relation']} {x['sign']} | {cell(x['object'])} | {cell(ctx)} |")
    n9 = man["rsi9_lines"]
    new_e, new_s = ents[n9["entities.jsonl"]:], stmts[n9["statements-b.jsonl"]:]
    if len(new_s) != m1["new_statements"] or {x["stmt_id"] for x in new_s} != {
            i for b in man["admitted_by_ruling"].values() for i in b["stmt_ids"]}:
        stop("store/rsi10's lines after store/rsi9's prefix are not the manifest's admitted statements")
    if D086 not in man["id_grammar"]:
        stop("D-086's sentence is not in store/rsi10/manifest.json id_grammar")
    cx = [e for e in new_e if e["id"].startswith("cx:")]
    tag = {"cx:GROUP:": "GROUP", "cx:COMBINATION:": "COMBINATION", "cx:GENOTYPE:": "GENOTYPE"}
    grammar_off = [e["id"] for e in cx if e.get("shape") != next((v for k, v in tag.items() if e["id"].startswith(k)),
                                                                   "COMPLEX") or e.get("kind") != e.get("shape")]
    raw = [e["id"] for e in new_e if re.search(r"\b(UBERON|CL):\d", e.get("label") or "")]
    L += ["", f"**New entities** (`store/rsi10/entities.jsonl` lines after store/rsi9's {n9['entities.jsonl']}; P2 id "
              f"grammar, D-086): lines {len(new_e)}, by kind {kv(dict(sorted(collections.Counter(e['kind'] for e in new_e).items())))}; "
              f"cx: ids {len(cx)}, by shape {kv(dict(sorted(collections.Counter(e.get('shape') for e in cx).items())))}; "
              f"cx: ids whose shape is missing or disagrees with the id's tag or kind {len(grammar_off)}; labels "
              f"holding a raw UBERON/CL id {len(raw)}.", "",
          "| Id | Kind | Shape | Label | Members |", "|---|---|---|---|---|"]
    for e in new_e:
        if e["kind"] != "VARIABLE":
            L.append(f"| {e['id']} | {e['kind']} | {cell(e.get('shape'))} | {cell(e['label'])} | "
                     f"{len(e.get('members', []))} |")
    L += [f"- VARIABLE lines {sum(e['kind'] == 'VARIABLE' for e in new_e)}: "
          + "; ".join(f"{e['id']} ({cell(e['label'])})" for e in new_e if e["kind"] == "VARIABLE")]
    dn, dp = validate_counts(new_s)
    _, fp = validate_counts(stmts)
    L += ["", f"**M6, connectivity** ({m6['rule']}):", "",
          "| Against | Earlier -> later statements | New | Both ends known | Share | New entities | Degree 2+ | "
          "Components | Largest component | Merges | New pairs | 2+ PMIDs |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    x = m6["rsi10"]
    L += [f"| {x['against']} | {x['earlier_statements']} -> {x['later_statements']} | {x['new_statements']} | "
          f"{x['a_new_statements_both_ends_known']} | {x['a_share']} | {x['b_new_entities']} | "
          f"{x['b_new_entities_degree_2plus']} | {x['c_components_before']} -> {x['c_components_after']} | "
          f"{x['c_largest_component_before']} -> {x['c_largest_component_after']} (+{x['c_largest_component_growth']}) | "
          f"{x['c_merges']} | {x['d_new_pairs']} | {x['d_new_pairs_2plus_pmids']} |",
          "", "**validate.py over store/rsi10** (D-093's validate item; `tools/validate.py` check(), rerun in-process): "
              f"the new statements ({len(new_s)}) in the default mode, errors {sum(dn.values())} ({kv(dn)}), in "
              f"projection mode {sum(dp.values())} ({kv(dp)}); the whole file ({len(stmts)} lines) in projection mode "
              f"{sum(fp.values())} ({kv(fp)}), as `{VALIDATE}` prints it. "
          + "; ".join(f"{c}: {V.CODES[c]}" for c in sorted(set(dn) | set(dp) | set(fp))) + "."]
    measured = [t for t in ts if "yield" in t]
    L += ["", f"**Target yields** (`registry/targets.json`, {len(ts)} targets, {len(measured)} with a yield, in list "
              "order: sorted by expected_rows):", "",
          "| # | Target | Rows | Basis | Cycle | n | Hits | rows_est | expected_rows | Ruling | Blocked on |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, t in enumerate(measured):
        y, ru = t["yield"], t.get("ruling")
        L.append(f"| {i} | {t['target']} | {t['rows']} | {y['basis']} | {cell(y.get('cycle'))} | {cell(y.get('n'))} | "
                 f"{cell(y.get('hits'))} | {cell(y.get('rows_est'))} | {cell(t.get('expected_rows'))} | "
                 f"{cell(ru['item'] + ' ' + ru['verdict'] if isinstance(ru, dict) else None)} | "
                 f"{cell(t.get('blocked_on'))} |")
    L.append("")
    for t in mine:
        y = t["yield"]
        a = y["supersedes"]["AUDIT"]
        L.append(f"- {t['target']} (CYCLE, {y['item']}): hits {y['hits']} = expected_rows {t['expected_rows']}, from rows "
                 f"admitted {y['rows_admitted']} and pairs admitted {y['pairs_admitted']}; pair-list rows "
                 f"{y['pair_list_rows']} (the pair list expected {cell(y['rows_new_expected'])} new); verdicts "
                 f"{kv(y['verdicts_on_admitted'])}; held {kv(y['held_by_rule'])}; P4-listed rows {y['p4_listed_rows']}"
                 + ("; flagged " + ", ".join(f"{f['pair']} {f['verdict']}" for f in y["flagged"]) if y.get("flagged")
                    else "")
                 + f"; the AUDIT it supersedes: n {cell(a.get('n'))}, hits {cell(a.get('hits'))}, rows_est "
                   f"{cell(a.get('rows_est'))}")
    c3 = next(t for t in ts if t["target"] == "RESOLVED_NOT_ROUTED")
    y, b, lc = c3["yield"], c3["yield"]["supersedes"]["BOUND"], c3["yield"]["listed_class"]
    L += [f"- RESOLVED_NOT_ROUTED ({y['basis']}, {c3['ruling']['item']}, verdict {c3['ruling']['verdict']}, ruled by "
          f"{y['ruled_by']}): n {y['n']}, hits = rows_est {y['rows_est']} = expected_rows {c3['expected_rows']}, strict "
          f"{y['rows_est_strict']}, without wrong-sense ids {y['rows_est_without_wrong_sense_ids']}, other end unknown "
          f"{y['rows_unknown_other_end']}; the list's own kind (LISTED_CLASS): ids {lc['ids']}, rows {lc['rows']}, "
          f"rows_est {lc['rows_est']}, strict {lc['rows_est_strict']}; audit sha256 {y['audit_sha256'][:16]}; the BOUND "
          f"it supersedes: n {b['n']}, hits {b['hits']}, rows_est {b['rows_est']}",
          "- ruling records (sheet item C, `ruling`): "
          + "; ".join(f"{e['ruling']['item']} {t} {e['ruling']['verdict']}"
                      + (f" ({e['ruling']['rule'].split(':', 1)[0]})" if e["ruling"]["rule"].startswith("D-069 as amended")
                         else f" ({e['ruling']['decision']})")
                      for t, e in sorted(ruled.items(), key=lambda z: (z[1]["ruling"]["item"], z[0]))),
          f"- entries without a yield: {len(ts) - len(measured)} (unmeasured, not zero; rank order)",
          "", "**Checks** (each rebuilds or compares offline; their results for this cycle are in the brief's LOG): "
          + "; ".join(f"`{c}`" for c in CHECKS) + "."]
    return "\n".join(L + ["", END]) + "\n"


def hand_written(cur):
    """the title, prose and card above the block: (prose lines, card text, failures)."""
    head = cur.split(BEGIN)[0]
    if CARD not in head:
        return [], "", [f"no '{CARD}' heading above the block"]
    prose, card = head.split(CARD, 1)
    lines = [x for x in prose.splitlines()[1:] if x.strip()]
    fails = [f"prose lines {len(lines)} > {PROSE_MAX}"] if len(lines) > PROSE_MAX else []
    for n, line in enumerate(head.splitlines(), 1):
        bare = line
        for rx in ID_PATTERNS:
            bare = re.sub(rx, "", bare)
        if re.search(r"\d", bare):
            fails.append(f"line {n} types a number: {line.strip()[:80]}")
    flat = " ".join(card.split())
    fails += [f"the card lacks {s!r}" for s in CARD_MUST if s not in flat]
    return lines, card, fails


def render_report(blk):
    if not os.path.exists(REPORT):
        stop("runs/RSI-10/REPORT.md is missing: its title, prose and card are hand-written")
    with open(REPORT, encoding="utf-8") as f:
        cur = f.read().replace("\r\n", "\n")
    _, _, fails = hand_written(cur)
    if fails:
        print("rsi10_report: the hand-written part fails rule 8 or the card list:\n  " + "\n  ".join(fails))
        sys.exit(2)
    if BEGIN in cur and END in cur:
        post = cur.split(END, 1)[1].lstrip("\n")
        return cur, cur.split(BEGIN)[0] + blk + ("\n" + post if post else "")
    return cur, cur.rstrip("\n") + "\n\n" + blk


def main():
    cur, text = render_report(block())
    lines, _, _ = hand_written(text)
    if "--check" in sys.argv[1:]:
        ok = cur == text
        print(f"rsi10_report --check: REPORT.md {'identical' if ok else 'STALE'} (prose lines {len(lines)})")
        sys.exit(0 if ok else 1)
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"rsi10_report: wrote discovery/mechmap/runs/RSI-10/REPORT.md (prose lines {len(lines)})")


if __name__ == "__main__":
    main()
