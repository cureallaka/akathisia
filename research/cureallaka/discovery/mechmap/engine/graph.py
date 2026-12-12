"""P5x engine: the graph (HANDOFF-2026-10-06c P2). Deterministic and offline: no network call, no model call.

Nodes are entity ids. Each usable statement is one directed edge (FORMS_COMPLEX gives both directions) carrying
relation, sign (vocab-v3), state, timescale, species, verification, route, stmt_id, PMID and admission:
  TRAVERSE  a statement of a TRAVERSE route (routes-v4.json: R1-ChEMBL, R1-UniProt-CA)
  CLEARED   an R3 statement CLEARED in store/r3/gate.jsonl, or (pass 2) an R1-SIGNOR or R2 statement whose P5X
            on-demand verdict is CLEARED (gate-v2.json clearance)
  GATED     (pass 1 only) an R1-SIGNOR statement, or an R2 statement admitted by store/v2/admission.jsonl; pass 1
            never reads the P5X verdicts
A statement that is not usable is counted under the first reason that applies (EXCLUSION_REASONS order). Never
used: C-side records, PROPOSAL/BACKGROUND, V0/V4, the retired SIGNOR-derived ACTIVE_FORM statements (P2D-D3),
polarity other than SUPPORTS, OUT_OF_SCOPE statements outside context_generic_relations (templates-v3 scope rule),
and statements touching a node of no registered level (a bare CL:/UBERON:/pop: place, c:, or an unknown kind).
Quarantined records are never read as statements: they are not in the stores.

PHOSPHORYLATES(E, X, site s) gives the edge E -> X@s:p with sign +1 and DEPHOSPHORYLATES gives it with sign -1
(templates-v3 state_rule_v12); the protein state is formed only from a statement that names the site.
"""
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
REG = os.path.join(MM, "registry")

LABEL = "EXPLORATORY"
ROUTE_BY_TOOL = {"chembl_rest": "R1-ChEMBL", "uniprot_rest": "R1-UniProt-CA", "signor_getdata": "R1-SIGNOR"}
GATED_JUDGED_ROUTES = ("R1-SIGNOR", "R2")  # judged on demand (engine-x-v1 inputs.on_demand_gating)
PLACE_PREFIXES = ("CL:", "UBERON:", "pop:")
EXCLUSION_REASONS = (
    "SIDE_C", "CLAIM_TYPE", "VERIFICATION", "RETIRED_SIGNOR_ACTIVE_FORM", "POLARITY", "SCOPE",
    "RELATION_UNKNOWN", "NO_SITE", "UNLEVELLED_NODE", "ROUTE_NOT_USABLE", "R2_NOT_ADMITTED",
    "R3_NOT_CLEARED", "GATED_NOT_CLEARED",
)


