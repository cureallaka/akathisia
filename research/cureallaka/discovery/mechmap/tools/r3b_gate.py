"""The R3b gate (HANDOFF-2026-10-06d P7, T5; registry/gate-v2.json R3 clearance with seat S, seats-v2.json). No model
call here; the panel runs through tools/panel/panel-p3b.mjs --name r3b-judging and --name r3-s28.

    py -B discovery/mechmap/tools/r3b_gate.py items [--fetch] [--check]  # work/items/r3b-judging.jsonl + runs/P3B/r3-judging/items.jsonl,
                                                                         # work/items/r3-s28.jsonl + runs/P3B/r3-s28/items.jsonl
    py -B discovery/mechmap/tools/r3b_gate.py gate [--check]             # store/r3b/gate.jsonl

Items (r3b-judging): every FINDING statement store/r3b holds and store/r3 does not, in P7's order: group 1 (relation
ADAPTS_UP or ADAPTS_DOWN, or state ADAPTED, EARLY_WITHDRAWAL or LATE_WITHDRAWAL), group 2 (a variable or construct
end), group 3 (the rest), each group in stmt_id order. Slots as P3a's P7 (tools/r3_gate.py: TITLE; TEXT = title and
abstract; STATEMENT = the P3a rendering), with one addition so that a v2 mapping is visible: each entity shows its
standard name (store/r3b entities: the store v3 or registry label, else the label the v2 lookup read) and then, in
quotes, the text's own form: among P3a's registered names and the mention as the extractor wrote it (work/store-r3b/
mentions.jsonl), those occurring in the TEXT as whole words, chosen by names.choose_shown.
Items (r3-s28): P3a's 28 R3 items whose J2 answer was a content-filter abstention (runs/P3A/r3-judging/verdicts.jsonl
j2.filtered), with their P3a item ids and slots unchanged (work/items/r3-judging.jsonl) and J1's recorded verdict.
gate.jsonl: one row per store/r3b statement, in stmt_id order:
  carried over (in store/r3): P3a's outcome (source P3A); for the 28, S's outcome instead (source P3B_S: CLEARED when
    J1's recorded verdict and S's are SUPPORTED), or P3a's when S did not judge it;
  new: NOT_JUDGED (PROPOSAL); CLEARED / NOT_CLEARED with the problem codes (source P3B); NOT_JUDGED (CAP: the run
    stopped at its $15 sub-cap first; NOT_REACHED: it stopped for another reason or did not run).
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3b  # noqa: E402
import passb  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_store as rbs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3B = rbs.RUNS_P3B
RUN_DIR = os.path.join(RUNS_P3B, "r3-judging")
S28_DIR = os.path.join(RUNS_P3B, "r3-s28")
ITEMS = os.path.join(it.ITEMS, "r3b-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
S28_ITEMS = os.path.join(it.ITEMS, "r3-s28.jsonl")
S28_TRACKED = os.path.join(S28_DIR, "items.jsonl")
GATE = os.path.join(rbs.STORE_R3B, "gate.jsonl")
TASK = rg.TASK
GROUP1_STATES = ("ADAPTED", "EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("r3b:" + stmt_id).encode("utf-8")).hexdigest()[:12]
    return "R3B-" + h + ("-" + ctype if ctype else "")


def group_of(r):
    if r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN") or r["system_state"]["state"] in GROUP1_STATES:
        return 1
    if any(e.startswith(("var:", "construct:")) for e in (r["subject"]["id"], r["object"]["id"])):
        return 2
    return 3


def judging_order(rows, carried):
    """P7: FINDING statements not carried over from store/r3, groups 1-3, each in stmt_id order."""
    f = [r for r in rows if r["labels"]["claim_type"] == "FINDING" and r["stmt_id"] not in carried]
    return sorted(f, key=lambda r: (group_of(r), r["stmt_id"]))


class Render2(rg.Render):
    """P3a's rendering with the mention as written among the shown names (module docstring)."""

    def __init__(self, ents, nmx, sl=None, bridge=None):
        super().__init__(ents, nmx, sl, bridge)
        self.extra = {}

    def set_mentions(self, r, m):
        """Extra names per id for one statement, from its mentions.jsonl row (names as written)."""
        names = (m or {}).get("names") or {}
        ex = {}
        for role, key in (("subject", "SUBJECT"), ("object", "OBJECT")):
            eid = r[role]["id"]
            if eid.startswith("construct:"):
                continue
            if eid.startswith("var:"):
                e, p, _ = rs.parse_var(eid)
                if names.get(key):
                    ex.setdefault(nm.base_id(self._base(e)), []).append(names[key])
                if names.get(key + "_PLACE") and p != e:
                    ex.setdefault(p, []).append(names[key + "_PLACE"])
            elif names.get(key):
                ex.setdefault(nm.base_id(self._base(eid)), []).append(names[key])
        self.extra = ex

    @staticmethod
    def _base(eid):
        m = rs.iv.STATE.match(eid)
        return m.group(1) if m else eid

    def shown(self, eid, text):
        base = nm.base_id(eid)
        found = []
        if base.startswith(("uniprot:", "fam:", "cx:", "chebi:")):
            for n in self.nmx.registered(base):      # names.find's surviving names (the guard applied)
                occ = nm.occurrences(n, text)
                if occ and not self.nmx.reason(base, n):
                    found.extend(occ[:1])
        else:
            for n in self.drug_names.get(base) or self.place_names.get(base) or []:
                if len(n) >= nm.MIN_LEN:
                    found.extend(nm.occurrences(n, text)[:1])
        for n in self.extra.get(base, []):
            found.extend(nm.occurrences(n, text)[:1])
        found = sorted(set(found))
        return nm.choose_shown(found, (self.ents.get(base) or {}).get("label")) if found else None


