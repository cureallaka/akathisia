#!/usr/bin/env python3
"""RSI-8 word lists (HANDOFF-2026-10-16 §1 R1, §2 T2): the v2 DELTA over the registered v1 lists,
written ONLY by this generator, validated by the same rules as v1.

The v2 file (registry/p5-wordlists-v2.json) carries only the delta entries; tools/rsi7c_rules.py
loads v1 (pinned, byte-identical) plus this delta. Authoring evidence: the RSI-7c residual as
recorded (runs/RSI-7b/validation-b.json + fallback.md; unblinded per RSI-8 R4's disclosure), plus
general domain knowledge. The marker/subset residue (19 statements) is out of scope by design:
W1's no-subtype rule is unchanged, and its amendment is an owner item (fallback.md note 2).

Validation (the v1 rules, applied to the delta): token form, uniqueness across v1+v2, not a
NON_CONTENT token, not a registered cell-name form or token, no Schwartz-Hearst match of a
registered cell name that no region name shares, and - for the acronym class - a Schwartz-Hearst
match in the registered region names.

Usage: py -B tools/rsi7c_wordlists.py [--check]. Writes registry/p5-wordlists-v2.json; --check
exits 0 when a rebuild is byte-identical. The file's sha256 is printed for the rules tool to pin.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402
import rsi7_rules as R7  # noqa: E402
import rsi7b_wordlists as W1  # noqa: E402  (the v1 validator and name universes, read-only)

VERSION = "rsi7c-wordlists/v1.0"
OUT = os.path.join(R6.MM, "registry", "p5-wordlists-v2.json")
V1 = W1.OUT
PHRASING_CLASS = W1.PHRASING_CLASS

# class -> [(term, justification)]; the v2 delta only. Every justification names the residual
# statement(s) or the general rule it implements.
WORDLISTS = {
    "abbreviation": [
        ("ppn", "unregistered region acronym for 'pedunculopontine tegmental nucleus'; resolves via the registered region name (the RSI-7c residual's holdout place mention 'PPN', S-269625fd0db4722e, audit reason abbreviation + label-source gap)"),
    ],
    "function or marker phrasing": [
        ("most", "closed-class quantifier ('most ... neurons'); not a subtype (the RSI-7c residual's phrasing statement S-af9104fd0d453c97)"),
    ],
    "preparation": [
        ("co", "hyphen fragment of 'co-cultured' (the token test splits the hyphen); the preparation is not a subtype (the RSI-7c residual's preparation statements S-43da33118e6cfbac, S-58f6ca76c0ebb1bc)"),
        ("cultured", "preparation word ('cultured ...'); the preparation is not a subtype (the same residual statements)"),
        ("isolated", "preparation word ('isolated ...'); the preparation is not a subtype (the residual's preparation-class survivors)"),
        ("nerve", "tissue/anatomy word of a whole-nerve mention (the residual's abbreviation-class survivors); not a subtype"),
        ("synaptosomes", "preparation word (a synaptosome is a preparation fraction, not a cell type); the residual's preparation-class survivors"),
    ],
    "adjective form": [
        ("mesencephalic", "adjective form of the midbrain's synonym 'mesencephalon' (the audit's adjective-form class; the RSI-7c residual statement S-bb62f95f59cde1c0 resolved to midbrain); the resolved structure carries the same words"),
    ],
}

_TOKEN = re.compile(r"^[a-z0-9]+$")


def validate_delta():
    fails = []
    v1 = json.load(open(V1, encoding="utf-8"))
    v1_terms = {e["term"]: e["class"] for e in v1["entries"]}
    seen = dict(v1_terms)
    regions = W1.region_name_universe()
    cells = W1.cell_names()
    for cls, entries in WORDLISTS.items():
        for term, _j in entries:
            if not _TOKEN.match(term):
                fails.append(f"{term}: not a lowercase token")
            if len(term) < 2:
                fails.append(f"{term}: shorter than two characters")
            if term in R6.NON_CONTENT:
                fails.append(f"{term}: a NON_CONTENT token needs no list")
            if term in seen:
                fails.append(f"{term}: duplicated (already under {seen[term]})")
            seen[term] = cls
            for _i, n in cells:
                if term in R6.tokens(n.lower()) and len(term) > 3:
                    fails.append(f"{term}: a token of the registered cell name {n!r}")
                    break
            cell_hit = any(R7._sh(term, n) and len(n) > len(term) for _i, n in cells)
            region_hit = any(R7._sh(term, n) and len(n) > len(term) for _i, n in regions)
            if cell_hit and not region_hit:
                fails.append(f"{term}: Schwartz-Hearst matches a registered cell name and no region name")
            if cls == "abbreviation" and not region_hit:
                fails.append(f"{term}: no Schwartz-Hearst match in the registered region names")
    return fails, seen, v1


def build():
    fails, seen, v1 = validate_delta()
    if fails:
        sys.exit("rsi7c_wordlists: the validator rejected the delta:\n  " + "\n  ".join(fails))
    entries = [{"class": cls, "term": term, "justification": j}
               for cls, es in WORDLISTS.items() for term, j in es]
    by_class = dict(sorted(collections.Counter(e["class"] for e in entries).items()))
    import hashlib as _h
    v1_sha = _h.sha256(open(V1, "rb").read()).hexdigest()
    return {
        "schema": "mechmap/p5-wordlists/v2",
        "generator": VERSION,
        "brief": "HANDOFF-2026-10-16.md §1 R1, §2 T2; the RSI-8 registration",
        "extends": {"file": "registry/p5-wordlists-v1.json", "sha256": v1_sha,
                    "terms": len(v1["entries"])},
        "entries": entries,
        "counts_by_class": by_class,
        "total_terms": len(entries),
        "conjunction_terms": [],
        "out_of_scope_by_design": ("the marker/subset residue (19 RSI-7c-residual statements) is not "
                                   "listed: W1's no-subtype rule is unchanged; its amendment is an "
                                   "owner item (fallback.md note 2)"),
        "validation": {"no_subtype_terms": True,
                       "note": ("every delta term passed the v1 validator rules: token form, "
                                "uniqueness across v1+v2, not a NON_CONTENT token, not a registered "
                                "cell-name form or token, no Schwartz-Hearst cell match without a "
                                "region match, and a region match for the acronym class")},
        "authoring": {
            "evidence": ("the recorded RSI-7c residual (runs/RSI-7b/validation-b.json + "
                         "fallback.md; unblinded per RSI-8 R4's disclosure) plus general domain "
                         "knowledge; the RSI-8 holdout's per-statement wording was not read for "
                         "any statement outside the recorded residual"),
            "holdout_sha256": R7.sha_file(os.path.join(R6.MM, "runs", "RSI-8", "holdout.json")),
        },
        "note": ("written only by tools/rsi7c_wordlists.py; deterministic rebuild; no wall-clock "
                 "timestamp. The sha256 of this file is pinned by tools/rsi7c_rules.py"),
    }


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        text = dump(build())
        if check:
            same = os.path.exists(OUT) and open(OUT, encoding="utf-8", newline="").read() == text
            print("rsi7c_wordlists --check:", "identical" if same else "DIFFERENT or missing")
            return 0 if same else 1
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(OUT, R6.MM)}: {len(WORDLISTS)} classes, "
              f"{sum(len(v) for v in WORDLISTS.values())} delta terms")
        print("sha256 " + R7.sha_file(OUT))
        return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
