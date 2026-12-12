"""P5p validation layer: roles and the extended starts (HANDOFF-2026-10-11 P2, T1; validation-v1.json `roles`,
`starts`, `trigger_classes`). No model call; network only through net_p5p (OLS4 and ChEMBL molecule/search.json).

    py -B discovery/mechmap/engine/val1/roles.py           # fetch what is not cached; write runs/P5P/roles.json, starts.json
    py -B discovery/mechmap/engine/val1/roles.py --check   # offline: exit 1 unless both regenerate byte for byte

Role drugs: every C-fact perturbation of registry/c-facts-v3.jsonl and every drug of controls-v1.json cause_side.
- ids: chembl: as given; compound/<name> through ChEMBL's search route (molecule/search.json?q=<name>&limit=100; a
  molecule counts when its pref_name or a synonym equals the name after resolve.py's norm; its parent id); one parent
  resolves it, none or several leave it UNRESOLVED (counted). A CHEBI: perturbation of kind CHEMICAL is a CLASS; every
  other perturbation (MODULATOR, STATE_CHANGE) is NOT_A_DRUG (read by gates G3, G8 and G9, never a start).
- roles: SEED_CAUSE CAUSE, SEED_TREAT TREAT, CONTROL_TREAT_NULL CONTROL_TREAT, cause_side CONTROL_CAUSE;
  CAUSE_NULL_EVIDENCE is reported beside the drug and is no role (it does not block class membership).
- classes (I9-1, I9-2): a CLASS stands for every start drug (engine v8's pass-2 start drugs plus the role drugs added
  below) whose ChEBI entry has the class, or an is_a descendant of it, as a has_role (RO_0000087) target, or is itself
  an is_a descendant of it. A drug's ChEBI id: chebi_of() (Brief correction C2: by OLS4 search, confirmed by InChIKey);
  its has_role targets and is_a ancestors come from its OLS4 v2 entity record (tools/chebi.py's URL); a class's is_a
  descendants from OLS4 v1 /terms/<iri>/descendants. Roles inherited through a drug's is_a ancestors are not read.
- precedence: a drug-level role (its own fact, or cause_side) outranks a class-level one: a class role the drug does
  not also hold at drug level is OUTRANKED and dropped. Drug-level TREAT with CONTROL_TREAT is MIXED_EVIDENCE in both.
  Two class-level roles are both kept (MULTI_CLASS_ROLE, I9-3).
- trigger classes, per state, for a CAUSE drug's own starts: D2_BLOCKADE (a Q1 drug, engine-x-v2's start rule) in
  ACUTE and ADAPTED; WITHDRAWAL_EMERGENT (a Q1 drug) in EARLY_WITHDRAWAL and LATE_WITHDRAWAL; SSRI_SNRI (ChEBI role
  CHEBI:50949 or a descendant, or a usable R1-ChEMBL INHIBITS or INHIBITS_TRANSPORT statement from the drug on SLC6A4
  or SLC6A2) in ACUTE and ADAPTED; CALCIUM_CHANNEL_BLOCKER (ChEBI role CHEBI:38215 or a descendant) in ACUTE and
  ADAPTED (I9-4); OTHER:<chembl id> for a CAUSE drug in none of those, in ACUTE and ADAPTED (I9-4); TCA_and_DEPLETER
  listed with zero members. A CAUSE start in a state with no class carries NONE: it counts in E_cause and adds no
  class (I9-5).
- starts: engine v8's pass-2 starts (identical to runs/P5Q/starts.json, checked) unchanged; each labelled with its
  drug's roles, else UNLABELLED. The lasting-adaptation starts are UNLABELLED (validation-v1 roles.UNLABELLED; their
  WITHDRAWAL_EMERGENT class is listed, never counted: I9-6). A role drug that is not a start drug and has at least one
  usable pass-2 statement as subject is an ADDED_START: L0 in ACUTE (question Q1) and ADAPTED, EARLY_WITHDRAWAL and
  LATE_WITHDRAWAL (question Q2; LATE_WITHDRAWAL with start kind LATE_WITHDRAWAL_STATEMENT, as engine v3's Q1 drugs),
  with basis CHEMBL_MECHANISM (its usable R1-ChEMBL statements, every target) and GTOPDB_ACTION (its GtoPdb 2026.3
  rows at DRD2 or ADORA2A, the targets engine v3 maps), and binds from engine v3's binds_of (I9-7); no lasting-
  adaptation start is added. Else NO_START (counted). Every start-to-target step is ENGAGEMENT_UNKNOWN.
Outputs carry ids, enum values and counts only; no path, vector or verdict is computed here.
"""
import collections
import json
import os
import re
import sys
import urllib.parse

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc, read_jsonl, route_name
from levels import LEVEL_NAMES
from search import Start
from starts3 import BINDS_BASES, Start3, binds_of  # noqa: F401
import net_p5p
import pool as poolmod