def load_registry(name, reg=REG):
    with open(os.path.join(reg, name), encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def dumps_line(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def dumps_doc(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def jsonl_text(rows):
    return "".join(dumps_line(r) + "\n" for r in rows)


# ---------------------------------------------------------------- node kinds
def node_kind(nid):
    if "@" in nid:
        return "STATE"
    for prefix, kind in (("chembl:", "DRUG"), ("uniprot:", "PROTEIN"), ("fam:", "FAMILY"), ("cx:", "COMPLEX"),
                         ("chebi:", "CHEBI"), ("GO:", "GO"), ("var:", "VAR"), ("proj:", "PROJ"),
                         ("construct:", "CONSTRUCT"), ("c:", "C_TERM")):
        if nid.startswith(prefix):
            return kind
    if nid.startswith(PLACE_PREFIXES):
        return "PLACE"
    return "OTHER"


def var_parts(nid):
    """var:<entity>|<place>|<property> -> (entity, place, property); None when the id is not of that form."""
    if not nid.startswith("var:"):
        return None
    parts = nid[4:].split("|")
    return tuple(parts) if len(parts) == 3 else None


def node_place(nid):
    vp = var_parts(nid)
    return vp[1] if vp else None


def route_name(rec):
    ex = rec.get("extraction") or {}
    if ex.get("route") == "R1":
        return ROUTE_BY_TOOL.get(ex.get("tool"))
    return ex.get("route")


# ---------------------------------------------------------------- edges
class Edge:
    __slots__ = ("stmt_id", "src", "dst", "relation", "sign", "state", "onset", "reversal", "species",
                 "verification", "route", "admission", "pmid", "ctx_place", "reverse", "site")

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k))

    def key(self):
        return (self.stmt_id, self.reverse)


def edges_of(rec, admission):
    """The directed edges one usable statement gives (two for FORMS_COMPLEX)."""
    subj, obj, rel = rec["subject"]["id"], rec["object"]["id"], rec["relation"]
    site = (rec.get("mechanism") or {}).get("site")
    if rel in ("PHOSPHORYLATES", "DEPHOSPHORYLATES"):
        obj = f"{obj}@{site}:p"
    ctx = rec.get("context") or {}
    ev = rec.get("evidence") or {}
    ts = rec.get("timescale") or {}
    common = dict(stmt_id=rec["stmt_id"], relation=rel, sign=str(rec.get("sign")),
                  state=(rec.get("system_state") or {}).get("state"), onset=ts.get("onset"), reversal=ts.get("reversal"),
                  species=ctx.get("species") or "NOT_STATED", verification=ev.get("verification"),
                  route=route_name(rec), admission=admission, pmid=ev.get("pmid"),
                  ctx_place=ctx.get("cell_population") or ctx.get("region"), site=site)
    out = [Edge(src=subj, dst=obj, reverse=False, **common)]
    if rel == "FORMS_COMPLEX":
        out.append(Edge(src=obj, dst=subj, reverse=True, **common))
    return out


# ---------------------------------------------------------------- classification
class Inputs:
    """Everything classification needs, loaded from disk (load_inputs) or built in memory by the self-test."""

    def __init__(self, vocab, route_states, r2_admitted, r3_gate, p5x_cleared, records, entities, a_seeds, bridge):
        self.vocab = vocab
        self.route_states = route_states    # route name -> TRAVERSE | GATED | PENDING
        self.r2_admitted = r2_admitted      # set of stmt_id
        self.r3_gate = r3_gate              # stmt_id -> outcome
        self.p5x_cleared = p5x_cleared      # set of stmt_id CLEARED by the P5X verdicts
        self.records = records              # store records (store v3 projection + R3 projection)
        self.entities = entities            # id -> entity record (members for fam:/cx:)
        self.a_seeds = a_seeds              # sorted chembl: ids
        self.bridge = bridge


def classify(rec, inp, pass_no):
    """(admission, None) for a usable statement, else (None, reason)."""
    vocab = inp.vocab
    if rec.get("side") != "B":
        return None, "SIDE_C"
    if (rec.get("labels") or {}).get("claim_type") != "FINDING":
        return None, "CLAIM_TYPE"
    if (rec.get("evidence") or {}).get("verification") not in vocab["verification_traversed_default"]:
        return None, "VERIFICATION"
    route = route_name(rec)
    rel = rec.get("relation")
    if rel == "ACTIVE_FORM" and route == "R1-SIGNOR":
        return None, "RETIRED_SIGNOR_ACTIVE_FORM"
    if rec.get("polarity") != "SUPPORTS":
        return None, "POLARITY"
    if (rec.get("context") or {}).get("scope") == "OUT_OF_SCOPE" and rel not in vocab["context_generic_relations"]:
        return None, "SCOPE"
    if rel not in vocab["relations"]:
        return None, "RELATION_UNKNOWN"
    if rel in ("PHOSPHORYLATES", "DEPHOSPHORYLATES") and not (rec.get("mechanism") or {}).get("site"):
        return None, "NO_SITE"
    for end in (rec["subject"]["id"], rec["object"]["id"]):
        if node_kind(end) in ("PLACE", "C_TERM", "OTHER"):
            return None, "UNLEVELLED_NODE"
    state = inp.route_states.get(route)
    if state == "TRAVERSE":
        return "TRAVERSE", None
    if state != "GATED":
        return None, "ROUTE_NOT_USABLE"
    if route == "R3":
        return ("CLEARED", None) if inp.r3_gate.get(rec["stmt_id"]) == "CLEARED" else (None, "R3_NOT_CLEARED")
    if route == "R2" and rec["stmt_id"] not in inp.r2_admitted:
        return None, "R2_NOT_ADMITTED"
    if route not in GATED_JUDGED_ROUTES:
        return None, "ROUTE_NOT_USABLE"
    if pass_no == 1:
        return "GATED", None  # pass 1 never reads the P5X verdicts, so --check rebuilds the same queue after T4
    return ("CLEARED", None) if rec["stmt_id"] in inp.p5x_cleared else (None, "GATED_NOT_CLEARED")


class Graph:
    """Adjacency in stmt_id order, plus family membership (vocab-v3 family_ids, from the stores' entities)."""

    def __init__(self, inp, pass_no):
        self.pass_no = pass_no
        self.inp = inp
        self.excluded = {r: 0 for r in EXCLUSION_REASONS}
        self.admission_counts = {}
        self.usable = {}     # stmt_id -> record
        self.admission = {}  # stmt_id -> TRAVERSE | CLEARED | GATED
        out = {}
        for rec in inp.records:
            adm, reason = classify(rec, inp, pass_no)
            if adm is None:
                self.excluded[reason] += 1
                continue
            self.usable[rec["stmt_id"]] = rec
            self.admission[rec["stmt_id"]] = adm
            self.admission_counts[adm] = self.admission_counts.get(adm, 0) + 1
            for e in edges_of(rec, adm):
                out.setdefault(e.src, []).append(e)
        for lst in out.values():
            lst.sort(key=Edge.key)
        self.out = out
        members, parents = {}, {}
        for eid, ent in inp.entities.items():
            if node_kind(eid) in ("FAMILY", "COMPLEX") and ent.get("members"):
                members[eid] = sorted(set(ent["members"]))
                for m in members[eid]:
                    parents.setdefault(m, set()).add(eid)
        self.members = members
        self.parents = {k: sorted(v) for k, v in parents.items()}

    def edges_from(self, node):
        return self.out.get(node, [])

    def family_steps(self, node):
        """(direction, target) pairs: UP from a protein to each family or complex containing it, DOWN from a family
        or complex to each member; targets sorted by id."""
        kind = node_kind(node)
        if kind == "PROTEIN":
            return [("UP", f) for f in self.parents.get(node, [])]
        if kind in ("FAMILY", "COMPLEX"):
            return [("DOWN", m) for m in self.members.get(node, [])]
        return []

    def families_containing(self, protein):
        return set(self.parents.get(protein, []))


# ---------------------------------------------------------------- loading from disk
def store_records(mm=MM):
    return read_jsonl(os.path.join(mm, "store", "v3", "statements-b.jsonl.gz")) + \
        read_jsonl(os.path.join(mm, "store", "r3", "statements-b.jsonl"))


def store_entities(mm=MM):
    ents = {}
    for p in (os.path.join(mm, "store", "v3", "entities.jsonl"), os.path.join(mm, "store", "r3", "entities.jsonl")):
        for e in read_jsonl(p):
            ents.setdefault(e["id"], e)
    return ents


def p5x_verdicts_path(mm=MM):
    return os.path.join(mm, "runs", "P5X", "judging", "verdicts.jsonl")


def p5x_cleared(mm=MM):
    """stmt_ids whose P5X on-demand verdict is CLEARED (gate-v2.json clearance; G0's combine() runs in the panel)."""
    p = p5x_verdicts_path(mm)
    if not os.path.exists(p):
        return set()
    return {r["stmt_id"] for r in read_jsonl(p) if r.get("final_state") == "CLEARED" and r.get("stmt_id")}


def load_inputs(mm=MM, with_verdicts=True):
    reg = os.path.join(mm, "registry")
    routes = load_registry("routes-v4.json", reg)
    route_states = {r["route"]: r["state"] for r in routes["routes"]}
    r2 = {r["stmt_id"] for r in read_jsonl(os.path.join(mm, "store", "v2", "admission.jsonl")) if r.get("admitted")}
    r3_gate = {r["stmt_id"]: r["outcome"] for r in read_jsonl(os.path.join(mm, "store", "r3", "gate.jsonl"))}
    drugs = json.load(open(os.path.join(mm, "runs", "P0", "engagement", "drugs.json"), encoding="utf-8"))["drugs"]
    a_seeds = sorted({"chembl:" + d["chembl"] for d in drugs})
    return Inputs(vocab=load_registry("vocab-v3.json", reg), route_states=route_states, r2_admitted=r2,
                  r3_gate=r3_gate, p5x_cleared=p5x_cleared(mm) if with_verdicts else set(),
                  records=store_records(mm), entities=store_entities(mm), a_seeds=a_seeds,
                  bridge=load_registry("bridge-v1.json", reg))


def gate_open(mm=MM):
    return load_registry("routes-v4.json", os.path.join(mm, "registry")).get("gate", {}).get("state") == "OPEN"
