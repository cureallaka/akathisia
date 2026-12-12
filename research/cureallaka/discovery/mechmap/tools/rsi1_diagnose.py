"""RSI-1 T1 (HANDOFF-2026-10-13): the quarantine of stores r3e and r3f, classified by cause. No model call, no network.

Two stages, each under tools/rsi1_guard.py (no evaluation-layer path, no socket), offline:
  mentions <r3e|r3f>  replays every quarantined row's failing mention through the store's own resolver (its
                      load_context and resolver, the r3e build's place rules), records offline features of the name,
                      and writes work/rsi1/diag/<run>-mentions.jsonl (gitignored: it holds literature mention strings
                      and pmids). The quarantine file read must match its store manifest's work_store_sha256.
  report [--check]    classifies every mention by the ordered CAUSE_RULES below and writes runs/RSI-1/diagnosis.json:
                      counts by reason, cause and entity kind, per run, and up to 5 example mention strings per cause
                      (the most frequent names; literature text only). --check rebuilds it in memory, exit 1 if stale.

The failing mention of a row: UNRESOLVED_/AMBIGUOUS_<ROLE> -> that end's name (slot ENTITY); ..._<ROLE>_PLACE -> that
end's place text (slot PLACE); UNMAPPED_READOUT -> the behaviour-measure end (slot READOUT, cause = the build's own
readout cause); any other reason -> slot OTHER, cause = the reason (it is not a resolution failure).
Features are offline only: the v1 pools of the store's context (seed, UniProt-guarded, family and compound name
indices), FamPlex entities.csv at the pinned commit (tools/famplex.py, read from cache) and store v3's family members.
No feature adds an id to anything; this module only counts.

    py -B discovery/mechmap/tools/rsi1_diagnose.py mentions r3e
    py -B discovery/mechmap/tools/rsi1_diagnose.py mentions r3f
    py -B discovery/mechmap/tools/rsi1_diagnose.py report [--check]
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402

rsi1_guard.install(network=False)

MM = os.path.normpath(os.path.join(HERE, ".."))
DIAG = os.path.join(MM, "work", "rsi1", "diag")
OUT = os.path.join(MM, "runs", "RSI-1", "diagnosis.json")
RUN_FILES = {"r3e": ("work/store-r3e/quarantine.jsonl", "store/r3e/manifest.json"),
             "r3f": ("work/store-r3f/quarantine.jsonl", "store/r3f/manifest.json")}
ROLES = ("SUBJECT", "OBJECT")
ENTITY_RX = re.compile(r"^(UNRESOLVED|AMBIGUOUS)_(SUBJECT|OBJECT)$")
PLACE_RX = re.compile(r"^(UNRESOLVED|AMBIGUOUS)_(SUBJECT|OBJECT)_PLACE$")
LOOKUP_STOPS = ("LOOKUP_CAP", "LOOKUP_FAILED", "FIREWALL")
# a complex written as one mention: two names joined by / or :, or a complex word
COMPLEX_RX = re.compile(r"[A-Za-z0-9]\s*[/:]\s*[A-Za-z0-9]|\b(complex(es)?|heteromers?|heterodimers?|dimers?|"
                        r"oligomers?|holoenzymes?|heterotrimers?|tetramers?)\b", re.I)
# a phrase that names a process, a quantity or a generic class rather than one molecular entity
NON_ENTITY_RX = re.compile(r"\b(signal(l)?ing|activity|activities|activation|inhibition|expression|levels?|release|"
                           r"transmission|pathways?|function|stimulation|treatment|administration|blockade|"
                           r"phosphorylation|excitability|firing|plasticity|potentiation|depression|currents?|"
                           r"conductances?|uptake|binding|occupancy|synthesis|turnover|metabolism|availability|"
                           r"density|knockdown|knockout|deletion|deficiency|overexpression|antagonists?|agonists?|"
                           r"inhibitors?|blockers?|ligands?|drugs?|medications?|compounds?|agents?|treatments?|"
                           r"input|inputs|output|afferents?|terminals?|projections?|tone|system)\b", re.I)
# a research-code name: letters then digits (SKF81297, B-HT 920, 7-OH-DPAT's digits before letters count too)
CODE_RX = re.compile(r"(?<![A-Za-z])[A-Za-z]{1,6}[\s\-]?\d{2,}|\d+-[A-Za-z]{1,4}-[A-Za-z]{2,}")


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def squash(s):
    import r3_resolve as rr
    return re.sub(r"[^a-z0-9]", "", rr.key(s))


# ---------------------------------------------------------------- stage 1: replay and features
def load(run):
    """(ctx, res2, rules) of the store's own build, offline."""
    import p3d_places as pr
    if run == "r3e":
        import r3e_store as res
        ctx = res.load_context(False)
        res2, _check = res.resolver(ctx)
    else:
        import r3c_resolve as rc
        import r3c_store as rcs
        import r3f_store as rfs
        ctx = rfs.load_context(False)
        res2, _check = rcs.resolver(ctx, web=rc.Web3(cap_file=rfs.CAP_FILE_F))
    return ctx, res2, pr.PlaceRules(res2)


