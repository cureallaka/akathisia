"""Resolution v5 for RSI-3 (HANDOFF-2026-10-13c T2, pinned rules P1-P3, the orchestrator's rulings for T2). No model
call, no network: importing tools/rsi3_sources.py installs tools/rsi3_guard.py with no host.

Resolver5 is tools/rsi2_resolve.py's Resolver4D (resolution v4, imported unchanged) with one step applied only AFTER
it (`after_v4`), and only to an outcome v4 leaves open:
- RESOLVED and AMBIGUOUS outcomes, registered classes (MIXTURE, GENOTYPE, ...) and lookup stops are returned
  unchanged (P2: every id the stores admitted stays; nothing v4 decided is reopened); places are never touched;
- an open outcome (UNRESOLVED, class None or OTHER) of a kind in ROUTES is looked up in the bulk name indexes of that
  kind's id space (tools/rsi3_sources.py's builders, run in memory over the cached §1.2 files): the forms are
  rsi1_resolve.whole_forms of the name as written, of its abbreviation expansion and, for SMALL_MOLECULE, of the
  store's small-molecule normal form (Resolver2.small_norm), each under r3_resolve.key (the existing normalisation);
  a key shorter than r3_resolve.MIN_LEN is never looked up; the first form with any hit decides;
- P1: the ids are the union over the kind's sources. One id resolves (via RSI3_<SOURCE>); two or more, within a source
  or across sources, make the mention AMBIGUOUS (via RSI3_<SOURCE>[+<SOURCE>]). A previous symbol that is another
  gene's current symbol keys both genes in the hgnc index, so it is AMBIGUOUS by construction; so is every name of a
  gene with two UniProt accessions.
Routes (the kind chooses the pool, never the id, as in v2-v4):
- PROTEIN, PROTEIN_FAMILY_OR_COMPLEX -> hgnc (uniprot:, through HGNC's own UniProt column; human, as the existing
  UNIPROT_GENE route is organism 9606) and famplex (fam:FPLX:);
- CELL_POPULATION -> cl (CL:); SMALL_MOLECULE -> chebi (chebi:);
- REGION -> uberon (UBERON:), only terms under brain: an is_a / part_of descendant of UBERON:0000955 in
  uberon-basic.obo, the offline form of OLS4_UBERON's hierarchicalAncestors rule; other ids are dropped first;
- DRUG -> chebi_chembl (chembl:; empty, Brief correction C6). The store's drug identity is ChEMBL (orchestrator
  ruling on C6): a DRUG name that names only chebi: ids stays UNRESOLVED with class DRUG_VIA_CHEBI_ONLY (quarantined
  and counted), never resolved to chebi:, so drug nodes are not split across two id spaces.
Rule R-SHORT-ALIAS (HANDOFF-2026-10-13c T3b, resolution v5.1): when the hit's key is SHORT_ALIAS_MAX (3) characters
or fewer and one of its hgnc ids is named by that key only through HGNC's alias_symbol / prev_symbol columns, the
outcome stays UNRESOLVED with class SHORT_ALIAS (quarantined and counted), whatever the other ids; `without_rule`
records what v5 would have decided. HGNC approved symbols and names, FamPlex, CL, UBERON and ChEBI are unchanged.
Species: a statement's species stays the paper's MeSH tag (r3_store context); this step adds no species rule.
`v5_hits`: (ctx, name, kind) -> {sources, key, state, id, cands, cls} for every outcome the step changed.
Labels for ids store v3 lacks: CL / UBERON term names, a FamPlex id's kind_label, a UniProt accession as itself, and
a chebi: / chembl: id's matched key.
"""
import collections
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_sources as rs3  # noqa: E402  (installs rsi3_guard with no host)
import r3_resolve as rr  # noqa: E402
import rsi1_resolve as r4  # noqa: E402
import rsi1_store  # noqa: E402
import rsi2_resolve as r2  # noqa: E402

rb = r4.rb
VERSION = "rsi3-resolution-v5.1"  # v5 + R-SHORT-ALIAS (T3b)
OPEN_CLASSES = r4.OPEN_CLASSES
BRAIN = "UBERON:0000955"
SOURCE_ORDER = rs3.SOURCE_ORDER
DRUG_CHEBI = "DRUG_VIA_CHEBI_ONLY"
SHORT_ALIAS = "SHORT_ALIAS"
SHORT_ALIAS_MAX = 3
WEAK_HGNC_COLUMNS = {"alias_symbol", "prev_symbol"}
ROUTES = {"PROTEIN": ("hgnc", "famplex"), "PROTEIN_FAMILY_OR_COMPLEX": ("hgnc", "famplex"),
          "CELL_POPULATION": ("cl",), "REGION": ("uberon",), "SMALL_MOLECULE": ("chebi",),
          "DRUG": ("chebi_chembl", "chebi")}
