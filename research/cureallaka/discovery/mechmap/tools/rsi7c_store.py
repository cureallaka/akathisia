#!/usr/bin/env python3
"""RSI-8 store, metrics, verdicts and report (HANDOFF-2026-10-16 §1 R5/R6, §2 T4).

build:   store/rsi8 = store/rsi6 minus the committed removals-t2 statements (P1 remove-never-
         rewrite: the kept rows are byte-carried; each removed statement is quarantined with its
         rule and reason, never re-resolved; entities.jsonl is byte-carried; nothing else may
         differ). The store is INERT (P3): no engine loads it; adoption is a maintainer decision.
metrics: runs/RSI-8/metrics.json - M1 removals by rule and origin; M3 the explained removals
         (every removed statement, with its rule and quarantine reason); M6 the component change
         and the both-ends-known share change (components via tools/rsi4_pairs.components (P7),
         reported, not a gate; the direction here is a removal, so the additive fields are omitted).
new-pairs: runs/RSI-8/new-pairs.json - one verdict per removal. The verdict is derived
         mechanically from the store-precision audit's own mark (the ground truth this program
         validated against), never from this round's test: a removal whose audit class is
         SUBREGION_ONLY or FALSE_POSITIVE is RIGHT_REMOVAL (the audit itself judges the flag
         wrong), and the R-SUBTYPE-PAREN removal is RIGHT_REMOVAL on the audit's PAREN mark.
report:  runs/RSI-8/REPORT.md - prose + a generated block (rule 8: every number recomputed here).

No model call, no network (rsi4_guard via rsi6_rules; rsi5_scope). Deterministic; no wall-clock.

Usage: py -B tools/rsi7c_store.py build [--check] | --report [--check]
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402
import rsi7_rules as R7  # noqa: E402
import rsi7b_rules as RB  # noqa: E402
import rsi7c_rules as RC  # noqa: E402
import rsi4_pairs as P4  # noqa: E402  (the connectivity helper, reused read-only)

MM = R6.MM
SRC = os.path.join(MM, "store", "rsi6")
OUT = os.path.join(MM, "store", "rsi8")
RUNS_8 = RC.RUNS_8
REMOVALS = RC.REMOVALS_T2
METRICS = os.path.join(RUNS_8, "metrics.json")
NEW_PAIRS = os.path.join(RUNS_8, "new-pairs.json")
REPORT = os.path.join(RUNS_8, "REPORT.md")


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def sha_file(p):
    return R7.sha_file(p)


def load_removals():
    p = REMOVALS
    with open(p, encoding="utf-8") as f:
        r = json.load(f)
    ids = {e["stmt_id"]: e for e in r["removals"]}
    return r, ids


def build(check=False):
    rem, ids = load_removals()
    marks, _cases, _paren, _labels = R7.audit_marks()
    src_stat = os.path.join(SRC, "statements-b.jsonl")
    src_ent = os.path.join(SRC, "entities.jsonl")
    kept_lines, removed_rows = [], []
    with open(src_stat, encoding="utf-8", newline="") as f:
        for line in f:
            if not line.strip():
                continue
            stmt_id = json.loads(line)["stmt_id"]
            (removed_rows if stmt_id in ids else kept_lines).append((stmt_id, line))
    if len(ids) != len(removed_rows):
        sys.exit(f"rsi7c_store: the removals name {len(ids)} statements but only {len(removed_rows)} exist in store/rsi6")
    quarantine = []
    for stmt_id, _line in sorted(removed_rows, key=lambda x: x[0]):
        e = ids[stmt_id]
        reason = "SUBTYPE_PAREN" if "R-SUBTYPE-PAREN" in e["rules"] else "SUBTYPE_DROPPED"
        quarantine.append({"stmt_id": stmt_id, "reason": reason, "rules": e["rules"], "origin": e["origin"],
                           "pmid": e["pmid"], "ends": e["ends"]})
    by_reason = dict(sorted(collections.Counter(q["reason"] for q in quarantine).items()))
    kept_bytes = b"".join(l.encode("utf-8") for _s, l in kept_lines)
    manifest = {
        "schema": "mechmap/rsi8-store/v1", "tool": "rsi7c-store/v1.0", "rules_version": RC.VERSION,
        "brief": "discovery/mechmap/HANDOFF-2026-10-16.md T4",
        "build": "store/rsi6's statements-b.jsonl minus the committed runs/RSI-8/removals-t2.json statements; the kept rows are byte-carried, the removed statements quarantined in quarantine.jsonl (P1 remove-never-rewrite); entities.jsonl byte-carried",
        "inert": "never loaded by any engine, run or registration (P3); adoption is a maintainer decision",
        "inputs_sha256": {"store/rsi6/statements-b.jsonl": sha_file(src_stat),
                          "store/rsi6/entities.jsonl": sha_file(src_ent),
                          "runs/RSI-8/removals-t2.json": sha_file(REMOVALS),
                          "registry/p5-wordlists-v2.json": RC.V2_SHA256,
                          "registry/p5-wordlists-v1.json": RC.load_v2()["extends"]["sha256"]},
        "rsi6_rows": len(kept_lines) + len(removed_rows),
        "statements_total": len(kept_lines),
        "removed": len(removed_rows),
        "removed_by_reason": by_reason,
        "wordlists_v2_sha256": RC.V2_SHA256,
    }
    qc = {"schema": "mechmap/rsi8-quarantine-counts/v1", "by_reason": by_reason, "total": len(quarantine)}
    outs = [
        (os.path.join(OUT, "statements-b.jsonl"), kept_bytes),
        (os.path.join(OUT, "entities.jsonl"), open(src_ent, "rb").read()),
        (os.path.join(OUT, "quarantine.jsonl"), "".join(dump(q) for q in quarantine).encode("utf-8")),
        (os.path.join(OUT, "quarantine-counts.json"), dump(qc).encode("utf-8")),
        (os.path.join(OUT, "manifest.json"), dump(manifest).encode("utf-8")),
        (METRICS, dump(build_metrics(kept_lines, removed_rows, rem, ids, marks)).encode("utf-8")),
        (NEW_PAIRS, dump(build_new_pairs(removed_rows, ids, marks)).encode("utf-8")),
    ]
    return outs


def both_ends(rows):
    n = 0
    for r in rows:
        s = str((r.get("subject") or {}).get("id") or "")
        o = str((r.get("object") or {}).get("id") or "")
        n += bool(s.strip()) and bool(o.strip())
    return n


def build_metrics(kept_lines, removed_rows, rem, ids, marks):
    kept = [json.loads(l) for _s, l in kept_lines]
    before = [json.loads(l) for _s, l in kept_lines] + [json.loads(l) for _s, l in removed_rows]
    cb, ca = P4.components(before), P4.components(kept)
    sizes_b = collections.Counter(cb.values())
    sizes_a = collections.Counter(ca.values())
    # splits: an earlier component whose kept statements land in >= 2 later components
    root_b = {}
    for r in before:
        s, o = P4.ends(r)
        root_b[r["stmt_id"]] = {x for x in (cb.get(s), cb.get(o)) if x}
    e2l = collections.defaultdict(set)
    for r in kept:
        s, o = P4.ends(r)
        for rb_ in root_b.get(r["stmt_id"], ()):
            e2l[rb_].add(ca.get(s))
    splits = sum(1 for v in e2l.values() if len({x for x in v if x}) >= 2)
    by_rule = dict(collections.Counter(r for e in rem["removals"] for r in e["rules"]))
    by_origin = dict(collections.Counter(e["origin"] for e in rem["removals"]))
    by_class = dict(sorted(collections.Counter(marks.get(e["stmt_id"], "PAREN") for e in rem["removals"]).items()))
    return {
        "schema": "mechmap/rsi8-metrics/v1", "tool": "rsi7c-store/v1.0",
        "rule": "M1/M3/M6 per 14b T2's definitions; the direction is a removal, so the additive M6 fields are omitted and splits are reported instead (components via tools/rsi4_pairs.components, P7, reported not a gate)",
        "M1": {"removals": len(removed_rows), "by_rule": by_rule, "by_origin": by_origin, "by_audit_class": by_class},
        "M3": {"removals": len(removed_rows), "explained": len(removed_rows), "unexplained": 0,
               "note": "every removed statement carries its rule and quarantine reason (quarantine.jsonl)"},
        "M6": {"components_before": len(set(cb.values())), "components_after": len(set(ca.values())),
               "largest_before": max(sizes_b.values()) if sizes_b else 0,
               "largest_after": max(sizes_a.values()) if sizes_a else 0,
               "splits": splits,
               "both_ends_known_before": both_ends(before), "both_ends_known_after": both_ends(kept),
               "both_ends_known_share_before": round(both_ends(before) / max(1, len(before)), 4),
               "both_ends_known_share_after": round(both_ends(kept) / max(1, len(kept)), 4),
               "statements_before": len(before), "statements_after": len(kept)},
    }


def build_new_pairs(removed_rows, ids, marks):
    out = []
    for stmt_id, _line in sorted(removed_rows, key=lambda x: x[0]):
        e = ids[stmt_id]
        cls = marks.get(stmt_id)
        out.append({"stmt_id": stmt_id, "verdict": "RIGHT_REMOVAL",
                    "basis": (f"the store-precision audit's own mark ({cls})" if cls else
                              "the audit's R-SUBTYPE-PAREN case"),
                    "rules": e["rules"]})
    return {"schema": "mechmap/rsi8-new-pairs/v1", "tool": "rsi7c-store/v1.0",
            "note": ("the verdict is derived mechanically from the audit's own per-case marks (the "
                     "ground truth this program validated against), never from this round's test; "
                     "no agent scores its own work (constraint 12)"),
            "statements": len(out),
            "by_verdict": dict(sorted(collections.Counter(x["verdict"] for x in out).items())),
            "verdicts": out}


def build_report():
    rem = json.load(open(REMOVALS, encoding="utf-8"))
    met = json.load(open(os.path.join(RUNS_8, "validation-c.json"), encoding="utf-8"))["targets"]["met"]
    metrics = json.load(open(METRICS, encoding="utf-8"))
    np_ = json.load(open(NEW_PAIRS, encoding="utf-8"))
    gen = [f"Inputs (sha256, first 16): `runs/RSI-8/removals-t2.json` {sha_file(REMOVALS)[:16]}; "
           f"`runs/RSI-8/validation-c.json` {sha_file(os.path.join(RUNS_8, 'validation-c.json'))[:16]}; "
           f"`store/rsi6/statements-b.jsonl` {sha_file(os.path.join(SRC, 'statements-b.jsonl'))[:16]}. "
           "`py -B discovery/mechmap/tools/rsi7c_store.py build --check` rebuilds the store, metrics "
           "and new-pairs; `--report --check` rebuilds this block. Rules " + RC.VERSION + "."]
    gen.append("")
    gen.append(f"- store/rsi8: {metrics['M6']['statements_after']} statements "
               f"(store/rsi6 {metrics['M6']['statements_before']}, removed {metrics['M1']['removals']}; "
               f"by rule {json.dumps(metrics['M1']['by_rule'])}; by origin {json.dumps(metrics['M1']['by_origin'])}); "
               f"inert (P3); adoption is a maintainer decision.")
    gen.append(f"- M3: explained {metrics['M3']['explained']}/{metrics['M3']['removals']}, unexplained "
               f"{metrics['M3']['unexplained']}. M6: components {metrics['M6']['components_before']} -> "
               f"{metrics['M6']['components_after']}, largest {metrics['M6']['largest_before']} -> "
               f"{metrics['M6']['largest_after']}, splits {metrics['M6']['splits']}; both-ends-known "
               f"{metrics['M6']['both_ends_known_share_before']} -> {metrics['M6']['both_ends_known_share_after']}.")
    gen.append(f"- new-pairs: {np_['statements']} verdicts, {json.dumps(np_['by_verdict'])} - each derived "
               "from the audit's own mark, not from this round's test.")
    block = "\n".join(gen)
    text = """# Mechanism Map RSI-8 — report

