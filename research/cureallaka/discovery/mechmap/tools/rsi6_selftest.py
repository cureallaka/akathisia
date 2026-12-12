"""RSI-6 T1 self-test (HANDOFF-2026-10-14 §7 T1 step 3): tools/rsi6_rules.py on fixtures, on the real pair list, the
regression guard and the firewall. Network closed (rsi4_guard, no urls, from rsi6_rules; rsi5_guard by rsi6_rules.rsi5_scope, D-035).

    py -B discovery/mechmap/tools/rsi6_selftest.py   -> PASS or FAIL with the failed items

Fixtures (S2's plan): GluR1 Ser(845); DARPP-32 Thr(34); BDNF Met(66) refused; Ca(2+) level with D(2)@VTA; a place on
another statement of the same paper not attached; MSNs in the NAc core, with the dropped qualifier recorded (S2b ruling
c); GPi neurons @ GPi; NMDA = GRIN; a superset (HTR-like) family unused; guard_out and protected_digest; rsi5_guard
refusals. The store-level fixtures run the RSI6Mixin over Toy, a stand-in for the three Builder steps it wraps.
"""
import collections
import inspect
import re
import copy
import os
import socket
import subprocess
import sys
import types
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R  # noqa: E402  (rsi4_guard with no url; rsi5_guard by scope)
import rsi5_guard as G  # noqa: E402
import p3d_places as p3d  # noqa: E402

rs = R.rs
MM = R.MM
FAILS = []
CLOSED_NAMES = ("controls-v1", "c-facts-", "cutoffs-v1", "heldout-rule-v1", "newdrugs-", "nulls-v1", "thresholds-v1",
                "runs/P5O/", "runs/P5N/vb.json", "runs/P6/", "runs\\p6\\", "Downloads", "bridge-v1", "gate-v2",
                "seats-v2", "registry/prompts/", "affinity-v1", "engagement/drugs.json")
OPENED = {"on": False, "paths": set()}


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def O(state, pid=None, place=None):
    return types.SimpleNamespace(state=state, id=pid, place=place)


class Res2:
    """v2's two lookups for the fixtures: a mention with ' in ' that is no known place is AMBIGUOUS."""
    PLACES = {"vta": "UBERON:0002691", "striatum": "UBERON:0002435", "gpi": "UBERON:0002476",
              "nucleus accumbens core": "UBERON:0012170"}
    POPS = {"medium spiny neurons": "CL:1001474"}

    def place(self, text, abbrevs=None, ctx=None):
        n = str(text).strip().lower()
        if n in self.PLACES:
            return O("RESOLVED", self.PLACES[n])
        return O("AMBIGUOUS" if " in " in n else "UNRESOLVED")

    def resolve(self, text, kind, abbrevs=None, ctx=None):
        n = str(text).strip().lower()
        return O("RESOLVED", self.POPS[n]) if kind == "CELL_POPULATION" and n in self.POPS else O("UNRESOLVED")


