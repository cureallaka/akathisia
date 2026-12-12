#!/usr/bin/env python3
"""Generate the v0.7 step 0 corpus-query batch (V0.7-PLAN.md §2). Counts only.

    py -B pipeline/extract/make_v07_step0_batch.py          # write the batch
    py -B pipeline/extract/make_v07_step0_batch.py --check  # exit 1 if stale

Writes pipeline/oracle/queries/2026-09-30-v07-step0/: batch.json plus one
cohort_size query per cell, all `test: none` (DESCRIPTIVE, or INSUFFICIENT
under min_n). Every cohort is built on causative anchors whose onset is tied
to stopping or reducing the agent (onset_context = on_or_after_discontinuation),
the population the 8A/8B pivot is about. Three sections, per plan §2:

  G  cell sizes: onset_latency_class x course_after_stopping on the SAME
     anchor (25 cells), and each margin crossed with the classifier's
     REMOVAL_WORSENED and PERSISTENT patterns (20).
  A  anchor availability: how many of those users carry a STATED latency,
     a stated course, both, and the two finer-bucket eligibilities
     (A2: latency within_days | within_4_weeks; A3: course
     resolved_within_4_weeks) - alone and crossed with both patterns.
  K  class strata: the availability rows per causative class, anchor-level
     (the anchor's own key is in the class), so a user's other drugs never
     move them into a stratum.

Batch 2026-09-30-v07-step0b (registered after step0 ran, before its own run)
asks the question step0's A3 row raised: 18 discontinuation-onset users carry
resolved_within_4_weeks, so does A3 (or A2) have a population under ANY onset
context? Section X: the two eligibilities, and within_4_weeks alone, by
onset_context.

A user is counted once per cohort however many anchors match; cells are not
a partition (a user with two discontinuation anchors can sit in two cells),
so rows are never summed. The batch is committed before it is run
(COMMON RULES 9).
"""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BATCH = "2026-09-30-v07-step0"
OUT = REPO / "pipeline" / "oracle" / "queries" / BATCH
SOURCE = {"wing": "cureallaka", "ref": "pipeline/extract/V0.7-PLAN.md#2", "sha": "1991742"}
LANE = "Hypothesis-lane; counts only; a sizing input for the v0.7 costed plan, not a finding."

DISC = ["on_or_after_discontinuation"]
LATENCY = [("within_days", "ld"), ("within_4_weeks", "l4w"), ("one_to_6_months", "l1to6"),
           ("over_6_months", "lo6"), ("not_stated", "lns")]
COURSE = [("resolved_within_4_weeks", "cr4w"), ("resolved_1_to_6_months", "cr1to6"),
          ("persisted_over_6_months", "cpo6"), ("ongoing_at_last_report", "cong"),
          ("not_stated", "cns")]
LAT_STATED = [v for v, _ in LATENCY if v != "not_stated"]
CRS_STATED = [v for v, _ in COURSE if v != "not_stated"]
PATTERNS = [("REMOVAL_WORSENED_PATTERN", "RW"), ("PERSISTENT_PATTERN", "PE")]
# Anchor-level strata. The three analysis2 cohorts are user-level (any causative
# key), so a cohort_family predicate would admit a user whose discontinuation
# anchor is a different drug; family/key on the anchor itself does not.
STRATA = [("antipsychotic", {"family": "antipsychotic"}),
          ("antidepressant", {"family": "antidepressant"}),
          ("benzodiazepine", {"family": "benzodiazepine"}),
          ("antihistamine", {"family": "antihistamine"}),
          ("metoclopramide", {"key": "metoclopramide"})]
AVAIL = [  # (code, title, extra anchor subfields)
    ("all", "any discontinuation-onset anchor", {}),
    ("lat", "latency stated", {"latency": LAT_STATED}),
    ("crs", "course stated", {"course": CRS_STATED}),
    ("both", "latency and course both stated on one anchor",
     {"latency": LAT_STATED, "course": CRS_STATED}),
    ("a2", "A2-eligible: latency within_days or within_4_weeks",
     {"latency": ["within_days", "within_4_weeks"]}),
    ("a3", "A3-eligible: course resolved_within_4_weeks",
     {"course": ["resolved_within_4_weeks"]}),
    ("stop", "agent fully stopped (the course field's own denominator)",
     {"status_current": ["stopped"]}),
    ("stopcrs", "agent fully stopped, course stated",
     {"status_current": ["stopped"], "course": CRS_STATED}),
]
STRATA_AVAIL = ("all", "lat", "a2", "crs", "a3")


def anchor(**sub):
    return {"causative.any": dict({"onset_context": DISC}, **sub)}


