"""RSI-8b: store/rsi8b, the mark-keyed precision correction of store/rsi6 (HANDOFF-2026-10-19 §6 P1-P3, P5, §7 T2-T3;
D-045, D-051). No model call, no network; the store-precision audit is not read here (runs/RSI-8b/marks.json and
removals.json carry its marks, tools/rsi8b_marks.py --check keeps them current).

    py -B discovery/mechmap/tools/rsi8b_store.py build             # store/rsi8b, runs/RSI-8b/metrics.json
    py -B discovery/mechmap/tools/rsi8b_store.py --check           # rebuild in memory, compare byte for byte (LF)
    py -B discovery/mechmap/tools/rsi8b_store.py --report          # write the generated block of runs/RSI-8b/REPORT.md
    py -B discovery/mechmap/tools/rsi8b_store.py --report --check  # exit 1 if that block is stale

store/rsi8b = store/rsi6's statement lines, byte-identical and in order, minus removals.json's statements minus any the
marks check left NOT_CONFIRMED (D-051: none). Each removed statement is quarantined, never re-resolved (P1), in
quarantine.jsonl: its reason, its audit mark (rule, verdict, class, and per mark-bearing mention the name, lost words
and resolved ids), its marks-check result and the statement as it stood in store/rsi6. entities.jsonl is store/rsi6's,
byte-identical. The store is INERT (P3). This is a dated data correction of known statements keyed on the audit's own
per-statement marks, not a rule: a future build is not covered by it.

metrics.json: M3 (P2) is computed from the written lines against store/rsi6's, not from the removal list: every
store/rsi6 statement missing from store/rsi8b with its reason and mark, and anything else that differs. M6 is reported,
not a gate, under two definitions: end_entity (RSI-6's M6, tools/rsi4_pairs.py, whose ends() folds each id by
tools/rsi1_store.py end_entity; imported read-only) and raw_ids (subject.id and object.id as stored). Both give
components, largest component, splits and both-ends-known, before (store/rsi6) and after (store/rsi8b); the end_entity
numbers are cross-checked against rsi4_pairs.connectivity and RSI-6's own M6, and the build stops if they disagree.
No wall-clock in any output.
"""
import collections
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_pairs as rp  # noqa: E402  (RSI-6's M6 module, read-only; installs rsi3_guard no host, rsi4_guard no URL)

MM = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MM))
STORE_RSI6 = os.path.join(MM, "store", "rsi6")
STORE_RSI4 = os.path.join(MM, "store", "rsi4")
STORE = os.path.join(MM, "store", "rsi8b")
RUNS = os.path.join(MM, "runs", "RSI-8b")
REMOVALS = os.path.join(RUNS, "removals.json")
MARKS = os.path.join(RUNS, "marks.json")
VERDICTS = os.path.join(RUNS, "marks-check-verdicts.json")
RSI6_METRICS = os.path.join(MM, "runs", "RSI-6", "metrics.json")
REPORT = os.path.join(RUNS, "REPORT.md")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19.md"
VERSION = "rsi8b-store/v1.1"  # v1.1: quarantine.jsonl keys a mention's text mention, not name (privacy gate)
# metrics.json holds no mention text, so v1.1 writes the bytes v1 wrote; it keeps v1's tool string because
# tools/rsi8b_yields.py and registry/targets.json pin its sha256 (HANDOFF-2026-10-19c Brief correction C2)
METRICS_TOOL = "rsi8b-store/v1"
TOOLS = ("rsi8b_store.py", "rsi8b_marks.py", "rsi4_pairs.py", "rsi1_store.py")
REASONS = ("SUBTYPE_DROPPED_BY_MARK", "SUBTYPE_PAREN")
SCALE = ("CONFIRMED", "NOT_CONFIRMED", "UNSURE")
NOT_SAMPLED = "NOT_IN_THE_CHECK"
# D-051 (the orchestrator's ruling on T1, S2's dispatch prompt; HANDOFF-2026-10-19 §10 Brief corrections): the one
# pair its blind check disagreed on was settled by a lookup as CONFIRMED; the P6 gate passes; no statement is NOT_CONFIRMED.
D051 = {"decision": "D-051", "settled_by_lookup": {"S-a134372e1069bca5": "CONFIRMED"}, "not_confirmed": [],
        "gate": "PASS", "source": BRIEF + " §10 Brief corrections"}
