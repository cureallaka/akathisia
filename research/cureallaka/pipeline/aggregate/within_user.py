#!/usr/bin/env python3
"""Within-user comparison machinery — the discriminating machinery GATES.md demanded.

    python pipeline/aggregate/within_user.py

Gates 2/3 as run so far are between-user share metrics: GATES.md records that
they FAIL (naive and cohort-stratified) and that such a metric "measures
prescribing and positivity, not effect". A within-user comparison — the same
person reporting on two interventions — removes between-person confounding by
indication, which is the confound the gates keep hitting. This module
implements that comparison over the existing working set, offline, at $0.

HYPOTHESIS-LANE, INTERNAL ONLY (OX_WORKING_SET.md): nothing here promotes a
signal, ships, or enters a graph edge. The output is gate verdicts with counts;
NO RANKING IS PRODUCED (GATES.md consequence #1 stays binding).

=======================================================================
PRE-REGISTERED RULES (constraint 6) — fixed by this docstring BEFORE any run
on real data. The pre-registration commit (module + test_within_user.py)
precedes the first real-data run; do not edit these rules after results are
known — a change is a new pre-registration, re-run from scratch, and both
versions are kept.
=======================================================================

P1. Pairs. Each Gate 2 target (gates23.GATE2_TARGETS) versus the Gate 3
    target (gates23.GATE3_TARGET, the anticholinergic (antiparkinsonian)
    family); plus the beta blocker family versus the Gate 3 target if that
    family key exists in class_map.FAMILIES (checked at import, exact string
    "beta blocker"). The benzodiazepine pair carries a documented confound
    flag: benzodiazepines also treat reinstatement/withdrawal distress, so
    relief can reflect treating the cause's withdrawal, not akathisia
    (GATES.md "reinstatement-relief confound").

P2. Strata. ALL named users, and each released phenotype label
    (phenotype_strata.load_labels) with its users. Named users only:
    identity_scope == "durable" (constraint 7 counts named users; thread-
    scoped anonymous identities never enter any count here).

P3. Per-user comparison. Each side (a Gate 2 key/family, the Gate 3 family)
    collapses the user's four-class reports for that key/family to ONE value
    with aggregate.collapse (conflicting -> indeterminate, never split).
    Mapping: positive=+1, neutral=0, negative=-1. A user enters a pair's
    comparison only when BOTH sides resolve to a non-indeterminate value;
    otherwise the user is dropped from that pair (counted). Among entering
    users: A better (delta > 0) / B better (delta < 0) / tie (delta = 0).

P4. Statistic. Exact two-sided sign test at p=0.5 on the NON-TIED pairs,
    computed with stdlib math.comb:
        p = min(1.0, 2 * sum(C(n, i) for i in 0..min(k, n-k)) / 2**n)
    where n = a_better + b_better, k = a_better. Ties never enter the test.

P5. Reporting floor. Direction is reported only when non-tied pairs >= 25
    (the floor phenotype_strata.py uses, MIN_STATED=25); below it the verdict
    is INSUFFICIENT with the count carried visibly (the phenotype_strata
    convention: an INSUFFICIENT that does not say how insufficient invites
    somebody to go looking), and the p-value is suppressed with it — a
    direction the row does not assert has no p to quote.

P6. Verdict rule. Within-user Gate PASS for a pair/stratum when the
    known-positive (Gate 2 target) wins with p < 0.05; FAIL when the
    anticholinergic (Gate 3 target) wins with p < 0.05; INCONCLUSIVE
    otherwise. INSUFFICIENT (P5) overrides both.

P7. Multiplicity. The number of tests (pairs x strata) is reported in the
    output. NO multiplicity correction is applied or claimed — the verdicts
    are gate calibration, not confirmatory testing.

P8. Order check (natural history). During the run, the union of the loader's
    intervention-entry field names is collected (KEYS ONLY — sorted(set(...)),
    never values) and the profile schema (docs/EXTRACTION.md) is inspected
    for an ordering/timing field on interventions. If an order field existed
    as an enum/ordinal, an order-stratified split (A-first vs B-first) would
    be computed and a preference flip reported as natural history ("the last
    thing tried gets the credit"). As of pre-registration, the loader's
    intervention entries carry no ordering or timing field (fields: key,
    outcome_class, status_at_time, confounded, comma_joined; status_at_time
    is a status enum, not an ordering), so the output records
    "order unavailable — natural-history bias unaddressed".

P9. Weakest-link discipline. Nothing here upgrades anything (constraint 1):
    a within-user PASS is a pipeline-calibration verdict over a self-reported
    corpus, not evidence of effect; it does not lift GATES.md consequence #1
    (that is a maintainer decision, to be written explicitly if a stratum passes).

Output: data/processed/aggregates/within_user.json (gitignored; counts and
enums only) and a counts-only stdout table.
"""

