"""Shared helpers for the P2b item builders (HANDOFF-2026-10-05b P8; registry/va-v2.json).

Slots of a statement-check-v2 item: TITLE (the PubMed title), TEXT (va-v2 text_slot) and STATEMENT.
STATEMENT: P13's line (`<subject> —<RELATION>→ <object>`, `; site <site>`; items.show for each end) with every
site written as `<site> (<residue type>, human numbering)`, a protein state as `<symbol> phosphorylated at
<site ...>`, and ACTIVE_FORM as `<state> —ACTIVE_FORM (+1)→ <symbol>` (or (-1)).
TEXT, SIGNOR: the SENTENCE field, every ' | '-part (joined with ' | '), when some part names both entities;
otherwise the PubMed title and abstract (`<title> <abstract>`), kind ABSTRACT_FALLBACK. R2: the evidence sentence.
"Names" (va-v2, case-insensitive): an entity is named in a part when one of its names occurs there bounded by
non-alphanumerics; names = the SIGNOR name, the entity label (a protein's gene symbol) and, for a protein, its
UniProt gene synonyms (uniprot_names); names shorter than 2 characters are not used.
A site row's sentence "names a residue of that type": the part that names both entities also contains the
residue type with a position (Thr34, Thr-34, threonine 34, pThr34, T34, pT34; for the site's residue type).
Fresh items (va-v2): nothing a P2 panel judged (runs/P2/calibration-sc-v1.jsonl, runs/P2/va-sample-v1.jsonl) and
no statement sharing a PMID with one.
"""
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS = os.path.join(MM, "runs", "P2B")
WORK_V2 = os.path.join(MM, "work", "store-v2")
STORE_V2 = os.path.join(MM, "store", "v2")
TASK = "statement-check-v2"
RESIDUE = {"A": "alanine", "R": "arginine", "N": "asparagine", "D": "aspartate", "C": "cysteine", "Q": "glutamine",
           "E": "glutamate", "G": "glycine", "H": "histidine", "I": "isoleucine", "L": "leucine", "K": "lysine",
           "M": "methionine", "F": "phenylalanine", "P": "proline", "S": "serine", "T": "threonine", "W": "tryptophan",
           "Y": "tyrosine", "V": "valine"}
AA3 = {"A": "Ala", "R": "Arg", "N": "Asn", "D": "Asp", "C": "Cys", "Q": "Gln", "E": "Glu", "G": "Gly", "H": "His",
       "I": "Ile", "L": "Leu", "K": "Lys", "M": "Met", "F": "Phe", "P": "Pro", "S": "Ser", "T": "Thr", "W": "Trp",
       "Y": "Tyr", "V": "Val"}
STATE = re.compile(r"^(uniprot:[A-Z0-9]+)@([A-Z])(\d+):p$")


# ---------------------------------------------------------------- STATEMENT
def site_text(site):
    return f"{site} ({RESIDUE.get(site[0], site[0])}, human numbering)"


def show_v2(eid, ents):
    m = STATE.match(eid or "")
    if m:
        base = ents.get(m.group(1)) or {}
        return f"{base.get('label') or m.group(1)} phosphorylated at {site_text(m.group(2) + m.group(3))}"
    return it.show(eid, ents)


def statement_text(subject, relation, obj, site, ents, sign=None):
    rel = f"{relation} ({sign})" if relation == "ACTIVE_FORM" else relation
    t = f"{show_v2(subject, ents)} —{rel}→ {show_v2(obj, ents)}"
    return t + (f"; site {site_text(site)}" if site else "")


# ---------------------------------------------------------------- names and TEXT
def named(name, text):
    if not name or len(name) < 2:
        return False
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", text or "", re.IGNORECASE) is not None


def names_for(eid, signor_name, ents, syn):
    out = [signor_name or ""]
    base = STATE.match(eid or "")
    eid0 = base.group(1) if base else eid
    e = ents.get(eid0) or {}
    out.append(e.get("label") or "")
    if eid0 and eid0.startswith("uniprot:"):
        out.extend(syn.get(eid0.split(":", 1)[1], []))
    return [n for n in dict.fromkeys(out) if n]