def load_context(online=False):
    net_p3b.install()
    net.set_offline(not online)
    rows = rs.read_jsonl(os.path.join(rbs.WORK_R3B, "statements.jsonl"))
    sel = rs.read_json(os.path.join(rs.RUNS, "selection.json"))
    kept = [p for q in sel["order"] for p in sel["queries"][q]["pmids"]]
    recs = passb.pubmed_records(kept, {})
    ents_r3b = {e["id"]: e for e in rs.read_jsonl(os.path.join(rbs.STORE_R3B, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    rbs.seed_names_files()
    nmx = nm.Names(ents_v3, guard_file=os.path.join(rbs.WORK_P3B, "guard-names.json"),
                   uniprot_file=os.path.join(rbs.WORK_P3B, "uniprot-names.json"))
    mentions = {m["stmt_id"]: m for m in rs.read_jsonl(os.path.join(rbs.WORK_R3B, "mentions.jsonl"))}
    carried = {r["stmt_id"] for r in rs.read_jsonl(os.path.join(rs.STORE_R3, "statements-b.jsonl"))}
    return rows, recs, ents_r3b, nmx, mentions, carried


def build_items(rows, recs, render, mentions, carried):
    items, tracked = [], []
    order = judging_order(rows, carried)
    names = set()
    for r in order:
        names |= render.guard_names(r, rg.text_of(recs.get(r["evidence"]["pmid"]) or {}))
    render.nmx.prefetch_guard(names)
    for r in order:
        rec = recs.get(r["evidence"]["pmid"]) or {}
        text = rg.text_of(rec)
        render.set_mentions(r, mentions.get(r["stmt_id"]))
        iid = item_id(r["stmt_id"])
        g = group_of(r)
        items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "group": g, "task": TASK,
                      "slots": {"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": render.statement(r, text)}})
        tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "group": g})
    return items, tracked


