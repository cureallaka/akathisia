"""The R3 store (HANDOFF-2026-10-06b P6, T5; registry/r3-slice-v1.json `resolution`; SPEC §4.2, §17 v1.5). No model
call; the extractor never judges and code assigns every id (tools/r3_resolve.py).

Inputs: runs/P3A/selection.json (the selected PMIDs), runs/P3A/extract/status.jsonl and work/p3a/extract/<pmid>.json
(the extractor's parsed answers), the PubMed records (tools/passb.py through net, profile P3A, cached),
runs/P3A/readouts-cleared.json, runs/P3A/slice-ids-check.json, the registry, store v3's entities, drugs.json.
Per extracted statement, in PMID order then answer order; the first failing step names the reason:
 1. EXTRACTION_MALFORMED: not an object; subject or object not an ENTITY object with a name; relation, state,
    system, polarity or claim_type not one of the prompt's values (system and species are not reasons: an unknown
    system is NOT_STATED). Dropped and counted.
 2. EXTRACTION_QUOTE_INVALID: the quote fails the quote rule (vocab-v2, passb.quote_passes) against the title and
    against the abstract. Dropped and counted.
 Every later reason quarantines the statement (work/store-r3/quarantine.jsonl; counted in store/r3):
 3. UNMAPPED_READOUT: a BEHAVIOUR_MEASURE end that is not the object of INCREASES_AMOUNT or DECREASES_AMOUNT, or whose
    name is not a CLEARED readout phrase of exactly one construct (gap register). Otherwise INCREASES_AMOUNT becomes
    CONTRIBUTES_TO (+1) and DECREASES_AMOUNT becomes INHIBITS (-1), the construct as object.
 4. UNRESOLVED_<ROLE> / AMBIGUOUS_<ROLE> (ROLE: SUBJECT, OBJECT, SUBJECT_PLACE, OBJECT_PLACE): r3_resolve.
 5. MEASURE_NOT_IN_LIST (a measure outside level, activity, firing_rate, expression, density, release, occupancy);
    VARIABLE_WITHOUT_PLACE (a molecule with a measure and no place; a cell population or region with a measure and no
    place is its own place).
 6. Sites (r3-slice-v1, SPEC §4.2): PHOSPHORYLATES / DEPHOSPHORYLATES need the object's site (NO_SITE), shown as
    mechanism.site with the object the protein; ACTIVE_FORM needs the subject's site (NO_SITE) and a protein; any other
    end with a site on a UniProt protein becomes its state `uniprot:<acc>@<R><n>:p`. A site that does not read as one
    residue and one position is SITE_UNPARSED; a site on a non-protein end is SITE_ON_NON_PROTEIN.
 7. STATE_WITHOUT_REGIMEN: a state other than GENERIC and NAIVE whose regimen has no non-empty field.
 8. VALIDATION_<code>: validate_v3.check on the full record (e.g. M05: a binding or agonism relation has no quant, which
    R3 never gives; M03: an R3 ACTIVE_FORM has no sign; M16: ADAPTS_* outside ADAPTED or withdrawal).
Variables: an end with a measure becomes `var:<entity>|<place>|<measure>`; context.region / context.cell_population
are the one UBERON / CL place among the two ends (null when none or two). Record (SPEC §4.2): sign from vocab-v3;
mechanism {via null, site}; context {species: P10 MeSH tag of the paper (passb.tag_species), system: the extractor's
value, preparation null, region, cell_population, compartment null, scope: P10 (passb.tag_scope)}; system_state
{state, regimen as written (null for GENERIC and NAIVE)}; timescale {onset UNKNOWN, reversal by P6's table from the
extractor's reversal text}; quant null; polarity; evidence {pmid, published (PubDate), quote, locus ABSTRACT,
verification V1}; extraction {R3, r3_extract, r3-extract-v1, P3A}; panel {NOT_JUDGED, null}; labels {tier and
source_class from tools/pubclass.mjs (store.pubclass), epistemic OBSERVED (SPECULATIVE for a PROPOSAL), provenance
DIRECT, claim_type, model_system null}; side B; stmt_id the content hash (mmlib.stmt_id). Duplicates keep one.
Outputs: work/store-r3/statements.jsonl (admitted, full), quarantine.jsonl (reason, the extracted statement), dropped
counts; store/r3/statements-b.jsonl (projection: evidence.quote -> quote_sha256, and the regimen -> {stated: the
fields given, text_sha256}), entities.jsonl, quarantine-counts.json, manifest.json. No wall-clock time.

    py -B discovery/mechmap/tools/r3_store.py build [--fetch]   # --fetch fills the caches (names, guard, PubMed)
    py -B discovery/mechmap/tools/r3_store.py --check           # rebuild offline to a temp dir, compare
"""
import collections
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items_v2 as iv  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3a  # noqa: E402
import passb  # noqa: E402
import r3_resolve as rr  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS = os.path.join(MM, "runs", "P3A")
WORK_R3 = os.path.join(MM, "work", "store-r3")
STORE_R3 = os.path.join(MM, "store", "r3")
EXTRACT_DIR = os.path.join(MM, "work", "p3a", "extract")
WORK_P3A = os.path.join(MM, "work", "p3a")
WORK_FILES = ["statements.jsonl", "quarantine.jsonl"]
STORE_FILES = ["statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json"]
TOOLS = ["r3_store.py", "r3_resolve.py", "passb.py", "names.py", "validate_v3.py", "validate.py", "mmlib.py",
         "resolve.py", "store.py", "pubclass.mjs", "net_p3a.py"]
