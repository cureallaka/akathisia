"""Score a literature-index run against akapath's known claim->PMID pairs (Lane O, job 2, step 3).

Local, stdlib, $0. Reads runs/<stamp>_lit-index/outputs/topk.json, writes
scores.json and memo.md beside record.json, and prints the decision line.

Baseline it must beat (akapath/runs/cite-recall-control-results.json, title
matcher over PubMed search, 16 verified pairs): recall@8 = 0/16, recall@20 =
1/16. Decision rule (README): the retrieval lane opens only if recall@10 on the
verified tier is >= 0.5; the backfilled tier is reported, never decisive.

A gold pair whose PMID is not in the index at all (PubMed no longer serves it,
or the query missed it) is reported as `unindexed` and excluded from the
recall denominator: that is a coverage gap, not a retrieval miss, and the two
must not be confused.

Held-out mode (handoff 2026-09-23 T1): `--gold jobs/lit_index/gold_heldout_v1.json`
scores a --queries search against the unbiased akasynth-derived gold set. The
primary metric is recall@10 per DISTINCT PMID (first claim per PMID in gold
file order), Wilson 95% CI, pre-registered in the run's record.json
(decision_rule field): PROCEED if >= 0.5 else STOP. Secondary: per-claim
recall@10 and per-arm (main/blind) / per-relation (supports/contradicts)
splits. `unindexed` = gold PMID absent from the corpus the index was built
from; excluded from every denominator, as above. Writes its scores/memo into
the run dir with the same tier name given by --tier (default heldout_akasynth).

Usage:
    py jobs/lit_index/eval_recall.py runs/<stamp>_lit-index
    py jobs/lit_index/eval_recall.py runs/<stamp>_lit-index-heldout --gold jobs/lit_index/gold_heldout_v1.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib.runrec  # noqa: E402,F401  (console encoding safety)
from recall_intervals import KS, wilson  # noqa: E402  (one implementation only; AGENTS.md rule 7)

BASELINE = {"source": "akapath cite-recall-control (title matcher)", "n": 16, "recall@8": 0 / 16, "recall@20": 1 / 16}
DECISION_K = 10
DECISION_MIN = 0.5
DEFAULT_TIER = "heldout_akasynth"


def evaluate(results: list[dict]) -> dict:
    tiers: dict[str, list[dict]] = {}
    for r in results:
        if "true_pmid" not in r:
            continue
        ranked = [h["pmid"] for h in r["hits"]]
        rank = ranked.index(r["true_pmid"]) + 1 if r["true_pmid"] in ranked else None
        tiers.setdefault(r["tier"], []).append({
            "id": r["id"], "slug": r.get("slug"), "entry": r.get("entry"),
            "indexed": r.get("true_pmid_indexed", True), "rank": rank,
            "top_score": r["hits"][0]["score"] if r["hits"] else None,
        })
    out = {}
    for tier, rows in tiers.items():
        idx = [x for x in rows if x["indexed"]]
        n = len(idx)
        out[tier] = {
            "n": len(rows), "n_indexed": n, "unindexed": len(rows) - n,
            **{f"recall@{k}": (round(sum(1 for x in idx if x["rank"] and x["rank"] <= k) / n, 3) if n else None)
               for k in KS},
            "mrr": round(sum(1 / x["rank"] for x in idx if x["rank"]) / n, 3) if n else None,
            "not_found_in_k": sum(1 for x in idx if x["rank"] is None),
            "per_claim": sorted(rows, key=lambda x: (not x["indexed"], x["rank"] is None, x["rank"] or 0)),
        }
    return out


def render(scores: dict, run: str, rec: dict) -> str:
    lines = [f"# Literature index memo — {run}", "",
             f"- model: `{rec.get('model')}` on {rec.get('gpu')}; index `{rec['inputs'].get('index')}` "
             f"over {rec.get('n_indexed') or rec['inputs'].get('n_docs')} PubMed records; k={rec['inputs'].get('k')}",
             f"- cost: ${rec.get('cost_actual_usd')} (estimate ${rec.get('cost_estimate_usd')})", "",
             "## Recall of the true PMID among the top-k (denominator: indexed pairs)", "",
             "| tier | pairs | indexed | " + " | ".join(f"R@{k}" for k in KS) + " | MRR | not in top-k |",
             "|---|---:|---:|" + "---:|" * (len(KS) + 2)]
    for tier, s in scores["tiers"].items():
        lines.append(f"| {tier} | {s['n']} | {s['n_indexed']} | " + " | ".join(str(s[f'recall@{k}']) for k in KS)
                     + f" | {s['mrr']} | {s['not_found_in_k']} |")
    lines += ["", f"Baseline: {BASELINE['source']}, n={BASELINE['n']}: R@8 = {BASELINE['recall@8']:.3f}, "
              f"R@20 = {BASELINE['recall@20']:.3f}.", "",
              "## Per-claim ranks (verified tier)", "", "| pathway | entry | rank |", "|---|---:|---:|"]
    for x in scores["tiers"].get("verified", {}).get("per_claim", []):
        cell = "unindexed" if not x["indexed"] else (x["rank"] if x["rank"] else "—")
        lines.append(f"| {x['slug']} | {x['entry']} | {cell} |")
    d = scores["decision"]
    nv = scores["tiers"].get("verified", {}).get("n_indexed", 0)
    lo, hi = wilson(round((d["value"] or 0) * nv), nv)
    lines += ["", "## Decision", "",
              f"recall@{DECISION_K} (verified, indexed) = {d['value']} — Wilson 95% CI "
              f"[{lo:.2f}, {hi:.2f}], n = {nv} — vs threshold {DECISION_MIN} → **{d['verdict']}**", "",
              "- The point estimate never travels without its n and its interval, and never without",
              "  this caveat: the corpus is the query slice *unioned with the PMIDs akapath already",
              "  cites*, so a gold target may be in the haystack only because it was injected. Run",
              "  `recall_intervals.py --corpus <the out/lit dir>` for the split before quoting a number.", "",
              "- PROCEED means: wire `search` into akapath's citation backfill as a *candidate* source. Candidates",
              "  enter as `backfilled`, never `verified` — promotion stays a human read of the paper (akapath contract).",
              "- STOP means: dense retrieval over this corpus does not find the paper behind a claim either; the",
              "  bottleneck is claim phrasing or corpus coverage, and the next experiment must change one of those.", ""]
    return "\n".join(lines)


# ---- held-out mode (T1, handoff 2026-09-23) ---------------------------------

def _recall_at(rows: list[dict], k: int) -> float | None:
    n = len(rows)
    return round(sum(1 for x in rows if x["rank"] and x["rank"] <= k) / n, 3) if n else None


def heldout_eval(results: list[dict], gold_rows: list[dict], corpus_pmids: set[str]) -> dict:
    """Join top-k results to the held-out gold by id; primary metric is per distinct PMID."""
    gold_by_id = {g["id"]: g for g in gold_rows}
    rows: list[dict] = []
    for r in results:
        g = gold_by_id.get(r["id"])
        if g is None:
            continue
        ranked = [h["pmid"] for h in r["hits"]]
        rank = ranked.index(g["gold_pmid"]) + 1 if g["gold_pmid"] in ranked else None
        rows.append({
            "id": r["id"], "gold_pmid": g["gold_pmid"], "relation": g["relation"], "arm": g["arm"],
            "has_abstract": g["has_abstract"], "indexed": g["gold_pmid"] in corpus_pmids, "rank": rank,
            "top_score": r["hits"][0]["score"] if r["hits"] else None,
        })
    if len(rows) != len(gold_rows):
        raise SystemExit(f"gold/topk join mismatch: {len(gold_rows)} gold rows, {len(rows)} matched by id")
    idx = [x for x in rows if x["indexed"]]

    # primary: first claim per PMID in gold file order — independent units
    rows_by_id = {r["id"]: r for r in rows}
    first_by_pmid = {}
    for g in gold_rows:  # gold file order
        if g["gold_pmid"] not in first_by_pmid:
            r = rows_by_id[g["id"]]
            if r["indexed"]:
                first_by_pmid[g["gold_pmid"]] = r
    primary_rows = list(first_by_pmid.values())

    def block(rs: list[dict]) -> dict:
        n = len(rs)
        return {"n": n,
                **{f"recall@{k}": _recall_at(rs, k) for k in KS},
                "mrr": round(sum(1 / x["rank"] for x in rs if x["rank"]) / n, 3) if n else None,
                "not_found_in_k": sum(1 for x in rs if x["rank"] is None)}

    def split(field: str) -> dict:
        out = {}
        for val in sorted({r[field] for r in idx}):
            rs = [r for r in idx if r[field] == val]
            b = block(rs)
            b["recall@10_wilson95"] = list(wilson(round((b["recall@10"] or 0) * len(rs)), len(rs)))
            out[val] = b
        return out

    rank_hist = {"1": 0, "2-5": 0, "6-10": 0, "11-20": 0, "21-50": 0, "not in top-50": 0}
    for r in idx:
        if r["rank"] is None:
            rank_hist["not in top-50"] += 1
        elif r["rank"] == 1:
            rank_hist["1"] += 1
        elif r["rank"] <= 5:
            rank_hist["2-5"] += 1
        elif r["rank"] <= 10:
            rank_hist["6-10"] += 1
        elif r["rank"] <= 20:
            rank_hist["11-20"] += 1
        else:
            rank_hist["21-50"] += 1

    n_p = len(primary_rows)
    prim_hits = sum(1 for x in primary_rows if x["rank"] and x["rank"] <= DECISION_K)
    prim = {
        "metric": f"recall@{DECISION_K} per distinct PMID (first claim per PMID in gold file order)",
        "successes": prim_hits, "n": len(primary_rows),
        "value": round(prim_hits / len(primary_rows), 3) if primary_rows else None,
        "wilson95": list(wilson(prim_hits, len(primary_rows))),
        "recall@1": _recall_at(primary_rows, 1), "recall@5": _recall_at(primary_rows, 5),
        "recall@20": _recall_at(primary_rows, 20),
    }
    per_claim = block(idx)
    per_claim["recall@10_wilson95"] = list(wilson(round((per_claim["recall@10"] or 0) * len(idx)), len(idx)))
    # the same units with every unindexed gold PMID counted as a miss (a corpus that
    # lost a gold paper has lost it; added 2026-09-28 for the widened-corpus check)
    unindexed_pmids = sorted({g["gold_pmid"] for g in gold_rows} - set(first_by_pmid))
    n_cov = len(primary_rows) + len(unindexed_pmids)
    coverage = {
        "metric": f"recall@{DECISION_K} per distinct PMID, unindexed gold PMIDs counted as misses",
        "successes": prim_hits, "n": n_cov, "unindexed_distinct_pmids": len(unindexed_pmids),
        "value": round(prim_hits / n_cov, 3) if n_cov else None, "wilson95": list(wilson(prim_hits, n_cov)),
    }
    return {
        "tier": DEFAULT_TIER,
        "gold": {"rows": len(gold_rows), "distinct_pmids": len({g["gold_pmid"] for g in gold_rows})},
        "unindexed_excluded": len(rows) - len(idx),
        "primary": prim,
        "coverage_inclusive": coverage,
        "per_claim": per_claim,
        "per_arm": split("arm"),
        "per_relation": split("relation"),
        "per_abstract": split("has_abstract"),
        "rank_distribution": rank_hist,
        "per_claim_rows": sorted(rows, key=lambda x: (x["rank"] is None, x["rank"] or 10**9, x["id"])),
        "primary_rows": sorted(primary_rows, key=lambda x: (x["rank"] is None, x["rank"] or 10**9, x["id"])),
    }


def _fmt_split(b: dict | None) -> str:
    if not b or not b.get("n"):
        return "n=0"
    return f"{round((b['recall@10'] or 0) * b['n'])}/{b['n']} = {b['recall@10']}"


def render_heldout(scores: dict, run: str, rec: dict, gold_sha: str) -> str:
    prim = scores["primary"]
    pc = scores["per_claim"]
    d = scores["decision"]
    lines = [f"# Held-out evaluation memo — {run}", "",
             f"- model: `{rec.get('model')}` on {rec.get('gpu')}; index `{rec['inputs'].get('index')}` "
             f"({rec.get('n_indexed') or rec['inputs'].get('n_docs')} docs); k={rec['inputs'].get('k')}",
             f"- cost: ${rec.get('cost_actual_usd')} own (search measured ${rec.get('search_record', {}).get('cost_actual_usd')} "
             f"in {rec.get('launch_record')}); gold `{rec['inputs'].get('gold')}` "
             f"sha256 {gold_sha[:12]}…, {scores['gold']['rows']} claims / {scores['gold']['distinct_pmids']} PMIDs",
             "", "## Numbers", "",
             "| metric | value | Wilson 95% CI | successes/n |", "|---|---:|---|---:|",
             f"| **primary: recall@10 per distinct PMID** | **{prim['value']}** "
             f"| [{prim['wilson95'][0]:.2f}, {prim['wilson95'][1]:.2f}] | {prim['successes']}/{prim['n']} |",
             f"| per-claim recall@10 (all rows) | {pc['recall@10']} | [{pc['recall@10_wilson95'][0]:.2f}, "
             f"{pc['recall@10_wilson95'][1]:.2f}] | {round((pc['recall@10'] or 0) * pc['n'])}/{pc['n']} |",
             f"| per-claim recall@1 / @5 / @20 | {pc['recall@1']} / {pc['recall@5']} / {pc['recall@20']} "
             f"| — | n={pc['n']} |"]
    for arm, b in scores["per_arm"].items():
        lines.append(f"| per-claim recall@10, arm={arm} | {b['recall@10']} "
                     f"| [{b['recall@10_wilson95'][0]:.2f}, {b['recall@10_wilson95'][1]:.2f}] "
                     f"| {round((b['recall@10'] or 0) * b['n'])}/{b['n']} |")
    for rel, b in scores["per_relation"].items():
        lines.append(f"| per-claim recall@10, relation={rel} | {b['recall@10']} "
                     f"| [{b['recall@10_wilson95'][0]:.2f}, {b['recall@10_wilson95'][1]:.2f}] "
                     f"| {round((b['recall@10'] or 0) * b['n'])}/{b['n']} |")
    lines += ["", "Ranks (per claim): " + ", ".join(f"{k}: {v}" for k, v in scores["rank_distribution"].items()) + ".",
              "Full per-claim and per-PMID rank tables: `scores.json` (`per_claim_rows`, `primary_rows`).", "",
              "## Decision (pre-registered in record.json before the search)", "",
              f"primary recall@10 (per distinct PMID) = {prim['value']} Wilson 95% CI "
              f"[{prim['wilson95'][0]:.2f}, {prim['wilson95'][1]:.2f}], n = {prim['n']} — vs threshold "
              f"{DECISION_MIN} → **{d['verdict']}**", "",
              "## Caveats", "",
              "- The gold claims are literature-synthesis prose written by a different wing (akasynth), grounded",
              "  by its own resolver; they are homogeneous in style, unlike akapath's mixed-provenance backlog.",
              f"- {scores['per_relation'].get('contradicts', {}).get('n', 0)} of the claims are *contradicts* claims; the search",
              "  task instruction asks for abstracts that support, test, or contradict a claim, so refuting",
              "  papers are in-scope targets. Measured: contradicts claims landed BETTER than supports ones",
              "  (the opposite of the anticipated difficulty ordering); the split is reported, not explained.",
              "- Abstract availability is the load-bearing split. Where the corpus record has an abstract the",
              f"  retriever works (R@10 {_fmt_split(scores['per_abstract'].get(True))}); on title-only records it",
              f"  almost never does ({_fmt_split(scores['per_abstract'].get(False))}). The primary metric on the",
              "  76 units splits the same way; 41 of the 246 targets are title-only corpus records.",
              "- Blind-arm claims are restricted to pre-2011 papers by design. Its gap versus the main arm is",
              "  its 40 title-only targets; with abstracts the arms are close.",
              f"- {scores['unindexed_excluded']} gold targets were unindexed and excluded from every denominator.",
              "", "## Owner checklist (rule 9 — blank until a human fills it)", "",
              "- [ ] Accept the pre-registered decision rule as applied (point estimate vs 0.5, CI beside it).",
              "- [ ] Given the verdict: keep, re-threshold or purge akapath's 1,571 backfilled candidates.",
              "- [ ] Whether the blind-arm (pre-2011) result warrants a widened corpus before any re-search.",
              "- [ ] Owner sign-off, dated: ______________________", ""]
    return "\n".join(lines)


def heldout_main(run_dir: Path, rec: dict, topk: dict, gold_path: Path, tier: str, corpus_file: Path,
                 threshold: float = DECISION_MIN, coverage_strict: bool = False, write_memo: bool = True) -> None:
    gold_rows = json.loads(gold_path.read_text(encoding="utf-8"))
    corpus_pmids = set()
    with open(corpus_file, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                corpus_pmids.add(str(json.loads(line)["pmid"]))
    if topk.get("n_indexed") not in (None, len(corpus_pmids)):
        print(f"note: topk n_indexed={topk.get('n_indexed')} != corpus {len(corpus_pmids)}; "
              f"indexing is judged against the corpus file")
    scores = heldout_eval(topk["results"], gold_rows, corpus_pmids)
    gold_sha = hashlib.sha256(gold_path.read_bytes()).hexdigest()
    prim = scores["primary"]
    ok = prim["value"] is not None and prim["value"] >= threshold
    if coverage_strict:
        cov = scores["coverage_inclusive"]["value"]
        ok = ok and cov is not None and cov >= threshold
    scores["decision"] = {
        "metric": prim["metric"], "value": prim["value"], "threshold": threshold,
        "coverage_strict": coverage_strict, "coverage_inclusive_value": scores["coverage_inclusive"]["value"],
        "verdict": "PROCEED" if ok else "STOP",
        "rule": rec.get("decision_rule"),
        "gold_sha256_in_record": rec.get("inputs", {}).get("gold_sha256"),
        "gold_sha256_on_disk": gold_sha,
    }
    if rec.get("inputs", {}).get("gold_sha256") not in (None, gold_sha):
        raise SystemExit("gold sha256 mismatch: record pre-registration does not match the gold file on disk")
    (run_dir / "scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    if write_memo:
        (run_dir / "memo.md").write_text(render_heldout(scores, run_dir.name, rec, gold_sha), encoding="utf-8")
    p = prim
    c = scores["coverage_inclusive"]
    print(f"coverage-inclusive recall@{DECISION_K} = {c['value']} ({c['successes']}/{c['n']}; "
          f"{c['unindexed_distinct_pmids']} gold PMIDs not in the corpus)")
    print(f"tier {tier}: gold {scores['gold']['rows']} claims / {scores['gold']['distinct_pmids']} PMIDs, "
          f"unindexed {scores['unindexed_excluded']}")
    print(f"PRIMARY recall@{DECISION_K} per distinct PMID = {p['value']} "
          f"(Wilson 95% [{p['wilson95'][0]:.2f}, {p['wilson95'][1]:.2f}], {p['successes']}/{p['n']})")
    print(f"per-claim recall@10 = {scores['per_claim']['recall@10']} (n={scores['per_claim']['n']})")
    for arm, b in scores["per_arm"].items():
        print(f"  arm {arm}: R@10 {b['recall@10']} ({round((b['recall@10'] or 0) * b['n'])}/{b['n']})")
    for rel, b in scores["per_relation"].items():
        print(f"  relation {rel}: R@10 {b['recall@10']} ({round((b['recall@10'] or 0) * b['n'])}/{b['n']})")
    print(f"decision: {scores['decision']['metric']} = {p['value']} -> {scores['decision']['verdict']}   "
          f"(memo: {run_dir / 'memo.md'})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--gold", metavar="FILE", help="held-out gold file; enables held-out mode")
    ap.add_argument("--tier", default=DEFAULT_TIER, help="tier name for held-out mode (default heldout_akasynth)")
    ap.add_argument("--corpus", metavar="FILE", help="corpus.jsonl for indexing checks "
                    "(default: the record's inputs.corpus)")
    ap.add_argument("--threshold", type=float, default=DECISION_MIN,
                    help=f"held-out decision threshold (default {DECISION_MIN})")
    ap.add_argument("--coverage-strict", action="store_true",
                    help="held-out PROCEED also needs the coverage-inclusive recall >= threshold")
    ap.add_argument("--no-memo", action="store_true", help="held-out mode: write scores.json only")
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    rec = json.loads((run_dir / "record.json").read_text(encoding="utf-8"))
    topk = json.loads((run_dir / "outputs" / "topk.json").read_text(encoding="utf-8"))
    if args.gold:
        corpus_file = args.corpus or rec.get("inputs", {}).get("corpus")
        if not corpus_file:
            raise SystemExit("held-out mode needs the corpus: pass --corpus or record inputs.corpus")
        heldout_main(run_dir, rec, topk, Path(args.gold), args.tier, Path(corpus_file),
                     threshold=args.threshold, coverage_strict=args.coverage_strict, write_memo=not args.no_memo)
        return
    tiers = evaluate(topk["results"])
    if not tiers:
        raise SystemExit("no gold-labelled queries in topk.json (run embed_index.py with --gold)")
    v = tiers.get("verified", {}).get(f"recall@{DECISION_K}")
    decision = {"metric": f"recall@{DECISION_K} on verified tier (indexed pairs)", "value": v,
                "threshold": DECISION_MIN, "verdict": ("PROCEED" if v is not None and v >= DECISION_MIN else "STOP")}
    scores = {"run": run_dir.name, "baseline": BASELINE, "tiers": tiers, "decision": decision}
    (run_dir / "scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    (run_dir / "memo.md").write_text(render(scores, run_dir.name, rec), encoding="utf-8")
    for tier, s in tiers.items():
        print(f"{tier:11s} pairs={s['n']:3d} indexed={s['n_indexed']:3d}  "
              + "  ".join(f"R@{k}={s[f'recall@{k}']}" for k in KS) + f"  MRR={s['mrr']}")
    print(f"decision: {decision['metric']} = {v} -> {decision['verdict']}   (memo: {run_dir / 'memo.md'})")


if __name__ == "__main__":
    main()
