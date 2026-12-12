"""Swanson A-B-C literature-based discovery over MeSH co-occurrence (T2; Lane O; $0).

Everything is fixed by the pre-registration jobs/lbd_persistent/params_v1.json:
A-sets from the persistence corpus (A_strict: Q1 records with a persistence
term; A_broad: A_strict plus Q2/Q3/Q4), B-terms (Chemicals-and-Drugs MeSH
descriptors enriched in A by Haldane log-odds), C-terms (descriptors linked to
>= 2 kept B-terms but seen with A_strict in <= 2 documents), and the
stop-the-line verdict. Output is sorted alphabetically, never scored or ranked.

    py -B jobs/lbd_persistent/lbd.py --run              # new runs/<stamp>_lbd-persistent/ (record, scores, candidates)
    py -B jobs/lbd_persistent/lbd.py --check runs/<dir> # exit 1 if scores.json / candidates.md are stale

Stdlib only; deterministic; no network (the Chemicals-and-Drugs family is read
from the efetch XML already cached by T1).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PARAMS = HERE / "params_v1.json"
CORPUS_DIR = ROOT / "out" / "lit" / "pubmed-2026-09-25-persistence"
CACHE = ROOT / "out" / "cache" / "eutils"
Z95 = 1.96


# ---- pure functions (tested in test_lbd.py) ---------------------------------

def haldane(a: int, b: int, c: int, d: int) -> tuple[float, float, float, float]:
    """Log-odds ratio of the 2x2 table with +0.5 in every cell: (lor, se, lo95, hi95)."""
    a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    lor = math.log((a * d) / (b * c))
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return lor, se, lor - Z95 * se, lor + Z95 * se


def a_sets(records: dict[str, dict], tags: dict[str, list[str]], regex: str) -> tuple[set[str], set[str]]:
    """(A_strict, A_broad) by the registered definitions."""
    rx = re.compile(regex, re.IGNORECASE)
    strict = {p for p, r in records.items()
              if "Q1" in tags.get(p, ()) and rx.search(r["title"] + " " + r["abstract"])}
    broad = strict | {p for p in records if set(tags.get(p, ())) & {"Q2", "Q3", "Q4"}}
    return strict, broad


def pick(pmids, k: int = 5) -> list[str]:
    return sorted(pmids, key=int, reverse=True)[:k]


def lbd(docs: dict[str, set[str]], A: set[str], strict: set[str], broad: set[str],
        family: set[str], p: dict) -> dict:
    """One A-set's B-terms, C-terms and path table (A is `strict` or `broad`)."""
    bt, ct = p["b_terms"], p["c_terms"]
    excluded = set(p["exclusions"]["a_defining_descriptors"])
    index: dict[str, set[str]] = defaultdict(set)
    for pm, terms in docs.items():
        for t in terms:
            if t in family and t not in excluded:
                index[t].add(pm)
    n, nA = len(docs), len(A)
    tested, kept = 0, {}
    for t in sorted(index):
        a = len(index[t] & A)
        if a < bt["min_support_a_docs"]:
            continue
        tested += 1
        c = len(index[t]) - a
        lor, se, lo, hi = haldane(a, nA - a, c, (n - nA) - c)
        if lo > 0:
            kept[t] = {"support_a": a, "support_not_a": c, "lor": round(lor, 4), "se": round(se, 4),
                       "lo95": round(lo, 4), "hi95": round(hi, 4)}
    pair = Counter()
    for pm, terms in docs.items():
        bs = [t for t in terms if t in kept]
        if not bs:
            continue
        cs = [t for t in terms if t in index and t not in kept]
        for b in bs:
            for c in cs:
                pair[(c, b)] += 1
    paths: dict[str, list[str]] = defaultdict(list)
    for (c, b), k in pair.items():
        if k >= ct["b_c_min_support_docs"]:
            paths[c].append(b)
    cterms = {}
    for c in sorted(paths):
        if len(paths[c]) < ct["min_kept_b_paths"]:
            continue
        a_strict_c = len(index[c] & strict)
        if a_strict_c > ct["max_a_strict_cooccurrence_docs"]:
            continue
        rows = []
        for b in sorted(paths[c]):
            bc = index[b] & index[c]
            rows.append({"b": b, "support_a_b": kept[b]["support_a"], "lor": kept[b]["lor"],
                         "lo95": kept[b]["lo95"], "hi95": kept[b]["hi95"], "support_b_c": len(bc),
                         "pmids_a_b": pick(index[b] & A), "pmids_b_c": pick(bc)})
        cterms[c] = {"n_paths": len(rows), "a_strict_c": a_strict_c,
                     "a_broad_c": len(index[c] & broad), "paths": rows}
    return {
        "n_docs": n, "n_a": nA, "family_terms_in_corpus": len(index),
        "b_tested_support_ge_min": tested, "b_kept": kept, "n_b_kept": len(kept),
        "c_terms": cterms, "n_c_terms": len(cterms),
        "n_c_ge3_paths": sum(1 for v in cterms.values() if v["n_paths"] >= 3),
    }