VOCAB = load_registry("vocab-v3.json")
RELATIONS = ["BINDS", "AGONIZES", "PARTIAL_AGONIZES", "ANTAGONIZES", "INVERSE_AGONIZES", "MODULATES_POSITIVELY",
             "MODULATES_NEGATIVELY", "INHIBITS_TRANSPORT", "ACTIVATES", "INHIBITS", "INCREASES_AMOUNT",
             "DECREASES_AMOUNT", "PHOSPHORYLATES", "DEPHOSPHORYLATES", "ACTIVE_FORM", "FORMS_COMPLEX", "TRANSLOCATES",
             "EXPRESSED_IN", "PROJECTS_TO", "RELEASES", "EXCITES", "INHIBITS_FIRING", "ADAPTS_UP", "ADAPTS_DOWN",
             "NECESSARY_FOR", "SUFFICIENT_FOR"]  # the r3-extract-v1 prompt's list
KINDS = ["PROTEIN", "PROTEIN_FAMILY_OR_COMPLEX", "SMALL_MOLECULE", "DRUG", "CELL_POPULATION", "REGION", "BEHAVIOUR_MEASURE"]
STATES = ["GENERIC", "NAIVE", "ACUTE", "ADAPTED", "EARLY_WITHDRAWAL", "LATE_WITHDRAWAL"]
SYSTEMS = ["IN_VITRO_CELL_LINE", "PRIMARY_CULTURE", "SLICE", "IN_VIVO", "HUMAN", "NOT_STATED"]
POLARITY = ["SUPPORTS", "NULL_RESULT", "CONTRADICTS", "MIXED"]
CLAIMS = ["FINDING", "PROPOSAL"]
MEASURES = ["level", "activity", "firing_rate", "expression", "density", "release", "occupancy"]
REGIMEN_FIELDS = ("drug", "dose", "duration", "route")
READOUT_RELATIONS = {"INCREASES_AMOUNT": ("CONTRIBUTES_TO", "+1"), "DECREASES_AMOUNT": ("INHIBITS", "-1")}
REVERSAL_TABLE = [(("irreversib", "permanent", "did not recover"), "IRREVERSIBLE_REPORTED"),
                  (("month", "year"), "MONTHS_PLUS"), (("week",), "WEEKS"), (("day",), "DAYS"), (("hour",), "HOURS")]
RES1 = set(iv.RESIDUE)
RES3 = {v.lower(): k for k, v in iv.AA3.items()}
RESNAME = {v: k for k, v in iv.RESIDUE.items()}


