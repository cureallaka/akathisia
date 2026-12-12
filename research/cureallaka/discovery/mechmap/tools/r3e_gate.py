"""The R3e gate (HANDOFF-2026-10-08d P6, T5; registry/r3-slice-v4.json `rendering`, `rerender`, `gate`: gate-v2.json R3
clearance with seat S). No model call here; the panel runs through tools/panel/panel-p3e.mjs --name r3e-judging.

    py -B discovery/mechmap/tools/r3e_gate.py items [--fetch] [--check]  # work/items/r3e-judging.jsonl + runs/P3E/r3-judging/items.jsonl
    py -B discovery/mechmap/tools/r3e_gate.py gate [--check]             # store/r3e/gate.jsonl

Rendering: P3c's (tools/r3b_gate.py Render2 over store/r3e's entities: TITLE; TEXT = title and abstract; […]), except that a bare cell-population or region end (an id
CL:, UBERON: or pop:) is shown as 'activity of <standard name> ("<text form>")' — not in a FORMS_COMPLEX or EXPRESSED_IN
statement, which engine-x-v5 keeps as context, not a step (Brief correction C7). A `:p` statement shows its own place,
a `:c` copy its own construct. No STATEMENT may show a ChEMBL id (checked).
Re-rendered statements: every store r3d statement with such an end (outside FORMS_COMPLEX and EXPRESSED_IN, so its
rendering changes) that store/r3d/gate.jsonl marks NOT_CLEARED with NOT_IN_TEXT or WRONG_SIGN among its problem codes.
Their earlier verdicts stay on record (in store/r3d/gate.jsonl, and copied into their store/r3e row); the new verdicts
decide their store r3e outcome. J2 judges them as any item (Brief correction C8: as P3c's re-rendered twelve).
Items, in order: (A) every FINDING statement store/r3e holds and store/r3d does not; (B) the re-rendered statements.
Within each, group 1 (an end that is a cell population or region, bare or as the entity of a variable, or a SUFFICIENCY
or NECESSITY flag), group 2 (neither end a drug: tools/r3c_gate.py is_drug_end), group 3 (the rest), each group in
stmt_id order. The run stops at its $6 sub-cap; the rest are NOT_JUDGED:CAP.
gate.jsonl: one row per store/r3e statement, in stmt_id order: a store/r3d statement carries its store/r3d row
unchanged unless re-rendered; a re-rendered one is source P3E_RERENDER with its new outcome (or NOT_JUDGED CAP /
NOT_REACHED) and its store/r3d row's source, outcome, problems and verdicts as r3d_*; a new one is NOT_JUDGED
(PROPOSAL), CLEARED / NOT_CLEARED with the problem codes (source P3E), or NOT_JUDGED (CAP / NOT_REACHED).
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3e  # noqa: E402
import passb  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3c_gate as rcg  # noqa: E402
import r3c_store as rcs  # noqa: E402
import r3d_store as rds  # noqa: E402
import r3e_store as res  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3E = os.path.join(MM, "runs", "P3E")
RUN_DIR = os.path.join(RUNS_P3E, "r3-judging")
ITEMS = os.path.join(it.ITEMS, "r3e-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
GATE = os.path.join(res.STORE_R3E, "gate.jsonl")
GATE_R3D = os.path.join(rds.STORE_R3D, "gate.jsonl")
TASK = rbg.TASK
BARE = ("CL:", "UBERON:", "pop:")
CONTEXT_RELATIONS = ("FORMS_COMPLEX", "EXPRESSED_IN")
RERENDER_PROBLEMS = ("NOT_IN_TEXT", "WRONG_SIGN")


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("r3e:" + stmt_id).encode("utf-8")).hexdigest()[:12]
    return "R3E-" + h + ("-" + ctype if ctype else "")


def rerender_item_id(stmt_id):
    return "R3E-RR-" + hashlib.sha256(("r3e-rerender:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def is_bare(eid):
    return eid.startswith(BARE)


def shows_activity(r):
    """True when the rendering shows at least one end as 'activity of' (module docstring)."""
    return r["relation"] not in CONTEXT_RELATIONS and (is_bare(r["subject"]["id"]) or is_bare(r["object"]["id"]))


class Render3(rbg.Render2):
    """P3c's rendering with a bare population or region end shown as its activity (module docstring)."""

    _rel = None

    def end(self, eid, text):
        if is_bare(eid) and self._rel not in CONTEXT_RELATIONS:
            return "activity of " + self.entity(eid, text)
        return super().end(eid, text)

    def statement(self, r, text):
        self._rel = r["relation"]
        try:
            return super().statement(r, text)
        finally:
            self._rel = None


def is_pop_end(eid):
    if eid.startswith("var:"):
        eid = rs.parse_var(eid)[0]
    return is_bare(eid)


def group_of(r):
    if is_pop_end(r["subject"]["id"]) or is_pop_end(r["object"]["id"]) or res.is_ns(r):
        return 1
    if not rcg.is_drug_end(r["subject"]["id"]) and not rcg.is_drug_end(r["object"]["id"]):
        return 2
    return 3


def rerender_ids(r3d_proj, r3d_gate):
    """stmt_ids of the re-rendered statements (module docstring), sorted."""
    g = {x["stmt_id"]: x for x in r3d_gate}
    out = []
    for r in r3d_proj:
        row = g.get(r["stmt_id"]) or {}
        if row.get("outcome") != "NOT_CLEARED" or r["labels"]["claim_type"] != "FINDING" or not shows_activity(r):
            continue
        if any(p in RERENDER_PROBLEMS for p in (row.get("problems") or []) if p):
            out.append(r["stmt_id"])
    return sorted(out)


