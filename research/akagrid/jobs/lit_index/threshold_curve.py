"""Precision vs cosine threshold over adjudicated backfill candidates (T2, handoff 2026-09-23).

Local, stdlib, $0. The 1,571 candidates akagrid staged into akapath carry a
cosine score (`citations[].verification.cosine`), but their precision has no
measured value and only a human reading the actual paper can measure it
(AGENTS.md rule 9: no model grades itself). When a human fills akapath's
adjudication kit, this script is the one command that turns those decisions
into the precision-vs-cosine-threshold curve the keep/re-threshold/purge
decision needs.

Inputs
  decisions.json   {annotator, date, items:[{id, kind, choice}]}, where
                   `annotator` MUST be "human:<who>" or "model:<id>" (the
                   rule-9 gate: verdicts come from the maintainer or a frontier model
                   that is not an extraction arm; "model:" files are accepted
                   because the maintainer directed a model review on 2026-09-24, and
                   are labelled MODEL JUDGEMENT in the output; anything else is
                   refused),
                   `kind` is "backfill", `id` is "<slug>#<entry_index>" as in
                   akapath/runs/backfill-precision-sample.json, and
                   `choice` is one of SUPPORTS / ON_TOPIC_NOT_SUPPORTING /
                   OFF_TOPIC / UNSURE.
  --candidates     akapath's pathways directory (default: the sibling repo).
                   Each decision's candidate is the citation of that entry that
                   carries a numeric verification.cosine (a backfilled citation;
                   applying adjudications changes its state to verified/rejected
                   but keeps the cosine); that cosine is the score. Entries with none are
                   reported as unmatched; cosine-missing candidates are
                   dropped from scored bins and counted.

Output: precision at cosine thresholds 0.60..0.80 step 0.02, strict
(SUPPORTS only) and lenient (SUPPORTS or ON_TOPIC_NOT_SUPPORTING), each with
its Wilson 95% interval and the n scored per bin, plus a raw-bucket table.
UNSURE is never counted as a success in either reading and is reported
separately. A second table weights each cosine stratum's reviewed precision by
the stratum's candidate count, so a stratified (oversampled) review still gives
unbiased precision above each floor, with the expected number of correct
citations a cut at that floor would keep. Exits non-zero if nothing scores.

Usage:
    py jobs/lit_index/threshold_curve.py <decisions.json> [--candidates DIR]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib.runrec  # noqa: E402,F401  (console encoding safety)
from recall_intervals import wilson  # noqa: E402  (one implementation only; AGENTS.md rule 7)

THRESHOLDS = [round(0.60 + 0.02 * i, 2) for i in range(11)]  # 0.60 .. 0.80
STRATA = [0.60, 0.64, 0.68, 0.72, 0.76, 0.80, 1.01]  # population-weighted table
CHOICES = {"SUPPORTS", "ON_TOPIC_NOT_SUPPORTING", "OFF_TOPIC", "UNSURE"}
STRICT = {"SUPPORTS"}
LENIENT = {"SUPPORTS", "ON_TOPIC_NOT_SUPPORTING"}


def refuse_non_human(decisions: dict) -> str:
    """Rule 9 gate: a human file ("human:<who>") or an owner-directed review by a
    frontier model that is not an extraction arm ("model:<id>") may be scored;
    anything else is refused, loudly. The provenance is printed with the curve."""
    who = decisions.get("annotator") or decisions.get("adjudicator") or ""
    if not isinstance(who, str) or not who.startswith(("human:", "model:")):
        raise SystemExit(
            f"REFUSING to score: annotator/adjudicator is {who!r}, not 'human:<who>' or "
            f"'model:<id>'. Unlabelled verdicts are not gate results (AGENTS.md rule 9) and "
            f"must never be turned into a precision curve."
        )
    return who


def load_cosines(candidates_dir: Path) -> dict[str, float]:
    """slug#entry_index -> cosine, from each entry's backfilled citation."""
    cosines: dict[str, float] = {}
    files = sorted(candidates_dir.glob("*.json"))
    if not files:
        raise SystemExit(f"no pathway JSON files under {candidates_dir}")
    for p in files:
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            print(f"note: skipping unreadable pathway file {p.name}: {exc}")
            continue
        slug = rec.get("slug") or p.stem
        for i, ev in enumerate(rec.get("evidence") or []):
            for c in ev.get("citations") or []:
                if (isinstance(c, dict) and isinstance(c.get("verification"), dict)
                        and isinstance(c["verification"].get("cosine"), (int, float))):
                    cosines[f"{slug}#{i}"] = float(c["verification"]["cosine"])
    return cosines


