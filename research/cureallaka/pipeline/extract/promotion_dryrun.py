#!/usr/bin/env python3
"""One-signal promotion dry-run — the maintainer's publish decision, made one command cheap.

    python pipeline/extract/promotion_dryrun.py --signal propranolol
    python pipeline/extract/promotion_dryrun.py --signal "beta blocker" --family

Prints, for one signal (an extraction key, or a class_map family with --family):
  - the named users whose profiles carry an outcome-stated report for that
    signal (constraint 7's unit: one count per user per intervention), with
    the full four-class denominator (constraint 2);
  - an input-token estimate from the character length of those users'
    pseudonymised documents (chars/4; counts only, no text);
  - the locked verification configuration as the repo records it (pinned
    model from OX_WORKING_SET.md; locked prompt from CALIBRATION.md), with an
    explicit statement when the locked prompt's sha cannot be determined from
    disk — the brief forbids guessing;
  - the cost formula with the two prices as REQUIRED parameters
    (--usd-per-mtok-in / --usd-per-mtok-out, no defaults — the maintainer supplies
    current prices), and the exact command that WOULD run the re-extraction.

It makes NO network call of any kind. This module deliberately imports neither
`anthropic` nor `urllib`/`http` — network access is absent by construction.

Counts and enums only; nothing patient-derived is printed. Documents are
touched for SIZE only.
"""

import argparse
import collections
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import MODEL_SUFFIXES, SOURCES, four_class  # noqa: E402
from pipeline.aggregate.class_map import FAMILIES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402

# Pinned verification configuration, read from the repo's own documents at
# runtime so the dry-run cannot drift from them (OX_WORKING_SET.md; CALIBRATION.md
# "Locked batch configuration"). NOT hard-coded here.
OX_WORKING_SET = REPO_ROOT / "pipeline" / "extract" / "OX_WORKING_SET.md"
CALIBRATION_MD = REPO_ROOT / "pipeline" / "extract" / "CALIBRATION.md"
PROFILE_PROMPT_MD = REPO_ROOT / "pipeline" / "extract" / "profile_prompt.md"

DOC_DIRS = (
    REPO_ROOT / "data" / "processed" / "user_docs",
    REPO_ROOT / "data" / "processed" / "reddit" / "user_docs",
)


def pinned_model() -> str:
    """The pinned verification model, parsed from OX_WORKING_SET.md.

    The sentence reads: 're-extract **only that signal's users** with the pinned
    verification model — **`claude-opus-5` as of the 2026-08-25 owner
    adjudication**'. The backticked id right after that phrase is the pin.
    """
    import re
    text = OX_WORKING_SET.read_text(encoding="utf-8")
    m = re.search(r"pinned verification model[^`]*`([A-Za-z0-9.\-]+)`", text, re.S)
    return m.group(1) if m else "(not determinable from OX_WORKING_SET.md)"


def locked_prompt() -> dict:
    """The locked verification prompt version, honestly.

    CALIBRATION.md's locked row names profile_prompt.md v0.5.4 (LOCKED
    2026-08-25, 'sha logged per run'). But no run record on disk carries a
    v0.5.4 sha (the calibration runs went v0.5.3 -> v0.6.0), and the
    profile_prompt.md on disk is v0.6.0-DRAFT. A sha we cannot read is a sha
    we do not print: the dry-run reports the version from the docs and marks
    the sha undetermined rather than guessing (brief T7; constraint 6).
    """
    import re
    prompt_text = PROFILE_PROMPT_MD.read_text(encoding="utf-8")
    disk_version = re.search(r"v[0-9.]+", prompt_text.splitlines()[0])
    cal_text = CALIBRATION_MD.read_text(encoding="utf-8")
    m = re.search(r"\*\*(v[0-9.]+),\s*LOCKED", cal_text)
    locked_version = m.group(1) if m else None
    # scan run records for any run that actually used the locked version
    sha = None
    runs_dir = REPO_ROOT / "pipeline" / "extract" / "runs"
    if runs_dir.is_dir():
        for f in sorted(runs_dir.glob("*.json")):
            try:
                rec = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            pr = rec.get("prompt")
            if (isinstance(pr, dict)
                    and str(pr.get("version")).lstrip("v")
                    == (locked_version or "").lstrip("v")):
                sha = pr.get("system_prompt_sha256")
                if sha:
                    break
    return {
        "locked_version_per_calibration_md": locked_version or "(not found in CALIBRATION.md)",
        "locked_version_sha": sha,
        "sha_status": ("determined from run records" if sha else
                       "NOT DETERMINABLE FROM DISK: no run record carries the "
                       "locked verification version (calibration runs went "
                       "v0.5.3 -> v0.6.0 without a v0.5.4 run); the pinned id + "
                       "prompt sha is the reproducibility anchor, so the sha "
                       "must be established at the verification run itself"),
        "profile_prompt_md_on_disk": disk_version.group(0) if disk_version else "(unreadable)",
        "profile_prompt_md_status": "v0.6.0 DRAFT - the working-set extractor, NOT the verification lock",
    }