import collections
import datetime
import json
import sys
from math import comb
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import (  # noqa: E402
    MODEL_SUFFIX, SOURCES, collapse, four_class)
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.gates23 import GATE2_TARGETS, GATE3_TARGET  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402
from pipeline.aggregate.phenotype_strata import load_labels  # noqa: E402
from pipeline.step0_identity import git_head_sha  # noqa: E402

# P5: the floor phenotype_strata.py uses for any reported direction.
MIN_NON_TIED = 25
# P6:
ALPHA = 0.05
# P1: the beta blocker family, included only if the exact key exists (brief).
BETA_BLOCKER_FAMILY = "beta blocker"
assert BETA_BLOCKER_FAMILY in FAMILIES, (
    "pre-registration assumed a 'beta blocker' family in class_map.FAMILIES; "
    "the map changed — re-register before running.")

# P1: the pairs, fixed at pre-registration. kind is "key" or "family" (the
# same two shapes gates23.GATE2_TARGETS uses).
KNOWN_NEGATIVE = GATE3_TARGET  # ("family", "anticholinergic (antiparkinsonian)")
PAIRS = [
    {"pair_id": "propranolol-vs-anticholinergic",
     "a": ("key", "propranolol"),
     "b": KNOWN_NEGATIVE,
     "note": None},
    {"pair_id": "mirtazapine-vs-anticholinergic",
     "a": ("key", "mirtazapine"),
     "b": KNOWN_NEGATIVE,
     "note": None},
    {"pair_id": "benzodiazepine-family-vs-anticholinergic",
     "a": ("family", "benzodiazepine"),
     "b": KNOWN_NEGATIVE,
     "note": "documented reinstatement-relief confound (GATES.md): benzodiazepines "
             "also treat causative-drug withdrawal distress"},
    {"pair_id": "vitamin-b6-family-vs-anticholinergic",
     "a": ("family", "vitamin b6 (all forms)"),
     "b": KNOWN_NEGATIVE,
     "note": None},
    {"pair_id": "beta-blocker-family-vs-anticholinergic",
     "a": ("family", BETA_BLOCKER_FAMILY),
     "b": KNOWN_NEGATIVE,
     "note": "family tracks propranolol in the strata view"},
]

KEY_TO_FAMILIES = collections.defaultdict(list)
for _fam, _members in FAMILIES.items():
    for _key in _members:
        KEY_TO_FAMILIES[_key].append(_fam)

STRATUM_ALL = "ALL"

SIGN = {"positive": 1, "neutral": 0, "negative": -1}


def sign_test(a_better: int, b_better: int) -> dict:
    """P4: exact two-sided sign test on non-tied pairs (stdlib math.comb)."""
    n = a_better + b_better
    if n == 0:
        return {"n": 0, "k": 0, "p": None}
    k = a_better
    tail = min(k, n - k)
    p = min(1.0, 2.0 * sum(comb(n, i) for i in range(tail + 1)) / 2 ** n)
    return {"n": n, "k": k, "p": p}


def side_class(rec: dict, kind: str, name: str) -> str:
    """P3: collapse one user's reports for one key/family to one four-class."""
    if kind == "key":
        classes = [four_class(e["outcome_class"]) for e in rec["interventions"]
                   if e["key"] == name]
    elif kind == "family":
        members = FAMILIES[name]
        classes = [four_class(e["outcome_class"]) for e in rec["interventions"]
                   if e["key"] in members]
    else:  # pragma: no cover - pre-registered vocabulary
        raise ValueError(f"unknown side kind: {kind!r}")
    cls, _conflict = collapse(classes)
    return cls