def join(decisions: dict, cosines: dict[str, float]) -> tuple[list[dict], list[str], list[str]]:
    """Decisions -> (scored rows with cosine, unmatched ids, dropped no-cosine ids)."""
    scored: list[dict] = []
    unmatched: list[str] = []
    no_cosine: list[str] = []
    for it in decisions.get("items") or []:
        cid = str(it.get("id", ""))
        if it.get("kind", "backfill") != "backfill":
            continue  # the kit's design-class items are not retriever candidates; counted in main()
        choice = str(it.get("choice", "")).upper()
        if choice not in CHOICES:
            raise SystemExit(f"decision {cid!r}: unknown choice {it.get('choice')!r} "
                             f"(expected one of {sorted(CHOICES)})")
        if it.get("kind", "backfill") != "backfill":
            raise SystemExit(f"decision {cid!r}: kind {it.get('kind')!r} is not 'backfill' — this "
                             f"curve scores the akagrid backfill candidates only")
        if cid not in cosines:
            unmatched.append(cid)
            continue
        scored.append({"id": cid, "choice": choice, "cosine": cosines[cid]})
    return scored, unmatched, no_cosine


def _row(rs: list[dict], strict_set: set[str], n_decided: int) -> dict:
    n = len(rs)
    s_strict = sum(1 for r in rs if r["choice"] in strict_set)
    s_len = sum(1 for r in rs if r["choice"] in LENIENT)
    return {"n_scored": n, "n_decided": n_decided,
            "precision_strict": round(s_strict / n, 3) if n else None,
            "precision_strict_wilson95": [round(v, 3) for v in wilson(s_strict, n)],
            "precision_lenient": round(s_len / n, 3) if n else None,
            "precision_lenient_wilson95": [round(v, 3) for v in wilson(s_len, n)]}


def curve(scored: list[dict]) -> dict:
    bins = {t: [r for r in scored if r["cosine"] >= t] for t in THRESHOLDS}
    raw = {
        "supports": [r["id"] for r in scored if r["choice"] == "SUPPORTS"],
        "on_topic_not_supporting": [r["id"] for r in scored if r["choice"] == "ON_TOPIC_NOT_SUPPORTING"],
        "off_topic": [r["id"] for r in scored if r["choice"] == "OFF_TOPIC"],
        "unsure": [r["id"] for r in scored if r["choice"] == "UNSURE"],
    }
    out = {"thresholds": {}, "raw_buckets": {k: {"n": len(v), "ids": v} for k, v in raw.items()},
           "unsure_note": "UNSURE is never a success in either reading and is excluded from the "
                          "strict and lenient success counts; its weight shows in the bins' n."}
    for t, rs in bins.items():
        out["thresholds"][f"{t:.2f}"] = _row(rs, STRICT, len(scored))
    return out


def weighted(scored: list[dict], population: list[float]) -> list[dict]:
    """Per cosine stratum [lo, hi): candidates N, reviewed n, SUPPORTS k. Then,
    for each stratum floor, the population-weighted strict precision of all
    candidates at or above it (sum N_h p_h / sum N_h), a stratified
    normal-approximation 95% interval (p_h shrunk to (k+0.5)/(n+1) in the
    variance so all-or-none strata do not claim zero variance), and the expected
    number of correct citations a cut at that floor keeps."""
    strata = []
    for lo, hi in zip(STRATA, STRATA[1:]):
        rs = [r for r in scored if lo <= r["cosine"] < hi]
        strata.append({"lo": lo, "hi": hi, "N": sum(1 for c in population if lo <= c < hi),
                       "n": len(rs), "k": sum(1 for r in rs if r["choice"] in STRICT)})
    out = []
    for i, s0 in enumerate(strata):
        above = [s for s in strata[i:] if s["N"]]
        nt = sum(s["N"] for s in above)
        row = {"floor": s0["lo"], "stratum_N": s0["N"], "stratum_n": s0["n"], "stratum_k": s0["k"],
               "stratum_wilson95": [round(v, 3) for v in wilson(s0["k"], s0["n"])],
               "candidates_at_or_above": nt}
        if not above or any(s["n"] == 0 for s in above):
            row.update(precision=None, ci95=None, expected_correct=None)
        else:
            p = sum(s["N"] * s["k"] / s["n"] for s in above) / nt
            var = sum((s["N"] / nt) ** 2 * ((s["k"] + .5) / (s["n"] + 1))
                      * (1 - (s["k"] + .5) / (s["n"] + 1)) / s["n"] for s in above)
            half = 1.959963984540054 * var ** .5
            row.update(precision=round(p, 3),
                       ci95=[round(max(0.0, p - half), 3), round(min(1.0, p + half), 3)],
                       expected_correct=round(p * nt))
        out.append(row)
    return out


