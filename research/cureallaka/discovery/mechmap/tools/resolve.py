"""Entity resolution for the Mechanism Map P2 store (HANDOFF-2026-10-05 P6; SPEC §4.1, v1.1 families).

Order (P6): (1) the source's own grounding; (2) a name only through G0 v2's resolve-nodes-v2 logic
(discovery/schema/g0/tools/resolve-nodes-v2.mjs: reviewed alias table first, then name variants,
UniProt gene_exact/protein_name, ChEMBL synonyms with parent collapse, OLS4 own-ontology filter);
(3) never choose among candidates (AMBIGUOUS).

  INDRA db_refs: UP (human) > HGNC -> UniProt > [non-human UP -> human orthologue] > FPLX ->
                 fam:FPLX:<name> > CHEBI -> chebi:<n> > CHEMBL -> chembl:<id> > GO.
  A small molecule with a ChEMBL id whose molecule has max_phase >= 1 is a drug (chembl:); otherwise
  it is chebi: (the agent's CHEBI, else the molecule's chebi_par_id).
  SIGNOR: UNIPROT; CHEBI; SIGNOR-PF / SIGNOR-C through a FamPlex equivalence first, else a unique
  curated Complex Portal match (cx:), else fam:SIGNOR:<id> (members: SIGNOR's member list, which no
  sanctioned request returns -> NO_FAMILY_MEMBERS).
  ChEMBL targets: SINGLE PROTEIN -> uniprot:; PROTEIN FAMILY / SELECTIVITY GROUP -> fam: (the FPLX
  id when the member set is identical); PROTEIN COMPLEX -> cx:; any other type -> NON_PROTEIN_TARGET.
  Protein states: exactly one phosphorylation with residue and position -> uniprot:<acc>@<res><pos>:p;
  more than one modification -> MULTI_MOD; any other single modification, a mutation or a bound
  condition cannot be expressed in the id scheme -> UNRESOLVED.
  Ids are species-agnostic: a non-human protein maps to its human orthologue by exact gene symbol
  (UniProt, human, reviewed, unique; compared case-insensitively), else NO_HUMAN_ORTHOLOGUE.

Network goes through net.py (cached; offline = cache miss raises). Lookups are batched over sorted
key sets so an offline rebuild issues the same URLs.
"""
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
from famplex import FamPlex  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
G0_ALIASES = os.path.join(ROOT, "discovery", "schema", "g0", "v2", "aliases-v1.json")
UNIPROT_FIELDS = "accession,gene_primary,organism_id,reviewed,xref_hgnc,cc_alternative_products"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
BATCH_UNIPROT = 100
BATCH_CHEMBL = 40
SMALL_MOLECULE_NS = ("PUBCHEM", "HMDB", "LINCS", "DRUGBANK", "CAS")
AA3 = {"Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C", "Gln": "Q", "Glu": "E", "Gly": "G", "His": "H",
       "Ile": "I", "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P", "Ser": "S", "Thr": "T", "Trp": "W",
       "Tyr": "Y", "Val": "V"}


class Quarantine(Exception):
    """A closed-list quarantine reason (P12)."""

    def __init__(self, reason, detail=""):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail


def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def site_code(residue, position):
    """('Thr'|'T'|'threonine', '34') -> 'T34'; None when either part is missing."""
    if not residue or not position:
        return None
    r = str(residue).strip()
    if len(r) == 1 and r.upper() in "ACDEFGHIKLMNPQRSTVWY":
        one = r.upper()
    else:
        one = AA3.get(r[:3].capitalize())
    pos = str(position).strip()
    return f"{one}{pos}" if one and pos.isdigit() else None


def signor_site(residue):
    """SIGNOR RESIDUE 'Thr34' -> 'T34' (P8); None when absent or unparseable."""
    m = re.match(r"^([A-Za-z]{3})(\d+)$", str(residue or "").strip())
    return site_code(m.group(1), m.group(2)) if m else None