class Toy:
    """r3_store.Builder's record / _end / _place, reduced: _end raises SITE_UNPARSED and VARIABLE_WITHOUT_PLACE as
    the base does; _place raises AMBIGUOUS_<role>_PLACE, and on a NEURON_AT_REGION conflict as r3d_store.py:131."""

    def __init__(self, rules_ext=False):
        self.mentions, self.detail = collections.Counter(), collections.Counter()
        self.implied, self.names, self.pop_region, self.place_ids = {}, {}, {}, {}
        self.res2, self.abbrevs, self.pmid = Res2(), None, "1"
        base = p3d.PlaceRules(self.res2)
        self.rules = R.RulesExt(base) if rules_ext else base

    def record(self, s):
        try:
            out = [self._end(s[r.lower()], r, s.get("relation")) for r in R.ROLES]
        except rs.Q as q:
            self.detail[q.reason] += 1
            return {"quarantine": q.reason}
        self.mentions["admitted"] += 1
        return {"ends": out}

    def _end(self, e, role, relation):
        self.mentions[role] += 1
        self.names[role] = e.get("name")
        site = None
        if R.nonnull(e.get("site")):
            site = rs.parse_site(e["site"])
            if not site:
                raise rs.Q("SITE_UNPARSED")
        if R.nonnull(e.get("measure")) and not R.nonnull(e.get("place")):
            raise rs.Q("VARIABLE_WITHOUT_PLACE")
        return (e.get("name"), site, self._place(e, role) if R.nonnull(e.get("place")) else None)

    def _place(self, e, role):
        p = str(e["place"])
        o = self.res2.place(p, self.abbrevs, ctx=self.pmid)
        pid = o.id if o.state == "RESOLVED" else None
        if pid is None:
            r = self.rules.apply(p, self.abbrevs, self.pmid)
            if r is not None and r.state == "RESOLVED":
                pid, self.pop_region[role] = r.id, r.region
        imp = self.implied.get(role)
        if pid is None or (imp and imp[1] == "NEURON_AT_REGION" and pid != imp[0]):
            raise rs.Q(f"AMBIGUOUS_{role}_PLACE")
        return pid


W = R.wrap(Toy)


def st(subj, obj, rel="INCREASES"):
    return {"subject": subj, "relation": rel, "object": obj}


MSN = "a subpopulation of medium spiny neurons in the nucleus accumbens core"
GRIN = {"Q05586", "Q12879", "Q13224", "Q14957", "O15399", "Q8TCU5", "O60391"}


def fixes(out):
    return [f["fix"] for f in (out.get("rsi6") or {}).get("fixes", [])]


def part_rules():
    # (a) the site grammar: one S/T/Y residue and one position
    ok(rs.parse_site("Ser(845)") is None and rs.parse_site("Thr(34)") is None, "a: the base already parses Ser(845)")
    ok(R.parse_site_ext("Ser(845)") == "S845", "a: GluR1 Ser(845) -> %r" % R.parse_site_ext("Ser(845)"))
    ok(R.parse_site_ext("Thr(34)") == "T34", "a: DARPP-32 Thr(34) -> %r" % R.parse_site_ext("Thr(34)"))
    ok(R.parse_site_ext("threonine (Thr) 34") == "T34", "a: 'threonine (Thr) 34'")
    ok(R.parse_site_ext("Met(66)") is None, "a: BDNF Met(66) (a variant, not a phosphosite) was not refused")
    ok(R.parse_site_ext("Ser(845) and Thr(34)") is None, "a: two sites parsed to one")
    ok(R.parse_site_ext("Ser") is None and R.parse_site_ext("") is None, "a: no position parsed")
    ok(R.parse_site_ext("Thr34") == rs.parse_site("Thr34"), "a: the base's own result changed")
    # (b) the same statement's other end only
    s = st({"name": "D(2)", "place": "VTA"}, {"name": "Ca(2+)", "measure": "level"})
    ok(R.other_end_place(s, "OBJECT") == "VTA", "b: Ca(2+) level does not take D(2)@VTA's place")
    ok(R.other_end_place(s, "SUBJECT") is None, "b: a place from an end with none")
    # (c) '<population> in the <region>', the qualifier dropped and recorded
    sp = R.split_population_region(p3d.norm(MSN, None))
    ok(sp is not None and sp[:2] == ("medium spiny neurons", "nucleus accumbens core")
       and sp[2].get("qualifier_dropped") == "a subpopulation of", "c: split %r" % (sp,))
    ok(R.split_population_region("dopamine in the striatum") is None, "c: a population without a cell word")
    rules = p3d.PlaceRules(Res2())
    pl = R.population_in_region_ext(rules, MSN)
    ok(pl is not None and (pl.state, pl.rule, pl.id, pl.region) == (
        "RESOLVED", "POPULATION_IN_REGION", "CL:1001474", "UBERON:0012170"), "c: MSNs in the NAc core -> %r" % pl)
    ok(R.population_in_region_ext(rules, "medium spiny neurons") is None, "c: a mention v2 did not leave AMBIGUOUS")
    ok(R.population_in_region_ext(rules, "medium spiny neurons in the cortex") is None, "c: a region with no UBERON id")
    # (d) the replay path
    ok(R.replay_place("GPi neurons", "GPi", "RESOLVED", "UBERON:0002476") == "UBERON:0002476", "d: GPi neurons @ GPi")
    ok(R.replay_place("dopamine neurons", "VTA", "RESOLVED", "UBERON:0002691") is None, "d: other region words used")
    ok(R.replay_place("GPi neurons", "GPi", "AMBIGUOUS", None) is None, "d: a place that does not resolve alone")
    # (e) identical member sets only; a superset family never; ties and store disagreements never
    ents = {"rsi4": {"fam:FPLX:NMDA": {"members": ["uniprot:" + a for a in sorted(GRIN)]},
                     "fam:FPLX:HTR": {"members": ["uniprot:P08908", "uniprot:P28223", "uniprot:P28335"]},
                     "fam:FPLX:SPLIT": {"members": ["uniprot:P1"]}},
            "v3": {"fam:FPLX:SPLIT": {"members": ["uniprot:P2"]}}, "r1cov": {}}
    fams = R.fplx_member_sets(ents)
    ok(fams["fam:FPLX:SPLIT"] is None, "e: a family whose stores disagree kept a member set")
    ok(R.family_for(GRIN, fams) == "fam:FPLX:NMDA", "e: NMDA = GRIN not mapped")
    ok(R.family_for({"P08908", "P28223"}, fams) is None, "e: the superset family HTR used for a subset")
    ok(R.family_for({"P1"}, fams) is None and R.family_for(set(), fams) is None, "e: a disagreeing or empty set mapped")
    ok(R.family_for(GRIN, dict(fams, **{"fam:FPLX:NMDA2": set(GRIN)})) is None, "e: a tie between two families mapped")


