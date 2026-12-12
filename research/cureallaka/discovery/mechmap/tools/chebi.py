"""ChEBI through OLS4 v2 entity records (HANDOFF-2026-10-05b P3, P4, P6; vocab-v3.json chebi_normalisation).

One GET https://www.ebi.ac.uk/ols4/api/v2/ontologies/chebi/entities/<double-encoded IRI> per ChEBI id, cached
through net (profile P2B once net_p2b.install() has run). From a record:
  label     its rdfs label;
  charge    chemrof:charge (a number, or None when the record states none);
  links     its subClassOf restrictions on RO_0018033 ("is deprotonated form of": X is the conjugate base of
            Y) and RO_0018034 ("is protonated form of": X is the conjugate acid of Y);
  parents   its direct named superclasses (subClassOf IRIs, the is_a parents);
  synonyms  its synonym strings (used only to place a reaction participant on its side, tools/r1_uniprot_ca.py).
normalise(id): vocab-v3 rule, one step: when the record links the id as conjugate base or acid of exactly one
ChEBI id whose own record states charge 0 (a neutral parent), that id; otherwise the id itself. Every id
it returns is lower-case `chebi:<n>`; it accepts `chebi:<n>`, `CHEBI:<n>` or `<n>`.
Request saving (EBI's 2,000 per UTC day): when an OLS4 v1 term record for the id is already cached (P2's
resolver fetched one for every ChEBI entity it made: /ols4/api/ontologies/chebi/terms?obo_id=CHEBI:<n>), its
annotation charge and its _links decide first. Charge 0 keeps the id (conjugate partners differ in charge by
one, so a neutral species never has a neutral partner); no is_deprotonated_form_of / is_protonated_form_of
link keeps it. Only otherwise is the v2 record read. The result equals the v2-only rule.
trivial(id): vocab-v3 trivial_reaction_participants (water, hydron), compared after normalisation.
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2b  # noqa: E402
from mmlib import load_registry  # noqa: E402

OLS4 = "https://www.ebi.ac.uk/ols4/api/v2/ontologies/chebi/entities/"
V1 = "https://www.ebi.ac.uk/ols4/api/ontologies/chebi/terms?obo_id=CHEBI:"  # the URL resolve.py's chebi_label uses
V1_CONJ = {"is_deprotonated_form_of", "is_protonated_form_of", "is_conjugate_base_of", "is_conjugate_acid_of"}
OBO = "http://purl.obolibrary.org/obo/"
RDFS_SUBCLASS = "http://www.w3.org/2000/01/rdf-schema#subClassOf"
CHARGE = "https://w3id.org/chemrof/charge"
CONJ = {"http://purl.obolibrary.org/obo/RO_0018033": "CONJUGATE_BASE_OF",
        "http://purl.obolibrary.org/obo/RO_0018034": "CONJUGATE_ACID_OF"}
VOCAB = load_registry("vocab-v3.json")
TRIVIAL = {k.lower() for k in VOCAB["trivial_reaction_participants"]}


def num(cid):
    s = str(cid).strip()
    return s.split(":", 1)[1] if ":" in s else s


def cid(n):
    return "chebi:" + num(n)


def url(n):
    iri = OBO + "CHEBI_" + num(n)
    return OLS4 + urllib.parse.quote(urllib.parse.quote(iri, safe=""), safe="")


def _iri_num(iri):
    s = str(iri)
    return s[len(OBO) + 6:] if s.startswith(OBO + "CHEBI_") else None


class Chebi:
    def __init__(self):
        self.rec = {}
        self.v1rec = {}

    def record(self, n):
        """Parsed facts for CHEBI:n, or None (not found, or a failed lookup)."""
        n = num(n)
        if n not in self.rec:
            r = net.get(url(n))
            out = None
            if r["status"] == 200:
                try:
                    d = json.loads(r["body"])
                except ValueError:
                    d = None
                if isinstance(d, dict):
                    lab = d.get("label")
                    lab = lab[0] if isinstance(lab, list) and lab else (lab if isinstance(lab, str) else None)
                    ch = d.get(CHARGE)
                    ch = ch[0] if isinstance(ch, list) and ch else ch
                    try:
                        ch = float(ch) if ch is not None and ch != "" else None
                    except (TypeError, ValueError):
                        ch = None
                    sub = d.get(RDFS_SUBCLASS) or []
                    sub = sub if isinstance(sub, list) else [sub]
                    parents, links = [], []
                    for x in sub:
                        if isinstance(x, str):
                            p = _iri_num(x)
                            if p:
                                parents.append(p)
                        elif isinstance(x, dict):
                            prop = x.get("http://www.w3.org/2002/07/owl#onProperty")
                            val = x.get("http://www.w3.org/2002/07/owl#someValuesFrom")
                            if prop in CONJ and isinstance(val, str) and _iri_num(val):
                                links.append((CONJ[prop], _iri_num(val)))
                    syn = d.get("synonym") or []
                    syn = [s.get("value") if isinstance(s, dict) else s for s in (syn if isinstance(syn, list) else [syn])]
                    syn = [s for s in syn if isinstance(s, str)]
                    out = {"label": lab, "charge": ch, "parents": sorted(set(parents), key=int),
                           "links": sorted(set(links), key=lambda t: (t[0], int(t[1]))),
                           "synonyms": sorted(set(syn)), "obsolete": bool(d.get("isObsolete"))}
            self.rec[n] = out
        return self.rec[n]

    def label(self, n):
        r = self.record(n)
        return r["label"] if r else None

    def v1(self, n):
        """{charge, conj} from an already-cached OLS4 v1 term record, or None (never fetches)."""
        n = num(n)
        if n not in self.v1rec:
            out = None
            u = V1 + n
            path = net_p2b.cached_path("GET", u)
            if path:
                with open(path, encoding="utf-8") as f:
                    rec = json.load(f)
                try:
                    terms = json.loads(rec["body"]).get("_embedded", {}).get("terms", []) if rec.get("status") == 200 else []
                except ValueError:
                    terms = []
                if terms:
                    t = terms[0]
                    ch = (t.get("annotation") or {}).get("charge")
                    ch = ch[0] if isinstance(ch, list) and ch else ch
                    try:
                        ch = float(ch) if ch not in (None, "") else None
                    except (TypeError, ValueError):
                        ch = None
                    links = set((t.get("_links") or {}).keys())
                    out = {"charge": ch, "conj": bool(links & V1_CONJ), "label": t.get("label")}
            self.v1rec[n] = out
        return self.v1rec[n]

    def label_any(self, n):
        """The label from a cached v1 record when there is one (no request), else from the v2 record."""
        v = self.v1(n)
        if v is not None and v.get("label"):
            return v["label"]
        return self.label(n)

    def charge(self, n):
        v = self.v1(n)
        if v is not None and v["charge"] is not None:
            return v["charge"]
        r = self.record(n)
        return r["charge"] if r else None

    def normalise(self, n):
        """The vocab-v3 neutral parent of CHEBI:n (one step), as `chebi:<n>`."""
        v = self.v1(n)
        if v is not None and (v["charge"] == 0 or not v["conj"]):
            return cid(n)
        r = self.record(n)
        if not r or not r["links"]:
            return cid(n)
        targets = sorted({t for _, t in r["links"]}, key=int)
        neutral = [t for t in targets if self.charge(t) == 0]
        return cid(neutral[0]) if len(neutral) == 1 else cid(n)

    def direct_parents(self, n):
        r = self.record(n)
        return [cid(p) for p in (r["parents"] if r else [])]

    @staticmethod
    def trivial(chebi_id):
        return str(chebi_id).lower() in TRIVIAL