RSI1_LOAD_PART = rsi1_store.load_part  # bound at import: a store build patches rsi1_store.load_part to call ours
KIND_OF = {"hgnc": "PROTEIN", "cl": "CELL_POPULATION", "uberon": "REGION", "chebi": "SMALL_MOLECULE",
           "chebi_chembl": "DRUG"}


# ---------------------------------------------------------------- the sources
def obo_graph(path, prefix):
    """(labels, parents) of the non-obsolete <prefix>: terms: each term's name, and its is_a and part_of parents."""
    labels, parents, t = {}, {}, None

    def flush():
        if t and t.get("id", "").startswith(prefix + ":") and not t.get("obsolete"):
            labels[t["id"]] = t.get("name")
            parents[t["id"]] = t["up"]
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("["):
                flush()
                t = {"up": set()} if line.strip() == "[Term]" else None
            elif t is None:
                continue
            elif line.startswith("id: "):
                t["id"] = line[4:].strip()
            elif line.startswith("name: "):
                t["name"] = line[6:].strip()
            elif line.startswith("is_obsolete: true"):
                t["obsolete"] = True
            elif line.startswith("is_a: "):
                t["up"].add(line[6:].split()[0])
            elif line.startswith("relationship: part_of "):
                t["up"].add(line.split()[2])
    flush()
    return labels, parents


def descendants(parents, root):
    """Every term below root through the parent edges (root itself excluded, as an ancestors query excludes it)."""
    kids = collections.defaultdict(set)
    for c, ps in parents.items():
        for p in ps:
            kids[p].add(c)
    out, stack = set(), [root]
    while stack:
        for c in kids.get(stack.pop(), ()):
            if c not in out:
                out.add(c)
                stack.append(c)
    out.discard(root)
    return out


class Sources:
    """Per-source name indexes (key -> ids), CL / UBERON term labels, the UBERON terms under brain, and from the hgnc
    index: `hgnc_via` (key, id) -> HGNC columns and `hgnc_symbol` id -> approved symbols."""

    def __init__(self, ix, labels=None, brain=(), hgnc_via=None, hgnc_symbol=None):
        self.ix = {s: ix.get(s) or {} for s in SOURCE_ORDER}
        self.labels, self.brain = dict(labels or {}), set(brain)
        self.hgnc_via, self.hgnc_symbol = dict(hgnc_via or {}), dict(hgnc_symbol or {})

    @classmethod
    def from_files(cls, hgnc, gmap, ents, cl, uberon, chebi_names, chebi_xref):
        ch, chm, _equiv = rs3.chebi(chebi_names, chebi_xref)
        cl_lab, _ = obo_graph(cl, "CL")
        ub_lab, ub_up = obo_graph(uberon, "UBERON")
        hg = rs3.hgnc(hgnc)
        ix = {"hgnc": hg.ix, "famplex": rs3.famplex(gmap, ents).ix, "cl": rs3.obo(cl, "CL").ix,
              "uberon": rs3.obo(uberon, "UBERON").ix, "chebi": ch.ix, "chebi_chembl": chm.ix}
        return cls(ix, {**cl_lab, **ub_lab}, descendants(ub_up, BRAIN), hg.via, hg.symbol)

    def short_alias(self, k, ids):
        """R-SHORT-ALIAS: the hgnc ids a key of SHORT_ALIAS_MAX characters or fewer names only through alias / previous
        symbols."""
        if len(k) > SHORT_ALIAS_MAX:
            return set()
        return {e for e in ids if self.hgnc_via.get((k, e), set()) <= WEAK_HGNC_COLUMNS and self.hgnc_via.get((k, e))}

    @classmethod
    def load(cls):
        """The cached §1.2 files named in runs/RSI-3/sources.json."""
        with open(rs3.SOURCES_JSON, encoding="utf-8") as f:
            src = {r["key"]: r for r in json.load(f)["sources"]}
        return cls.from_files(*(rs3.cached(src, k) for k in ("hgnc", "famplex_grounding_map", "famplex_entities", "cl",
                                                             "uberon", "chebi_names", "chebi_xref")))

    def lookup(self, k, kind):
        """{source: ids} of a name key over the kind's route (empty sources left out)."""
        per = {}
        for s in ROUTES[kind]:
            ids = set(self.ix[s].get(k, ()))
            if s == "uberon":
                ids &= self.brain
            if ids:
                per[s] = ids
        return per