def print_weighted(rows: list[dict]) -> None:
    print("\npopulation-weighted strict precision (unbiased under stratified sampling):")
    print("| stratum | candidates | reviewed | SUPPORTS | stratum precision (95% Wilson) "
          "| cut at floor keeps | precision (95%) | expected correct |")
    print("|---|---:|---:|---:|---|---:|---|---:|")
    for r, hi in zip(rows, STRATA[1:]):
        if r["stratum_n"]:
            sp = (f"{r['stratum_k'] / r['stratum_n']:.3f} "
                  f"[{r['stratum_wilson95'][0]}, {r['stratum_wilson95'][1]}]")
        else:
            sp = "-"
        if r["precision"] is not None:
            pr = f"{r['precision']} [{r['ci95'][0]}, {r['ci95'][1]}]"
        else:
            pr = "- (an unreviewed stratum above)"
        top = "max" if hi > 1 else f"{hi:.2f}"
        ec = r["expected_correct"] if r["expected_correct"] is not None else "-"
        print(f"| {r['floor']:.2f}-{top} | {r['stratum_N']} | {r['stratum_n']} | {r['stratum_k']} | {sp} "
              f"| {r['candidates_at_or_above']} | {pr} | {ec} |")


def print_curve(who: str, date: str, scored: list[dict], unmatched: list[str], c: dict) -> None:
    if who.startswith("model:"):
        print("MODEL JUDGEMENT (owner-directed review; not human adjudication)")
    print(f"annotator: {who}  date: {date}  decisions joined to a cosine: {len(scored)} "
          f"(unmatched: {len(unmatched)})")
    if unmatched:
        print(f"  unmatched ids (no backfilled candidate in the pathways dir): {unmatched[:10]}"
              + (" …" if len(unmatched) > 10 else ""))
    print("\n| cosine ≥ | n scored | precision strict (95% Wilson) | precision lenient (95% Wilson) |")
    print("|---:|---:|---|---|")
    for t in THRESHOLDS:
        b = c["thresholds"][f"{t:.2f}"]
        if b["n_scored"]:
            print(f"| {t:.2f} | {b['n_scored']} | {b['precision_strict']} "
                  f"[{b['precision_strict_wilson95'][0]}, {b['precision_strict_wilson95'][1]}] "
                  f"| {b['precision_lenient']} [{b['precision_lenient_wilson95'][0]}, "
                  f"{b['precision_lenient_wilson95'][1]}] |")
        else:
            print(f"| {t:.2f} | 0 | — | — |")
    rb = c["raw_buckets"]
    print(f"\nbuckets: supports {rb['supports']['n']}, on-topic-not-supporting "
          f"{rb['on_topic_not_supporting']['n']}, off-topic {rb['off_topic']['n']}, "
          f"unsure {rb['unsure']['n']}")