def judging_order(rows, held, rr):
    """[(kind, record)]: the new FINDING statements, then the re-rendered ones, each in groups 1-3 and stmt_id order."""
    rr = set(rr)
    new = sorted((r for r in rows if r["labels"]["claim_type"] == "FINDING" and r["stmt_id"] not in held),
                 key=lambda r: (group_of(r), r["stmt_id"]))
    again = sorted((r for r in rows if r["stmt_id"] in rr), key=lambda r: (group_of(r), r["stmt_id"]))
    if len(again) != len(rr):
        raise ValueError("a re-rendered statement is missing from store/r3e")
    return [("NEW", r) for r in new] + [("RERENDER", r) for r in again]


def load_context(online=False):
    net_p3e.install()
    net.set_offline(not online)
    rows = rs.read_jsonl(os.path.join(res.WORK_R3E, "statements.jsonl"))
    recs = {}
    for sel_path in (os.path.join(rs.RUNS, "selection.json"), rcs.SEL_C):
        sel = rs.read_json(sel_path)
        recs.update(passb.pubmed_records([p for q in sel["order"] for p in sel["queries"][q]["pmids"]], {}))
    recs.update(passb.pubmed_records(list(rs.read_json(res.SEL_E)["kept_pmids"]), {}))
    ents_r3e = {e["id"]: e for e in rs.read_jsonl(os.path.join(res.STORE_R3E, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    res.seed_names_files()
    nmx = nm.Names(ents_v3, guard_file=os.path.join(res.WORK_P3E, "guard-names.json"),
                   uniprot_file=os.path.join(res.WORK_P3E, "uniprot-names.json"))
    mentions = {m["stmt_id"]: m for m in rs.read_jsonl(os.path.join(res.WORK_R3E, "mentions.jsonl"))}
    r3d_proj = rs.read_jsonl(os.path.join(rds.STORE_R3D, "statements-b.jsonl"))
    held = {r["stmt_id"] for r in r3d_proj}
    rr = rerender_ids(r3d_proj, rs.read_jsonl(GATE_R3D))
    return rows, recs, ents_r3e, nmx, mentions, held, rr


def render_rows(order, recs, render, mentions):
    names = set()
    for _k, r in order:
        names |= render.guard_names(r, rg.text_of(recs.get(r["evidence"]["pmid"]) or {}))
    render.nmx.prefetch_guard(names)
    items, tracked = [], []
    for kind, r in order:
        rec = recs.get(r["evidence"]["pmid"]) or {}
        text = rg.text_of(rec)
        render.set_mentions(r, mentions.get(r["stmt_id"]))
        iid = item_id(r["stmt_id"]) if kind == "NEW" else rerender_item_id(r["stmt_id"])
        st = render.statement(r, text)
        if rcg.CHEMBL_ID.search(st):
            raise ValueError(f"{iid}: the rendering shows a ChEMBL id")
        row = {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "kind": kind, "group": group_of(r),
               "activity_rendering": shows_activity(r)}
        items.append(dict(row, task=TASK, slots={"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": st}))
        tracked.append(row)
    return items, tracked


def gate_rows(r3e_proj, r3d_gate, tracked, verdicts, status):
    """store/r3e/gate.jsonl rows (module docstring), in stmt_id order."""
    old = {g["stmt_id"]: g for g in r3d_gate}
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {(t.get("kind", "NEW"), t["stmt_id"]): t["item_id"] for t in tracked}
    rr = {t["stmt_id"] for t in tracked if t.get("kind") == "RERENDER"}
    not_run = "CAP" if status == "CAP_REACHED" else "NOT_REACHED"
    out = []
    for r in sorted(r3e_proj, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if sid in old:
            g = old[sid]
            if sid not in rr:
                out.append(dict(g))
                continue
            v = by_item.get(item_of.get(("RERENDER", sid)))
            row = {"stmt_id": sid, "source": "P3E_RERENDER", "r3d_source": g.get("source"), "r3d_outcome": g["outcome"],
                   "r3d_problems": g.get("problems"), "r3d_verdicts": g.get("verdicts")}
            if v is None:
                row.update({"outcome": "NOT_JUDGED", "reason": not_run, "problems": None})
            else:
                row.update({"outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                            "verdicts": rcg._verdicts_triple(v)})
            out.append(row)
            continue
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "source": "P3E", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(("NEW", sid)))
        if v is None:
            out.append({"stmt_id": sid, "source": "P3E", "outcome": "NOT_JUDGED", "reason": not_run, "problems": None})
            continue
        out.append({"stmt_id": sid, "source": "P3E", "outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                    "verdicts": rcg._verdicts_triple(v)})
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        rows, recs, ents, nmx, mentions, held, rr = load_context("--fetch" in a)
        try:
            items, tracked = render_rows(judging_order(rows, held, rr), recs, Render3(ents, nmx), mentions)
        finally:
            nmx.save()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked))]
        if "--check" in a:
            ok = rcg._pairs_ok(pairs)
            print("r3e items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        g = {f"{k}:{n}": sum(1 for x in tracked if x["kind"] == k and x["group"] == n) for k in ("NEW", "RERENDER") for n in (1, 2, 3)}
        print("r3e-judging items", len(items), "by kind and group", json.dumps(g),
              "activity rendering", sum(1 for x in tracked if x["activity_rendering"]), "requests", json.dumps(net_p3e.counts()))
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(res.STORE_R3E, "statements-b.jsonl"))
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = rs.read_jsonl(vp) if os.path.exists(vp) else []
        rows = gate_rows(proj, rs.read_jsonl(GATE_R3D), tracked, verdicts, rcg.run_status(RUN_DIR))
        txt = it.file_text(rows)
        if "--check" in a:
            ok = rcg._pairs_ok([(GATE, txt)])
            print("r3e gate.jsonl --check: " + ("OK" if ok else "STALE"))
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