def s28_items(p3a_verdicts=None, p3a_items=None):
    """P3a's J2-filtered R3 items with their ids and slots unchanged, and J1's recorded verdict and problem."""
    vs = p3a_verdicts if p3a_verdicts is not None else rs.read_jsonl(os.path.join(rs.RUNS, "r3-judging", "verdicts.jsonl"))
    its = p3a_items if p3a_items is not None else rs.read_jsonl(os.path.join(it.ITEMS, "r3-judging.jsonl"))
    by = {x["item_id"]: x for x in its}
    out, tracked = [], []
    for v in sorted(vs, key=lambda x: x["item_id"]):
        if not (v.get("j2") or {}).get("filtered"):
            continue
        x = by[v["item_id"]]
        j1 = v.get("j1") or {}
        out.append(dict(x, j1_recorded=j1.get("verdict"), j1_problem=j1.get("problem")))
        tracked.append({"item_id": x["item_id"], "stmt_id": x["stmt_id"], "pmid": x["pmid"], "j1_recorded": j1.get("verdict")})
    return out, tracked


def run_status(d):
    p = os.path.join(d, "run.json")
    return (rs.read_json(p) or {}).get("status") if os.path.exists(p) else None


def gate_rows(r3b_proj, r3_gate, tracked, verdicts, s28_verdicts, status):
    """store/r3b/gate.jsonl rows (module docstring), in stmt_id order."""
    p3a = {g["stmt_id"]: g for g in r3_gate}
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {t["stmt_id"]: t["item_id"] for t in tracked}
    s28 = {v["stmt_id"]: v for v in s28_verdicts}
    out = []
    for r in sorted(r3b_proj, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if sid in p3a:
            g = p3a[sid]
            v = s28.get(sid)
            if v is not None:
                out.append({"stmt_id": sid, "source": "P3B_S", "outcome": v["final_state"], "reason": None,
                            "problems": v.get("problems"), "p3a_outcome": g["outcome"],
                            "verdicts": [v.get("j1_recorded"), "FILTERED", (v.get("s") or {}).get("raw")]})
            else:
                out.append({"stmt_id": sid, "source": "P3A", "outcome": g["outcome"], "reason": g.get("reason"),
                            "problems": g.get("problems"), "p3a_outcome": g["outcome"]})
            continue
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "source": "P3B", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(sid))
        if v is None:
            out.append({"stmt_id": sid, "source": "P3B", "outcome": "NOT_JUDGED",
                        "reason": "CAP" if status == "CAP_REACHED" else "NOT_REACHED", "problems": None})
            continue
        out.append({"stmt_id": sid, "source": "P3B", "outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                    "verdicts": [(v.get("j1") or {}).get("raw"), "FILTERED" if (v.get("j2") or {}).get("filtered") else (v.get("j2") or {}).get("raw"),
                                 (v.get("s") or {}).get("raw")]})
    return out


def _pairs_ok(pairs):
    return all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        rows, recs, ents, nmx, mentions, carried = load_context("--fetch" in a)
        try:
            items, tracked = build_items(rows, recs, Render2(ents, nmx), mentions, carried)
        finally:
            nmx.save()
        s_items, s_tracked = s28_items()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked)),
                 (S28_ITEMS, it.file_text(s_items)), (S28_TRACKED, it.file_text(s_tracked))]
        if "--check" in a:
            ok = _pairs_ok(pairs)
            print("r3b items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        g = {k: sum(1 for x in tracked if x["group"] == k) for k in (1, 2, 3)}
        print("r3b-judging items", len(items), "groups", json.dumps(g), "r3-s28 items", len(s_items), "requests", net_p3b.counts())
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(rbs.STORE_R3B, "statements-b.jsonl"))
        r3g = rs.read_jsonl(rg.GATE)
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        verdicts = rs.read_jsonl(os.path.join(RUN_DIR, "verdicts.jsonl"))
        s28v = rs.read_jsonl(os.path.join(S28_DIR, "verdicts.jsonl"))
        rows = gate_rows(proj, r3g, tracked, verdicts, s28v, run_status(RUN_DIR))
        txt = it.file_text(rows)
        if "--check" in a:
            ok = _pairs_ok([(GATE, txt)])
            print("r3b gate.jsonl --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(GATE, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        c = {}
        for r in rows:
            k = f"{r['source']}:{r['outcome']}" + (":" + r["reason"] if r["reason"] else "")
            c[k] = c.get(k, 0) + 1
        print("gate.jsonl", len(rows), json.dumps(dict(sorted(c.items()))))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
