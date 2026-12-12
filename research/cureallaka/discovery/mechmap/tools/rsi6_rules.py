"""RSI-6 rules (HANDOFF-2026-10-14 §5 fixes a-e, §6 P1-P6, §7 T1). No model call; no network: tools/rsi4_guard.py is
installed with no URL at import, and tools/rsi5_guard.py's closed list around every RSI-6 step (D-035 ruling 1).

    py -B discovery/mechmap/tools/rsi6_rules.py            # reproduce the audits' counts, write runs/RSI-6/pairs-t1.json
    py -B discovery/mechmap/tools/rsi6_rules.py --check    # rebuild the pair list and compare it byte for byte

Wrappers only. tools/r3_store.py, tools/p3d_places.py, tools/r3d_store.py and tools/resolve.py are imported or quoted,
never edited. Each fix runs only after the base step has refused the row for the fix's own reason, so a row the base
admits leaves the wrappers unchanged (the self-test's regression guard).
  (a) SITE_GRAMMAR (r3_store.py:114 parse_site; raised at :236/:244/:251): a site the base leaves unparsed is read
      again with two written forms rewritten: a position in brackets ('Ser(845)') and a residue name followed by its own
      three-letter code in brackets ('threonine (Thr) 34'). It parses only to one residue and one position, and only
      to a phospho-acceptor (S, T, Y), because the store writes the site as a phosphorylated form ('@<site>:p').
      Several sites or no position: stays SITE_UNPARSED.
  (b) OTHER_END_PLACE (r3_store.py:261, store step 5): a measured end with no place takes the place text that the
      same statement's other end names, resolved by the store's own place step. Never a place from the paper's other
      statements; never the other end's own entity when that end is a region or population (it names no place).
  (c) POPULATION_IN_REGION extended (p3d_places.py:119; PlaceRules.apply :160): a place mention that v2 left AMBIGUOUS
      and reads '<population> in/within (the) <region>', split at the last 'in'/'within'. A trailing bracket is dropped
      from each part, and a leading '(a|the) (sub)population(s) of' or 'subset(s) of' from the population; both
      are recorded where they are dropped ('qualifier_dropped', 'brackets_dropped'; S2b ruling c). The
      population must end in a cell word and resolve by v2's cell-population lookup to one CL id; the region must
      resolve by v2's place lookup to one UBERON id. As the registered rule does, it uses the population as the place
      and puts the region in context.region.
  (d) REPLAY_PLACE (r3d_store.py:131 Builder4._place, the same check as r3b_store.py:145 Builder2._place): the
      NEURON_AT_REGION conflict. Suppose an end's entity reads '<region> neuron(s)' or 'neurons in/of <region>', its
      own place text is the same region words (normalised as v2 normalises them), and that text resolves alone (v2
      RESOLVED, one id). Then that id is used. Any other conflict stays AMBIGUOUS_<role>_PLACE.
  (e) COMPLEX_GROUP_FAMILY (resolve.py:461 quarantine; the :455-457 test): a PROTEIN COMPLEX GROUP target maps to the
      fam:FPLX entity whose member set equals its component set. The sets must be identical and only one family may
      match. The mapping is family-level and never expanded to members, and a superset family is never used. Member
      sets come from the stored family entities (accessions, store/rsi4, store/v3, store/r1cov). A family whose
      stores disagree is not used.
New statements carry RSI6_CANDIDATE (a-d) or R1CG_CANDIDATE (e) (P3).

The pair list (P6) holds every row whose fix applies on the row-level sources, with each hop labelled: statement or
line, rule, entities, place, site or family, and rows. Entity and place ids come from the small-bundle audit's own
store/rsi4 name map (Store4: exact text, one id). A row whose other hops fail that map is listed with
expected=false and its proxy_fails, because T2's build resolves those ends itself. T2 checks that every admission is
in this list. No verdicts here; T2 adds them. The tool exits 2 when a hop that has a value has an empty label.
"""
import collections
import contextlib
import functools
import hashlib
import importlib.util
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_guard as G4  # noqa: E402
import rsi5_guard as G  # noqa: E402  (its closed() only; its rule is applied by rsi5_scope(), below)

# D-035 ruling 1 (interim, pending the maintainer, sheet item A3): the process runs under rsi4_guard, as rsi4_store --check
# does (rsi1_guard's closed list, no network). rsi5_guard's list, P4 included, is added only around RSI-6's own steps
# (rsi5_scope: every entry point, the mixin's methods and RulesExt.apply). chain_scope() lifts it for the unchanged
# registered R3 chain alone, whose load_pools and entity_rows read a P4 file; RSI-6's code never reads it.
G4.install(urls=())
_P4 = {"depth": 0, "hooked": False}


def _p4_hook(event, args):
    if _P4["depth"] and event in ("open", "os.listdir", "os.scandir") and args and isinstance(
            args[0], (str, bytes, os.PathLike)):
        why = G.closed(args[0])
        if why:
            raise PermissionError("RSI5_GUARD evaluation layer: " + why)


@contextlib.contextmanager
def rsi5_scope():
    if not _P4["hooked"]:
        sys.addaudithook(_p4_hook)
        _P4["hooked"] = True
    _P4["depth"] += 1
    try:
        yield
    finally:
        _P4["depth"] -= 1


@contextlib.contextmanager
def chain_scope():
    saved, _P4["depth"] = _P4["depth"], 0
    try:
        yield
    finally:
        _P4["depth"] = saved


def scoped(fn):
    @functools.wraps(fn)
    def inner(*a, **k):
        with rsi5_scope():
            return fn(*a, **k)
    inner.rsi5_scoped = True
    return inner


