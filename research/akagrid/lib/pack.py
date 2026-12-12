"""Pack format shared by tools/pack_profiles.py (writer) and every job (reader).

A pack is a directory: `part-NNN.jsonl.gz` shards plus `manifest.json`. Each
shard line is one user document:

    {"user_hash": "…16 hex…", "platform": "facebook"|"reddit", "file": "<hash>.json",
     "sha256": "<sha256 of the file bytes>", "bytes": N, "n_items": N,
     "text": "<the file's contents, verbatim>"}

`text` is the step-0 file byte-for-byte (UTF-8), because cureallaka's runner
sends the file's own bytes as the user message and a benchmark must send
exactly the same thing. Parse it when you need structure.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path


def read_pack(path: str | Path, limit: int = 0) -> list[dict]:
    """Read one shard (…jsonl.gz) or a pack directory (all shards, in order)."""
    p = Path(path)
    shards = sorted(p.glob("part-*.jsonl.gz")) if p.is_dir() else [p]
    if not shards:
        raise SystemExit(f"no shards found at {p}")
    rows: list[dict] = []
    for shard in shards:
        with gzip.open(shard, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rows.append(json.loads(line))
                if limit and len(rows) >= limit:
                    return rows
    return rows


def pack_manifest(path: str | Path) -> dict | None:
    p = Path(path)
    m = (p if p.is_dir() else p.parent) / "manifest.json"
    return json.loads(m.read_text(encoding="utf-8")) if m.exists() else None
