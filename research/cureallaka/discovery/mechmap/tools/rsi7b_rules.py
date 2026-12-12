#!/usr/bin/env python3
"""RSI-7b rules (HANDOFF-2026-10-14c §5 W2, W4, W5; §6 T1b): rsi7b-rules/v2.0, the P5-widened
refined precision test, its validation against the store-precision audit's per-case marks, and
the T1 removal list. No model call; no network: importing tools/rsi6_rules.py installs rsi4_guard
with no URL, and every RSI-7b step runs inside rsi6_rules.rsi5_scope() (§0 rules 7-8).

W2 - what v2.0 wraps and adds. RSI-7 v1.0's four foldings are reused read-only
(rsi7_rules.content_words_v2: RSI-6's token test, then (1) mention-defined abbreviations,
(2) morphology, (3) the id's own label outside r3-slice, (4) region words never count, D-038).
v2.0 adds, on top of the survivors:
- the registered closed-class word lists (registry/p5-wordlists-v1.json, written only by
  tools/rsi7b_wordlists.py and pinned here by sha256): a list term token is not a content word.
  The conjunction terms 'and'/'or' are covered only when BOTH adjacent tokens are list terms of
  the same class - never across region conjuncts, where the resolution may have dropped a part
  (the audit's OTHER cases 'dorsal and ventral striatum' -> accumbens and 'nAc and DMS' ->
  accumbens hinge on the bare conjunction surviving);
- 14b's floated context-field reading: the row's context cell_population joins the coverage of
  the cell check (its region already joined through the region-words folding);
- 14b's floated hyphen-compound reading: a hyphen compound of two region words survives as one
  token ('nigral-striatal'), unless the compound is itself part of a registered name of the
  resolved ids ('caudate-putamen', whose label carries both words) - such a mention loses nothing.
A mention is exempted only when EVERY content word it would lose is covered by a list term or a
v1 folding. Each folding only removes words, so v2.0 refuses a subset of what RSI-6 refused; the
stray check below enforces it.

W4 - the targets. Full set: every one of the 91 named-class cases caught; subset 11/11; OTHER
17/17; subregion-only flags = 0. Holdout (runs/RSI-7b/holdout.json, frozen at 47c968f before any
list authoring): FP share <= 0.10 of holdout flags, and FN = 0 among holdout TPs. Tuning and
holdout are reported separately in runs/RSI-7b/validation-b.json (sha256-pinned inputs, --check).
Targets unmet -> stop before T2, record, fallback (c): removals-t1.json contains the PAREN
statement only.

W5 - removals-t1.json is frozen input for T2: one entry per statement to remove (stmt_id, rule,
mention name, resolved id + label, content word lost, origin; names only, never sentence text).
No verdicts are written here.

Inputs: store/rsi6/statements-b.jsonl and entities.jsonl; the end names as the audit joined them
(work/rsi4, work/rsi1 mentions.jsonl, sha256 pinned); registry/r3-slice-v1.json; the pinned audit
(read for its marks only); registry/p5-wordlists-v1.json (sha256-pinned); runs/RSI-7b/holdout.json
(ids only). Nothing is imported from outside the repo.

Usage: py -B tools/rsi7b_rules.py [--check]. Exit 0 when the W4 targets are met, 2 when unmet.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402  (installs rsi4_guard with no URL; rsi5_scope below)
import rsi7_rules as R7  # noqa: E402  (v1.0's foldings, the pinned-audit recount)

VERSION = "rsi7b-rules/v2.0"
MM = R6.MM
RUNS_B = os.path.join(MM, "runs", "RSI-7b")
VALIDATION_B = os.path.join(RUNS_B, "validation-b.json")
REMOVALS_T1 = os.path.join(RUNS_B, "removals-t1.json")
WORDLISTS = os.path.join(MM, "registry", "p5-wordlists-v1.json")
WORDLISTS_SHA256 = "b2e9ca0835ba33da7ebdf36053a2df0326ec96b728e1aaea3be54cd1ba5aee53"
HOLDOUT = os.path.join(RUNS_B, "holdout.json")
STORE = R7.STORE
FP_MAX = 0.10
ROLES = R6.ROLES
FLAG_CLASSES = ("NAMED_CLASS", "SUBSET_ONLY", "OTHER_RESOLUTION_ERROR")
KEEP_CLASSES = ("SUBREGION_ONLY", "FALSE_POSITIVE")
_HYPHEN = re.compile(r"[a-z]+-[a-z]+")

_TERMS = {}       # token -> class
_CONJ = set()
_PHRASING = "function or marker phrasing"


def load_wordlists():
    """The registered lists, pinned by sha256; exits on any mismatch."""
    if R7.sha_file(WORDLISTS) != WORDLISTS_SHA256:
        sys.exit("rsi7b_rules: registry/p5-wordlists-v1.json is not the pinned sha256 "
                 + WORDLISTS_SHA256)
    with open(WORDLISTS, encoding="utf-8") as f:
        w = json.load(f)
    for e in w["entries"]:
        _TERMS[e["term"]] = e["class"]
    _CONJ.update(w["conjunction_terms"])
    return w


def list_covered(t):
    return t in _TERMS and t not in _CONJ


def conj_covered(toks, i):
    """'and'/'or' covered only when both adjacent tokens are list terms of the same class."""
    if toks[i] not in _CONJ or i == 0 or i == len(toks) - 1:
        return False
    lc, rc = _TERMS.get(toks[i - 1]), _TERMS.get(toks[i + 1])
    return bool(lc and rc and lc == rc)


def content_words_v3(mention, ids, region, qualifier, ctx_cell):
    """The mention's content words under v2.0: v1.0's four foldings (read-only), then the word
    lists, the conjunction rule, the context-field reading and the hyphen-compound reading.

    R7.content_words_v2 returns the v1.0 SURVIVORS - the mention's tokens no folding covers.
    v2.0 filters that survivor list (a list term is no longer a content word); the conjunction
    terms are decided by adjacency, never by the plain pass; the hyphen reading re-injects
    compounds of two region words."""
    ids3 = [x for x in list(ids) if x] + ([ctx_cell] if ctx_cell else [])
    base = R7.content_words_v2(mention, ids3, region, qualifier)
    low = str(mention or "").lower()
    hyphens = _HYPHEN.findall(low)
    if not base and not hyphens:
        return []
    out = [t for t in base if t not in _CONJ and not list_covered(t)]
    if base or hyphens:
        toks = R6.tokens(mention)
        for i, t in enumerate(toks):
            if t in _CONJ and not conj_covered(toks, i) and t not in out:
                out.append(t)
        if hyphens:
            reg = R7.region_words()
            names_text = " | ".join(" ".join(R7.names_of(i)) for i in ids3 if i)
            for m in hyphens:
                parts = m.split("-")
                if len(parts) != 2 or m in out:
                    continue
                if m.lower() in names_text.lower():   # the compound is a registered name's own form
                    continue
                if all(R7.covered(p, reg) for p in parts):
                    out.append(m)
    return out


def run3():
    """The store scan with v2.0 coverage; the shape of rsi7_rules.run() with the row's context."""
    rows = R7.read_jsonl(os.path.join(STORE, "statements-b.jsonl"))
    names = R7.end_names()
    paren, drop, unjoined = [], [], collections.Counter()
    for r in rows:
        n = names.get(r["stmt_id"])
        if n is None:
            unjoined[R7.origin(r)] += 1
            continue
        ctx = r.get("context") or {}
        for role in ROLES:
            eid = (r.get(role.lower()) or {}).get("id")
            if R6.subtype_paren(n.get(role), eid):
                ent = R6.end_entity(eid)
                paren.append({"stmt_id": r["stmt_id"], "rule": "R-SUBTYPE-PAREN", "origin": R7.origin(r),
                              "role": role, "mention_kind": "end", "mention": n[role], "id": eid,
                              "label": (R7.names_of(ent) or [""])[0], "content_words": [],
                              "pmid": r["evidence"]["pmid"]})
        s = {"subject": {"name": n.get("SUBJECT"), "place": n.get("SUBJECT_PLACE")},
             "object": {"name": n.get("OBJECT"), "place": n.get("OBJECT_PLACE")}}
        for role in ROLES:
            e = s.get(role.lower())
            i = str(R6._field(r.get(role.lower()), "id") or "")
            if not i:
                continue
            parts = i[4:].split("|") if i.startswith("var:") else []
            checks = []
            if R6.end_entity(i).startswith("CL:"):
                checks.append(("cell", e.get("name"), [R6.end_entity(i)]))
            if R6.nonnull(e.get("place")):
                checks.append(("place", e.get("place"),
                               parts[1:2] if len(parts) > 2
                               else [x for x in (ctx.get("cell_population"), ctx.get("region")) if x]))
            for kind, text, ids in checks:
                w = content_words_v3(text, ids, ctx.get("region"), "", ctx.get("cell_population"))
                if w:
                    drop.append({"stmt_id": r["stmt_id"], "rule": "R-SUBTYPE-DROP-v2", "origin": R7.origin(r),
                                 "role": role, "mention_kind": kind, "mention": str(text),
                                 "resolved": [{"id": x, "label": (R7.names_of(x) or [""])[0]} for x in ids],
                                 "region": ctx.get("region"), "content_words": w,
                                 "pmid": r["evidence"]["pmid"]})
    return rows, paren, drop, unjoined