def part_mixin():
    """The wrappers over Toy: each fix after its own reason only; the base's output and counters otherwise."""
    def run(cls, stmts, implied=None, **kw):
        b = cls(**kw)
        outs = []
        for s in stmts:
            b.implied = implied or {}
            outs.append(b.record(copy.deepcopy(s)))
        return outs, b
    pos = [
        ("a", st({"name": "PKA"}, {"name": "GluR1", "site": "Ser(845)"}, "PHOSPHORYLATES"), None, "S845"),
        ("a", st({"name": "PKA"}, {"name": "DARPP-32", "site": "threonine (Thr) 34"}, "PHOSPHORYLATES"), None, "T34"),
        ("b", st({"name": "D(2)", "place": "VTA"}, {"name": "Ca(2+)", "measure": "level"}), None, "UBERON:0002691"),
        ("d", st({"name": "haloperidol"}, {"name": "GPi neurons", "place": "GPi"}),
         {"OBJECT": ("UBERON:0001875", "NEURON_AT_REGION")}, "UBERON:0002476")]
    for fix, s, imp, want in pos:
        (o0,), _ = run(Toy, [s], imp)
        (o1,), _ = run(W, [s], imp)
        ok("quarantine" in o0, f"{fix}: the base admitted the fixture {s}")
        got = (o1.get("ends") or [[None] * 3])[1]
        ok(fixes(o1) == [fix] and want in got and o1["rsi6"]["label"] == R.LABEL_R3
           and o1["rsi6"]["version"] == R.VERSION, f"{fix}: wrapped {o1}")
    # (c) through RulesExt, with the dropped qualifier on the record
    s = st({"name": "cocaine"}, {"name": "c-Fos", "measure": "expression", "place": MSN})
    (o0,), _ = run(Toy, [s])
    (o1,), _ = run(W, [s], rules_ext=True)
    f = (o1.get("rsi6") or {}).get("fixes") or [{}]
    ok(o0.get("quarantine") == "AMBIGUOUS_OBJECT_PLACE", "c: the base admitted the fixture %r" % o0)
    ok(fixes(o1) == ["c"] and f[0].get("place") == "CL:1001474" and f[0].get("region") == "UBERON:0012170"
       and f[0].get("qualifier_dropped") == "a subpopulation of", "c: wrapped %r" % o1)
    # a place on another statement of the same paper (pmid '1') is never attached
    other = st({"name": "D(2)", "place": "VTA"}, {"name": "DRD2", "place": "striatum"})
    alone = st({"name": "cocaine"}, {"name": "Ca(2+)", "measure": "level"})
    (oa, ob), b = run(W, [other, alone])
    ok("ends" in oa and "rsi6" not in oa, "b: the placed statement was changed %r" % oa)
    ok(ob == {"quarantine": "VARIABLE_WITHOUT_PLACE"} and b.detail["VARIABLE_WITHOUT_PLACE"] == 1,
       "b: a place from the paper's other statement was attached %r" % ob)
    # regression guard: rows the base admits or refuses for any other cause come out unchanged, counters included
    reg = [st({"name": "haloperidol"}, {"name": "DRD2", "place": "striatum"}, "INHIBITS"),
           st({"name": "PKA"}, {"name": "DARPP-32", "site": "Thr34"}, "PHOSPHORYLATES"),
           st({"name": "BDNF", "site": "Met(66)"}, {"name": "TrkB"}),
           st({"name": "PKA"}, {"name": "GluR1", "site": "Ser(845) and Thr(34)"}),
           alone,
           st({"name": "Ca(2+)", "measure": "level"}, {"name": "D(2)", "place": "nowhere"}),
           st({"name": "haloperidol"}, {"name": "DRD2", "place": "nowhere"}),
           st({"name": "dopamine"}, {"name": "dopamine neurons", "place": "VTA"}),
           st({"name": "haloperidol"}, {"name": "GPi neurons", "place": "VTA"})]
    imp = {"OBJECT": ("UBERON:0001891", "NEURON_AT_REGION")}
    for i, s in enumerate(reg):
        for im in (None, imp):
            o0, b0 = run(Toy, [s], im)
            o1, b1 = run(W, [s], im)
            ok(o0 == o1 and b0.mentions == b1.mentions and b0.detail == b1.detail,
               f"regression: fixture {i} implied={bool(im)} base {o0} {dict(b0.detail)} wrapped {o1} {dict(b1.detail)}")
    # one statement's fixes never carry over to the next
    (oa, ob), _ = run(W, [pos[0][1], reg[0]])
    ok(fixes(oa) == ["a"] and "rsi6" not in ob, "mixin: a fix carried to the next statement %r" % ob)