# ---------------------------------------------------------------- lookups (network, batched)
class Lookups:
    def __init__(self):
        self.acc = {}       # accession (primary or secondary) -> entry dict
        self.gene = {}      # SYMBOL upper -> [entry dict] (human, reviewed, gene_primary match)
        self.genes_done = set()
        self.accs_done = set()
        self.mol = {}       # CHEMBL id -> molecule dict
        self.tgt = {}       # CHEMBL target id -> target dict
        self.doc = {}       # document chembl id -> {pubmed_id, year}
        self.cp = {}        # accession -> [complex elements]
        self.ols = {}       # (ontology, name) -> docs
        self.chebi = {}     # chebi number -> label
        self.cap_hits = 0   # lookups refused because a host's request cap was reached (-> unresolved)
        self.http_failures = 0  # lookups whose final answer (after net.py's retries) was not HTTP 200

    def _get_json(self, url):
        """net.get_json, but a reached request cap or a final HTTP failure (a tool failure, COMMON RULES
        rule 4, cached by net.py so a rebuild replays it) returns None, counted, instead of raising."""
        try:
            return net.get_json(url)
        except net.CapReached:
            self.cap_hits += 1
            return None
        except (net.ToolFailure, ValueError):  # ValueError: a 200 whose body is not JSON
            self.http_failures += 1
            return None

    def _json_body(self, rec):
        """The parsed JSON body of a 200 record, else None (a non-JSON 200 body counts as a failure)."""
        if rec["status"] != 200:
            return None
        try:
            return json.loads(rec["body"])
        except ValueError:
            self.http_failures += 1
            return None

    def _get(self, url):
        try:
            return net.get(url)
        except net.CapReached:
            self.cap_hits += 1
            return {"status": 0, "body": ""}

    # UniProt -----------------------------------------------------------
    @staticmethod
    def _entry(r):
        genes = r.get("genes") or []
        gp = ((genes[0] if genes else {}).get("geneName") or {}).get("value")
        org = (r.get("organism") or {}).get("taxonId")
        hgnc = sorted(x["id"].split(":")[-1] for x in r.get("uniProtKBCrossReferences", []) if x.get("database") == "HGNC")
        iso = []
        for c in r.get("comments", []) or []:
            if c.get("commentType") == "ALTERNATIVE PRODUCTS":
                for i in c.get("isoforms", []) or []:
                    iso.append({"ids": list(i.get("isoformIds") or []), "name": (i.get("name") or {}).get("value"),
                                "synonyms": [s.get("value") for s in i.get("synonyms", []) or []]})
        return {"acc": r.get("primaryAccession"), "gene": gp,
                "taxon": org, "reviewed": "reviewed" in str(r.get("entryType", "")).lower() and "unreviewed" not in str(r.get("entryType", "")).lower(),
                "hgnc": hgnc, "isoforms": iso}

    def _uniprot_search(self, query, full=False):
        url = ("https://rest.uniprot.org/uniprotkb/search?query=" + urllib.parse.quote(query, safe="-_.!~*'()")
               + ("" if full else "&fields=" + UNIPROT_FIELDS) + "&size=500&format=json")
        j = self._get_json(url) or {}
        out = []
        for r in j.get("results", []):
            e = self._entry(r)
            e["sec"] = list(r.get("secondaryAccessions") or [])
            out.append(e)
        return out

    def _search_keys(self, keys, make_query, full=False):
        """One search for a sorted key batch; a page that may be full (500) is split in halves."""
        res = self._uniprot_search(make_query(keys), full)
        if len(res) >= 500 and len(keys) > 1:
            h = len(keys) // 2
            return self._search_keys(keys[:h], make_query, full) + self._search_keys(keys[h:], make_query, full)
        return res

    def prefetch_accessions(self, accs):
        todo = sorted({a.split("-")[0] for a in accs if a} - self.accs_done)
        for i in range(0, len(todo), BATCH_UNIPROT):
            chunk = todo[i:i + BATCH_UNIPROT]
            for e in self._search_keys(chunk, lambda ks: " OR ".join(f"accession:{a}" for a in ks)):
                self.acc.setdefault(e["acc"], e)
            # a secondary (merged) accession matches an entry with another primary accession: one batched
            # sec_acc search (full entries, which list their secondary accessions); mapped only when unique
            miss = [a for a in chunk if a not in self.acc]
            if miss:
                hits = self._search_keys(miss, lambda ks: " OR ".join(f"sec_acc:{a}" for a in ks), full=True)
                for a in miss:
                    m = [e for e in hits if a in e["sec"]]
                    if len(m) == 1:
                        self.acc[a] = m[0]
            self.accs_done.update(chunk)

    def prefetch_genes(self, symbols):
        todo = sorted({s.upper() for s in symbols if s and re.match(r"^[A-Za-z0-9][A-Za-z0-9\-\.]*$", s)} - self.genes_done)
        for i in range(0, len(todo), BATCH_UNIPROT):
            chunk = todo[i:i + BATCH_UNIPROT]
            mk = lambda ks: "(" + " OR ".join(f"gene_exact:{s}" for s in ks) + ") AND organism_id:9606 AND reviewed:true"  # noqa: E731
            for e in self._search_keys(chunk, mk):
                if e["gene"] and e["gene"].upper() in chunk and e["taxon"] == 9606 and e["reviewed"]:
                    lst = self.gene.setdefault(e["gene"].upper(), [])
                    if e["acc"] not in [x["acc"] for x in lst]:
                        lst.append(e)
                    self.acc.setdefault(e["acc"], e)
            self.genes_done.update(chunk)

    def accession(self, a):
        base = a.split("-")[0]
        if base not in self.accs_done:
            self.prefetch_accessions([base])
        return self.acc.get(base)

    def human_by_gene(self, symbol):
        s = (symbol or "").upper()
        if not s:
            return []
        if s not in self.genes_done:
            self.prefetch_genes([s])
        return sorted(self.gene.get(s, []), key=lambda e: e["acc"])

    # ChEMBL ------------------------------------------------------------
    def _chembl_in(self, endpoint, field, ids, key, store, idkey):
        todo = sorted({i for i in ids if i} - set(store))
        for i in range(0, len(todo), BATCH_CHEMBL):
            chunk = todo[i:i + BATCH_CHEMBL]
            url = CHEMBL + endpoint + ".json?" + urllib.parse.urlencode({field + "__in": ",".join(chunk), "limit": "1000"})
            j = self._get_json(url) or {}
            for r in j.get(key, []):
                store[r[idkey]] = r
            for c in chunk:
                store.setdefault(c, None)

    def prefetch_molecules(self, ids):
        self._chembl_in("molecule", "molecule_chembl_id", ids, "molecules", self.mol, "molecule_chembl_id")

    def prefetch_targets(self, ids):
        self._chembl_in("target", "target_chembl_id", ids, "targets", self.tgt, "target_chembl_id")

    def prefetch_documents(self, ids):
        self._chembl_in("document", "document_chembl_id", ids, "documents", self.doc, "document_chembl_id")

    def molecule(self, mid):
        if mid not in self.mol:
            self.prefetch_molecules([mid])
        return self.mol.get(mid)

    def target(self, tid):
        if tid not in self.tgt:
            self.prefetch_targets([tid])
        return self.tgt.get(tid)

    def document(self, did):
        if did not in self.doc:
            self.prefetch_documents([did])
        return self.doc.get(did)

    # Complex Portal, OLS4 ------------------------------------------------
    def complexes(self, acc):
        if acc not in self.cp:
            rec = self._get(f"https://www.ebi.ac.uk/intact/complex-ws/search/{urllib.parse.quote(acc)}?format=json")
            self.cp[acc] = ((self._json_body(rec) or {}).get("elements", []) if rec["status"] == 200 else [])
        return self.cp[acc]

    def ols4_search(self, ontology, name):
        k = (ontology, name)
        if k not in self.ols:
            url = f"https://www.ebi.ac.uk/ols4/api/search?q={urllib.parse.quote(name, safe='')}&ontology={ontology}"
            rec = self._get(url)
            body = self._json_body(rec)
            self.ols[k] = (body.get("response", {}).get("docs", []) if body is not None else None)
        return self.ols[k]

    def chebi_label(self, n):
        if n not in self.chebi:
            rec = self._get("https://www.ebi.ac.uk/ols4/api/ontologies/chebi/terms?obo_id=CHEBI:" + str(n))
            lab = None
            body = self._json_body(rec)
            if body is not None:
                terms = body.get("_embedded", {}).get("terms", [])
                lab = terms[0].get("label") if terms else None
            self.chebi[n] = lab
        return self.chebi[n]