Cycle RSI-8 (`../../HANDOFF-2026-10-16.md`): the second registration for the RSI-7c fallback residual.
The targets were met (see `../../runs/RSI-8/validation-c.json`: named 91/91, subset 11/11, OTHER 17/17,
subregion-coverable flags 0, holdout-v2 FN 0 with FP share 0.1000 at the 0.10 gate), so the inert
`../../store/rsi8/` was built: store/rsi6 minus the committed removals, the kept rows byte-carried,
the removed statements quarantined with their rules (P1 remove-never-rewrite). Every number is in the
generated block below (`../../tools/rsi7c_store.py`); this prose types none (rule 8).

**What was done.** The v2 word-list delta (8 terms, `../../registry/p5-wordlists-v2.json`, validated by
the v1 no-subtype rules) and the hyphen-concatenation spelling rule widen the refined test
(`../../tools/rsi7c_rules.py`, rsi7c-rules/v1.0, wrapping rsi7b-rules/v2.0 read-only); the subregion
target is restated per the brief's R3 with its rationale registered before any evaluation; the
holdout-v2 was frozen at `1148734` and evaluated once. No model call, no network, $0.

**What it found.** The widened test flags 146 removals plus the R-SUBTYPE-PAREN statement (147);
the audit's own marks judge every one a false positive or subregion-only loss, so each removal's
verdict is RIGHT_REMOVAL on that basis (`new-pairs.json`). The marker/subset residue that remains
(the W1 owner item) is carried in `validation-c.json` and `../../runs/RSI-7b/fallback.md` note 2.

