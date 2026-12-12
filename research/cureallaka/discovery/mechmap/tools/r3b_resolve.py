"""Resolution v2 (HANDOFF-2026-10-06d P2, T1-T2; registry/r3-resolution-v2.json). No model call: code maps each
mention to an id; a mention that maps to none is UNRESOLVED, one that maps to two or more ids is AMBIGUOUS, and nothing
is guessed. Built on top of P3a's resolver (tools/r3_resolve.py, unchanged).

Scope: v2 runs only on mentions v1 left UNRESOLVED (Resolver2.resolve calls the v1 Pools first and returns any
RESOLVED or AMBIGUOUS outcome unchanged), so every statement store/r3 admitted keeps its ids.

A v1-UNRESOLVED mention (name as written, the extractor's kind, the paper's abbreviations):
 1. a trailing one-token parenthetical (an abbreviation, "(A2AR)") is removed from the name as written;
 2. abbreviations the paper's title or abstract defines (Schwartz and Hearst 2003: `<long form> (<short form>)`, both
    directions of their algorithm, a short form defined twice with different long forms is not used) are replaced by
    their long forms (whole word, case-sensitive, a plural s kept);
 3. normalise(): NFKC; lower case; whitespace collapsed; Greek letters spelled out (alpha ... sigma, the delta sign
    too); a subscript in a receptor or gene code loses its brackets or hyphen (D(2) -> d2, A(2A) -> a2a,
    5-HT(1A) -> 5-ht1a, D-2 -> d2: a one- or two-letter code or 5-HT, then a digit and at most two more characters);
    a trailing one-token parenthetical removed; a trailing plural on the last word removed (-sses/-shes/-ches/-xes/-zes
    lose "es"; any other final s loses "s" unless the word ends in ss, us or is, or has two letters);
 4. the lookups of its kind, in the registry's order; the first lookup that yields exactly one id wins, a lookup
    that yields two or more ids makes the mention AMBIGUOUS and stops:
    DRUG (salt words dropped first; stereo prefixes and esters kept): V1_NORM (the v1 pools on the normalised name),
      DRUG_UNIVERSE (drug-universe-v1.json labels and names, normalised), CHEMBL (molecules whose pref_name or one of
      whose molecule synonyms equals the name after the same normalisation, over `molecule/search.json` results -
      brief corrections C1 and C2: ChEMBL's iexact filters return HTTP 500; a code name of 1-6 letters and 2-7
      digits is tried with a space, a hyphen and neither, hits pooled; each molecule maps to its parent, one parent
      resolves);
    SMALL_MOLECULE (the modifiers endogenous, endogenously released, extracellular, released dropped): V1_NORM,
      TRANSMITTER_ABBREVIATION (da, ne, na, 5-ht, ach, glu, ado -> the molecule, through the v1 pools, kept only if
      the id is on r2-admission-v1.json's list);
    PROTEIN and PROTEIN_FAMILY_OR_COMPLEX: V1_NORM, RECEPTOR_TABLE (receptor_lookup below), MARKER_TABLE (the marker
      table and the family markers the pinned FamPlex lists), UNIPROT_GENE (reviewed human entries whose gene name or
      gene synonym equals the name, at least 3 characters; a name equal to an entry's primary gene name resolves only
      among those entries - va-v4's name guard);
    REGION: V1_NORM, REGION_TABLE (the adjective and abbreviation tables), OLS4_UBERON (UBERON terms whose label or
      exact synonym equals the name, under brain UBERON:0000955 by hierarchicalAncestors);
    CELL_POPULATION: V1_NORM, MSN_GRAMMAR, OLS4_CL (label or exact synonym), CLASS_TABLE (a TAN is placed in striatum
      when the statement names no place), NEURON_AT_REGION (`<region> neuron`, `<region adjective> neuron`,
      `neuron(s) in/of <region>`: neuron CL:0000540 with the region, resolved by the REGION lookups, as its place);
    PLACE (a mention's place): V1_NORM (v1's place pools), REGION_TABLE, OLS4_UBERON, MSN_GRAMMAR, OLS4_CL,
      CLASS_TABLE (NEURON_AT_REGION gives a population and a place, not one place, so it is not a place lookup).
    An ontology label or synonym is compared after the same steps as the mention except the parenthetical removal
    (so "hippocampus (Crosby)" is not "hippocampus").
 5. a mention still unresolved gets its class: LOOKUP_CAP (a host cap stopped a lookup), FIREWALL (a lookup query
    matched the F1 term list and was not sent), LOOKUP_FAILED (a host failed after net's retries), else the first
    of the kind's registered classes whose words occur in the name as written, else OTHER.
Receptor grammar (receptor_lookup): 'high-affinity state' and '(high)' removed; tokens split on spaces, and a
receptor word joined by a hyphen split off (`alpha2a-adrenoceptor`); a token's '-r' ending removed; family words
(dopamine/da, adenosine, serotonin/5-ht, muscarinic, opioid, cannabinoid, histamine, adrenergic/adrenoceptor) select
the family and are removed; the words receptor(s), autoreceptor(s), heteroreceptor(s), adrenoceptor(s), presynaptic,
postsynaptic, subtype, long and short are removed; the rest is the code, tried as written and then without an r or rs
suffix; it must equal a code of the selected family (of any family when none was named); requires_family_word codes
need their family word, requires_family_word_or_r_suffix codes the family word or the r suffix.
Every table row is verified before use (verify_tables -> runs/P3B/tables-check.json): symbols against UniProt
(exactly one reviewed human entry by primary gene name), UBERON targets resolved like a mention (v1 names, then OLS4
under brain), CL ids read from OLS4 by exact id with the label the table implies, family markers against the pinned
FamPlex files (an entity name or a BEL equivalence name equal after normalisation). A row that fails is dropped.
Network: www.ebi.ac.uk (ChEMBL, OLS4) and rest.uniprot.org through net under profile P3B (tools/net_p3b.py), cached.
"""
import collections
import json
import os
import re
import sys
import unicodedata
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p3a  # noqa: E402
import r3_resolve as rr  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_P3B = os.path.join(MM, "work", "p3b")
CAP_FILE = os.path.join(WORK_P3B, "lookup-cap.json")
TABLES_CHECK = os.path.join(MM, "runs", "P3B", "tables-check.json")
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
OLS_SEARCH = "https://www.ebi.ac.uk/ols4/api/search?"
OLS_TERM = "https://www.ebi.ac.uk/ols4/api/ontologies/{ont}/terms?obo_id={oid}"
OLS_ANCESTORS = "https://www.ebi.ac.uk/ols4/api/ontologies/{ont}/terms/{iri}/hierarchicalAncestors?size=1000"
UNIPROT_SEARCH = "https://rest.uniprot.org/uniprotkb/search?query="
BRAIN = "UBERON:0000955"
NEURON = "CL:0000540"
STRIATUM = "UBERON:0002435"
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "Δ": "delta", "κ": "kappa", "μ": "mu", "µ": "mu",
         "σ": "sigma", "Σ": "sigma"}
