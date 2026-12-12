"""Place rules v3 (HANDOFF-2026-10-08 P2; registry/r3-resolution-v3.json `place_rules`). No model call.

Run only on a place mention that resolution v2 (tools/r3c_resolve.py Resolver3, imported unchanged) left UNRESOLVED or
AMBIGUOUS. Every id comes from v2's own lookups (its tables, OLS4 as v2 reads it) or, for WHOLE_BRAIN, from OLS4's
record of brain read by exact id; no rule invents an id. The mention is normalised as v2 normalises it (the paper's
abbreviations expanded, NFKC, Greek spelled out, lower case, a trailing parenthetical dropped). Rules are tried in this
order; a rule whose pattern matches but whose lookups fail leaves the mention to the next rule:
  WHOLE_BRAIN           'brain', 'whole brain', 'entire brain', '<species> brain', 'brain region(s)' (an optional
                        leading 'the', a plural 'brains') -> UBERON:0000955 when OLS4 reads that id as 'brain', not
                        obsolete;
  SLICE_OF_REGION       '<region> slice(s)', '<region adjective> slice(s)', 'slice(s) of/from <region>' (leading
                        acute/coronal/sagittal/horizontal/parasagittal/brain/species words dropped) -> the region, when
                        v2's place lookups resolve it to one UBERON id. Never a text naming a culture, cell line,
                        terminal or process. context.system: EX_VIVO is not in vocab-v3's systems, so it is unchanged;
  POPULATION_IN_REGION  '<population> in/of/within/from (the) <region>', else '<region> <population>', the population
                        ending in a neuron or cell word: the population resolves by v2's cell-population lookups (a
                        bare 'neuron(s)' by neuron_at_region, which reads its region itself) to one CL id, the region by
                        v2's place lookups to one UBERON id. Candidates in order: the 'in/of' form, then the word splits
                        with the longest trailing population first; the first candidate whose two parts both resolve
                        decides (v1's place lookup finds a name anywhere in a text, so a shorter population would read
                        part of the population as region). If none does, the mention stays as v2 left it. The place is
                        the population; the region goes to context.region;
  LIST_SPLIT            two or more parts joined by ',', 'and', 'or' or '/': each part resolved by v2's place lookups
                        alone (each part is kept as written when the text as written splits into as many parts); the statement splits into one per RESOLVED part, numbered :p<n> by the part's listed
                        position (1-based); a part that does not resolve drops only its own statement (counted). A
                        list whose every part fails stays as v2 left it.
Counters: per rule, mentions resolved (`hits`) and mentions whose pattern matched but whose lookups failed
(`pattern_failed`); for LIST_SPLIT, parts resolved and parts left unresolved.
"""
import collections
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r3b_resolve as rb  # noqa: E402

RULES = ("WHOLE_BRAIN", "SLICE_OF_REGION", "POPULATION_IN_REGION", "LIST_SPLIT")
SPECIES = ("rat", "rats", "mouse", "mice", "murine", "rodent", "rodents", "human", "humans", "monkey", "monkeys",
           "primate", "primates", "nonhuman primate", "non-human primate", "guinea pig", "hamster", "cat", "dog", "pig",
           "baboon", "macaque", "postmortem human", "post-mortem human", "adult", "neonatal", "fetal", "developing")
_SP = "|".join(re.escape(s) for s in sorted(SPECIES, key=len, reverse=True))
BRAIN_RX = re.compile(r"^(?:the )?(?:(?:whole|entire|intact) |(?:" + _SP + r") )?brains?$|^(?:the )?brain regions?$")
SLICE_DROP = re.compile(r"^(?:(?:acute|coronal|sagittal|horizontal|parasagittal|fresh|brain|" + _SP + r") )+")
SLICE_RX = (re.compile(r"^(?P<r>.+?) (?:brain )?slices?$"), re.compile(r"^slices? (?:of|from) (?:the )?(?P<r>.+)$"))
NOT_A_SLICE = re.compile(r"cultur|cell lines?|\bterminals?\b|\bprocess(?:es)?\b|synaptosom|homogenat")
CELL_WORD = re.compile(r"(?:neurons?|neurones?|interneurons?|interneurones?|msns?|cells?)$")
POP_OF = re.compile(r"^(?P<p>.+?) (?:in|of|within|from) (?:the )?(?P<r>.+)$")
BARE_NEURON = re.compile(r"^neurou?nes?$|^neurons?$")
LIST_SEP = re.compile(r"\s*,\s*(?:and\s+|or\s+)?|\s+and\s+|\s+or\s+|\s*/\s*")


def norm(text, abbrevs):
    """The mention as v2 normalises it before its lookups (no singularisation: patterns allow plurals)."""
    return rb.strip_trailing_abbr(rb.light(rb.expand(rb.strip_trailing_abbr(str(text or "").strip()), abbrevs or {}))).strip()


class Place:
    """One rule's outcome for a mention: RESOLVED (id, rule, context region or None) or SPLIT (parts)."""

    def __init__(self, state, rule, pid=None, region=None, parts=None):
        self.state, self.rule, self.id, self.region, self.parts = state, rule, pid, region, parts or []

    def __repr__(self):
        return f"Place({self.state}, {self.rule}, {self.id}, {self.region}, {len(self.parts)} parts)"


