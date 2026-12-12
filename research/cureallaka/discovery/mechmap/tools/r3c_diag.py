"""The R3c specificity diagnostic (HANDOFF-2026-10-07b P8, T5; registry/r3-slice-v2.json `diagnostic`: va-v6.json's
R3 specificity diagnostic, seed 20261073). No model call here; J1 and J2 judge, with seat S on J2's content-filter
abstentions, through tools/panel/panel-p3c.mjs --name r3c-diagnostic. A diagnostic, never a gate.

    py -B discovery/mechmap/tools/r3c_diag.py items [--fetch] [--check]  # work/items/r3c-diagnostic.jsonl + runs/P3C/r3-diagnostic/items.jsonl
    py -B discovery/mechmap/tools/r3c_diag.py report [--check]           # runs/P3C/r3-diagnostic/summary.json

Draw (tools/r3b_diag.py draw, unchanged, with seed 20261073): the statements store/r3c/gate.jsonl marks CLEARED with
source P3C (new in store/r3c), sorted by stmt_id, shuffled with the seed; for each type in the order PLACE, STATE, SIGN,
ENT the walk takes the first statements the corruption applies to, from PMIDs not yet used, until 6 (24 items, distinct
PMIDs; fewer is reported as drawn). A SIGN corruption is drawn only from statements with polarity SUPPORTS. Items render
as P6 does (tools/r3b_gate.py Render2 over store/r3c's entities) with the corrupted record. Report: per type, the items
judged and the fraction not cleared.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net_p3c  # noqa: E402
import r3_diag as rd  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_diag as rbd  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3c_gate as rcg  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(rcg.RUNS_P3C, "r3-diagnostic")
ITEMS = os.path.join(it.ITEMS, "r3c-diagnostic.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
SUMMARY = os.path.join(RUN_DIR, "summary.json")
TYPES = rd.TYPES
SEED = 20261073


def newly_cleared(rows, gate):
    g = {x["stmt_id"]: x for x in gate}
    return [r for r in rows if (g.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED" and (g.get(r["stmt_id"]) or {}).get("source") == "P3C"]


def summary(tracked, verdicts):
    by = {v["item_id"]: v for v in verdicts}
    per = {}
    for t in TYPES:
        xs = [x for x in tracked if x["type"] == t]
        judged = [by[x["item_id"]] for x in xs if x["item_id"] in by]
        nc = sum(1 for v in judged if v["final_state"] != "CLEARED")
        per[t] = {"drawn": len(xs), "judged": len(judged), "not_cleared": nc,
                  "fraction_not_cleared": round(nc / len(judged), 4) if judged else None}
    return {"schema": "mechmap/p3c/r3-diagnostic/v1", "note": "a diagnostic, never a gate (va-v6.json)", "seed": SEED,
            "per_type": per, "items": len(tracked), "judged": sum(p["judged"] for p in per.values())}


def main():
    a = sys.argv[1:]
    if f"seed {SEED}" not in load_registry("r3-slice-v2.json")["diagnostic"]:
        sys.exit(f"r3-slice-v2.json diagnostic does not name seed {SEED}")
    if a[:1] == ["report"]:
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        doc = summary(tracked, rs.read_jsonl(vp) if os.path.exists(vp) else [])
        txt = json.dumps(doc, indent=1, sort_keys=True) + "\n"
        if "--check" in a:
            ok = os.path.exists(SUMMARY) and open(SUMMARY, encoding="utf-8").read().replace("\r\n", "\n") == txt
            print("r3c-diagnostic summary --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(SUMMARY, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print(json.dumps(doc["per_type"]))
        return
    if a[:1] != ["items"]:
        sys.exit(__doc__)
    rows, recs, ents, nmx, mentions, _held = rcg.load_context("--fetch" in a)
    cleared = newly_cleared(rows, rs.read_jsonl(rcg.GATE))
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    texts = {p: rg.text_of(rec) for p, rec in recs.items()}
    try:
        places, pb, kind_of = rd.pools(nmx, ents_v3, ok_ids)
        drawn = rbd.draw(cleared, texts, places, pb, kind_of, SEED)
        extra = set()
        for _, _, c in drawn:
            for k in ("subject", "object"):
                eid = c[k]["id"]
                for p in (rs.parse_var(eid)[:2] if eid.startswith("var:") else (eid,)):
                    if p not in ents:
                        extra.add(p)
        if extra:
            sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
            for row in rs.entity_rows(extra, ents_v3, sl, rdreg):
                ents[row["id"]] = row
        render = rbg.Render2(ents, nmx)
        names = set()
        for _, _, c in drawn:
            names |= render.guard_names(c, texts.get(c["evidence"]["pmid"], ""))
        nmx.prefetch_guard(names)
        items, tracked = [], []
        for ctype, r, c in drawn:
            pm = r["evidence"]["pmid"]
            rec = recs.get(pm) or {}
            render.set_mentions(r, mentions.get(r["stmt_id"]))
            iid = rcg.item_id(r["stmt_id"], ctype)
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "task": rcg.TASK,
                          "slots": {"TITLE": rec.get("title") or "", "TEXT": texts.get(pm, ""),
                                    "STATEMENT": render.statement(c, texts.get(pm, ""))}})
            tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "corrupted": rd.diff(r, c),
                            "polarity": r["polarity"]})
    finally:
        nmx.save()
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                 for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
        print("r3c-diagnostic items --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    it.dump_jsonl(ITEMS, items)
    it.dump_jsonl(TRACKED_ITEMS, tracked)
    by = dict(collections.Counter(x["type"] for x in tracked))
    print("r3c-diagnostic items", len(items), json.dumps({t: by.get(t, 0) for t in TYPES}), "cleared new statements",
          len(cleared), "requests", net_p3c.counts())


if __name__ == "__main__":
    main()
