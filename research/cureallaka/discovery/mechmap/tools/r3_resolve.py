"""R3 name resolution (HANDOFF-2026-10-06b P6; registry/r3-slice-v1.json `resolution`, r3-readouts-v1.json). No model
call. Code maps every mention to an id from registered lists; a mention that maps to none is UNRESOLVED, one that maps
to two or more ids is AMBIGUOUS, and nothing is ever guessed.

Name key (all pools): NFKC, Greek letters spelled out (alpha, beta, gamma, delta, kappa, mu), case-folded, hyphens and
dashes read as spaces, whitespace collapsed. Variants of a mention: resolve.Resolver.variants (the P2 resolver's name
variants: the mention, its parts outside and inside one trailing parenthesis, the singular of its last word; for
compounds also the hyphenated and comma-free forms). The first variant that yields at least one id decides.

Pools (the extractor's ENTITY kind chooses the pool; never the id):
- PROTEINS (kinds PROTEIN, PROTEIN_FAMILY_OR_COMPLEX), whole-name equality of keys, over
  (a) seeds-v1 names of OK rows: the hand-list label left of the colon with a parenthesis and a trailing " states"
      removed (e.g. `D2`, `A2A`, `DARPP-32`), the row's symbol, and an engagement row's name; seed names are curated
      and not guarded. A mention of the form `[<transmitter>] <seed name> [<transmitter>] receptor(s)` or
      `<seed name>R` (transmitter: dopamine, adenosine, serotonin, histamine, muscarinic) is also tried against the
      seed names only;
  (b) UniProt registered names (names.py: gene names and synonyms, recommended and alternative protein names) and the
      label of every PROTEIN entity of store v3, each under va-v4's name guard (names.py Names.reason: at least 3
      characters and not the primary gene name of a different reviewed human entry);
  (c) the label and names of every FAMILY and COMPLEX entity of store v3 (FamPlex, SIGNOR, ChEMBL names; members' gene
      names are not family names here), at least 3 characters.
- COMPOUNDS (kinds SMALL_MOLECULE, DRUG), whole-name equality of keys, over the 28 endpoints of r2-admission-v1.json
  (the list label and the ChEBI label and synonyms from OLS4, names.py small_molecule_names) and the 56 A-seed drugs
  of runs/P0/engagement/drugs.json (label and names: ChEMBL preferred name and synonyms).
- PLACES: REGION mentions against the registered regions, CELL_POPULATION mentions against the registered cell
  populations, and a mention's `place` against both (r3-slice-v1 names_rule: case-insensitive whole-word match;
  a name matching two ids is AMBIGUOUS; a plural s or es right after a name counts as the name). Only rows
  runs/P3A/slice-ids-check.json found OK are used. A match lying
  inside a longer match is dropped (so "dorsal striatum" is the dorsal striatum, not also the striatum); the ids of
  the remaining matches decide.
- READOUTS (kind BEHAVIOUR_MEASURE): a key equal to a phrase the readout review CLEARED
  (runs/P3A/readouts-cleared.json) maps to that phrase's construct; a key in no list, or variants reaching two
  constructs, is UNMAPPED_READOUT (r3-readouts-v1 rule).
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resolve import Resolver  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "Δ": "delta", "κ": "kappa", "μ": "mu", "µ": "mu"}
PROTEIN_KINDS = ("PROTEIN", "PROTEIN_FAMILY_OR_COMPLEX")
COMPOUND_KINDS = ("SMALL_MOLECULE", "DRUG")
TRANSMITTERS = "dopamine|adenosine|serotonin|histamine|muscarinic"
SEED_RX = re.compile(r"^(?:(?:" + TRANSMITTERS + r")\s+)?(?P<core>.+?)(?:\s+(?:" + TRANSMITTERS + r"))?(?:\s+receptors?|R)$",
                     re.IGNORECASE)
MIN_LEN = 3


def key(s):
    """The name key (module docstring)."""
    t = unicodedata.normalize("NFKC", str(s or ""))
    for g, w in GREEK.items():
        t = t.replace(g, w)
    t = t.casefold()
    t = re.sub(r"[\-‐-―]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def variants(name, kind):
    return Resolver.variants(name, "COMPOUND" if kind in COMPOUND_KINDS else kind)


class Outcome:
    """A mention's resolution: state RESOLVED (id), UNRESOLVED or AMBIGUOUS (candidates)."""

    def __init__(self, state, eid=None, cands=(), via=None):
        self.state, self.id, self.cands, self.via = state, eid, tuple(cands), via

    def __repr__(self):
        return f"Outcome({self.state}, {self.id}, {self.cands})"


def decide(per_variant):
    """per_variant: candidate-id sets in variant order -> Outcome (the first non-empty set decides)."""
    for cands in per_variant:
        if cands:
            c = sorted(cands)
            return Outcome("RESOLVED", c[0], c) if len(c) == 1 else Outcome("AMBIGUOUS", None, c)
    return Outcome("UNRESOLVED")


# ---------------------------------------------------------------- seeds
def seed_names(row):
    """The curated names of one OK seeds-v1 row (module docstring (a))."""
    out = []
    name = (row.get("name") or "").strip()
    if row.get("source") == "SPEC_6_2" and ":" in name:
        left = name.split(":", 1)[0].strip()
        left = re.sub(r"\s*\([^()]*\)\s*$", "", left).strip()
        left = re.sub(r"\s+states$", "", left).strip()
        out.append(left)
    elif name:
        out.append(name)
    if row.get("symbol"):
        out.append(row["symbol"])
    return [n for n in dict.fromkeys(out) if n]