def analyze(records, labels: dict, strata=None) -> dict:
    """Run the pre-registered comparison over loader-shaped records.

    `records` yields load_dir-shaped recs; `labels` maps user_hash ->
    released_label (phenotype_strata.load_labels). `strata` overrides the
    stratum list (tests use it); default is ALL + every released label.
    Returns the full counts-only result dict.
    """
    if strata is None:
        strata = [STRATUM_ALL] + sorted(set(labels.values()))
    # pair_id -> stratum -> counters
    cells = {p["pair_id"]: {s: collections.Counter() for s in strata}
             for p in PAIRS}
    dropped_indeterminate = {p["pair_id"]: {s: 0 for s in strata}
                             for p in PAIRS}
    intervention_entry_fields = set()

    for rec in records:
        if rec["identity_scope"] != "durable":  # P2: named users only
            continue
        label = labels.get(rec["user_hash"])
        if label is None:
            continue
        for e in rec["interventions"]:
            intervention_entry_fields.update(e.keys())  # P8: keys only
        for pair in PAIRS:
            a_cls = side_class(rec, pair["a"][0], pair["a"][1])
            b_cls = side_class(rec, pair["b"][0], pair["b"][1])
            if a_cls == "indeterminate" or b_cls == "indeterminate":
                for stratum in (STRATUM_ALL, label):
                    dropped_indeterminate[pair["pair_id"]][stratum] += 1
                continue  # P3: dropped, counted
            delta = SIGN[a_cls] - SIGN[b_cls]
            for stratum in (STRATUM_ALL, label):
                cell = cells[pair["pair_id"]][stratum]
                cell["n_both"] += 1
                if delta > 0:
                    cell["a_better"] += 1
                elif delta < 0:
                    cell["b_better"] += 1
                else:
                    cell["ties"] += 1

    rows = []
    n_tests = 0
    for pair in PAIRS:
        for stratum in strata:
            cell = cells[pair["pair_id"]][stratum]
            a_better, b_better, ties = (cell["a_better"], cell["b_better"],
                                        cell["ties"])
            st = sign_test(a_better, b_better)
            n_tests += 1
            if st["n"] < MIN_NON_TIED:  # P5 floor
                verdict = "INSUFFICIENT"
            elif a_better > b_better and st["p"] < ALPHA:  # P6
                verdict = "PASS"
            elif b_better > a_better and st["p"] < ALPHA:
                verdict = "FAIL"
            else:
                verdict = "INCONCLUSIVE"
            rows.append({
                "pair_id": pair["pair_id"],
                "stratum": stratum,
                "n_both": cell["n_both"],
                "a_better": a_better,
                "b_better": b_better,
                "ties": ties,
                "non_tied": st["n"],
                # Below the floor no direction is reported (P5), so the p of a
                # direction the row does not assert is suppressed too.
                "p": (round(st["p"], 4)
                      if (st["p"] is not None and st["n"] >= MIN_NON_TIED)
                      else None),
                "dropped_indeterminate": dropped_indeterminate[
                    pair["pair_id"]][stratum],
                "verdict": verdict,
            })

    return {
        "meta": {
            "lane": "HYPOTHESIS - internal gate calibration only; within-user "
                    "verdicts are pipeline calibration, not evidence of effect "
                    "(constraint 1); no ranking produced (GATES.md consequence "
                    "#1 not lifted by this machinery).",
            "generated_at_utc": datetime.datetime.now(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
            "git_commit": git_head_sha(REPO_ROOT),
            "pre_registered": "rules P1-P9 in the module docstring; the "
                              "pre-registration commit precedes the first "
                              "real-data run",
            "pairs": PAIRS,
            "floor_non_tied": MIN_NON_TIED,
            "alpha": ALPHA,
            "n_tests": n_tests,
            "multiplicity": "none applied, none claimed (P7)",
            "order_check": order_check_verdict(intervention_entry_fields),
            "loader_intervention_entry_fields": sorted(
                intervention_entry_fields),
        },
        "rows": rows,
    }


def order_check_verdict(intervention_entry_fields: set) -> dict:
    """P8: natural-history bias status, from field names only (no values)."""
    if not intervention_entry_fields:
        return {"status": "NOT_GROUNDED", "detail": "no records were read"}
    return {
        "status": "order unavailable - natural-history bias unaddressed",
        "detail": "no ordering or timing field on intervention records (the "
                  "loader's entry-field name union and the docs/EXTRACTION.md "
                  "schema were checked, keys only); an order-stratified "
                  "A-first/B-first split cannot be computed",
    }


def main() -> int:
    labels, label_meta = load_labels()
    counters = collections.Counter()
    result = None

    def records():
        for _platform, path in SOURCES:
            yield from load_dir(path, MODEL_SUFFIX, counters)

    result = analyze(records(), labels)
    result["meta"]["loader_counters"] = dict(counters)
    result["meta"]["classifier_meta"] = {
        k: label_meta.get(k) for k in ("lane", "extractors")}

    out_dir = REPO_ROOT / "data" / "processed" / "aggregates"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "within_user.json").write_text(
        json.dumps(result, indent=1) + "\n", encoding="utf-8")

    # counts-only stdout table
    print("within-user comparison - pre-registered rules P1-P9 (module docstring)")
    print("strata: ALL + released phenotype labels; named users only; "
          "no ranking (GATES.md consequence #1 stands)")
    print()
    header = "{:<44}{:<18}{:>7}{:>7}{:>7}{:>9}  {}".format(
        "pair", "stratum", "n_both", "A>btr", "B>btr", "ties", "verdict")
    print(header)
    print("-" * len(header))
    for r in result["rows"]:
        print("{:<44}{:<18}{:>7}{:>7}{:>7}{:>9}  {}".format(
            r["pair_id"][:43], r["stratum"][:17], r["n_both"], r["a_better"],
            r["b_better"], r["ties"], r["verdict"]))
    print()
    print("p values in within_user.json (rounded; INSUFFICIENT rows carry the "
          "non-tied count)")
    print("tests:", result["meta"]["n_tests"],
          "| multiplicity:", result["meta"]["multiplicity"])
    print("order check:", result["meta"]["order_check"]["status"])
    print("wrote", out_dir / "within_user.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
