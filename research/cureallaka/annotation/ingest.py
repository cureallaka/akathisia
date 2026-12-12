#!/usr/bin/env python3
"""Ingest an exported adjudication CSV.

    python annotation/ingest.py <exported.csv>

Validates the columns and the allowed values (exactly annotation/GUIDELINES.md's),
then writes:
  - the full CSV to annotation/adjudications/private/<annotator>-<date>.csv
    (GITIGNORED — rows may carry <=4-word fragments, GUIDELINES rule 4);
  - a tracked counts-only summary to
    annotation/adjudications/summary-<annotator_id>-<date>.json
    (per field: n adjudicated, n agreeing with the extraction, n disagreeing,
    n unknown) — NO hashes, NO text.

Agreement is computed against the loader-shaped extraction (render_kit's
render_extracted shape), enum to enum:
  outcome_class: extraction four_class in {positive, negative, neutral} matches
    the annotation; 'indeterminate'/'INSUFFICIENT' annotations count as unknown.
  causative_agent_status_at_time: direct enum match; 'unknown'/'INSUFFICIENT'
    annotations count as unknown.
  confounded_by_dechallenge: 'true'/'false' vs the entry's confounded flag
    (agreeing if ANY intervention entry carries that flag value).
  dechallenge_direction: 'worsened'/'improved'/'unchanged' vs any dechallenge
    entry's direction; 'not_stated'/'INSUFFICIENT' annotations count as unknown.
If the annotator's user_hash is not in the loader index at all, the row counts
as adjudicated but not comparable (reported separately, no text emitted). If the
profile has no extracted entry for that field (e.g. no intervention entry, so no
status or confounded flag), the row counts as n_no_extracted_entry, not as a
disagreement.
"""

from __future__ import annotations

import collections
import csv
import datetime
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

COLUMNS = ["user_hash", "field", "value", "confidence",
           "basis_fragment_or_paraphrase", "annotator_id", "notes"]

ALLOWED = {
    "outcome_class": {"positive", "negative", "neutral", "indeterminate", "INSUFFICIENT"},
    "causative_agent_status_at_time": {"ongoing", "tapering", "stopped", "unknown", "INSUFFICIENT"},
    "confounded_by_dechallenge": {"true", "false", "INSUFFICIENT"},
    "dechallenge_direction": {"worsened", "improved", "unchanged", "not_stated", "INSUFFICIENT"},
}
CONFIDENCES = {"high", "medium", "low", "not_rated", ""}
# 16 lowercase hex chars = a user_hash shape; anything else in user_hash is an error.
HASH_RE = re.compile(r"^[0-9a-f]{16}$")

ADJ_DIR = REPO_ROOT / "annotation" / "adjudications"


def load_extraction() -> dict[str, dict]:
    """user_hash -> {field: extracted enum(s)} via the sanctioned loader."""
    import collections

    from pipeline.aggregate.aggregate import MODEL_SUFFIXES
    from pipeline.aggregate.load_profiles import load_dir

    idx: dict[str, dict] = {}
    counters = collections.Counter()
    for _platform, path in (
            ("facebook", REPO_ROOT / "data" / "processed" / "profiles_calibration"),
            ("reddit", REPO_ROOT / "data" / "processed" / "reddit" / "profiles_calibration")):
        if not path.is_dir():
            continue
        for rec in load_dir(path, MODEL_SUFFIXES, counters):
            idx[rec["user_hash"]] = {
                "outcome_class": [e["outcome_class"] for e in rec["interventions"]],
                "causative_agent_status_at_time": [
                    e["status_at_time"] for e in rec["interventions"]],
                "confounded_by_dechallenge": [
                    e["confounded"] for e in rec["interventions"]],
                "dechallenge_direction": [
                    e["direction"] for e in rec["dechallenges"]],
            }
    return idx


def four_class(outcome: str) -> str:
    """A raw loader outcome enum -> constraint 2's four classes (the pipeline's
    own mapping), so outcome_class can be compared with the annotation."""
    from pipeline.aggregate.aggregate import four_class as fc
    return fc(outcome)


def agrees(field: str, value: str, extracted: dict) -> bool | None:
    """True/False for comparable, None when the annotation is unknown-shaped.

    The extraction lists hold RAW loader enums (e.g. significantly_improved);
    the annotation holds GUIDELINES' vocabulary. outcome_class is compared after
    mapping the raw enums through four_class() (the module docstring's rule);
    the other three fields share one vocabulary and compare directly.
    """
    vals = extracted.get(field) or []
    if field == "outcome_class":
        if value in ("indeterminate", "INSUFFICIENT", ""):
            return None
        return value in {four_class(v) for v in vals}
    if field == "causative_agent_status_at_time":
        if value in ("unknown", "INSUFFICIENT", ""):
            return None
        return value in vals
    if field == "confounded_by_dechallenge":
        if value in ("INSUFFICIENT", ""):
            return None
        return (value == "true") in vals
    if field == "dechallenge_direction":
        if value in ("not_stated", "INSUFFICIENT", ""):
            return None
        return value in vals
    return None