# ---------------------------------------------------------------- places
def _rx(name):
    """A registered place name as a whole word of the key; a plural s or es right after it counts as the name
    (`MSNs`, `iSPNs`: resolve.variants singularises only last words longer than 4 characters)."""
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(key(name)) + r"(?:s|es)?(?![A-Za-z0-9])")


def place_ids(text, pool):
    """Ids whose names occur in the text as whole words (keys), a match inside a longer match dropped."""
    t = key(text)
    found = []
    for pid, rxs in pool:
        for rx in rxs:
            for m in rx.finditer(t):
                found.append((m.start(), m.end(), pid))
    keep = [f for f in found
            if not any(g[0] <= f[0] and f[1] <= g[1] and (g[1] - g[0]) > (f[1] - f[0]) for g in found)]
    return {f[2] for f in keep}


class Pools:
    """The four pools of the module docstring, built from registry data passed in (so the self-test can build them
    from fixtures). guard(eid, name) -> None when the name may be used for that UniProt entity, else a reason."""

    def __init__(self, seeds_rows, protein_names, families, compounds, regions, cells, readouts, guard):
        self.guard = guard
        self.seed_idx, self.prot_idx, self.fam_idx, self.comp_idx = {}, {}, {}, {}
        for row in seeds_rows:
            if row.get("check") == "OK" and row.get("id") and row.get("kind") in ("PROTEIN", "FAMILY", "COMPLEX"):
                for n in seed_names(row):
                    self.seed_idx.setdefault(key(n), set()).add(row["id"])
        for eid, names in protein_names.items():   # eid -> names (label first)
            for n in names:
                self.prot_idx.setdefault(key(n), {}).setdefault(eid, n)
        for eid, names in families.items():         # FAMILY / COMPLEX ids -> names
            for n in names:
                if len(n) >= MIN_LEN:
                    self.fam_idx.setdefault(key(n), set()).add(eid)
        for eid, names in compounds.items():         # chebi: / chembl: ids -> names
            for n in names:
                self.comp_idx.setdefault(key(n), set()).add(eid)
        self.regions = [(r["id"], [_rx(n) for n in [r["label"]] + list(r["names"])]) for r in regions]
        self.cells = [(r["id"], [_rx(n) for n in [r["label"]] + list(r["names"])]) for r in cells]
        self.readouts = {}
        for construct, phrases in readouts.items():  # construct -> cleared phrases
            for p in phrases:
                self.readouts.setdefault(key(p), set()).add(construct)

    def protein_candidates(self, v):
        k = key(v)
        out = set(self.seed_idx.get(k, ())) | set(self.fam_idx.get(k, ()))
        for eid, name in sorted(self.prot_idx.get(k, {}).items()):
            if not self.guard(eid, name):
                out.add(eid)
        return out

    def guard_names(self, mentions):
        """The UniProt names (as registered) that the mentions' variants reach (to batch the guard questions)."""
        out = set()
        for name, kind in mentions:
            if kind in PROTEIN_KINDS:
                for v in variants(name, kind):
                    out |= set(self.prot_idx.get(key(v), {}).values())
        return out

    def resolve(self, name, kind):
        """Outcome for one ENTITY mention (name as written, the extractor's kind)."""
        if not (name or "").strip():
            return Outcome("UNRESOLVED")
        vs = variants(name, kind)
        if kind in PROTEIN_KINDS:
            per = [self.protein_candidates(v) for v in vs]
            out = decide(per)
            if out.state == "UNRESOLVED":
                for v in vs:
                    m = SEED_RX.match(v.strip())
                    if m:
                        c = self.seed_idx.get(key(m.group("core")), set())
                        if c:
                            o = decide([c])
                            o.via = "SEED_RECEPTOR_FORM"
                            return o
            return out
        if kind in COMPOUND_KINDS:
            return decide([set(self.comp_idx.get(key(v), ())) for v in vs])
        if kind == "REGION":
            return decide([place_ids(v, self.regions) for v in vs])
        if kind == "CELL_POPULATION":
            return decide([place_ids(v, self.cells) for v in vs])
        return Outcome("UNRESOLVED")

    def place(self, text):
        """Outcome for a mention's place (regions and cell populations together)."""
        if not (text or "").strip():
            return Outcome("UNRESOLVED")
        return decide([place_ids(v, self.regions + self.cells) for v in variants(text, "PLACE")])

    def readout(self, name):
        """Outcome for a BEHAVIOUR_MEASURE: RESOLVED to one construct, else UNRESOLVED (UNMAPPED_READOUT)."""
        cands = set()
        for v in variants(name or "", "READOUT"):
            cands |= self.readouts.get(key(v), set())
        return Outcome("RESOLVED", sorted(cands)[0], sorted(cands)) if len(cands) == 1 else Outcome("UNRESOLVED", None, sorted(cands))


# ---------------------------------------------------------------- loading the registered lists
def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def slice_rows(sl, ok_ids):
    """(regions, cell populations) of r3-slice-v1, only the rows whose ids the OLS4 re-check found OK."""
    res = sl["resolution"]
    return ([r for r in res["regions"] if r["id"] in ok_ids], [r for r in res["cell_populations"] if r["id"] in ok_ids])