def residue_named(site, text):
    if not site:
        return True
    r = site[0]
    words = [w for w in (AA3.get(r), RESIDUE.get(r)) if w]
    rx_words = re.compile(r"(?<![A-Za-z])p?(?:" + "|".join(words) + r")[\s\-]*\(?\d+", re.IGNORECASE)
    rx_one = re.compile(r"(?<![A-Za-z0-9])p?" + r + r"\d+(?![A-Za-z0-9])")
    return bool(rx_words.search(text or "") or rx_one.search(text or ""))


def signor_text(sentence, names_a, names_b, site, title, abstract):
    """(TEXT, kind, part index or None): the va-v2 SIGNOR text slot. kind SENTENCE when some part names both
    entities (the first such part is the one the site test reads), else ABSTRACT_FALLBACK."""
    parts = (sentence or "").split(" | ")
    for i, p in enumerate(parts):
        if any(named(n, p) for n in names_a) and any(named(n, p) for n in names_b):
            return " | ".join(parts), "SENTENCE", i
    return f"{title or ''} {abstract or ''}".strip(), "ABSTRACT_FALLBACK", None


def calibration_text(sentence, names_a, names_b, site):
    """Calibration frame steps 7-8 (va-v2): (TEXT, None) when some part names both entities and, for a site row,
    a part that names both also names a residue of the site's type; else (None, "NAMES" | "SITE")."""
    parts = (sentence or "").split(" | ")
    both = [p for p in parts if any(named(n, p) for n in names_a) and any(named(n, p) for n in names_b)]
    if not both:
        return None, "NAMES"
    if site and not any(residue_named(site, p) for p in both):
        return None, "SITE"
    return " | ".join(parts), None


def fresh(stmt_id, pmid, judged_ids, judged_pm):
    """va-v2 fresh_items_only: not judged by a P2 panel and no PMID shared with a judged item."""
    return stmt_id not in judged_ids and pmid not in judged_pm


# ---------------------------------------------------------------- UniProt gene synonyms (batched, cached)
def uniprot_names(accs, batch=100):
    """acc -> [gene synonyms] (primary symbol excluded; it is the entity label), one batched search per 100
    accessions: fields accession,gene_names."""
    out = {}
    todo = sorted({a.split("-")[0] for a in accs if a})
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        q = " OR ".join(f"accession:{a}" for a in chunk)
        url = ("https://rest.uniprot.org/uniprotkb/search?query=" + urllib.parse.quote(q, safe="-_.!~*'()")
               + "&fields=accession,gene_names&size=500&format=json")
        j = net.get_json(url)
        for r in j.get("results", []):
            acc = r.get("primaryAccession")
            syn = []
            for g in r.get("genes") or []:
                syn.extend(s.get("value") for s in g.get("synonyms") or [] if s.get("value"))
            out[acc] = sorted(set(syn))
    return out


# ---------------------------------------------------------------- fresh items
def p2_judged():
    """(stmt_ids, pmids) of every item a P2 panel judged."""
    ids, pms = set(), set()
    for f in ("calibration-sc-v1.jsonl", "va-sample-v1.jsonl"):
        for r in it.read_jsonl(os.path.join(MM, "runs", "P2", f)):
            ids.add(r["stmt_id"])
            if r.get("pmid"):
                pms.add(r["pmid"])
    return ids, pms


def load_v2():
    """(store v2 full admitted records, entities, titles, R1 abstracts)."""
    stmts = it.read_jsonl(os.path.join(WORK_V2, "statements.jsonl"))
    ents = {e["id"]: e for e in it.read_jsonl(os.path.join(STORE_V2, "entities.jsonl"))}
    with open(os.path.join(WORK_V2, "pubmed-titles.json"), encoding="utf-8") as f:
        titles = json.load(f)
    with open(os.path.join(WORK_V2, "pubmed-abstracts-r1.json"), encoding="utf-8") as f:
        abstracts = json.load(f)
    return stmts, ents, titles, abstracts