def confusion(marks, flagged, subset_ids):
    per = {}
    for c in FLAG_CLASSES + KEEP_CLASSES:
        ids = [s for s in subset_ids if marks[s] == c]
        hit = sum(1 for s in ids if s in flagged)
        per[c] = ({"n": len(ids), "true_positives": hit, "false_negatives": len(ids) - hit}
                  if c in FLAG_CLASSES else
                  {"n": len(ids), "false_positives": hit, "true_negatives": len(ids) - hit})
    return per


def validate(rows, paren, drop, unjoined, wordlists):
    marks, cases, audit_paren, class_labels = R7.audit_marks()
    flagged = {x["stmt_id"] for x in drop}
    stray = sorted(flagged - set(marks))
    full = confusion(marks, flagged, list(marks))
    holdout_ids = json.load(open(HOLDOUT, encoding="utf-8"))["holdout_ids"]
    hold = confusion(marks, flagged, holdout_ids)
    tp_h = sum(hold[c]["true_positives"] for c in FLAG_CLASSES)
    fp_h = sum(hold[c]["false_positives"] for c in KEEP_CLASSES)
    share_h = round(fp_h / (tp_h + fp_h), 4) if tp_h + fp_h else 0.0
    sub_flags = full["SUBREGION_ONLY"]["false_positives"]  # the full set already contains the holdout
    named_missed = sorted(s for s, k in marks.items() if k == "NAMED_CLASS" and s not in flagged)
    other_missed = sorted(s for s, k in marks.items() if k == "OTHER_RESOLUTION_ERROR" and s not in flagged)
    subset_missed = sorted(s for s, k in marks.items() if k == "SUBSET_ONLY" and s not in flagged)
    missed_detail = [{"stmt_id": x["stmt_id"], "role": x["role"], "mention_kind": x["mention_kind"],
                      "mention_name": x["mention"], "audit_reasons": x["reasons"]}
                     for s in named_missed + subset_missed + other_missed
                     for x in cases[s] if x["verdict"] == R7.REAL]
    met = (full["NAMED_CLASS"]["false_negatives"] == 0 and full["SUBSET_ONLY"]["false_negatives"] == 0
           and full["OTHER_RESOLUTION_ERROR"]["false_negatives"] == 0 and sub_flags == 0
           and share_h <= FP_MAX
           and sum(hold[c]["false_negatives"] for c in FLAG_CLASSES) == 0 and not stray)
    out = {
        "schema": "mechmap/rsi7b-validation/v1", "rules_version": VERSION,
        "rsi7_rules_version": R7.VERSION, "rsi6_rules_version": R6.VERSION,
        "subtype_paren_version": R6.SUBTYPE_PAREN_VERSION,
        "wordlists_version": wordlists["generator"], "wordlists_sha256": WORDLISTS_SHA256,
        "holdout_sha256": R7.sha_file(HOLDOUT), "holdout_seed": json.load(open(HOLDOUT, encoding="utf-8"))["seed"],
        "audit": R7.AUDIT, "audit_sha256": R7.AUDIT_SHA256,
        "store": "store/rsi6/statements-b.jsonl", "store_sha256": R7.sha_file(os.path.join(STORE, "statements-b.jsonl")),
        "store_rows": len(rows), "rows_without_end_names": dict(unjoined),
        "command": "py -B tools/rsi7b_rules.py",
        "foldings": {"v1_foldings": "rsi7_rules v1.0 (read-only)", "wordlist_terms": len(_TERMS),
                     "conjunction_terms": sorted(_CONJ),
                     "readings": ["context-field (the row's context cell_population joins the cell check)",
                                  "hyphen-compound (two region words survive as one token, unless the compound is a registered name's own form)"]},
        "targets": {
            "rule": ("W4: full set - named 91/91, subset 11/11, OTHER 17/17, subregion-only flags = 0; "
                     "holdout - FP share <= 0.10 of holdout flags and FN = 0 among holdout TPs"),
            "full": {"named_caught": full["NAMED_CLASS"]["true_positives"], "named_total": full["NAMED_CLASS"]["n"],
                     "subset_caught": full["SUBSET_ONLY"]["true_positives"], "subset_total": full["SUBSET_ONLY"]["n"],
                     "other_caught": full["OTHER_RESOLUTION_ERROR"]["true_positives"],
                     "other_total": full["OTHER_RESOLUTION_ERROR"]["n"],
                     "subregion_only_flags": sub_flags,
                     "flagged_statements": len(flagged & set(marks)),
                     "true_positives": sum(full[c]["true_positives"] for c in FLAG_CLASSES),
                     "false_positives": sum(full[c]["false_positives"] for c in KEEP_CLASSES),
                     "false_positive_share": round(sum(full[c]["false_positives"] for c in KEEP_CLASSES)
                                                   / max(1, len(flagged & set(marks))), 4)},
            "holdout": {"true_positives": tp_h, "false_positives": fp_h, "flags": tp_h + fp_h,
                        "false_positive_share": share_h, "false_negatives": sum(hold[c]["false_negatives"] for c in FLAG_CLASSES)},
            "met": met,
        },
        "confusion_full": full, "confusion_holdout": hold, "class_labels": class_labels,
        "flagged_outside_rsi6_refusals": stray,
        "missed_flag_class_detail": missed_detail,
        "remaining_false_positive_statements": sorted(s for s in flagged
                                                      if marks.get(s) in KEEP_CLASSES),
        "remaining_false_positive_words": dict(collections.Counter(
            w for x in drop if marks.get(x["stmt_id"]) in KEEP_CLASSES
            for w in x["content_words"]).most_common(40)),
        "R-SUBTYPE-PAREN": {"statements": sorted({x["stmt_id"] for x in paren}), "audit": audit_paren,
                            "same": sorted({x["stmt_id"] for x in paren}) == audit_paren},
    }
    return out, met, paren, drop