class Features:
    """Offline name features over the context's v1 pools, FamPlex entities and store v3 families."""

    def __init__(self, ctx):
        import famplex
        import names as nm
        import r3_resolve as rr
        self.rr, self.pools, self.ents = rr, ctx["pools"], ctx["ents"]
        owners = ctx["nmx"].owners

        def guard(eid, name):
            """The names guard read from its table only: a name the table has not answered is refused (no lookup)."""
            if len(name) >= nm.MIN_LEN and name.lower() not in owners:
                return "GUARD_UNANSWERED"
            return nm.guard_reason(name, owners, nm.own_accessions(nm.base_id(eid), self.ents))
        self.guard = guard
        fp = famplex.FamPlex()
        self.fp = fp
        self.fplx = {}
        for n in fp.entities:
            self.fplx.setdefault(rr.key(n.replace("_", " ")), set()).add(n)
        self.fplx_squash = {}
        for n in fp.entities:
            self.fplx_squash.setdefault(squash(n.replace("_", " ")), set()).add(n)
        self.members = {e["id"]: set(e.get("members") or []) for e in ctx["ents"].values()
                        if e["id"].startswith("fam:") and e.get("members")}
        self.squash_idx = collections.defaultdict(set)
        p = self.pools
        for k, ids in list(p.seed_idx.items()) + list(p.fam_idx.items()) + list(p.comp_idx.items()):
            self.squash_idx[squash(k)] |= set(ids)
        for k, byid in p.prot_idx.items():
            for eid, name in byid.items():
                if not self.guard(eid, name):
                    self.squash_idx[squash(k)].add(eid)

    def ids_for_key(self, k):
        p = self.pools
        out = set(p.seed_idx.get(k, ())) | set(p.fam_idx.get(k, ())) | set(p.comp_idx.get(k, ()))
        for eid, name in p.prot_idx.get(k, {}).items():
            if not self.guard(eid, name):
                out.add(eid)
        return out

    def of(self, name, kind, cands):
        rr = self.rr
        vs = rr.variants(name, kind)
        keys = [rr.key(v) for v in vs]
        f = {"fplx": sorted({x for k in keys for x in self.fplx.get(k, ())}),
             "fplx_squash": sorted({x for v in vs for x in self.fplx_squash.get(squash(v), ())})}
        exact = set().union(*[self.ids_for_key(k) for k in keys]) if keys else set()
        sq = set().union(*[self.squash_idx.get(squash(v), set()) for v in vs]) if vs else set()
        f["squash_ids"] = len(sq - exact)
        # plural forms the variants miss: a trailing s or es after any word (acronyms, short words, inner words)
        pl = set()
        for v in vs:
            w = v.split(" ")
            for i, t in enumerate(w):
                for cut in ("es", "s"):
                    if len(t) > len(cut) + 1 and t.lower().endswith(cut):
                        pl |= self.ids_for_key(rr.key(" ".join(w[:i] + [t[:-len(cut)]] + w[i + 1:])))
        f["plural_ids"] = len(pl - exact)
        # hyphen and space joins the key misses: "PP-1" -> "pp 1" is the key; "pp1" is the joined form
        hy = set()
        for v in vs:
            k = rr.key(v)
            hy |= self.ids_for_key(k.replace(" ", ""))
            hy |= self.ids_for_key(re.sub(r"(?<=[a-z])(?=[0-9])|(?<=[0-9])(?=[a-z])", " ", k.replace(" ", "")))
        f["hyphen_ids"] = len(hy - exact)
        why = {self.guard(eid, n) for k in keys for eid, n in self.pools.prot_idx.get(k, {}).items()}
        f["guarded"] = sorted({w.split(":", 1)[0] for w in why if w})
        f["cand_prefixes"] = sorted({c.split(":", 1)[0] for c in cands})
        f["fplx_over_descendants"] = self.over_descendants(keys, cands)
        f["fplx_over_descendants_registered"] = self.over_descendants(None, cands)
        f["acronym_plural_ids"] = len(set().union(*[self.ids_for_key(rr.key(a)) for a in acronym_singulars(vs)] or [set()]) - exact)
        f["complex_form"] = bool(COMPLEX_RX.search(name))
        f["non_entity_form"] = bool(NON_ENTITY_RX.search(name))
        f["code_form"] = bool(CODE_RX.search(name))
        return f

    def descendants(self, name):
        """FamPlex names and HGNC symbols under FPLX:<name> through isa/partof."""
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

    def over_descendants(self, keys, cands):
        """FPLX:<X> when exactly one candidate is fam:FPLX:X, X's FamPlex name is the mention (a variant key), and every
        other candidate is a FamPlex descendant of X (a fam:FPLX id or a UniProt entity whose label is an HGNC symbol
        under X); else None. keys None: X need only be a candidate (the mention reached it through X's registered names)
        that is an ancestor of every other candidate."""
        if len(cands) < 2:
            return None
        named = [c for c in cands if c.startswith("fam:FPLX:")
                 and (keys is None or self.rr.key(c[len("fam:FPLX:"):].replace("_", " ")) in keys)]
        hits = []
        for x_id in named:
            fams, syms = self.descendants(x_id[len("fam:FPLX:"):])
            if all(c == x_id or (c.startswith("fam:FPLX:") and c[len("fam:FPLX:"):] in fams)
                   or (c.startswith("uniprot:") and (self.ents.get(c) or {}).get("label") in syms) for c in cands):
                hits.append(x_id)
        return hits[0] if len(hits) == 1 else None


