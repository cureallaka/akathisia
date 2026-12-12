"""Readout review v4 and table v4 (HANDOFF-2026-10-08 P3, T3; registry/r3-readouts-v4.json). No model call here; the
panel runs through tools/panel/panel-p3d.mjs --name readout-review-v4 (task readout-review-v2, prompt unchanged: J1 on
every item, J2 on J1's direction answers, seat S on J2's content-filter abstentions; entry as v2).

    py -B discovery/mechmap/tools/readout_v4.py items [--check]     # work/items/readout-review-v4.jsonl + runs/P3D/readout-review/items.jsonl
    py -B discovery/mechmap/tools/readout_v4.py cleared [--check]   # runs/P3D/readouts-v4-cleared.json

Items: the items readout review v3 left NOT_JUDGED at its cap (runs/P3C/readout-review/items.jsonl rows with no verdict
in runs/P3C/readout-review/verdicts.jsonl), in v3's seeded order, with v3's item ids, slots and groups unchanged (the
work rows are copied from work/items/readout-review-v3.jsonl). There must be 100 (runs/P3C/readouts-v3-cleared.json
item_states NOT_JUDGED:CAP). No new phrase is reviewed.
Table v4 (r3-readouts-v4.json `multi_construct`): entry as v2 (tools/readout_v2.py entered). Per normalised phrase, the
constructs entered across reviews v2, v3 and v4 (a construct's direction from the earliest review that entered it):
  one construct            a table row, as v3 (source v1, v2, v3 or v4);
  two or more, own name    the phrase equals (tools/r3b_store.py readout_norm) a construct's own name (the id after
                           'construct:', hyphens as spaces): it maps to that construct only, when that construct is
                           among those entered (a table row, own_name true); otherwise it is listed in own_name_unused
                           and maps to nothing;
  two or more, otherwise   a multi entry: the phrase maps to each construct with its own direction; copies are numbered
                           c1, c2, ... in construct-name order (construct id order).
v1's CLEARED phrases stay table rows (source v1).
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_store as rbs  # noqa: E402
import readout_v2 as rv2  # noqa: E402
import readout_v3 as rv3  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3D = os.path.join(MM, "runs", "P3D")
RUN_DIR = os.path.join(RUNS_P3D, "readout-review")
ITEMS = os.path.join(it.ITEMS, "readout-review-v4.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
CLEARED = os.path.join(RUNS_P3D, "readouts-v4-cleared.json")
V3_WORK_ITEMS = rv3.ITEMS
V3_TRACKED = rv3.TRACKED_ITEMS
V3_VERDICTS = os.path.join(rv3.RUN_DIR, "verdicts.jsonl")
N_REMAINING = 100


def own_name(construct):
    return rbs.readout_norm(construct.split(":", 1)[1].replace("-", " "))


def remaining(v3_tracked, v3_verdicts, v3_work):
    """(work items, tracked rows) of v3 items with no v3 verdict, in v3's order."""
    done = {v["item_id"] for v in v3_verdicts}
    work = {w["item_id"]: w for w in v3_work}
    tracked = [dict(t) for t in v3_tracked if t["item_id"] not in done]
    missing = [t["item_id"] for t in tracked if t["item_id"] not in work]
    if missing:
        raise ValueError(f"{len(missing)} remaining v3 items have no work row")
    return [work[t["item_id"]] for t in tracked], tracked