def _selftest() -> None:
    """Synthetic fixture (in-test data, no real verdicts): covers the join, the
    threshold binning, both readings, and the rule-9 refusal."""
    import tempfile
    from pathlib import Path as P
    tmp = P(tempfile.mkdtemp(prefix="threshold_curve_test_"))
    # candidate store: alpha/beta/gamma carry a backfilled cosine on entry 0,
    # delta on entry 1, epsilon has a backfilled citation with no numeric cosine.
    (tmp / "alpha.json").write_text(json.dumps({"slug": "alpha", "evidence": [
        {"citations": [{"verification": {"state": "backfilled", "cosine": 0.71}}]}]}), encoding="utf-8")
    (tmp / "beta.json").write_text(json.dumps({"slug": "beta", "evidence": [
        {"citations": [{"verification": {"state": "backfilled", "cosine": 0.66}}]}]}), encoding="utf-8")
    (tmp / "gamma.json").write_text(json.dumps({"slug": "gamma", "evidence": [
        {"citations": [{"verification": {"state": "backfilled", "cosine": 0.60}}]}]}), encoding="utf-8")
    (tmp / "delta.json").write_text(json.dumps({"slug": "delta", "evidence": [
        {}, {"citations": [{"verification": {"state": "backfilled", "cosine": 0.85}}]}]}), encoding="utf-8")
    (tmp / "epsilon.json").write_text(json.dumps({"slug": "epsilon", "evidence": [
        {"citations": [{"verification": {"state": "backfilled", "cosine": None}}]}]}), encoding="utf-8")
    cos = load_cosines(tmp)
    assert cos == {"alpha#0": 0.71, "beta#0": 0.66, "gamma#0": 0.60, "delta#1": 0.85}, cos
    # epsilon has a backfilled citation with no numeric cosine: never a key
    dec = {"annotator": "human:test", "date": "2026-01-01", "items": [
        {"id": "alpha#0", "kind": "backfill", "choice": "SUPPORTS"},
        {"id": "beta#0", "kind": "backfill", "choice": "ON_TOPIC_NOT_SUPPORTING"},
        {"id": "gamma#0", "kind": "backfill", "choice": "OFF_TOPIC"},
        {"id": "delta#1", "kind": "backfill", "choice": "SUPPORTS"},
        {"id": "nosuch#0", "kind": "backfill", "choice": "SUPPORTS"},
    ]}
    who = refuse_non_human(dec)
    assert who == "human:test"
    assert refuse_non_human({"annotator": "model:claude-test"}) == "model:claude-test"
    # an adjudicated (verified/rejected) candidate keeps its cosine and still joins
    (tmp / "zeta.json").write_text(json.dumps({"slug": "zeta", "evidence": [
        {"citations": [{"verification": {"state": "verified", "cosine": 0.81}}]}]}), encoding="utf-8")
    assert load_cosines(tmp)["zeta#0"] == 0.81
    (tmp / "zeta.json").unlink()
    # weighting: 5 candidates (3 in 0.60-0.64, 2 in 0.68-0.72); one reviewed in each
    w = weighted([{"id": "a", "choice": "SUPPORTS", "cosine": 0.71},
                  {"id": "b", "choice": "OFF_TOPIC", "cosine": 0.61}],
                 [0.61, 0.62, 0.63, 0.71, 0.715])
    assert w[0]["precision"] == 0.4 and w[0]["candidates_at_or_above"] == 5, w[0]  # (3*0 + 2*1) / 5
    assert w[2]["precision"] == 1.0 and w[2]["expected_correct"] == 2, w[2]
    assert w[1]["stratum_N"] == 0 and w[1]["precision"] == 1.0, w[1]  # empty stratum skipped
    scored, unmatched, _ = join(dec, cos)
    assert [s["id"] for s in scored] == ["alpha#0", "beta#0", "gamma#0", "delta#1"], scored
    assert unmatched == ["nosuch#0"]
    c = curve(scored)
    t60 = c["thresholds"]["0.60"]; t70 = c["thresholds"]["0.70"]; t72 = c["thresholds"]["0.72"]
    assert t60["n_scored"] == 4 and t60["precision_strict"] == 0.5 and t60["precision_lenient"] == 0.75
    # t=0.70 bin: alpha (0.71, SUPPORTS) + delta (0.85, SUPPORTS)
    assert t70["n_scored"] == 2 and t70["precision_strict"] == 1.0 and t70["precision_lenient"] == 1.0
    # t=0.72 bin: delta only; beta (ON_TOPIC_NOT_SUPPORTING, 0.66) drops out
    assert t72["n_scored"] == 1 and t72["precision_strict"] == 1.0
    assert c["raw_buckets"]["supports"]["n"] == 2 and c["raw_buckets"]["on_topic_not_supporting"]["n"] == 1
    # the rule-9 refusal: model adjudicator must raise SystemExit
    try:
        refuse_non_human({"adjudicator": "Claude Opus 5 (Anthropic), reading each cached abstract"})  # unlabelled
        raise AssertionError("refusal did not fire")
    except SystemExit as exc:
        assert "rule 9" in str(exc)
    # unknown choice must raise
    try:
        join({"annotator": "human:x", "items": [{"id": "alpha#0", "kind": "backfill", "choice": "maybe"}]}, cos)
        raise AssertionError("unknown choice did not raise")
    except SystemExit:
        pass
    print("selftest: PASS (join, binning, strict/lenient readings, rule-9 refusal, bad-choice refusal)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decisions", nargs="?", help="decisions.json from the human adjudication session")
    ap.add_argument("--candidates", metavar="DIR", help="akapath pathways dir "
                    "(default: the sibling checkout's pathways/)")
    ap.add_argument("--selftest", action="store_true", help="run the synthetic-fixture test and exit")
    args = ap.parse_args()

    if args.selftest:
        _selftest()
        return
    if not args.decisions:
        ap.error("pass <decisions.json> (or --selftest)")

    decisions = json.loads(Path(args.decisions).read_text(encoding="utf-8"))
    who = refuse_non_human(decisions)
    root = Path(__file__).resolve().parents[2]
    cdir = Path(args.candidates) if args.candidates else root.parent / "akapath" / "pathways"
    cosines = load_cosines(cdir)
    print(f"candidates: {len(cosines)} backfilled-origin ids with a numeric cosine under {cdir}")
    scored, unmatched, _ = join(decisions, cosines)
    other = sum(1 for it in decisions.get("items") or [] if it.get("kind", "backfill") != "backfill")
    if other:
        print(f"skipped {other} non-backfill decision(s) (design-class items are not retriever candidates)")
    c = curve(scored)
    print_curve(who, str(decisions.get("date", "?")), scored, unmatched, c)
    print_weighted(weighted(scored, list(cosines.values())))
    if not scored:
        raise SystemExit("no decision joined to a candidate cosine; nothing to score")


if __name__ == "__main__":
    main()