def part_pairlist(doc):
    """The real pair list: counts, labels, no verdicts, and the T1 items on the corpus rows."""
    pairs, refused = doc["pairs"], doc["refused"]
    ok(doc["version"] == R.PAIRS_VERSION, "pairs: version")  # v1.2 (S3) keeps the T1 list as checked blind
    ok(doc["counts"]["expected"] == {"a": 5, "b": 8, "c": 2, "d": 1, "e": 8} and doc["counts"]["expected_total"] == 24,
       "pairs: expected %r" % doc["counts"]["expected"])
    ok(R.label_problems(doc) == [], "pairs: empty labels %r" % R.label_problems(doc)[:5])
    ok(not any("verdict" in str(k).lower() for p in pairs for k in list(p) + [k for h in p["hops"] for k in h]),
       "pairs: a verdict field in T1's list")
    ok(all(any(h["hop"] == "rule" and h["value"] == p["fix"] for h in p["hops"]) for p in pairs), "pairs: a rule hop")
    for t, r in doc["reproduction"].items():
        ok(r["audit_json"] == r["brief"] and r.get("audit_code_rerun", r["brief"]) == r["brief"]
           and r.get("audit_rule_row_by_row", r["brief"]) == r["brief"], "reproduce: " + t)
    hop = lambda p, name: [h for h in p["hops"] if h["hop"] == name or h["hop"].endswith("_" + name)]  # noqa: E731
    exp = [p for p in pairs if p["expected"]]
    sites = {(h.get("as_written"), h["value"]) for p in exp if p["fix"] == "a" for h in hop(p, "site")}
    ok(any("Ser(845)" in str(a) and v == "S845" for a, v in sites), "a: GluR1 Ser(845) not listed %r" % sites)
    ok(any("Thr(34)" in str(a) and v == "T34" for a, v in sites), "a: DARPP-32 Thr(34) not listed")
    ok(any(r["fix"] == "a" and "Met(66)" in r["as_written"] for r in refused)
       and not any("Met(66)" in str(a) for a, _ in sites), "a: BDNF Met(66) not refused")
    ok(all(h["value"][0] in R.RESIDUE for p in exp if p["fix"] == "a" for h in hop(p, "site")), "a: a non-S/T/Y site")
    for p in (p for p in pairs if p["fix"] == "b"):     # the place text is the other end's, in the same statement
        stmt = hop(p, "statement")[0]["label"]
        placed = [h for h in p["hops"] if h["hop"].endswith("_place")][-1]
        ok(("@ " + str(placed.get("as_written"))) in stmt, "b: %s place %r not its statement's" % (p["row"], placed))
    ok(any("Ca(2+)" in hop(p, "statement")[0]["label"] and "VTA" in str(h.get("as_written"))
           for p in exp if p["fix"] == "b" for h in hop(p, "place")), "b: Ca(2+) level @ VTA not listed")
    for p in (p for p in pairs if p["fix"] == "c"):
        m = hop(p, "mention")[0]["value"]
        sp = R.split_population_region(p3d.norm(m, None))
        placed = [h for h in p["hops"] if h["hop"].endswith("_place") and h.get("as_written") == m]
        ok(sp is not None and placed and all(h.get(k) == v for h in placed for k, v in sp[2].items()),
           "c: %s dropped text not recorded %r" % (p["row"], placed))
    ok(any(h.get("qualifier_dropped") == "a subpopulation of" for p in exp if p["fix"] == "c" for h in p["hops"]),
       "c: no admission records 'a subpopulation of' (ruling c)")
    for p in (p for p in pairs if p["fix"] == "d"):
        ent = [h for h in p["hops"] if h["hop"] in ("subject", "object")]
        m = hop(p, "mention")[0]["value"]
        ok(any(R.region_words(h.get("as_written") or "") == p3d.norm(m, None) for h in ent), "d: " + p["row"])
    fam = [hop(p, "family")[0] for p in pairs if p["fix"] == "e"]
    ok(len(fam) == 8 and all(str(h["value"]).startswith("fam:FPLX:") and "identical" in h["label"] for h in fam),
       "e: families %r" % [h["value"] for h in fam])
    ok(any("NMDA" in hop(p, "target")[0]["label"] and hop(p, "family")[0]["value"] == "fam:FPLX:GRIN"
           for p in pairs if p["fix"] == "e"), "e: NMDA = GRIN not listed")
    ok(all(hop(p, "rows")[0]["value"] == 1 and "never expanded" in hop(p, "rows")[0]["label"]
           for p in pairs if p["fix"] == "e"), "e: a row expanded to members")
    sup = [r for r in refused if r["fix"] == "e" and r.get("superset_families_not_used")]
    ok(sup and not any(r["row"] in {p["row"] for p in pairs} for r in sup),
       "e: no corpus pair refused with a superset family, or one listed")
    return len(sup)