import r3_store as rs  # noqa: E402
import p3d_places as p3d  # noqa: E402

VERSION = "rsi6-rules/v1.4"  # v1.4 (S3d): R-SUBTYPE-DROP on fix b, c, d admissions (D-036); v1.3 (S3c): D-035 ruling 1, the guard scope only, no rule changed; v1.1 (S2b): ruling (c), the dropped qualifier and brackets recorded; v1.2 (S3):
#                              R-SUBTYPE-PAREN on the RSI-6 admissions (D-034 ruling 1)
PAIRS_VERSION = "rsi6-rules/v1.1"  # the T1 pair list as the orchestrator checked it blind (D-034); v1.2 changes no hop
SUBTYPE_PAREN_VERSION = "rsi6-rules/v1.2"  # R-SUBTYPE-PAREN unchanged since; targets.json STORE_SUBTYPE_PAREN cites it
_SUBTYPE_PAREN = re.compile(r"[A-Za-z0-9]\([A-Z0-9]\)")  # 'GABA(B)', 'D(2)': no space, one capital or digit
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "RSI-6", "pairs-t1.json")
PAIRS_T2 = os.path.join(MM, "runs", "RSI-5", "pairs-t2.json")
AUDITS = "<work>/audits/"
PINS = {"complex-group": "4ed92806de3e480add0cb85cb02bc690303f1c037f35b414aebaa91d03556b8e",
        "small-bundle": "46c3cf45f379e32b36efc6ba8af3112c100bd78c3e22c1e77713c4583ac55383"}  # as tools/rsi6_yields.py
BRIEF_COUNTS = {"SITE_UNPARSED": 6, "PLACE_AMBIGUOUS": 2, "PLACE_RESOLVES_ON_REPLAY": 1, "VARIABLE_WITHOUT_PLACE": 8,
                "R1_COMPLEX_GROUP_TARGETS": 8}
TARGET_OF = {"a": "SITE_UNPARSED", "b": "VARIABLE_WITHOUT_PLACE", "c": "PLACE_AMBIGUOUS",
             "d": "PLACE_RESOLVES_ON_REPLAY", "e": "R1_COMPLEX_GROUP_TARGETS"}
FIX_NAMES = {"a": "SITE_GRAMMAR: one phospho-acceptor residue and one position, bracketed forms read",
             "b": "OTHER_END_PLACE: the place the same statement's other end names",
             "c": "POPULATION_IN_REGION extended: '<population> in the <region>', one CL and one UBERON id",
             "d": "REPLAY_PLACE: the end's own place text, the same words as its NEURON_AT_REGION region, resolves alone",
             "e": "COMPLEX_GROUP_FAMILY: the FamPlex family with the identical member set, family-level only"}
WRAP_POINTS = {"a": "tools/r3_store.py:114 parse_site (SITE_UNPARSED raised at :236, :244, :251 in Builder._end)",
               "b": "tools/r3_store.py:261 Builder._end (VARIABLE_WITHOUT_PLACE)",
               "c": "tools/p3d_places.py:119 PlaceRules.population_in_region, entry PlaceRules.apply :160",
               "d": "tools/r3d_store.py:131 Builder4._place (same check tools/r3b_store.py:145 Builder2._place)",
               "e": "tools/resolve.py:455-457 FPLX_MEMBER_SET test; quarantine :461 NON_PROTEIN_TARGET"}
LABEL_R3, LABEL_R1 = "RSI6_CANDIDATE", "R1CG_CANDIDATE"
ROLES = ("SUBJECT", "OBJECT")
STORES = ("rsi4", "v3", "r1cov")
PROTECTED = tuple(os.path.join(MM, "store", s) for s in STORES)
WRITABLE = tuple(os.path.join(MM, *p) for p in (("store", "rsi6"), ("store", "r1cg"), ("runs", "RSI-6"),
                                                 ("work", "rsi6")))
RESIDUE = {"S": "Ser", "T": "Thr", "Y": "Tyr"}


def nonnull(v):
    return v is not None and str(v).strip() != ""


# ---------------------------------------------------------------- (a) the site grammar
_NAME_CODE = re.compile(r"(?<![A-Za-z])([A-Za-z]{4,})\s*\(\s*([A-Za-z]{3})\s*\)")
_POS_BRACKET = re.compile(r"(?<![A-Za-z])([A-Za-z]{3,})\s*\(\s*(\d+)\s*\)")


def _rewrite(t):
    def name_code(m):
        a, b = rs.RESNAME.get(m.group(1).lower()), rs.RES3.get(m.group(2).lower())
        return m.group(1) if a and a == b else m.group(0)

    def pos(m):
        w = m.group(1).lower()
        return f"{m.group(1)} {m.group(2)}" if (rs.RES3.get(w) or rs.RESNAME.get(w)) else m.group(0)
    return _POS_BRACKET.sub(pos, _NAME_CODE.sub(name_code, t))


def parse_site_ext(text):
    """The base parse_site's result when it gives one; else the bracketed forms read, one S/T/Y site only."""
    base = rs.parse_site(text)
    if base:
        return base
    t = str(text or "").strip()
    if not t:
        return None
    s = rs.parse_site(_rewrite(t))
    return s if s and s[0] in RESIDUE else None


# ---------------------------------------------------------------- (b) the other end's place
def other_end_place(s, role):
    """The place text the same statement's other end names, or None. Nothing from any other statement."""
    if not isinstance(s, dict):
        return None
    t = (s.get("object" if role == "SUBJECT" else "subject") or {}).get("place")
    return str(t).strip() if nonnull(t) else None