def count_named_users(signal: str, kind: str, label: str | None) -> dict:
    """Named users with an outcome-stated report for the signal (one count per
    user per intervention; constraint 7), via the sanctioned loader."""
    counters = collections.Counter()
    users = {}  # user_hash -> Counter of four classes (collapsed per user)
    for _platform, path in SOURCES:
        if not Path(path).is_dir():
            continue
        for rec in load_dir_safe(path, counters):
            if rec["identity_scope"] != "durable":
                continue
            entries = matching_entries(rec, signal, kind)
            if not entries:
                continue
            classes = {four_class(e["outcome_class"]) for e in entries}
            stated = classes & {"positive", "negative", "neutral"}
            if not stated:
                continue  # no outcome-stated report for this signal
            # a user whose entries disagree counts as indeterminate (collapse rule)
            user_cls = stated.pop() if len(stated) == 1 else "indeterminate"
            c = users.setdefault(rec["user_hash"], collections.Counter())
            c[user_cls] += 1
    return users


def load_dir_safe(path, counters):
    from pipeline.aggregate.load_profiles import load_dir
    return load_dir(path, MODEL_SUFFIXES, counters)


def matching_entries(rec: dict, signal: str, kind: str) -> list[dict]:
    if kind == "family":
        members = FAMILIES[signal]
        return [e for e in rec["interventions"] if e["key"] in members]
    return [e for e in rec["interventions"] if e["key"] == signal]


def doc_chars_for(user_hashes) -> tuple[int, int, int]:
    """(docs_found, total_chars, docs_missing) — sizes only, never contents."""
    found = 0
    total = 0
    missing = 0
    for h in user_hashes:
        path = None
        for d in DOC_DIRS:
            p = d / f"{h}.json"
            if p.exists():
                path = p
                break
        if path is None:
            missing += 1
            continue
        found += 1
        total += len(path.read_text(encoding="utf-8"))
    return found, total, missing


DOC_DIRS = (
    REPO_ROOT / "data" / "processed" / "user_docs",
    REPO_ROOT / "data" / "processed" / "reddit" / "user_docs",
)


