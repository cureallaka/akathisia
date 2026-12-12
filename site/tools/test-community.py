#!/usr/bin/env python3
"""Checks data/community/ before it ships.

    python tools/test-community.py [data/community]

Standard library only. Exit 0 when every check passes, 1 otherwise. Checks:
schema shape; every shown count >= 10; no partition with exactly one hidden
cell, and hidden cells of a partition together never under 10 (so nothing under
10 can be worked out by subtraction); the four-class invariant; ordering by n
only; no identity-shaped keys, URLs or id-like digit runs; labels <= 80 chars.
"""

import json
import re
import sys
from pathlib import Path

MIN = 10
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data" / "community"
FOUR = ("helped", "worse", "no_change", "unclear")
STOP = ("better", "worse", "unchanged", "mixed_or_unclear")
KINDS = {"medicine", "supplement", "non-drug", "other"}
TYPES = ("acute", "chronic", "withdrawal", "tardive")
JUNK = re.compile(r"^(<unnormalized>|unspecified_.*|.*_polydrug|.*_medication)$")
# Keys that carry identity in the raw scrape schemas (cureallaka gate_privacy.py), plus ids.
BAD_KEYS = {"author", "author_name", "authorname", "name", "profile", "avatar", "username",
            "user", "display_name", "author_flair_text", "permalink", "user_hash", "url",
            "corpus_ref", "corpus_refs", "post_id", "comment_id", "quote", "text"}
SHA40 = re.compile(r"^[0-9a-f]{40}$")
SHA64 = re.compile(r"^[0-9a-f]{64}$")
DIGITS = re.compile(r"\d{6,}")  # counts in prose carry thousands separators
URL = re.compile(r"https?://|www\.|\.com\b", re.I)
DATE_FINE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

errors = []


def err(msg):
    errors.append(msg)


def is_count(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_cells(where, total, block, cells):
    """One partition: shown cells >= MIN, invariant, no single hidden cell, hidden sum >= MIN."""
    for c in cells:
        if c not in block:
            err(f"{where}: missing {c}")
            return
        v = block[c]
        if v is not None and not is_count(v):
            err(f"{where}.{c}: not an int or null")
    shown = [block[c] for c in cells if block[c] is not None]
    hidden = [c for c in cells if block[c] is None]
    if sum(shown) > total:
        err(f"{where}: shown cells sum {sum(shown)} > n {total}")
    if len(hidden) == 1:
        err(f"{where}: exactly one hidden cell ({hidden[0]})")
    if hidden and total - sum(shown) < MIN:
        err(f"{where}: hidden cells together hold {total - sum(shown)} (< {MIN})")
    if not hidden and sum(shown) != total:
        err(f"{where}: cells sum {sum(shown)} != n {total}")


def check_block(where, block, cells):
    if block is None:
        return
    if not isinstance(block, dict) or not is_count(block.get("n")):
        err(f"{where}: block needs an int n or null")
        return
    if block["n"] < MIN:
        err(f"{where}: block n {block['n']} < {MIN} should be null")
    check_cells(where, block["n"], block, cells)


def walk(obj, where, fn):
    fn(obj, where)
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, f"{where}.{k}", fn)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk(v, f"{where}[{i}]", fn)


def generic(obj, where):
    if isinstance(obj, dict):
        for k in obj:
            if k.lower() in BAD_KEYS:
                err(f"{where}: forbidden key {k!r}")
    if is_count(obj):
        if obj >= 1_000_000:
            err(f"{where}: integer {obj} looks like an id")
        if 0 <= obj < MIN and not where.endswith((".min_cell", ".members_without_row")):
            err(f"{where}: count {obj} < {MIN}")
    if isinstance(obj, str):
        if SHA40.match(obj) or SHA64.match(obj):
            if not where.endswith(("source_commit", "_commit", "generator_sha256")):
                err(f"{where}: hash-shaped string outside a lineage field")
            return
        if DIGITS.search(obj) and not where.endswith("generated_utc"):
            # no 6+ digit runs anywhere (prose counts are written 11,795)
            err(f"{where}: digit run that could be an id: {obj[:40]!r}")
        if URL.search(obj):
            err(f"{where}: URL-like string")
        if DATE_FINE.search(obj) and not where.endswith(("generated_utc", "owner_ruling")):
            err(f"{where}: date finer than a month")