MIN_GENE = 3
STOP_CLASSES = ("LOOKUP_CAP", "FIREWALL", "LOOKUP_FAILED")


# ---------------------------------------------------------------- normalisation (registry "normalise")
def light(s):
    """NFKC, Greek spelled out, lower case, whitespace collapsed."""
    t = unicodedata.normalize("NFKC", str(s or ""))
    for g, w in GREEK.items():
        t = t.replace(g, w)
    return re.sub(r"\s+", " ", t.lower()).strip()


SUB_PAREN = re.compile(r"(?<=[a-z0-9])\(([0-9][a-z0-9]{0,2})\)")
SUB_HYPHEN = re.compile(r"(?<![a-z0-9-])(5-ht|[a-z]{1,2})-([0-9][a-z0-9]{0,2})(?![a-z0-9])")
TRAILING_ABBR = re.compile(r"\s+\(([^()\s]{1,12})\)\s*$")
LAST_WORD = re.compile(r"([a-z0-9][a-z0-9'\-]*)$")


def subscripts(t):
    t = SUB_PAREN.sub(lambda m: m.group(1), t)
    return SUB_HYPHEN.sub(lambda m: m.group(1) + m.group(2), t)


def strip_trailing_abbr(t):
    return TRAILING_ABBR.sub("", t)


def singular(w):
    if re.search(r"(sses|shes|ches|xes|zes)$", w):
        return w[:-2]
    if len(w) > 2 and w.endswith("s") and not re.search(r"(ss|us|is)$", w):
        return w[:-1]
    return w


def singular_last(t):
    m = LAST_WORD.search(t)
    return t[:m.start()] + singular(m.group(1)) if m else t


def normalise(s):
    """The mention's normal form (module docstring step 3)."""
    return singular_last(strip_trailing_abbr(subscripts(light(s))))


def onto_norm(s):
    """An ontology label or synonym: the mention's steps without the parenthetical removal."""
    return singular_last(subscripts(light(s)))


# ---------------------------------------------------------------- abbreviations (Schwartz and Hearst 2003)
def _valid_sf(s):
    return bool(s) and any(c.isalpha() for c in s) and (s[0].isalnum() or s[0] == "(")


def best_long_form(sf, lf):
    s, i = len(sf) - 1, len(lf) - 1
    while s >= 0:
        c = sf[s].lower()
        if not c.isalnum():
            s -= 1
            continue
        while (i >= 0 and lf[i].lower() != c) or (s == 0 and i > 0 and lf[i - 1].isalnum()):
            i -= 1
        if i < 0:
            return None
        i -= 1
        s -= 1
    i = lf.rfind(" ", 0, i + 1) + 1
    return lf[i:]


def match_pair(sf, lf):
    """The long form for a (short form, long-form candidate), or None (their extractAbbrPair)."""
    if len(sf) < 2:
        return None
    best = best_long_form(sf, lf)
    if not best:
        return None
    lf_words = len(re.findall(r"[^ \t\n\r\f\-]+", best))
    sf_chars = sum(1 for c in sf if c.isalnum())
    if (len(best) < len(sf) or (sf + " ") in best or best.endswith(sf) or lf_words > sf_chars * 2
            or lf_words > sf_chars + 5 or sf_chars > 10):
        return None
    return best.strip()


