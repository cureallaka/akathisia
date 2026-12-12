"""Resolution v4 (HANDOFF-2026-10-13 T2, pinned rules P1 and P2; registry/rsi-v1.json method layer). No model call.

Resolver4 is tools/r3c_resolve.py's Resolver3 (imported unchanged, built with the same arguments as
r3c_store.resolver) with five rules applied only AFTER it, and only to an outcome it leaves open:
- a RESOLVED outcome is returned unchanged (P2: every id the stores admitted stays);
- an UNRESOLVED outcome whose class is a registered class (MIXTURE, GENOTYPE, PROCEDURE, ...) or a lookup stop
  (LOOKUP_CAP, LOOKUP_FAILED, FIREWALL) is returned unchanged;
- places, readouts and the kinds SMALL_MOLECULE, REGION and CELL_POPULATION are never touched (the kind chooses the
  pool, never the id; small molecules stay on r2-admission-v1.json's list).
The rules (RULES below; runs/RSI-1/rules.json is generated from them), in order, the first that yields ids deciding;
one id resolves, two or more make the mention AMBIGUOUS (P1: nothing is guessed):
 R1 FAMPLEX_FAMILY_OVER_DESCENDANTS (PROTEIN kinds, AMBIGUOUS): exactly one candidate is fam:FPLX:X and every other
    candidate is a FamPlex descendant of X through isa/partof (a fam:FPLX id under X, or a UniProt entity whose label is
    an HGNC symbol under X) -> fam:FPLX:X, the family the name registers (P1: a family name resolves to the family id,
    never to a member). Any candidate outside X keeps the mention AMBIGUOUS.
 R2 FAMPLEX_FAMILY_NAME (PROTEIN kinds, UNRESOLVED): a variant's name key (r3_resolve.key, resolve.Resolver.variants of
    the name as written, then of its abbreviation expansion) equals a FamPlex entities.csv name read with underscores
    as spaces -> fam:FPLX:<name>.
 R3 SYMBOL_VARIANT (PROTEIN kinds, UNRESOLVED): the whole name (or, in a name of two or more words, its last word
    made singular), name key with
    whitespace, brackets, '/', ',', '.' and apostrophes removed (at least 3 characters left), equals the same key of a
    registered name: the v1 seed, family and UniProt pools (a UniProt name only when the name guard's table already
    answered it and it passes; no new guard question) or a FamPlex name. Parenthesised parts are never used alone,
    and no letter or sign is dropped (so "deltaFosB" never reaches FosB).
 R4 CHEMBL_SPELLING_VARIANT (DRUG, UNRESOLVED): over the ChEMBL searches the resolver itself made (its spellings, all
    cached), molecules whose preferred name or a molecule synonym equals the drug's normal form once whitespace,
    hyphens, commas, '&' and brackets are removed; each maps to its parent, one parent resolves.
 R5 CODE_FORM_VARIANT (DRUG, UNRESOLVED): a drug normal form that is wholly a research code (CODE_FULL: a letter
    prefix of 1-6 letters, optionally a second part joined by '&', '-' or a space, then digits with optional ',', '-'
    or spaces and at most one letter suffix) is searched as <prefix> <digits>, <prefix>-<digits> and
    <prefix><digits> (separators removed inside each part; forms the resolver already searched are not sent again),
    with R4's equality.
R4 and R5 never apply to a name carrying a stereo descriptor ((+), (-), (±), (R), D-, L-, levo, dextro, a dangling
leading sign) or an isotope bracket, and never match a ChEMBL name carrying a sign descriptor or an isotope bracket:
removing those characters would change the molecule.
Lookups: R5's searches and a resolved parent's label go through net under tools/rsi1_net.py (cache first; live only
within the dry run's caps). A deferred host gives the class LOOKUP_DEFERRED, a reached cap LOOKUP_CAP; a dry run gives
DRY_RUN. Every outcome a rule decides has via RSI1_<RULE>, so the build's census and quarantine counts show it.
"""
import collections
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names as nm  # noqa: E402
import net  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import rsi1_net  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
PROTEIN_KINDS = rr.PROTEIN_KINDS
FPLX = "fam:FPLX:"
VERSION = "rsi1-resolution-v4"
STOP_CLASSES = rb.STOP_CLASSES
OPEN_CLASSES = (None, "OTHER")
SYM_DROP = re.compile(r"[\s()\[\]/,.'’]")
SPELL_DROP = re.compile(r"[\s\-‐-―,&()\[\]'’]")
SIGN_RX = re.compile(r"[+±∓−]|\(\s*[-–—]+\s*\)|^\s*[-–—]")
ISOTOPE_RX = re.compile(r"\[\s*\(?\s*\d{1,3}\s*\)?\s*[A-Za-z]{1,2}\s*\]|\(\s*\d{1,3}\s*\)\s*H\b|\b\d{1,3}H-|^\s*\d{1,3}[A-Z][a-z]?\b")
STEREO_RX = re.compile(r"\(\s*(?:[+\-−–±]|\+\s*/\s*[-−]|--|[RS]|[RS]\s*,\s*[RS])\s*\)|^[DLdlRS]\s*-\s*(?=[A-Za-z])|"
                       r"^(?:levo|dextro)|±", re.I)   # tools/rsi1_diagnose.py STEREO_RX (T1), unchanged
