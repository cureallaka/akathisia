"""The R3b specificity diagnostic v2 (HANDOFF-2026-10-06d P8, T5; registry/va-v6.json `r3_specificity_diagnostic`). No
model call here; J1 and J2 judge, with seat S on J2's content-filter abstentions, through tools/panel/panel-p3b.mjs
--name r3b-diagnostic. A diagnostic, never a gate.

    py -B discovery/mechmap/tools/r3b_diag.py items [--fetch] [--check]  # work/items/r3b-diagnostic.jsonl + runs/P3B/r3-diagnostic/items.jsonl

Draw: the statements store/r3b/gate.jsonl marks CLEARED with source P3B (new in store/r3b, not carried over from
store/r3), sorted by stmt_id, shuffled with va-v6's seed (20261062); for each type in the order PLACE, STATE, SIGN,
ENT the walk takes the first statements the corruption applies to, from PMIDs not yet used, until 6 (24 items,
distinct PMIDs; fewer is reported as drawn). The corruptions are va-v5's (tools/r3_diag.py, unchanged), except that a
SIGN corruption is drawn only from statements with polarity SUPPORTS (va-v6 sign_rule). Items render as P7 does
(tools/r3b_gate.py Render2) with the corrupted record.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import r3_diag as rd  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3b_store as rbs  # noqa: E402
import net_p3b  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(rbs.RUNS_P3B, "r3-diagnostic")
ITEMS = os.path.join(it.ITEMS, "r3b-diagnostic.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
TYPES = rd.TYPES


def corrupt_sign_v6(r):
    """va-v6 sign_rule: SUPPORTS statements only."""
    return rd.corrupt_sign(r) if r.get("polarity") == "SUPPORTS" else None


def draw(cleared_rows, texts, places, pools_by_kind, kind_of, seed, n_per_type=6):
    """[(type, original record, corrupted record)] (module docstring; r3_diag.draw with the v6 SIGN rule)."""
    order = sorted(cleared_rows, key=lambda r: r["stmt_id"])
    random.Random(seed).shuffle(order)
    used, out = set(), []
    for ctype in TYPES:
        n = 0
        for r in order:
            if n == n_per_type:
                break
            pm = r["evidence"]["pmid"]
            if pm in used:
                continue
            text = texts.get(pm, "")
            if ctype == "PLACE":
                c = rd.corrupt_place(r, text, places, seed)
            elif ctype == "STATE":
                c = rd.corrupt_state(r)
            elif ctype == "SIGN":
                c = corrupt_sign_v6(r)
            else:
                c = rd.corrupt_ent(r, text, pools_by_kind, kind_of, seed)
            if c is None:
                continue
            out.append((ctype, r, c))
            used.add(pm)
            n += 1
    return out


def main():
    a = sys.argv[1:]
    if a[:1] != ["items"]:
        sys.exit(__doc__)
    va = load_registry("va-v6.json")["r3_specificity_diagnostic"]
    rows, recs, ents, nmx, mentions, carried = rbg.load_context("--fetch" in a)
    gate = {g["stmt_id"]: g for g in rs.read_jsonl(rbg.GATE)}
    cleared = [r for r in rows if (gate.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED"
               and (gate.get(r["stmt_id"]) or {}).get("source") == "P3B"]
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    texts = {p: rg.text_of(rec) for p, rec in recs.items()}
    try:
        places, pb, kind_of = rd.pools(nmx, ents_v3, ok_ids)
        drawn = draw(cleared, texts, places, pb, kind_of, va["seed"])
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
            iid = rbg.item_id(r["stmt_id"], ctype)
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "task": rbg.TASK,
                          "slots": {"TITLE": rec.get("title") or "", "TEXT": texts.get(pm, ""),
                                    "STATEMENT": render.statement(c, texts.get(pm, ""))}})
            tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "corrupted": rd.diff(r, c),
                            "polarity": r["polarity"]})
    finally:
        nmx.save()
    if "--check" in a:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                 for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
        print("r3b-diagnostic items --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    it.dump_jsonl(ITEMS, items)
    it.dump_jsonl(TRACKED_ITEMS, tracked)
    by = {t: sum(1 for x in tracked if x["type"] == t) for t in TYPES}
    print("r3b-diagnostic items", len(items), json.dumps(by), "cleared new statements", len(cleared),
          "requests", net_p3b.counts())


if __name__ == "__main__":
    main()