def extract_pairs(text):
    """[(short form, long form)] of one text (their extractAbbrPairs, without the nested-parenthesis repair)."""
    out, cur = [], str(text or "")
    open_i = cur.find(" (")
    while open_i > -1:
        open_i += 1
        close_i = cur.find(")", open_i)
        if close_i < 0:
            break
        end = max(cur.rfind(". ", 0, open_i), cur.rfind(", ", 0, open_i))
        lf = cur[(end + 2 if end > -1 else 0):open_i]
        sf = cur[open_i + 1:close_i]
        if sf and lf.strip():
            for sep in (", ", "; "):
                k = sf.find(sep)
                if k > -1:
                    sf = sf[:k]
            if len(sf.split()) > 2 or len(sf) > len(lf):
                k = cur.rfind(" ", 0, open_i - 1)
                tmp = cur[k + 1:open_i - 1]
                lf, sf = sf, tmp
                if not any(c.isupper() for c in sf):
                    sf = ""
            if _valid_sf(sf):
                best = match_pair(sf.strip(), lf.strip())
                if best:
                    out.append((sf.strip(), best))
        cur = cur[close_i + 1:]
        open_i = cur.find(" (")
    return out


def abbreviations(title, abstract):
    """short form -> long form defined in the title or abstract; a short form with two long forms is dropped."""
    seen = collections.defaultdict(set)
    first = {}
    for text in (title, abstract):
        for sf, lf in extract_pairs(text):
            seen[sf].add(light(lf))
            first.setdefault(sf, lf)
    return {sf: first[sf] for sf in sorted(seen) if len(seen[sf]) == 1}


def expand(name, abbrevs):
    """Replace defined short forms in a name by their long forms (whole word, case-sensitive; a plural s kept)."""
    if not abbrevs or not name:
        return name
    sfs = sorted(abbrevs, key=lambda x: (-len(x), x))
    rx = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(s) for s in sfs) + r")(s?)(?![A-Za-z0-9])")
    return rx.sub(lambda m: abbrevs[m.group(1)] + ("" if abbrevs[m.group(1)].endswith("s") else m.group(2)), name)


# ---------------------------------------------------------------- the receptor grammar
FAMILY_WORDS = {"dopamine": "dopamine", "da": "dopamine", "adenosine": "adenosine", "serotonin": "serotonin",
                "5-ht": "serotonin", "muscarinic": "muscarinic", "opioid": "opioid", "cannabinoid": "cannabinoid",
                "histamine": "histamine", "adrenergic": "adrenergic", "adrenoceptor": "adrenergic",
                "adrenoceptors": "adrenergic"}
REMOVE_WORDS = {"receptor", "receptors", "autoreceptor", "autoreceptors", "heteroreceptor", "heteroreceptors",
                "adrenoceptor", "adrenoceptors", "presynaptic", "postsynaptic", "subtype", "long", "short"}
HYPHEN_WORD = re.compile(r"^(.+)-(receptors?|autoreceptors?|heteroreceptors?|adrenoceptors?)$")


def receptor_rows(reg):
    """[{family, code (normalised), symbol, rule}] from the registry's receptor_table."""
    out = []
    for fam in reg["proteins_and_families"]["receptor_table"]:
        req = set(fam.get("requires_family_word") or [])
        req_r = set(fam.get("requires_family_word_or_r_suffix") or [])
        for code, sym in fam["codes"].items():
            rule = "FAMILY_WORD" if code in req else ("FAMILY_WORD_OR_R_SUFFIX" if code in req_r else None)
            out.append({"family": fam["family"], "code": normalise(code), "code_as_registered": code, "symbol": sym,
                        "rule": rule})
    return out


def receptor_lookup(n, rows):
    """Ids the receptor table gives a normalised mention (module docstring); rows carry `id` once verified."""
    t = n.replace("high-affinity state", " ").replace("(high)", " ")
    toks = []
    for w in t.split():
        m = HYPHEN_WORD.match(w)
        toks.extend([m.group(1), m.group(2)] if m else [w])
    fams, rest, dash_r = set(), [], False
    for w in toks:
        stripped = w[:-2] if w.endswith("-r") and len(w) > 2 else w
        if stripped in FAMILY_WORDS:
            fams.add(FAMILY_WORDS[stripped])
            continue
        if stripped in REMOVE_WORDS:
            continue
        if stripped != w:
            dash_r = True
        rest.append(stripped)
    code = " ".join(rest)
    if not code:
        return set()
    tries = [(code, dash_r)]
    for suf in ("rs", "r"):
        if code.endswith(suf) and len(code) > len(suf):
            tries.append((code[:-len(suf)], True))
            break
    for c, rsuf in tries:
        ids = set()
        for row in rows:
            if row["code"] != c or not row.get("id"):
                continue
            if fams and row["family"] not in fams:
                continue
            if row["rule"] == "FAMILY_WORD" and row["family"] not in fams:
                continue
            if row["rule"] == "FAMILY_WORD_OR_R_SUFFIX" and row["family"] not in fams and not rsuf:
                continue
            ids.add(row["id"])
        if ids:
            return ids
    return set()


# ---------------------------------------------------------------- the MSN grammar and the neuron rule
def _alts(group):
    return [a.strip() for a in group.strip().strip("()").split("|") if a.strip()]


def msn_patterns(reg):
    """[(compiled regex over a normalised mention, CL id)] from the registry's msn_grammar strings."""
    out, last_nouns = [], []
    for cid, spec in reg["cell_populations"]["msn_grammar"].items():
        if " followed by " in spec:
            pre, nouns = spec.split(" followed by ", 1)
            pres = _alts(pre)
            if "the same nouns" in nouns:
                nouns = list(last_nouns)
            else:
                nouns = _alts(nouns)
                last_nouns = list(nouns)
            if not nouns:
                raise ValueError(f"msn_grammar {cid}: no nouns")
            rx = r"^(?:" + "|".join(re.escape(normalise(p)) for p in pres) + r")[ \-]?(?:" + \
                 "|".join(re.escape(normalise(x)) for x in nouns) + r")$"
        else:
            alts = [a.strip() for a in spec.split(",") if a.strip()]
            parts = []
            for a in alts:
                a = light(a)
                parts.append(re.escape(a).replace(re.escape("(s)"), "s?"))
            rx = r"^(?:" + "|".join(parts) + r")$"
        out.append((re.compile(rx), cid))
    return out