def label_ok(where, label):
    if not isinstance(label, str) or not label.strip():
        err(f"{where}: empty label")
    elif len(label) > 80:
        err(f"{where}: label longer than 80 characters")
    elif '"' in label or "“" in label:
        err(f"{where}: quotation mark in label")


def sorted_by_n(where, rows):
    ns = [r["n"] for r in rows]
    if ns != sorted(ns, reverse=True):
        err(f"{where}: not sorted by n, largest first")


def main():
    files = {}
    for f in ("meta.json", "treatments.json", "causes.json", "descriptors.json", "README.md"):
        p = ROOT / f
        if not p.exists():
            err(f"missing {f}")
            continue
        files[f] = p.read_text(encoding="utf-8") if f.endswith(".md") else json.loads(p.read_text(encoding="utf-8"))
    if errors:
        return report()

    meta, tr, ca, de = (files[f] for f in ("meta.json", "treatments.json", "causes.json", "descriptors.json"))

    # ---- meta ----
    for k, t in (("generated_utc", str), ("source_commit", str), ("profiles", int),
                 ("people_counted", int), ("platforms", dict), ("date_range", dict),
                 ("min_cell", int), ("extraction", str), ("definitions", dict), ("caveats", list)):
        if not isinstance(meta.get(k), t):
            err(f"meta.{k}: missing or not {t.__name__}")
    if meta.get("min_cell") != MIN:
        err("meta.min_cell must be 10")
    if not SHA40.match(str(meta.get("source_commit"))):
        err("meta.source_commit is not a 40-hex commit")
    if set(meta.get("platforms", {})) != {"facebook", "reddit"}:
        err("meta.platforms needs facebook and reddit")
    for k in ("from", "to"):
        if not re.fullmatch(r"\d{4}-\d{2}", str(meta.get("date_range", {}).get(k))):
            err(f"meta.date_range.{k} not YYYY-MM")
    for k in ("helped", "worse", "no_change", "unclear", "changed_other_things", "caused", "stopped"):
        if not isinstance(meta.get("definitions", {}).get(k), str):
            err(f"meta.definitions.{k} missing")
    if sum(meta.get("platforms", {}).values()) != meta.get("people_counted"):
        err("meta.platforms do not sum to people_counted")
    for c in meta.get("caveats", []):
        if not isinstance(c, str) or len(c) > 120:
            err(f"meta.caveats: not a short sentence: {str(c)[:50]!r}")

    # ---- treatments ----
    rows = tr.get("rows")
    fams = tr.get("families")
    if not isinstance(rows, list) or not isinstance(fams, list):
        err("treatments.json needs rows and families lists")
        return report()
    keys = set()
    fam_keys = {f.get("key") for f in fams}
    for i, r in enumerate(rows):
        w = f"treatments.rows[{i}]({r.get('key')})"
        for k in ("key", "label", "family", "kind", "n", *FOUR, "changed_other_things", "by_type"):
            if k not in r:
                err(f"{w}: missing {k}")
        if not isinstance(r.get("key"), str) or JUNK.match(r.get("key", "")):
            err(f"{w}: junk or missing key")
        if r.get("key") in keys:
            err(f"{w}: duplicate key")
        keys.add(r.get("key"))
        label_ok(w, r.get("label"))
        if r.get("kind") not in KINDS:
            err(f"{w}: kind {r.get('kind')!r} not in {sorted(KINDS)}")
        if r.get("family") is not None and r.get("family") not in fam_keys and not isinstance(r.get("family"), str):
            err(f"{w}: family not a string or null")
        n = r.get("n")
        if not is_count(n) or n < MIN:
            err(f"{w}: n must be an int >= {MIN}")
            continue
        check_cells(w, n, r, FOUR)
        c = r.get("changed_other_things")
        if c is not None and (not is_count(c) or c < MIN or n - c < MIN):
            err(f"{w}: changed_other_things {c} recoverable against n {n}")
        bt = r.get("by_type")
        if not isinstance(bt, dict) or set(bt) != set(TYPES):
            err(f"{w}: by_type needs exactly {TYPES}")
        else:
            for t in TYPES:
                check_block(f"{w}.by_type.{t}", bt[t], FOUR)
        if r.get("variant_of") is not None and r["variant_of"] not in {x.get("key") for x in rows}:
            err(f"{w}: variant_of points at a missing row")
    sorted_by_n("treatments.rows", rows)
    for i, f in enumerate(fams):
        w = f"treatments.families[{i}]({f.get('key')})"
        for k in ("key", "label", "members", "n", *FOUR, "changed_other_things"):
            if k not in f:
                err(f"{w}: missing {k}")
        label_ok(w, f.get("label"))
        if not isinstance(f.get("members"), list) or any(m not in keys for m in f.get("members", [])):
            err(f"{w}: members must be keys of shown rows")
        n = f.get("n")
        if not is_count(n) or n < MIN:
            err(f"{w}: n must be an int >= {MIN}")
            continue
        check_cells(w, n, f, FOUR)
        c = f.get("changed_other_things")
        if c is not None and (not is_count(c) or c < MIN or n - c < MIN):
            err(f"{w}: changed_other_things {c} recoverable against n {n}")
        if isinstance(f.get("by_type"), dict):
            for t in TYPES:
                check_block(f"{w}.by_type.{t}", f["by_type"].get(t), FOUR)
    sorted_by_n("treatments.families", fams)

    # ---- causes ----
    crows = ca.get("rows")
    if not isinstance(crows, list):
        err("causes.json needs rows")
        crows = []
    for i, r in enumerate(crows):
        w = f"causes.rows[{i}]({r.get('key')})"
        for k in ("key", "label", "class", "n", "stopped"):
            if k not in r:
                err(f"{w}: missing {k}")
        if JUNK.match(str(r.get("key"))):
            err(f"{w}: junk key")
        label_ok(w, r.get("label"))
        if not is_count(r.get("n")) or r["n"] < MIN:
            err(f"{w}: n must be an int >= {MIN}")
        check_block(f"{w}.stopped", r.get("stopped"), STOP)
    sorted_by_n("causes.rows", crows)

    # ---- descriptors ----
    drows = de.get("rows")
    if not isinstance(drows, list):
        err("descriptors.json needs rows")
        drows = []
    for i, r in enumerate(drows):
        w = f"descriptors.rows[{i}]"
        if set(r) - {"label", "n"} or "label" not in r or "n" not in r:
            err(f"{w}: rows carry label and n only")
        label_ok(w, r.get("label"))
        if not is_count(r.get("n")) or r["n"] < MIN:
            err(f"{w}: n must be an int >= {MIN}")
    sorted_by_n("descriptors.rows", drows)

    # ---- generic sweeps over every JSON value ----
    for f in ("meta.json", "treatments.json", "causes.json", "descriptors.json"):
        walk(files[f], f, generic)

    # ---- README ----
    md = files["README.md"]
    if URL.search(md):
        err("README.md: URL-like text")
    # Pure digit runs of 7+ (thousands separators removed) look like ids; commit
    # hashes are hex words with letters in them and are allowed.
    for m in re.finditer(r"(?<![0-9A-Za-z])\d{7,}(?![0-9A-Za-z])", md.replace(",", "")):
        err(f"README.md: digit run that could be an id: {m.group()[:4]}...")
    if DATE_FINE.search(md.replace("2026-12-11", "")):
        err("README.md: a date finer than a month (other than the ruling date)")
    return report()


def report():
    if errors:
        for e in errors:
            print("FAIL", e)
        print(f"test-community: {len(errors)} failure(s)")
        return 1
    print("test-community: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