def part_same_paper(doc):
    """On the corpus: a VARIABLE_WITHOUT_PLACE row whose own statement names no place, in a paper where another
    statement does, is never listed (the place stays on its statement)."""
    A, _ = R.small_bundle_module()
    src, _ = A.load_untracked()
    rows = [r for part in ("r3e", "r3f") for r in src[f"work/rsi1/build/{part}/work/quarantine.jsonl"]]
    placed = collections.Counter(str(r["pmid"]) for r in rows if any(
        R.nonnull((r["statement"].get(x) or {}).get("place")) for x in ("subject", "object")))
    listed = {p["row"] for p in doc["pairs"]}
    hits = [A.key_s(A.key_q(r)) for r in rows if r["reason"] == "VARIABLE_WITHOUT_PLACE"
            and not any(R.other_end_place(r["statement"], x) for x in R.ROLES)
            and placed[str(r["pmid"])]]
    ok(not any(k in listed for k in hits), "b: a same-paper place attached on the corpus %r" % [k for k in hits
                                                                                                  if k in listed])
    ok(hits, "b: no corpus row has a place on another statement of its paper (the check is empty)")
    return len(hits)


def part_regression(before):
    for rel in ("store/rsi4/x.jsonl", "store/v3/entities.jsonl", "store/r1cov/x", "tools/x.py", "registry/targets.json"):
        try:
            R.guard_out(os.path.join(MM, rel))
            FAILS.append("guard_out allowed " + rel)
        except PermissionError:
            pass
    for rel in ("runs/RSI-6/pairs-t1.json", "store/rsi6/statements.jsonl", "store/r1cg/x", "work/rsi6/x"):
        try:
            R.guard_out(os.path.join(MM, rel))
        except PermissionError:
            FAILS.append("guard_out refused " + rel)
    ok(R.protected_digest() == before, "regression: store/rsi4, store/v3 or store/r1cov changed during the build")
    git = subprocess.run(["git", "status", "--porcelain", "--", "store/rsi4", "store/v3", "store/r1cov"], cwd=MM,
                         capture_output=True, text=True)
    ok(git.returncode == 0 and git.stdout.strip() == "", "regression: git status of the stores %r" % git.stdout[:200])


