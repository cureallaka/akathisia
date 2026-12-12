"""The R3f gate (HANDOFF-2026-10-12 P2, T2; registry/r3f-slice-v1.json `gate`: gate-v2.json R3 clearance with seat S).
No model call here; the panel runs through tools/panel/panel-p5n.mjs --phase r3f.

    py -B discovery/mechmap/tools/r3f_gate.py items [--fetch] [--check]  # work/items/p5n-r3f.jsonl + runs/P5N/r3f-panel/items.jsonl
    py -B discovery/mechmap/tools/r3f_gate.py gate [--check]             # store/r3f/gate.jsonl

Rendering: P3e's, unchanged (tools/r3e_gate.py Render3 over store/r3f's entities: TITLE; TEXT = title and abstract;
[…]; a bare cell-population or region end shown as its
activity). No STATEMENT may show a ChEMBL id (checked).
Items: every FINDING statement store r3f holds and store r3e does not, in stmt_id order (so a cap stop leaves the later
ones), route R3, task statement-check-v5; item ids R3F-<sha256('r3f:' + stmt_id)[:12]>.
gate.jsonl: one row per store/r3f statement, in stmt_id order: a store/r3e statement carries its store/r3e row
unchanged; a new one is NOT_JUDGED (PROPOSAL), CLEARED / NOT_CLEARED with the problem codes (source P5N, or P5N_S when
seat S answered in J2's place, so engine v2's clearance flag reads CLEARED_J1_S), or NOT_JUDGED (CAP / NOT_REACHED).
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import net_p5n  # noqa: E402  (first: it imports net and every earlier profile)
import items as it  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3c_gate as rcg  # noqa: E402
import r3e_gate as r3g  # noqa: E402
import r3e_store as res  # noqa: E402
import r3f_store as rfs  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(MM, "runs", "P5N", "r3f-panel")
ITEMS = os.path.join(it.ITEMS, "p5n-r3f.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
GATE = os.path.join(rfs.STORE_R3F, "gate.jsonl")
GATE_R3E = os.path.join(res.STORE_R3E, "gate.jsonl")
TASK = r3g.TASK


def item_id(stmt_id):
    return "R3F-" + hashlib.sha256(("r3f:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def has_s(v):
    return isinstance(v.get("s"), dict) and bool(v["s"].get("verdict"))


def load_context(online=False):
    net_p5n.install()
    net.set_offline(not online)
    rows = rs.read_jsonl(os.path.join(rfs.WORK_STORE_F, "statements.jsonl"))
    recs = passb.pubmed_records(list(rs.read_json(rfs.SEL_F)["kept_pmids"]), {})
    ents = {e["id"]: e for e in rs.read_jsonl(os.path.join(rfs.STORE_R3F, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    rfs.seed_names_files()
    nmx = rfs.Names6(ents_v3, guard_file=os.path.join(rfs.WORK_F, "guard-names.json"),
                     uniprot_file=os.path.join(rfs.WORK_F, "uniprot-names.json"))
    mentions = {m["stmt_id"]: m for m in rs.read_jsonl(os.path.join(rfs.WORK_STORE_F, "mentions.jsonl"))}
    held = {r["stmt_id"] for r in rs.read_jsonl(os.path.join(res.STORE_R3E, "statements-b.jsonl"))}
    return rows, recs, ents, nmx, mentions, held


def judging_order(rows, held):
    return sorted((r for r in rows if r["labels"]["claim_type"] == "FINDING" and r["stmt_id"] not in held),
                  key=lambda r: r["stmt_id"])


def render_rows(order, recs, render, mentions):
    names = set()
    for r in order:
        names |= render.guard_names(r, rg.text_of(recs.get(r["evidence"]["pmid"]) or {}))
    render.nmx.prefetch_guard(names)
    items, tracked = [], []
    for k, r in enumerate(order):
        rec = recs.get(r["evidence"]["pmid"]) or {}
        text = rg.text_of(rec)
        render.set_mentions(r, mentions.get(r["stmt_id"]))
        iid = item_id(r["stmt_id"])
        st = render.statement(r, text)
        if rcg.CHEMBL_ID.search(st):
            raise ValueError(f"{iid}: the rendering shows a ChEMBL id")
        row = {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": str(r["evidence"]["pmid"]), "route": "R3", "order": k,
               "relation": r["relation"], "activity_rendering": r3g.shows_activity(r),
               "text_empty": not text.strip(), "title_empty": not (rec.get("title") or "").strip()}
        tracked.append(row)
        if text.strip():
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": str(r["evidence"]["pmid"]), "route": "R3", "order": k,
                          "task": TASK, "slots": {"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": st}})
    return items, tracked


def gate_rows(r3f_proj, r3e_gate, tracked, verdicts, status):
    """store/r3f/gate.jsonl rows (module docstring), in stmt_id order."""
    old = {g["stmt_id"]: g for g in r3e_gate}
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {t["stmt_id"]: t["item_id"] for t in tracked}
    not_run = "CAP" if status == "CAP_REACHED" else "NOT_REACHED"
    out = []
    for r in sorted(r3f_proj, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if sid in old:
            out.append(dict(old[sid]))
            continue
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "source": "P5N", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(sid))
        if v is None:
            out.append({"stmt_id": sid, "source": "P5N", "outcome": "NOT_JUDGED", "reason": not_run, "problems": None})
            continue
        out.append({"stmt_id": sid, "source": "P5N_S" if has_s(v) else "P5N", "outcome": v["final_state"], "reason": None,
                    "problems": v.get("problems"), "verdicts": rcg._verdicts_triple(v)})
    missing = set(old) - {g["stmt_id"] for g in out}
    if missing:
        raise ValueError(f"{len(missing)} store/r3e gate rows have no store/r3f statement")
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        rows, recs, ents, nmx, mentions, held = load_context("--fetch" in a)
        try:
            items, tracked = render_rows(judging_order(rows, held), recs, r3g.Render3(ents, nmx), mentions)
        finally:
            nmx.save()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked))]
        if "--check" in a:
            ok = rcg._pairs_ok(pairs)
            print("r3f items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        print("r3f items", len(items), "tracked", len(tracked), "text_empty", sum(1 for x in tracked if x["text_empty"]),
              "activity rendering", sum(1 for x in tracked if x["activity_rendering"]),
              "requests (profile P5N)", json.dumps(net_p5n.counts(), sort_keys=True))
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(rfs.STORE_R3F, "statements-b.jsonl"))
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = rs.read_jsonl(vp) if os.path.exists(vp) else []
        rows = gate_rows(proj, rs.read_jsonl(GATE_R3E), tracked, verdicts, rcg.run_status(RUN_DIR))
        txt = it.file_text(rows)
        if "--check" in a:
            ok = rcg._pairs_ok([(GATE, txt)])
            print("r3f gate.jsonl --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(GATE, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        c = {}
        for r in rows:
            k = f"{r['source']}:{r['outcome']}" + (":" + r["reason"] if r.get("reason") else "")
            c[k] = c.get(k, 0) + 1
        print("gate.jsonl", len(rows), json.dumps({k: v for k, v in sorted(c.items()) if k.startswith("P5N")}))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