def acronym_singulars(vs):
    """Each variant with one acronym plural made singular: a token ending in a capital, digit or ')' then 's'."""
    out = []
    for v in vs:
        w = v.split(" ")
        for i, t in enumerate(w):
            if re.search(r"[A-Z0-9)]s$", t):
                out.append(" ".join(w[:i] + [t[:-1]] + w[i + 1:]))
    return out


def chembl_feature(res2, expanded):
    """(results, parents): over the cached ChEMBL searches the build made for this DRUG name, the number of molecules
    returned and the parents one of whose names equals the mention after squashing (no request: a miss is -1)."""
    import net
    import urllib.parse
    import r3b_resolve as rb
    d = res2.drug_norm(rb.normalise(rb.strip_trailing_abbr(str(expanded or "").strip())))
    want = squash(expanded)
    n, parents = 0, set()
    for s in res2.spellings(d) if d else []:
        url = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"})
        try:
            j = res2.web.get_json(url, s)
        except (net.CacheMiss, rb.LookupStop):
            return -1, 0
        for m in (j or {}).get("molecules") or []:
            n += 1
            names = [m.get("pref_name")] + [x.get("molecule_synonym") for x in m.get("molecule_synonyms") or []]
            if want and any(x and squash(x) == want for x in names):
                parents.add((m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or m.get("molecule_chembl_id"))
    return n, len(parents)


def mentions(run):
    import net
    import r3_store as rs
    import r3b_resolve as rb
    qpath, mpath = (os.path.join(MM, p) for p in RUN_FILES[run])
    want = rs.read_json(mpath)["work_store_sha256"]["quarantine.jsonl"]
    got = sha_lf(qpath)
    if got != want:
        sys.exit(f"{RUN_FILES[run][0]}: sha256 {got[:12]} is not the manifest's {want[:12]}")
    ctx, res2, rules = load(run)
    feats = Features(ctx)
    out = []
    try:
        for row in rs.read_jsonl(qpath):
            s, reason, pmid = row["statement"], row["reason"], row["pmid"]
            ab = ctx["abbrevs"].get(pmid, {})
            m = {"run": run, "pmid": pmid, "index": row["index"], "suffix": row.get("suffix"), "reason": reason,
                 "orig_run": row.get("run")}
            me, mp = ENTITY_RX.match(reason), PLACE_RX.match(reason)
            if me:
                role = me.group(2)
                e = s[role.lower()]
                o = res2.resolve(e["name"], e["kind"], ab, ctx=pmid)
                other = s["object" if role == "SUBJECT" else "subject"]
                if other["kind"] == "BEHAVIOUR_MEASURE":
                    ost = "BEHAVIOUR_MEASURE"
                else:
                    try:
                        ost = res2.resolve(other["name"], other["kind"], ab, ctx=pmid).state
                    except net.CacheMiss:
                        ost = "NOT_CACHED"
                m.update({"slot": "ENTITY", "role": role, "kind": e["kind"], "name": e["name"],
                          "expanded": rb.expand(e["name"], ab), "state": o.state, "via": o.via, "cls": o.cls,
                          "cands": list(o.cands), "other_end": ost})
                m.update(feats.of(rb.expand(e["name"], ab), e["kind"], list(o.cands)))
                if e["kind"] == "DRUG" and o.state == "UNRESOLVED":
                    m["chembl_results"], m["chembl_squash_parents"] = chembl_feature(res2, rb.expand(e["name"], ab))
            elif mp:
                role = mp.group(2)
                text = str(s[role.lower()].get("place") or "")
                o = res2.place(text, ab, ctx=pmid)
                pl = rules.apply(text, ab, ctx=pmid) if o.state != "RESOLVED" else None
                m.update({"slot": "PLACE", "role": role, "kind": "PLACE", "name": text, "state": o.state,
                          "via": o.via, "cls": o.cls, "cands": list(o.cands),
                          "place_rule": None if pl is None else pl.rule})
            elif reason == "UNMAPPED_READOUT":
                role = "SUBJECT" if row.get("cause") == "AS_SUBJECT" else "OBJECT"
                e = s[role.lower()]
                m.update({"slot": "READOUT", "role": role, "kind": e["kind"], "name": e["name"],
                          "readout_cause": row.get("cause"), "probe_reason": row.get("probe_reason")})
            else:
                m.update({"slot": "OTHER", "kind": "-", "name": None})
            out.append(m)
    finally:
        pass
    os.makedirs(DIAG, exist_ok=True)
    path = os.path.join(DIAG, run + "-mentions.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for m in out:
            f.write(json.dumps(m, sort_keys=True, ensure_ascii=False) + "\n")
    print(run, "mentions", len(out), "by slot", json.dumps(dict(sorted(collections.Counter(m["slot"] for m in out).items()))))
    return 0


# ---------------------------------------------------------------- stage 2: causes
STEREO_RX = re.compile(r"\(\s*(?:[+\-−–±]|\+\s*/\s*[-−]|--|[RS]|[RS]\s*,\s*[RS])\s*\)|^[DLdlRS]\s*-\s*(?=[A-Za-z])|"
                       r"^(?:levo|dextro)|±", re.I)
FIX_SCOPE = "RESOLUTION_FIX_CANDIDATE"   # brief §5 mission 3: in scope for T2 (each still subject to P1 and P2)
CAUSE_RULES = [
    # (cause, slot, scope, rule) in order; the first rule a mention meets is its cause
    ("LOOKUP_STOP:<class>", "ENTITY", "LOOKUP", "the resolver stopped on a lookup cap, failure or firewall (Out.cls)"),
    ("FAMPLEX_FAMILY_OVER_DESCENDANTS", "ENTITY", FIX_SCOPE, "AMBIGUOUS; exactly one candidate is a fam:FPLX id X and every "
     "other candidate is a FamPlex descendant of X (a fam:FPLX id under X, or a UniProt entity whose label is an HGNC "
     "symbol under X), the mention having reached X through X's own registered names"),
    ("AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER", "ENTITY", "STAYS_AMBIGUOUS", "AMBIGUOUS; a fam:FPLX candidate and a candidate "
     "outside it share the name (P1: stays AMBIGUOUS)"),
    ("AMBIGUOUS_DISTINCT_IDS", "ENTITY", "STAYS_AMBIGUOUS", "AMBIGUOUS; any other set of two or more ids"),
    ("REGISTERED_CLASS:<class>", "ENTITY", "NOT_AN_ENTITY_OF_THE_KIND", "UNRESOLVED; r3b_resolve.unresolved_class gives a "
     "class other than OTHER (mixture, genotype or strain, radioligand, loss of function, procedure, diet, ...)"),
    ("FAMPLEX_FAMILY_NAME", "ENTITY", FIX_SCOPE, "UNRESOLVED; a variant's key equals a FamPlex entities.csv name "
     "(underscores read as spaces)"),
    ("STEREO_OR_ISOMER_FORM", "ENTITY", "NOT_THIS_CYCLE", "UNRESOLVED DRUG or SMALL_MOLECULE whose name carries a stereo or "
     "isomer descriptor ((+), (-), (±), (R), D-, L-, levo, dextro): dropping it would change the molecule"),
    ("CHEMBL_SPELLING_VARIANT", "ENTITY", FIX_SCOPE, "UNRESOLVED DRUG; among the ChEMBL search results the build already "
     "cached, exactly one parent has a name equal to the mention once spaces, hyphens, commas and brackets are removed"),
    ("SYMBOL_VARIANT", "ENTITY", FIX_SCOPE, "UNRESOLVED; the mention reaches a registered id only once spaces, hyphens and "
     "punctuation are removed or letter-digit joins are split (v1 pools, guard read from its table, or FamPlex names)"),
    ("ACRONYM_PLURAL", "ENTITY", FIX_SCOPE, "UNRESOLVED; a token ending in a capital, digit or ')' then 's' reaches a "
     "registered id once the s is dropped"),
    ("COMPLEX_FORM", "ENTITY", "NOT_THIS_CYCLE", "UNRESOLVED; two names joined by / or :, or a complex word (complex, "
     "heteromer, dimer, holoenzyme, ...)"),
    ("NAME_GUARD", "ENTITY", "NOT_THIS_CYCLE", "UNRESOLVED; the name equals a UniProt name the guard refuses (SHORT or "
     "OTHER_GENE; va-v4 guard unchanged)"),
    ("NON_ENTITY_PHRASE", "ENTITY", "NOT_AN_ENTITY_OF_THE_KIND", "UNRESOLVED; the phrase names a process, quantity or "
     "generic class (NON_ENTITY_RX: signalling, activity, expression, level, release, antagonist, treatment, ...)"),
    ("CODE_FORM_NOT_FOUND", "ENTITY", "NOT_THIS_CYCLE", "UNRESOLVED; a research-code name (letters then digits) no "
     "registered list or cached lookup holds"),
    ("NO_REGISTERED_NAME", "ENTITY", "NOT_THIS_CYCLE", "UNRESOLVED; none of the above: no registered label, synonym or "
     "cached lookup holds the name"),
    ("PLACE_RESOLVES_ON_REPLAY", "PLACE", "DIAGNOSTIC", "the place text alone resolves: the quarantine came from a split "
     "part or a NEURON_AT_REGION place conflict"),
    ("PLACE_AMBIGUOUS", "PLACE", "STAYS_AMBIGUOUS", "the place text names two registered places"),
    ("PLACE_CLASS:<class>", "PLACE", "NOT_AN_ENTITY_OF_THE_KIND", "UNRESOLVED; a registered class (non-anatomical, "
     "procedure, vague, ...)"),
    ("PLACE_NOT_IN_SLICE", "PLACE", "NOT_THIS_CYCLE", "UNRESOLVED; no registered region or cell population, table or "
     "cached OLS4 term holds it"),
    ("READOUT:<cause>", "READOUT", "READOUT_TABLE_PANEL", "UNMAPPED_READOUT with the build's own cause (NO_PHRASE: a "
     "phrase with no table entry; AS_SUBJECT: a behaviour measure as subject; RELATION; TWO_CONSTRUCTS); diagnosed only"),
    ("NOT_RESOLUTION:<reason>", "OTHER", "NOT_RESOLUTION", "a reason that is not a name resolution (validation M05: quant "
     "missing on binding; a measure without a place; no site; state without regimen; ...)"),
]


def cause_of(m):
    slot = m["slot"]
    if slot == "READOUT":
        return "READOUT:" + str(m.get("readout_cause"))
    if slot == "OTHER":
        return "NOT_RESOLUTION:" + m["reason"]
    if m.get("cls") in LOOKUP_STOPS:
        return "LOOKUP_STOP:" + m["cls"]
    if slot == "PLACE":
        if m["state"] == "RESOLVED" or m.get("place_rule"):
            return "PLACE_RESOLVES_ON_REPLAY"
        if m["state"] == "AMBIGUOUS":
            return "PLACE_AMBIGUOUS"
        if m.get("cls") not in (None, "OTHER"):
            return "PLACE_CLASS:" + m["cls"]
        return "PLACE_NOT_IN_SLICE"
    if m["state"] == "AMBIGUOUS":
        if m.get("fplx_over_descendants_registered"):
            return "FAMPLEX_FAMILY_OVER_DESCENDANTS"
        if any(c.startswith("fam:FPLX:") for c in m["cands"]):
            return "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER"
        return "AMBIGUOUS_DISTINCT_IDS"
    if m.get("cls") not in (None, "OTHER"):
        return "REGISTERED_CLASS:" + m["cls"]
    if m.get("fplx"):
        return "FAMPLEX_FAMILY_NAME"
    if m["kind"] in ("DRUG", "SMALL_MOLECULE") and STEREO_RX.search(m["name"] or ""):
        return "STEREO_OR_ISOMER_FORM"
    if m.get("chembl_squash_parents") == 1:
        return "CHEMBL_SPELLING_VARIANT"
    if m.get("squash_ids") or m.get("hyphen_ids") or m.get("fplx_squash"):
        return "SYMBOL_VARIANT"
    if m.get("acronym_plural_ids"):
        return "ACRONYM_PLURAL"
    if m.get("complex_form"):
        return "COMPLEX_FORM"
    if set(m.get("guarded") or []) & {"SHORT", "OTHER_GENE"}:
        return "NAME_GUARD"
    if m.get("non_entity_form"):
        return "NON_ENTITY_PHRASE"
    if m.get("code_form"):
        return "CODE_FORM_NOT_FOUND"
    return "NO_REGISTERED_NAME"


def scope_of(cause):
    for c, _slot, scope, _rule in CAUSE_RULES:
        if c == cause or (c.endswith("<class>") and cause.startswith(c[:-len("<class>")])) or \
                (c.endswith("<cause>") and cause.startswith(c[:-len("<cause>")])) or \
                (c.endswith("<reason>") and cause.startswith(c[:-len("<reason>")])):
            return scope
    return "UNKNOWN"


def nest(counter):
    out = {}
    for ks, n in sorted(counter.items()):
        d = out
        for k in ks[:-1]:
            d = d.setdefault(k, {})
        d[ks[-1]] = n
    return out


def build_report():
    rows, inputs = [], {}
    for run in RUN_FILES:
        path = os.path.join(DIAG, run + "-mentions.jsonl")
        with open(path, encoding="utf-8") as f:
            part = [json.loads(line) for line in f]
        rows += part
        inputs[run] = {"mentions_file": os.path.relpath(path, MM).replace(os.sep, "/"), "mentions_sha256": sha_lf(path),
                       "quarantine_file": RUN_FILES[run][0],
                       "quarantine_sha256": sha_lf(os.path.join(MM, RUN_FILES[run][0])), "rows": len(part)}
    by_run, by_cause_kind, other_end, names, scope_n = (collections.Counter() for _ in range(5))
    replay = collections.Counter()
    for m in rows:
        c = cause_of(m)
        m["cause"] = c
        by_run[(m["run"], m["reason"], c, m["kind"])] += 1
        by_cause_kind[(c, m["kind"])] += 1
        scope_n[(m["run"], scope_of(c))] += 1
        if m["slot"] == "ENTITY":
            other_end[(c, m["other_end"])] += 1
            replay[(m["run"], "CONSISTENT" if m["state"] == m["reason"].split("_")[0] else "DIFFERS")] += 1
        if m.get("name"):
            names[(c, m["name"])] += 1
    causes = {}
    for c in sorted({m["cause"] for m in rows}):
        top = sorted(((n, nm) for (cc, nm), n in names.items() if cc == c), key=lambda x: (-x[0], x[1]))
        causes[c] = {"scope": scope_of(c), "mentions": sum(n for (cc, _k), n in by_cause_kind.items() if cc == c),
                     "distinct_names": len(top),
                     "by_kind": {k: n for (cc, k), n in sorted(by_cause_kind.items()) if cc == c},
                     "other_end_state": {o: n for (cc, o), n in sorted(other_end.items()) if cc == c},
                     "examples": [nm for _n, nm in top[:5]]}
    with open(os.path.abspath(__file__), "rb") as f:
        tool = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:16]
    return {"schema": "mechmap/rsi1-diagnosis/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-13.md T1",
            "tool": "tools/rsi1_diagnose.py", "tool_sha256_16": tool, "inputs": inputs,
            "note": "counts of quarantined rows (one failing mention each) by cause; examples are literature mention "
                    "strings, most frequent first; a cause is a code rule over offline features, never a fix",
            "cause_rules": [{"cause": c, "slot": s, "scope": sc, "rule": r} for c, s, sc, r in CAUSE_RULES],
            "replay_check": nest(replay),
            "by_run_reason_cause_kind": nest(by_run),
            "by_run_scope": nest(scope_n),
            "causes": causes}


def report(check):
    doc = build_report()
    text = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else None
        print("rsi1_diagnose --check:", "identical" if old == text else "STALE")
        return 0 if old == text else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(OUT, MM), "rows", sum(v["rows"] for v in doc["inputs"].values()))
    for c, v in doc["causes"].items():
        print(f"{v['mentions']:5d} {v['distinct_names']:5d} {v['scope']:26s} {c}")
    print("by run and scope", json.dumps(doc["by_run_scope"]))
    print("replay", json.dumps(doc["replay_check"]))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["mentions"] and len(a) == 2 and a[1] in RUN_FILES:
        sys.exit(mentions(a[1]))
    if a[:1] == ["report"]:
        sys.exit(report("--check" in a))
    sys.exit(__doc__)