NEURON_RX = (re.compile(r"^(?P<r>.+?)[ \-]neuron$"), re.compile(r"^neurons? (?:in|of) (?:the )?(?P<r>.+)$"))


# ---------------------------------------------------------------- unresolved classes
CLASS_RX = {
    "DRUG": [("DIET", r"\bdiets?\b"), ("PROCEDURE", r"lesion|ablation|injur|stimulation|\bdbs\b"),
             ("GENOTYPE", r"knock-?out|deficien|lacking|transgenic|mutant|-/-"), ("MIXTURE", r"/|\band\b")],
    "PROTEIN": [("LOSS_OF_FUNCTION", r"lack of|loss of|deficien|knock-?out|\bko\b|-/-|\bnull\b|deletion|inactivation|lacking"),
                ("RADIOLIGAND_SITE", r"\[\s*\d+\s*[a-z]{1,2}\s*\]|binding sites?")],
    "REGION": [("NON_ANATOMICAL", r"\bcells?\b|cultures?|cell lines?|\bprocess(?:es)?\b|terminals?|membranes?"),
               ("VAGUE", r"brain areas?|various regions|several nuclei"), ("PROCEDURE", r"lesion|ablation|injur")],
    "CELL_POPULATION": [("GENOTYPE_OR_STRAIN", r"\bmice\b|\bmouse\b|\brats?\b|strain|\blines?\b|knock-?out|transgenic|mutant|-/-|"
                                               r"c57bl|sprague|wistar|balb|long-evans"),
                        ("NON_NEURONAL", r"astrocyt|\bglia|process")],
    "SMALL_MOLECULE": [("RADIOLIGAND", r"\[\s*\d+\s*[a-z]{1,2}\s*\]|binding potential"), ("MIXTURE", r"/|\band\b")],
}
CLASS_RX["PROTEIN_FAMILY_OR_COMPLEX"] = CLASS_RX["PROTEIN"]
CLASS_RX["PLACE"] = CLASS_RX["REGION"]


def unresolved_class(name, kind):
    t = light(name)
    for cls, rx in CLASS_RX.get(kind, []):
        if re.search(rx, t):
            return cls
    return "OTHER"


# ---------------------------------------------------------------- the web lookups (cached, profile P3B)
class LookupStop(Exception):
    def __init__(self, cls):
        super().__init__(cls)
        self.cls = cls