CODE_FULL = re.compile(r"^(?P<p>[a-z]{1,6}(?:[&\- ][a-z]{1,4})?)[ \-]?(?P<d>[0-9](?:[0-9, \-]*[0-9])?(?:[ \-]?[a-z])?)$")
RULES = [
    {"id": "FAMPLEX_FAMILY_OVER_DESCENDANTS", "order": 1, "kinds": list(PROTEIN_KINDS), "applies_to": "AMBIGUOUS",
     "rule": "exactly one candidate is fam:FPLX:X and every other candidate is a FamPlex isa/partof descendant of X "
             "(a fam:FPLX id under X or a UniProt entity whose label is an HGNC symbol under X) -> fam:FPLX:X",
     "source": "FamPlex relations.csv at the pinned commit (tools/famplex.py COMMIT); candidates from the unchanged "
               "resolver's registered names"},
    {"id": "FAMPLEX_FAMILY_NAME", "order": 2, "kinds": list(PROTEIN_KINDS), "applies_to": "UNRESOLVED, class OTHER",
     "rule": "a variant's name key equals a FamPlex entities.csv name (underscores read as spaces) -> fam:FPLX:<name>",
     "source": "FamPlex entities.csv at the pinned commit"},
    {"id": "SYMBOL_VARIANT", "order": 3, "kinds": list(PROTEIN_KINDS), "applies_to": "UNRESOLVED, class OTHER",
     "rule": "the whole name's key (or, in a name of two or more words, its last word made singular) with "
             "whitespace, brackets, '/', ',', '.' and "
             "apostrophes removed (>= 3 characters) equals the same key of a registered name (v1 seed, family and "
             "guard-passed UniProt pools, FamPlex names); parenthesised parts never alone",
     "source": "registry/seeds-v1.json, store/v3/entities.jsonl names, UniProt registered names (names.py, guard "
               "table only), FamPlex entities.csv"},
    {"id": "CHEMBL_SPELLING_VARIANT", "order": 4, "kinds": ["DRUG"], "applies_to": "UNRESOLVED, class OTHER",
     "rule": "over the resolver's own cached ChEMBL searches, a molecule whose pref_name or synonym equals the drug "
             "normal form with whitespace, hyphens, commas, '&' and brackets removed; one parent resolves; no stereo "
             "descriptor or isotope bracket on either side",
     "source": "ChEMBL molecule/search.json (cached), release in the store manifest"},
    {"id": "CODE_FORM_VARIANT", "order": 5, "kinds": ["DRUG"], "applies_to": "UNRESOLVED, class OTHER",
     "rule": "a drug normal form that is wholly a research code is searched as '<prefix> <digits>', "
             "'<prefix>-<digits>' and '<prefix><digits>' (not resent when already searched); R4's equality",
     "source": "ChEMBL molecule/search.json (live within runs/RSI-1/dry-run.json's caps, cached in "
               "work/cache/http-rsi1)"},
]


