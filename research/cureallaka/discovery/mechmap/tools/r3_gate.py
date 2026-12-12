"""The R3 gate (HANDOFF-2026-10-06b P7, T5; registry/gate-v2.json `clearance.R3`). No model call here; J1 and J2 judge
through tools/panel/panel-p3a.mjs --name r3-judging (CLEARED only when both return SUPPORTED; no arbiter call).

    py -B discovery/mechmap/tools/r3_gate.py items [--fetch]   # work/items/r3-judging.jsonl + runs/P3A/r3-judging/items.jsonl
    py -B discovery/mechmap/tools/r3_gate.py gate [--check]    # store/r3/gate.jsonl from the verdicts

Items: every admitted FINDING statement of the R3 store (PROPOSAL statements are kept and never judged), in P7's
order: first those whose subject or object is a variable or a construct, or whose relation is ADAPTS_UP or ADAPTS_DOWN
(group 1), then the rest (group 2), each group in stmt_id order. Slots: TITLE = the title; TEXT = the title and the
abstract (`<title> <abstract>`, as a kind-3 TEXT of P2d); STATEMENT = the P2d rendering (each entity by its label,
followed by ("<name as written>") when one of its registered names occurs in the TEXT: names.py with the guard for
proteins, families, complexes and small molecules; the drug's ChEMBL names; the slice's names for a region or cell
population), extended as P7 says:
  a variable reads `<entity> <measure> in <place>`; a construct reads `<name> (<bridge definition>)`;
  a state reads `in state <STATE> (<regimen as written>)` (the parenthesis only when a regimen is given, so NAIVE
  reads `in state NAIVE`; GENERIC states no state);
and, so that the panel judges the statement as encoded (SPEC §5.3), a polarity other than SUPPORTS is stated:
  NULL_RESULT `the paper reports that this was looked for and not found`; CONTRADICTS `the paper reports evidence
  against this`; MIXED `the paper reports mixed results for this`.
A mechanism site is shown as `site <R><n>`.
gate.jsonl: one row per admitted R3 statement: CLEARED / NOT_CLEARED (with both judges' problem codes) for a judged
statement, NOT_JUDGED with reason PROPOSAL or NOT_REACHED (the $15 cap stopped the run first) otherwise.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v2 as iv  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3a  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import readout_review as rv  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(MM, "runs", "P3A", "r3-judging")
ITEMS = os.path.join(it.ITEMS, "r3-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
GATE = os.path.join(rs.STORE_R3, "gate.jsonl")
TASK = "statement-check-v5"
POLARITY_TEXT = {"NULL_RESULT": "the paper reports that this was looked for and not found",
                 "CONTRADICTS": "the paper reports evidence against this",
                 "MIXED": "the paper reports mixed results for this"}


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("r3:" + stmt_id).encode("utf-8")).hexdigest()[:12]
    return "R3-" + h + ("-" + ctype if ctype else "")


def group_of(r):
    ends = (r["subject"]["id"], r["object"]["id"])
    if any(e.startswith(("var:", "construct:")) for e in ends) or r["relation"] in ("ADAPTS_UP", "ADAPTS_DOWN"):
        return 1
    return 2


def judging_order(rows):
    """P7: admitted FINDING statements, group 1 then group 2, each in stmt_id order."""
    f = [r for r in rows if r["labels"]["claim_type"] == "FINDING"]
    return sorted(f, key=lambda r: (group_of(r), r["stmt_id"]))


class Render:
    """The R3 STATEMENT rendering (module docstring)."""

    def __init__(self, ents_r3, nmx, sl=None, bridge=None):
        self.ents, self.nmx = ents_r3, nmx            # ents_r3: id -> entities.jsonl row (store/r3)
        sl = sl or load_registry("r3-slice-v1.json")
        self.place_names = {r["id"]: [r["label"]] + list(r["names"]) for r in
                            sl["resolution"]["regions"] + sl["resolution"]["cell_populations"]}
        drugs = rs.read_json(os.path.join(MM, "runs", "P0", "engagement", "drugs.json"))["drugs"]
        self.drug_names = {"chembl:" + d["chembl"]: [d["label"]] + list(d.get("names") or []) for d in drugs}
        self.defs = rv.definitions(bridge or load_registry("bridge-v1.json"))

    def shown(self, eid, text):
        """The name as written that the entity is shown with, or None (module docstring)."""
        base = nm.base_id(eid)
        if base.startswith(("uniprot:", "fam:", "cx:", "chebi:")):
            return self.nmx.find(base, text)["shown"]
        names = self.drug_names.get(base) or self.place_names.get(base) or []
        found = []
        for n in names:
            if len(n) >= nm.MIN_LEN:
                found.extend(nm.occurrences(n, text)[:1])
        return nm.choose_shown(found, (self.ents.get(base) or {}).get("label"))

    def label(self, eid):
        e = self.ents.get(eid) or {}
        lab = e.get("label") or eid
        if e.get("kind") == "FAMILY":
            return f"{lab} (protein family)"
        if e.get("kind") == "COMPLEX":
            return f"{lab} (protein complex)"
        return lab

    def entity(self, eid, text):
        m = iv.STATE.match(eid)
        base = m.group(1) if m else eid
        s = self.label(base)
        sh = self.shown(base, text)
        s += f' ("{sh}")' if sh else ""
        return s + (f" phosphorylated at {m.group(2)}{m.group(3)}" if m else "")

    def end(self, eid, text):
        if eid.startswith("var:"):
            e, p, meas = rs.parse_var(eid)
            return f"{self.entity(e, text)} {meas.replace('_', ' ')} in {self.entity(p, text)}"
        if eid.startswith("construct:"):
            return f"{rv.construct_name(eid)} ({self.defs.get(eid, '')})"
        return self.entity(eid, text)

    def statement(self, r, text):
        t = f"{self.end(r['subject']['id'], text)} —{r['relation']}→ {self.end(r['object']['id'], text)}"
        site = (r.get("mechanism") or {}).get("site")
        if site:
            t += f"; site {site}"
        st = r["system_state"]
        if st["state"] != "GENERIC":
            reg = rs.regimen_text(st.get("regimen"))
            t += f"; in state {st['state']}" + (f" ({reg})" if reg else "")
        if r.get("polarity") in POLARITY_TEXT:
            t += "; " + POLARITY_TEXT[r["polarity"]]
        return t

    def guard_names(self, r, text):
        out = set()
        for eid in (r["subject"]["id"], r["object"]["id"]):
            parts = rs.parse_var(eid)[:2] if eid.startswith("var:") else (eid,)
            for p in parts:
                b = nm.base_id(p)
                if b.startswith(("uniprot:", "fam:", "cx:", "chebi:")):
                    out |= self.nmx.names_in_text_unguarded(b, [text])
        return out


def text_of(rec):
    return f"{rec.get('title') or ''} {rec.get('abstract') or ''}".strip()


def load_context():
    """(full admitted records, PubMed records, R3 entities, names table)."""
    rows = rs.read_jsonl(os.path.join(rs.WORK_R3, "statements.jsonl"))
    sel = rs.read_json(os.path.join(rs.RUNS, "selection.json"))
    kept = [p for q in sel["order"] for p in sel["queries"][q]["pmids"]]
    recs = passb.pubmed_records(kept, {})
    ents_r3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(rs.STORE_R3, "entities.jsonl"))}
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    nmx = nm.Names(ents_v3, guard_file=os.path.join(rs.WORK_P3A, "guard-names.json"),
                   uniprot_file=os.path.join(rs.WORK_P3A, "uniprot-names.json"))
    return rows, recs, ents_r3, nmx


def build_items(rows, recs, render):
    items, tracked = [], []
    order = judging_order(rows)
    names = set()
    for r in order:
        names |= render.guard_names(r, text_of(recs.get(r["evidence"]["pmid"]) or {}))
    render.nmx.prefetch_guard(names)
    for r in order:
        rec = recs.get(r["evidence"]["pmid"]) or {}
        text = text_of(rec)
        iid = item_id(r["stmt_id"])
        g = group_of(r)
        items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "group": g, "task": TASK,
                      "slots": {"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": render.statement(r, text)}})
        tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "group": g})
    return items, tracked


def gate_rows(projection_rows, tracked, verdicts):
    """store/r3/gate.jsonl rows (module docstring), in stmt_id order."""
    by_item = {v["item_id"]: v for v in verdicts}
    item_of = {t["stmt_id"]: t["item_id"] for t in tracked}
    out = []
    for r in sorted(projection_rows, key=lambda x: x["stmt_id"]):
        sid = r["stmt_id"]
        if r["labels"]["claim_type"] == "PROPOSAL":
            out.append({"stmt_id": sid, "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item.get(item_of.get(sid))
        if v is None:
            out.append({"stmt_id": sid, "outcome": "NOT_JUDGED", "reason": "NOT_REACHED", "problems": None})
            continue
        out.append({"stmt_id": sid, "outcome": v["final_state"], "reason": None, "problems": v.get("problems"),
                    "verdicts": [(v.get("j1") or {}).get("raw"), (v.get("j2") or {}).get("raw")]})
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        net_p3a.install()
        net.set_offline("--fetch" not in a)
        rows, recs, ents_r3, nmx = load_context()
        try:
            items, tracked = build_items(rows, recs, Render(ents_r3, nmx))
        finally:
            nmx.save()
        pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked))]
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
            print("r3-judging items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        for p, t in pairs:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        print("r3-judging items", len(items), "group 1", sum(1 for x in tracked if x["group"] == 1),
              "group 2", sum(1 for x in tracked if x["group"] == 2), "requests", net_p3a.counts())
        return
    if a[:1] == ["gate"]:
        proj = rs.read_jsonl(os.path.join(rs.STORE_R3, "statements-b.jsonl"))
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        verdicts = rs.read_jsonl(os.path.join(RUN_DIR, "verdicts.jsonl"))
        rows = gate_rows(proj, tracked, verdicts)
        txt = it.file_text(rows)
        if "--check" in a:
            ok = os.path.exists(GATE) and open(GATE, encoding="utf-8").read().replace("\r\n", "\n") == txt
            print("gate.jsonl --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(GATE, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        c = {}
        for r in rows:
            k = r["outcome"] + (":" + r["reason"] if r["reason"] else "")
            c[k] = c.get(k, 0) + 1
        print("gate.jsonl", len(rows), json.dumps(dict(sorted(c.items()))))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