REG = os.path.join(MM, "registry")
RUN_DIR = os.path.join(MM, "runs", "P5P")
SCHEMA = "mechmap/p5p/{}/v1"
REGISTRY = "validation-v1.json"
CHEMBL_SEARCH = net_p5p.CHEMBL_SEARCH
OLS_V2 = "https://www.ebi.ac.uk/ols4/api/v2/ontologies/chebi/entities/"
OLS_V1_TERMS = "https://www.ebi.ac.uk/ols4/api/ontologies/chebi/terms/"
OLS_SEARCH = "https://www.ebi.ac.uk/ols4/api/search"
OBO = "http://purl.obolibrary.org/obo/"
INCHIKEY = "https://w3id.org/chemrof/inchi_key_string"
FORMULA = "https://w3id.org/chemrof/generalized_empirical_formula"
HAS_ROLE = OBO + "RO_0000087"
SUBCLASS = "http://www.w3.org/2000/01/rdf-schema#subClassOf"
ROLE_OF_FACT = {"SEED_CAUSE": "CAUSE", "SEED_TREAT": "TREAT", "CONTROL_TREAT_NULL": "CONTROL_TREAT"}
ROLES = ("CAUSE", "TREAT", "CONTROL_CAUSE", "CONTROL_TREAT")
CLASS_SSRI = "CHEBI:50949"
CLASS_CCB = "CHEBI:38215"
TRIGGER_CLASSES = ("D2_BLOCKADE", "WITHDRAWAL_EMERGENT", "SSRI_SNRI", "CALCIUM_CHANNEL_BLOCKER", "TCA_and_DEPLETER")
TRANSPORTERS = ("uniprot:P31645", "uniprot:P23975")  # SLC6A4, SLC6A2
SSRI_RELATIONS = ("INHIBITS", "INHIBITS_TRANSPORT")
STATES = ("ACUTE", "ADAPTED", "EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")
PRESENT = ("ACUTE", "ADAPTED")
ABSENT = ("EARLY_WITHDRAWAL", "LATE_WITHDRAWAL")
ROLE_FILE, STARTS_FILE = "roles.json", "starts.json"


def norm(s):
    """tools/resolve.py's norm."""
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def chebi_curie(n):
    return "CHEBI:" + str(n).split(":")[-1].split("_")[-1]


def iri(curie):
    return OBO + "CHEBI_" + curie.split(":", 1)[1]


def iri_curie(i):
    s = str(i)
    return "CHEBI:" + s[len(OBO) + 6:] if s.startswith(OBO + "CHEBI_") else None


def dq(s):
    return urllib.parse.quote(urllib.parse.quote(s, safe=""), safe="")


# ---------------------------------------------------------------- lookups (cached through net_p5p)
def chembl_search(q):
    return net_p5p.get_json(CHEMBL_SEARCH + "?" + urllib.parse.urlencode({"q": q, "limit": "100"}))