def part_firewall():
    for p in list(G.P4_CLOSED_FILES) + [os.path.join(MM, "registry", n) for n in ("bridge-v1.json", "thresholds-v1.json")]:
        try:
            open(p, "rb").close()
            FAILS.append("firewall: opened " + os.path.relpath(p, MM))
        except PermissionError as e:
            # D-035: rsi1_guard's list is refused by rsi4_guard first; the P4 files only by the rsi5 scope
            ok("RSI5_GUARD" in str(e) or ("RSI4_GUARD" in str(e) and p not in G.P4_CLOSED_FILES),
               "firewall: wrong refusal " + p)
        except OSError:
            FAILS.append("firewall: not refused (missing) " + os.path.relpath(p, MM))
    for m in G.P4_CLOSED_MODULES:
        try:
            __import__("panel." + m)
            FAILS.append("firewall: imported panel." + m)
        except PermissionError:
            pass
    for what, fn in (("lookup", lambda: socket.getaddrinfo("www.ebi.ac.uk", 443)),
                     ("url", lambda: urllib.request.urlopen(
                         "https://www.ebi.ac.uk/chembl/api/data/target.json?target_chembl_id__in=CHEMBL1", timeout=1))):
        try:
            fn()
            FAILS.append("firewall: network %s allowed" % what)
        except PermissionError:
            pass
    src = open(os.path.join(HERE, "rsi6_rules.py"), encoding="utf-8").read()
    ok(not [n for n in CLOSED_NAMES if n in src] and "panel" not in src, "firewall: rsi6_rules.py names a closed file")
    # D-035 ruling 1: only the unchanged R3 chain runs under rsi4_guard's scope; RSI-6's own code is still refused P4
    def attempt():
        try:
            open(G.P4_CLOSED_FILES[0], "rb").close()
            return "opened"
        except PermissionError as e:
            return "refused" if "RSI5_GUARD" in str(e) and "P4" in str(e) else "wrong refusal"
        except OSError:
            return "missing"
    ok(attempt() == "refused", "D-035: RSI-6 code opened the P4 file in its own scope")
    with R.chain_scope():
        ok(R.scoped(attempt)() == "refused", "D-035: an RSI-6 step inside the chain scope opened the P4 file")
    ok(attempt() == "refused", "D-035: rsi5 scope not restored after the chain")
    ok(all(getattr(f, "rsi5_scoped", False) for f in (R.RSI6Mixin.record, R.RSI6Mixin._end, R.RSI6Mixin._place,
                                                     R.RulesExt.apply)), "D-035: an RSI-6 method runs unscoped")
    s6 = open(os.path.join(HERE, "rsi6_store.py"), encoding="utf-8").read()
    ok(not [n for n in CLOSED_NAMES if n in s6] and "panel" not in s6 and s6.count("R.chain_scope()") == 2
       and "with R.rsi5_scope():" in s6 and "@R.scoped" in s6, "D-035: rsi6_store.py's scopes")