class PlaceRules:
    """The four rules over a v2 resolver (res2: r3c_resolve.Resolver3 or a stand-in with .place, .resolve, .web)."""

    def __init__(self, res2):
        self.res2 = res2
        self.hits = collections.Counter()
        self.pattern_failed = collections.Counter()
        self.parts = collections.Counter()      # RESOLVED / UNRESOLVED / AMBIGUOUS parts of LIST_SPLIT mentions
        self.memo = {}
        self._brain = None

    # -- v2 lookups
    def _place_id(self, text, abbrevs, ctx, prefix=None):
        o = self.res2.place(text, abbrevs, ctx=ctx)
        if o.state != "RESOLVED" or (prefix and not str(o.id).startswith(prefix)):
            return None
        return o.id

    def _population(self, text, abbrevs, ctx):
        o = self.res2.resolve(text, "CELL_POPULATION", abbrevs, ctx=ctx)
        if o.state != "RESOLVED" or not str(o.id).startswith("CL:"):
            return None
        return o

    def brain_ok(self):
        if self._brain is None:
            t = self.res2.web.ols_term(rb.BRAIN)
            self._brain = bool(t and t[0].strip().lower() == "brain" and not t[1])
        return self._brain

    # -- rules
    def whole_brain(self, n, abbrevs, ctx):
        if not BRAIN_RX.match(n):
            return None
        if not self.brain_ok():
            return False
        return Place("RESOLVED", "WHOLE_BRAIN", rb.BRAIN)

    def slice_of_region(self, n, abbrevs, ctx):
        if NOT_A_SLICE.search(n):
            return None
        for rx in SLICE_RX:
            m = rx.match(n)
            if m:
                r = SLICE_DROP.sub("", m.group("r")).strip()
                if not r:
                    return False
                pid = self._place_id(r, abbrevs, ctx, "UBERON:")
                return Place("RESOLVED", "SLICE_OF_REGION", pid) if pid else False
        return None

    def population_in_region(self, n, abbrevs, ctx):
        cands = []
        m = POP_OF.match(n)
        if m and CELL_WORD.search(m.group("p")):
            cands.append((m.group("p"), m.group("r")))
        w = n.split()
        if CELL_WORD.search(n):
            for k in range(1, len(w)):
                cands.append((" ".join(w[k:]), " ".join(w[:k])))
        if not cands:
            return None
        for pop, reg in cands:
            rid = self._place_id(reg, abbrevs, ctx, "UBERON:")
            if not rid:
                continue
            if BARE_NEURON.match(pop):
                o = self.res2.resolve("neurons of " + reg, "CELL_POPULATION", abbrevs, ctx=ctx)
                if o.state == "RESOLVED" and str(o.id).startswith("CL:") and o.place == rid:
                    return Place("RESOLVED", "POPULATION_IN_REGION", o.id, region=rid)
                continue
            o = self._population(pop, abbrevs, ctx)
            if o is not None:
                return Place("RESOLVED", "POPULATION_IN_REGION", o.id, region=rid)
        return False

    def list_split(self, n, abbrevs, ctx):
        parts = [p.strip() for p in LIST_SEP.split(n)]
        parts = [p for p in parts if p]
        if len(parts) < 2:
            return None
        out, states = [], []
        for i, p in enumerate(parts, 1):
            o = self.res2.place(p, abbrevs, ctx=ctx)
            states.append(o.state)
            if o.state == "RESOLVED":
                out.append((i, p, o.id))
        if not out:
            return False
        return Place("SPLIT", "LIST_SPLIT", parts=out), states

    # -- entry point
    def apply(self, text, abbrevs=None, ctx=None):
        """Place or None for a mention v2 left UNRESOLVED or AMBIGUOUS (memoised per (text, ctx); counted once)."""
        k = (str(text), ctx)
        if k in self.memo:
            return self.memo[k]
        n = norm(text, abbrevs)
        res = None
        for rule, fn in (("WHOLE_BRAIN", self.whole_brain), ("SLICE_OF_REGION", self.slice_of_region),
                         ("POPULATION_IN_REGION", self.population_in_region), ("LIST_SPLIT", self.list_split)):
            o = fn(n, abbrevs, ctx) if n else None
            if o is None:
                continue
            if o is False:
                self.pattern_failed[rule] += 1
                continue
            if rule == "LIST_SPLIT":
                o, states = o
                for s in states:
                    self.parts[s] += 1
                raw = [x.strip() for x in LIST_SEP.split(rb.strip_trailing_abbr(str(text).strip())) if x.strip()]
                if len(raw) == len(states):      # the part as written, for the rendering; else the normalised part
                    o.parts = [(i, raw[i - 1], pid) for i, _p, pid in o.parts]
            self.hits[rule] += 1
            res = o
            break
        self.memo[k] = res
        return res

    def counts(self):
        return {"hits": {r: self.hits.get(r, 0) for r in RULES},
                "pattern_failed": {r: self.pattern_failed.get(r, 0) for r in RULES},
                "list_parts": dict(sorted(self.parts.items()))}