# ---------------------------------------------------------------- (c) POPULATION_IN_REGION extended
_POP_IN = re.compile(r"^(?P<p>.+) (?:in|within) (?:the )?(?P<r>.+)$")
_QUANT = re.compile(r"^(?:(?:an?|the) )?(?:(?:sub)?populations?|subsets?) of (?:the )?")
_PAREN_TAIL = re.compile(r"\s*\([^()]*\)\s*$")


def split_population_region(n):
    """(population, region, dropped) from a normalised mention, or None. dropped holds the text taken off: the
    leading qualifier ('qualifier_dropped', S2b ruling c) and the trailing brackets ('brackets_dropped')."""
    m = _POP_IN.match(n or "")
    if not m:
        return None
    p0 = _PAREN_TAIL.sub("", m.group("p")).strip()
    q = _QUANT.match(p0)
    pop = p0[q.end():].strip() if q else p0
    reg = _PAREN_TAIL.sub("", m.group("r")).strip()
    if not pop or not reg or not p3d.CELL_WORD.search(pop):
        return None
    dropped = {}
    if q:
        dropped["qualifier_dropped"] = q.group(0).strip()
    br = [b.group(0).strip() for b in (_PAREN_TAIL.search(m.group(x)) for x in ("p", "r")) if b]
    if br:
        dropped["brackets_dropped"] = br
    return pop, reg, dropped


def population_in_region_ext(rules, text, abbrevs=None, ctx=None):
    """A p3d.Place for a mention v2 left AMBIGUOUS, or None (rules: the base p3d.PlaceRules)."""
    if rules.res2.place(str(text), abbrevs, ctx=ctx).state != "AMBIGUOUS":
        return None
    sp = split_population_region(p3d.norm(text, abbrevs))
    if sp is None:
        return None
    pop, reg, _ = sp
    rid = rules._place_id(reg, abbrevs, ctx, "UBERON:")
    o = rules._population(pop, abbrevs, ctx) if rid else None
    if o is None:
        return None
    return p3d.Place("RESOLVED", "POPULATION_IN_REGION", o.id, region=rid)


class RulesExt:
    """The base PlaceRules, then (c) for a mention the base leaves as v2 left it (apply() returned None)."""

    def __init__(self, base):
        self.base = base
        self.ext_hits = collections.Counter()
        self._memo, self._used = {}, set()

    def __getattr__(self, k):
        return getattr(self.base, k)

    @scoped
    def apply(self, text, abbrevs=None, ctx=None):
        out = self.base.apply(text, abbrevs, ctx)
        if out is not None:
            return out
        k = (str(text), ctx)
        if k not in self._memo:
            self._memo[k] = population_in_region_ext(self.base, text, abbrevs, ctx)
            if self._memo[k] is not None:
                self.ext_hits["POPULATION_IN_REGION_EXT"] += 1
                self._used.add(k)
        return self._memo[k]

    def used(self, k):
        return k in self._used


# ---------------------------------------------------------------- (d) the replay path
_NEURON_WORDS = (re.compile(r"^(?P<r>.+?)[ \-]neurou?ne?s?$"), re.compile(r"^neurou?ne?s? (?:in|of) (?:the )?(?P<r>.+)$"))


def region_words(name, abbrevs=None):
    n = p3d.norm(name, abbrevs)
    for rx in _NEURON_WORDS:
        m = rx.match(n)
        if m:
            return m.group("r").strip()
    return None


def replay_place(entity_name, place_text, state, pid, abbrevs=None):
    """The place text's own id when it resolves alone and is the entity's region words; else None."""
    r = region_words(entity_name, abbrevs)
    if state != "RESOLVED" or not pid or r is None:
        return None
    return pid if r == p3d.norm(place_text, abbrevs) else None


# ---------------------------------------------------------------- (e) the complex-group family
def acc(member):
    return member.split(":", 1)[1].split("@")[0] if member.startswith("uniprot:") else member


def fplx_member_sets(ents):
    """{fam:FPLX id: member accession set, or None when the stores disagree} from {store: {id: entity}}."""
    sets = collections.defaultdict(set)
    for s in sorted(ents):
        for eid, e in ents[s].items():
            if eid.startswith("fam:FPLX:") and e.get("members"):
                sets[eid].add(tuple(sorted({acc(m) for m in e["members"]})))
    return {fid: (set(next(iter(v))) if len(v) == 1 else None) for fid, v in sets.items()}


def family_for(components, fams):
    """The one family whose member set equals the components; a superset or a tie gives None."""
    comps = set(components or ())
    hit = sorted(fid for fid, mem in fams.items() if mem is not None and comps and mem == comps)
    return hit[0] if len(hit) == 1 else None


# ---------------------------------------------------------------- R-SUBTYPE-PAREN (D-034 ruling 1)
def end_entity(i):
    """The entity of a stored end id: 'var:<entity>|<place>|<measure>' and '<protein>@<site>:p' read as the entity."""
    i = str(i or "")
    if i.startswith("var:"):
        i = i[4:].split("|")[0]
    return i.split("@")[0]


def _field(x, k):
    return x.get(k) if isinstance(x, dict) else x


def subtype_paren(name, eid):
    """True when a mention written '<name>(<one capital or digit>)', with no space, resolved to a small molecule:
    'GABA(B)' -> chebi:16865 (GABA) is the GABA-B receptor misread. 'D(2)' -> DRD2 is a protein, unaffected."""
    return bool(_SUBTYPE_PAREN.search(str(name or ""))) and end_entity(eid).startswith("chebi:")


