"""The RSI-4 precision list (HANDOFF-2026-10-13d §6 P6: M5 with flags) and M6 connectivity (§6 P7), T3b. Called by
tools/rsi4_store.py build and --check; no model call, no network.

P6: runs/RSI-4/new-pairs.json lists every distinct (mention name as written, ChEMBL id) a v6 hit RESOLVED via
RSI4_UNICHEM adds: its ChEBI ids, the ChEMBL preferred name of the parent (work/rsi4/molecules.json, not the matched
key), its outcomes and their RSI-1 diagnosis causes, and the RSI4_CANDIDATE rows behind it (an end whose entity the
pair's bridged hit names) with their statement ids. Names and ids only, never sentence text. Flags:
- F1 concentration: the pair is behind >= 10% or >= 5 of the new statements.
- F2 abbreviation: a name of <= 5 characters with >= 2 capitals. Its long forms come from the stored extraction of the
  pair's rows (else of its outcomes' papers): every string of work/<run>/extract/<pmid>.json, through
  tools/r3b_resolve.py extract_pairs (Schwartz-Hearst), short form == the name; when that holds none, from the
  extraction's stored input (title and abstract, work/items/<run>-extract.jsonl). Only the long form is written, with
  whether it shares a content word with the ChEMBL preferred name or a ChEBI name of the id (the rsi3_sources.chebi
  keys v5.1 matches on).
- F3 class term: ChEBI's ontology is not cached, so a lexical proxy: the last word of the mention's key or of a ChEBI
  name of the id is a role head (ROLE_HEADS), or the mention is written as a plural. UniChem maps structures, so a
  ChEBI role has no row; a set F3 records a class that slipped through, for the hand check.
Verdicts are hand-written in runs/RSI-4/new-pairs-verdicts.json ("<name> -> <id>": {verdict, reason}); a pair without
one is UNJUDGED.

P7 (M6), store statements only, ends read as entities (tools/rsi1_store.py end_entity, as M2); the graph is
undirected over entities, a statement joining its two ends. For a later store against an earlier one:
(a) the share of new statements (stmt_ids the earlier store lacks) whose two ends both occur in the earlier store;
(b) the entities new to the later store, and those of degree >= 2 (distinct neighbours in the later store);
(c) the earlier components the new statements merge (later components holding 2+ earlier ones; merges = the drop in
    their number), and the largest component's size before and after;
(d) the new (subject, object) pairs, directed, and those supported by 2+ distinct evidence PMIDs.
Pinned comparisons: RSI-1 (store/rsi1 against itself minus its RSI1_CANDIDATE rows), RSI-3 (store/rsi3 against
store/rsi1), RSI-4 (store/rsi4 against store/rsi3). Reported, not a gate.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_resolve as rv6  # noqa: E402  (installs rsi3_guard with no host, rsi4_guard with no URL)
import r3b_resolve as rb  # noqa: E402

rs3s, r4s, rs5 = rv6.rs3s, rv6.r4s, rv6.rs5
MM = r4s.MM
VERDICTS = os.path.join(MM, "runs", "RSI-4", "new-pairs-verdicts.json")
MOLECULES = os.path.join(MM, "work", "rsi4", "molecules.json")
RUNS = {"P3A": ("work/p3a/extract", "work/items/r3-extract.jsonl"),
        "P3C": ("work/p3c/extract", "work/items/r3c-extract.jsonl"),
        "P3E": ("work/p3e/extract", "work/items/r3e-extract.jsonl"),
        "R3F": ("work/p5n/r3f/extract", "work/items/r3f-extract.jsonl")}
PART_RUNS = {"r3e": ("P3A", "P3C", "P3E"), "r3f": ("R3F",)}
F1_SHARE, F1_ROWS = 0.10, 5
F2_MAX_LEN, F2_MIN_CAPS = 5, 2
ROLE_HEADS = {"agent", "agents", "agonist", "agonists", "antagonist", "antagonists", "inhibitor", "inhibitors", "drug",
              "drugs", "blocker", "blockers", "modulator", "modulators", "antipsychotic", "antipsychotics",
              "antidepressant", "antidepressants", "neuroleptic", "neuroleptics", "anaesthetic", "anesthetic",
              "neurotoxin", "toxin", "metabolite", "ligand", "ligands", "stimulant", "stimulants", "psychotropic"}
STOP = {"the", "and", "for", "with", "acid", "salt", "hydrochloride", "chloride", "sodium", "sulfate", "sulphate",
        "maleate", "hydrate", "anhydrous", "compound"}
STRUCTURE_NOTE = "UniChem src1src7 maps structures; every bridged ChEBI id has a UniChem row (P1 step 2)"


def bridged(h):
    return "unichem" in h["sources"]


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if len(w) >= 3 and not w.isdigit() and w not in STOP}


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


class Texts:
    """The stored extraction of a paper (every string of its statements) and that extraction's stored input."""

    def __init__(self):
        self.items = {}

    def extraction(self, run, pmid):
        p = os.path.join(MM, RUNS[run][0], pmid + ".json")
        return list(strings(r4s.read_json(p))) if os.path.exists(p) else []

    def extraction_input(self, run, pmid):
        if run not in self.items:
            self.items[run] = {str(r["pmid"]): [r.get("title") or "", r.get("abstract") or ""]
                               for r in r4s.read_jsonl(os.path.join(MM, RUNS[run][1]))}
        return self.items[run].get(pmid, [])

    def long_forms(self, name, places):
        """(source, sorted long forms) of the short form `name` over [(run, pmid)]: the extraction first."""
        for src in ("extraction", "extraction_input"):
            got = {lf for run, pmid in places for t in getattr(self, src)(run, pmid)
                   for sf, lf in rb.extract_pairs(t) if sf == name}
            if got:
                return src, sorted(got)
        return None, []