def removals(paren, drop, met):
    """W5: one entry per statement to remove; its ends, names and lost words. No sentence text,
    no verdict. Under fallback (c) the list contains the PAREN statement only."""
    src = list(paren) if not met else sorted(paren + drop, key=lambda x: (x["stmt_id"], x["rule"], x["role"], x["mention_kind"]))
    by = collections.OrderedDict()
    for x in src:
        e = by.setdefault(x["stmt_id"], {"stmt_id": x["stmt_id"], "origin": x["origin"], "pmid": x["pmid"],
                                         "rules": [], "ends": []})
        if x["rule"] not in e["rules"]:
            e["rules"].append(x["rule"])
        end = {"rule": x["rule"], "role": x["role"], "mention_kind": x["mention_kind"],
               "mention_name": x["mention"], "content_words_lost": x["content_words"]}
        if x["rule"] == "R-SUBTYPE-PAREN":
            end["resolved"] = [{"id": x["id"], "label": x["label"]}]
        else:
            end["resolved"], end["region"] = x["resolved"], x["region"]
        e["ends"].append(end)
    out = list(by.values())
    return {"schema": "mechmap/rsi7-removals/v1", "rules_version": VERSION,
            "wordlists_sha256": WORDLISTS_SHA256, "store": "store/rsi6/statements-b.jsonl",
            "note": ("names only, never sentence text; no verdict. Frozen input for T2 (W5)."
                     if met else
                     "fallback (c): the PAREN statement only; the refined test's targets are unmet "
                     "and nothing else is removed this cycle."),
            "statements": len(out), "by_rule": dict(collections.Counter(r for e in out for r in e["rules"])),
            "by_origin": dict(collections.Counter(e["origin"] for e in out)), "removals": out}


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        wordlists = load_wordlists()
        rows, paren, drop, unjoined = run3()
        val, met, paren, drop = validate(rows, paren, drop, unjoined, wordlists)
        rem = removals(paren, drop, met)
        outs = {VALIDATION_B: dump(val), REMOVALS_T1: dump(rem)}
        if check:
            bad = [p for p, t in outs.items() if not os.path.exists(p) or open(p, encoding="utf-8", newline="").read() != t]
            print("rsi7b_rules --check:", "DIFFERENT " + str([os.path.relpath(p, MM) for p in bad]) if bad else "identical")
            return 1 if bad else 0
        os.makedirs(RUNS_B, exist_ok=True)
        for p, t in outs.items():
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        print(json.dumps(val["targets"], indent=1))
        return 0 if met else 2


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