# ---------------------------------------------------------------- keys
def sym_key(s):
    return SYM_DROP.sub("", rr.key(s))


def spell_key(d):
    """d: a drug normal form (Resolver2.drug_norm of normalise)."""
    return SPELL_DROP.sub("", d)


def spell_ok(s):
    """A name R4 and R5 may compare: no sign descriptor, no isotope bracket."""
    return bool(s) and not SIGN_RX.search(s) and not ISOTOPE_RX.search(s)


def drug_name_ok(s):
    return spell_ok(s) and not STEREO_RX.search(s)


def whole_forms(name):
    """The whole name and, for a name of two or more words, the whole name with its last word singular as
    resolve.Resolver.variants makes it. A one-word name keeps its final s: in a symbol it is a letter (Galphas is
    G-alpha-s, not a plural of Galpha)."""
    s = re.sub(r"\s+", " ", str(name or "")).strip()
    out = [s] if s else []
    w = s.split(" ")
    if len(w) >= 2 and len(w[-1]) > 4 and re.search(r"[^s]s$", w[-1], re.I):
        out.append(" ".join(w[:-1] + [w[-1][:-1]]))
    return out


def code_forms(d):
    """R5's search forms of a drug normal form that is wholly a research code, else []."""
    m = CODE_FULL.match(d)
    if not m:
        return []
    p = re.sub(r"[&\- ]", "", m.group("p"))
    n = re.sub(r"[, \-]", "", m.group("d"))
    if len(re.sub(r"[a-z]", "", n)) < 2:
        return []
    return [f"{p} {n}", f"{p}-{n}", f"{p}{n}"]


# ---------------------------------------------------------------- FamPlex
class Families:
    """FamPlex entity names and isa/partof descendants (tools/famplex.py at the pinned commit)."""

    def __init__(self, fp, ents):
        self.fp, self.ents = fp, ents
        self.by_key = collections.defaultdict(set)
        for n in fp.entities:
            self.by_key[rr.key(n.replace("_", " "))].add(FPLX + n)

    def ids_for_key(self, k):
        return set(self.by_key.get(k, ()))

    def descendants(self, name):
        fams, syms, stack, seen = set(), set(), [("FPLX", name)], set()
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            for ns, i, _rel in self.fp.children.get(node, []):
                if ns == "HGNC":
                    syms.add(i)
                elif ns == "FPLX":
                    fams.add(i)
                    stack.append((ns, i))
        return fams, syms

    def over_descendants(self, cands):
        """R1: fam:FPLX:X when X is the one candidate every other candidate descends from, else None."""
        cands = list(cands)
        if len(cands) < 2:
            return None
        hits = []
        for x_id in [c for c in cands if c.startswith(FPLX)]:
            fams, syms = self.descendants(x_id[len(FPLX):])
            if all(c == x_id or (c.startswith(FPLX) and c[len(FPLX):] in fams)
                   or (c.startswith("uniprot:") and (self.ents.get(c) or {}).get("label") in syms) for c in cands):
                hits.append(x_id)
        return hits[0] if len(hits) == 1 else None

    def kind_label(self, eid):
        """(kind, label) for a fam:FPLX id store v3 lacks: COMPLEX when it has partof children, else FAMILY."""
        n = eid[len(FPLX):]
        rels = {rel for _ns, _i, rel in self.fp.children.get(("FPLX", n), [])}
        return ("COMPLEX" if "partof" in rels else "FAMILY"), n


