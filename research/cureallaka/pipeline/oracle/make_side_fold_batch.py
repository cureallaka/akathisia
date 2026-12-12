#!/usr/bin/env python3
"""Generate the 2026-10-16 side-fold corpus-query batch. Counts only.

    py -B pipeline/oracle/make_side_fold_batch.py          # write the batch
    py -B pipeline/oracle/make_side_fold_batch.py --check  # exit 1 if stale

Writes pipeline/oracle/queries/2026-10-16-side-fold/: batch.json plus one
corpus-query/v1 per row of REGISTRATION.md (same folder), which states the
hypotheses, the primaries and the reporting rules. The four sections fold the
$0 items of the thought-experiments audit (AUDIT-2026-10-16.md section 7.1)
into cureallaka's own rules: named users only, four-class denominators, the
UNDERPOWERED lane below 500.

  A  onset-mode shares by platform (side-folder HB-48): users with a stated
     onset_context per mode, the exclusive init-only / disc-only users the
     head-to-head sign test reads (computed by render.py from these counts),
     the disc share of stated users, and the classifier's pattern split.
  B  reinstatement direction x onset mode (HB-08), user-level, plus the
     pooled (user, key) direction classes.
  C  sleep, inner restlessness, terror and suicidality added to the
     persistence contrast (HB-19 / HB-53), with completeness twins and a
     descriptive reference panel of the other seven symptom buckets.
  D  benzodiazepine-as-rescue in persistent vs resolved users (HB-13), with
     and without the benzodiazepine-withdrawal cohort, twins, reference
     rows and four-class tables.

Cohort definitions for PPW-strict and RES are copied from batch
2026-09-25-persistence-contrast (Q-cure-PVR-*), not re-derived. A user is
counted once per cohort however many entries match. The batch is committed
before it is run (COMMON RULES 9).
"""

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BATCH = "2026-10-16-side-fold"
OUT = REPO / "pipeline" / "oracle" / "queries" / BATCH
REG = f"pipeline/oracle/queries/{BATCH}/REGISTRATION.md"
DESIGN_SHA = "a11f6fb"  # cureallaka HEAD the batch was designed against
LANE = ("Hypothesis-lane; not an effect estimate; not a risk factor; "
        "UNDERPOWERED rows carry no signal language.")

INIT, DURING, DISC = "on_initiation_or_increase", "during_ongoing_use", "on_or_after_discontinuation"
SCOPES = [("all", None), ("fb", "facebook"), ("rd", "reddit")]


def anchor(*ctx):
    return {"causative.any": {"onset_context": list(ctx)}}


def NOT(p):
    return {"not": p}


INIT_ONLY = [anchor(INIT), NOT(anchor(DISC))]
DISC_ONLY = [anchor(DISC), NOT(anchor(INIT))]

# PPW-strict and RES exactly as Q-cure-PVR-01 / its cohort_b.
PPW = [{"causative.any": {"status_current": ["stopped"],
                          "course": ["persisted_over_6_months"]}}]
RES = [{"causative.any": {"status_current": ["stopped"],
                          "course": ["resolved_within_4_weeks", "resolved_1_to_6_months"]}},
       NOT({"causative.any": {"status_current": ["stopped"],
                              "course": ["persisted_over_6_months", "ongoing_at_last_report"]}})]
TWIN = {"completeness_min": 4}
NO_BENZO_COHORT = NOT({"cohort_family": ["benzodiazepine (withdrawal cohort)"]})

REINST = {"type": ["reinstatement"], "causative_linked": True}

C_PRIMARY = [("01", "sleep disruption"), ("02", "inner restlessness/agitation"),
             ("03", "terror/fear/panic"), ("04", "suicidality")]
C_REFERENCE = [("R1", "pacing/motor movement"), ("R2", "cognitive impairment"),
               ("R3", "appetite/GI"), ("R4", "cardiac sensations"),
               ("R5", "muscle tension/pain"), ("R6", "depression/anhedonia"),
               ("R7", "crying/emotional lability")]


def descriptive(min_n=25, statistic=None):
    p = {"test": "none", "min_n": min_n}
    if statistic:
        p["statistic"] = statistic
    return p


def fisher(direction):
    return {"statistic": "prevalence", "comparator": {"type": "cohort_b"},
            "test": "fisher_exact", "alpha": 0.05, "min_n": 25,
            "expected_direction": direction}


def query(qid, title, section, hyp, cohort, measure, prediction, cohort_b=None):
    return {
        "schema": "corpus-query/v1",
        "query_id": qid,
        "title": title,
        "source": {"wing": "cureallaka", "ref": f"{REG}#{section}", "sha": DESIGN_SHA},
        "hypothesis_under_test": hyp,
        "population": {"cohort": cohort},
        "measure": measure,
        "contrast": None if cohort_b is None else {"cohort_b": cohort_b},
        "prediction": prediction,
    }