class Q(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


# ---------------------------------------------------------------- small pure rules (selftest_p3a covers each)
def reversal_class(text):
    """P6's table, first match wins; no text -> UNKNOWN."""
    t = (text or "").lower()
    if not t.strip():
        return "UNKNOWN"
    for words, cls in REVERSAL_TABLE:
        if any(w in t for w in words):
            return cls
    return "UNKNOWN"


def parse_site(text):
    """'<R><n>' from a site as written (Thr34, Thr-34, T34, pT34, threonine 34, Ser(P)-133), else None; two different
    sites -> None."""
    t = (text or "").strip()
    if not t:
        return None
    found = set()
    for m in re.finditer(r"(?<![A-Za-z])p?([A-Z][a-z]{2})\s*(?:\(P\))?\s*[\-\s]?\s*(\d+)", t):
        r = RES3.get(m.group(1).lower())
        if r:
            found.add(r + str(int(m.group(2))))
    for m in re.finditer(r"(?<![A-Za-z])(" + "|".join(RESNAME) + r")\s*[\-\s]?\s*(\d+)", t, re.IGNORECASE):
        found.add(RESNAME[m.group(1).lower()] + str(int(m.group(2))))
    for m in re.finditer(r"(?<![A-Za-z0-9])p?([A-Z])(\d+)(?![A-Za-z0-9])", t):
        if m.group(1) in RES1:
            found.add(m.group(1) + str(int(m.group(2))))
    return found.pop() if len(found) == 1 else None


def regimen_of(reg):
    """The regimen as written ({drug, dose, duration, route}, empty fields None), or None when no field is given."""
    if not isinstance(reg, dict):
        return None
    out = {k: (str(reg.get(k)).strip() if reg.get(k) not in (None, "") and str(reg.get(k)).strip() else None) for k in REGIMEN_FIELDS}
    return out if any(out.values()) else None


def regimen_text(reg):
    """`<drug>, <dose>, <duration>, <route>` (the given fields, in that order)."""
    return ", ".join(reg[k] for k in REGIMEN_FIELDS if reg and reg.get(k))


def var_id(entity, place, measure):
    return f"var:{entity}|{place}|{measure}"


def parse_var(vid):
    """(entity, place, measure) of a var: id."""
    body = vid[len("var:"):]
    entity, place, measure = body.rsplit("|", 2)
    return entity, place, measure


def level_of(eid):
    """SPEC §7.1 / templates-v3 levels by id: chembl L0; uniprot, cx, fam L1 (they may also sit at L2 on a path);
    chebi, GO L2; CL L3; UBERON, proj L4; a variable by its place (CL L3, UBERON L4); construct L6."""
    if eid.startswith("var:"):
        _, place, _ = parse_var(eid)
        return "L3" if place.startswith("CL:") else "L4"
    for pre, lv in (("chembl:", "L0"), ("uniprot:", "L1"), ("cx:", "L1"), ("fam:", "L1"), ("chebi:", "L2"),
                    ("GO:", "L2"), ("CL:", "L3"), ("pop:", "L3"), ("UBERON:", "L4"), ("proj:", "L4"),
                    ("construct:", "L6")):
        if eid.startswith(pre):
            return lv
    return "OTHER"


def stmt_level(r):
    order = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "OTHER"]
    return max((level_of(r["subject"]["id"]), level_of(r["object"]["id"])), key=order.index)


def well_formed(s):
    """Step 1 (module docstring): True when the statement has the prompt's shape."""
    if not isinstance(s, dict):
        return False
    for end in ("subject", "object"):
        e = s.get(end)
        if not isinstance(e, dict) or not isinstance(e.get("name"), str) or not e["name"].strip() or e.get("kind") not in KINDS:
            return False
        if e.get("measure") not in (None, "") and not isinstance(e.get("measure"), str):
            return False
    return (s.get("relation") in RELATIONS and s.get("state") in STATES and s.get("polarity") in POLARITY
            and s.get("claim_type") in CLAIMS and isinstance(s.get("quote"), str))


def quote_ok(quote, title, abstract):
    return passb.quote_passes(quote, title or "") or passb.quote_passes(quote, abstract or "")