def table_doc(v1_cleared, per_by_source, state_counts=None, constructs=None):
    """Table v4 (module docstring). per_by_source: [(source, {phrase: {construct: direction}})] in review order."""
    rows = [{"phrase": p, "construct": c, "direction": "SAME_DIRECTION", "source": "v1"}
            for c in sorted(v1_cleared) for p in v1_cleared[c]]
    phrases = sorted({ph for _, per in per_by_source for ph in per})
    multi, own_used, own_unused = [], [], []
    for ph in phrases:
        both = {}
        for src, per in per_by_source:
            for c, d in sorted(per.get(ph, {}).items()):
                both.setdefault(c, (d, src))
        if len(both) == 1:
            (c, (d, s)), = both.items()
            rows.append({"phrase": ph, "construct": c, "direction": d, "source": s})
            continue
        norm = rbs.readout_norm(ph)
        owners = [c for c in (constructs or sorted(both)) if own_name(c) == norm]
        if owners:
            c = owners[0]
            if c in both:
                d, s = both[c]
                rows.append({"phrase": ph, "construct": c, "direction": d, "source": s, "own_name": True})
                own_used.append({"phrase": ph, "construct": c, "entered_for": sorted(both)})
            else:
                own_unused.append({"phrase": ph, "construct": c, "entered_for": sorted(both)})
            continue
        copies = [{"copy": f"c{i}", "construct": c, "direction": both[c][0], "source": both[c][1]}
                  for i, c in enumerate(sorted(both), 1)]
        multi.append({"phrase": ph, "constructs": copies})
    counts = {"table_rows": len(rows), "table_rows_by_source": dict(sorted(collections.Counter(r["source"] for r in rows).items())),
              "multi_phrases": len(multi), "multi_copies": sum(len(m["constructs"]) for m in multi),
              "multi_phrases_by_construct_count": dict(sorted(collections.Counter(str(len(m["constructs"])) for m in multi).items())),
              "multi_copies_by_construct": dict(sorted(collections.Counter(c["construct"] for m in multi for c in m["constructs"]).items())),
              "own_name_used": len(own_used), "own_name_unused": len(own_unused)}
    if state_counts is not None:
        counts["v4_item_states"] = dict(sorted(state_counts.items()))
    return {"schema": "mechmap/p3d/readouts-v4-cleared/v1", "registry": "r3-readouts-v4.json",
            "verdicts": ["runs/P3B/readout-review/verdicts.jsonl", "runs/P3C/readout-review/verdicts.jsonl",
                         "runs/P3D/readout-review/verdicts.jsonl"],
            "table": rows, "multi": multi, "own_name": own_used, "own_name_unused": own_unused, "counts": counts}


def multi_map(doc):
    """normalised phrase -> [(copy, construct, direction)] for multi entries (a key from two entries is left out)."""
    out, bad = {}, set()
    for m in doc.get("multi") or []:
        k = rbs.readout_norm(m["phrase"])
        v = [(c["copy"], c["construct"], c["direction"]) for c in m["constructs"]]
        if k in out and out[k] != v:
            bad.add(k)
        out.setdefault(k, v)
    return {k: v for k, v in out.items() if k not in bad}


def build_cleared(status=None):
    p3b_tr, p3b_ve, _c, _v2c = rv3._p3b()
    v3_tr = it.read_jsonl(V3_TRACKED)
    v3_ve = it.read_jsonl(V3_VERDICTS)
    v4_tr = it.read_jsonl(TRACKED_ITEMS)
    vp = os.path.join(RUN_DIR, "verdicts.jsonl")
    v4_ve = it.read_jsonl(vp) if os.path.exists(vp) else []
    per2, _ = rv3.entered_pairs(p3b_tr, p3b_ve)
    per3, _ = rv3.entered_pairs([t for t in v3_tr if t["item_id"] in {v["item_id"] for v in v3_ve}], v3_ve)
    per4, st4 = rv3.entered_pairs(v4_tr, v4_ve)
    status = status or (rs.read_json(os.path.join(RUN_DIR, "run.json")) or {}).get("status")
    if status == "CAP_REACHED" and st4.get("NOT_JUDGED:NOT_REACHED"):
        st4["NOT_JUDGED:CAP"] += st4.pop("NOT_JUDGED:NOT_REACHED")
    doc = table_doc(rs.cleared_readouts(), [("v2", per2), ("v3", per3), ("v4", per4)], st4, rv3.constructs_order())
    doc["counts"]["v4_items"] = len(v4_tr)
    doc["counts"]["v4_pairs_entered"] = sum(len(v) for v in per4.values())
    doc["counts"]["j2_calls"] = sum(1 for v in v4_ve if v.get("j2"))
    doc["counts"]["s_calls"] = sum(1 for v in v4_ve if v.get("s"))
    return doc


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        work, tracked = remaining(it.read_jsonl(V3_TRACKED), it.read_jsonl(V3_VERDICTS), it.read_jsonl(V3_WORK_ITEMS))
        if len(tracked) != N_REMAINING:
            sys.exit(f"{len(tracked)} remaining v3 items, not {N_REMAINING}")
        pairs = [(ITEMS, it.file_text(work)), (TRACKED_ITEMS, it.file_text(tracked))]
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
            print("readout-review-v4 items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        g = collections.Counter(t.get("group") for t in tracked)
        print("readout-review-v4 items", len(work), "phrases", len({t["phrase"] for t in tracked}),
              "by group", json.dumps({str(k): v for k, v in sorted(g.items(), key=lambda x: str(x[0]))}))
        return
    if a[:1] == ["cleared"]:
        doc = build_cleared()
        rv3._write_or_check(CLEARED, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", "--check" in a,
                            "readouts-v4-cleared")
        print(json.dumps(doc["counts"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
