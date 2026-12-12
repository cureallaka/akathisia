#!/usr/bin/env python3
"""Compare descriptors edge stability between two atlas builds (HYPOTHESIS lane).

Usage: py -B pipeline/atlas/compare_bootstrap.py <atlasA.json> <atlasB.json>

Reports, for the descriptors block only: per-bucket count deltas, edge-set
changes, and stability reclassifications (stable<->unstable) between builds.
Counts only; no ranking; not evidence.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def edges_by_bucket(block):
    out = {}
    for section in ("symptoms", "predispositions"):
        d = (block or {}).get(section, {}) or {}
        e = d.get("elasso_edges", []) or []
        out[section] = {(x.get("a"), x.get("b")): x for x in e if isinstance(x, dict)}
    return out


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    a, b = load(argv[1]), load(argv[2])
    da, db = a.get("descriptors", {}), b.get("descriptors", {})
    print(f"A = {argv[1]}  (bootstrap_reps={da.get('bootstrap_reps')}, generated {a.get('meta', {}).get('generated_at_utc')})")
    print(f"B = {argv[2]}  (bootstrap_reps={db.get('bootstrap_reps')}, generated {b.get('meta', {}).get('generated_at_utc')})")
    ea, eb = edges_by_bucket(da), edges_by_bucket(db)
    for section in ("symptoms", "predispositions"):
        ka, kb = set(ea[section]), set(eb[section])
        print(f"\n[{section}] edges A={len(ka)} B={len(kb)} | added={len(kb - ka)} removed={len(ka - kb)}")
        # knife-edge set diff (field exists only in R3+ atlases; guard for older builds)
        knife_a = {k for k, e in ea[section].items() if e.get("knife_edge")}
        knife_b = {k for k, e in eb[section].items() if e.get("knife_edge")}
        if knife_a or knife_b:
            left = knife_a - knife_b
            entered = knife_b - knife_a
            print(f"  knife_edge: A={len(knife_a)} B={len(knife_b)} | left={len(left)} entered={len(entered)}")
            for k in sorted(left):
                print(f"    left band:  {k[0]} <-> {k[1]} (A margin {ea[section][k].get('margin')}, B {eb[section].get(k, {}).get('margin') if eb[section].get(k) else 'n/a'})")
            for k in sorted(entered):
                print(f"    entered:    {k[0]} <-> {k[1]} (A margin {ea[section].get(k, {}).get('margin') if ea[section].get(k) else 'n/a'}, B margin {eb[section][k].get('margin')})")
        reclass = []
        for key in ka & kb:
            sa, sb = ea[section][key].get("stable"), eb[section][key].get("stable")
            if sa != sb:
                reclass.append((key, sa, sb, ea[section][key].get("stability"), eb[section][key].get("stability")))
        print(f"  reclassified: {len(reclass)}")
        for (x, y), sa, sb, wa, wb in reclass[:25]:
            print(f"    {x} <-> {y}: stable {sa} -> {sb}  (stability {wa} -> {wb})")
        # largest stability movements among keys present in both
        moved = []
        for key in ka & kb:
            wa_, wb_ = ea[section][key].get("stability"), eb[section][key].get("stability")
            if isinstance(wa_, (int, float)) and isinstance(wb_, (int, float)) and abs(wb_ - wa_) >= 0.05:
                moved.append((abs(wb_ - wa_), key, wa_, wb_))
        moved.sort(reverse=True)
        print(f"  |delta stability| >= 0.05: {len(moved)} (top 10):")
        for d, (x, y), wa, wb in moved[:10]:
            print(f"    {x} <-> {y}: {wa} -> {wb} (|d|={round(d, 3)})")
    # descriptor count conservation
    for section in ("symptoms", "predispositions"):
        ca = ((da.get(section, {}) or {}).get("named_users_per_bucket", {}) or {})
        cb = ((db.get(section, {}) or {}).get("named_users_per_bucket", {}) or {})
        if isinstance(ca, dict) and isinstance(cb, dict):
            ka, kb = set(ca), set(cb)
            diffs = {k: (ca.get(k), cb.get(k)) for k in ka | kb if ca.get(k) != cb.get(k)}
            print(f"\n[{section}] bucket entries A={len(ka)} B={len(kb)}; value diffs: {len(diffs)}")
            for k, (va, vb) in list(diffs.items())[:10]:
                print(f"    {k}: {va} -> {vb}")

    # matrix runs: key sets, base rates, per-cell deltas on shared runs
    ma = (a.get("matrix", {}) or {}).get("runs", {}) or {}
    mb = (b.get("matrix", {}) or {}).get("runs", {}) or {}
    ra, rb = set(ma), set(mb)
    if ra or rb:
        print(f"\n[matrix] runs A={sorted(ra)} B={sorted(rb)}")
        if rb - ra:
            print(f"  runs added in B: {sorted(rb - ra)}")
        if ra - rb:
            print(f"  runs removed in B: {sorted(ra - rb)}")
        for run in sorted(ra & rb):
            ba = ma[run].get("base_rate_four_class", {})
            bb = mb[run].get("base_rate_four_class", {})
            if ba != bb:
                print(f"  base_rate[{run}]: {ba} -> {bb}")
        # row-set invariance check inside a shared run
        for run in sorted(ra & rb):
            ca_, cb_ = set((ma[run].get("cells", {}) or {})), set((mb[run].get("cells", {}) or {}))
            if ca_ != cb_:
                print(f"  [matrix:{run}] row-set changed: +{len(cb_ - ca_)} / -{len(ca_ - cb_)}")
        # four-class deltas for newly added runs vs the all run of the same atlas
        if "all" in mb:
            all_cells = (mb["all"].get("cells", {}) or {})
            for run in sorted(rb - ra):
                cells = (mb[run].get("cells", {}) or {})
                sample = []
                for key, strata in cells.items():
                    cell = strata.get("ALL_NAMED") or (next(iter(strata.values())) if strata else None)
                    acell = ((all_cells.get(key) or {}).get("ALL_NAMED")
                             or (next(iter((all_cells.get(key) or {}).values()), None) if all_cells.get(key) else None))
                    if isinstance(cell, dict) and isinstance(acell, dict) and cell.get("named_users"):
                        sample.append((key, cell.get("named_users"), acell.get("named_users"),
                                       cell.get("positive"), acell.get("positive")))
                sample.sort(key=lambda t: -(t[1] or 0))
                print(f"  [{run}] rows={len(cells)}; top rows named_users (run vs all-run):")
                for key, n, an, p, ap in sample[:8]:
                    print(f"    {key}: {n} vs {an} | positive {p} vs {ap}")
    print("\n(lane: HYPOTHESIS; counts only; not evidence)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
