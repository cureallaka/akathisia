#!/usr/bin/env python3
"""Regenerate the oracle's tracked outputs from the (gitignored) result JSON.

    py -B pipeline/oracle/render.py --write   # rewrite every output
    py -B pipeline/oracle/render.py           # check: exit 1 if any is stale

(a) the table between the BEGIN/END oracle-results markers in
    pipeline/oracle/RESULTS.md (every query, then every batch verdict);
(b) exports/oracle-results.jsonl - one corpus-result/v1 per line, sorted by
    query_id, json.dumps(sort_keys=True, ensure_ascii=False);
(c) the persistent-gate block of pipeline/aggregate/GATES.md (batch
    2026-09-25-persistent-gate), only once GATES.md carries its markers.
(d) the persistence-contrast block of RESULTS.md (batch
    2026-09-25-persistence-contrast): pre-registered T4 reporting - primaries,
    completeness twins and labels, verdict counts, Bonferroni line, T01-T17.
(e) the side-fold block of RESULTS.md (batch 2026-10-16-side-fold): the
    reporting rules in that batch's REGISTRATION.md, including the onset-mode
    head-to-head, an exact sign test computed here from two registered counts.
Source: data/processed/oracle/results/<batch>/Q-*.json and _batch.json. Counts only.
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.oracle.stats import binom_tail  # noqa: E402
RESULTS_ROOT = REPO_ROOT / "data" / "processed" / "oracle" / "results"
RESULTS_MD = REPO_ROOT / "pipeline" / "oracle" / "RESULTS.md"
GATES_MD = REPO_ROOT / "pipeline" / "aggregate" / "GATES.md"
EXPORT = REPO_ROOT / "exports" / "oracle-results.jsonl"
BEGIN, END = "<!-- BEGIN oracle results -->", "<!-- END oracle results -->"
PG_BEGIN, PG_END = "<!-- BEGIN persistent gate -->", "<!-- END persistent gate -->"
PG_BATCH = "2026-09-25-persistent-gate"
UNIT_FIELDS = ("users", "pairs", "n_both", "denominator")


def load_results():
    out = []
    for f in sorted(RESULTS_ROOT.glob("*/Q-*.json")):
        out.append((f.parent.name, json.loads(f.read_text(encoding="utf-8"))))
    return sorted(out, key=lambda br: br[1]["query_id"])


def load_batches():
    return [json.loads(f.read_text(encoding="utf-8"))
            for f in sorted(RESULTS_ROOT.glob("*/_batch.json"))]


def _num(v, fmt):
    return "" if v is None else format(v, fmt)


def _units(counts):
    a = (counts or {}).get("a") or {}
    return next((a[f] for f in UNIT_FIELDS if f in a), None)


def _cells(r):
    s = r.get("statistic") or {}
    cu = r.get("cohort_users") or {}
    return [r["verdict"], r["power_lane"], _num(cu.get("a"), ","), _num(cu.get("b"), ","),
            _num(_units(r.get("counts")), ","), s.get("kind", ""), _num(s.get("a"), ".4f"),
            _num(s.get("n_a"), ","), _num(s.get("b"), ".4f"), _num(s.get("n_b"), ","),
            _num(s.get("comparator_value"), ".4f"), _num((r.get("test") or {}).get("p"), ".3g")]


HEAD = ("verdict | power lane | cohort A | cohort B | units A | statistic | A | n A | B | n B "
        "| comparator | p")
ALIGN = "---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:"


def results_table(results, batches):
    lines = ["| batch | query_id | " + HEAD + " |", "|---|---|" + ALIGN + "|"]
    for batch, r in results:
        lines.append("| " + " | ".join([batch, r["query_id"]] + _cells(r)) + " |")
    lines += ["", "| batch | batch verdict |", "|---|---|"]
    for b in batches:
        lines.append(f"| {b['batch']} | {b['batch_verdict'] or '— (no batch rule)'} |")
    return "\n".join(lines)


def gate_table(results, batches):
    rows = [r for batch, r in results if batch == PG_BATCH]
    if not rows:
        return "(no results for batch {} yet)".format(PG_BATCH)
    lines = ["| query_id | " + HEAD + " |", "|---|" + ALIGN + "|"]
    for r in rows:
        lines.append("| " + " | ".join([r["query_id"]] + _cells(r)) + " |")
    verdict = next((b["batch_verdict"] for b in batches if b["batch"] == PG_BATCH), None)
    lines += ["", f"Batch verdict ({PG_BATCH}/_batch.json): **{verdict}**"]
    return "\n".join(lines)


PC_BEGIN, PC_END = "<!-- BEGIN persistence contrast -->", "<!-- END persistence contrast -->"
PC_BATCH = "2026-09-25-persistence-contrast"
PC_PRIMARIES = 12
PC_BONFERRONI = 0.05 / PC_PRIMARIES
QUERIES_ROOT = REPO_ROOT / "pipeline" / "oracle" / "queries"


def _spec(batch, qid):
    p = QUERIES_ROOT / batch / f"{qid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _direction(r):
    s = (r or {}).get("statistic") or {}
    if s.get("a") is None or s.get("b") is None:
        return None
    return (s["a"] > s["b"]) - (s["a"] < s["b"])


def contrast_block(results):
    """Pre-registered reporting for T4: primaries, twins, labels, summary, T table."""
    by = {r["query_id"]: r for batch, r in results if batch == PC_BATCH}
    if not by:
        return "(no results for batch {} yet)".format(PC_BATCH)
    lines = ["| test | feature | PPW-strict | n | RES | n | p | verdict | p < 0.05/12 "
             "| twin PPW-strict | n | twin RES | n | twin verdict | label |",
             "|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---|---|"]
    verdicts, bonf, sensitive = {}, 0, 0
    for i in range(1, PC_PRIMARIES + 1):
        qid = f"Q-cure-PVR-{i:02d}"
        r, t = by.get(qid), by.get(qid + "s")
        if r is None:
            lines.append(f"| {qid} | (missing) |" + " |" * 13)
            continue
        s, ts = r.get("statistic") or {}, (t or {}).get("statistic") or {}
        p = (r.get("test") or {}).get("p")
        passes = p is not None and p < PC_BONFERRONI
        d, td = _direction(r), _direction(t)
        label = "completeness-sensitive" if d is None or td is None or d != td else "same direction"
        verdicts[r["verdict"]] = verdicts.get(r["verdict"], 0) + 1
        bonf += passes
        sensitive += label == "completeness-sensitive"
        lines.append("| " + " | ".join([
            qid, _spec(PC_BATCH, qid).get("title", ""), _num(s.get("a"), ".4f"),
            _num(s.get("n_a"), ","), _num(s.get("b"), ".4f"), _num(s.get("n_b"), ","),
            _num(p, ".3g"), r["verdict"], "yes" if passes else "no",
            _num(ts.get("a"), ".4f"), _num(ts.get("n_a"), ","), _num(ts.get("b"), ".4f"),
            _num(ts.get("n_b"), ","), (t or {}).get("verdict", "(missing)"), label]) + " |")
    summary = " · ".join(f"{v} {verdicts[v]}" for v in sorted(verdicts))
    c1 = (by.get("Q-cure-PVR-C1") or {}).get("cohort_users") or {}
    c2 = (by.get("Q-cure-PVR-C2") or {}).get("cohort_users") or {}
    lines += ["", f"Primary tests: {sum(verdicts.values())} ({summary}). "
                  f"Secondary line, Bonferroni 0.05/12 = {PC_BONFERRONI:.4f}: {bonf} below it. "
                  f"Completeness-sensitive: {sensitive}.",
              "", f"Under completeness_min 4: PPW-strict {_num(c1.get('a'), ',')} named users "
                  f"(Q-cure-PVR-C1), RES {_num(c2.get('a'), ',')} (Q-cure-PVR-C2).",
              "", "Interventions tried after the causing drug was stopped, inside PPW-any "
                  "(descriptive; full denominators; no ranking; rows by key name):", "",
              "| query | key | verdict | power lane | users | positive | negative | neutral "
              "| indeterminate | conflicting | anon users |",
              "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for i in range(1, 18):
        qid = f"Q-cure-PVR-T{i:02d}"
        r = by.get(qid)
        key = _spec(PC_BATCH, qid).get("measure", {}).get("key", "")
        a = ((r or {}).get("counts") or {}).get("a") or {}
        lines.append("| " + " | ".join(
            [qid, key, (r or {}).get("verdict", "(missing)"), (r or {}).get("power_lane", "")]
            + [_num(a.get(f), ",") for f in ("users", "positive", "negative", "neutral",
                                             "indeterminate", "conflicting", "anon_users")]) + " |")
    return "\n".join(lines)


SF_BEGIN, SF_END = "<!-- BEGIN side fold -->", "<!-- END side fold -->"
SF_BATCH = "2026-10-16-side-fold"
SF_PRIMARIES = 9  # A-fb, A-rd head-to-heads; B-01; C-01..04; D-01, D-02
SF_BONFERRONI = 0.05 / SF_PRIMARIES
SF_SCOPES = (("all", "both platforms"), ("fb", "facebook"), ("rd", "reddit"))
SF_MIN_N = 25
POWER_BAR = 500  # constraint 7, as pipeline.aggregate.aggregate.POWER_BAR


def head_to_head(disc_only, init_only, alpha=0.05):
    """Exact two-sided sign test of disc-only against init-only users (ties dropped).

    Expected direction (HB-48): disc-only > init-only. Same verdict rule as the
    engine's two-sided tests; lane by the discordant user count. binom_tail is
    used rather than within_user.sign_test, whose float sum overflows past
    roughly a thousand pairs.
    """
    n = disc_only + init_only
    out = {"n": n, "share": disc_only / n if n else None, "p": None,
           "lane": "POWERED_BOUNDED" if n >= POWER_BAR else "UNDERPOWERED"}
    if n < SF_MIN_N:
        out["verdict"] = "INSUFFICIENT"
        return out
    p = min(1.0, 2 * min(binom_tail(disc_only, n, 0.5, "greater"),
                         binom_tail(disc_only, n, 0.5, "less")))
    out["p"] = p
    sign = (disc_only > init_only) - (disc_only < init_only)
    out["verdict"] = ("SUPPORTED" if p < alpha and sign > 0 else
                      "CONTRADICTED" if p < alpha and sign < 0 else "INCONCLUSIVE")
    return out


def _users(r):
    return ((r or {}).get("cohort_users") or {}).get("a")


def _contrast_rows(by, pairs, bonf_line):
    """Primary + twin rows in the persistence-contrast layout."""
    lines = ["| test | feature | PPW-strict | n | RES | n | p | verdict | lane "
             f"| p < 0.05/{SF_PRIMARIES} | twin PPW-strict | n | twin RES | n | twin verdict | label |",
             "|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---|---|"]
    for qid in pairs:
        r, t = by.get(qid), by.get(qid + "s")
        if r is None:
            lines.append(f"| {qid} | (missing) |" + " |" * 14)
            continue
        s, ts = r.get("statistic") or {}, (t or {}).get("statistic") or {}
        p = (r.get("test") or {}).get("p")
        d, td = _direction(r), _direction(t)
        label = "completeness-sensitive" if d is None or td is None or d != td else "same direction"
        bonf_line.append(p is not None and p < SF_BONFERRONI)
        lines.append("| " + " | ".join([
            qid, _spec(SF_BATCH, qid).get("title", ""), _num(s.get("a"), ".4f"),
            _num(s.get("n_a"), ","), _num(s.get("b"), ".4f"), _num(s.get("n_b"), ","),
            _num(p, ".3g"), r["verdict"], r["power_lane"],
            "yes" if bonf_line[-1] else "no",
            _num(ts.get("a"), ".4f"), _num(ts.get("n_a"), ","), _num(ts.get("b"), ".4f"),
            _num(ts.get("n_b"), ","), (t or {}).get("verdict", "(missing)"), label]) + " |")
    return lines


def _reference_rows(by, qids):
    lines = ["| query | feature | PPW-strict | n | RES | n | higher in |",
             "|---|---|---:|---:|---:|---:|---|"]
    higher = 0
    for qid in qids:
        r = by.get(qid)
        s = (r or {}).get("statistic") or {}
        d = _direction(r)
        higher += d == 1
        lines.append("| " + " | ".join([
            qid, _spec(SF_BATCH, qid).get("title", ""), _num(s.get("a"), ".4f"),
            _num(s.get("n_a"), ","), _num(s.get("b"), ".4f"), _num(s.get("n_b"), ","),
            {1: "PPW-strict", -1: "RES", 0: "equal"}.get(d, "")]) + " |")
    return lines, higher


def side_fold_block(results):
    """Pre-registered reporting for batch 2026-10-16-side-fold (its REGISTRATION.md)."""
    by = {r["query_id"]: r for batch, r in results if batch == SF_BATCH}
    if not by:
        return "(no results for batch {} yet)".format(SF_BATCH)
    verdicts, bonf = {}, []

    def tally(v):
        verdicts[v] = verdicts.get(v, 0) + 1

    # --- A: onset modes ---
    cells = ("stated", "init", "disc", "during", "both", "initonly", "disconly")
    lines = ["**A. Onset modes by platform (HB-48).** Named users per cell; cells overlap and are "
             "never summed. Head-to-head: exact two-sided sign test, discontinuation-only against "
             "initiation-only users (users with both are ties); primaries are the two platforms.", "",
             "| scope | stated onset | initiation (any) | discontinuation (any) | during use (any) "
             "| both (ties) | initiation only | discontinuation only | anon stated |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for code, name in SF_SCOPES:
        rs = [by.get(f"Q-cure-SF-A-{code}-{c}") for c in cells]
        anon = (((rs[0] or {}).get("counts") or {}).get("anon") or {}).get("users")
        lines.append("| " + " | ".join([name] + [_num(_users(r), ",") for r in rs]
                                       + [_num(anon, ",")]) + " |")
    lines += ["", "| scope | disc-only share of exclusive users | n | p (sign test) | verdict | lane "
                  "| disc (any) share of stated | n | p (binomial > 0.5) | verdict "
                  "| REMOVAL_WORSENED share of RW + ACUTE patterns | n |",
              "|---|---:|---:|---:|---|---|---:|---:|---:|---|---:|---:|"]
    for code, name in SF_SCOPES:
        d_only = _users(by.get(f"Q-cure-SF-A-{code}-disconly"))
        i_only = _users(by.get(f"Q-cure-SF-A-{code}-initonly"))
        h = head_to_head(d_only or 0, i_only or 0)
        if code != "all":
            tally(h["verdict"])
            bonf.append(h["p"] is not None and h["p"] < SF_BONFERRONI)
        sh, pt = by.get(f"Q-cure-SF-A-{code}-share"), by.get(f"Q-cure-SF-A-{code}-pattern")
        ss, ps = (sh or {}).get("statistic") or {}, (pt or {}).get("statistic") or {}
        lines.append("| " + " | ".join([
            name + ("" if code != "all" else " (secondary)"), _num(h["share"], ".4f"),
            _num(h["n"], ","), _num(h["p"], ".3g"), h["verdict"], h["lane"],
            _num(ss.get("a"), ".4f"), _num(ss.get("n_a"), ","),
            _num(((sh or {}).get("test") or {}).get("p"), ".3g"), (sh or {}).get("verdict", ""),
            _num(ps.get("a"), ".4f"), _num(ps.get("n_a"), ",")]) + " |")

    # --- B: reinstatement x onset mode ---
    b1, b2 = by.get("Q-cure-SF-B-01"), by.get("Q-cure-SF-B-02")
    s1 = (b1 or {}).get("statistic") or {}
    p1 = ((b1 or {}).get("test") or {}).get("p")
    b_bonf = p1 is not None and p1 < SF_BONFERRONI
    if b1:
        tally(b1["verdict"])
        bonf.append(b_bonf)
    lines += ["", "**B. Reinstatement direction × onset mode (HB-08).** Users with a "
                  "causative-linked reinstatement stated as improved or worsened; share with an "
                  "improved one.", "",
              "| test | disc-only share improved | n | init-only share improved | n | p | verdict "
              f"| lane | p < 0.05/{SF_PRIMARIES} |",
              "|---|---:|---:|---:|---:|---:|---|---|---|",
              "| " + " | ".join(["Q-cure-SF-B-01", _num(s1.get("a"), ".4f"), _num(s1.get("n_a"), ","),
                                _num(s1.get("b"), ".4f"), _num(s1.get("n_b"), ","), _num(p1, ".3g"),
                                (b1 or {}).get("verdict", "(missing)"), (b1 or {}).get("power_lane", ""),
                                "yes" if b_bonf else "no"]) + " |",
              "", "All direction classes, (user, key) pairs (Q-cure-SF-B-02; pooled, so UNDERPOWERED):", "",
              "| cohort | pairs | improved | worsened | unchanged | mixed | not_stated | conflicting "
              "| anon pairs |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    cnt = (b2 or {}).get("counts") or {}
    for side, name in (("a", "discontinuation only"), ("b", "initiation only")):
        c = cnt.get(side) or {}
        lines.append("| " + " | ".join([name] + [_num(c.get(f), ",") for f in (
            "pairs", "improved", "worsened", "unchanged", "mixed", "not_stated", "conflicting")]
            + [_num(c.get("anon_users") if side == "a" else None, ",")]) + " |")

    # --- C: persistence contrast additions ---
    lines += ["", "**C. Four symptom buckets added to the persistence contrast (HB-19, HB-53).** "
                  "PPW-strict and RES as in Q-cure-PVR-01.", ""]
    lines += _contrast_rows(by, [f"Q-cure-SF-C-{i:02d}" for i in range(1, 5)], bonf)
    for i in range(1, 5):
        r = by.get(f"Q-cure-SF-C-{i:02d}")
        if r:
            tally(r["verdict"])
    ref, higher_c = _reference_rows(by, [f"Q-cure-SF-C-R{i}" for i in range(1, 8)])
    lines += ["", "Volume reference (descriptive; the seven buckets in no registered contrast):", ""]
    lines += ref
    lines += ["", f"Reference buckets higher in PPW-strict: {higher_c} of 7."]

    # --- D: benzodiazepine as rescue ---
    lines += ["", "**D. Benzodiazepine-family intervention, persistent vs resolved (HB-13).** "
                  "Expected direction `not_less`: CONTRADICTED only if PPW-strict is significantly lower.", ""]
    lines += _contrast_rows(by, ["Q-cure-SF-D-01", "Q-cure-SF-D-02"], bonf)
    for q in ("Q-cure-SF-D-01", "Q-cure-SF-D-02"):
        if by.get(q):
            tally(by[q]["verdict"])
    ref, higher_d = _reference_rows(by, ["Q-cure-SF-D-R1a", "Q-cure-SF-D-R1x",
                                         "Q-cure-SF-D-R2a", "Q-cure-SF-D-R2x"])
    lines += ["", "Volume reference (descriptive):", ""] + ref
    lines += ["", "Benzodiazepine-family four-class outcome by cohort (descriptive; no ranking):", "",
              "| query | cohort | users | positive | negative | neutral | indeterminate | conflicting "
              "| anon users |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for qid in ("Q-cure-SF-D-03", "Q-cure-SF-D-03x"):
        cnt = (by.get(qid) or {}).get("counts") or {}
        excl = " (benzodiazepine-withdrawal cohort excluded)" if qid.endswith("x") else ""
        for side, name in (("a", "PPW-strict"), ("b", "RES")):
            c = cnt.get(side) or {}
            lines.append("| " + " | ".join([qid, name + excl] + [_num(c.get(f), ",") for f in (
                "users", "positive", "negative", "neutral", "indeterminate", "conflicting")]
                + [_num(c.get("anon_users"), ",")]) + " |")

    summary = " · ".join(f"{v} {verdicts[v]}" for v in sorted(verdicts))
    lines += ["", f"Primary tests: {sum(verdicts.values())} of {SF_PRIMARIES} ({summary}). "
                  f"Secondary line, Bonferroni 0.05/{SF_PRIMARIES} = {SF_BONFERRONI:.4f}: "
                  f"{sum(bonf)} below it."]
    return "\n".join(lines)


def splice(current, begin, end, body, path):
    if begin not in current or end not in current:
        raise SystemExit(f"{path} lacks the {begin} / {end} markers")
    head, rest = current.split(begin, 1)
    _, tail = rest.split(end, 1)
    return head + begin + "\n" + body + "\n" + end + tail


def render_jsonl(results):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n"
                   for _, r in results)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    results, batches = load_results(), load_batches()
    outputs = []  # (path, current text or None, new text)
    md = RESULTS_MD.read_text(encoding="utf-8")
    new_md = splice(md, BEGIN, END, results_table(results, batches), RESULTS_MD)
    if PC_BEGIN in new_md:
        new_md = splice(new_md, PC_BEGIN, PC_END, contrast_block(results), RESULTS_MD)
    if SF_BEGIN in new_md:
        new_md = splice(new_md, SF_BEGIN, SF_END, side_fold_block(results), RESULTS_MD)
    outputs.append((RESULTS_MD, md, new_md))
    outputs.append((EXPORT, EXPORT.read_text(encoding="utf-8") if EXPORT.exists() else None,
                    render_jsonl(results)))
    gates = GATES_MD.read_text(encoding="utf-8")
    if PG_BEGIN in gates:
        outputs.append((GATES_MD, gates, splice(gates, PG_BEGIN, PG_END,
                                                gate_table(results, batches), GATES_MD)))
    if args.write:
        for path, now, new in outputs:
            if now != new:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(new.encode("utf-8"))
        print(f"wrote {len(results)} results / {len(batches)} batches to "
              f"{len(outputs)} outputs")
        return 0
    stale = [p for p, now, new in outputs if now != new]
    for p in stale:
        print(f"STALE: {p.relative_to(REPO_ROOT)} (run render.py --write)")
    if stale:
        return 1
    print(f"oracle outputs match {len(results)} result files ({len(outputs)} outputs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