def _audit(event, args):
    if OPENED["on"] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        OPENED["paths"].add(os.fsdecode(args[0]))


def part_subtype_paren():
    """R-SUBTYPE-PAREN (v1.2, D-034 ruling 1): a GABA(B) case and a D(2) case, by function and through the mixin."""
    ok(R.subtype_paren("GABA(B)", "var:chebi:16865|UBERON:0002691|activity"), "subtype: GABA(B) -> chebi quarantined")
    ok(not R.subtype_paren("D(2)", "uniprot:P14416"), "subtype: D(2) -> DRD2 (a protein) unaffected")
    ok(not R.subtype_paren("Ca(2+)", "chebi:29108"), "subtype: Ca(2+) (not one capital or digit) unaffected")
    ok(not R.subtype_paren("GABA (B)", "chebi:16865"), "subtype: a space before the bracket is not the form")

    class Base:
        def __init__(self, oid, fixed):
            self.oid, self.fixed = oid, fixed

        def record(self, s, *a, **k):
            if self.fixed:
                self._rsi6_fixes.append({"fix": "b"})
            return {"subject": {"id": "chebi:29108"}, "object": {"id": self.oid}}
    B = R.wrap(Base)
    s = st("Ca(2+)", "GABA(B)")
    try:
        B("var:chebi:16865|UBERON:0002691|activity", True).record(s)
        ok(False, "subtype: the fixed GABA(B) statement was admitted")
    except R.rs.Q as q:
        ok(q.reason == "SUBTYPE_PAREN", "subtype: reason %s" % q.reason)
    r = B("var:uniprot:P14416|UBERON:0002691|activity", True).record(st("Ca(2+)", "D(2)"))
    ok(r.get("rsi6", {}).get("label") == R.LABEL_R3, "subtype: the fixed D(2) statement admitted")
    r = B("var:chebi:16865|UBERON:0002691|activity", False).record(s)
    ok("rsi6" not in r, "subtype: a statement no fix touched is never re-judged (store/rsi4 as built)")