def store_subtype_paren():
    """The store/rsi4 statements R-SUBTYPE-PAREN would affect: counted for targets.json STORE_SUBTYPE_PAREN, never
    changed (D-034 ruling 1). End names come from the rsi4 build's mentions (work/rsi4/build/<part>/work/mentions.jsonl,
    which rsi4_store --check compares)."""
    names = {}
    for part in ("r3e", "r3f"):
        with open(os.path.join(MM, "work", "rsi4", "build", part, "work", "mentions.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    m = json.loads(line)
                    names.setdefault(m["stmt_id"], m.get("names") or {})
    rows, unnamed = [], 0
    with open(os.path.join(MM, "store", "rsi4", "statements-b.jsonl"), encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            nm = names.get(r["stmt_id"])
            unnamed += nm is None
            hit = [role for role in ROLES if subtype_paren((nm or {}).get(role), (r.get(role.lower()) or {}).get("id"))]
            if hit:
                rows.append({"stmt_id": r["stmt_id"], "pmid": (r.get("evidence") or {}).get("pmid"),
                             "ends": [{"role": x, "as_written": nm[x], "id": r[x.lower()]["id"]} for x in hit]})
    return rows, unnamed


# ---------------------------------------------------------------- R-SUBTYPE-DROP (D-036)
SLICE = os.path.join(MM, "registry", "r3-slice-v1.json")
NON_CONTENT = frozenset(("neuron", "neurons", "cell", "cells", "population", "populations", "subpopulation", "of",
                         "the", "a", "in"))
DROP_FIXES = frozenset("bcd")
_TOKEN = re.compile(r"[a-z0-9]+")  # punctuation never counts
_SLICE_NAMES = {}


def tokens(text):
    return _TOKEN.findall(str(text or "").lower())


def slice_names():
    """{region or cell id: its label and the names r3-slice-v1.json resolves to it}. The names are the label's
    registered forms ('GPe', 'MSN'); a token test over the bare label would refuse every abbreviation."""
    if not _SLICE_NAMES:
        with open(SLICE, encoding="utf-8") as f:
            res = json.load(f)["resolution"]
        for k in ("regions", "cell_populations"):
            for r in res[k]:
                _SLICE_NAMES[r["id"]] = [r["label"]] + list(r.get("names") or [])
    return _SLICE_NAMES


def content_words(mention, ids, region=None, qualifier=None, names=None):
    """The mention's tokens that are content words missing from the resolved ids' labels: not NON_CONTENT, not a
    word of the resolved region's label, not a word of the recorded qualifier_dropped. One plural 's' is folded
    ('MSNs' -> 'msn'). A token test; no subtype name is listed anywhere."""
    names = slice_names() if names is None else names
    words = set(NON_CONTENT) | set(tokens(qualifier))
    for i in [x for x in list(ids) + [region] if x]:
        for n in names.get(i, ()):
            words.update(tokens(n))
    return [t for t in tokens(mention) if t not in words and not (t.endswith("s") and t[:-1] in words)]


def subtype_drops(s, r, fixes, names=None):
    """R-SUBTYPE-DROP over one record a fix b, c or d admitted: every cell mention (an end that resolved to CL:) and
    every place mention of the statement as written, with the content words its resolved id's label lacks. A place
    resolves to the var id's place part, else to the record's cell population and region."""
    ctx = r.get("context") or {}
    region, cells = ctx.get("region"), ctx.get("cell_population")
    qual = " ".join(f.get("qualifier_dropped") or "" for f in fixes)
    out = []
    for role in ROLES:
        e = s.get(role.lower())
        e = e if isinstance(e, dict) else {"name": e}
        i = str(_field(r.get(role.lower()), "id") or "")
        if not i:
            continue  # no end id: not a store record (the self-test's Toy), nothing resolved to compare
        parts = i[4:].split("|") if i.startswith("var:") else []
        checks = [("cell", e.get("name"), [end_entity(i)])] if end_entity(i).startswith("CL:") else []
        if nonnull(e.get("place")):
            checks.append(("place", e.get("place"), parts[1:2] if len(parts) > 2 else [x for x in (cells, region) if x]))
        for kind, text, ids in checks:
            w = content_words(text, ids, region, qual, names)
            if w:
                out.append({"role": role, "mention": kind, "as_written": str(text), "ids": ids, "region": region,
                            "content_words": w})
    return out


# ---------------------------------------------------------------- the store wrapper (T2 builds with it)
class RSI6Mixin:
    """(a), (b), (d) and the (c) record over an r3_store.Builder subclass: wrap(cls). A fix is tried only after the
    base raised its reason; a failed fix re-raises the base's own reason with the base's counters. A statement a fix
    admitted is quarantined SUBTYPE_PAREN when an end is a subtype_paren mention (v1.2), and one a fix b, c or d
    admitted SUBTYPE_DROPPED when subtype_drops finds a content word (v1.4); statements no fix touched are never
    re-judged, so the base's admissions stay as built."""

    def rsi6_begin(self, s):
        self._rsi6_stmt, self._rsi6_fixes = s, []

    @scoped
    def record(self, s, *args, **kw):
        depth = getattr(self, "_rsi6_depth", 0)
        if depth == 0:
            self.rsi6_begin(s)
        self._rsi6_depth = depth + 1
        try:
            out = super().record(s, *args, **kw)
        finally:
            self._rsi6_depth = depth
        if depth == 0 and self._rsi6_fixes:
            for r in (out if isinstance(out, list) else [out]):
                if isinstance(r, dict) and isinstance(s, dict) and any(
                        subtype_paren(_field(s.get(k), "name"), _field(r.get(k), "id")) for k in ("subject", "object")):
                    raise rs.Q("SUBTYPE_PAREN")
            if any(f.get("fix") in DROP_FIXES for f in self._rsi6_fixes) and isinstance(s, dict):
                for r in (out if isinstance(out, list) else [out]):
                    drops = subtype_drops(s, r, self._rsi6_fixes) if isinstance(r, dict) else []
                    if drops:
                        q = rs.Q("SUBTYPE_DROPPED")
                        q.rsi6_dropped = drops
                        raise q
            for r in (out if isinstance(out, list) else [out]):
                if isinstance(r, dict):
                    r["rsi6"] = {"label": LABEL_R3, "version": VERSION, "fixes": list(self._rsi6_fixes)}
        return out

    def _rsi6_snap(self):
        return {k: collections.Counter(getattr(self, k)) for k in ("mentions", "detail")
                if isinstance(getattr(self, k, None), collections.Counter)}

    def _rsi6_restore(self, snap):
        for k, c in snap.items():
            cur = getattr(self, k)
            cur.clear()
            cur.update(c)

    @scoped
    def _end(self, e, role, relation):
        snap = self._rsi6_snap()
        try:
            return super()._end(e, role, relation)
        except rs.Q as q:
            if q.reason == "SITE_UNPARSED":
                site = parse_site_ext(e.get("site"))
                fix, e2, info = "a", (dict(e, site=site) if site else None), {"site_text": e.get("site"), "site": site}
            elif q.reason == "VARIABLE_WITHOUT_PLACE":
                t = other_end_place(getattr(self, "_rsi6_stmt", None), role)
                fix, e2, info = "b", (dict(e, place=t) if t else None), {"place_text": t, "from": "OTHER_END"}
            else:
                raise
            if e2 is None:
                raise
            after = self._rsi6_snap()
            self._rsi6_restore(snap)
            try:
                out = super()._end(e2, role, relation)
            except Exception:
                self._rsi6_restore(after)
                raise q
            if fix == "b":
                info["place"] = out[2]
            self._rsi6_fixes.append(dict({"fix": fix, "rule": FIX_NAMES[fix], "role": role}, **info))
            return out

    @scoped
    def _place(self, e, role):
        implied = (getattr(self, "implied", None) or {}).get(role)
        try:
            pid = super()._place(e, role)
        except rs.Q as q:
            if q.reason != f"AMBIGUOUS_{role}_PLACE" or not implied or implied[1] != "NEURON_AT_REGION":
                raise
            p = str(e.get("place"))
            o = self.res2.place(p, self.abbrevs, ctx=self.pmid)
            pid = replay_place(self.names.get(role) or e.get("name"), p, o.state, o.id, self.abbrevs)
            if pid is None or pid == implied[0]:
                raise
            self.names[role + "_PLACE"] = p
            if isinstance(getattr(self, "place_ids", None), dict):
                self.place_ids[role] = pid
            self._rsi6_fixes.append({"fix": "d", "rule": FIX_NAMES["d"], "role": role, "place_text": p,
                                     "place": pid, "implied_place": implied[0]})
            return pid
        rules = getattr(self, "rules", None)
        if isinstance(rules, RulesExt) and nonnull(e.get("place")) and rules.used((str(e["place"]),
                                                                                   getattr(self, "pmid", None))):
            sp = split_population_region(p3d.norm(e["place"], getattr(self, "abbrevs", None)))
            self._rsi6_fixes.append(dict({"fix": "c", "rule": FIX_NAMES["c"], "role": role,
                                          "place_text": str(e["place"]), "place": pid,
                                          "region": (getattr(self, "pop_region", None) or {}).get(role)},
                                         **(sp[2] if sp else {})))
        return pid


def wrap(cls):
    return type("RSI6" + cls.__name__, (RSI6Mixin, cls), {})


# ---------------------------------------------------------------- regression guard
def _under(p, root):
    p, root = os.path.normcase(os.path.abspath(p)), os.path.normcase(os.path.abspath(root))
    return p == root or p.startswith(root + os.sep)


def guard_out(path):
    """path, when it is under store/rsi6, store/r1cg, runs/RSI-6 or work/rsi6; never under a protected store."""
    if any(_under(path, q) for q in PROTECTED):
        raise PermissionError("RSI6 regression guard: protected store " + os.path.relpath(path, MM))
    if not any(_under(path, w) for w in WRITABLE):
        raise PermissionError("RSI6 regression guard: not an RSI-6 output " + os.path.relpath(path, MM))
    return path


def protected_digest():
    h = hashlib.sha256()
    for root in PROTECTED:
        for dp, dn, fn in os.walk(root):
            dn.sort()
            for f in sorted(fn):
                p = os.path.join(dp, f)
                h.update(os.path.relpath(p, MM).replace(os.sep, "/").encode())
                with open(p, "rb") as fh:
                    h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


# ---------------------------------------------------------------- the pair list
def sha_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pinned_audit(name):
    p = AUDITS + name + "/audit.json"
    got = sha_file(p)
    if got != PINS[name]:
        sys.exit(f"rsi6_rules: {p} sha256 {got} is not the pinned {PINS[name]}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def small_bundle_module():
    p = AUDITS + "small-bundle/audit.py"
    spec = importlib.util.spec_from_file_location("small_bundle_audit", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, sha_file(p)


def entities():
    lab, ents = {}, {}
    for s in STORES:
        ents[s] = {}
        with open(os.path.join(MM, "store", s, "entities.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    ents[s][e["id"]] = e
                    if not lab.get(e["id"]):
                        lab[e["id"]] = e.get("label") or ""
    return lab, ents


def hop(name, value, label, as_written=None, **dropped):
    h = {"hop": name, "value": value, "label": label or ""}
    if as_written is not None:
        h["as_written"] = as_written
    h.update(dropped)
    return h


def end_text(e):
    s = e.get("name") or "?"
    for k, fmt in (("site", " [{}]"), ("measure", " {}"), ("place", " @ {}")):
        if nonnull(e.get(k)):
            s += fmt.format(e[k])
    return s


def stmt_label(st):
    return f"{end_text(st['subject'])} {st.get('relation')} {end_text(st['object'])}"


def entry(key, fix, hops, fails, note=None):
    hard = [f for lay, f in fails if lay in ("RESOLVE", "FIX")]
    e = {"row": key, "fix": fix, "target": TARGET_OF[fix], "expected": not hard, "proxy_fails": hard,
         "later_check_fails": [f for lay, f in fails if lay == "LATER"], "hops": hops}
    if note:
        e["note"] = note
    return e


def small_bundle(lab):
    A, apy_sha = small_bundle_module()
    aj = pinned_audit("small-bundle")
    src, checks = A.load_untracked()
    with contextlib.redirect_stdout(io.StringIO()):
        out = {"steps": {}, "manifest_check": checks}
        A.analyse(src, out)
    S = A.Store4(src)
    L = lambda i: (lab.get(i) or lab.get(str(i).split("@")[0]) or "") if i else ""  # noqa: E731
    Q = {}
    for part in ("r3e", "r3f"):
        for r in src[f"work/rsi1/build/{part}/work/quarantine.jsonl"]:
            Q[A.key_q(r)] = r
    diag = []
    for part in ("r3e", "r3f"):
        for m in src[f"work/rsi1/diag/{part}-mentions.jsonl"]:
            m = dict(m)
            m["cause"] = A.cause_of(m)
            diag.append(m)
    listed, refused, refused_n = [], [], collections.Counter()
    aud = collections.defaultdict(set)    # rows the audit's own rule counts (recomputed row by row)

    def ends(st, fixed=None):
        hs = []
        for role in ROLES:
            e = st[role.lower()]
            eid = S.res_ent(e.get("name"))
            hs.append(hop(role.lower(), eid, L(eid), e.get("name")))
            if fixed and fixed[0] == role:
                continue
            if nonnull(e.get("place")):
                same = bool(fixed and e["place"] == fixed[1] and fixed[2])
                pid = fixed[2] if same else S.res_place(e["place"])
                hs.append(hop(role.lower() + "_place", pid, L(pid), e["place"], **(fixed[3] if same else {})))
        return hs

    def counted(fails):
        return not any(lay in ("RESOLVE", "FIX") for lay, _ in fails)

    # (a)
    for r in sorted((r for r in Q.values() if r["reason"] == "SITE_UNPARSED"), key=A.key_q):
        st, key = r["statement"], A.key_s(A.key_q(r))
        full = A.check_row(st, S, {}, site_is_fix=True)
        if counted(full):
            aud["a"].add(key)
        sites = [(role, st[role.lower()]["site"]) for role in ROLES if nonnull(st[role.lower()].get("site"))]
        parsed = [(role, t, parse_site_ext(t)) for role, t in sites]
        if not parsed or not all(p for _, _, p in parsed):
            refused.append({"row": key, "fix": "a", "as_written": " | ".join(t for _, t in sites),
                            "reason": "NOT_ONE_PHOSPHO_ACCEPTOR_AND_ONE_POSITION"})
            continue
        fails = [x for x in full if not (x[1].startswith("SITE_") and x[1] != "SITE_ON_NON_PROTEIN")]
        hs = [hop("statement", key, stmt_label(st)), hop("rule", "a", FIX_NAMES["a"])] + ends(st)
        for role, t, p in parsed:
            hs.append(hop(role.lower() + "_site", p, f"{RESIDUE[p[0]]}{p[1:]}, phosphorylated form (:p)", t))
        hs.append(hop("rows", 1, "one statement, " + LABEL_R3))
        listed.append(entry(key, "a", hs, fails))

    # (b)
    def placeless(st):
        for role in ROLES:
            e = st[role.lower()]
            if nonnull(e.get("measure")) and not nonnull(e.get("place")):
                eid = S.res_ent(e.get("name"))
                if (eid or "").startswith(("CL:", "UBERON:")) or (eid is None and e.get("kind") in (
                        "CELL_POPULATION", "REGION")):
                    continue
                return role
        return None

    for r in sorted((r for r in Q.values() if r["reason"] == "VARIABLE_WITHOUT_PLACE"), key=A.key_q):
        st, key = r["statement"], A.key_s(A.key_q(r))
        f = placeless(st)
        t = other_end_place(st, f) if f else None
        if t is None:
            refused_n["b:" + ("PLACELESS_END_NOT_FOUND" if f is None else "OTHER_END_NAMES_NO_PLACE")] += 1
            continue
        pl = S.res_place(t)
        fails = A.check_row(st, S, {"place_role": f, "place": pl, "place_fail": "OTHER_END_PLACE_NOT_RESOLVED_IN_RSI4"})
        if pl is None:
            fails = [("RESOLVE", "OTHER_END_PLACE_NOT_RESOLVED_IN_RSI4")] + [x for x in fails if x[0] != "FIX"]
        if counted(fails):
            aud["b"].add(key)
        hs = [hop("statement", key, stmt_label(st)), hop("rule", "b", FIX_NAMES["b"])] + ends(st, (f, t, pl, {}))
        hs.append(hop(f.lower() + "_place", pl, L(pl), t))
        hs.append(hop("rows", 1, "one statement, " + LABEL_R3))
        listed.append(entry(key, "b", hs, fails, f"{f} end takes the place its own statement's other end names"))

    # (c), (d)
    for cause, fix in (("PLACE_AMBIGUOUS", "c"), ("PLACE_RESOLVES_ON_REPLAY", "d")):
        ms = sorted((m for m in diag if m["cause"] == cause),
                    key=lambda m: (m["orig_run"], str(m["pmid"]), m["index"], m["suffix"] or ""))
        for m in ms:
            k = (m["orig_run"], str(m["pmid"]), m["index"], m["suffix"])
            key, r, cands = A.key_s(k), Q.get(k), m.get("cands") or []
            if r is None:
                refused.append({"row": key, "fix": fix, "as_written": m["name"], "reason": "NO_QUARANTINE_ROW"})
                continue
            st, role = r["statement"], m["role"]
            if fix == "c":
                okc = any(c.startswith("CL:") for c in cands) and any(c.startswith("UBERON:") for c in cands) and all(
                    c in S.place_ids or c in S.ent_ids for c in cands)
                af = A.check_row(st, S, {"place_role": role, "place": ("P" if okc else None), "place_fail": "X"})
                if counted(af):
                    aud["c"].add(key)
                sp = split_population_region(p3d.norm(m["name"], None))
                cl = [c for c in cands if c.startswith("CL:")]
                ub = [c for c in cands if c.startswith("UBERON:")]
                place = cl[0] if sp and len(cl) == 1 and len(ub) == 1 else None
                region = ub[0] if place else None
                pf = "REPLAY_CANDIDATES_NOT_ONE_CL_AND_ONE_UBERON"
                if place and not all(c in S.place_ids or c in S.ent_ids for c in cands):
                    place, region, pf = None, None, "CANDIDATES_NOT_KNOWN_TO_RSI4"
                if sp is None:
                    refused.append({"row": key, "fix": "c", "as_written": m["name"],
                                    "reason": "TEXT_NOT_POPULATION_IN_REGION"})
                    continue
            else:
                okc = m["state"] == "RESOLVED" and len(cands) == 1 and cands[0] in S.place_ids
                af = A.check_row(st, S, {"place_role": role, "place": (cands[0] if okc else None), "place_fail": "X"})
                if counted(af):
                    aud["d"].add(key)
                ename = st[role.lower()].get("name")
                place = replay_place(ename, m["name"], m["state"], cands[0] if len(cands) == 1 else None)
                region, pf = None, "REPLAY_PLACE_NOT_AN_RSI4_PLACE"
                if region_words(ename) is None or region_words(ename) != p3d.norm(m["name"], None):
                    refused.append({"row": key, "fix": "d", "as_written": m["name"],
                                    "reason": "PLACE_TEXT_NOT_THE_ENTITY_REGION_WORDS"})
                    continue
                if place and place not in S.place_ids:
                    place = None
            fails =A.check_row(st, S, {"place_role": role, "place": place, "place_fail": pf})
            dropped = sp[2] if fix == "c" else {}   # S2b ruling c: on every hop that takes this place
            hs = [hop("statement", key, stmt_label(st)), hop("rule", fix, FIX_NAMES[fix]),
                  hop("mention", m["name"], f"{role} place as written; v2 {m['state']}, replay candidates "
                                            + ", ".join(f"{c} {L(c)}" for c in cands))] + ends(
                st, (role, m["name"], place, dropped))
            hs.append(hop(role.lower() + "_place", place, L(place), m["name"], **dropped))
            if fix == "c":
                hs.append(hop(role.lower() + "_region", region, L(region)))
            else:
                hs.append(hop("implied_place", None, "", "NEURON_AT_REGION's own reading; T2's build records it"))
            hs.append(hop("rows", 1, "one statement, " + LABEL_R3))
            listed.append(entry(key, fix, hs, fails, ("ids from the RSI-1 diagnosis replay (work/rsi1/diag); "
                                                      "T2's build resolves them itself")))
    rerun = {t: out["targets"][t]["rows_est"] for t in TARGET_OF.values() if t in out["targets"]}
    rep = {}
    for fix in "abcd":
        t = TARGET_OF[fix]
        mine = {x["row"] for x in listed if x["fix"] == fix and x["expected"]}
        rep[t] = {"brief": BRIEF_COUNTS[t], "audit_json": aj["targets"][t]["rows_est"], "audit_code_rerun": rerun[t],
                  "audit_rule_row_by_row": len(aud[fix]), "rsi6_rules_expected": len(mine),
                  "rows_audit_only": sorted(aud[fix] - mine), "rows_rsi6_only": sorted(mine - aud[fix])}
    inputs = {"small-bundle/audit.json": PINS["small-bundle"], "small-bundle/audit.py": apy_sha,
              "small-bundle/manifest_check": all(checks.values())}
    return listed, refused, dict(refused_n), rep, inputs


def complex_group(lab, ents):
    cj = pinned_audit("complex-group")
    with open(PAIRS_T2, encoding="utf-8") as f:
        doc = json.load(f)
    fams = fplx_member_sets(ents)
    listed, refused, mine = [], [], set()
    for r in doc["pairs"]:
        t, d = r.get("target") or {}, r["drug"]
        if (r.get("quarantine") or {}).get("reason") != "NON_PROTEIN_TARGET" or t.get("target_type") != (
                "PROTEIN COMPLEX GROUP"):
            continue
        did, comps = "chembl:" + d["chembl_id"], set(t.get("component_accessions") or [])
        key = f"{did}|{t['chembl_id']}"
        drug_ok = any(ents[s].get(did, {}).get("kind") == "DRUG" for s in STORES)
        fam = family_for(comps, fams)
        if not (drug_ok and fam):
            refused.append({"row": key, "fix": "e", "as_written": f"{d.get('pref_name')} / {t.get('pref_name')}",
                            "reason": "NO_DRUG_ENTITY" if not drug_ok else "NO_FAMILY_WITH_IDENTICAL_MEMBER_SET",
                            "superset_families_not_used": sorted(fid for fid, mem in fams.items()
                                                                 if mem and comps and comps < mem)})
            continue
        mine.add((d["chembl_id"], t["chembl_id"]))
        hs = [hop("line", ln.get("stmt_id"), f"{d.get('pref_name')} {ln.get('relation')} {t.get('pref_name')} "
                                             f"({ln.get('source')}, pmid {ln.get('pmid')}, {ln.get('tier')})",
                  ln.get("ref")) for ln in r.get("lines", [])]
        hs += [hop("rule", "e", FIX_NAMES["e"]), hop("drug", did, lab.get(did, "")),
               hop("target", t["chembl_id"], f"{t.get('pref_name')} (PROTEIN COMPLEX GROUP, {len(comps)} components)"),
               hop("family", fam, lab.get(fam) and f"{lab[fam]} (FamPlex; {len(fams[fam])} members = "
                                                   f"{len(comps)} components, identical)"),
               hop("rows", 1, "one family-level row, " + LABEL_R1 + "; never expanded to members")]
        listed.append(entry(key, "e", hs, []))
    hits = {(x["drug"], x["target"]) for x in cj["q1_pairs"] if x["hit"]}
    rep = {"R1_COMPLEX_GROUP_TARGETS": {
        "brief": BRIEF_COUNTS["R1_COMPLEX_GROUP_TARGETS"], "audit_json": cj["yield"]["hits"],
        "rsi6_rules_expected": len(mine), "same_pairs_as_audit": mine == hits,
        "rows_audit_only": sorted("|".join(x) for x in hits - mine),
        "rows_rsi6_only": sorted("|".join(x) for x in mine - hits)}}
    return listed, refused, rep, {"complex-group/audit.json": PINS["complex-group"], "runs/RSI-5/pairs-t2.json":
                                  sha_file(PAIRS_T2)}


def label_problems(doc):
    return [f"{p['row']} {h['hop']}" for p in doc.get("pairs", []) for h in p.get("hops", [])
            if h.get("value") is not None and not str(h.get("label") or "").strip()]


def build():
    lab, ents = entities()
    l1, r1, rn, rep1, in1 = small_bundle(lab)
    l2, r2, rep2, in2 = complex_group(lab, ents)
    pairs = l1 + l2
    by = collections.Counter(p["fix"] for p in pairs)
    exp = collections.Counter(p["fix"] for p in pairs if p["expected"])
    inputs = dict(in1, **in2, **{f"store/{s}/entities.jsonl": sha_file(os.path.join(MM, "store", s, "entities.jsonl"))
                                 for s in STORES})
    return {"schema": "rsi6-pairs-t1/v1", "version": PAIRS_VERSION, "brief": "HANDOFF-2026-10-14 §6 P6, §7 T1 step 4",
            "tool": "py -B discovery/mechmap/tools/rsi6_rules.py --check", "inputs_sha256": inputs,
            "wrap_points": WRAP_POINTS, "fixes": FIX_NAMES,
            "reproduction": dict(rep1, **rep2),
            "counts": {"listed": dict(sorted(by.items())), "expected": dict(sorted(exp.items())),
                       "expected_total": sum(exp.values()), "refused_listed": len(r1) + len(r2),
                       "refused_counted_only": rn},
            "t2_contract": ("T2 adds verdicts (OK / WRONG / UNSURE, a reason of at most 12 words) to these pairs; a "
                            "store/rsi6 or store/r1cg admission that is not listed here is reported and stops adoption"),
            "pairs": pairs, "refused": r1 + r2}


def dump(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def main():
    with rsi5_scope():
        _main()


def _main():
    doc = build()
    bad = label_problems(doc)
    for t, r in doc["reproduction"].items():
        print("reproduce", t, {k: v for k, v in r.items()})
    print("counts", doc["counts"])
    if bad:
        print("rsi6_rules: hops with a value and an empty label:", bad)
        sys.exit(2)
    stop = [t for t, r in doc["reproduction"].items()
            if r["audit_json"] != r["brief"] or r.get("audit_code_rerun", r["brief"]) != r["brief"]
            or r.get("audit_rule_row_by_row", r["brief"]) != r["brief"]
            or (t == "R1_COMPLEX_GROUP_TARGETS" and not r["same_pairs_as_audit"])]
    if stop:
        print("rsi6_rules: an audit count does not reproduce:", stop)
        sys.exit(3)
    text = dump(doc)
    if "--check" in sys.argv:
        with open(OUT, encoding="utf-8") as f:
            same = f.read() == text
        print("rsi6_rules --check:", "identical" if same else "DIFFERS")
        sys.exit(0 if same else 1)
    os.makedirs(os.path.dirname(guard_out(OUT)), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(OUT, MM), len(doc["pairs"]), "pairs")


if __name__ == "__main__":
    main()