# ---------------------------------------------------------------- building one record
class Builder:
    """Turns extracted statements into records or quarantine reasons (module docstring)."""

    def __init__(self, pools, p10, entity_kind):
        self.pools, self.p10, self.kind_of = pools, p10, entity_kind
        self.mentions = collections.Counter()   # (pool kind, outcome state) per mention
        self.unmapped_readouts = collections.Counter()

    def _resolve(self, e, role):
        if e["kind"] == "BEHAVIOUR_MEASURE":
            raise Q("UNMAPPED_READOUT")
        o = self.pools.resolve(e["name"], e["kind"])
        self.mentions[(e["kind"], o.state)] += 1
        if o.state != "RESOLVED":
            raise Q(f"{o.state}_{role}")
        return o.id

    def _place(self, e, role):
        p = e.get("place")
        if p in (None, "") or not str(p).strip():
            return None
        o = self.pools.place(str(p))
        self.mentions[("PLACE", o.state)] += 1
        if o.state != "RESOLVED":
            raise Q(f"{o.state}_{role}_PLACE")
        return o.id

    def _end(self, e, role, relation):
        """(id as used in the record, mechanism site or None, place id or None) for one end."""
        eid = self._resolve(e, role)
        place = self._place(e, role)
        site_txt = e.get("site")
        has_site = site_txt not in (None, "") and str(site_txt).strip()
        mech_site = None
        if relation in ("PHOSPHORYLATES", "DEPHOSPHORYLATES") and role == "OBJECT":
            if not has_site:
                raise Q("NO_SITE")
            if not eid.startswith("uniprot:"):
                raise Q("SITE_ON_NON_PROTEIN")
            mech_site = parse_site(str(site_txt))
            if not mech_site:
                raise Q("SITE_UNPARSED")
        elif relation == "ACTIVE_FORM" and role == "SUBJECT":
            if not has_site:
                raise Q("NO_SITE")
            if not eid.startswith("uniprot:"):
                raise Q("SITE_ON_NON_PROTEIN")
            s = parse_site(str(site_txt))
            if not s:
                raise Q("SITE_UNPARSED")
            eid = f"{eid}@{s}:p"
        elif has_site:
            if not eid.startswith("uniprot:"):
                raise Q("SITE_ON_NON_PROTEIN")
            s = parse_site(str(site_txt))
            if not s:
                raise Q("SITE_UNPARSED")
            eid = f"{eid}@{s}:p"
        measure = e.get("measure")
        if measure not in (None, ""):
            if measure not in MEASURES:
                raise Q("MEASURE_NOT_IN_LIST")
            if place is None:
                if eid.startswith(("CL:", "UBERON:")):
                    place = eid
                else:
                    raise Q("VARIABLE_WITHOUT_PLACE")
            eid = var_id(eid, place, measure)
        return eid, mech_site, place

    def record(self, s, pmid, pub, mesh, pclass):
        """The full record for one well-formed, quote-valid statement; raises Q with the reason."""
        rel = s["relation"]
        subj, obj = s["subject"], s["object"]
        sign = VOCAB["relations"][rel]["sign"] if rel != "ACTIVE_FORM" else "UNKNOWN"
        if subj["kind"] == "BEHAVIOUR_MEASURE":
            self.unmapped_readouts["AS_SUBJECT"] += 1
            raise Q("UNMAPPED_READOUT")
        construct = None
        if obj["kind"] == "BEHAVIOUR_MEASURE":
            o = self.pools.readout(obj["name"])
            if rel not in READOUT_RELATIONS:
                self.unmapped_readouts["RELATION"] += 1
                raise Q("UNMAPPED_READOUT")
            if o.state != "RESOLVED":
                self.unmapped_readouts["TWO_CONSTRUCTS" if len(o.cands) > 1 else "NO_PHRASE"] += 1
                raise Q("UNMAPPED_READOUT")
            construct = o.id
            rel, sign = READOUT_RELATIONS[rel]
        s_id, _s_site, s_place = self._end(subj, "SUBJECT", rel)
        if construct:
            o_id, mech_site, o_place = construct, None, None
        else:
            o_id, mech_site, o_place = self._end(obj, "OBJECT", rel)
        state = s["state"]
        reg = regimen_of(s.get("regimen"))
        if state in ("GENERIC", "NAIVE"):
            reg = None
        elif reg is None:
            raise Q("STATE_WITHOUT_REGIMEN")
        places = [p for p in (s_place, o_place) if p]
        regions = sorted({p for p in places if p.startswith("UBERON:")})
        cells = sorted({p for p in places if p.startswith("CL:")})
        system = s.get("system") if s.get("system") in SYSTEMS else "NOT_STATED"
        claim = s["claim_type"]
        r = {
            "subject": {"id": s_id}, "relation": rel, "object": {"id": o_id}, "sign": sign,
            "mechanism": {"via": None, "site": mech_site},
            "context": {"species": passb.tag_species(mesh, self.p10), "system": system, "preparation": None,
                        "region": regions[0] if len(regions) == 1 else None,
                        "cell_population": cells[0] if len(cells) == 1 else None, "compartment": None,
                        "scope": passb.tag_scope(mesh, self.p10)},
            "system_state": {"state": state, "regimen": reg},
            "timescale": {"onset": "UNKNOWN", "reversal": reversal_class(s.get("reversal"))},
            "quant": None, "polarity": s["polarity"],
            "evidence": {"pmid": pmid, "published": pub, "quote": s["quote"], "locus": "ABSTRACT", "verification": "V1"},
            "extraction": {"route": "R3", "tool": "r3_extract", "tool_version": "r3-extract-v1", "run_id": "P3A"},
            "panel": {"state": "NOT_JUDGED", "registration": None},
            "labels": {"tier": (pclass or {}).get("tier"), "source_class": (pclass or {}).get("source_class"),
                       "epistemic": "SPECULATIVE" if claim == "PROPOSAL" else "OBSERVED", "provenance": "DIRECT",
                       "claim_type": claim, "model_system": None},
            "side": "B",
        }
        r["stmt_id"] = stmt_id(r)
        errs = validate_v3.check(r)
        if errs:
            raise Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r