class Web:
    """Cached lookups through net (the caller installs net_p3b). A cap or day cap reached is persisted per URL in
    work/p3b/lookup-cap.json, so an offline rebuild reproduces LOOKUP_CAP instead of a cache miss."""

    def __init__(self, cap_file=CAP_FILE, fw=None):
        self.fw = fw or Firewall()
        self.cap_file = cap_file
        self.capped = set()
        if cap_file and os.path.exists(cap_file):
            with open(cap_file, encoding="utf-8") as f:
                self.capped = set(json.load(f))
        self.labels = {}       # chembl parent id -> pref_name (or None)

    def _cap(self, url):
        self.capped.add(url)
        if self.cap_file:
            os.makedirs(os.path.dirname(self.cap_file), exist_ok=True)
            with open(self.cap_file, "w", encoding="utf-8", newline="\n") as f:
                json.dump(sorted(self.capped), f, indent=0)

    def get_json(self, url, query):
        if query and self.fw.hits(query):
            raise LookupStop("FIREWALL")
        try:
            rec = net.get(url)
        except (net.CapReached, net_p3a.DayStop):
            self._cap(url)
            raise LookupStop("LOOKUP_CAP")
        except net.CacheMiss:
            if url in self.capped:
                raise LookupStop("LOOKUP_CAP")
            raise
        except net.FirewallMatch:
            raise LookupStop("FIREWALL")
        st = rec.get("status")
        if st in (400, 404):   # a query the host cannot parse, or no such record: no entries
            return None
        if st != 200:
            raise LookupStop("LOOKUP_FAILED")
        try:
            return json.loads(rec["body"])
        except ValueError:
            raise LookupStop("LOOKUP_FAILED")

    # -- ChEMBL
    def chembl_status(self):
        j = self.get_json(CHEMBL + "status.json", "")
        return {"chembl_db_version": (j or {}).get("chembl_db_version"), "chembl_release_date": (j or {}).get("chembl_release_date")}

    def chembl(self, spellings, drug_norm):
        """{parent chembl id} for molecules whose pref_name or one of whose molecule synonyms equals a spelling after
        drug_norm, over molecule/search.json results (first 100). Brief corrections C1 and C2: ChEMBL's synonym iexact
        filter returns HTTP 500 and its pref_name iexact filter times out (HTTP 500) on ordinary names, so both are
        matched by the same equality over the search results, the P2 resolver's route (resolve.py `_route`)."""
        parents = set()
        for s in spellings:
            j = self.get_json(CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"}), s)
            for m in (j or {}).get("molecules") or []:
                names = [m.get("pref_name")] + [x.get("molecule_synonym") for x in m.get("molecule_synonyms") or []]
                if not any(x and drug_norm(x) == s for x in names):
                    continue
                mid = m.get("molecule_chembl_id")
                par = (m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or mid
                if mid == par and m.get("pref_name"):
                    self.labels["chembl:" + par] = m["pref_name"]
                parents.add("chembl:" + par)
        return parents

    def chembl_label(self, cid):
        if cid not in self.labels:
            j = self.get_json(CHEMBL + "molecule/" + cid.split(":", 1)[1] + ".json", "")
            self.labels[cid] = (j or {}).get("pref_name")
        return self.labels[cid]

    # -- UniProt
    def uniprot_gene(self, name):
        """(primary, synonym): accession -> primary gene name, for reviewed human entries whose primary gene name
        (primary) or a gene synonym (synonym) equals the name after normalisation."""
        q = 'gene_exact:"%s" AND organism_id:9606 AND reviewed:true' % name.replace("\\", "\\\\").replace('"', '\\"')
        url = UNIPROT_SEARCH + urllib.parse.quote(q, safe="-_.!~*'()") + "&fields=accession,gene_names,protein_name&size=50&format=json"
        j = self.get_json(url, name)
        prim, syn = {}, {}
        for r in (j or {}).get("results") or []:
            acc = r.get("primaryAccession")
            for g in r.get("genes") or []:
                gn = (g.get("geneName") or {}).get("value") or ""
                if gn and normalise(gn) == name:
                    prim[acc] = gn
                for s in g.get("synonyms") or []:
                    if s.get("value") and normalise(s["value"]) == name:
                        syn[acc] = gn or s["value"]
        return prim, syn

    def uniprot_symbol(self, symbol):
        """[(accession, primary gene name)] of reviewed human entries whose primary gene name is the symbol."""
        q = 'gene_exact:"%s" AND organism_id:9606 AND reviewed:true' % symbol
        url = UNIPROT_SEARCH + urllib.parse.quote(q, safe="-_.!~*'()") + "&fields=accession,gene_names,protein_name&size=50&format=json"
        j = self.get_json(url, symbol)
        out = []
        for r in (j or {}).get("results") or []:
            for g in r.get("genes") or []:
                gn = (g.get("geneName") or {}).get("value") or ""
                if gn.upper() == symbol.upper():
                    out.append((r.get("primaryAccession"), gn))
        return sorted(set(out))

    # -- OLS4
    def ols(self, forms, n, ontology):
        """{obo id: label} of terms whose label or exact synonym equals n after onto_norm; candidates from an exact
        OLS4 search of each form (the normalised name and its unsingularised form)."""
        out = {}
        for q in forms:
            j = self.get_json(OLS_SEARCH + urllib.parse.urlencode({"q": q, "ontology": ontology, "queryFields": "label,synonym",
                                                                   "exact": "true", "type": "class", "rows": "50"}), q)
            for d in ((j or {}).get("response") or {}).get("docs") or []:
                oid = d.get("obo_id") or ""
                if not oid.startswith(ontology.upper() + ":"):
                    continue
                names = [d.get("label") or ""] + list(d.get("exact_synonyms") or [])
                if any(onto_norm(x) == n for x in names if x):
                    out[oid] = (d.get("label"), d.get("iri"))
        return out

    def under_brain(self, iri):
        e = urllib.parse.quote(urllib.parse.quote(iri, safe=""), safe="")
        j = self.get_json(OLS_ANCESTORS.format(ont="uberon", iri=e), "")
        terms = ((j or {}).get("_embedded") or {}).get("terms") or []
        return any(t.get("obo_id") == BRAIN for t in terms)

    def ols_term(self, oid):
        """(label, obsolete) of a term read by exact id, or None."""
        ont = oid.split(":", 1)[0].lower()
        j = self.get_json(OLS_TERM.format(ont=ont, oid=urllib.parse.quote(oid, safe=":")), "")
        terms = ((j or {}).get("_embedded") or {}).get("terms") or []
        terms = [t for t in terms if t.get("obo_id") == oid]
        if len(terms) != 1:
            return None
        return terms[0].get("label"), bool(terms[0].get("is_obsolete"))


# ---------------------------------------------------------------- outcomes
class Out:
    """A mention's v2 outcome: state RESOLVED / UNRESOLVED / AMBIGUOUS, the id or candidates, the lookup (`via`) that
    decided, the unresolved class, and a place the lookup implies (NEURON_AT_REGION, a TAN)."""

    def __init__(self, state, eid=None, cands=(), via=None, cls=None, place=None):
        self.state, self.id, self.cands, self.via, self.cls, self.place = state, eid, tuple(sorted(cands)), via, cls, place

    def __repr__(self):
        return f"Out({self.state}, {self.id}, {self.via}, {self.cls}, {self.place})"


def decided(ids, via, place=None):
    """Out for a lookup's id set, or None when it is empty."""
    ids = set(ids or ())
    if not ids:
        return None
    if len(ids) == 1:
        return Out("RESOLVED", next(iter(ids)), ids, via, place=place)
    return Out("AMBIGUOUS", None, ids, via)


def from_v1(o, via):
    if o.state == "UNRESOLVED":
        return None
    return Out(o.state, o.id, o.cands, via)


# ---------------------------------------------------------------- the resolver
class Resolver2:
    """v1 pools first, then the v2 lookups (module docstring). tables: tables_for() of a tables-check document."""

    def __init__(self, v1, tables, web, reg=None):
        self.v1, self.t, self.web = v1, tables, web
        reg = reg or load_registry("r3-resolution-v2.json")
        self.salts = set(reg["drugs"]["salt_words_dropped"])
        self.modifiers = sorted(reg["small_molecules"]["modifiers_dropped"], key=len, reverse=True)
        self.transmitters = {normalise(k): v for k, v in reg["small_molecules"]["transmitter_abbreviations"].items()}
        self.code_rx = re.compile(r"^([a-z]{1,6})[ \-]?([0-9]{2,7})$")
        self.memo = {}
        self.labels = {}   # id -> {kind, label} for ids a v2 lookup resolved

    # -- normal forms per kind
    def drug_norm(self, s):
        return " ".join(w for w in normalise(s).split() if w not in self.salts)

    def small_norm(self, n):
        t = n
        for m in self.modifiers:
            t = re.sub(r"(?<![a-z0-9])" + re.escape(m) + r"(?![a-z0-9])", " ", t)
        return re.sub(r"\s+", " ", t).strip()

    def spellings(self, n):
        m = self.code_rx.match(n)
        if not m:
            return [n]
        a, d = m.group(1), m.group(2)
        return [f"{a} {d}", f"{a}-{d}", f"{a}{d}"]

    # -- entry points
    def resolve(self, name, kind, abbrevs=None, ctx=None):
        o1 = self.v1.resolve(name, kind)
        if o1.state != "UNRESOLVED":
            return Out(o1.state, o1.id, o1.cands, "V1")
        return self._memo(("M", name, kind, ctx), lambda: self._v2(name, kind, abbrevs or {}))

    def place(self, text, abbrevs=None, ctx=None):
        o1 = self.v1.place(text)
        if o1.state != "UNRESOLVED":
            return Out(o1.state, o1.id, o1.cands, "V1")
        return self._memo(("P", text, ctx), lambda: self._v2(text, "PLACE", abbrevs or {}))

    def _memo(self, k, fn):
        if k not in self.memo:
            self.memo[k] = fn()
        return self.memo[k]

    # -- v2
    def _v2(self, name, kind, abbrevs):
        raw = strip_trailing_abbr(str(name or "").strip())
        exp = expand(raw, abbrevs)
        n = normalise(exp)
        u = strip_trailing_abbr(subscripts(light(exp)))
        try:
            o = self._chain(n, u, kind)
        except LookupStop as e:
            return Out("UNRESOLVED", via=None, cls=e.cls)
        if o is not None:
            return o
        return Out("UNRESOLVED", cls=unresolved_class(name, kind))

    def _chain(self, n, u, kind):
        if not n:
            return None
        if kind == "DRUG":
            d = self.drug_norm(n)
            return (from_v1(self.v1.resolve(d, kind), "V1_NORM")
                    or decided(self.t["drug_universe"].get(d), "DRUG_UNIVERSE")
                    or self._chembl(d))
        if kind == "SMALL_MOLECULE":
            s = self.small_norm(n)
            return from_v1(self.v1.resolve(s, kind), "V1_NORM") or self._transmitter(s)
        if kind in rr.PROTEIN_KINDS:
            return (from_v1(self.v1.resolve(n, kind), "V1_NORM")
                    or decided(receptor_lookup(n, self.t["receptor"]), "RECEPTOR_TABLE")
                    or decided(self.t["markers"].get(n), "MARKER_TABLE")
                    or self._gene(n))
        if kind == "REGION":
            return from_v1(self.v1.resolve(n, kind), "V1_NORM") or self._region_v2(n, u)
        if kind == "CELL_POPULATION":
            return (from_v1(self.v1.resolve(n, kind), "V1_NORM") or self._msn(n) or self._cl(n, u)
                    or self._class(n) or self._neuron_at_region(n))
        if kind == "PLACE":
            return (from_v1(self.v1.place(n), "V1_NORM") or self._region_v2(n, u) or self._msn(n)
                    or self._cl(n, u) or self._class(n))
        return None

    def _chembl(self, d):
        ids = self.web.chembl(self.spellings(d), self.drug_norm)
        o = decided(ids, "CHEMBL")
        if o and o.state == "RESOLVED":
            self.labels[o.id] = {"kind": "DRUG", "label": self.web.chembl_label(o.id) or o.id.split(":", 1)[1]}
        return o

    def _transmitter(self, s):
        long = self.transmitters.get(s)
        if not long:
            return None
        o = self.v1.resolve(long, "SMALL_MOLECULE")
        ids = {i for i in (o.cands if o.state != "UNRESOLVED" else ()) if i in self.t["r2_small_molecules"]}
        return decided(ids, "TRANSMITTER_ABBREVIATION")

    def _gene(self, n):
        if len(n) < MIN_GENE:
            return None
        prim, syn = self.web.uniprot_gene(n)
        pool = prim or syn
        o = decided({"uniprot:" + a for a in pool}, "UNIPROT_GENE")
        if o and o.state == "RESOLVED":
            self.labels[o.id] = {"kind": "PROTEIN", "label": pool[o.id.split(":", 1)[1]]}
        return o

    def _region_table(self, n):
        return decided(self.t["regions"].get(n), "REGION_TABLE")

    def _uberon(self, n, u):
        hits = self.web.ols([q for q in dict.fromkeys([n, u]) if q], n, "uberon")
        ok = {oid: lab for oid, (lab, iri) in hits.items() if iri and self.web.under_brain(iri)}
        o = decided(set(ok), "OLS4_UBERON")
        if o and o.state == "RESOLVED":
            self.labels[o.id] = {"kind": "REGION", "label": ok[o.id]}
        return o

    def _region_v2(self, n, u):
        return self._region_table(n) or self._uberon(n, u)

    def _msn(self, n):
        return decided({cid for rx, cid in self.t["msn"] if rx.match(n)}, "MSN_GRAMMAR")

    def _cl(self, n, u):
        hits = self.web.ols([q for q in dict.fromkeys([n, u]) if q], n, "cl")
        o = decided(set(hits), "OLS4_CL")
        if o and o.state == "RESOLVED":
            self.labels[o.id] = {"kind": "CELL_POPULATION", "label": hits[o.id][0]}
        return o

    def _class(self, n):
        ids = self.t["classes"].get(n)
        o = decided(ids, "CLASS_TABLE")
        if o and o.state == "RESOLVED" and n in self.t["tan_keys"]:
            o.place = STRIATUM if self.t.get("striatum_ok") else None
        return o

    def _neuron_at_region(self, n):
        if not self.t.get("neuron"):
            return None
        for rx in NEURON_RX:
            m = rx.match(n)
            if not m:
                continue
            r = m.group("r").strip()
            ro = from_v1(self.v1.resolve(r, "REGION"), "V1_NORM") or self._region_v2(r, r)
            if ro is None:
                return None
            if ro.state != "RESOLVED":
                return Out("AMBIGUOUS", None, ro.cands, "NEURON_AT_REGION")
            return Out("RESOLVED", self.t["neuron"], (self.t["neuron"],), "NEURON_AT_REGION", place=ro.id)
        return None


# ---------------------------------------------------------------- the verified tables
def tables_for(check, reg=None, v1_small=None, universe=None):
    """The resolver's tables from a tables-check document (only rows whose state is OK)."""
    reg = reg or load_registry("r3-resolution-v2.json")
    ok = lambda rows: [r for r in rows if r.get("state") == "OK"]  # noqa: E731
    t = {"receptor": [dict(r) for r in ok(check["receptor_table"])]}
    t["markers"] = {}
    for r in ok(check["marker_table"]) + ok(check["family_markers"]):
        t["markers"].setdefault(normalise(r["key"]), set()).add(r["id"])
    t["regions"] = {}
    for r in ok(check["adjective_table"]) + ok(check["abbreviation_table"]):
        t["regions"].setdefault(normalise(r["key"]), set()).add(r["id"])
    cl_ok = {r["id"] for r in ok(check["cl_ids"])}
    t["classes"] = {}
    for k, cid in reg["cell_populations"]["class_table"].items():
        if cid in cl_ok:
            t["classes"].setdefault(normalise(k), set()).add(cid)
    t["tan_keys"] = {normalise("tonically active neuron"), normalise("tan")}
    t["striatum_ok"] = True
    t["msn"] = [(rx, cid) for rx, cid in msn_patterns(reg) if cid in cl_ok]
    t["neuron"] = NEURON if NEURON in cl_ok else None
    t["drug_universe"] = universe if universe is not None else drug_universe_index()
    t["r2_small_molecules"] = set(v1_small) if v1_small is not None else {
        x["id"] for x in load_registry("r2-admission-v1.json")["small_molecule_endpoints"]["list"]}
    return t


def drug_universe_index(du=None, salts=None):
    """drug_norm(label or name) -> {chembl:<parent>} over drug-universe-v1.json."""
    du = du or load_registry("drug-universe-v1.json")
    salts = salts if salts is not None else set(load_registry("r3-resolution-v2.json")["drugs"]["salt_words_dropped"])
    idx = {}
    for d in du["drugs"]:
        for nme in [d["label"]] + list(d.get("names") or []):
            k = " ".join(w for w in normalise(nme).split() if w not in salts)
            if k:
                idx.setdefault(k, set()).add("chembl:" + d["chembl"])
    return idx


def table_labels(check):
    """id -> {kind, label} for every verified table row."""
    out = {}
    for r in check["receptor_table"] + check["marker_table"]:
        if r.get("state") == "OK":
            out[r["id"]] = {"kind": "PROTEIN", "label": r["symbol"]}
    for r in check["family_markers"]:
        if r.get("state") == "OK":
            out[r["id"]] = {"kind": "FAMILY", "label": r["id"].split(":")[-1]}
    for r in check["adjective_table"] + check["abbreviation_table"]:
        if r.get("state") == "OK" and r.get("label"):
            out.setdefault(r["id"], {"kind": "REGION", "label": r["label"]})
    for r in check["cl_ids"]:
        if r.get("state") == "OK":
            out[r["id"]] = {"kind": "CELL_POPULATION", "label": r["label"]}
    return out


FAMILY_MARKERS = ["Fos-like immunoreactivity", "FLI", "CaMKII", "ERK1/2", "HSP-70", "GABA(B)"]


def verify_tables(reg, web, v1, famplex):
    """The tables-check document (P2): every row of every table with its state (OK or the reason it is dropped)."""
    doc = {"schema": "mechmap/p3b/tables-check/v1", "registry": "r3-resolution-v2.json",
           "brief": "discovery/mechmap/HANDOFF-2026-10-06d.md P2"}
    doc["chembl"] = web.chembl_status()
    sym_cache = {}

    def sym(symbol):
        if symbol not in sym_cache:
            try:
                sym_cache[symbol] = ("OK", web.uniprot_symbol(symbol))
            except LookupStop as e:
                sym_cache[symbol] = (e.cls, [])
        return sym_cache[symbol]

    def sym_row(row):
        st, hits = sym(row["symbol"])
        if st != "OK":
            return dict(row, state="DROPPED", reason=st, id=None, accession=None)
        if len(hits) != 1:
            return dict(row, state="DROPPED", reason="NO_ENTRY" if not hits else "MULTIPLE_ENTRIES", id=None,
                        accession=None, accessions=[h[0] for h in hits])
        return dict(row, state="OK", reason=None, id="uniprot:" + hits[0][0], accession=hits[0][0])

    doc["receptor_table"] = [sym_row(r) for r in receptor_rows(reg)]
    doc["marker_table"] = [sym_row({"key": k, "symbol": s}) for k, s in reg["proteins_and_families"]["marker_table"].items()]
    names = {}
    for e in sorted(famplex.entities):
        names.setdefault(normalise(e), set()).add(e)
    for ns, ident, fplx in famplex.equiv:
        if ns == "BEL":
            names.setdefault(normalise(ident), set()).add(fplx)
    fm = []
    for mk in FAMILY_MARKERS:
        hit = sorted(names.get(normalise(mk), ()))
        if len(hit) == 1:
            fm.append({"key": mk, "state": "OK", "reason": None, "id": "fam:FPLX:" + hit[0]})
        else:
            fm.append({"key": mk, "state": "DROPPED", "reason": "FAMPLEX_NOT_LISTED" if not hit else "FAMPLEX_TWO_NAMES",
                       "id": None})
    doc["family_markers"] = fm
    resolver = Resolver2(v1, {"receptor": [], "markers": {}, "regions": {}, "classes": {}, "tan_keys": set(), "msn": [],
                              "neuron": None, "drug_universe": {}, "r2_small_molecules": set()}, web, reg)

    def region_row(key, target):
        n = normalise(target)
        try:
            o = from_v1(v1.resolve(n, "REGION"), "V1_NORM") or resolver._uberon(n, strip_trailing_abbr(subscripts(light(target))))
        except LookupStop as e:
            return {"key": key, "target": target, "state": "DROPPED", "reason": e.cls, "id": None, "via": None, "label": None}
        if o is None or o.state != "RESOLVED":
            return {"key": key, "target": target, "state": "DROPPED", "reason": "NO_TERM" if o is None else "AMBIGUOUS",
                    "id": None, "via": None, "label": None, "candidates": list(o.cands) if o else []}
        lab = (resolver.labels.get(o.id) or {}).get("label")
        return {"key": key, "target": target, "state": "OK", "reason": None, "id": o.id, "via": o.via, "label": lab}

    doc["adjective_table"] = [region_row(k, v) for k, v in reg["regions"]["adjective_table"].items()]
    doc["abbreviation_table"] = [region_row(k, v) for k, v in reg["regions"]["abbreviation_table"].items()]
    expect = expected_cl_labels(reg)
    cl = []
    for cid in sorted(expect):
        try:
            got = web.ols_term(cid)
        except LookupStop as e:
            cl.append({"id": cid, "expected_label": expect[cid], "state": "DROPPED", "reason": e.cls, "label": None})
            continue
        if got is None:
            cl.append({"id": cid, "expected_label": expect[cid], "state": "DROPPED", "reason": "NOT_FOUND", "label": None})
        elif got[1]:
            cl.append({"id": cid, "expected_label": expect[cid], "state": "DROPPED", "reason": "OBSOLETE", "label": got[0]})
        elif got[0] != expect[cid]:
            cl.append({"id": cid, "expected_label": expect[cid], "state": "DROPPED", "reason": "LABEL_MISMATCH", "label": got[0]})
        else:
            cl.append({"id": cid, "expected_label": expect[cid], "state": "OK", "reason": None, "label": got[0]})
    doc["cl_ids"] = cl
    cnt = {}
    for k in ("receptor_table", "marker_table", "family_markers", "adjective_table", "abbreviation_table", "cl_ids"):
        c = collections.Counter(r["state"] for r in doc[k])
        cnt[k] = {"rows": len(doc[k]), "OK": c.get("OK", 0), "DROPPED": c.get("DROPPED", 0),
                  "dropped_by_reason": dict(sorted(collections.Counter(r["reason"] for r in doc[k] if r["state"] != "OK").items()))}
    doc["counts"] = cnt
    return doc


def expected_cl_labels(reg, slice_reg=None):
    """CL id -> the label its table implies (registry `ids` of cell_populations)."""
    sl = slice_reg or load_registry("r3-slice-v1.json")
    slice_labels = {r["id"]: r["label"] for r in sl["resolution"]["cell_populations"]}
    want = {"CL:0000617": "GABAergic neuron", "CL:0000679": "glutamatergic neuron", "CL:0000850": "serotonergic neuron",
            "CL:0000108": "cholinergic neuron", NEURON: "neuron"}
    out = {}
    for cid in set(reg["cell_populations"]["class_table"].values()):
        out[cid] = want.get(cid)
    for cid in reg["cell_populations"]["msn_grammar"]:
        out[cid] = slice_labels.get(cid)
    out[NEURON] = "neuron"
    return {k: v for k, v in sorted(out.items())}
