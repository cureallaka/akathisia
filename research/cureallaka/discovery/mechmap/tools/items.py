"""Shared helpers for the P13 item builders (HANDOFF-2026-10-05 P13): store loading, the STATEMENT
slot, item ids and the text-bearing item files (work/items/, gitignored).

STATEMENT: `<subject> —<RELATION>→ <object>`, plus `; site <site>` when present. A protein shows as its
HGNC symbol, a protein state as `<symbol> phosphorylated at <site>`, a family as `<name> (protein
family)`, a small molecule by its ChEBI name, a drug by its ChEMBL preferred name (a complex as
`<name> (protein complex)`, a GO term by its label: P13 names neither).
Item id = "X-" + the first 10 hex of sha256("p2:" + stmt_id), + ":" + the corruption type for NEG items.
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_STORE = os.path.join(MM, "work", "store")
STORE = os.path.join(MM, "store")
ITEMS = os.path.join(MM, "work", "items")
RUNS = os.path.join(MM, "runs", "P2")


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def load():
    stmts = read_jsonl(os.path.join(WORK_STORE, "statements.jsonl"))
    ents = {e["id"]: e for e in read_jsonl(os.path.join(STORE, "entities.jsonl"))}
    with open(os.path.join(WORK_STORE, "pubmed-titles.json"), encoding="utf-8") as f:
        titles = json.load(f)
    return stmts, ents, titles


def admitted_va(s):
    """va-v1 'admitted': side B, not quarantined, validator-clean (true of the store), V1/V2/V3."""
    return s.get("side") == "B" and s["evidence"].get("verification") in ("V1", "V2", "V3")


def show(eid, ents):
    e = ents.get(eid) or {}
    kind, label = e.get("kind"), e.get("label") or eid
    if kind == "FAMILY":
        return f"{label} (protein family)"
    if kind == "COMPLEX":
        return f"{label} (protein complex)"
    return label


def statement_text(subject, relation, obj, site, ents):
    t = f"{show(subject, ents)} —{relation}→ {show(obj, ents)}"
    return t + (f"; site {site}" if site else "")


def item_id(stmt_id, ctype=None):
    h = hashlib.sha256(("p2:" + stmt_id).encode("utf-8")).hexdigest()[:10]
    return "X-" + h + (":" + ctype if ctype else "")


def dump_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")


def file_text(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)