def projection(r):
    p = copy.deepcopy(r)
    q = p["evidence"].pop("quote", None)
    if q is not None:
        p["evidence"]["quote_sha256"] = hashlib.sha256(q.encode("utf-8")).hexdigest()
    reg = p["system_state"].get("regimen")
    if reg:
        p["system_state"]["regimen"] = {"stated": [k for k in REGIMEN_FIELDS if reg.get(k)],
                                        "text_sha256": hashlib.sha256(json.dumps(reg, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()}
    return p


# ---------------------------------------------------------------- registry inputs
def read_json(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def cleared_readouts(path=os.path.join(RUNS, "readouts-cleared.json")):
    d = read_json(path)
    if d is None:
        raise FileNotFoundError("runs/P3A/readouts-cleared.json (P3) is missing")
    return d["cleared"]


def load_pools(nmx, ents, cleared, ok_ids):
    """r3_resolve.Pools from the registry, store v3's entities and the cleared readouts; UniProt names prefetched."""
    seeds = load_registry("seeds-v1.json")["rows"]
    prot_ids = sorted(e for e, x in ents.items() if x.get("kind") == "PROTEIN")
    nmx.prefetch_uniprot([nm.base_acc(e) for e in prot_ids])
    prot = {e: [ents[e].get("label") or ""] + list(nmx.protein_names(nm.base_acc(e))[1]) for e in prot_ids}
    fams = {e: [x.get("label") or ""] + list(x.get("names") or []) for e, x in ents.items() if x.get("kind") in ("FAMILY", "COMPLEX")}
    comps = {}
    for x in load_registry("r2-admission-v1.json")["small_molecule_endpoints"]["list"]:
        comps[x["id"]] = [x["label"]] + list(nmx.small_molecule_names(x["id"]))
    for d in read_json(os.path.join(MM, "runs", "P0", "engagement", "drugs.json"))["drugs"]:
        comps["chembl:" + d["chembl"]] = [d["label"]] + list(d.get("names") or [])
    regions, cells = rr.slice_rows(load_registry("r3-slice-v1.json"), ok_ids)
    guard = lambda eid, name: nmx.reason(eid, name)  # noqa: E731
    return rr.Pools(seeds, prot, fams, comps, regions, cells, cleared, guard)


def entity_rows(ids, ents, sl, readouts_reg):
    """store/r3/entities.jsonl: one row per id the admitted statements use."""
    places = {r["id"]: ("REGION", r["label"]) for r in sl["resolution"]["regions"]}
    places.update({r["id"]: ("CELL_POPULATION", r["label"]) for r in sl["resolution"]["cell_populations"]})
    constructs = {x["construct"] for x in readouts_reg["readouts"]}
    drugs = {"chembl:" + d["chembl"]: d["label"] for d in read_json(os.path.join(MM, "runs", "P0", "engagement", "drugs.json"))["drugs"]}
    small = {x["id"]: x["label"] for x in load_registry("r2-admission-v1.json")["small_molecule_endpoints"]["list"]}

    def base(eid):
        m = iv.STATE.match(eid)
        if m:
            b = ents.get(m.group(1)) or {}
            return {"id": eid, "kind": "PROTEIN_STATE", "label": f"{b.get('label') or m.group(1)} phosphorylated at {m.group(2)}{m.group(3)}"}
        if eid in ents:
            return {"id": eid, "kind": ents[eid].get("kind"), "label": ents[eid].get("label")}
        if eid in places:
            return {"id": eid, "kind": places[eid][0], "label": places[eid][1]}
        if eid in constructs:
            return {"id": eid, "kind": "CONSTRUCT", "label": eid.split(":", 1)[1].replace("-", " ")}
        if eid in drugs:
            return {"id": eid, "kind": "DRUG", "label": drugs[eid]}
        if eid in small:
            return {"id": eid, "kind": "SMALL_MOLECULE", "label": small[eid]}
        return {"id": eid, "kind": None, "label": None}

    out = []
    for eid in sorted(ids):
        if eid.startswith("var:"):
            e, p, m = parse_var(eid)
            be, bp = base(e), base(p)
            out.append({"id": eid, "kind": "VARIABLE", "entity": e, "place": p, "measure": m,
                        "label": f"{be['label']} {m.replace('_', ' ')} in {bp['label']}"})
        else:
            out.append(base(eid))
    return out


def tool_versions():
    out = {}
    for t in TOOLS:
        p = os.path.join(HERE, t)
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    return out


# ---------------------------------------------------------------- the build
def build(online=False, work_dir=WORK_R3, store_dir=STORE_R3):
    import store
    net_p3a.install()
    net.set_offline(not online)
    sel = read_json(os.path.join(RUNS, "selection.json"))
    status = {r["pmid"]: r for r in read_jsonl(os.path.join(RUNS, "extract", "status.jsonl"))}
    pmids = [p for p in sel["selected_for_extraction"]]
    kept = [p for q in sel["order"] for p in sel["queries"][q]["pmids"]]  # r3_select's request order: the same batches
    recs = passb.pubmed_records(kept, {})
    pc = store.pubclass({p: recs[p] for p in pmids if p in recs})
    ents = {e["id"]: e for e in read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    nmx = nm.Names(ents, guard_file=os.path.join(WORK_P3A, "guard-names.json"),
                   uniprot_file=os.path.join(WORK_P3A, "uniprot-names.json"))
    ok_ids = {r["id"] for r in read_json(os.path.join(RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    cleared = cleared_readouts()
    try:
        pools = load_pools(nmx, ents, cleared, ok_ids)
        answers = {}
        for p in pmids:
            if (status.get(p) or {}).get("status") == "OK":
                answers[p] = (read_json(os.path.join(EXTRACT_DIR, p + ".json")) or {}).get("statements") or []
        mentions = [(e.get("name"), e.get("kind")) for st in answers.values() for s in st if isinstance(s, dict)
                    for e in (s.get("subject"), s.get("object")) if isinstance(e, dict) and isinstance(e.get("name"), str)]
        nmx.prefetch_guard(pools.guard_names(mentions))
        p10 = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))["p10"]
        b = Builder(pools, p10, None)
        admitted, quarantine, dropped = {}, [], collections.Counter()
        n_extracted = 0
        for p in pmids:
            rec = recs.get(p) or {}
            for i, s in enumerate(answers.get(p, [])):
                n_extracted += 1
                if not well_formed(s):
                    dropped["EXTRACTION_MALFORMED"] += 1
                    continue
                if not quote_ok(s["quote"], rec.get("title"), rec.get("abstract")):
                    dropped["EXTRACTION_QUOTE_INVALID"] += 1
                    continue
                try:
                    r = b.record(s, p, rec.get("published"), rec.get("mesh") or [], pc.get(p))
                except Q as q:
                    quarantine.append({"pmid": p, "index": i, "reason": q.reason, "statement": s})
                    continue
                if r["stmt_id"] in admitted:
                    dropped["DUPLICATE"] += 1
                    continue
                admitted[r["stmt_id"]] = r
    finally:
        nmx.save()
    rows = sorted(admitted.values(), key=lambda r: r["stmt_id"])
    qreasons = collections.Counter(q["reason"] for q in quarantine)
    os.makedirs(work_dir, exist_ok=True)
    store.write_jsonl(os.path.join(work_dir, "statements.jsonl"), rows)
    store.write_jsonl(os.path.join(work_dir, "quarantine.jsonl"), quarantine)
    store.write_jsonl(os.path.join(store_dir, "statements-b.jsonl"), [projection(r) for r in rows])
    sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    ids = {r[k]["id"] for r in rows for k in ("subject", "object")}
    ids |= {p for i in list(ids) if i.startswith("var:") for p in parse_var(i)[:2]}  # a variable's entity and place
    ids |= {m.group(1) for i in list(ids) for m in [iv.STATE.match(i)] if m}       # a state's protein
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), entity_rows(ids, ents, sl, rdreg))
    st_counts = collections.Counter((status.get(p) or {}).get("status") or "NOT_RUN" for p in pmids)
    qc = {"dropped": dict(sorted(dropped.items())), "quarantined": dict(sorted(qreasons.items())),
          "quarantined_total": len(quarantine),
          "unmapped_readouts_by_cause": dict(sorted(b.unmapped_readouts.items())),
          "mentions_by_kind_and_outcome": {f"{k}:{o}": v for (k, o), v in sorted(b.mentions.items())}}
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qc)
    cnt = lambda f: dict(sorted(collections.Counter(f(r) for r in rows).items()))  # noqa: E731
    man = {"schema": "mechmap/r3-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-06b.md P6",
           "registry": ["r3-slice-v1.json", "r3-readouts-v1.json", "vocab-v3.json", "mappings-v2.json", "r2-admission-v1.json",
                        "seeds-v1.json"],
           "papers_selected": len(pmids), "papers_by_extraction_status": dict(sorted(st_counts.items())),
           "statements_extracted": n_extracted, "admitted": len(rows), "quarantined": len(quarantine),
           "dropped": dict(sorted(dropped.items())),
           "admitted_by_relation": cnt(lambda r: r["relation"]), "admitted_by_level": cnt(stmt_level),
           "admitted_by_state": cnt(lambda r: r["system_state"]["state"]),
           "admitted_by_claim_type": cnt(lambda r: r["labels"]["claim_type"]),
           "admitted_by_polarity": cnt(lambda r: r["polarity"]),
           "admitted_by_object_level": cnt(lambda r: level_of(r["object"]["id"])),
           "admitted_by_subject_level": cnt(lambda r: level_of(r["subject"]["id"])),
           "admitted_by_species": cnt(lambda r: r["context"]["species"]),
           "admitted_by_scope": cnt(lambda r: r["context"]["scope"]),
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "selection_sha256": sha_lf(os.path.join(RUNS, "selection.json"))}
    store.write_json(os.path.join(store_dir, "manifest.json"), man)
    return man, qc


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        build(False, w, s)
        bad = []
        for d_new, d_old, names in ((w, WORK_R3, WORK_FILES), (s, STORE_R3, STORE_FILES)):
            for n in names:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if n == "manifest.json":
                    ma, mb = read_json(a), read_json(b)
                    if ma != mb:
                        bad.append(n)
                elif not os.path.exists(b) or sha_lf(a) != sha_lf(b):
                    bad.append(n)
        print("r3_store --check: identical" if not bad else "r3_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        man, qc = build("--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "papers_by_extraction_status", "statements_extracted",
                                              "admitted", "quarantined", "dropped")}))
        print("by relation", json.dumps(man["admitted_by_relation"]))
        print("by level", json.dumps(man["admitted_by_level"]), "by state", json.dumps(man["admitted_by_state"]))
        print("quarantine", json.dumps(qc["quarantined"]))
        print("requests", net_p3a.counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