def section_a():
    out = []
    size = {"kind": "cohort_size"}
    for code, plat in SCOPES:
        P = [] if plat is None else [{"platform": [plat]}]
        where = "both platforms" if plat is None else plat
        pre = f"Q-cure-SF-A-{code}"
        desc = (f"Descriptive cell for the onset-mode head-to-head ({where}); "
                "rows overlap and are never summed. " + LANE)
        cells = [
            ("stated", "users with a stated onset_context (any mode)", [anchor(INIT, DURING, DISC)]),
            ("init", "any initiation/increase-onset anchor", [anchor(INIT)]),
            ("disc", "any discontinuation-onset anchor", [anchor(DISC)]),
            ("during", "any during-ongoing-use onset anchor", [anchor(DURING)]),
            ("both", "initiation-onset and discontinuation-onset anchors (ties)",
             [anchor(INIT), anchor(DISC)]),
            ("initonly", "initiation-onset, no discontinuation-onset anchor", INIT_ONLY),
            ("disconly", "discontinuation-onset, no initiation-onset anchor", DISC_ONLY),
        ]
        for c, title, coh in cells:
            out.append(query(f"{pre}-{c}", f"{where}: {title}", "A", desc, P + coh, size,
                             descriptive()))
        out.append(query(
            f"{pre}-share", f"{where}: share of stated-onset users with a discontinuation-onset anchor",
            "A",
            "Side-folder HB-48 (as audited): discontinuation onset is the majority mode of onset "
            "narrators (57% Facebook / 51% Reddit). User-level reading: more than half of named "
            "users with a stated onset_context carry a discontinuation-onset anchor. Secondary "
            "to the head-to-head. " + LANE,
            P + [anchor(INIT, DURING, DISC)],
            {"kind": "prevalence", "feature": anchor(DISC)},
            {"statistic": "prevalence", "comparator": {"type": "value", "value": 0.5},
             "test": "binomial_exact", "alpha": 0.05, "min_n": 25,
             "expected_direction": "greater"}))
        out.append(query(
            f"{pre}-pattern", f"{where}: classifier REMOVAL_WORSENED share of REMOVAL_WORSENED + ACUTE",
            "A",
            "Descriptive cross-reference to phenotype_classifier/README.md's pattern layer "
            "(dechallenge direction, not onset_context). " + LANE,
            P + [{"pattern": ["REMOVAL_WORSENED_PATTERN", "ACUTE_PATTERN"]}],
            {"kind": "prevalence", "feature": {"pattern": ["REMOVAL_WORSENED_PATTERN"]}},
            descriptive(statistic="prevalence")))
    return out


def section_b():
    feat = {"dechallenge.any": dict(REINST, direction=["improved"])}
    stated = {"dechallenge.any": dict(REINST, direction=["improved", "worsened"])}
    return [
        query("Q-cure-SF-B-01",
              "reinstatement of a causative-linked agent improved: disc-only vs init-only users",
              "B",
              "Side-folder HB-08: reinstatement rescues withdrawal-caused cases and fails "
              "drug-caused cases. User-level reading: among users with a causative-linked "
              "reinstatement whose direction is improved or worsened, the share with an improved "
              "one is greater in discontinuation-onset-only users than in initiation-onset-only "
              "users. A user with both directions counts as improved. " + LANE,
              DISC_ONLY + [stated], {"kind": "prevalence", "feature": feat},
              fisher("greater"), cohort_b=INIT_ONLY + [stated]),
        query("Q-cure-SF-B-02",
              "causative-linked reinstatement direction classes, (user, key) pairs: disc-only vs init-only",
              "B",
              "Descriptive: every direction class (improved, worsened, unchanged, mixed, "
              "not_stated, conflicting) behind Q-cure-SF-B-01. Pooled '*' counts (user, key) "
              "pairs, so the power lane is fixed UNDERPOWERED. " + LANE,
              DISC_ONLY,
              {"kind": "dechallenge_direction", "key": "*", "type": ["reinstatement"],
               "causative_linked": True},
              descriptive(statistic="share_improved"), cohort_b=INIT_ONLY),
    ]


