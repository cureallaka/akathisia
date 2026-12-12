#!/usr/bin/env python3
"""
Privacy gate — no patient-identifying content in a public-facing artifact.

Runs over any directory intended to ship (a public build, an export, the tracked repo
itself) and fails if it finds content that could identify a member of the source
communities. This is the gate `CLAUDE.md` requires before a website, an MCP server, or a
public repo flip; the spec's Gates 1-7 do not cover it.

    python evaluation/gates/gate_privacy.py --target signals_public
    python evaluation/gates/gate_privacy.py --target product/build --strict

Exit codes:
    0  clean (warnings may be present)
    1  findings that block publication
    2  could not run

What it catches is deliberately narrow: mechanical leaks (identifiers, URLs, contact
details, long verbatim spans matching the raw corpus). It cannot judge whether a
paraphrase is still re-identifying. **A clean run is a precondition for publication, not
a substitute for reading the output.**
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Text extensions worth scanning. Binary/media are reported separately as unreviewable.
# 2026-09-21: .mjs/.cjs/.ps1 added. The Discovery Lab's entire source is ESM .mjs, so
# before this every one of those files was reported "unreviewable" and never scanned —
# a coverage hole that hid the Lab's source from the gate rather than clearing it.
# .sh is deliberately still absent: the only shell files here are the gates' own
# self-tests, which must quote fixture identifiers verbatim to assert they are redacted.
TEXT_SUFFIXES = {".md", ".txt", ".json", ".jsonl", ".csv", ".tsv", ".yaml", ".yml",
                 ".html", ".htm", ".js", ".ts", ".jsx", ".tsx", ".py", ".sql",
                 ".mjs", ".cjs", ".ps1"}

# Fields that carry identity in the raw scrape schemas (data/manifest.md).
IDENTITY_KEYS = {
    "author", "author_name", "authorname", "name", "profile", "avatar", "username",
    "user", "display_name", "author_flair_text", "permalink",
}

PATTERNS = [
    ("facebook_profile_url", re.compile(r"https?://(?:www\.|m\.|web\.)?facebook\.com/\S+", re.I)),
    ("reddit_user_url", re.compile(r"https?://(?:www\.|old\.|np\.)?reddit\.com/u(?:ser)?/\S+", re.I)),
    ("reddit_handle", re.compile(r"(?<![\w/])/?u/[A-Za-z0-9_-]{3,20}\b")),
    ("fb_story_or_post_url", re.compile(r"https?://\S*facebook\.com/\S*(?:story|posts|permalink)\S*", re.I)),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b")),
    # The second lookbehind (digit-then-dot) keeps DOI page ranges out: the tail of
    # "10.1128/AAC.46.3.716-723.2002" is shaped exactly like a US phone number.
    # "Tel.555-010-0199" still fires — only a *digit*-dot prefix is treated as a citation.
    ("phone_us", re.compile(r"(?<!\d)(?<!\d\.)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)")),
    # Facebook profile ids are 15-17 digits beginning with 1, or a pfbid token. The
    # lookbehind keeps DOI/ISSN digit runs ("10.1097/01.NMD.0000000000207912") out.
    # 2026-09-21: widened \d -> \w. The old class excluded a preceding digit, dot, slash
    # or dash but not a preceding LETTER, so letter-prefixed DOI tails still matched —
    # "10.1017/S1092852912000107" and "10.1056/NEJM199801223380401" both blocked. A real
    # profile id never follows a word character; it follows "=", ":", a quote or space.
    # 2026-09-23 (T7): the gate's own documentation was being blocked by the gate. Two
    # classes of self-hit exist and are now allowed because they are BY CONSTRUCTION
    # not identifiers: (1) the RESERVED-FICTIONAL 555-01xx range (a real US number
    # range no subscriber holds — the fixtures use it for exactly that reason), and
    # (2) the publish_bad fixture's synthetic 16-digit id, whose full string only ever
    # appears when someone QUOTES the fixture. The allowlist matches those exact
    # shapes only; anything else still blocks.
    ("fb_numeric_id", re.compile(r"(?<![\w./-])(?:pfbid[A-Za-z0-9]{20,}|1\d{14,16})(?![\d.-])")),
]

# Exact strings that are the gate's own synthetic fixture values, quoted in the
# repo's documentation. Matching is exact, not fuzzy: a real profile id never
# equals one of these. The allowlist applies ONLY outside the fixture sets
# themselves (the fixtures must keep proving the rules fire — expected_privacy_bad.txt
# pins that, and the self-test fails if a rule stops firing there). Inside
# evaluation/gates/fixtures/ nothing is exempt.
ALLOWLIST_EXACT = {
    "555-010-0199",   # reserved fictional US range (no subscriber holds it)
    "(555) 010-0199",
    "100012345678901",  # publish_bad/page.html synthetic fixture id, quoted in docs
}


def _is_allowlisted(match_text: str, rel_path) -> bool:
    """True when the match is one of the gate's own synthetic fixture strings
    quoted in documentation — never when it is inside the fixtures themselves,
    and never for any other string (a real id/number still blocks)."""
    rp = Path(rel_path).as_posix()
    if rp.startswith("evaluation/gates/fixtures/"):
        return False
    s = match_text.strip()
    if s in ALLOWLIST_EXACT:
        return True
    # "Tel.555-010-0199" style prefixes: the tail is the fictional fixture number
    return any(s.endswith(a) and s[: -len(a)].rstrip(". ").isalpha()
               for a in ALLOWLIST_EXACT)

# Never scanned: local-only trees that are gitignored by design, plus dependency dirs.
# The corpus is the thing being protected, not a publication target; scanning it would
# report tens of thousands of true-but-useless findings and bury the real ones.
SKIP_DIRS = {".git", "data", "junk", "private", "literature", "node_modules",
             "__pycache__", ".venv", "venv", "dist", "build"}

# Phrases that read as first-person patient narrative. Not proof of a leak — a paraphrase
# or a quoted example in docs will trip these — but every hit needs a human decision.
NARRATIVE_MARKERS = re.compile(
    r"\b(?:my (?:doctor|psychiatrist|husband|wife|son|daughter|mother|father)|"
    r"i (?:was|have been) (?:prescribed|put on|taking)|"
    r"i(?:'ve| have) been (?:off|on) (?:it|them) for)\b", re.I)


@dataclass
class Finding:
    level: str
    path: str
    rule: str
    detail: str

    def __str__(self) -> str:
        tag = "BLOCK" if self.level == "block" else "warn "
        return f"{tag}  {self.path}: {self.rule} — {self.detail}"


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0
    unreviewable: list[str] = field(default_factory=list)

    def block(self, path, rule, detail):
        self.findings.append(Finding("block", str(path), rule, detail))

    def warn(self, path, rule, detail):
        self.findings.append(Finding("warn", str(path), rule, detail))

    @property
    def blocks(self):
        return [f for f in self.findings if f.level == "block"]

    @property
    def warnings(self):
        return [f for f in self.findings if f.level == "warn"]


def redact(s: str, keep: int = 4) -> str:
    """Never echo a full identifier into logs or CI output."""
    s = s.strip()
    return s[:keep] + "…" + f"[{len(s)} chars]" if len(s) > keep else "…"


def scan_json_keys(obj, path: Path, rep: Report, trail: str = "") -> None:
    """Structural check: raw-schema identity fields must not survive into an export."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            here = f"{trail}.{k}" if trail else k
            if k.lower() in IDENTITY_KEYS and v not in (None, "", [], {}):
                if isinstance(v, str) and v.lower() in ("[deleted]", "[removed]", "anonymous"):
                    pass
                else:
                    rep.block(path, "identity field present", f"key '{here}'")
            scan_json_keys(v, path, rep, here)
    elif isinstance(obj, list):
        for item in obj[:200]:  # bounded; exports are large and homogeneous
            scan_json_keys(item, path, rep, trail + "[]")


