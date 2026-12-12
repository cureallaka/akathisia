"""The R3d gate (HANDOFF-2026-10-08 P5, T4; registry/r3-slice-v3.json `gate`: gate-v2.json R3 clearance with seat S).
No model call here; the panel runs through tools/panel/panel-p3d.mjs --name r3d-judging.

    py -B discovery/mechmap/tools/r3d_gate.py items [--fetch] [--check]  # work/items/r3d-judging.jsonl + runs/P3D/r3-judging/items.jsonl
    py -B discovery/mechmap/tools/r3d_gate.py gate [--check]             # store/r3d/gate.jsonl

Items: every FINDING statement store/r3d holds and store/r3c does not, in P5's order: group 1 (ADAPTS_UP or
ADAPTS_DOWN, a withdrawal state, or a stated reversal), group 2 (neither end a drug), group 3 (the rest), each group in
stmt_id order (tools/r3c_gate.py group_of, unchanged). Slots as P3c's (tools/r3b_gate.py Render2 over store/r3d's
entities: TITLE; TEXT = title and abstract; […]). A
`:p` statement is rendered from its own record, so it shows its own place (its part as written among the names); a
`:c` copy shows its own construct. No STATEMENT may show a ChEMBL id (checked).
gate.jsonl: one row per store/r3d statement, in stmt_id order: a store/r3c statement carries its store/r3c row
unchanged; a new one is NOT_JUDGED (PROPOSAL), CLEARED / NOT_CLEARED with the problem codes (source P3D), or
NOT_JUDGED (CAP: the run stopped at its $8 sub-cap first; NOT_REACHED: it stopped for another reason or did not run).
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3d  # noqa: E402
import passb  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3c_gate as rcg  # noqa: E402
import r3c_store as rcs  # noqa: E402
import r3d_store as rds  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3D = os.path.join(MM, "runs", "P3D")
RUN_DIR = os.path.join(RUNS_P3D, "r3-judging")
ITEMS = os.path.join(it.ITEMS, "r3d-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
GATE = os.path.join(rds.STORE_R3D, "gate.jsonl")
GATE_R3C = rcg.GATE
TASK = rbg.TASK
group_of = rcg.group_of


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("r3d:" + stmt_id).encode("utf-8")).hexdigest()[:12]
    return "R3D-" + h + ("-" + ctype if ctype else "")


def judging_order(rows, held):
    """P5: FINDING statements store/r3c does not hold, groups 1-3, each in stmt_id order."""
    f = [r for r in rows if r["labels"]["claim_type"] == "FINDING" and r["stmt_id"] not in held]
    return sorted(f, key=lambda r: (group_of(r), r["stmt_id"]))


def load_context(online=False):
    net_p3d.install()
    net.set_offline(not online)
    rows = rs.read_jsonl(os.path.join(rds.WORK_R3D, "statements.jsonl"))
    recs = {}
    for sel_path in (os.path.join(rs.RUNS, "selection.json"), rcs.SEL_C):
        sel = rs.read_json(sel_path)
        recs.update(passb.pubmed_records([p for q in sel["order"] for p in sel["queries"][q]["pmids"]], {}))
    ents_r3d = {e["id"]: e for e in rs.read_jsonl(os.path.join(rds.STORE_R3D, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    rcs.seed_names_files()
    nmx = nm.Names(ents_v3, guard_file=os.path.join(rcs.WORK_P3C, "guard-names.json"),
                   uniprot_file=os.path.join(rcs.WORK_P3C, "uniprot-names.json"))
    mentions = {m["stmt_id"]: m for m in rs.read_jsonl(os.path.join(rds.WORK_R3D, "mentions.jsonl"))}
    held = {r["stmt_id"] for r in rs.read_jsonl(os.path.join(rcs.STORE_R3C, "statements-b.jsonl"))}
    return rows, recs, ents_r3d, nmx, mentions, held


def render_rows(order, recs, render, mentions, group=True):
    names = set()
    for r in order:
        names |= render.guard_names(r, rg.text_of(recs.get(r["evidence"]["pmid"]) or {}))
    render.nmx.prefetch_guard(names)
    items, tracked = [], []
    for r in order:
        rec = recs.get(r["evidence"]["pmid"]) or {}
        text = rg.text_of(rec)
        render.set_mentions(r, mentions.get(r["stmt_id"]))
        iid = item_id(r["stmt_id"])
        st = render.statement(r, text)
        if rcg.CHEMBL_ID.search(st):
            raise ValueError(f"{iid}: the rendering shows a ChEMBL id")
        row = {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"]}
        if group:
            row["group"] = group_of(r)
        items.append(dict(row, task=TASK, slots={"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": st}))
        tracked.append(row)
    return items, tracked


def gate_rows(r3d_proj, r3c_gate, tracked, verdicts, status):
    """store/r3d/gate.jsonl rows (module docstring), in stmt_id order."""
    old = {g["stmt_id"]: g for g in r3c_gate}
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {t["stmt_id"]: t["item_id"] for t in tracked}
    out = []
    for r in sorted(r3d_proj, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if sid in old:
            out.append(dict(old[sid]))
            continue
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "source": "P3D", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(sid))
        if v is None:
            out.append({"stmt_id": sid, "source": "P3D", "outcome": "NOT_JUDGED",
                        "reason": "CAP" if status == "CAP_REACHED" else "NOT_REACHED", "problems": None})
            continue
        out.append({"stmt_id": sid, "source": "P3D", "outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                    "verdicts": rcg._verdicts_triple(v)})
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        rows, recs, ents, nmx, mentions, held = load_context("--fetch" in a)
        try:
            items, tracked = render_rows(judging_order(rows, held), recs, rbg.Render2(ents, nmx), mentions)
        finally:
            nmx.save()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked))]
        if "--check" in a:
            ok = rcg._pairs_ok(pairs)
            print("r3d items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        g = {k: sum(1 for x in tracked if x["group"] == k) for k in (1, 2, 3)}
        print("r3d-judging items", len(items), "groups", json.dumps(g), "requests", json.dumps(net_p3d.counts()))
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(rds.STORE_R3D, "statements-b.jsonl"))
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = rs.read_jsonl(vp) if os.path.exists(vp) else []
        rows = gate_rows(proj, rs.read_jsonl(GATE_R3C), tracked, verdicts, rcg.run_status(RUN_DIR))
        txt = it.file_text(rows)
        if "--check" in a:
            ok = rcg._pairs_ok([(GATE, txt)])
            print("r3d gate.jsonl --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(GATE, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        c = {}
        for r in rows:
            k = f"{r['source']}:{r['outcome']}" + (":" + r["reason"] if r.get("reason") else "")
            c[k] = c.get(k, 0) + 1
        print("gate.jsonl", len(rows), json.dumps(dict(sorted(c.items()))))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