def part_subtype_drop():
    """R-SUBTYPE-DROP (v1.4, D-036): the three fixtures by function, then through the mixin."""
    GPE, CORE = "UBERON:0002476", "UBERON:0012170"
    w = R.content_words("arkypallidal GPe neurons", ["CL:0000540"], GPE)
    ok(w == ["arkypallidal"], "drop: 'arkypallidal GPe neurons' -> neuron refused, content word %s" % w)
    w = R.content_words("GPe neurons", ["CL:0000540"], GPE)
    ok(w == [], "drop: 'GPe neurons' -> neuron allowed (%s)" % w)
    w = R.content_words("a subpopulation of MSNs in the NAc core", ["CL:1001474"], CORE, "a subpopulation of")
    ok(w == [], "drop: 'a subpopulation of MSNs in the NAc core' -> MSN allowed (%s)" % w)
    src = inspect.getsource(R.content_words) + inspect.getsource(R.subtype_drops) + repr(sorted(R.NON_CONTENT))
    ok(not re.search(r"arkypallidal|prototypic|patch|matrix", src, re.I), "drop: a token test, no subtype name listed")

    class Base:
        def __init__(self, oid, fix, region):
            self.oid, self.fix, self.region = oid, fix, region

        def record(self, s, *a, **k):
            if self.fix == "c":
                self._rsi6_fixes.append({"fix": "c", "qualifier_dropped": "a subpopulation of"})
            elif self.fix:
                self._rsi6_fixes.append({"fix": self.fix})
            return {"subject": {"id": "var:uniprot:O15409|%s|expression" % self.region}, "object": {"id": self.oid},
                    "context": {"region": self.region}}
    B = R.wrap(Base)
    try:
        B("CL:0000540", "b", GPE).record(st({"name": "FoxP2"}, {"name": "arkypallidal GPe neurons", "place": "GPe"}))
        ok(False, "drop: the fix b arkypallidal statement was admitted")
    except R.rs.Q as q:
        d = getattr(q, "rsi6_dropped", None) or [{}]
        ok(q.reason == "SUBTYPE_DROPPED" and d[0].get("content_words") == ["arkypallidal"],
           "drop: fix b arkypallidal -> %s %s" % (q.reason, d))
    r = B("CL:0000540", "b", GPE).record(st({"name": "FoxP2"}, {"name": "GPe neurons", "place": "GPe"}))
    ok(r.get("rsi6", {}).get("label") == R.LABEL_R3, "drop: fix b 'GPe neurons' admitted")
    r = B("var:chebi:29108|CL:1001474|level", "c", CORE).record(
        st({"name": "dopamine"}, {"name": "Ca(2+)", "place": "a subpopulation of MSNs in the NAc core"}))
    ok(r.get("rsi6", {}).get("fixes", [{}])[0].get("qualifier_dropped") == "a subpopulation of",
       "drop: fix c 'a subpopulation of MSNs in the NAc core' -> MSN admitted, qualifier recorded")
    r = B("CL:0000540", "a", GPE).record(st({"name": "FoxP2"}, {"name": "arkypallidal GPe neurons", "place": "GPe"}))
    ok(r.get("rsi6", {}).get("label") == R.LABEL_R3, "drop: a fix a admission is not judged by R-SUBTYPE-DROP")
    r = B("CL:0000540", None, GPE).record(st({"name": "FoxP2"}, {"name": "arkypallidal GPe neurons", "place": "GPe"}))
    ok("rsi6" not in r, "drop: a statement no fix touched is never re-judged (store/rsi4 as built)")


def main():
    with R.rsi5_scope():
        _main()


def _main():
    sys.addaudithook(_audit)
    part_firewall()
    part_rules()
    part_mixin()
    part_subtype_paren()
    part_subtype_drop()
    before = R.protected_digest()
    OPENED["on"] = True
    doc = R.build()
    OPENED["on"] = False
    bad = sorted(p for p in OPENED["paths"] if G.closed(p) or any(
        n.replace("\\", "/").lower() in p.replace("\\", "/").lower() for n in CLOSED_NAMES))
    ok(not bad, "firewall: the build opened %r" % bad[:5])
    n_sup = part_pairlist(doc)
    n_same = part_same_paper(doc)
    part_regression(before)
    print("opened during the build: %d paths; corpus same-paper rows not attached: %d; superset refusals: %d"
          % (len(OPENED["paths"]), n_same, n_sup))
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
