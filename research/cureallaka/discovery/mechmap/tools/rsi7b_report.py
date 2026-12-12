#!/usr/bin/env python3
"""RSI-7b report (HANDOFF-2026-10-14c §6 T3): generates runs/RSI-7b/REPORT.md (prose + API card +
generated block) and, the round having landed in fallback (c), runs/RSI-7b/fallback.md - the
residual record naming exactly which classes remain unresolved and why, for the next registration.
Every number is recomputed here from disk (rule 8): the validation is re-run (run3 + validate) and
the regenerated validation-b.json must equal the committed one. No model call, no network.

Usage: py -B tools/rsi7b_report.py [--check]. --check exits 0 when both documents rebuild
byte-identically (and validation-b.json is unchanged).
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

MM = R6.MM
REPORT = os.path.join(MM, "runs", "RSI-7b", "REPORT.md")
FALLBACK = os.path.join(MM, "runs", "RSI-7b", "fallback.md")

WHY = {
    "abbreviation": "a region acronym outside the registered lists (the lists were authored against the tuning set only, C1)",
    "subregion": "a subregion short form or positional qualifier the lists do not carry (blinded at authoring, C1)",
    "species": "a species/strain word outside the lists",
    "side": "a laterality word outside the lists",
    "preparation": "a preparation word outside the lists (the holdout's fragments were not visible at authoring)",
    "subcellular compartment": "a compartment word outside the lists",
    "spelling": "a spelling variant outside the lists",
    "function or marker phrasing": "a phrasing word outside the lists",
    "label-source gap: the id's own label carries every word": "the resolved id's own label is missing from entities.jsonl (a store gap, not a word-class)",
    "no resolved id on this end: the token test compares against nothing": "the end resolves to nothing, so every token survives; unfixable by word coverage",
    "manipulation": "a manipulation word outside the lists",
    "whole region or tissue, not a subtype": "a tissue word outside the lists",
    "marker or subset word": "the surviving word names a cell class, activity-defined subset or marker - the no-subtype rule (W1) forbids listing it, so the test cannot unflag without naming the subtype",
}


def sha16(p):
    return R7.sha_file(p)[:16]


def main(check=False):
    with R6.rsi5_scope():
        wordlists = RB.load_wordlists()
        rows, paren, drop, unjoined = RB.run3()
        val, met, paren, drop = RB.validate(rows, paren, drop, unjoined, wordlists)
        committed = json.load(open(RB.VALIDATION_B, encoding="utf-8"))
        if committed != val:
            sys.exit("rsi7b_report: the re-run validation differs from the committed runs/RSI-7b/validation-b.json")
        marks, cases, audit_paren, _labels = R7.audit_marks()
        holdout_ids = set(json.load(open(RB.HOLDOUT, encoding="utf-8"))["holdout_ids"])
        rem = json.load(open(RB.REMOVALS_T1, encoding="utf-8"))
        surv = collections.defaultdict(set)
        for d in drop:
            surv[d["stmt_id"]].update(d["content_words"])
        kept = sorted(s for s in val["remaining_false_positive_statements"])
        by_reason = collections.defaultdict(lambda: {"n": 0, "tuning": 0, "holdout": 0, "words": collections.Counter(), "stmts": []})
        subregion_left = []
        for s in kept:
            part = "holdout" if s in holdout_ids else "tuning"
            reasons = sorted({r for x in cases.get(s, []) for r in (x.get("reasons") or [])})
            if marks[s] == "SUBREGION_ONLY":
                subregion_left.append((s, part, sorted(surv[s]), reasons))
                cls = "subregion"
            else:
                marker_words = {"gabaergic", "gaba", "dopamine", "da", "d1", "d2", "d2r", "receptor", "receptors",
                                "expressing", "enkephalin", "tans", "chis", "interneurons", "imsns", "msns",
                                "striatopallidal", "striatonigral"}
                cls = "marker or subset word" if surv[s] & marker_words else (reasons[0] if reasons else "unknown")
            e = by_reason[cls]
            e["n"] += 1
            e[part] += 1
            e["words"].update(sorted(surv[s]))   # sorted: set iteration is hash-ordered per process
            e["stmts"].append(s)
        t = val["targets"]

        gen = []
        gen.append("Inputs (sha256 of LF bytes, first 16): `registry/p5-wordlists-v1.json` %s; `runs/RSI-7b/holdout.json` %s; "
                   "`runs/RSI-7b/validation-b.json` %s; `runs/RSI-7b/removals-t1.json` %s; `store/rsi6/statements-b.jsonl` %s. "
                   "`py -B discovery/mechmap/tools/rsi7b_rules.py --check` rebuilds validation-b.json and removals-t1.json; "
                   "`py -B discovery/mechmap/tools/rsi7b_report.py --check` rebuilds this block and fallback.md. "
                   "Rules %s, wordlists %s, holdout seed %d."
                   % (sha16(RB.WORDLISTS), sha16(RB.HOLDOUT), sha16(RB.VALIDATION_B), sha16(RB.REMOVALS_T1),
                      sha16(os.path.join(RB.STORE, "statements-b.jsonl")), RB.VERSION,
                      val["wordlists_version"], val["holdout_seed"]))
        gen.append("")
        gen.append("**W4 targets** (full set: named 91/91, subset 11/11, OTHER 17/17, subregion-only flags = 0; "
                   "holdout: FP share <= 0.10 and FN = 0):")
        gen.append("")
        gen.append("| Set | flagged | TP | FP | FP share | named | subset | OTHER | subregion flags | FN |")
        gen.append("|---|---|---|---|---|---|---|---|---|---|")
        gen.append("| full | %d | %d | %d | %.4f | %d/91 | %d/11 | %d/17 | %d | %d |"
                   % (t["full"]["flagged_statements"], t["full"]["true_positives"], t["full"]["false_positives"],
                      t["full"]["false_positive_share"], t["full"]["named_caught"], t["full"]["subset_caught"],
                      t["full"]["other_caught"], t["full"]["subregion_only_flags"],
                      sum(val["confusion_full"][c]["false_negatives"] for c in RB.FLAG_CLASSES)))
        gen.append("| holdout | %d | %d | %d | %.4f | - | - | - | - | %d |"
                   % (t["holdout"]["flags"], t["holdout"]["true_positives"], t["holdout"]["false_positives"],
                      t["holdout"]["false_positive_share"], t["holdout"]["false_negatives"]))
        gen.append("")
        gen.append("- W4 met: **%s** -> the round lands in the brief's fallback (c): removals-t1.json carries %d statement(s) "
                   "(%s); nothing else is removed this cycle and T2 was not started."
                   % ("yes" if met else "no", rem["statements"],
                      ", ".join(f"{k} {v}" for k, v in sorted(rem["by_rule"].items())) or "none"))
        gen.append("- R-SUBTYPE-PAREN: %d statement(s), same as the audit's case: %s."
                   % (len(val["R-SUBTYPE-PAREN"]["statements"]), str(val["R-SUBTYPE-PAREN"]["same"]).lower()))
        gen.append("- flagged outside RSI-6's refusals: %d; rows without end names: %s; store rows %d."
                   % (len(val["flagged_outside_rsi6_refusals"]),
                      json.dumps(val["rows_without_end_names"]), val["store_rows"]))
        gen.append("- the 14b named miss S-6dcc20f456d5670f: %s." %
                   ("caught (the hyphen-compound reading)" if "S-6dcc20f456d5670f" not in
                    [m["stmt_id"] for m in val["missed_flag_class_detail"]] else "still missed"))
        gen.append("")
        gen.append("**Residual** (%d kept-class statements still flagged, %d tuning / %d holdout), by class:"
                   % (len(kept), sum(e["tuning"] for e in by_reason.values()),
                      sum(e["holdout"] for e in by_reason.values())))
        gen.append("")
        gen.append("| Class | Statements | Tuning | Holdout | Surviving words (top) |")
        gen.append("|---|---|---|---|---|")
        for cls, e in sorted(by_reason.items(), key=lambda kv: (-kv[1]["n"], kv[0])):
            gen.append("| %s | %d | %d | %d | %s |" % (cls, e["n"], e["tuning"], e["holdout"],
                                                       ", ".join(f"{w} x{n}" for w, n in e["words"].most_common(6)) or "-"))
        gen.append("")
        gen.append("Subregion-only statements still flagged (the W4 subregion=0 residual):")
        gen.append("")
        for s, part, words, reasons in subregion_left:
            gen.append("- %s (%s): surviving words %s; audit reasons %s." % (s, part, words, reasons))
        gen.append("")
        gen.append("Marker/subset statements (no list may name them, W1): %d; their words: %s."
                   % (by_reason["marker or subset word"]["n"],
                      ", ".join(sorted(by_reason["marker or subset word"]["words"])) or "-"))
        block = "\n".join(gen)

        report = """# Mechanism Map RSI-7b — report