# ---------------------------------------------------------------- entities
def entity(eid, kind, label, resolved_by, names=(), xrefs=None, members=None, isoforms=None):
    e = {"id": eid, "kind": kind, "label": label, "names": sorted({n for n in names if n}),
         "xrefs": dict(sorted((xrefs or {}).items())), "resolved_by": resolved_by}
    if members is not None:
        e["members"] = sorted(set(members))
    if isoforms:
        e["isoforms"] = isoforms
    return e


class Resolver:
    def __init__(self, lk=None, fp=None, aliases=None):
        self.lk = lk or Lookups()
        self.fp = fp or FamPlex()
        self.entities = {}
        if aliases is None and os.path.exists(G0_ALIASES):
            with open(G0_ALIASES, encoding="utf-8") as f:
                aliases = json.load(f).get("aliases", [])
        self.aliases = {(a["kind"], norm(a["name"])): a["id"] for a in (aliases or [])}
        self._fplx_sets = None

    def add(self, e):
        old = self.entities.get(e["id"])
        if old:
            old["names"] = sorted(set(old["names"]) | set(e["names"]))
            for k, v in e["xrefs"].items():
                old["xrefs"].setdefault(k, v)
            old["xrefs"] = dict(sorted(old["xrefs"].items()))
        else:
            self.entities[e["id"]] = e
        return self.entities[e["id"]]

    # proteins ------------------------------------------------------------
    def protein(self, acc, resolved_by, names=(), with_isoforms=False):
        """uniprot:<human acc>, mapping a non-human accession to its human orthologue."""
        iso = acc if "-" in acc else None
        e = self.lk.accession(acc)
        if e is None:
            raise Quarantine("UNRESOLVED", f"uniprot {acc}")
        if e["taxon"] != 9606:
            hits = self.lk.human_by_gene(e["gene"])
            if not hits:
                raise Quarantine("NO_HUMAN_ORTHOLOGUE", f"{acc} {e['gene']} taxon {e['taxon']}")
            if len(hits) > 1:
                raise Quarantine("AMBIGUOUS", f"orthologue of {acc}: {[h['acc'] for h in hits]}")
            h = hits[0]
            ent = entity("uniprot:" + h["acc"], "PROTEIN", h["gene"], f"ORTHOLOGUE:{acc}", names,
                         {"UP": h["acc"], **({"HGNC": h["hgnc"][0]} if h["hgnc"] else {})},
                         isoforms=self._isoforms(h) if with_isoforms else None)
            return self.add(ent), None
        ent = entity("uniprot:" + e["acc"], "PROTEIN", e["gene"], resolved_by, names,
                     {"UP": e["acc"], **({"HGNC": e["hgnc"][0]} if e["hgnc"] else {})},
                     isoforms=self._isoforms(e) if with_isoforms else None)
        return self.add(ent), iso

    @staticmethod
    def _isoforms(e):
        return [{"ids": i["ids"], "name": i["name"]} for i in e.get("isoforms", [])] or None

    def protein_by_hgnc(self, hgnc_id, symbol, resolved_by, names=()):
        hits = [h for h in self.lk.human_by_gene(symbol) if hgnc_id in h["hgnc"]]
        if not hits:
            raise Quarantine("UNRESOLVED", f"HGNC:{hgnc_id} {symbol}")
        if len(hits) > 1:
            raise Quarantine("AMBIGUOUS", f"HGNC:{hgnc_id}: {[h['acc'] for h in hits]}")
        h = hits[0]
        return self.add(entity("uniprot:" + h["acc"], "PROTEIN", h["gene"], resolved_by, names,
                               {"UP": h["acc"], "HGNC": hgnc_id}))

    def state(self, base, mods):
        """Protein state id from INDRA mods (P6)."""
        if not mods:
            return base
        if len(mods) > 1:
            raise Quarantine("MULTI_MOD", f"{len(mods)} modifications")
        m = mods[0]
        site = site_code(m.get("residue"), m.get("position"))
        if m.get("mod_type") != "phosphorylation" or not site or m.get("is_modified") is False:
            raise Quarantine("UNRESOLVED", f"state {m.get('mod_type')} {m.get('residue')}{m.get('position')}")
        sid = f"{base['id']}@{site}:p"
        return self.add(entity(sid, "PROTEIN_STATE", f"{base['label']} phosphorylated at {site}", "STATE",
                               (), {"UP": base["xrefs"].get("UP")}))

    # families and complexes ----------------------------------------------
    def fplx_family(self, name, resolved_by, names=()):
        if not self.fp.has(name):
            raise Quarantine("UNRESOLVED", f"FPLX {name} not in entities.csv")
        syms = self.fp.closure(name)
        self.lk.prefetch_genes(syms)
        members = []
        for s in syms:
            hits = self.lk.human_by_gene(s)
            if len(hits) == 1:
                members.append("uniprot:" + hits[0]["acc"])
        if not members:
            raise Quarantine("NO_FAMILY_MEMBERS", f"FPLX {name}")
        return self.add(entity(f"fam:FPLX:{name}", "FAMILY", name, resolved_by, names, {"FPLX": name}, members=members))

    def fplx_symbol_sets(self):
        if self._fplx_sets is None:
            self._fplx_sets = {}
            for name in sorted(self.fp.entities):
                c = tuple(self.fp.closure(name))
                if c:
                    self._fplx_sets.setdefault(c, []).append(name)
        return self._fplx_sets

    def complex_portal(self, member_accs):
        """A unique curated (predictedComplex false) human Complex Portal complex whose interactor set
        equals the member set -> its accession, else None."""
        want = set(member_accs)
        if not want:
            return None
        hits = set()
        for el in self.lk.complexes(sorted(want)[0]):
            if el.get("predictedComplex") is not False or "9606" not in str(el.get("organismName", "")):
                continue
            ids = {str(i.get("identifier", "")).split("-")[0] for i in el.get("interactors", []) or []
                   if str(i.get("interactorType", "protein")).lower() in ("protein", "")}
            if ids == want:
                hits.add(el.get("complexAC"))
        return sorted(hits)[0] if len(hits) == 1 else None

    # ChEMBL --------------------------------------------------------------
    def drug_or_chebi(self, chembl_id, chebi_n, names=(), resolved_by="CHEMBL"):
        """P6: max_phase >= 1 -> chembl:<id> (DRUG); else chebi:<n>."""
        m = self.lk.molecule(chembl_id) if chembl_id else None
        if chembl_id and m is None:
            if chebi_n:
                return self.small_molecule(chebi_n, names, resolved_by + ":CHEBI")
            raise Quarantine("UNRESOLVED", f"ChEMBL molecule {chembl_id}")
        if m is not None:
            mp = m.get("max_phase")
            try:
                mp = float(mp) if mp is not None else None
            except (TypeError, ValueError):
                mp = None
            if mp is not None and mp >= 1:
                parent = ((m.get("molecule_hierarchy") or {}).get("parent_chembl_id")) or chembl_id
                return self.add(entity("chembl:" + parent, "DRUG", m.get("pref_name") or parent, resolved_by, names,
                                       {"CHEMBL": parent, **({"CHEBI": str(m["chebi_par_id"])} if m.get("chebi_par_id") else {})}))
            chebi_n = chebi_n or (str(m["chebi_par_id"]) if m.get("chebi_par_id") else None)
        if not chebi_n:
            raise Quarantine("UNRESOLVED", f"small molecule {chembl_id} without ChEBI id")
        return self.small_molecule(chebi_n, names, resolved_by + ":CHEBI")

    def small_molecule(self, chebi_n, names=(), resolved_by="CHEBI"):
        n = str(chebi_n).split(":")[-1]
        label = self.lk.chebi_label(n)
        if label is None:
            raise Quarantine("UNRESOLVED", f"CHEBI:{n} has no OLS4 term")
        return self.add(entity("chebi:" + n, "SMALL_MOLECULE", label, resolved_by, names, {"CHEBI": n}))

    def chembl_target(self, tid):
        """(entity, species) for a ChEMBL target (P6 by type)."""
        t = self.lk.target(tid)
        if t is None:
            raise Quarantine("UNRESOLVED", f"target {tid}")
        ttype = t.get("target_type")
        species = SPECIES_BY_TAXON.get(t.get("tax_id"), "NOT_STATED")
        comps = [c.get("accession") for c in t.get("target_components", []) if c.get("accession")]
        if ttype == "SINGLE PROTEIN":
            if len(comps) != 1:
                raise Quarantine("UNRESOLVED", f"{tid} SINGLE PROTEIN with {len(comps)} components")
            e, _ = self.protein(comps[0], "CHEMBL_TARGET:SINGLE PROTEIN", [t.get("pref_name")])
            return e, species
        if ttype in ("PROTEIN FAMILY", "SELECTIVITY GROUP", "PROTEIN COMPLEX"):
            members, syms = [], []
            for a in comps:
                try:
                    e, _ = self.protein(a, "CHEMBL_COMPONENT")
                except Quarantine:
                    continue
                members.append(e["id"])
                syms.append(e["label"])
            if not members:
                raise Quarantine("NO_FAMILY_MEMBERS", tid)
            if ttype == "PROTEIN COMPLEX":
                cpx = self.complex_portal([m.split(":", 1)[1] for m in members])
                cid = f"cx:{cpx}" if cpx else "cx:" + "+".join(sorted(set(members)))
                return self.add(entity(cid, "COMPLEX", t.get("pref_name") or tid, "CHEMBL_TARGET:PROTEIN COMPLEX",
                                       [t.get("pref_name")], {"CHEMBL": tid, **({"CPX": cpx} if cpx else {})},
                                       members=members)), species
            fpl = self.fplx_symbol_sets().get(tuple(sorted({s.upper() for s in syms if s})))
            if fpl and len(fpl) == 1:
                e = self.fplx_family(fpl[0], f"CHEMBL_TARGET:{ttype}:FPLX_MEMBER_SET", [t.get("pref_name")])
                return e, species
            return self.add(entity(f"fam:CHEMBL:{tid}", "FAMILY", t.get("pref_name") or tid, f"CHEMBL_TARGET:{ttype}",
                                   [t.get("pref_name")], {"CHEMBL": tid}, members=members)), species
        raise Quarantine("NON_PROTEIN_TARGET", f"{tid} {ttype}")

    # INDRA ---------------------------------------------------------------
    def indra_agent(self, ag):
        """(entity id, isoform or None) for an INDRA agent dict; raises Quarantine."""
        if ag.get("mutations") or ag.get("bound_conditions"):
            raise Quarantine("UNRESOLVED", "agent with mutation or bound condition")
        refs = ag.get("db_refs") or {}
        name = ag.get("name")
        names = [name]
        up, hg = refs.get("UP"), refs.get("HGNC")
        base, iso = None, None
        if up and hg:
            base, iso = self.protein(str(up), "INDRA:UP", names)
        elif up:
            e = self.lk.accession(str(up))
            if e is not None and e["taxon"] == 9606:
                base, iso = self.protein(str(up), "INDRA:UP", names)
        if base is None and hg:
            base = self.protein_by_hgnc(str(hg), name, "INDRA:HGNC", names)
        if base is None and up:
            base, iso = self.protein(str(up), "INDRA:UP", names)  # non-human -> orthologue or quarantine
        if base is not None:
            return self.state(base, ag.get("mods") or [])["id"], iso
        if ag.get("mods"):
            raise Quarantine("UNRESOLVED", "modified non-protein agent")
        if refs.get("FPLX"):
            return self.fplx_family(str(refs["FPLX"]), "INDRA:FPLX", names)["id"], None
        chebi = str(refs["CHEBI"]).split(":")[-1] if refs.get("CHEBI") else None
        chembl = str(refs["CHEMBL"]) if refs.get("CHEMBL") else None
        if chebi or chembl:
            return self.drug_or_chebi(chembl, chebi, names, "INDRA")["id"], None
        if refs.get("GO"):
            go = str(refs["GO"])
            go = go if go.startswith("GO:") else "GO:" + go
            return self.add(entity(go, "GO_TERM", name or go, "INDRA:GO", names, {"GO": go}))["id"], None
        if any(refs.get(ns) for ns in SMALL_MOLECULE_NS) and name:
            return self.by_name(name, "COMPOUND")["id"], None
        raise Quarantine("UNRESOLVED", "no usable grounding: " + ",".join(sorted(k for k in refs if k != "TEXT")))

    # SIGNOR --------------------------------------------------------------
    def signor_entity(self, name, etype, eid, db):
        db = (db or "").upper()
        t = (etype or "").lower()
        if db == "UNIPROT":
            e, iso = self.protein(eid, "SIGNOR:UNIPROT", [name])
            return e["id"], iso
        if db == "CHEBI":
            return self.small_molecule(eid, [name], "SIGNOR:CHEBI")["id"], None
        if db == "SIGNOR" and (eid.startswith("SIGNOR-PF") or eid.startswith("SIGNOR-C")):
            fpl = self.fp.signor_to_fplx(eid)
            if fpl:
                return self.fplx_family(fpl, "SIGNOR:FAMPLEX_EQUIVALENCE", [name])["id"], None
            raise Quarantine("NO_FAMILY_MEMBERS", f"fam:SIGNOR:{eid}: member list not available")
        if t in ("chemical", "smallmolecule", "drug") and name:
            return self.by_name(name, "COMPOUND")["id"], None
        raise Quarantine("UNRESOLVED", f"SIGNOR {t} {db}")

    # names (G0 v2 logic) ---------------------------------------------------
    @staticmethod
    def variants(name, kind):
        out = []

        def add(v):
            t = re.sub(r"\s+", " ", str(v or "")).strip()
            if t and not any(norm(o) == norm(t) for o in out):
                out.append(t)
        s = str(name or "").strip()
        add(s)
        m = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", s)
        if m:
            add(m.group(1))
            add(m.group(2))
        for base in list(out):
            w = base.split(" ")
            last = w[-1]
            sing = None
            if re.search(r"neurons$", last, re.I):
                sing = re.sub(r"neurons$", "neuron", last, flags=re.I)
            elif re.search(r"cells$", last, re.I):
                sing = re.sub(r"cells$", "cell", last, flags=re.I)
            elif len(last) > 4 and re.search(r"[^s]s$", last, re.I):
                sing = last[:-1]
            if sing:
                add(" ".join(w[:-1] + [sing]))
        if kind == "COMPOUND":
            for base in list(out):
                add(re.sub(r"\s+", "-", base))
                add(base.replace(",", ""))
                add(re.sub(r"\s+", "-", base.replace(",", "")))
        return out

    def _route(self, v, kind):
        if kind == "COMPOUND":
            url = CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": v, "limit": "100"})
            body = self.lk._json_body(self.lk._get(url))
            if body is None:
                return None
            k = norm(v)
            hits = [m for m in body.get("molecules", [])
                    if norm(m.get("pref_name")) == k or any(norm(s.get("molecule_synonym")) == k or norm(s.get("synonyms")) == k
                                                            for s in m.get("molecule_synonyms") or [])]
            return sorted({(m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or m["molecule_chembl_id"] for m in hits})
        if kind == "PROTEIN":
            hits = self.lk.human_by_gene(v)
            return sorted({h["acc"] for h in hits})
        onto = {"REGION": "uberon", "CELL_TYPE": "cl", "PROCESS": "go"}.get(kind)
        if not onto:
            return None
        docs = self.lk.ols4_search(onto, v)
        if docs is None:
            return None
        pre = onto.upper() + ":"

        def obo(iri):
            m = re.search(r"/obo/([A-Za-z]+)_(\d+)$", str(iri or ""))
            return f"{m.group(1)}:{m.group(2)}" if m else None
        own = [d for d in docs if (obo(d.get("iri")) or "").startswith(pre) and not d.get("is_obsolete")]
        k = norm(v)
        by_label = sorted({obo(d["iri"]) for d in own if norm(d.get("label")) == k})
        if len(by_label) == 1:
            return by_label
        syn = sorted({obo(d["iri"]) for d in own if any(norm(s) == k for s in (d.get("synonym") or []) + (d.get("synonyms") or []) + (d.get("exact_synonym") or []))})
        return sorted(set(by_label) | set(syn))

    def by_name(self, name, kind):
        """G0 v2 name resolution -> entity; AMBIGUOUS / UNRESOLVED otherwise."""
        a = self.aliases.get((kind, norm(name))) or self.aliases.get(("*", norm(name)))
        ambiguous = None
        cands = [a] if a else None
        if not cands:
            for v in self.variants(name, kind):
                av = self.aliases.get((kind, norm(v))) or self.aliases.get(("*", norm(v)))
                if av:
                    cands = [av]
                    break
                r = self._route(v, kind)
                if r and len(r) == 1:
                    cands = r
                    break
                if r and len(r) > 1 and ambiguous is None:
                    ambiguous = r
        if not cands:
            raise Quarantine("AMBIGUOUS" if ambiguous else "UNRESOLVED", f"name {kind}")
        c = cands[0]
        if kind == "COMPOUND":
            cid = c.split(":")[-1] if c.startswith("chembl:") else c
            return self.drug_or_chebi(cid, None, [name], "NAME:CHEMBL")
        if kind == "PROTEIN":
            acc = c.split(":")[-1]
            return self.protein(acc, "NAME:UNIPROT", [name])[0]
        kindname = {"REGION": "REGION", "CELL_TYPE": "CELL_TYPE", "PROCESS": "GO_TERM"}[kind]
        return self.add(entity(c, kindname, name, "NAME:OLS4", [name], {c.split(":")[0]: c}))


SPECIES_BY_TAXON = {9606: "HUMAN", 10090: "MOUSE", 10116: "RAT"}


def main():
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
