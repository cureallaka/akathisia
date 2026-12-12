"""P5y engine v2: starts (HANDOFF-2026-10-07 P6; engine-x-v2.json `starts`). Offline: reads the Guide to PHARMACOLOGY
bulk files that T2 saves in MM/work/cache/gtopdb/; never calls a web service.

Q1  ACUTE, from every drug (chembl:) in the usable statements with at least one basis at DRD2:
      A_SEED            an A-seed drug with a usable ANTAGONIZES, INVERSE_AGONIZES or PARTIAL_AGONIZES statement on
                        DRD2 or a family containing it (v1's rule, any route)
      CHEMBL_MECHANISM  an R1-ChEMBL statement of those relations on DRD2 or a family containing it
      GTOPDB_ACTION     a GtoPdb interaction at human DRD2 whose action is Antagonist, Inverse agonist or Partial agonist
Q2  the Q1 drugs in ADAPTED and in EARLY_WITHDRAWAL; LATE_WITHDRAWAL from the objects of their lasting adaptations
    (v1's withdrawal_starts), with the adaptation's sign; an UNKNOWN reversal starts nothing (gap register).
Q3  ACUTE, from ADORA2A (uniprot:P29274 at L1; basis TARGET) and every drug in the usable statements with a basis at
    ADORA2A: A_SEED (v1's rule: an A-seed drug with a drug-target statement on ADORA2A or a family containing it),
    CHEMBL_MECHANISM (any R1-ChEMBL statement on it) or GTOPDB_ACTION (any human ADORA2A interaction). The start's sign
    is +1 for an agonist or partial agonist and -1 for an antagonist or inverse agonist, from every basis; mixed or
    other actions give UNKNOWN. It is recorded on the start and its paths and never enters a net sign (it is not a step).
GtoPdb only qualifies a start and never adds an edge: a drug qualified only by GtoPdb reaches the map through its own
statements. starts.json carries the attribution and only ids, the target and the action.
"""
import csv
import hashlib
import os
import re

import graph2  # noqa: F401  (puts engine v1's modules on the import path)
from graph import LABEL, MM
from levels import LEVEL_NAMES
from search import Start
from search2 import Start2
from states2 import withdrawal_starts

DRD2 = "uniprot:P14416"
ADORA2A = "uniprot:P29274"
SYMBOLS = ("DRD2", "ADORA2A")
Q1_RELATIONS = ("ANTAGONIZES", "INVERSE_AGONIZES", "PARTIAL_AGONIZES")
Q1_ACTIONS = frozenset({"antagonist", "inverse agonist", "partial agonist"})
SIGN_BY_RELATION = {"AGONIZES": "+1", "PARTIAL_AGONIZES": "+1", "ANTAGONIZES": "-1", "INVERSE_AGONIZES": "-1"}
SIGN_BY_ACTION = {"agonist": "+1", "full agonist": "+1", "partial agonist": "+1", "antagonist": "-1", "inverse agonist": "-1"}
BASES = ("A_SEED", "CHEMBL_MECHANISM", "GTOPDB_ACTION")
GTOPDB_DIR = os.path.join(MM, "work", "cache", "gtopdb")
GTOPDB_URL = "https://www.guidetopharmacology.org/DATA/"
GTOPDB_FILES = ("interactions.csv", "ligand_id_mapping.csv")
GTOPDB_VERSION = "2026.3"
ATTRIBUTION = "Guide to PHARMACOLOGY 2026.3 (ODbL; contents CC BY-SA 4.0)"
CHEMBL_ID = re.compile(r"CHEMBL\d+")