def scan_text(text: str, path: Path, rep: Report) -> None:
    for rule, pat in PATTERNS:
        for m in pat.finditer(text):
            if _is_allowlisted(m.group(0), path):
                continue  # the gate's own synthetic fixture strings, quoted in docs
            rep.block(path, rule, redact(m.group(0)))
            break  # one finding per rule per file is enough to block

    hits = NARRATIVE_MARKERS.findall(text)
    if hits:
        rep.warn(path, "first-person narrative phrasing",
                 f"{len(hits)} marker(s) — verbatim patient text must not ship "
                 "(CLAUDE.md data handling); confirm this is paraphrase or aggregate")


def longest_shared_span(text: str, corpus_texts: list[str], min_words: int) -> str | None:
    """Cheap verbatim-overlap check: any min_words-long word sequence shared with raw corpus."""
    words = re.findall(r"\w+", text.lower())
    if len(words) < min_words:
        return None
    shingles = {" ".join(words[i:i + min_words]) for i in range(len(words) - min_words + 1)}
    for raw in corpus_texts:
        rwords = re.findall(r"\w+", raw.lower())
        for i in range(len(rwords) - min_words + 1):
            s = " ".join(rwords[i:i + min_words])
            if s in shingles:
                return s
    return None


def load_corpus_sample(corpus_dir: Path, limit: int) -> list[str]:
    """Load a bounded sample of raw post/comment text for the verbatim check."""
    out: list[str] = []
    for p in sorted(corpus_dir.rglob("*")):
        if not p.is_file() or len(out) >= limit:
            continue
        try:
            if p.suffix == ".json":
                data = json.loads(p.read_text(encoding="utf-8-sig"))
                items = data if isinstance(data, list) else [data]
                for it in items:
                    if len(out) >= limit:
                        break
                    if isinstance(it, dict):
                        if it.get("content"):
                            out.append(str(it["content"]))
                        for c in (it.get("comments") or [])[:20]:
                            if isinstance(c, dict) and c.get("content"):
                                out.append(str(c["content"]))
            else:
                with p.open(encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        if len(out) >= limit:
                            break
                        try:
                            rec = json.loads(line)
                        except (json.JSONDecodeError, ValueError):
                            continue
                        for key in ("selftext", "body", "title"):
                            if isinstance(rec, dict) and rec.get(key):
                                out.append(str(rec[key]))
        except (OSError, json.JSONDecodeError, ValueError):
            continue
    return out


def run(target: Path, corpus: Path | None, min_words: int,
        exclude: tuple[str, ...] = ()) -> Report:
    rep = Report()
    corpus_texts = load_corpus_sample(corpus, 4000) if corpus and corpus.is_dir() else []
    excluded = tuple(Path(e).as_posix().strip("/") for e in exclude)

    for path in sorted(target.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(target)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]):
            continue
        if any(rel.as_posix().startswith(e + "/") or rel.as_posix() == e for e in excluded):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            rep.unreviewable.append(str(path))
            continue

        rep.files_scanned += 1
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as e:
            rep.warn(path, "unreadable", str(e))
            continue

        scan_text(text, path, rep)

        if path.suffix.lower() in (".json", ".jsonl"):
            try:
                if path.suffix.lower() == ".json":
                    scan_json_keys(json.loads(text), path, rep)
                else:
                    for line in text.splitlines()[:500]:
                        if line.strip():
                            scan_json_keys(json.loads(line), path, rep)
            except (json.JSONDecodeError, ValueError):
                rep.warn(path, "unparseable json", "structural identity check skipped")

        if corpus_texts:
            span = longest_shared_span(text, corpus_texts, min_words)
            if span:
                rep.block(path, "verbatim corpus overlap",
                          f"{min_words}+ word sequence shared with raw corpus: {redact(span, 12)}")

    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description="Privacy gate — pre-publication check")
    ap.add_argument("--target", required=True, help="directory about to be published")
    ap.add_argument("--corpus", default="data/raw",
                    help="raw corpus for verbatim-overlap check (default: data/raw)")
    ap.add_argument("--min-words", type=int, default=12,
                    help="shared word-sequence length that counts as verbatim (default: 12)")
    ap.add_argument("--exclude", action="append", default=[], metavar="PATH",
                    help="path prefix (relative to target) to skip; repeatable. Use for the "
                         "gate's own synthetic fixtures, never for real build output.")
    ap.add_argument("--strict", action="store_true", help="warnings block too")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    target = Path(args.target)
    if not target.is_dir():
        print(f"privacy-gate: no such directory: {target}", file=sys.stderr)
        return 2

    corpus = Path(args.corpus)
    rep = run(target, corpus if corpus.is_dir() else None, args.min_words,
              tuple(args.exclude))

    if args.json:
        print(json.dumps({
            "files_scanned": rep.files_scanned,
            "blocks": [f.__dict__ for f in rep.blocks],
            "warnings": [f.__dict__ for f in rep.warnings],
            "unreviewable": rep.unreviewable,
        }, indent=2))
    else:
        for f in rep.findings:
            print(f)
        if rep.unreviewable:
            print(f"\nprivacy-gate: {len(rep.unreviewable)} non-text file(s) NOT scanned — "
                  "review images/media/PDFs by hand:")
            for p in rep.unreviewable[:10]:
                print(f"  {p}")
        if not corpus.is_dir():
            print(f"\nprivacy-gate: corpus not found at {corpus} — verbatim-overlap check SKIPPED")
        print()
        print(f"privacy-gate: {rep.files_scanned} file(s) scanned")
        print(f"privacy-gate: {len(rep.blocks)} blocker(s), {len(rep.warnings)} warning(s)")
        if not rep.blocks:
            print("privacy-gate: mechanical checks clean — a human must still read the output "
                  "before it ships (see module docstring)")

    return 1 if rep.blocks or (args.strict and rep.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