def resolve_compound(name):
    """(chembl: id or None, status RESOLVED | NO_MATCH | AMBIGUOUS | LOOKUP_FAILED, parents)."""
    try:
        body = chembl_search(name)
    except Exception:  # a tool failure, not an answer
        return None, "LOOKUP_FAILED", []
    k = norm(name)
    hits = [m for m in (body or {}).get("molecules") or []
            if norm(m.get("pref_name")) == k or any(norm(s.get("molecule_synonym")) == k for s in m.get("molecule_synonyms") or [])]
    parents = sorted({(m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or m["molecule_chembl_id"] for m in hits})
    if len(parents) == 1:
        return "chembl:" + parents[0], "RESOLVED", parents
    return None, ("NO_MATCH" if not parents else "AMBIGUOUS"), parents


def chembl_record(chembl_id):
    """The drug's own molecule record from molecule/search.json?q=<CHEMBL id>, or None."""
    cid = chembl_id.split(":", 1)[1]
    body = chembl_search(cid)
    for m in (body or {}).get("molecules") or []:
        if m.get("molecule_chembl_id") == cid:
            return m
    return None


def ols_search(name):
    url = OLS_SEARCH + "?" + urllib.parse.urlencode({"q": name, "ontology": "chebi", "exact": "true", "type": "class",
                                                     "rows": "20"})
    return ((net_p5p.get_json(url) or {}).get("response") or {}).get("docs") or []


def chebi_of(chembl_id):
    """(CHEBI:<n> or None, status, match level) - Brief correction C2: ChEMBL's molecule records hold no chebi_par_id,
    so the ChEBI entry is found by OLS4 search on the ChEMBL pref_name (a class whose label or exact synonym equals it
    after norm) and accepted only when its entity record's InChIKey equals the ChEMBL record's standard InChIKey: FULL,
    else CONNECTIVITY (the first block), else - for an entry with no InChIKey (a racemate) - FORMULA (its formula
    equals ChEMBL's full_molformula); the lowest CHEBI number among equal matches."""
    try:
        m = chembl_record(chembl_id)
    except Exception:
        return None, "LOOKUP_FAILED", None
    if m is None:
        return None, "NO_RECORD", None
    name = m.get("pref_name")
    ik = (m.get("molecule_structures") or {}).get("standard_inchi_key")
    formula = (m.get("molecule_properties") or {}).get("full_molformula")
    if not name or not ik:
        return None, "NO_NAME_OR_INCHIKEY", None
    try:
        docs = ols_search(name)
    except Exception:
        return None, "OLS_FAILED", None
    k = norm(name)
    cands = sorted({d["obo_id"] for d in docs if str(d.get("obo_id", "")).startswith("CHEBI:")
                    and (norm(d.get("label")) == k or any(norm(x) == k for x in d.get("exact_synonyms") or []))},
                   key=lambda c: int(c.split(":")[1]))
    best = {}
    for c in cands:
        ent = chebi_entity(c)
        if ent is None:
            continue
        cik = ent[3]
        if cik == ik:
            best.setdefault("FULL", c)
        elif cik and cik.split("-")[0] == ik.split("-")[0]:
            best.setdefault("CONNECTIVITY", c)
        elif not cik and formula and ent[4] == formula:
            best.setdefault("FORMULA", c)
    for level in ("FULL", "CONNECTIVITY", "FORMULA"):
        if level in best:
            return best[level], "OK", level
    return None, ("NO_LABEL_MATCH" if not cands else "NO_INCHIKEY_MATCH"), None


def chebi_entity(curie):
    """(has_role curies, is_a ancestor curies, label, InChIKey, formula) from the OLS4 v2 entity record, or None."""
    try:
        b = net_p5p.get_json(OLS_V2 + dq(iri(curie)))
    except Exception:
        return None
    if b is None:
        return None
    roles = set()
    for x in b.get(SUBCLASS) or []:
        if isinstance(x, dict) and x.get("http://www.w3.org/2002/07/owl#onProperty") == HAS_ROLE:
            c = iri_curie(x.get("http://www.w3.org/2002/07/owl#someValuesFrom"))
            if c:
                roles.add(c)
    anc = {c for c in (iri_curie(i) for i in b.get("directAncestor") or []) if c}
    label = b.get("label")
    if isinstance(label, list):
        label = label[0] if label else None
    def one(key):
        v = b.get(key)
        return (v[0] if v else None) if isinstance(v, list) else v
    return sorted(roles), sorted(anc), label, one(INCHIKEY), one(FORMULA)


def class_descendants(curie):
    """(sorted is_a descendant curies, label, pages) from OLS4 v1 /descendants (all pages), or (None, None, n)."""
    out, page, pages, label = set(), 0, 1, None
    while page < pages:
        url = OLS_V1_TERMS + dq(iri(curie)) + "/descendants?" + urllib.parse.urlencode({"size": "500", "page": str(page)})
        try:
            b = net_p5p.get_json(url)
        except Exception:
            return None, None, page
        if b is None:
            break
        for t in (b.get("_embedded") or {}).get("terms") or []:
            c = iri_curie(t.get("iri"))
            if c:
                out.add(c)
        pages = int((b.get("page") or {}).get("totalPages") or 1)
        page += 1
    ent = chebi_entity(curie)
    if ent is not None:
        label = ent[2]
    return sorted(out), label, page


# ---------------------------------------------------------------- the role drugs
def load_facts():
    return read_jsonl(os.path.join(REG, "c-facts-v3.jsonl"))


def load_controls():
    with open(os.path.join(REG, "controls-v1.json"), encoding="utf-8") as f:
        return json.load(f)


def perturbations(facts, controls):
    """id -> {"label", "kind", "facts": [...], "control_cause": bool}, over every C-fact perturbation and control."""
    out = {}
    for f in sorted(facts, key=lambda x: x["fact_id"]):
        p = f["perturbation"]
        row = out.setdefault(p["id"], {"label": p.get("label"), "kind": p.get("kind"), "facts": [], "control_cause": False})
        row["facts"].append({"fact_id": f["fact_id"], "role_full_run": f["role_full_run"], "effect": f.get("effect"),
                             "polarity": f.get("polarity"), "forms": f.get("forms")})
    for d in controls["cause_side"]["drugs"]:
        cid = "chembl:" + d["chembl"]
        row = out.setdefault(cid, {"label": d.get("label"), "kind": "DRUG", "facts": [], "control_cause": False})
        row["control_cause"] = True
    return dict(sorted(out.items()))


def classify_id(pid, row):
    """(resolution kind, chembl id or None, status, parents)."""
    if pid.startswith("chembl:"):
        return "DRUG", pid, "RESOLVED", []
    if pid.startswith("compound/"):
        cid, status, parents = resolve_compound(pid.split("/", 1)[1])
        return "DRUG", cid, status, parents
    if pid.startswith("CHEBI:") and row["kind"] == "CHEMICAL":
        return "CLASS", None, "CLASS", []
    return "NOT_A_DRUG", None, "NOT_A_DRUG", []


def drug_level_roles(row):
    roles = {ROLE_OF_FACT[f["role_full_run"]] for f in row["facts"] if f["role_full_run"] in ROLE_OF_FACT}
    if row["control_cause"]:
        roles.add("CONTROL_CAUSE")
    return roles


# ---------------------------------------------------------------- precedence
def precedence(drug_level, class_roles):
    """(final roles, kept (role, class) pairs, outranked pairs, flags) of one drug: a drug-level role outranks every
    class role it does not also hold at drug level; TREAT with CONTROL_TREAT is MIXED_EVIDENCE (both kept); two class
    roles with no drug-level role are both kept (MULTI_CLASS_ROLE)."""
    dl = set(drug_level)
    kept = {(r, cl) for r, cl in class_roles if not dl or r in dl}
    out = {(r, cl) for r, cl in class_roles if dl and r not in dl}
    roles = dl | {r for r, _ in kept}
    flags = []
    if "TREAT" in roles and "CONTROL_TREAT" in roles:
        flags.append("MIXED_EVIDENCE")
    if not dl and len({r for r, _ in kept}) > 1:
        flags.append("MULTI_CLASS_ROLE")
    return roles, kept, out, flags


# ---------------------------------------------------------------- the build
def _ssri(graph, drug):
    """stmt_ids of usable R1-ChEMBL INHIBITS / INHIBITS_TRANSPORT statements from the drug on SLC6A4 or SLC6A2."""
    return sorted(s for s, rec in graph.usable.items() if rec["subject"]["id"] == drug and rec["relation"] in SSRI_RELATIONS
                  and rec["object"]["id"] in TRANSPORTERS and route_name(rec) == "R1-ChEMBL")


def added_basis(pl, drug):
    """CHEMBL_MECHANISM (usable R1-ChEMBL statements from the drug, every target) and GTOPDB_ACTION (its GtoPdb rows at
    DRD2 or ADORA2A), as engine v2's basis rows."""
    rows = sorted({(e.stmt_id, e.relation, e.dst) for e in pl.graph.edges_from(drug) if e.route == "R1-ChEMBL"})
    basis = {}
    if rows:
        basis["CHEMBL_MECHANISM"] = [{"stmt_id": s, "relation": r, "target": t} for s, r, t in rows]
    gt = [x for x in (pl.gtopdb or {}).get("actions", {}).get(drug, ())]
    if gt:
        basis["GTOPDB_ACTION"] = [{"target": sym, "action": act, "ligand_id": lid} for sym, act, lid in gt]
    return basis


def added_starts(pl, drug, basis):
    out = []
    b = sorted(basis) or ["NONE"]
    for state in STATES:
        q = "Q1" if state == "ACUTE" else "Q2"
        kind = "LATE_WITHDRAWAL_STATEMENT" if state == "LATE_WITHDRAWAL" else None
        out.append(Start3(q, state, drug, 0, None, basis=b, binds=binds_of(basis, pl.inp.vocab, state), start_kind=kind))
    return out


def build(pl, facts=None, controls=None):
    """(roles doc, starts doc, extended Start3 list, drug table). Network through net_p5p only."""
    facts = load_facts() if facts is None else facts
    controls = load_controls() if controls is None else controls
    pert = perturbations(facts, controls)
    g = pl.graph
    start_drugs = sorted({st.node for st in pl.starts if st.node.startswith("chembl:")})
    q1 = set(pl.drugs["Q1"])

    # 1. ids
    entries, drug_roles, drug_via = {}, collections.defaultdict(set), collections.defaultdict(set)
    classes = []
    for pid, row in pert.items():
        kind, cid, status, parents = classify_id(pid, row)
        roles = sorted(drug_level_roles(row))
        entries[pid] = {"id": pid, "label": row["label"], "perturbation_kind": row["kind"], "resolution": kind,
                        "resolved": cid if cid else ("UNRESOLVED" if kind == "DRUG" else kind), "resolution_status": status,
                        "resolution_parents": ["chembl:" + p for p in parents] if len(parents) > 1 else [],
                        "facts": row["facts"], "control_cause": row["control_cause"], "roles_from_facts": roles}
        if kind == "DRUG" and cid:
            for r in roles:
                drug_roles[cid].add(r)
                drug_via[cid].add((r, pid))
        if kind == "CLASS" and roles:
            classes.append(pid)

    # 2. which role drugs start: START, ADDED_START or NO_START
    drug_level = {d: set(rs) for d, rs in drug_roles.items()}
    status, added, added_info = {}, [], {}
    for d in sorted(drug_level):
        if d in start_drugs:
            status[d] = "START"
            continue
        subj = poolmod.subject_statements(g, d)
        if not subj:
            status[d] = "NO_START"
            continue
        status[d] = "ADDED_START"
        basis = added_basis(pl, d)
        added += added_starts(pl, d, basis)
        added_info[d] = {"subject_statements": len(subj), "basis": {k: len(v) for k, v in sorted(basis.items())}}
    universe = sorted(set(start_drugs) | {d for d, s in status.items() if s == "ADDED_START"})

    # 3. ChEBI: ids, roles and ancestors of every start drug; descendants of every class
    chebi = {}
    for d in universe:
        c, cst, level = chebi_of(d)
        ent = chebi_entity(c) if c else None
        chebi[d] = {"chebi": c, "status": cst if ent is not None or c is None else "OLS_FAILED", "match": level,
                    "has_role": ent[0] if ent else [], "is_a": ent[1] if ent else []}
    class_info = {}
    for cl in sorted(set(classes) | {CLASS_SSRI, CLASS_CCB}):
        desc, label, pages = class_descendants(cl)
        class_info[cl] = {"label": label, "descendants": desc, "status": "OK" if desc is not None else "OLS_FAILED"}

    def member(d, cl):
        info, ci = chebi[d], class_info[cl]
        if ci["descendants"] is None:
            return False
        closure = set(ci["descendants"]) | {cl}
        return bool(closure & set(info["has_role"])) or bool(closure & set(info["is_a"]))

    # 4. class expansion and precedence
    class_roles = collections.defaultdict(set)
    class_members = {}
    for cl in classes:
        mem = [d for d in universe if member(d, cl)]
        class_members[cl] = mem
        for r in entries[cl]["roles_from_facts"]:
            for d in mem:
                class_roles[d].add((r, cl))
    final, outranked, flags = {}, {}, {}
    for d in sorted(set(drug_level) | set(class_roles)):
        roles, kept_cls, out_cls, f = precedence(drug_level.get(d, set()), class_roles.get(d, ()))
        final[d] = roles
        for r, cl in kept_cls:
            drug_via[d].add((r, cl))
        if out_cls:
            outranked[d] = sorted([r, cl] for r, cl in out_cls)
        flags[d] = f
    for d in final:
        if d not in status:
            status[d] = "START" if d in start_drugs else "NO_START"  # class members are start drugs by construction
    null_ev = sorted({p for p, row in pert.items() if any(f["role_full_run"] == "CAUSE_NULL_EVIDENCE" for f in row["facts"])})

    # 5. trigger classes per state (CAUSE drugs)
    def classes_of(d):
        base = {}
        ssri_m = _ssri(g, d)
        is_ssri = (chebi.get(d) and member(d, CLASS_SSRI)) or bool(ssri_m)
        is_ccb = bool(chebi.get(d)) and member(d, CLASS_CCB)
        for s in STATES:
            cs = set()
            if d in q1:
                cs.add("D2_BLOCKADE" if s in PRESENT else "WITHDRAWAL_EMERGENT")
            if is_ssri and s in PRESENT:
                cs.add("SSRI_SNRI")
            if is_ccb and s in PRESENT:
                cs.add("CALCIUM_CHANNEL_BLOCKER")
            base[s] = cs
        if not (d in q1 or is_ssri or is_ccb):
            for s in PRESENT:
                base[s].add("OTHER:" + d.split(":", 1)[1])
        return {s: sorted(v) or ["NONE"] for s, v in base.items()}, {"ssri_mechanism_statements": len(ssri_m)}

    trig, trig_basis = {}, {}
    for d in sorted(final):
        if "CAUSE" in final[d]:
            trig[d], trig_basis[d] = classes_of(d)
    trig_all = {d: classes_of(d)[0] for d in universe}  # N2: the classes a start drug would carry as a CAUSE

    # 6. the extended starts
    all_starts = sorted(list(pl.starts) + added, key=Start.key)
    added_keys = {st.key() for st in added}

    def start_label(st):
        if st.start_kind == "LASTING_ADAPTATION" or not st.node.startswith("chembl:"):
            return ["UNLABELLED"]
        return sorted(final.get(st.node, ())) or ["UNLABELLED"]

    def start_classes(st, labels):
        if st.start_kind == "LASTING_ADAPTATION":
            return ["WITHDRAWAL_EMERGENT"]  # listed, never counted (I9-6)
        if "CAUSE" not in labels:
            return []
        return trig[st.node].get(st.state, ["NONE"])

    srows = []
    for st in all_starts:
        lab = start_label(st)
        srows.append({"question": st.question, "state": st.state, "start": st.node, "start_level": LEVEL_NAMES[st.level],
                      "basis": list(st.basis), "start_sign": st.start_sign, "start_kind": st.start_kind,
                      "binds": dict(sorted(st.binds.items())), "origin_stmt_id": st.origin.stmt_id if st.origin else None,
                      "origin_drug": st.origin.src if st.origin else None, "added": st.key() in added_keys, "roles": lab,
                      "trigger_classes": start_classes(st, lab), "trigger_classes_counted": st.start_kind != "LASTING_ADAPTATION",
                      "engagement": "ENGAGEMENT_UNKNOWN"})

    # 7. documents
    drugs_tab = {}
    for d in sorted(set(final) | set(status)):
        drugs_tab[d] = {"roles": sorted(final.get(d, ())), "via": sorted([r, v] for r, v in drug_via.get(d, ())),
                        "outranked_class_roles": outranked.get(d, []), "flags": flags.get(d, []), "start_status": status[d],
                        "chebi": (chebi.get(d) or {}).get("chebi"), "chebi_status": (chebi.get(d) or {}).get("status", "NOT_LOOKED_UP"),
                        "chebi_match": (chebi.get(d) or {}).get("match"),
                        "q1_drug": d in q1, "cause_null_evidence": d in null_ev,
                        "trigger_classes": trig.get(d), "trigger_basis": trig_basis.get(d),
                        "added": added_info.get(d)}
    for pid, e in entries.items():
        if e["resolution"] == "CLASS":
            e["class_members"] = class_members.get(pid, [])
            e["class_status"] = class_info[pid]["status"]
            e["class_label_ols4"] = class_info[pid]["label"]
            e["class_descendants"] = len(class_info[pid]["descendants"] or [])
            e["start_status"] = None
        elif e["resolution"] == "DRUG" and e["resolved"] != "UNRESOLVED":
            d = e["resolved"]
            e["start_status"] = status.get(d)
            e["roles_final"] = sorted(final.get(d, ()))
            e["flags"] = flags.get(d, [])
            e["outranked_class_roles"] = outranked.get(d, [])
            e["trigger_classes"] = trig.get(d)
        else:
            e["start_status"] = "NO_START" if e["resolution"] == "DRUG" else None
    counts = role_counts(entries, drugs_tab, srows, class_members, trig)
    roles_doc = {
        "label": "BUILD", "schema": SCHEMA.format("roles"), "registry": REGISTRY, "network": "net_p5p (OLS4, ChEMBL search)",
        "rule": __doc__.split("Role drugs:", 1)[1].split("Outputs carry", 1)[0].strip(),
        "pass2_starts_equal_p5q_starts_json": starts_equal(pl),
        "trigger_class_names": list(TRIGGER_CLASSES), "tca_and_depleter_members": [],
        "classes": {cl: {"label_ols4": class_info[cl]["label"], "status": class_info[cl]["status"],
                         "descendants": len(class_info[cl]["descendants"] or []),
                         "members": class_members.get(cl, [m for m in universe if member(m, cl)])} for cl in sorted(class_info)},
        "counts": counts, "perturbations": list(entries.values()), "drugs": drugs_tab,
        "trigger_classes_if_cause": {"rule": "every start drug's trigger classes per state as if it were a CAUSE drug "
                                             "(N2 permutes labels; the classes stay with the drug)", "drugs": trig_all},
    }
    starts_doc = {"label": "BUILD", "schema": SCHEMA.format("starts"), "registry": REGISTRY,
                  "rule": "runs/P5Q/starts.json's starts (engine v8's pass-2 starts, identical) plus the ADDED_START drugs' "
                          "starts (roles.py docstring); each with its roles or UNLABELLED and, for CAUSE starts, its trigger "
                          "classes in its state; every start-to-target step ENGAGEMENT_UNKNOWN",
                  "counts": counts["starts"], "starts": srows}
    return roles_doc, starts_doc, all_starts, drugs_tab


def starts_equal(pl):
    with open(os.path.join(MM, "runs", "P5Q", "starts.json"), encoding="utf-8") as f:
        sj = json.load(f)
    return [(s["question"], s["state"], s["start"], s["origin_stmt_id"] or "") for s in sj["starts"]] == [st.key() for st in pl.starts]


def role_counts(entries, drugs_tab, srows, class_members, trig):
    c = {}
    c["perturbations_by_resolution"] = dict(sorted(collections.Counter(e["resolution"] for e in entries.values()).items()))
    c["unresolved"] = sorted(e["id"] for e in entries.values() if e["resolved"] == "UNRESOLVED")
    by = collections.Counter()
    for d, row in drugs_tab.items():
        for r in row["roles"] or ["NO_ROLE"]:
            by[f"{r}|{row['start_status']}"] += 1
    c["role_drugs_by_role_and_start_status"] = dict(sorted(by.items()))
    c["role_drugs"] = sum(1 for r in drugs_tab.values() if r["roles"])
    c["mixed_evidence"] = sorted(d for d, r in drugs_tab.items() if "MIXED_EVIDENCE" in r["flags"])
    c["multi_class_role"] = sorted(d for d, r in drugs_tab.items() if "MULTI_CLASS_ROLE" in r["flags"])
    c["outranked"] = sorted(d for d, r in drugs_tab.items() if r["outranked_class_roles"])
    c["class_members"] = {cl: len(m) for cl, m in sorted(class_members.items())}
    tc = collections.defaultdict(set)
    for d, per in trig.items():
        for s, cs in per.items():
            for cl in cs:
                tc[f"{s}|{cl}"].add(d)
    c["trigger_class_members_by_state"] = {k: len(v) for k, v in sorted(tc.items())}
    st = collections.Counter()
    for r in srows:
        for lab in r["roles"]:
            st[f"{r['question']}|{r['state']}|{lab}|{'ADDED' if r['added'] else 'P5Q'}"] += 1
    c["starts"] = {"total": len(srows), "added": sum(1 for r in srows if r["added"]),
                   "by_question_state_role_origin": dict(sorted(st.items()))}
    return c


# ---------------------------------------------------------------- the command line
def outputs(pl):
    roles_doc, starts_doc, _all, _tab = build(pl)
    return {ROLE_FILE: dumps_doc(roles_doc), STARTS_FILE: dumps_doc(starts_doc)}, roles_doc


def main(argv):
    check = "--check" in argv
    if check:
        net_p5p.set_offline()
    pl = poolmod.load_pool()
    files, doc = outputs(pl)
    if check:
        stale = []
        for name, text in sorted(files.items()):
            p = os.path.join(RUN_DIR, name)
            if not os.path.exists(p) or open(p, encoding="utf-8").read() != text:
                stale.append(name)
        print("roles --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    os.makedirs(RUN_DIR, exist_ok=True)
    for name, text in sorted(files.items()):
        with open(os.path.join(RUN_DIR, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("roles counts", json.dumps(doc["counts"], sort_keys=True))
    print("network", json.dumps(net_p5p.STATS, sort_keys=True), "live by endpoint (all runs)", json.dumps(net_p5p.counts(), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