# ---------------------------------------------------------------- the resolver
class Resolver5(r2.Resolver4D):
    """Resolver4D with the bulk-name step after it (module docstring). Set `sources` before resolving."""
    sources = None

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.v5_hits = {}

    def resolve(self, name, kind, abbrevs=None, ctx=None):
        return self.after_v4(super().resolve(name, kind, abbrevs, ctx), name, kind, abbrevs, ctx)

    def after_v4(self, o, name, kind, abbrevs=None, ctx=None):
        if o.state != "UNRESOLVED" or o.cls not in OPEN_CLASSES or kind not in ROUTES:
            return o
        if self.sources is None:
            raise RuntimeError("Resolver5 has no Sources (load_part sets them)")
        k = ("RSI3", name, kind, ctx)
        if k not in self.memo:
            out, hit = self._v5(o, name, kind, abbrevs or {})
            if hit:
                self.v5_hits[(ctx, name, kind)] = hit
            self.memo[k] = out
        return self.memo[k]

    def forms(self, name, kind, abbrevs):
        written = str(name or "").strip()
        exp = rb.expand(rb.strip_trailing_abbr(written), abbrevs)
        fs = [written, exp]
        if kind == "SMALL_MOLECULE":
            fs.append(self.small_norm(rb.normalise(exp)))
        return list(dict.fromkeys(v for f in fs if f for v in r4.whole_forms(f)))

    def _v5(self, o, name, kind, abbrevs):
        for f in self.forms(name, kind, abbrevs):
            key = rr.key(f)
            per = self.sources.lookup(key, kind) if len(key) >= rr.MIN_LEN else {}
            if per:
                break
        else:
            return o, None
        if kind == "DRUG":
            if not per.get("chebi_chembl"):
                return rb.Out("UNRESOLVED", cls=DRUG_CHEBI), {"sources": ["chebi"], "key": key, "state": "UNRESOLVED",
                                                               "id": None, "cands": sorted(per["chebi"]),
                                                               "cls": DRUG_CHEBI}
            per = {"chebi_chembl": per["chebi_chembl"]}
        srcs = sorted(per, key=SOURCE_ORDER.index)
        out = rb.decided(set().union(*per.values()), "RSI3_" + "+".join(s.upper() for s in srcs))
        if self.sources.short_alias(key, per.get("hgnc", ())):
            return rb.Out("UNRESOLVED", cls=SHORT_ALIAS), {"sources": srcs, "key": key, "state": "UNRESOLVED", "id": None,
                                                           "cands": sorted(set().union(*per.values())), "cls": SHORT_ALIAS,
                                                           "without_rule": {"state": out.state, "id": out.id}}
        if out.state == "RESOLVED":
            self._label(out.id, next(s for s in srcs if out.id in per[s]), key)
        return out, {"sources": srcs, "key": key, "state": out.state, "id": out.id, "cands": list(out.cands), "cls": None}

    def _label(self, eid, src, key):
        if eid in self.fam.ents or eid in self.labels:
            return
        if src == "famplex":
            kind, label = self.fam.kind_label(eid)
        elif src == "hgnc":
            kind, label = "PROTEIN", eid.split(":", 1)[1]
        elif src in ("cl", "uberon"):
            kind, label = KIND_OF[src], self.sources.labels.get(eid) or eid
        else:
            kind, label = KIND_OF[src], key
        self.labels[eid] = {"kind": kind, "label": label}


def load_part(part, online, names_root, cap_dir, sources):
    """tools/rsi1_store.py load_part (the RSI1 net profile store/rsi1 was built with; RSI-2's profile does not replay
    RSI-1's cached cap markers) with Resolver5 in Resolver4's place and its `sources` set. RSI-1's lookup caps carry
    over: cap_dir/lookup-cap-<part>.json starts as a copy of work/rsi1's (a lookup capped there stays LOOKUP_CAP, as
    in store/rsi1), and work/rsi1's file is never written."""
    own = os.path.join(cap_dir, "lookup-cap-" + part + ".json")
    base = os.path.join(rsi1_store.WORK_RSI1, "lookup-cap-" + part + ".json")
    if not os.path.exists(own) and os.path.exists(base):
        os.makedirs(cap_dir, exist_ok=True)
        shutil.copyfile(base, own)
    with rsi1_store.patched(r4, Resolver4=Resolver5), rsi1_store.patched(rsi1_store, WORK_RSI1=cap_dir):
        ctx, res, check = RSI1_LOAD_PART(part, online, names_root)
    res.sources = sources
    return ctx, res, check