def chebi_names(ids):
    """ChEBI id -> its name keys in the index v5.1 matches on (tools/rsi3_sources.py chebi over the cached files)."""
    with open(rs5.rs3.SOURCES_JSON, encoding="utf-8") as f:
        src = {r["key"]: r for r in json.load(f)["sources"]}
    x, _y, _equiv = rs5.rs3.chebi(rs5.rs3.cached(src, "chebi_names"), rs5.rs3.cached(src, "chebi_xref"))
    out = collections.defaultdict(set)
    for k, v in x.ix.items():
        for i in set(v) & ids:
            out[i].add(k)
    return out


def is_plural(name):
    w = (re.findall(r"[A-Za-z]+", name or "") or [""])[-1]
    return len(w) > 4 and w.endswith("s") and w.islower() and not w.endswith(("ss", "us", "is"))


# ---------------------------------------------------------------- P6
def new_pairs(out, store_out, hits, dcause):
    by2, _ = rs3s.end_hits(hits)
    ment = rs3s.mentions(out)
    new = [r for r in r4s.read_jsonl(os.path.join(store_out, "statements-b.jsonl")) if "rsi4" in r]
    behind = collections.defaultdict(dict)
    for r in new:
        mrow = ment.get(r["stmt_id"]) or {}
        pmid = str(mrow.get("pmid"))
        for role, end in (("SUBJECT", "subject"), ("OBJECT", "object")):
            name, eid = (mrow.get("names") or {}).get(role), r4s.end_entity(r[end]["id"])
            if any(h["state"] == "RESOLVED" and h["id"] == eid and bridged(h) for h in by2.get((pmid, name), ())):
                behind[(name, eid)][r["stmt_id"]] = (r["extraction"]["run_id"], pmid)
    pairs = {}
    for h in hits:
        if h["state"] == "RESOLVED" and bridged(h):
            p = pairs.setdefault((h["name"], h["id"]), {"chebi": set(), "keys": set(), "parts": collections.Counter(),
                                                        "causes": collections.Counter(), "ctx": set()})
            p["chebi"].update(h["chebi"])
            p["keys"].add(h["key"])
            p["parts"][h["part"]] += 1
            p["causes"][dcause(h)] += 1
            p["ctx"].add((h["part"], str(h["ctx"])))
    mols = r4s.read_json(MOLECULES)
    names = chebi_names(set().union(*(p["chebi"] for p in pairs.values())) if pairs else set())
    verdicts = r4s.read_json(VERDICTS)["verdicts"] if os.path.exists(VERDICTS) else {}
    texts, rows = Texts(), []
    for (name, eid), p in pairs.items():
        rec = mols.get(eid.split(":", 1)[1]) or {}
        b = behind[(name, eid)]
        n = len(b)
        f1 = {"set": n >= F1_ROWS or (len(new) > 0 and n / len(new) >= F1_SHARE), "rows": n,
              "share": round(n / len(new), 4) if new else None}
        f2 = {"set": len(name) <= F2_MAX_LEN and sum(c.isupper() for c in name) >= F2_MIN_CAPS}
        if f2["set"]:
            places = sorted(set(b.values())) if b else sorted(
                (run, pmid) for part, pmid in p["ctx"] for run in PART_RUNS[part])
            src, lfs = texts.long_forms(name, [(run, pmid) for run, pmid in places if run in RUNS])
            label_words = words(rec.get("pref_name")).union(*(words(k) for c in p["chebi"] for k in names.get(c, ())))
            shared = sorted(set().union(*(words(lf) for lf in lfs)) & label_words) if lfs else []
            f2.update({"long_forms": lfs, "source": src, "searched": "rows" if b else "outcomes",
                       "shares_content_word": bool(shared), "shared_words": shared})
        heads = sorted({k for k in p["keys"] | {k for c in p["chebi"] for k in names.get(c, ())}
                        if k.split() and k.split()[-1] in ROLE_HEADS})
        f3 = {"set": bool(heads) or is_plural(name), "role_head_names": heads, "plural_mention": is_plural(name)}
        v = verdicts.get(f"{name} -> {eid}") or {"verdict": "UNJUDGED", "reason": None}
        rows.append({"name": name, "id": eid, "chebi": sorted(p["chebi"]), "chembl_label": rec.get("pref_name"),
                     "chembl_molecule_type": rec.get("molecule_type"), "keys": sorted(p["keys"]),
                     "outcomes": sum(p["parts"].values()), "outcomes_by_part": dict(sorted(p["parts"].items())),
                     "diagnosis_causes": dict(sorted(p["causes"].items())),
                     "rows": n, "stmt_ids": sorted(b), "flags": {"F1": f1, "F2": f2, "F3": f3},
                     "verdict": v["verdict"], "reason": v["reason"]})
    rows.sort(key=lambda x: (-x["rows"], x["name"], x["id"]))
    stmts = collections.defaultdict(set)
    for x in rows:
        stmts[x["verdict"]].update(x["stmt_ids"])
    cnt = rs3s.cnt
    return {"schema": "mechmap/rsi4-new-pairs/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-13d.md T3b",
            "resolution": rv6.VERSION,
            "unit": "distinct (mention name as written, ChEMBL id) over the v6 outcomes RESOLVED via RSI4_UNICHEM, both "
                    "parts; rows = store/rsi4 RSI4_CANDIDATE statements with an end the pair's bridged hit resolved",
            "flags_rule": {"F1": f"rows >= {F1_ROWS} or rows / new statements >= {F1_SHARE}",
                           "F2": f"len(name) <= {F2_MAX_LEN} and >= {F2_MIN_CAPS} capitals; long form by r3b_resolve "
                                 "extract_pairs (Schwartz-Hearst) over the stored extraction, else its stored input",
                           "F3": "lexical proxy (ChEBI ontology not cached): a role head word ending the mention key "
                                 "or a ChEBI name, or a plural mention; " + STRUCTURE_NOTE},
            "verdicts": "runs/RSI-4/new-pairs-verdicts.json, hand-written in T3b: ChEMBL preferred name, ChEBI id and "
                        "long form against the name",
            "new_statements": len(new), "pairs_total": len(rows), "pairs_with_rows": sum(1 for x in rows if x["rows"]),
            "statements_behind_pairs": len(set().union(*(set(x["stmt_ids"]) for x in rows))) if rows else 0,
            "flags_set": {f: sum(1 for x in rows if x["flags"][f]["set"]) for f in ("F1", "F2", "F3")},
            "pairs_by_verdict": cnt(x["verdict"] for x in rows),
            "statements_by_verdict": {k: len(v) for k, v in sorted(stmts.items())},
            "verdicts_without_a_pair": sorted(set(verdicts) - {f"{x['name']} -> {x['id']}" for x in rows}),
            "pairs": rows}


