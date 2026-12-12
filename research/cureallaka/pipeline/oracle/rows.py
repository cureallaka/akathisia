#!/usr/bin/env python3
"""The oracle's only data access: features.build_rows() + classifier labels.

Every row is a features.profile_row() dict (text-free by construction) plus
`named` (identity_scope == "durable"), `label` and `pattern` joined in memory
from data/processed/phenotype/user_patterns.json. `user_hash` stays on the
row for that join and never leaves this process: the engine emits counts.
"""

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import MODEL_SUFFIX  # noqa: E402
from pipeline.atlas.features import (  # noqa: E402
    PARAMS_VERSION, build_rows, vocabulary_hash)

PATTERNS_PATH = REPO_ROOT / "data" / "processed" / "phenotype" / "user_patterns.json"


def _labels():
    payload = json.loads(PATTERNS_PATH.read_text(encoding="utf-8"))
    table = {u["user_hash"]: (u["released_label"], u["pattern"]) for u in payload["users"]}
    return table, payload.get("meta", {})


def oracle_rows():
    rows = build_rows()
    table, _ = _labels()
    for r in rows:
        r["named"] = r.get("identity_scope") == "durable"
        r["label"], r["pattern"] = table.get(r.get("user_hash"), (None, None))
    return rows


def data_meta(rows):
    """The `data` block of corpus-result/v1 (counts and version ids only)."""
    _, meta = _labels()
    return {
        "profiles_loaded": len(rows),
        "named_users": sum(1 for r in rows if r["named"]),
        "extractor_precedence": list(MODEL_SUFFIX),
        "features_params_version": PARAMS_VERSION,
        "features_vocabulary_hash": vocabulary_hash(),
        "labels_meta_commit": meta.get("git_commit"),
    }