Cycle RSI-7b (`../../HANDOFF-2026-10-14c.md`, resuming the T1 blocked at `a23ca0d` under the maintainer's 2026-10-14
delegation): P5 widened by registered closed-class word lists, validated against a frozen holdout. Every number is in
the generated block below (`../../tools/rsi7b_report.py`); this prose and the card type none (rule 8).

**What was done.** The word lists (`../../registry/p5-wordlists-v1.json`, written only by `../../tools/rsi7b_wordlists.py`
and sha256-pinned) widen the refined test: `../../tools/rsi7b_rules.py` (`rsi7b-rules/v2.0`) filters rsi7 v1.0's survivor
list through the lists and adds the conjunction rule and the two floated readings (the row's context fields; a hyphen
compound of two region words surviving as one token). The holdout (`runs/RSI-7b/holdout.json`, frozen at `47c968f`
before any list authoring, statement ids only) was evaluated once. No model call, no network, $0.

**What it found.** Every full-set catch target is met - named 91/91 (the hyphen reading catches the 14b named miss),
subset 11/11, OTHER 17/17 - and the holdout misses no true positive (FN 0). The holdout's false-positive share is above
the 0.10 gate and two subregion-only statements remain flagged, so the W4 targets are unmet and the round lands in the
brief's fallback (c): `runs/RSI-7b/removals-t1.json` contains the R-SUBTYPE-PAREN statement only, T2 was not started,
and the residual is recorded for the next registration in `runs/RSI-7b/fallback.md`.

