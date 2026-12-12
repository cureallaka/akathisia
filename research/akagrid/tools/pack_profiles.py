"""Pack pseudonymized user docs for cloud egress (Lane P, docs/DATA_EGRESS.md).

Reads cureallaka's step-0 output — `data/processed/user_docs/` (Facebook) and
`data/processed/reddit/user_docs/` (Reddit), doc format v2 — and writes
sharded `.jsonl.gz` packs plus a manifest with per-file and per-shard sha256.
The packed text is the step-0 file byte-for-byte: exactly what the main
runner already sends to the extraction model (run_calibration.py: "the user
message is the file's own bytes, verbatim").

Two kinds of scan, deliberately separated:

  BLOCK  — pseudonymization regression. Anything that means step 0 stopped
           doing its job: an identity field (author, name, avatar, profile,
           username …) anywhere in the structure; a key outside the measured
           doc-format-v2 allowlist (a new field could carry identity); a
           malformed user_hash; a filename that is not <user_hash>.json; a
           source path under data/raw. A block has NO override flag. Fix
           step 0, then pack.
  REPORT — content-level contact details in the patients' own text (emails,
           phone numbers, profile-shaped URLs, reddit handles, any URL).
           These are properties of the corpus, not of the pack: they are in
           the text the pipeline already sends today, and the extraction
           prompt's privacy section governs what comes back out. Counted
           per rule, never echoed, recorded in the manifest so the run
           record carries them.

Dry-run by default: with no `--pack`, this scans and reports only.

Usage:
    py tools/pack_profiles.py                                  # scan the whole corpus
    py tools/pack_profiles.py --set <calibration_set.json> ... # scan named users only
    py tools/pack_profiles.py --set ... --core-only --max-items 40 --pack
    py tools/pack_profiles.py --users <hash>,<hash> --pack
    py tools/pack_profiles.py --verify out/packs/<stamp>       # re-hash a pack
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.pack import pack_manifest, read_pack  # noqa: E402
from lib.runrec import (  # noqa: E402
    OUT_DIR, ROOT, cureallaka_path, git_sha, sha256_bytes, sha256_file, stamp,
)

TOOL_VERSION = "2.0"

# Measured over all 11,795 docs on 2026-09-18 (doc_format 2). A key outside
# these sets is a schema change that must be reviewed before it leaves the
# machine, because the whole egress argument rests on "nothing downstream of
# step 0 carries names, profile URLs, or avatars".
TOP_KEYS = {"user_hash", "platform", "identity_scope", "doc_format",
            "deleted_upstream_items", "items"}
ITEM_KEYS = {"n", "corpus_ref", "thread_ref", "kind", "depth", "parent_ref",
             "created_at", "reactions", "text", "in_reply_to", "thread_root"}
CONTEXT_KEYS = {"kind", "created_at", "text", "by_subject", "item_n"}
PLATFORMS = {"facebook", "reddit"}
SCOPES = {"thread", "durable"}
DOC_FORMATS = {2}
HASH_RE = re.compile(r"^[0-9a-f]{16}$")

# Raw-schema identity fields (evaluation/gates/gate_privacy.py IDENTITY_KEYS).
IDENTITY_KEYS = {
    "author", "author_name", "authorname", "name", "profile", "avatar", "username",
    "user", "display_name", "author_flair_text", "permalink",
}

# Content-level rules. Same regexes as gate_privacy.py where it has one; the
# Facebook URL rule is narrowed to profile-shaped URLs because the group's
# members link posts, photos and reels constantly (measured: ~7,000 docs).
CONTENT_RULES = [
    ("fb_profile_url", re.compile(
        r"https?://(?:www\.|m\.|web\.)?facebook\.com/(?:profile\.php\?id=\d+|people/[^\s/]+)", re.I)),
    ("reddit_user_url", re.compile(r"https?://(?:www\.|old\.|np\.)?reddit\.com/u(?:ser)?/\S+", re.I)),
    ("reddit_handle", re.compile(r"(?<![\w/])/?u/[A-Za-z0-9_-]{3,20}\b")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b")),
    ("phone_us", re.compile(r"(?<!\d)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)")),
    ("any_url", re.compile(r"https?://\S+", re.I)),
]


def doc_dirs() -> dict[str, Path]:
    root = cureallaka_path()
    return {
        "facebook": root / "data" / "processed" / "user_docs",
        "reddit": root / "data" / "processed" / "reddit" / "user_docs",
    }


def refuse_raw(path: Path) -> None:
    if "raw" in {part.lower() for part in path.parts}:
        sys.exit(f"REFUSING: source path under a raw/ directory: {path}")


def structural_blocks(obj: object, path: Path) -> list[str]:
    """Reasons this document must not leave the machine. Empty means clean."""
    reasons: list[str] = []
    if not isinstance(obj, dict):
        return ["top level is not an object"]
    extra = set(obj) - TOP_KEYS
    if extra:
        reasons.append(f"unexpected top-level key(s): {sorted(extra)}")
    for k in ("user_hash", "platform", "identity_scope", "doc_format", "items"):
        if k not in obj:
            reasons.append(f"missing required key {k}")
    uh = str(obj.get("user_hash", ""))
    if not HASH_RE.fullmatch(uh):
        reasons.append("user_hash is not 16 hex chars")
    if path.name != f"{uh}.json":
        reasons.append("filename does not match user_hash")
    if obj.get("platform") not in PLATFORMS:
        reasons.append(f"platform not in {sorted(PLATFORMS)}")
    if obj.get("identity_scope") not in SCOPES:
        reasons.append(f"identity_scope not in {sorted(SCOPES)}")
    if obj.get("doc_format") not in DOC_FORMATS:
        reasons.append(f"doc_format {obj.get('doc_format')!r} not in {sorted(DOC_FORMATS)}")
    items = obj.get("items")
    if not isinstance(items, list):
        reasons.append("items is not a list")
        items = []
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            reasons.append(f"items[{i}] is not an object")
            continue
        extra = set(it) - ITEM_KEYS
        if extra:
            reasons.append(f"items[{i}] unexpected key(s): {sorted(extra)}")
        for ck in ("in_reply_to", "thread_root"):
            ctx = it.get(ck)
            if ctx is not None and not isinstance(ctx, dict):
                reasons.append(f"items[{i}].{ck} is not an object")
            elif isinstance(ctx, dict) and set(ctx) - CONTEXT_KEYS:
                reasons.append(f"items[{i}].{ck} unexpected key(s): {sorted(set(ctx) - CONTEXT_KEYS)}")

    def identity_walk(node, trail=""):
        if isinstance(node, dict):
            for k, v in node.items():
                here = f"{trail}.{k}" if trail else k
                if k.lower() in IDENTITY_KEYS and v not in (None, "", [], {}):
                    reasons.append(f"identity field present at {here}")
                identity_walk(v, here)
        elif isinstance(node, list):
            for v in node:
                identity_walk(v, trail + "[]")
    identity_walk(obj)
    return reasons


def content_flags(obj: dict) -> Counter:
    """Hits per content rule over the text fields only (never the ref fields)."""
    hits: Counter = Counter()
    for it in obj.get("items") or []:
        texts = [it.get("text") or ""]
        for ck in ("in_reply_to", "thread_root"):
            ctx = it.get(ck)
            if isinstance(ctx, dict) and ctx.get("text"):
                texts.append(ctx["text"])
        for t in texts:
            for rule, rx in CONTENT_RULES:
                n = sum(1 for _ in rx.finditer(t))
                if n:
                    hits[rule] += n
    return hits


def load_set(path: Path, core_only: bool) -> list[str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload
    if isinstance(payload, dict):
        rows = payload.get("core_users" if core_only else "candidates") or payload.get("candidates") or []
    out: list[str] = []
    for r in rows:
        h = r["user_hash"] if isinstance(r, dict) else str(r)
        if h not in out:
            out.append(h)
    return out


def select_sources(args) -> tuple[list[tuple[str, Path]], list[str]]:
    """(platform, path) pairs in stable order, plus user hashes not found."""
    dirs = doc_dirs()
    for d in dirs.values():
        refuse_raw(d)
    wanted: list[str] = []
    for s in args.set or []:
        wanted += [h for h in load_set(Path(s), args.core_only) if h not in wanted]
    for h in (args.users.split(",") if args.users else []):
        if h.strip() and h.strip() not in wanted:
            wanted.append(h.strip())

    sources: list[tuple[str, Path]] = []
    missing: list[str] = []
    if wanted:
        for h in wanted:
            for plat, d in dirs.items():
                p = d / f"{h}.json"
                if p.is_file():
                    sources.append((plat, p))
                    break
            else:
                missing.append(h)
    else:
        plats = PLATFORMS if args.platform == "both" else {args.platform}
        for plat in ("facebook", "reddit"):
            if plat in plats and dirs[plat].is_dir():
                sources += [(plat, p) for p in sorted(dirs[plat].iterdir()) if p.is_file()]
    return sources, missing


def verify_pack(pack_dir: Path) -> int:
    manifest = pack_manifest(pack_dir)
    if not manifest:
        print(f"no manifest.json in {pack_dir}")
        return 2
    bad = 0
    for sh in manifest["shards"]:
        p = pack_dir / sh["name"]
        actual = sha256_file(p) if p.exists() else None
        ok = actual == sh["sha256"]
        bad += not ok
        print(f"  {'OK      ' if ok else 'MISMATCH'} {sh['name']} ({sh['files']} docs)")
    rows = read_pack(pack_dir)
    bad_rows = sum(1 for r in rows if sha256_bytes(r["text"].encode("utf-8")) != r["sha256"])
    print(f"  {len(rows)} docs, {bad_rows} with text/sha mismatch")
    print("pack VERIFIED" if not bad and not bad_rows else "pack CORRUPT")
    return 0 if not bad and not bad_rows else 1


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", action="store_true", help="write packs (default: scan and report only)")
    ap.add_argument("--set", action="append", metavar="JSON", help="calibration_set.json to select users from (repeatable)")
    ap.add_argument("--core-only", action="store_true", help="with --set: use core_users instead of candidates")
    ap.add_argument("--users", metavar="HASH,HASH", help="explicit user hashes")
    ap.add_argument("--platform", choices=["facebook", "reddit", "both"], default="both", help="full-corpus scans only")
    ap.add_argument("--max-items", type=int, default=0, help="skip docs with more items (prompt v0.6.0 scope is <=40)")
    ap.add_argument("--limit", type=int, default=0, help="stop after N selected docs")
    ap.add_argument("--shard-size", type=int, default=2000)
    ap.add_argument("--out", metavar="DIR", help="pack directory (default out/packs/<stamp>)")
    ap.add_argument("--verify", metavar="DIR", help="re-hash an existing pack against its manifest and exit")
    args = ap.parse_args()

    if args.verify:
        sys.exit(verify_pack(Path(args.verify)))

    sources, missing = select_sources(args)
    if not sources:
        sys.exit("no source files selected — check the processed directories or the --set/--users arguments")

    print(f"scanning {len(sources)} doc(s) …")
    blocks: dict[str, list[str]] = {}
    flags: Counter = Counter()
    docs_flagged: Counter = Counter()
    kept: list[tuple[str, Path, str, bytes, int]] = []  # platform, path, hash, bytes, n_items
    skipped_oversize = 0
    total_bytes = 0
    max_items = 0
    for plat, p in sources:
        refuse_raw(p)
        data = p.read_bytes()
        try:
            obj = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            blocks[p.name] = [f"unparseable: {type(exc).__name__}"]
            continue
        reasons = structural_blocks(obj, p)
        if reasons:
            blocks[p.name] = reasons
            continue
        n_items = len(obj.get("items") or [])
        if args.max_items and n_items > args.max_items:
            skipped_oversize += 1
            continue
        hits = content_flags(obj)
        for rule, n in hits.items():
            flags[rule] += n
            docs_flagged[rule] += 1
        kept.append((plat, p, obj["user_hash"], data, n_items))
        total_bytes += len(data)
        max_items = max(max_items, n_items)
        if args.limit and len(kept) >= args.limit:
            break

    n_fb = sum(1 for k in kept if k[0] == "facebook")
    n_rd = len(kept) - n_fb
    print(f"selected: {len(kept)} docs ({n_fb} facebook / {n_rd} reddit), {total_bytes / 1e6:.1f} MB, "
          f"max items {max_items}; skipped oversize: {skipped_oversize}; missing users: {len(missing)}")
    if missing:
        print("  missing:", ", ".join(missing[:10]) + (" …" if len(missing) > 10 else ""))

    if blocks:
        print(f"\nBLOCK — pseudonymization regression in {len(blocks)} doc(s) (no override exists; fix step 0):")
        for fname, reasons in list(blocks.items())[:10]:
            print(f"  {fname}: {'; '.join(reasons[:3])}")
    else:
        print("\nstructural scan: clean (no identity fields, no unknown keys, hashes and filenames consistent)")

    if flags:
        print("content flags (counted, not blocking — see docs/DATA_EGRESS.md):")
        for rule, _ in CONTENT_RULES:
            if flags[rule]:
                print(f"  {rule:16s} {flags[rule]:6d} hit(s) in {docs_flagged[rule]} doc(s)")
    else:
        print("content flags: none")

    if not args.pack:
        print("\nDRY RUN — nothing written. Re-run with --pack to write."
              + ("  (would be BLOCKED)" if blocks else "  (cleared)"))
        return
    if blocks:
        sys.exit("refusing to pack: structural block(s) present")

    out_dir = Path(args.out) if args.out else OUT_DIR / "packs" / stamp()
    out_dir.mkdir(parents=True, exist_ok=True)
    shards = []
    for idx in range(0, len(kept), args.shard_size):
        chunk = kept[idx: idx + args.shard_size]
        name = f"part-{idx // args.shard_size:03d}.jsonl.gz"
        shard_path = out_dir / name
        with gzip.open(shard_path, "wt", encoding="utf-8", compresslevel=6) as out:
            for plat, p, uh, data, n_items in chunk:
                row = {
                    "user_hash": uh, "platform": plat, "file": p.name,
                    "sha256": sha256_bytes(data), "bytes": len(data), "n_items": n_items,
                    "text": data.decode("utf-8"),
                }
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
        shards.append({"name": name, "sha256": sha256_file(shard_path), "files": len(chunk),
                       "bytes": shard_path.stat().st_size})
        print(f"  wrote {name} ({len(chunk)} docs, {shard_path.stat().st_size / 1e6:.2f} MB)")

    manifest = {
        "created_utc": stamp(),
        "tool": f"pack_profiles.py v{TOOL_VERSION}",
        "akagrid_commit": git_sha(ROOT),
        "cureallaka_commit": git_sha(cureallaka_path()),
        "selection": {"sets": args.set or [], "core_only": args.core_only, "users": bool(args.users),
                      "platform": args.platform, "max_items": args.max_items, "limit": args.limit},
        "source_counts": {"facebook": n_fb, "reddit": n_rd},
        "total_files": len(kept), "total_bytes": total_bytes, "max_items": max_items,
        "skipped_oversize": skipped_oversize, "missing_users": missing,
        "shards": shards,
        "structural_blocks": {},
        "content_flags": {r: {"hits": flags[r], "docs": docs_flagged[r]} for r, _ in CONTENT_RULES if flags[r]},
        "egress_note": "Lane P (docs/DATA_EGRESS.md). Text is the step-0 file verbatim — the same bytes "
                       "cureallaka's runner sends to its extraction destinations. Destination and "
                       "authorization are recorded in the consuming job's run record, not here.",
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\npacked -> {out_dir}\nverify:  py tools/pack_profiles.py --verify {out_dir}")


if __name__ == "__main__":
    main()