# ---------------------------------------------------------------- the GtoPdb bulk files
def csv_rows(path, header_cell):
    """Rows of a GtoPdb bulk CSV as dicts keyed by lower-case column name. The header is the first row holding
    `header_cell`, since the files may open with a version line."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    for i, row in enumerate(rows):
        head = [c.strip().lower() for c in row]
        if header_cell in head:
            return [dict(zip(head, (c.strip() for c in r))) for r in rows[i + 1:] if any(c.strip() for c in r)]
    raise ValueError(f"{os.path.basename(path)}: no header row with {header_cell!r}")


def load_gtopdb(base=GTOPDB_DIR):
    """None when either file is absent, else {"actions": chembl: id -> sorted (target symbol, action, ligand id) for the
    human DRD2 and ADORA2A interactions, "sha256": file -> sha256}. The ChEMBL id comes from ligand_id_mapping.csv."""
    paths = {n: os.path.join(base, n) for n in GTOPDB_FILES}
    if not all(os.path.exists(p) for p in paths.values()):
        return None
    to_chembl = {}
    for r in csv_rows(paths["ligand_id_mapping.csv"], "ligand id"):
        ids = CHEMBL_ID.findall(r.get("chembl id", ""))
        if ids and r.get("ligand id"):
            to_chembl.setdefault(r["ligand id"], set()).update(ids)
    actions = {}
    for r in csv_rows(paths["interactions.csv"], "target gene symbol"):
        if r.get("target species", "").lower() != "human":
            continue
        symbols = {s.strip() for s in r.get("target gene symbol", "").split("|")}
        for sym in sorted(symbols & set(SYMBOLS)):
            for cid in sorted(to_chembl.get(r.get("ligand id"), ())):
                actions.setdefault("chembl:" + cid, set()).add((sym, r.get("action", ""), r.get("ligand id")))
    return {"actions": {k: sorted(v) for k, v in sorted(actions.items())},
            "sha256": {n: hashlib.sha256(open(p, "rb").read()).hexdigest() for n, p in sorted(paths.items())}}


# ---------------------------------------------------------------- starts
def edge_rows(edges):
    return sorted({(e.stmt_id, e.relation, e.dst) for e in edges})


def bases_at(graph, levels, inp, symbol, focus, q1):
    """drug -> {"basis": {basis: evidence rows}, "sign": start sign (Q3) or None} for the drugs with a basis at `symbol`."""
    gt = (inp.gtopdb or {}).get("actions", {})
    seeds = set(inp.a_seeds)
    out = {}
    for d in graph.drug_ids():
        edges = [e for e in graph.edges_from(d) if e.dst in focus]
        if q1:
            seed_e = [e for e in edges if e.relation in Q1_RELATIONS] if d in seeds else []
            chembl_e = [e for e in edges if e.route == "R1-ChEMBL" and e.relation in Q1_RELATIONS]
            gt_rows = [x for x in gt.get(d, ()) if x[0] == symbol and x[1].lower() in Q1_ACTIONS]
        else:
            seed_e = [e for e in edges if levels.is_drug_target(e)] if d in seeds else []
            chembl_e = [e for e in edges if e.route == "R1-ChEMBL"]
            gt_rows = [x for x in gt.get(d, ()) if x[0] == symbol]
        basis = {}
        if seed_e:
            basis["A_SEED"] = [{"stmt_id": s, "relation": r, "target": t} for s, r, t in edge_rows(seed_e)]
        if chembl_e:
            basis["CHEMBL_MECHANISM"] = [{"stmt_id": s, "relation": r, "target": t} for s, r, t in edge_rows(chembl_e)]
        if gt_rows:
            basis["GTOPDB_ACTION"] = [{"target": sym, "action": act, "ligand_id": lid} for sym, act, lid in gt_rows]
        if not basis:
            continue
        sign = None
        if not q1:
            known = {SIGN_BY_RELATION.get(e.relation) for e in seed_e + chembl_e} | {SIGN_BY_ACTION.get(x[1].lower()) for x in gt_rows}
            known.discard(None)
            sign = known.pop() if len(known) == 1 else "UNKNOWN"
        out[d] = {"basis": basis, "sign": sign}
    return out


def starts_of(graph, levels, inp):
    """(starts sorted by v1's Start.key, drugs {"Q1": ..., "Q3": ...} from bases_at, adaptations of the Q1 drugs)."""
    focus_d2 = graph.families_containing(DRD2) | {DRD2}
    focus_a2a = graph.families_containing(ADORA2A) | {ADORA2A}
    q1 = bases_at(graph, levels, inp, "DRD2", focus_d2, True)
    q3 = bases_at(graph, levels, inp, "ADORA2A", focus_a2a, False)
    starts = []
    for d, ev in sorted(q1.items()):
        basis = sorted(ev["basis"])
        starts += [Start2("Q1", "ACUTE", d, 0, focus_d2, basis=basis), Start2("Q2", "ADAPTED", d, 0, focus_d2, basis=basis),
                   Start2("Q2", "EARLY_WITHDRAWAL", d, 0, focus_d2, basis=basis)]
    lasting, unknown, other = withdrawal_starts(graph, sorted(q1))
    for edge, obj, sign in lasting:
        starts.append(Start2("Q2", "LATE_WITHDRAWAL", obj, levels.level_reached(obj, edge, "DRUG"), None, edge, sign,
                             basis=("LASTING_ADAPTATION",)))
    starts.append(Start2("Q3", "ACUTE", ADORA2A, 1, focus_a2a, basis=("TARGET",)))
    for d, ev in sorted(q3.items()):
        starts.append(Start2("Q3", "ACUTE", d, 0, focus_a2a, basis=sorted(ev["basis"]), start_sign=ev["sign"]))
    adapt = {"lasting": len(lasting), "unknown_reversal": len(unknown), "other_reversal": len(other), "unknown_edges": unknown}
    return sorted(starts, key=Start.key), {"Q1": q1, "Q3": q3}, adapt


def start_counts(starts):
    """"<question>|<state>" -> {"starts": n, <basis>: n} (a start counts once under every basis it has)."""
    out = {}
    for st in starts:
        row = out.setdefault(f"{st.question}|{st.state}", {"starts": 0})
        row["starts"] += 1
        for b in st.basis:
            row[b] = row.get(b, 0) + 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def starts_doc(starts, drugs, inp, pass_no=1):
    gt = inp.gtopdb
    return {
        "label": LABEL, "schema": "mechmap/p5y/starts/v1", "registry": "engine-x-v2.json", "pass": pass_no,
        "attribution": ATTRIBUTION,
        "gtopdb": None if gt is None else {"version": GTOPDB_VERSION, "files": {
            n: {"source": GTOPDB_URL + n, "sha256": s} for n, s in sorted(gt["sha256"].items())}},
        "rule": "engine-x-v2.json starts: GtoPdb only qualifies a start and never adds an edge; bases A_SEED (v1's rule), "
                "CHEMBL_MECHANISM, GTOPDB_ACTION; Q3 start sign +1 agonist or partial agonist, -1 antagonist or inverse agonist",
        "counts": start_counts(starts),
        "drugs": {q: {d: {"basis": ev["basis"], "start_sign": ev["sign"]} for d, ev in sorted(rows.items())}
                  for q, rows in sorted(drugs.items())},
        "starts": [{"question": st.question, "state": st.state, "start": st.node, "start_level": LEVEL_NAMES[st.level],
                    "basis": list(st.basis), "start_sign": st.start_sign,
                    "origin_stmt_id": st.origin.stmt_id if st.origin else None} for st in starts],
    }