def verdict(broad_result: dict) -> str:
    return "CONTINUE" if broad_result["n_c_ge3_paths"] > 0 else "STOP"


# ---- inputs -----------------------------------------------------------------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def d_family_from_cache(cache: Path, pmids: set[str]) -> dict[str, str]:
    """Descriptor name -> UI for every D-prefixed ChemicalList substance of a corpus record."""
    fam: dict[str, str] = {}
    for f in sorted(cache.rglob("*")):
        if not f.is_file() or ".err" in f.name:
            continue
        head = f.read_bytes()[:400]
        if b"<PubmedArticleSet" not in head and b"PubmedArticleSet" not in head:
            continue
        for art in ET.fromstring(f.read_bytes()).iter("PubmedArticle"):
            if art.findtext("MedlineCitation/PMID") not in pmids:
                continue
            for s in art.findall("MedlineCitation/ChemicalList/Chemical/NameOfSubstance"):
                ui = s.get("UI") or ""
                name = "".join(s.itertext()).strip()
                if ui.startswith("D") and name:
                    fam[name] = ui
    return dict(sorted(fam.items()))


def load_inputs(params: dict) -> tuple[dict, dict, dict]:
    records = {}
    with (ROOT / params["corpus"]["path"]).open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            records[r["pmid"]] = {"title": r["title"] or "", "abstract": r["abstract"] or "", "mesh": set(r["mesh"])}
    tags = json.loads((ROOT / params["corpus"]["tags"]).read_text(encoding="utf-8"))
    fam_path = CORPUS_DIR / "mesh_d_family.json"
    if not fam_path.exists():
        fam_path.write_text(json.dumps(d_family_from_cache(CACHE, set(records)), indent=1), encoding="utf-8")
    family = json.loads(fam_path.read_text(encoding="utf-8"))
    return records, tags, family


# ---- outputs ----------------------------------------------------------------

