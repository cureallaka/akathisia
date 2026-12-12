#!/usr/bin/env python3
"""RSI-8 rules (HANDOFF-2026-10-16 §1 R2/R3/R5, §2 T3): rsi7c-rules/v1.0, the second registration
of the refined precision test, its validation against the store-precision audit's per-case marks,
and the T2 removal list. No model call; no network (rsi4_guard via rsi6_rules; rsi5_scope).

R2 - what v1.0 wraps and adds. rsi7b-rules/v2.0 is reused read-only: its survivor-list filter
through the registered v1 word lists, the conjunction rule, the context-field reading and the
hyphen-compound reading. On top, v1.0 of this module adds the registered v2 word-list delta
(registry/p5-wordlists-v2.json, written only by tools/rsi7c_wordlists.py and pinned here by
sha256; the v1 file stays byte-identical and pinned by its own tool) and exactly one reading: the
hyphen-concatenation spelling rule - a hyphen compound whose de-hyphenated concatenation is a
registered name token of the resolved ids (or of a registered region name) is covered ('CA-3' ->
'ca3', the registered CA3-field token). A mention is exempted only when every content word it
would lose is covered by a list term or a folding.

R3 - the subregion target, restated before any evaluation (the rationale is in the brief): no
SUBREGION-class statement is flagged whose surviving content words are all recorded RSI-7c
residual survivors. The residual vocabulary is read from the committed runs/RSI-7b/validation-b.json
(pinned by sha256 below; a registered artifact, not a word table in code). A SUBREGION-class
statement exempted this way is reported as the marker-question residual, not counted against the
target; its fate is the maintainer's W1 amendment (fallback.md note 2).

R5 - the targets. Full set: named 91/91, subset 11/11, OTHER 17/17, and R3's subregion target.
Holdout-v2 (runs/RSI-8/holdout.json, frozen at 1148734 before any v2 list authoring): FP share
<= 0.10 of holdout flags, FN = 0 among holdout TPs. Tuning and holdout are reported separately in
runs/RSI-8/validation-c.json (sha256-pinned inputs, --check). Met -> the T4 store build; unmet ->
stop, record, fallback for RSI-9.

Usage: py -B tools/rsi7c_rules.py [--check]. Exit 0 when the targets are met, 2 when unmet.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402
import rsi7_rules as R7  # noqa: E402
import rsi7b_rules as RB  # noqa: E402  (v2.0, reused read-only)

VERSION = "rsi7c-rules/v1.0"
MM = R6.MM
RUNS_8 = os.path.join(MM, "runs", "RSI-8")
VALIDATION_C = os.path.join(RUNS_8, "validation-c.json")
REMOVALS_T2 = os.path.join(RUNS_8, "removals-t2.json")
V2_WORDLISTS = os.path.join(MM, "registry", "p5-wordlists-v2.json")
V2_SHA256 = "632e6169045f2c1fd0d2ee75a8e8342f0963eba00aa85e5c08f4ee10a657936f"
V1_VALIDATION_B = RB.VALIDATION_B
VALIDATION_B_SHA256 = "fc17f18e5638f1d7590a3aa0095e6f2d378486bd7c5aaa1e11c54f618efed661"
HOLDOUT = os.path.join(RUNS_8, "holdout.json")
STORE = R7.STORE
FP_MAX = 0.10
ROLES = R6.ROLES
FLAG_CLASSES = RB.FLAG_CLASSES
KEEP_CLASSES = RB.KEEP_CLASSES
_HYPHEN = RB._HYPHEN
_HYPHEN_NUM = re.compile(r"[a-z0-9]+-[a-z0-9]+")  # the spelling rule reads digit-bearing compounds ('CA-3')

_residual_vocab = None


def load_v2():
    """The registered v2 delta, pinned by sha256; extends rsi7b_rules' term map in place (the
    v1 file stays untouched and pinned by its own tool)."""
    if R7.sha_file(V2_WORDLISTS) != V2_SHA256:
        sys.exit("rsi7c_rules: registry/p5-wordlists-v2.json is not the pinned sha256 " + V2_SHA256)
    RB.load_wordlists()
    with open(V2_WORDLISTS, encoding="utf-8") as f:
        w = json.load(f)
    for e in w["entries"]:
        RB._TERMS[e["term"]] = e["class"]
    return w


def residual_vocabulary():
    """The recorded RSI-7c residual survivors, read from the committed validation-b.json (pinned);
    the R3 exemption's data source - a registered artifact, never a word table in code."""
    global _residual_vocab
    if _residual_vocab is None:
        if R7.sha_file(V1_VALIDATION_B) != VALIDATION_B_SHA256:
            sys.exit("rsi7c_rules: validation-b.json is not the pinned sha256 " + VALIDATION_B_SHA256)
        with open(V1_VALIDATION_B, encoding="utf-8") as f:
            v = json.load(f)
        _residual_vocab = frozenset(v["remaining_false_positive_words"])
    return _residual_vocab