BEGIN, END = "<!-- rsi8b_store --report: generated, do not edit -->", "<!-- end of generated block -->"


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def dumps(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_lf(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def sha_lf(path):
    return sha(read_lf(path))


def lines_of(path, stop):
    data = read_lf(path)
    if data and not data.endswith(b"\n"):
        stop.append(rel(path) + ": no final newline")
    return [x + b"\n" for x in data.split(b"\n")[:-1]]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- the removal set
def removal_set(stop):
    rem = load(REMOVALS)
    marks = {s["stmt_id"]: s for s in load(MARKS)["statements"]}
    v = load(VERDICTS)
    final = {}
    for e in v["verdicts"]:
        final[e["stmt_id"]] = {"group": e["group"], "verdict": D051["settled_by_lookup"].get(e["stmt_id"], e["verdict"])}
    nc = sorted(i for i, x in final.items() if x["verdict"] == "NOT_CONFIRMED")
    if nc != sorted(D051["not_confirmed"]):
        stop.append(f"NOT_CONFIRMED in the verdicts {nc} != D-051's {D051['not_confirmed']}")
    rows = rem["removals"]
    if len(rows) != rem["counts"]["removed"] or len({r["stmt_id"] for r in rows}) != len(rows):
        stop.append("removals.json: list and count disagree, or an id repeats")
    stop += [f"removals.json: {r['stmt_id']} reason {r['reason']}" for r in rows if r["reason"] not in REASONS]
    stop += [f"removals.json: {r['stmt_id']} not in marks.json" for r in rows if r["stmt_id"] not in marks]
    stop += [f"marks check: {i} not in removals.json" for i in final if i not in {r["stmt_id"] for r in rows}]
    out = collections.OrderedDict()
    for r in rows:
        if r["stmt_id"] in D051["not_confirmed"]:
            continue
        m = marks[r["stmt_id"]]
        chk = final.get(r["stmt_id"])
        # a mention's text is keyed mention in marks.json from rsi8b-marks/v1.1, name before it: either is read
        out[r["stmt_id"]] = {"stmt_id": r["stmt_id"], "origin": r["origin"], "reason": r["reason"], "mark": r["mark"],
                             "marks_check": f"{chk['group']} {chk['verdict']}" if chk else NOT_SAMPLED,
                             "mentions": [{"role": x.get("role"), "mention": x.get("mention", x.get("name"))} |
                                          {k: x.get(k) for k in ("verdict", "lost_words")} |
                                          {"resolved": [y["id"] for y in x["resolved"]]} for x in m["mentions"]
                                          if x.get("verdict") in (None, m["verdict"])]}
    return out, final


def mark_key(mark):
    if mark["rule"] == "R-SUBTYPE-PAREN":
        return "R-SUBTYPE-PAREN"
    return mark["verdict"] + (" / " + mark["class"] if mark["class"] else "")


def tally(xs):
    return dict(sorted(collections.Counter(xs).items()))


# ---------------------------------------------------------------- M3 (P2)
def m3(old_lines, new_lines, removed, ent_same):
    """Walk store/rsi6's lines against store/rsi8b's: a line that matches is kept, one that does not is missing."""
    missing, j = [], 0
    for i, line in enumerate(old_lines):
        if j < len(new_lines) and new_lines[j] == line:
            j += 1
        else:
            missing.append((i + 1, json.loads(line)["stmt_id"]))
    extra = len(new_lines) - j
    explained = [(n, s) for n, s in missing if s in removed]
    unexplained = [s for n, s in missing if s not in removed]
    gone = {s for _, s in missing}
    still = [s for s in removed if s not in gone]
    return {"rule": "P2: every store/rsi6 statement missing from store/rsi8b, with its reason and audit mark; nothing "
                    "else may differ (kept lines byte-identical and in order)",
            "against": "store/rsi6", "computed_from": "the written lines, walked against store/rsi6's",
            "before_statements": len(old_lines), "after_statements": len(new_lines),
            "missing_from_rsi8b": len(missing), "explained": len(explained), "unexplained": len(unexplained),
            "unexplained_stmt_ids": unexplained, "removal_ids_still_present": still,
            "extra_or_changed_lines": extra, "kept_lines_byte_identical_in_order": j,
            "entities_byte_identical": ent_same,
            "regressions": len(unexplained) + len(still) + extra + (not ent_same),
            "by_reason": tally(removed[s]["reason"] for _, s in explained),
            "by_mark": tally(mark_key(removed[s]["mark"]) for _, s in explained),
            "by_origin": tally(removed[s]["origin"] for _, s in explained),
            "by_marks_check": tally(removed[s]["marks_check"] for _, s in explained),
            "removed": [{"rsi6_line": n, "stmt_id": s, "origin": removed[s]["origin"], "reason": removed[s]["reason"],
                         "mark": removed[s]["mark"], "marks_check": removed[s]["marks_check"]} for n, s in explained]}


# ---------------------------------------------------------------- M6 (reported, not a gate)
def raw_ends(r):
    return r["subject"]["id"], r["object"]["id"]


def components(rows, ends):
    """tools/rsi4_pairs.py components(), with the ends function passed in."""
    up = {}

    def find(a):
        up.setdefault(a, a)
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for r in rows:
        s, o = ends(r)
        up[find(s)] = find(o)
    return {e: find(e) for e in list(up)}


def shape(c, n):
    sizes = collections.Counter(c.values())
    return {"statements": n, "entities": len(c), "components": len(sizes),
            "largest_component": max(sizes.values()) if sizes else 0}


def removal_change(before, after, removed_rows, ends):
    cb, ca = components(before, ends), components(after, ends)
    parts = collections.defaultdict(set)
    for e, root in ca.items():
        parts[cb[e]].add(root)
    split = [v for v in parts.values() if len(v) >= 2]
    whole = len(set(cb.values()) - set(parts))
    both = sum(1 for r in removed_rows if all(e in ca for e in ends(r)))
    b, a = shape(cb, len(before)), shape(ca, len(after))
    return {"before": b, "after": a,
            "splits": {"components_split": len(split), "components_added_by_splits": sum(len(v) - 1 for v in split),
                       "components_lost_whole": whole},
            "entities_lost": len(set(cb) - set(ca)), "removed_statements": len(removed_rows),
            "removed_both_ends_known_after": both,
            "removed_both_ends_known_share": round(both / len(removed_rows), 4) if removed_rows else None,
            "balance_holds": a["components"] == b["components"] + sum(len(v) - 1 for v in split) - whole}


def both_known(later, earlier, ends, against):
    """tools/rsi4_pairs.py connectivity() (a): statements of the later store the earlier lacks, both ends in the earlier."""
    old = {r["stmt_id"] for r in earlier}
    known = {e for r in earlier for e in ends(r)}
    new = [r for r in later if r["stmt_id"] not in old]
    both = sum(1 for r in new if all(e in known for e in ends(r)))
    return {"against": against, "new_statements": len(new), "both_ends_known": both,
            "share": round(both / len(new), 4) if new else None}


def m6(rsi6, rsi8b, rsi4, removed_ids, stop):
    removed_rows = [r for r in rsi6 if r["stmt_id"] in removed_ids]
    rsi4_minus = [r for r in rsi4 if r["stmt_id"] not in removed_ids]
    against_after = "store/rsi4 minus the removed statements"
    out = {"rule": "reported, not a gate; undirected entity graph over store statements (tools/rsi4_pairs.py P7). "
                   "before = store/rsi6, after = store/rsi8b. splits: store/rsi6 components whose surviving entities "
                   "fall in 2+ store/rsi8b components. removed_both_ends_known_after: removed statements whose two "
                   "ends both remain in store/rsi8b. rsi6_candidates_both_ends_known: RSI-6's M6 (a) measure for the "
                   "statements store/rsi6 added over store/rsi4, before (against store/rsi4) and after (store/rsi8b "
                   "against store/rsi4 minus the removed statements)",
           "definitions": {"end_entity": "RSI-6's M6 (tools/rsi6_store.py metrics -> tools/rsi4_pairs.py "
                                         "connectivity): ends() folds subject and object ids by tools/rsi1_store.py "
                                         "end_entity (a variable read as its entity, a protein state as its protein)",
                           "raw_ids": "subject.id and object.id exactly as stored, no folding"}}
    for name, ends in (("end_entity", rp.ends), ("raw_ids", raw_ends)):
        out[name] = {"removal": removal_change(rsi6, rsi8b, removed_rows, ends),
                     "rsi6_candidates_both_ends_known": {
                         "before": both_known(rsi6, rsi4, ends, "store/rsi4"),
                         "after": both_known(rsi8b, rsi4_minus, ends, against_after)}}
        if not out[name]["removal"]["balance_holds"]:
            stop.append(f"M6 {name}: components do not balance")
    tool = {"before": rp.connectivity(rsi6, rsi4, "store/rsi4"), "after": rp.connectivity(rsi8b, rsi4_minus, against_after),
            "removal_read_as_addition": rp.connectivity(rsi6, rsi8b, "store/rsi8b")}
    out["end_entity"]["rsi4_pairs_connectivity"] = tool
    ours, rev = out["end_entity"]["removal"], tool["removal_read_as_addition"]
    want = {"components after": (ours["after"]["components"], rev["c_components_before"]),
            "components before": (ours["before"]["components"], rev["c_components_after"]),
            "largest after": (ours["after"]["largest_component"], rev["c_largest_component_before"]),
            "largest before": (ours["before"]["largest_component"], rev["c_largest_component_after"]),
            "components split": (ours["splits"]["components_split"], rev["c_later_components_joining_2plus_earlier"]),
            "components added by splits": (ours["splits"]["components_added_by_splits"], rev["c_merges"]),
            "entities lost": (ours["entities_lost"], rev["b_new_entities"]),
            "removed both ends known": (ours["removed_both_ends_known_after"], rev["a_new_statements_both_ends_known"])}
    for k in ("before", "after"):
        b, t = out["end_entity"]["rsi6_candidates_both_ends_known"][k], tool[k]
        want[f"candidates {k}"] = ((b["new_statements"], b["both_ends_known"]),
                                   (t["new_statements"], t["a_new_statements_both_ends_known"]))
    rsi6_m6 = load(RSI6_METRICS)["M6"]["rsi6_only"]
    want["RSI-6's own M6 rsi6_only"] = (tool["before"], rsi6_m6)
    out["end_entity"]["cross_checks"] = {k: a == b for k, (a, b) in want.items()}
    stop += [f"M6 cross-check failed: {k}" for k, (a, b) in want.items() if a != b]
    return out


# ---------------------------------------------------------------- build, check, report
def docs():
    stop = []
    removed, final = removal_set(stop)
    old_lines = lines_of(os.path.join(STORE_RSI6, "statements-b.jsonl"), stop)
    rsi6 = [json.loads(x) for x in old_lines]
    ids = [r["stmt_id"] for r in rsi6]
    if len(set(ids)) != len(ids):
        stop.append("store/rsi6: a stmt_id repeats")
    stop += [f"not in store/rsi6: {s}" for s in removed if s not in set(ids)]
    keep = [x for x, r in zip(old_lines, rsi6) if r["stmt_id"] not in removed]
    quar = [{"stmt_id": r["stmt_id"], "rsi6_line": n + 1, "reason": removed[r["stmt_id"]]["reason"],
             "mark": removed[r["stmt_id"]]["mark"], "mark_mentions": removed[r["stmt_id"]]["mentions"],
             "marks_check": removed[r["stmt_id"]]["marks_check"], "origin": removed[r["stmt_id"]]["origin"],
             "rsi6_line_sha256": sha(x), "statement": r}
            for n, (x, r) in enumerate(zip(old_lines, rsi6)) if r["stmt_id"] in removed]
    ent = read_lf(os.path.join(STORE_RSI6, "entities.jsonl"))
    statements = b"".join(keep)
    rsi8b = [json.loads(x) for x in keep]
    rsi4 = [json.loads(x) for x in lines_of(os.path.join(STORE_RSI4, "statements-b.jsonl"), stop)]
    M3 = m3(old_lines, [x + b"\n" for x in statements.split(b"\n")[:-1]], removed, ent == read_lf(
        os.path.join(STORE_RSI6, "entities.jsonl")))
    M6 = m6(rsi6, rsi8b, rsi4, set(removed), stop)
    if M3["regressions"]:
        stop.append(f"M3 regressions {M3['regressions']}")
    note = ("a dated data correction of known statements, keyed on the store-precision audit's own per-statement marks "
            "(D-045); not a rule: a future build is not covered by it")
    inputs = {rel(p): sha_lf(p) for p in (os.path.join(STORE_RSI6, n) for n in (
        "statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json"))}
    inputs.update({rel(p): sha_lf(p) for p in (REMOVALS, MARKS, VERDICTS, os.path.join(STORE_RSI4, "statements-b.jsonl"),
                                               RSI6_METRICS)})
    tools = {t: sha_lf(os.path.join(HERE, t))[:16] for t in TOOLS}
    check = {"group": {g: {s: sum(1 for x in final.values() if x["group"] == g and x["verdict"] == s) for s in SCALE}
                       for g in ("OTHER", "SAMPLE")}, "pairs": len(final), "ruling": D051}
    counts = {"schema": "mechmap/rsi8b-quarantine-counts/v1", "brief": BRIEF + " T2", "tool": VERSION,
              "quarantined_total": len(quar), "by_reason": tally(q["reason"] for q in quar),
              "by_mark": tally(mark_key(q["mark"]) for q in quar), "by_origin": tally(q["origin"] for q in quar),
              "by_marks_check": tally(q["marks_check"] for q in quar),
              "rsi6_build_quarantine": {"path": "discovery/mechmap/store/rsi6/quarantine-counts.json",
                                        "sha256_lf": inputs["discovery/mechmap/store/rsi6/quarantine-counts.json"],
                                        "note": "store/rsi6's build quarantine, carried unchanged by reference; "
                                                "store/rsi8b adds only the statements counted above"}}
    manifest = {"schema": "mechmap/rsi8b-store/v1", "brief": BRIEF + " T2", "tool": VERSION, "note": note,
                "inert": "never loaded by any engine, run or registration (P3)",
                "build": "store/rsi6/statements-b.jsonl lines, byte-identical and in order, minus runs/RSI-8b/"
                         "removals.json's statements minus D-051's NOT_CONFIRMED (none); removed statements "
                         "quarantined in quarantine.jsonl, never re-resolved (P1); entities.jsonl is store/rsi6's",
                "base": "store/rsi6", "statements_total": len(keep), "base_statements": len(old_lines),
                "quarantined": len(quar), "marks_check": check, "inputs_sha256_lf": inputs,
                "tool_versions_sha256_16": tools}
    metrics = {"schema": "mechmap/rsi8b-metrics/v1", "brief": BRIEF + " §7 T2", "tool": METRICS_TOOL, "note": note,
               "check": "py -B discovery/mechmap/tools/rsi8b_store.py --check", "marks_check": check,
               "M3": M3, "M6": M6, "M4": {"model_calls": 0, "usd": 0, "requests": 0}}
    out = {os.path.join(STORE, "statements-b.jsonl"): statements, os.path.join(STORE, "entities.jsonl"): ent,
           os.path.join(STORE, "quarantine.jsonl"): "".join(json.dumps(q, ensure_ascii=False) + "\n"
                                                           for q in quar).encode("utf-8"),
           os.path.join(STORE, "quarantine-counts.json"): dumps(counts).encode("utf-8"),
           os.path.join(STORE, "manifest.json"): dumps(manifest).encode("utf-8"),
           os.path.join(RUNS, "metrics.json"): dumps(metrics).encode("utf-8")}
    return out, metrics, stop


def stale(out):
    return [rel(p) for p, b in out.items() if not os.path.exists(p) or sha_lf(p) != sha(b)]


def cell(x):
    return "—" if x is None else str(x)


def block(m):
    M3, M6, c = m["M3"], m["M6"], m["marks_check"]
    L = [BEGIN, "", f"Regenerate: `py -B discovery/mechmap/tools/rsi8b_store.py --report`; check: `... --report --check`. "
                    f"Source: `runs/RSI-8b/metrics.json` ({m['tool']}).", "",
         "| Number | Value |", "|---|---|",
         f"| store/rsi6 statements (before) | {M3['before_statements']} |",
         f"| store/rsi8b statements (after) | {M3['after_statements']} |",
         f"| removed and quarantined | {M3['missing_from_rsi8b']} |"]
    L += [f"| by reason: {k} | {v} |" for k, v in M3["by_reason"].items()]
    L += [f"| by mark: {k} | {v} |" for k, v in M3["by_mark"].items()]
    L += [f"| by origin: {k} | {v} |" for k, v in M3["by_origin"].items()]
    L += [f"| by marks check: {k} | {v} |" for k, v in M3["by_marks_check"].items()]
    L += [f"| marks check {g}: {s} | {n} |" for g, d in c["group"].items() for s, n in d.items()]
    L += [f"| M3 explained | {M3['explained']}/{M3['missing_from_rsi8b']} |",
          f"| M3 unexplained | {M3['unexplained']} |",
          f"| M3 removal ids still present | {len(M3['removal_ids_still_present'])} |",
          f"| M3 extra or changed lines | {M3['extra_or_changed_lines']} |",
          f"| M3 kept lines byte-identical, in order | {M3['kept_lines_byte_identical_in_order']} |",
          f"| M3 entities.jsonl byte-identical | {M3['entities_byte_identical']} |",
          f"| M6 end_entity cross-checks passed | {sum(M6['end_entity']['cross_checks'].values())}/"
          f"{len(M6['end_entity']['cross_checks'])} |", "",
          "M6 (reported, not a gate; definitions in `metrics.json` M6):", "",
          "| Measure | end_entity before | end_entity after | raw_ids before | raw_ids after |", "|---|---|---|---|---|"]
    e, r = M6["end_entity"]["removal"], M6["raw_ids"]["removal"]
    for k, lab in (("statements", "statements"), ("entities", "entities"), ("components", "components"),
                   ("largest_component", "largest component")):
        L.append(f"| {lab} | {e['before'][k]} | {e['after'][k]} | {r['before'][k]} | {r['after'][k]} |")
    for k, lab in (("components_split", "components split"), ("components_added_by_splits", "components added by splits"),
                   ("components_lost_whole", "components lost whole")):
        L.append(f"| {lab} | | {e['splits'][k]} | | {r['splits'][k]} |")
    L.append(f"| entities lost | | {e['entities_lost']} | | {r['entities_lost']} |")
    L.append(f"| removed statements with both ends still known | | {e['removed_both_ends_known_after']}/"
             f"{e['removed_statements']} | | {r['removed_both_ends_known_after']}/{r['removed_statements']} |")
    ce, cr = M6["end_entity"]["rsi6_candidates_both_ends_known"], M6["raw_ids"]["rsi6_candidates_both_ends_known"]
    L.append(f"| RSI-6 candidates with both ends known | {ce['before']['both_ends_known']}/{ce['before']['new_statements']}"
             f" | {ce['after']['both_ends_known']}/{ce['after']['new_statements']} | {cr['before']['both_ends_known']}/"
             f"{cr['before']['new_statements']} | {cr['after']['both_ends_known']}/{cr['after']['new_statements']} |")
    L += ["", "Every removal, in store/rsi6 order:", "", "| # | rsi6 line | stmt_id | origin | reason | mark | marks check |",
          "|---|---|---|---|---|---|---|"]
    L += [f"| {i} | {x['rsi6_line']} | `{x['stmt_id']}` | {x['origin']} | {x['reason']} | {mark_key(x['mark'])} | "
          f"{x['marks_check']} |" for i, x in enumerate(M3["removed"], 1)]
    return "\n".join(L + ["", END])


def report(check):
    out, m, stop = docs()
    bad = stale(out)
    if stop or bad:
        print("rsi8b_store --report: STOP", stop, "stale", bad)
        return 4
    with open(REPORT, encoding="utf-8", newline="") as f:
        text = f.read().replace("\r\n", "\n")
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        print("rsi8b_store --report: REPORT.md needs exactly one generated block")
        return 4
    a, rest = text.split(BEGIN)
    new = a + block(m) + rest.split(END, 1)[1]
    if check:
        ok = new == text
        print("rsi8b_store --report --check:", "identical" if ok else "DIFFERENT " + rel(REPORT))
        return 0 if ok else 1
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("wrote", rel(REPORT), sha_lf(REPORT)[:16])
    return 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["--report"]:
        sys.exit(report(a[1:] == ["--check"]))
    if a not in (["build"], ["--check"]):
        sys.exit(__doc__)
    out, m, stop = docs()
    if stop:
        print("rsi8b_store: STOP", stop)
        sys.exit(4)
    if a == ["--check"]:
        bad = stale(out)
        print("rsi8b_store --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        sys.exit(1 if bad else 0)
    os.makedirs(STORE, exist_ok=True)
    for p, b in out.items():
        with open(p, "wb") as f:
            f.write(b)
        print("wrote", rel(p), len(b), sha(b)[:16])
    M3, M6 = m["M3"], m["M6"]
    print("M3", json.dumps({k: v for k, v in M3.items() if k not in ("removed", "rule")}, ensure_ascii=False))
    for d in ("end_entity", "raw_ids"):
        print("M6", d, json.dumps(M6[d]["removal"]), json.dumps(M6[d]["rsi6_candidates_both_ends_known"]))
    print("M6 cross_checks", json.dumps(M6["end_entity"]["cross_checks"]))
    print("marks_check", json.dumps(m["marks_check"]["group"]))


if __name__ == "__main__":
    main()