def main() -> int:
    ap = argparse.ArgumentParser(description="one-signal promotion dry-run (no API call)")
    ap.add_argument("--signal", required=True,
                    help="an extraction key (e.g. propranolol) or, with --family, "
                         "a class_map.FAMILIES key (e.g. 'beta blocker')")
    ap.add_argument("--family", action="store_true",
                    help="treat --signal as a class_map family")
    ap.add_argument("--label", default=None,
                    help="restrict to a released phenotype label (e.g. ACUTE)")
    ap.add_argument("--usd-per-mtok-in", type=float, default=None,
                    help="input price in USD per million tokens (no default; "
                         "the owner supplies current prices)")
    ap.add_argument("--usd-per-mtok-out", type=float, default=None,
                    help="output price in USD per million tokens (no default)")
    args = ap.parse_args()

    if args.family:
        if args.signal not in FAMILIES:
            print(f"dry-run: {args.signal!r} is not a class_map.FAMILIES key",
                  file=sys.stderr)
            return 2
        members = FAMILIES[args.signal]
        signal_desc = f"family '{args.signal}' ({len(members)} keys)"
    else:
        signal_desc = f"key '{args.signal}'"

    from pipeline.aggregate.phenotype_strata import load_labels
    labels, _meta = load_labels()

    users = count_signal_users(args.signal, "family" if args.family else "key")
    if args.label:
        users = {h: c for h, c in users.items() if labels.get(h) == args.label}

    total_named = sum(sum(c.values()) for c in users.values())
    stated = {cls: sum(c.get(cls, 0) for c in users.values())
              for cls in ("positive", "negative", "neutral")}
    indeterminate = total_named - sum(stated.values())
    outcome_stated = sum(stated.values())

    doc_count, total_chars, doc_missing = doc_chars_for(users)
    est_in_tokens = total_chars // 4

    model = pinned_model()
    lock = locked_prompt()

    price_in = args.usd_per_mtok_in
    price_out = args.usd_per_mtok_out

    print("=== promotion dry-run (NO API CALL was made) ===")
    print(f"signal: {signal_desc}" + (f"  [label: {args.label}]" if args.label else ""))
    print(f"named users with any report for the signal: {total_named}")
    print(f"  four-class denominator (constraint 2): "
          f"positive {stated['positive']} / negative {stated['negative']} / "
          f"neutral {stated['neutral']} / indeterminate {indeterminate}")
    print(f"outcome-stated named users (the promotion count, constraint 7): "
          f"{outcome_stated}")
    print(f"documents found on disk: {doc_count} (missing: {doc_missing})")
    print(f"  total document characters: {total_chars:,}")
    print(f"  estimated input tokens (chars/4): {est_in_tokens:,}")
    print(f"pinned verification model (OX_WORKING_SET.md): {model}")
    print(f"locked verification prompt (CALIBRATION.md): "
          f"{lock['locked_version_per_calibration_md']} — {lock['sha_status']}")
    print(f"  (profile_prompt.md on disk is {lock['profile_prompt_md_on_disk']}: "
          f"the working-set extractor, not the verification pin)")
    print("cost formula (prices are owner-supplied parameters, no defaults):")
    if price_in is not None and price_out is not None:
        out_term = ("est_output_tokens/1e6 * %.4f (est_output_tokens is NOT "
                    "estimated here - max_tokens 64000/call is the cap; budget "
                    "output separately)" % price_out)
        print(f"  cost ~ {est_in_tokens:,}/1e6 * {price_in} + {out_term}")
    else:
        print("  cost ~ est_input_tokens/1e6 * USD_PER_MTOK_IN "
              "+ est_output_tokens/1e6 * USD_PER_MTOK_OUT")
        print("  (pass --usd-per-mtok-in and --usd-per-mtok-out to evaluate it; "
              "est_output_tokens is not estimated by this dry-run)")
    if any(p is None for p in (price_in, price_out)):
        print("  cost: NOT COMPUTED (prices not supplied)")
    else:
        print(f"  input-term cost alone: ${est_in_tokens / 1e6 * price_in:.2f} "
              f"(output term not estimated)")
    print("command that WOULD run the re-extraction (do not run without the "
          "owner's ticked box):")
    print("  python pipeline/extract/run_calibration.py --set <user-set-file> "
          "--models " + str(model) + " --max-tokens 64000")
    print("  (with the locked verification prompt established first - see the "
          "sha_status line above; constraint 6 forbids an unpinned prompt on a "
          "reported signal)")
    return 0


def count_signal_users(signal: str, kind: str) -> dict:
    counters = collections.Counter()
    users: dict[str, collections.Counter] = {}
    for _platform, path in SOURCES:
        if not Path(path).is_dir():
            continue
        for rec in load_dir_safe(path, counters):
            if rec["identity_scope"] != "durable":
                continue
            entries = matching_entries(rec, signal, kind)
            if not entries:
                continue
            classes = {four_class(e["outcome_class"]) for e in entries}
            stated = classes & {"positive", "negative", "neutral"}
            if not stated:
                continue
            user_cls = stated.pop() if len(stated) == 1 else "indeterminate"
            users.setdefault(rec["user_hash"], collections.Counter())[user_cls] += 1
    return users


def matching_entries(rec: dict, signal: str, kind: str):
    if kind == "family":
        members = FAMILIES[signal]
        return [e for e in rec["interventions"] if e["key"] in members]
    return [e for e in rec["interventions"] if e["key"] == signal]


if __name__ == "__main__":
    sys.exit(main())