def compute(params: dict) -> dict:
    records, tags, family = load_inputs(params)
    strict, broad = a_sets(records, tags, params["a_sets"]["persistence_regex"])
    docs = {p: r["mesh"] for p, r in records.items()}
    fam = set(family)
    res = {"A_strict": lbd(docs, strict, strict, broad, fam, params),
           "A_broad": lbd(docs, broad, strict, broad, fam, params)}
    return {
        "schema": "akagrid/lbd-scores/v1", "registration": params["id"],
        "inputs": {"corpus_sha256": sha256(ROOT / params["corpus"]["path"]),
                   "tags_sha256": sha256(ROOT / params["corpus"]["tags"]),
                   # git-managed text: hash with LF line endings so an autocrlf checkout stays --check clean
                   "params_sha256": hashlib.sha256(PARAMS.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                   "lbd_py_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                   "d_family_sha256": sha256(CORPUS_DIR / "mesh_d_family.json"),
                   "d_family_terms": len(family), "corpus_records": len(records)},
        "a_counts": {"A_strict": len(strict), "A_broad": len(broad)},
        "results": res,
        "stop_the_line": {"rule": params["stop_the_line"], "a_set": "A_broad",
                          "c_terms_ge3_paths": res["A_broad"]["n_c_ge3_paths"],
                          "verdict": verdict(res["A_broad"])},
    }


def render_md(s: dict) -> str:
    L = ["<!-- generated by jobs/lbd_persistent/lbd.py from scores.json; do not edit (--check) -->",
         "# LBD candidates (A-B-C over MeSH, params_v1)", "",
         "Sorted by C-term, then B-term. The numbers are co-occurrence counts and log-odds; they are not "
         "combined into a score, not a ranking, and not evidence. Approval status is not asserted.", "",
         f"Stop-the-line verdict (A_broad): **{s['stop_the_line']['verdict']}** "
         f"({s['stop_the_line']['c_terms_ge3_paths']} C-terms with >= 3 B-paths).", "",
         "| A-set | documents | kept B-terms | C-terms (>= 2 paths) | C-terms (>= 3 paths) |", "|---|---|---|---|---|"]
    for k in ("A_strict", "A_broad"):
        r = s["results"][k]
        L.append(f"| {k} | {s['a_counts'][k]} | {r['n_b_kept']} | {r['n_c_terms']} | {r['n_c_ge3_paths']} |")
    for k in ("A_strict", "A_broad"):
        r = s["results"][k]
        L += ["", f"## {k}: C-terms with >= 3 B-paths", ""]
        full = {c: v for c, v in r["c_terms"].items() if v["n_paths"] >= 3}
        if not full:
            L.append("(none)")
        for c, v in full.items():
            L += [f"### {c}", "", f"A_strict-C documents: {v['a_strict_c']}; A_broad-C documents: {v['a_broad_c']}", "",
                  "| B-term | A-B docs | log-odds [95%] | B-C docs | PMIDs A-B | PMIDs B-C |", "|---|---|---|---|---|---|"]
            for row in v["paths"]:
                L.append(f"| {row['b']} | {row['support_a_b']} | {row['lor']:.2f} [{row['lo95']:.2f}, {row['hi95']:.2f}] | "
                         f"{row['support_b_c']} | {', '.join(row['pmids_a_b'])} | {', '.join(row['pmids_b_c'])} |")
            L.append("")
        two = {c: v for c, v in r["c_terms"].items() if v["n_paths"] == 2}
        L += ["", f"## {k}: C-terms with exactly 2 B-paths", ""]
        if not two:
            L.append("(none)")
        else:
            L += ["| C-term | B-terms (B-C docs) | A_strict-C | A_broad-C |", "|---|---|---|---|"]
            for c, v in two.items():
                bs = "; ".join(f"{row['b']} ({row['support_b_c']})" for row in v["paths"])
                L.append(f"| {c} | {bs} | {v['a_strict_c']} | {v['a_broad_c']} |")
    return "\n".join(L) + "\n"


def dump(s: dict) -> str:
    return json.dumps(s, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--run", action="store_true", help="new run directory with record.json, scores.json, candidates.md")
    g.add_argument("--check", metavar="RUN_DIR", help="regenerate in memory; exit 1 if either file differs")
    args = ap.parse_args()
    params = json.loads(PARAMS.read_text(encoding="utf-8"))

    if args.check:
        d = Path(args.check)
        s = compute(params)
        ok = True
        for name, text in (("scores.json", dump(s)), ("candidates.md", render_md(s))):
            same = (d / name).read_bytes().replace(b"\r\n", b"\n") == text.encode("utf-8")  # autocrlf-safe
            print(f"{name}: {'identical' if same else 'STALE'}")
            ok &= same
        return 0 if ok else 1

    sys.path.insert(0, str(ROOT))
    from lib.runrec import RunRecord, budget_gate  # noqa: E402
    budget_gate(0.0, "LBD pass (local CPU, no network)")
    rec = RunRecord("lbd-persistent", platform="local", lane="O", cost_estimate_usd=0.0,
                    registration="jobs/lbd_persistent/params_v1.json", network_requests=0)
    rec.write()
    try:
        s = compute(params)
        (rec.dir / "scores.json").write_text(dump(s), encoding="utf-8", newline="\n")
        (rec.dir / "candidates.md").write_text(render_md(s), encoding="utf-8", newline="\n")
        rec.finish(status="ran", cost_actual_usd=0.0, inputs=s["inputs"], a_counts=s["a_counts"],
                   n_b_kept={k: s["results"][k]["n_b_kept"] for k in s["results"]},
                   n_c_terms={k: s["results"][k]["n_c_terms"] for k in s["results"]},
                   n_c_ge3_paths={k: s["results"][k]["n_c_ge3_paths"] for k in s["results"]},
                   verdict=s["stop_the_line"]["verdict"])
    except BaseException as exc:
        rec.finish(status="error", cost_actual_usd=0.0, error=repr(exc)[:500])
        raise
    print(json.dumps({"dir": str(rec.dir), "a_counts": s["a_counts"], "stop_the_line": s["stop_the_line"]["verdict"],
                      **{k: {"b_kept": s["results"][k]["n_b_kept"], "c_terms": s["results"][k]["n_c_terms"],
                             "c_ge3": s["results"][k]["n_c_ge3_paths"]} for k in s["results"]}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