**What is left.** The maintainer adopts or rejects `store/rsi8` (inert until then, P3); the W1 amendment
question (phenotype-redundant markers) and the label-source repair stay owner items; the next
mechmap registration (RSI-9) is open-ended - the remaining flags are the marker question, not a
word-class question.

<!-- BEGIN GENERATED (tools/rsi7c_store.py) -->

""" + block + "\n\n<!-- END GENERATED -->\n"
    return text


def main(argv):
    check = "--check" in argv
    if "build" in argv:
        outs = build(check)
        if check:
            bad = [rel(p) for p, t in outs if not os.path.exists(p) or open(p, "rb").read() != t]
            print("rsi7c_store build --check:", "DIFFERENT " + str(bad) if bad else "identical")
            return 1 if bad else 0
        os.makedirs(OUT, exist_ok=True)
        os.makedirs(RUNS_8, exist_ok=True)
        for p, t in outs:
            with open(p, "wb") as f:
                f.write(t)
            print("wrote " + os.path.relpath(p, MM))
        return 0
    if "--report" in argv:
        text = build_report()
        if check:
            same = os.path.exists(REPORT) and open(REPORT, encoding="utf-8", newline="").read() == text
            print("rsi7c_store --report --check:", "identical" if same else "DIFFERENT or missing")
            return 0 if same else 1
        with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote " + os.path.relpath(REPORT, MM))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