# ---------------------------------------------------------------- R3's index
def table_guard(nmx, ents):
    """The name guard read from its table only: a name the table has not answered is refused (no lookup)."""
    owners = nmx.owners

    def guard(eid, name):
        if len(name) >= nm.MIN_LEN and name.lower() not in owners:
            return "GUARD_UNANSWERED"
        return nm.guard_reason(name, owners, nm.own_accessions(nm.base_id(eid), ents))
    return guard


class SymbolIndex:
    def __init__(self, pools, guard, fam):
        self.idx = collections.defaultdict(set)
        for k, ids in list(pools.seed_idx.items()) + list(pools.fam_idx.items()):
            self._add(k, ids)
        for k, byid in pools.prot_idx.items():
            for eid, name in byid.items():
                if not guard(eid, name):
                    self._add(k, {eid})
        for k, ids in fam.by_key.items():
            self._add(k, ids)

    def _add(self, k, ids):
        s = SYM_DROP.sub("", k)
        if len(s) >= rr.MIN_LEN:
            self.idx[s] |= set(ids)

    def ids(self, name):
        s = sym_key(name)
        return set(self.idx.get(s, ())) if len(s) >= rr.MIN_LEN else set()


# ---------------------------------------------------------------- the web
class Web4(rc.Web3):
    """rc.Web3 that reads the build's own cap file (read only) and persists a cap reached in this cycle only to its
    own file (work/rsi1/lookup-cap-<part>.json)."""

    def __init__(self, base_cap_file, cap_file, fw=None):
        super().__init__(cap_file=None, fw=fw)
        self.own_file = cap_file
        self.own = set()
        for path, dest in ((base_cap_file, None), (cap_file, self.own)):
            if path and os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    got = set(json.load(f))
                self.capped |= got
                if dest is not None:
                    dest |= got

    def _cap(self, url):
        self.capped.add(url)
        self.own.add(url)
        if self.own_file:
            os.makedirs(os.path.dirname(self.own_file), exist_ok=True)
            with open(self.own_file, "w", encoding="utf-8", newline="\n") as f:
                json.dump(sorted(self.own), f, indent=0)