def validate(rows: list[dict]) -> list[str]:
    errors = []
    for i, row in enumerate(rows, start=2):  # +1 header, +1 1-based
        missing = [c for c in COLUMNS if c not in row]
        if missing:
            errors.append(f"row {i}: missing columns {missing}")
            continue
        if not HASH_RE.match(row["user_hash"] or ""):
            errors.append(f"row {i}: user_hash is not a 16-hex token")
        if row["field"] not in ALLOWED:
            errors.append(f"row {i}: unknown field {row['field']!r}")
        elif row["value"] not in ALLOWED[row["field"]]:
            errors.append(
                f"row {i}: value {row['value']!r} not allowed for "
                f"{row['field']} (allowed: {sorted(ALLOWED[row['field']])})")
        if row["confidence"] not in CONFIDENCES:
            errors.append(f"row {i}: confidence {row['confidence']!r} not in "
                          f"{sorted(CONFIDENCES)}")
        frag = row.get("basis_fragment_or_paraphrase") or ""
        if len(frag.split()) > 6:  # <=4-word verbatim + slack for paraphrase
            errors.append(
                f"row {i}: basis_fragment_or_paraphrase exceeds the "
                f"fragment/paraphrase budget (GUIDELINES rule 4)")
    return errors


def summarise(rows: list[dict], extraction: dict) -> dict:
    per_field = {}
    for field in ALLOWED:
        per_field[field] = collections.Counter()
    unknown_hash = 0
    for row in rows:
        if row["field"] not in ALLOWED:
            continue
        c = per_field[row["field"]]
        c["n_adjudicated"] += 1
        ext = extraction.get(row["user_hash"])
        if ext is None:
            unknown_hash += 1
            c["n_not_comparable"] += 1
            continue
        if not ext.get(row["field"]):
            # nothing extracted for this field (e.g. no intervention entry), so
            # there is no value to agree or disagree with
            c["n_no_extracted_entry"] += 1
            continue
        a = agrees(row["field"], row["value"], ext)
        if a is None:
            c["n_unknown"] += 1
        elif a:
            c["n_agreeing"] += 1
        else:
            c["n_disagreeing"] += 1
    return {
        "per_field": {k: dict(v) for k, v in per_field.items()},
        "rows_not_comparable_no_profile_on_disk": unknown_hash,
    }


def main_checked(src_path: str):
    """Validate + ingest one CSV path. Returns the exit code; outputs go under
    ADJ_DIR (module attribute, so tests can redirect it)."""
    src = Path(src_path)
    if not src.exists():
        print(f"ingest: no such file: {src}", file=sys.stderr)
        return 2
    with src.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            print("ingest: columns must be exactly: " + ", ".join(COLUMNS),
                  file=sys.stderr)
            return 1
        rows = [r for r in reader if any((v or "").strip() for v in r.values())]
    errors = validate(rows)
    if errors:
        for e in errors:
            print("ingest: " + e, file=sys.stderr)
        return 1

    annotators = sorted({r["annotator_id"] or "unattributed" for r in rows})
    if len(annotators) > 1:
        print(f"ingest: more than one annotator_id in one file ({annotators}); "
              f"split per annotator first", file=sys.stderr)
        return 1
    annotator = annotators[0]
    date = datetime.date.today().isoformat()

    ADJ_DIR.mkdir(parents=True, exist_ok=True)
    (ADJ_DIR / "private").mkdir(parents=True, exist_ok=True)
    priv = ADJ_DIR / "private" / f"{annotator}-{date}.csv"
    with priv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    extraction = load_extraction()
    summary = {
        "meta": {
            "lane": "counts only; no hashes, no text (GUIDELINES rule 4; "
                    "constraint 7)",
            "generated": date,
            "annotator_id": annotator,
            "n_rows": len(rows),
            "source_sha_of_note": "the private CSV is gitignored; this summary "
                                  "never carries its contents",
        },
        **summarise(rows, extraction),
    }
    out = ADJ_DIR / f"summary-{annotator}-{date}.json"
    out.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")

    print(f"ingest: {len(rows)} rows OK")
    try:
        priv_rel = priv.relative_to(REPO_ROOT)
        out_rel = out.relative_to(REPO_ROOT)
    except ValueError:  # redirected (tests): paths outside the repo
        priv_rel, out_rel = priv, out
    print(f"ingest: private CSV -> {priv_rel} (gitignored)")
    print(f"ingest: summary -> {out_rel} (tracked, counts only)")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    return main_checked(sys.argv[1])


if __name__ == "__main__":
    sys.exit(main())