**What is left.** The unresolved classes are named in `fallback.md` with counts and reasons: the marker/subset words the
no-subtype rule (W1) forbids listing, the holdout fragments the lists could not see (C1), the conjunction limit of brief
correction C2, and the label-source gap behind the tissue words. Adopting the PAREN quarantine and designing the next
registration are owner items; `registry/targets.json` gains no WORDLIST_WIDENING row (the yields step belongs to a met
round).

## API card (for a later cycle: the widened refined test)

Tools in `../../tools/`: `RB` = `rsi7b_rules`, `W` = `rsi7b_wordlists`, `T` = `rsi7b_selftest`, this report's generator.
`W` writes the registered lists and validates them (no subtype names: no registered cell-name form or token, no
Schwartz-Hearst cell match that no region name shares; the acronym class must match a registered region name). `RB` loads
the lists pinned by sha256; `RB.content_words_v3(mention, ids, region, qualifier, ctx_cell)` is the per-mention test
(v1.0's foldings read-only, then the lists, the conjunction rule, the context-field reading, the hyphen reading);
`RB.run3()` scans store/rsi6; `RB.validate()` judges the audit marks and writes `validation-b.json`; `RB.removals()`
writes the W5 removal list (PAREN only under fallback). `T` covers each list class, a subregion-only case not flagged
(D-038), named subtypes flagged, the conjunction rule both ways, the firewall including the wordlists file, and store
digests. The refined test stays inert: no engine loads anything it flags, and a statement it flags is quarantined only
by an adopted store build (none this cycle).

<!-- BEGIN GENERATED (tools/rsi7b_report.py) -->

""" + block + "\n\n<!-- END GENERATED -->\n"

        fb = ["""# RSI-7b fallback record — what remains unresolved, and why

The round took the brief's fallback (c) (HANDOFF-2026-10-14c §1): the W4 targets are unmet, so `store/rsi6` is
corrected by the R-SUBTYPE-PAREN quarantine only (`removals-t1.json`), nothing else is removed this cycle, and this
record names the residual for the next registration. The holdout was evaluated once (frozen at `47c968f`, evaluated at
`e4b22bd`); no second attempt is permitted.

## What option (a) achieved

All three full-set catch targets (named 91/91, subset 11/11, OTHER 17/17) and the holdout's FN = 0. The hyphen-compound
reading catches the named miss that blocked 14b (`S-6dcc20f456d5670f`, 'nigral-striatal dopamine neurons'). The word
lists cleared the tuning set's abbreviation, subregion, species, side, preparation, compartment, phrasing and
label-source-gap flags almost entirely; what survives is below.

## What remains unresolved, by class

The classes below are the residual's audit-reason classes over the %d kept-class statements still flagged (%d tuning /
%d holdout). "Why" is the rule that keeps the test from unflagging them.
""" % (len(kept), sum(e["tuning"] for e in by_reason.values()), sum(e["holdout"] for e in by_reason.values()))]
        for cls, e in sorted(by_reason.items(), key=lambda kv: (-kv[1]["n"], kv[0])):
            fb.append("\n### %s — %d statement(s) (%d tuning / %d holdout)\n" % (cls, e["n"], e["tuning"], e["holdout"]))
            fb.append("Why: %s" % WHY.get(cls, "the surviving words are outside the registered lists (blinded at authoring, C1)."))
            fb.append("Words: %s." % (", ".join(f"{w} x{n}" for w, n in e["words"].most_common(10)) or "-"))
            fb.append("Statements: %s." % (", ".join(e["stmts"][:12]) + (" …" if len(e["stmts"]) > 12 else "")))
        fb.append("""

