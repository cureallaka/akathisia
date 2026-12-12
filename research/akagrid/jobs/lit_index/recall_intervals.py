"""Honest restatement of the lit-index recall numbers (Lane O, job 2, step 3b).

Local, stdlib, $0, no cloud. Reads a run directory's `scores.json` (and, when
it is still on disk, the gitignored corpus the index was built from) and prints
three things the memo's point estimates do not carry on their own:

  1. **Wilson 95% intervals** on every recall@k. n is 16 on the verified tier;
     a bare 0.81 invites a reader to trust two digits that 16 trials cannot
     support.
  2. **The construction split.** `fetch_pubmed.py` builds the corpus as the
     akathisia PubMed query slice *unioned with every PMID akapath already
     cites*. A gold target that the query alone would never have returned is
     therefore in the haystack only because it was injected — and at search
     time for the 3,421 genuinely uncited claims, no such injection happens.
     Recall restricted to gold targets the query would have pulled in anyway
     is the number that generalizes; recall on the injected subset is the
     part that is inflated by construction.
  3. Both, side by side, with the counts, so neither can be quoted alone.

Reconstructing the injected subset offline: `fetch_pubmed.py` writes the
windowed query results first and then appends `sorted(extra - seen)` — the
akapath PMIDs the query missed — so those records are exactly the ascending
suffix of `corpus.jsonl`. Its length is cross-checked against
`meta.json:akapath_pmids_outside_query` and the script refuses to guess if the
two disagree.

Usage:
    py jobs/lit_index/recall_intervals.py runs/20260919T060225Z_lit-index \
        [--corpus out/lit/pubmed-2026-09-18]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import lib.runrec  # noqa: E402,F401  (console encoding safety)

KS = (1, 5, 8, 10, 20, 50)
Z = 1.959963984540054  # two-sided 95%


def wilson(successes: int, n: int, z: float = Z) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion; (0.0, 1.0) when n == 0."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(successes: int, n: int) -> str:
    lo, hi = wilson(successes, n)
    p = successes / n if n else float("nan")
    return f"{p:.3f} [{lo:.2f}, {hi:.2f}] ({successes}/{n})"


def injected_pmids(corpus_dir: Path) -> set[str]:
    """The akapath PMIDs the akathisia query did not return — the appended tail."""
    meta = json.loads((corpus_dir / "meta.json").read_text(encoding="utf-8"))
    expected = int(meta["akapath_pmids_outside_query"])
    pmids = [json.loads(line)["pmid"]
             for line in (corpus_dir / "corpus.jsonl").open(encoding="utf-8") if line.strip()]
    i = len(pmids) - 1
    while i > 0 and int(pmids[i - 1]) < int(pmids[i]):
        i -= 1
    tail = pmids[i:]
    if len(tail) != expected:
        raise SystemExit(
            f"cannot reconstruct the injected subset: ascending suffix is {len(tail)} records "
            f"but meta.json says akapath_pmids_outside_query={expected}. "
            f"Do not report an inflation split from a guess."
        )
    return set(tail)


def ranks_by_tier(scores: dict) -> dict[str, list[dict]]:
    return {tier: s["per_claim"] for tier, s in scores["tiers"].items()}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--corpus", metavar="DIR",
                    help="the out/lit/<stamp>/ the index was built from (gitignored); "
                         "omit to print intervals only")
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    scores = json.loads((run_dir / "scores.json").read_text(encoding="utf-8"))
    topk_path = run_dir / "outputs" / "topk.json"
    print(f"run: {scores['run']}")

    # ---- 1. Wilson intervals on the published point estimates -----------------
    print("\n## recall@k with Wilson 95% intervals (denominator: indexed pairs)\n")
    print("| tier | n indexed | " + " | ".join(f"R@{k}" for k in KS) + " |")
    print("|---|---:|" + "---:|" * len(KS))
    for tier, s in scores["tiers"].items():
        n = s["n_indexed"]
        cells = []
        for k in KS:
            hits = round(s[f"recall@{k}"] * n)
            cells.append(fmt(hits, n))
        print(f"| {tier} | {n} | " + " | ".join(cells) + " |")

    # ---- 2. the construction split -------------------------------------------
    if not args.corpus:
        return
    corpus_dir = Path(args.corpus)
    if not (corpus_dir / "corpus.jsonl").exists():
        print(f"\n(corpus not on disk at {corpus_dir}; inflation split not computed)")
        return
    injected = injected_pmids(corpus_dir)
    if not topk_path.exists():
        print(f"\n(no {topk_path}; cannot map claims to target PMIDs)")
        return
    topk = json.loads(topk_path.read_text(encoding="utf-8"))
    target = {r["id"]: r.get("true_pmid") for r in topk["results"]}

    print(f"\n## construction split — {len(injected)} of the corpus's records are akapath PMIDs\n"
          f"## the akathisia query would not have returned (injected by the union)\n")
    print("| tier | subset | n | " + " | ".join(f"R@{k}" for k in KS) + " |")
    print("|---|---|---:|" + "---:|" * len(KS))
    for tier, rows in ranks_by_tier(scores).items():
        idx = [r for r in rows if r["indexed"]]
        groups = {
            "target injected by the union": [r for r in idx if target.get(r["id"]) in injected],
            "target in the query slice": [r for r in idx if target.get(r["id"]) not in injected],
            "all indexed pairs": idx,
        }
        for label, rows_g in groups.items():
            n = len(rows_g)
            cells = [fmt(sum(1 for r in rows_g if r["rank"] and r["rank"] <= k), n) for k in KS]
            print(f"| {tier} | {label} | {n} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