def section_c():
    out = []
    for code, bucket in C_PRIMARY:
        hyp = (f"Side-folder HB-19 / HB-53 (residual arousal and insomnia outlast motor "
               f"recovery): PPW-strict greater than RES in prevalence of symptom bucket "
               f"'{bucket}'. Enrichment in persistence, not residual share. " + LANE)
        m = {"kind": "prevalence", "feature": {"symptom_bucket": bucket}}
        out.append(query(f"Q-cure-SF-C-{code}", f"symptom: {bucket}", "C", hyp, PPW, m,
                         fisher("greater"), cohort_b=RES))
        out.append(query(f"Q-cure-SF-C-{code}s", f"symptom: {bucket} (completeness_min 4 twin)",
                         "C", hyp + " Sensitivity twin: completeness_min 4 in both cohorts.",
                         PPW + [TWIN], m, fisher("greater"), cohort_b=RES + [TWIN]))
    for code, bucket in C_REFERENCE:
        out.append(query(
            f"Q-cure-SF-C-{code}", f"reference: {bucket}", "C",
            "Descriptive volume reference for the C primaries (RESULTS.md persistence-contrast "
            "caution: PPW-strict users write more, which can raise every bucket). " + LANE,
            PPW, {"kind": "prevalence", "feature": {"symptom_bucket": bucket}},
            descriptive(statistic="prevalence"), cohort_b=RES))
    return out


def section_d():
    out = []
    benzo = {"intervention.any": {"family": "benzodiazepine"}}
    hyp = ("Side-folder HB-13 (benzodiazepine rescue masks rather than treats): benzodiazepine-"
           "rescued users are not under-represented among the persistent. Prevalence of any "
           "benzodiazepine-family intervention, PPW-strict not less than RES; only a "
           "significantly lower PPW-strict share contradicts it. ")
    variants = [("01", "", [], "all named users"),
                ("02", "x", [NO_BENZO_COHORT], "benzodiazepine-withdrawal cohort excluded")]
    for code, _, extra, where in variants:
        m = {"kind": "prevalence", "feature": benzo}
        h = hyp + f"Cohorts: {where}. " + LANE
        out.append(query(f"Q-cure-SF-D-{code}", f"benzodiazepine-family intervention ({where})",
                         "D", h, PPW + extra, m, fisher("not_less"), cohort_b=RES + extra))
        out.append(query(f"Q-cure-SF-D-{code}s",
                         f"benzodiazepine-family intervention ({where}; completeness_min 4 twin)",
                         "D", h + " Sensitivity twin: completeness_min 4 in both cohorts.",
                         PPW + extra + [TWIN], m, fisher("not_less"),
                         cohort_b=RES + extra + [TWIN]))
    refs = [("R1", {"intervention.any": {"family": "beta blocker"}}, "beta-blocker-family intervention"),
            ("R2", {"intervention.any": {}}, "any intervention")]
    for code, feat, title in refs:
        for suf, extra, where in (("a", [], "all named users"),
                                  ("x", [NO_BENZO_COHORT], "benzodiazepine-withdrawal cohort excluded")):
            out.append(query(
                f"Q-cure-SF-D-{code}{suf}", f"reference: {title} ({where})", "D",
                "Descriptive volume reference for the D primaries: persistent users try more "
                "rescues, so any intervention family can sit higher in PPW-strict. " + LANE,
                PPW + extra, {"kind": "prevalence", "feature": feat},
                descriptive(statistic="prevalence"), cohort_b=RES + extra))
    for code, extra, where in (("03", [], "all named users"),
                               ("03x", [NO_BENZO_COHORT], "benzodiazepine-withdrawal cohort excluded")):
        out.append(query(
            f"Q-cure-SF-D-{code}", f"benzodiazepine family four-class: PPW-strict vs RES ({where})",
            "D",
            "Descriptive: full four-class outcome of benzodiazepine-family interventions in each "
            "cohort (any causative status at the time). No ranking. " + LANE,
            PPW + extra, {"kind": "four_class", "family": "benzodiazepine"},
            descriptive(statistic="share_positive"), cohort_b=RES + extra))
    return out


def build():
    files = {"batch.json": {
        "schema": "corpus-query-batch/v1",
        "batch": BATCH,
        "registered_by": "Claude Opus 5.5",
        "operationalized_by": ("Claude Opus 5.5 (from the thought-experiments audit "
                               "AUDIT-2026-10-16.md section 7.1; generated by "
                               "pipeline/oracle/make_side_fold_batch.py)"),
        "batch_rule": None,
    }}
    for q in section_a() + section_b() + section_c() + section_d():
        files[q["query_id"] + ".json"] = q
    return {name: json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
            for name, obj in files.items()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    files = build()
    present = {p.name for p in OUT.glob("*.json")} if OUT.exists() else set()
    stale = sorted(n for n, text in files.items()
                   if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != text)
    extra = sorted(present - set(files))
    if args.check:
        for n in stale:
            print("STALE:", n)
        for n in extra:
            print("EXTRA:", n)
        return 1 if stale or extra else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for n in stale:
        (OUT / n).write_text(files[n], encoding="utf-8", newline="\n")
    for n in extra:
        (OUT / n).unlink()
    print(f"{BATCH}: {len(files) - 1} queries ({len(stale)} written, {len(extra)} removed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