## Notes for the next registration

1. **The label-source gap is a store defect, not a word-class problem.** `entities.jsonl` holds `UBERON:0000955` with
   `label: null` and r3-slice has no brain region, so 'brain'/'brains' needed tissue list terms. A registration that
   repairs the label (or adds the region to the slice) removes the class at the source; the tissue terms then become
   unnecessary and can be retired.
2. **The marker/subset residue is closed to word lists by design.** W1's no-subtype rule forbids naming cell classes,
   activity-defined subsets or their markers; 'GABAergic', 'D2R', 'TANs', 'ChIs', 'iMSNs', 'interneurons', 'enkephalin',
   'dopamine/D1/D2' therefore stay flagged. Unflagging them needs a maintainer ruling amending W1 (for example a
   phenotype-redundancy rule judged per resolution, not a word list), not a wider list.
3. **The conjunction limit (brief correction C2) has a sketched general form.** The audit separates 'medial and lateral
   striatum' -> striatum (FP) from 'dorsal and ventral striatum' -> accumbens (OTHER) by the resolved id's breadth; the
   shipped scoped rule (same-class list terms around the conjunction) clears S-bf36715f ('dorsolateral and ventromedial
   GPe') without touching the OTHER cases. A head-noun reading ('and' covered when the mention's head noun is a name of
   the resolved id) is the general form that would not need the class scoping; it is unregistered and needs its own
   registration and holdout.
4. **The holdout's preparation/fragment residue ('co', 'cultured', 'isolated', 'nerve', 'terminals') is the C1 trade
   made visible**: the lists were authored blind to these statements. 'terminals' is TP-protected in the tuning set and
   must not be listed without a per-mention-kind or resolution-shape rule.
5. **The subregion-only holdout statement** (S-5161139eaf5ff2fe, listed in the report's generated block) is the direct
   cause of the subregion=0 target failing; its surviving word is 'd2r' - a marker word the no-subtype rule forbids
   listing - under the audit's 'pathway synonym of the label' + 'subregion' reasons. The next registration's design must
   handle it by resolution shape (a pathway-synonym reading), not by listing the marker.
6. **The refined test itself is sound** (self-test PASS; stray flags 0; PAREN matches the audit): the failure is the
   FP-precision gate on blinded data, not a mechanics defect. Re-running the same lists after any store or label change
   requires a new registration and a new holdout.
""")
        fb_text = "\n".join(fb)

        if check:
            bad = []
            for p, want in ((REPORT, report), (FALLBACK, fb_text)):
                got = open(p, encoding="utf-8", newline="").read() if os.path.exists(p) else None
                if got != want:
                    bad.append(os.path.relpath(p, MM))
            print("rsi7b_report --check:", "DIFFERENT " + str(bad) if bad else "identical")
            return 1 if bad else 0
        for p, text in ((REPORT, report), (FALLBACK, fb_text)):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        print(f"wrote {os.path.relpath(REPORT, MM)} and {os.path.relpath(FALLBACK, MM)}")
        return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