# ---------------------------------------------------------------- the resolver
class Resolver4(rc.Resolver3):
    """rc.Resolver3 with R1-R5 after it (module docstring). `hits`: (ctx, name, kind) -> rule id of every outcome a
    rule decided (RESOLVED or AMBIGUOUS)."""

    def __init__(self, v1, tables, web, fam, sym, reg=None, universe=None):
        super().__init__(v1, tables, web, reg, universe)
        self.fam, self.sym = fam, sym
        self.hits = {}
        self.stops = collections.Counter()   # class of a rule lookup that stopped -> mentions
        self.dry_forms = set()               # drug normal forms a dry run stopped (the label-request bound)

    def resolve(self, name, kind, abbrevs=None, ctx=None):
        o = super().resolve(name, kind, abbrevs, ctx)
        if o.state == "RESOLVED" or kind not in PROTEIN_KINDS + ("DRUG",):
            return o
        if o.state == "UNRESOLVED" and o.cls not in OPEN_CLASSES:
            return o
        k = ("RSI1", name, kind, ctx)
        if k not in self.memo:
            out = self._v4(o, name, kind, abbrevs or {})
            if out.via and out.via.startswith("RSI1_") and out.state in ("RESOLVED", "AMBIGUOUS"):
                self.hits[(ctx, name, kind)] = {"rule": out.via[len("RSI1_"):], "state": out.state, "id": out.id,
                                                "cands": list(out.cands), "before": o.state}
            self.memo[k] = out
        return self.memo[k]

    def _out(self, ids, rule):
        """decided() for a rule's id set (None when empty), with labels for ids store v3 lacks."""
        o = rb.decided(ids, "RSI1_" + rule)
        if o is not None and o.state == "RESOLVED" and o.id.startswith(FPLX) and o.id not in self.fam.ents:
            kind, label = self.fam.kind_label(o.id)
            self.labels[o.id] = {"kind": kind, "label": label}
        return o

    def _first(self, per, rule):
        for ids in per:
            if ids:
                return self._out(ids, rule)
        return None

    def _v4(self, o, name, kind, abbrevs):
        raw = rb.strip_trailing_abbr(str(name or "").strip())
        exp = rb.expand(raw, abbrevs)
        forms = list(dict.fromkeys(x for x in (str(name or "").strip(), exp) if x))
        if o.state == "AMBIGUOUS":
            if kind in PROTEIN_KINDS:
                x = self.fam.over_descendants(o.cands)
                if x:
                    return self._out({x}, "FAMPLEX_FAMILY_OVER_DESCENDANTS")
            return o
        if kind in PROTEIN_KINDS:
            return (self._first([self.fam.ids_for_key(rr.key(v)) for f in forms for v in rr.variants(f, kind)],
                                "FAMPLEX_FAMILY_NAME")
                    or self._first([self.sym.ids(v) for f in forms for v in whole_forms(f)], "SYMBOL_VARIANT")
                    or o)
        if not (drug_name_ok(str(name or "")) and drug_name_ok(exp)):
            return o
        d = self.drug_norm(rb.normalise(exp))
        if not d:
            return o
        try:
            r = self._chembl_spell(d, self.spellings(d), "CHEMBL_SPELLING_VARIANT")
            if r is None:
                done = set(self.spellings(d))
                r = self._chembl_spell(d, [f for f in code_forms(d) if f not in done], "CODE_FORM_VARIANT")
        except rb.LookupStop as e:
            self.stops[e.cls] += 1
            return rb.Out("UNRESOLVED", cls=e.cls)
        except rsi1_net.LookupDeferred:
            self.stops["LOOKUP_DEFERRED"] += 1
            return rb.Out("UNRESOLVED", cls="LOOKUP_DEFERRED")
        except rsi1_net.DryRun:
            self.stops["DRY_RUN"] += 1
            self.dry_forms.add(d)
            return rb.Out("UNRESOLVED", cls="DRY_RUN")
        return r or o

    def _chembl_spell(self, d, forms, rule):
        """R4/R5: parents of molecules one of whose names has d's spelling key, over the searches of `forms`."""
        want = spell_key(d)
        parents, matched = set(), {}
        for s in forms:
            j = self.web.get_json(rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"}), s)
            for m in (j or {}).get("molecules") or []:
                names = [m.get("pref_name")] + [x.get("molecule_synonym") for x in m.get("molecule_synonyms") or []]
                hit = next((x for x in names if x and spell_ok(x) and spell_key(self.drug_norm(x)) == want), None)
                if hit is None:
                    continue
                mid = m.get("molecule_chembl_id")
                par = (m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or mid
                if mid == par and m.get("pref_name"):
                    self.web.labels["chembl:" + par] = m["pref_name"]
                matched.setdefault("chembl:" + par, hit)
                parents.add("chembl:" + par)
        o = rb.decided(parents, "RSI1_" + rule)
        if o is not None and o.state == "RESOLVED":
            try:
                lab = self.web.chembl_label(o.id)
            except (rb.LookupStop, net.CacheMiss):
                lab = None
            self.labels[o.id] = {"kind": "DRUG", "label": lab or matched[o.id] + rc.NO_PREF}
        return o


def build(ctx, base_cap_file, cap_file, check=None, fp=None):
    """(Resolver4, tables-check document) for a store context: the arguments r3c_store.resolver gives Resolver3."""
    import famplex
    import r3_store as rs
    import r3b_store as rbs
    check = check or rs.read_json(rbs.TABLES_CHECK)
    if check is None:
        raise FileNotFoundError("runs/P3B/tables-check.json is missing")
    fam = Families(fp or famplex.FamPlex(), ctx["ents"])
    sym = SymbolIndex(ctx["pools"], table_guard(ctx["nmx"], ctx["ents"]), fam)
    return Resolver4(ctx["pools"], rb.tables_for(check), Web4(base_cap_file, cap_file), fam, sym), check
