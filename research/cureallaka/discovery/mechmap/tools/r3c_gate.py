"""The R3c gate (HANDOFF-2026-10-07b P6, T5; registry/r3-slice-v2.json `gate`: gate-v2.json R3 clearance with seat S).
No model call here; the panel runs through tools/panel/panel-p3c.mjs --name r3c-judging and --name r3c-twelve.

    py -B discovery/mechmap/tools/r3c_gate.py items [--fetch] [--check]  # work/items/r3c-judging.jsonl + runs/P3C/r3-judging/items.jsonl,
                                                                         # work/items/r3c-twelve.jsonl + runs/P3C/r3-twelve/items.jsonl
    py -B discovery/mechmap/tools/r3c_gate.py gate [--check]             # store/r3c/gate.jsonl

Items (r3c-judging): every FINDING statement store/r3c holds and store/r3b does not, in P6's order: group 1 (relation
ADAPTS_UP or ADAPTS_DOWN, state EARLY_WITHDRAWAL or LATE_WITHDRAWAL, or a stated reversal: timescale.reversal not
UNKNOWN), group 2 (neither end a drug: no end whose base id, a variable's entity or a protein state's protein included,
is a chembl: id), group 3 (the rest), each group in stmt_id order. Slots as P3b's (tools/r3b_gate.py Render2: TITLE;
TEXT = title and abstract; STATEMENT = P3a's rendering with each entity's standard name and, in quotes, its form in the
text), drawn from store/r3c's entities, where the name fixes apply (tools/r3c_resolve.py). No STATEMENT may show a
ChEMBL id (checked).
Items (r3c-twelve): the P3b items whose STATEMENT showed a ChEMBL id (work/items/r3b-judging.jsonl; there must be
twelve), rendered again the same way from store/r3c (TITLE and TEXT unchanged), with new item ids.
gate.jsonl: one row per store/r3c statement, in stmt_id order:
  carried over (in store/r3b): its store/r3b outcome and source unchanged, except the twelve: their P3c verdicts decide
    (source P3C_RERENDER; p3b_outcome and P3b's verdicts kept on the row), or NOT_JUDGED (CAP or NOT_REACHED) when the
    re-judging did not reach them;
  new: NOT_JUDGED (PROPOSAL); CLEARED / NOT_CLEARED with the problem codes (source P3C); NOT_JUDGED (CAP: the run
    stopped at its $14 sub-cap first; NOT_REACHED: it stopped for another reason or did not run).
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3c  # noqa: E402
import passb  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_store as rcs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3C = rcs.RUNS_P3C
RUN_DIR = os.path.join(RUNS_P3C, "r3-judging")
TWELVE_DIR = os.path.join(RUNS_P3C, "r3-twelve")
ITEMS = os.path.join(it.ITEMS, "r3c-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
TWELVE_ITEMS = os.path.join(it.ITEMS, "r3c-twelve.jsonl")
TWELVE_TRACKED = os.path.join(TWELVE_DIR, "items.jsonl")
P3B_ITEMS = os.path.join(it.ITEMS, "r3b-judging.jsonl")
GATE = os.path.join(rcs.STORE_R3C, "gate.jsonl")
GATE_R3B = rbg.GATE
TASK = rbg.TASK
WITHDRAWAL = ("EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")
CHEMBL_ID = re.compile(r"\bCHEMBL\d+\b", re.I)
N_TWELVE = 12


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("r3c:" + stmt_id).encode("utf-8")).hexdigest()[:12]
    return "R3C-" + h + ("-" + ctype if ctype else "")


def base_ids(eid):
    """The base ids of an end: a variable's entity and place, a protein state's protein, else the id."""
    parts = rs.parse_var(eid)[:2] if eid.startswith("var:") else (eid,)
    out = []
    for p in parts:
        m = rs.iv.STATE.match(p)
        out.append(m.group(1) if m else p)
    return out


def is_drug_end(eid):
    return any(b.startswith("chembl:") for b in base_ids(eid))


def group_of(r):
    if (r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN") or r["system_state"]["state"] in WITHDRAWAL
            or (r.get("timescale") or {}).get("reversal", "UNKNOWN") != "UNKNOWN"):
        return 1
    if not is_drug_end(r["subject"]["id"]) and not is_drug_end(r["object"]["id"]):
        return 2
    return 3


def judging_order(rows, held):
    """P6: FINDING statements store/r3b does not hold, groups 1-3, each in stmt_id order."""
    f = [r for r in rows if r["labels"]["claim_type"] == "FINDING" and r["stmt_id"] not in held]
    return sorted(f, key=lambda r: (group_of(r), r["stmt_id"]))


def twelve_ids(p3b_items):
    """stmt_ids of the P3b items whose STATEMENT showed a ChEMBL id, in item order."""
    return [x["stmt_id"] for x in p3b_items if CHEMBL_ID.search((x.get("slots") or {}).get("STATEMENT") or "")]


def load_context(online=False):
    net_p3c.install()
    net.set_offline(not online)
    rows = rs.read_jsonl(os.path.join(rcs.WORK_R3C, "statements.jsonl"))
    recs = {}
    for sel_path in (os.path.join(rs.RUNS, "selection.json"), rcs.SEL_C):
        sel = rs.read_json(sel_path)
        recs.update(passb.pubmed_records([p for q in sel["order"] for p in sel["queries"][q]["pmids"]], {}))
    ents_r3c = {e["id"]: e for e in rs.read_jsonl(os.path.join(rcs.STORE_R3C, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    rcs.seed_names_files()
    nmx = nm.Names(ents_v3, guard_file=os.path.join(rcs.WORK_P3C, "guard-names.json"),
                   uniprot_file=os.path.join(rcs.WORK_P3C, "uniprot-names.json"))
    mentions = {m["stmt_id"]: m for m in rs.read_jsonl(os.path.join(rcs.WORK_R3C, "mentions.jsonl"))}
    held = {r["stmt_id"] for r in rs.read_jsonl(os.path.join(rbs.STORE_R3B, "statements-b.jsonl"))}
    return rows, recs, ents_r3c, nmx, mentions, held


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
        if CHEMBL_ID.search(st):
            raise ValueError(f"{iid}: the rendering shows a ChEMBL id")
        row = {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"]}
        if group:
            row["group"] = group_of(r)
        items.append(dict(row, task=TASK, slots={"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": st}))
        tracked.append(row)
    return items, tracked


def build_items(rows, recs, render, mentions, held, p3b_items):
    items, tracked = render_rows(judging_order(rows, held), recs, render, mentions)
    ids = twelve_ids(p3b_items)
    if len(ids) != N_TWELVE:
        raise ValueError(f"{len(ids)} P3b items show a ChEMBL id, not {N_TWELVE}")
    by = {r["stmt_id"]: r for r in rows}
    present = [by[s] for s in ids if s in by]
    t_items, t_tracked = render_rows(present, recs, render, mentions, group=False)
    for x in t_tracked:
        x["p3b_item_id"] = rbg.item_id(x["stmt_id"])
    gone = [s for s in ids if s not in by]
    return items, tracked, t_items, t_tracked, gone


def run_status(d):
    p = os.path.join(d, "run.json")
    return (rs.read_json(p) or {}).get("status") if os.path.exists(p) else None


def _verdicts_triple(v):
    j2 = v.get("j2") or {}
    return [(v.get("j1") or {}).get("raw"), "FILTERED" if j2.get("filtered") else j2.get("raw"), (v.get("s") or {}).get("raw")]


def gate_rows(r3c_proj, r3b_gate, tracked, verdicts, status, t_tracked, t_verdicts, t_status):
    """store/r3c/gate.jsonl rows (module docstring), in stmt_id order."""
    old = {g["stmt_id"]: g for g in r3b_gate}
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {t["stmt_id"]: t["item_id"] for t in tracked}
    t_by_item = {v["item_id"]: v for v in t_verdicts}
    t_item_of = {t["stmt_id"]: t["item_id"] for t in t_tracked}
    out = []
    for r in sorted(r3c_proj, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if sid in old:
            g = old[sid]
            if sid in t_item_of:
                v = t_by_item.get(t_item_of[sid])
                row = {"stmt_id": sid, "source": "P3C_RERENDER", "p3b_outcome": g["outcome"], "p3b_verdicts": g.get("verdicts"),
                       "p3b_problems": g.get("problems")}
                if v is None:
                    row.update({"outcome": "NOT_JUDGED", "reason": "CAP" if t_status == "CAP_REACHED" else "NOT_REACHED",
                                "problems": None})
                else:
                    row.update({"outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                                "verdicts": _verdicts_triple(v)})
                out.append(row)
            else:
                out.append(dict(g))
            continue
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "source": "P3C", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(sid))
        if v is None:
            out.append({"stmt_id": sid, "source": "P3C", "outcome": "NOT_JUDGED",
                        "reason": "CAP" if status == "CAP_REACHED" else "NOT_REACHED", "problems": None})
            continue
        out.append({"stmt_id": sid, "source": "P3C", "outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                    "verdicts": _verdicts_triple(v)})
    return out


def _pairs_ok(pairs):
    return all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        rows, recs, ents, nmx, mentions, held = load_context("--fetch" in a)
        try:
            items, tracked, t_items, t_tracked, gone = build_items(rows, recs, rbg.Render2(ents, nmx), mentions, held,
                                                                   rs.read_jsonl(P3B_ITEMS))
        finally:
            nmx.save()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked)),
                 (TWELVE_ITEMS, it.file_text(t_items)), (TWELVE_TRACKED, it.file_text(t_tracked))]
        if "--check" in a:
            ok = _pairs_ok(pairs)
            print("r3c items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        g = {k: sum(1 for x in tracked if x["group"] == k) for k in (1, 2, 3)}
        print("r3c-judging items", len(items), "groups", json.dumps(g), "r3c-twelve items", len(t_items),
              "twelve not in store/r3c", len(gone), "requests", net_p3c.counts())
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(rcs.STORE_R3C, "statements-b.jsonl"))
        r3bg = rs.read_jsonl(GATE_R3B)
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = rs.read_jsonl(vp) if os.path.exists(vp) else []
        t_tracked = rs.read_jsonl(TWELVE_TRACKED)
        tvp = os.path.join(TWELVE_DIR, "verdicts.jsonl")
        t_verdicts = rs.read_jsonl(tvp) if os.path.exists(tvp) else []
        rows = gate_rows(proj, r3bg, tracked, verdicts, run_status(RUN_DIR), t_tracked, t_verdicts, run_status(TWELVE_DIR))
        txt = it.file_text(rows)
        if "--check" in a:
            ok = _pairs_ok([(GATE, txt)])
            print("r3c gate.jsonl --check: " + ("OK" if ok else "STALE"))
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
