#!/usr/bin/env python3
"""_find_models.py — list OpenRouter model ids matching a pattern (public API).
Utility for picking the cheap-tier extractor id. Prints id + context length only."""
import json
import re
import sys
import urllib.request

pat = sys.argv[1] if len(sys.argv) > 1 else "gemini"
req = urllib.request.Request("https://openrouter.ai/api/v1/models", headers={"User-Agent": "akagen-model-lookup"})
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.loads(r.read().decode("utf-8"))
hits = []
for m in data.get("data", []):
    mid = m.get("id", "")
    if re.search(pat, mid, re.I):
        hits.append({"id": mid, "context": m.get("context_length"),
                     "prompt": m.get("pricing", {}).get("prompt"),
                     "completion": m.get("pricing", {}).get("completion")})
for h in sorted(hits, key=lambda x: x["id"]):
    print(h["id"], "| ctx", h["context"], "| in $", h["prompt"], "| out $", h["completion"])
print("total matches:", len(hits))