def query(qid, title, cohort):
    return {
        "schema": "corpus-query/v1",
        "query_id": qid,
        "title": title,
        "source": SOURCE,
        "hypothesis_under_test": "Descriptive cell count for the v0.7 step 0 split "
                                 "(discontinuation-onset causative anchors). " + LANE,
        "population": {"cohort": cohort},
        "measure": {"kind": "cohort_size"},
        "contrast": None,
        "prediction": {"test": "none", "min_n": 25},
    }


def build():
    qs = []
    for lat, lc in LATENCY:
        for crs, cc in COURSE:
            qs.append(query(f"Q-cure-V7S0-G-{lc}-{cc}",
                            f"discontinuation onset: latency {lat} x course {crs}",
                            [anchor(latency=[lat], course=[crs])]))
    for pat, pc in PATTERNS:
        for lat, lc in LATENCY:
            qs.append(query(f"Q-cure-V7S0-G-{lc}-{pc}",
                            f"discontinuation onset: latency {lat}, pattern {pat}",
                            [anchor(latency=[lat]), {"pattern": [pat]}]))
        for crs, cc in COURSE:
            qs.append(query(f"Q-cure-V7S0-G-{cc}-{pc}",
                            f"discontinuation onset: course {crs}, pattern {pat}",
                            [anchor(course=[crs]), {"pattern": [pat]}]))
    for code, title, sub in AVAIL:
        qs.append(query(f"Q-cure-V7S0-A-{code}", f"availability: {title}", [anchor(**sub)]))
        for pat, pc in PATTERNS:
            qs.append(query(f"Q-cure-V7S0-A-{code}-{pc}", f"availability: {title}, pattern {pat}",
                            [anchor(**sub), {"pattern": [pat]}]))
    avail = {code: (title, sub) for code, title, sub in AVAIL}
    for name, sel in STRATA:
        for code in STRATA_AVAIL:
            title, sub = avail[code]
            qs.append(query(f"Q-cure-V7S0-K-{name}-{code}", f"class {name}: {title}",
                            [{"causative.any": dict(sel, onset_context=DISC, **sub)}]))
    return qs


BATCH_B = "2026-09-30-v07-step0b"
CONTEXTS = [("on_initiation_or_increase", "init"), ("during_ongoing_use", "during"),
            ("on_or_after_discontinuation", "disc"), ("not_stated", "ctxns")]
ELIG = [("a3", "A3-eligible: course resolved_within_4_weeks",
         {"course": ["resolved_within_4_weeks"]}),
        ("a2", "A2-eligible: latency within_days or within_4_weeks",
         {"latency": ["within_days", "within_4_weeks"]}),
        ("l4w", "latency within_4_weeks (the bucket A2 actually splits)",
         {"latency": ["within_4_weeks"]})]


def build_b():
    qs = []
    for code, title, sub in ELIG:
        qs.append(query(f"Q-cure-V7S0B-X-{code}-any", f"{title}, any onset context",
                        [{"causative.any": dict(sub)}]))
        for ctx, cc in CONTEXTS:
            if code != "a3" and ctx == "not_stated":
                continue  # latency is not_stated whenever onset_context is (prompt rule)
            qs.append(query(f"Q-cure-V7S0B-X-{code}-{cc}", f"{title}, onset_context {ctx}",
                            [{"causative.any": dict(sub, onset_context=[ctx])}]))
    for q in qs:
        q["hypothesis_under_test"] = ("Descriptive eligibility count for the v0.7 finer "
                                      "buckets across onset contexts (follow-up to step0's "
                                      "A3 row). " + LANE)
    return qs


def render(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def batch_files(batch_id, queries):
    batch = {"schema": "corpus-query-batch/v1", "batch": batch_id,
             "registered_by": "Claude Opus 5.5",
             "operationalized_by": "Claude Opus 5.5 (from pipeline/extract/V0.7-PLAN.md §2; "
                                   "generated by pipeline/extract/make_v07_step0_batch.py)",
             "batch_rule": None}
    files = {"batch.json": render(batch)}
    for q in queries:
        files[q["query_id"] + ".json"] = render(q)
    if len(files) - 1 != len(queries):
        raise SystemExit("duplicate query ids")
    return files


def main(argv):
    rc = 0
    for batch_id, queries in ((BATCH, build()), (BATCH_B, build_b())):
        out = OUT.parent / batch_id
        files = batch_files(batch_id, queries)
        if "--check" in argv:
            stale = [n for n, body in files.items()
                     if not (out / n).exists()
                     or (out / n).read_text(encoding="utf-8").replace("\r\n", "\n") != body]
            extra = sorted(p.name for p in out.glob("*.json") if p.name not in files)
            for n in stale + extra:
                print(f"stale: {batch_id}/{n}")
            rc |= 1 if stale or extra else 0
            continue
        out.mkdir(parents=True, exist_ok=True)
        for name, body in files.items():
            (out / name).write_text(body, encoding="utf-8", newline="\n")
        print(f"wrote {len(files) - 1} queries + batch.json -> {out.relative_to(REPO).as_posix()}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