def content_words_v4(mention, ids, region, qualifier, ctx_cell):
    """v2.0's survivor filter (read-only) + the v2 delta lists + the hyphen-concatenation
    spelling rule."""
    w = RB.content_words_v3(mention, ids, region, qualifier, ctx_cell)
    if not w:
        return w
    ids3 = [x for x in list(ids) if x] + ([ctx_cell] if ctx_cell else [])
    names_tokens = set()
    for i in ids3:
        for n in R7.names_of(i):
            names_tokens.update(R6.tokens(n))
    names_tokens.update(R7.region_words())
    low = str(mention or "").lower()
    covered_parts = set()
    for m in _HYPHEN_NUM.findall(low):
        concat = m.replace("-", "")
        if concat in names_tokens:
            covered_parts.update(R6.tokens(m))
    if covered_parts:
        return [t for t in w if t not in covered_parts]
    return w


def run3():
    """The store scan with v1.0 coverage; the shape of rsi7b_rules.run3."""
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
                w = content_words_v4(text, ids, ctx.get("region"), "", ctx.get("cell_population"))
                if w:
                    drop.append({"stmt_id": r["stmt_id"], "rule": "R-SUBTYPE-DROP-v3", "origin": R7.origin(r),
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


def validate(rows, paren, drop, unjoined, w2):
    marks, cases, audit_paren, class_labels = R7.audit_marks()
    flagged = {x["stmt_id"] for x in drop}
    stray = sorted(flagged - set(marks))
    full = confusion(marks, flagged, list(marks))
    holdout_ids = json.load(open(HOLDOUT, encoding="utf-8"))["holdout_ids"]
    hold = confusion(marks, flagged, holdout_ids)
    tp_h = sum(hold[c]["true_positives"] for c in FLAG_CLASSES)
    fp_h = sum(hold[c]["false_positives"] for c in KEEP_CLASSES)
    share_h = round(fp_h / (tp_h + fp_h), 4) if tp_h + fp_h else 0.0
    # R3: the subregion target counts only statements whose surviving words are not all recorded
    # RSI-7c residual survivors; the exempted ones are the marker-question residual.
    vocab = residual_vocabulary()
    sub_coverable, sub_marker = [], []
    for s in flagged:
        if marks.get(s) != "SUBREGION_ONLY":
            continue
        surv = set(w for x in drop if x["stmt_id"] == s for w in x["content_words"])
        (sub_marker if surv <= vocab else sub_coverable).append(s)
    named_missed = sorted(s for s, k in marks.items() if k == "NAMED_CLASS" and s not in flagged)
    other_missed = sorted(s for s, k in marks.items() if k == "OTHER_RESOLUTION_ERROR" and s not in flagged)
    subset_missed = sorted(s for s, k in marks.items() if k == "SUBSET_ONLY" and s not in flagged)
    missed_detail = [{"stmt_id": x["stmt_id"], "role": x["role"], "mention_kind": x["mention_kind"],
                      "mention_name": x["mention"], "audit_reasons": x["reasons"]}
                     for s in named_missed + subset_missed + other_missed
                     for x in cases[s] if x["verdict"] == R7.REAL]
    met = (full["NAMED_CLASS"]["false_negatives"] == 0 and full["SUBSET_ONLY"]["false_negatives"] == 0
           and full["OTHER_RESOLUTION_ERROR"]["false_negatives"] == 0 and not sub_coverable
           and share_h <= FP_MAX
           and sum(hold[c]["false_negatives"] for c in FLAG_CLASSES) == 0 and not stray)
    out = {
        "schema": "mechmap/rsi8-validation/v1", "rules_version": VERSION,
        "rsi7b_rules_version": RB.VERSION, "rsi7_rules_version": R7.VERSION,
        "rsi6_rules_version": R6.VERSION, "subtype_paren_version": R6.SUBTYPE_PAREN_VERSION,
        "wordlists_v2_version": w2["generator"], "wordlists_v2_sha256": V2_SHA256,
        "wordlists_v1_sha256": (w2.get("extends") or {}).get("sha256"),
        "holdout_sha256": R7.sha_file(HOLDOUT), "holdout_seed": json.load(open(HOLDOUT, encoding="utf-8"))["seed"],
        "validation_b_sha256": VALIDATION_B_SHA256,
        "audit": R7.AUDIT, "audit_sha256": R7.AUDIT_SHA256,
        "store": "store/rsi6/statements-b.jsonl", "store_sha256": R7.sha_file(os.path.join(STORE, "statements-b.jsonl")),
        "store_rows": len(rows), "rows_without_end_names": dict(unjoined),
        "command": "py -B tools/rsi7c_rules.py",
        "readings": {"v2_wrapped": "rsi7b-rules/v2.0 (lists v1, conjunction rule, context-field, hyphen-compound)",
                     "v2_delta_terms": len(w2.get("entries") or []),
                     "new": "hyphen-concatenation spelling rule (a compound whose de-hyphenated form is a registered name token)"},
        "targets": {
            "rule": ("RSI-8 R5: full set - named 91/91, subset 11/11, OTHER 17/17, and R3's "
                     "subregion target (no SUBREGION-class statement flagged whose surviving words "
                     "are not all recorded RSI-7c residual survivors); holdout-v2 - FP share "
                     "<= 0.10 and FN = 0"),
            "full": {"named_caught": full["NAMED_CLASS"]["true_positives"], "named_total": full["NAMED_CLASS"]["n"],
                     "subset_caught": full["SUBSET_ONLY"]["true_positives"], "subset_total": full["SUBSET_ONLY"]["n"],
                     "other_caught": full["OTHER_RESOLUTION_ERROR"]["true_positives"],
                     "other_total": full["OTHER_RESOLUTION_ERROR"]["n"],
                     "subregion_only_flags_coverable": len(sub_coverable),
                     "subregion_only_flags_marker_residual": len(sub_marker),
                     "subregion_marker_residual_statements": sorted(sub_marker),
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
        "remaining_false_positive_statements": sorted(flagged),
        "remaining_false_positive_words": dict(collections.Counter(
            w for x in drop for w in x["content_words"]).most_common(40)),
        "R-SUBTYPE-PAREN": {"statements": sorted({x["stmt_id"] for x in paren}), "audit": audit_paren,
                            "same": sorted({x["stmt_id"] for x in paren}) == audit_paren},
    }
    return out, met, paren, drop


def removals(paren, drop, met):
    """W5: one entry per statement to remove; its ends, names and lost words. No sentence text,
    no verdict. Under a fallback the list contains the PAREN statement only."""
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
    return {"schema": "mechmap/rsi8-removals/v1", "rules_version": VERSION,
            "wordlists_v2_sha256": V2_SHA256, "store": "store/rsi6/statements-b.jsonl",
            "note": ("names only, never sentence text; no verdict. Frozen input for the T4 store "
                     "build (R6)." if met else
                     "fallback: the PAREN statement only; the RSI-8 targets are unmet and nothing "
                     "else is removed this cycle."),
            "statements": len(out), "by_rule": dict(collections.Counter(r for e in out for r in e["rules"])),
            "by_origin": dict(collections.Counter(e["origin"] for e in out)), "removals": out}


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        w2 = load_v2()
        rows, paren, drop, unjoined = run3()
        val, met, paren, drop = validate(rows, paren, drop, unjoined, w2)
        rem = removals(paren, drop, met)
        outs = {VALIDATION_C: dump(val), REMOVALS_T2: dump(rem)}
        if check:
            bad = [p for p, t in outs.items() if not os.path.exists(p) or open(p, encoding="utf-8", newline="").read() != t]
            print("rsi7c_rules --check:", "DIFFERENT " + str([os.path.relpath(p, MM) for p in bad]) if bad else "identical")
            return 1 if bad else 0
        os.makedirs(RUNS_8, exist_ok=True)
        for p, t in outs.items():
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        print(json.dumps(val["targets"], indent=1))
        return 0 if met else 2


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
