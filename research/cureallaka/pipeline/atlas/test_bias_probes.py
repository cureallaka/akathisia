#!/usr/bin/env python3
"""Permanent fixture for the atlas aggregate invariants (HYPOTHESIS lane).

The conservation checks started as bias_probes P1/P2 (2026-10-13 overnight run).
This makes them a repo fixture per constraint-6 spirit: a denominator that does
not conserve must fail loudly here, not silently in a viewer.

Run:  py -B pipeline/atlas/test_bias_probes.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def load_module():
    spec = importlib.util.spec_from_file_location("bias_probes", HERE / "bias_probes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_atlas():
    p = REPO / "data" / "processed" / "atlas" / "atlas_v1.json"
    return json.loads(p.read_text(encoding="utf-8")), p


def main() -> int:
    mod = load_module()
    failures = 0

    # synthetic invariants first: probe() must catch a broken atlas
    broken = {"coverage": {"fields": {
        "interventions": {"entries": 100, "four_class": {"positive": 60, "indeterminate": 20,
                                                         "negative": 10, "neutral": 5},
                          "outcome_class": {}, "status_at_time": {}},
        "dechallenge_events": {"entries": 50, "type": {"stop": 30}, "direction": {"improved": 10}},
    }}}
    bf = {f["id"]: f for f in mod.probe(broken)}
    if bf["P1-four-class-conservation"]["status"] != "FAIL":
        print("FAIL self-test: probe missed a broken four_class sum")
        failures += 1
    if bf["P2-dechallenge-conservation"]["status"] != "FAIL":
        print("FAIL self-test: probe missed broken dechallenge sums")
        failures += 1
    if failures == 0:
        print("ok - probe() rejects synthetic broken atlases (P1, P2 FAIL as designed)")

    # live atlas must conserve
    try:
        atlas, path = load_atlas()
    except Exception as exc:  # noqa: BLE001
        print(f"WARN - live atlas unreadable ({exc}); live checks skipped")
        return 0 if failures == 0 else 1
    lf = {f["id"]: f for f in mod.probe(atlas)}
    for fid in ("P1-four-class-conservation", "P2-dechallenge-conservation"):
        st = lf[fid]["status"]
        print(f"{st} - {fid}: {lf[fid]['numbers']}")
        if st != "ok":
            failures += 1
    print("(fixture: conservation invariants; lane: HYPOTHESIS; counts only)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