# ---------------------------------------------------------------- P7 (M6)
def ends(r):
    return r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"])


def components(rows):
    up = {}

    def find(a):
        up.setdefault(a, a)
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for r in rows:
        s, o = ends(r)
        up[find(s)] = find(o)
    return {e: find(e) for e in list(up)}


def connectivity(later, earlier, against):
    old_ids = {r["stmt_id"] for r in earlier}
    new = [r for r in later if r["stmt_id"] not in old_ids]
    known = {e for r in earlier for e in ends(r)}
    nb = collections.defaultdict(set)
    for r in later:
        s, o = ends(r)
        nb[s], nb[o]
        if s != o:
            nb[s].add(o)
            nb[o].add(s)
    new_ents = sorted(set(nb) - known)
    ce, cl = components(earlier), components(later)
    held = collections.defaultdict(set)
    for e, root in cl.items():
        if e in ce:
            held[root].add(ce[e])
    joined = [v for v in held.values() if len(v) >= 2]

    def largest(c):
        return max(collections.Counter(c.values()).values()) if c else 0
    old_pairs = {ends(r) for r in earlier}
    pm = collections.defaultdict(set)
    for r in later:
        pm[ends(r)].add(str(r["evidence"].get("pmid")))
    newp = [k for k in pm if k not in old_pairs]
    both = sum(1 for r in new if all(e in known for e in ends(r)))
    return {"against": against, "earlier_statements": len(earlier), "later_statements": len(later), "new_statements": len(new),
            "a_new_statements_both_ends_known": both, "a_share": round(both / len(new), 4) if new else None,
            "b_new_entities": len(new_ents), "b_new_entities_degree_2plus": sum(1 for e in new_ents if len(nb[e]) >= 2),
            "c_components_before": len(set(ce.values())), "c_components_after": len(set(cl.values())),
            "c_later_components_joining_2plus_earlier": len(joined),
            "c_earlier_components_merged": sum(len(v) for v in joined), "c_merges": sum(len(v) - 1 for v in joined),
            "c_largest_component_before": largest(ce), "c_largest_component_after": largest(cl),
            "c_largest_component_growth": largest(cl) - largest(ce),
            "d_new_pairs": len(newp), "d_new_pairs_2plus_pmids": sum(1 for k in newp if len(pm[k]) >= 2)}


def m6(store_rsi4):
    s1 = r4s.read_jsonl(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl"))
    s3 = r4s.read_jsonl(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl"))
    s4 = r4s.read_jsonl(os.path.join(store_rsi4, "statements-b.jsonl"))
    return {"rule": "P7 (method review #6, item 12): store statements only; ends as entities (rsi1_store end_entity); "
                    "undirected entity graph; degree = distinct neighbours in the later store; pairs (d) directed, "
                    "PMIDs from evidence.pmid; reported, not a gate",
            "RSI-1": connectivity(s1, [r for r in s1 if "rsi1" not in r],
                                  "store/rsi1 minus its RSI1_CANDIDATE rows"),
            "RSI-3": connectivity(s3, s1, "store/rsi1"),
            "RSI-4": connectivity(s4, s3, "store/rsi3")}
