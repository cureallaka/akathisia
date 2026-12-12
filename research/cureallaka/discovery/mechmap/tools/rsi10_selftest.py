"""RSI-10 T1b-1 self-test (HANDOFF-2026-10-19d §7 T1b step 1, split by D-075): tools/rsi10_rules.py's five ruling
functions on fixtures, a refusal for each P1 exclusion, the regression guard and the firewall. No model call, no
network: rsi6_rules installs rsi4_guard with no URL, and this test runs inside rsi6_rules.rsi5_scope (D-035).

    py -B discovery/mechmap/tools/rsi10_selftest.py   -> PASS or FAIL with the failed items

Fixtures run the real ruling functions over the audits' own stores (blocked-1, blocked-2), on mentions copied from each
target's own rows (renamed where the fixture needs a new text): C1 a cell line, a cultured line, a culture, merged and
joined compartments (D-076, D-077 c), a cell population in a region; C2 a '/' GROUP, a shared head, a hyphen COMPLEX, and
the family id on a GROUP but not on a COMPLEX (D-077 b); C4 a deficiency, 'lacking', a knockout, a genetic deletion, a
genetic and a conditional inactivation, a cell-type note; C6 two co-administered pairs and both racemates with their
fields; C7 'ERK', 'ERKs', 'Rap1' and the long form, decided by the cached primary gene name (D-077 a).
Refusals, one per P1 exclusion: a knock-in, 'mutant', a pharmacological 'inactivation', 'PP1', a radioligand (under
every ruling, and no radioligand target), a drug class as a mixture, a racemate of a stereo-specific id, a cell line
given a region, a hyphen form without a complex word; and with them the rest of P1's out-lists (transgenic, subunit
composition, two genes, 'X from <genotype>', a gene not in the store, alternatives, a sequence, 'combination', a cascade,
a ratio, a cell population, a non-member matching by its primary gene name or recommended name, a long form grounding
elsewhere, an uncached ChEMBL or UniProt record (D-075)). Synthetic evidence (a stereo-specific ChEMBL record, a family,
a UniProt name) is patched into rsi10_rules in-process and restored before the build.
Regression: store/, the registered tools (tools/*.py but rsi10_*) and registry files hash the same before and after;
git status of store/, tools/, registry/ and runs/ lists only this cycle's files; both audits' files keep their pinned
sha256; every audit count still reproduces; and runs/RSI-10/t1a.json equals a fresh build byte for byte (what
`rsi10_rules.py --check` compares).
Firewall: no path the fixtures or the build open is closed by §0 rules 7-8; the P4 files, the panel modules and the
network are refused; rsi10_rules.py and rsi10_yields.py name no closed file; build() runs in the rsi5 scope.
A NOTE line is a finding measured beside the test for the orchestrator (C4's Q-allele pattern), not a failure.
"""
import contextlib
import hashlib
import os
import re
import socket
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import rsi10_rules as R  # noqa: E402  (rsi6_rules: rsi4_guard with no URL; rsi5_scope for this cycle's code)
import rsi5_guard as G  # noqa: E402

R6 = R.R6
MM = R.MM
FAILS = []
NOTES = []  # findings measured beside the test, for the orchestrator; not failures
COUNT = {"fixtures": 0, "refusals": 0}
CLOSED_NAMES = ("controls-v1", "c-facts-", "cutoffs-v1", "heldout-rule-v1", "newdrugs-", "nulls-v1", "thresholds-v1",
                "runs/P5O/", "runs/P5N/vb.json", "runs/P6/", "runs\\p6\\", "Downloads", "bridge-v1", "gate-v2",
                "seats-v2", "registry/prompts/", "affinity-v1", "engagement/drugs.json", "vb-v", "V-B")
REGISTERED = ("registry/r3-resolution-v2.json", "registry/targets.json", "registry/vocab-v1.json", "registry/vocab-v2.json",
              "registry/vocab-v3.json", "registry/rsi-v1.json")
OURS = re.compile(r"(?:^|/)(?:tools/rsi10_\w+\.py|runs/RSI-10/.*|store/rsi10/.*)$")
OPENED = {"on": False, "paths": set()}


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def mk(tmpl, name, expanded=None, **kw):
    """A fixture mention: a copy of one of the target's own rows, renamed."""
    return dict(tmpl, name=name, expanded=expanded or name, **kw)


def first(ms, name):
    return dict(next(m for m in ms if m["name"] == name))


def admit(fn, m, store, want, what):
    """A fixture: the ruling admits m, its text starting with want (or equal to it, when want ends with '}')."""
    COUNT["fixtures"] += 1
    hit, why = fn(m, store)
    good = hit and (why == want if want.endswith("}") else why.startswith(want))
    ok(good, f"{what}: {m['name']!r} gave {hit} {why!r}, not {want!r}")
    return why


def refuse(fn, m, store, what, has=""):
    """A refusal: the ruling keeps m out, for the reason that contains has."""
    COUNT["refusals"] += 1
    hit, why = fn(m, store)
    ok(not hit and why.startswith("OUT") and has in why, f"refusal ({what}): {m['name']!r} gave {hit} {why!r}")
    return why


@contextlib.contextmanager
def patched(name, value):
    """rsi10_rules.<name> replaced in-process (synthetic evidence), restored after."""
    old = getattr(R, name)
    setattr(R, name, value)
    try:
        yield
    finally:
        setattr(R, name, old)


# ---------------------------------------------------------------- C1
def part_c1(A, B, f1, f2):
    name = R.PLACE
    t, c1, c1b = f1["cls"][name][0], R.make_c1(A), R.make_c1(B.A1)
    line = {"system": "IN_VITRO_CELL_LINE", "region": None}
    cases = (("Chinese hamster ovary (CHO) cells", "CELL_LINE", dict(line, preparation="CHO")),
             ("living HEK-293T cells", "CELL_LINE", dict(line, preparation="HEK293T")),
             ("cultured PC-12 cells", "CELL_LINE", dict(line, preparation="PC12")),
             ("SH-SY5Y neuroblastoma cells", "CELL_LINE", dict(line, preparation="SH-SY5Y")),
             ("primary midbrain cell cultures", "CULTURE",
              {"system": "PRIMARY_CULTURE", "preparation": "primary midbrain cell cultures", "region": None}),
             ("striatopallidal axon terminals", "COMPARTMENT", {"compartment": "axon terminal", "region": None}),
             ("axons and nerve terminals", "COMPARTMENT", {"compartment": "axon + terminal", "region": None}),
             ("postsynaptic densities", "COMPARTMENT", {"compartment": "postsynaptic", "region": None}),
             ("pyramidal and dentate granule cells in the hippocampus", "CELL_IN_REGION",
              {"cell_population": "pyramidal and dentate granule cells", "region": "hippocampus"}))
    for text, cls, fields in cases:
        m = mk(t, text)
        admit(c1, m, f1["store"], "ADMIT " + cls + " -> ", "C1 " + cls)
        ok(R.c1_fields(A, text) == (cls, fields), f"C1 fields: {text!r} gave {R.c1_fields(A, text)}, not {(cls, fields)}")
        ok(c1b(m, f2["store"]) == c1(m, f1["store"]), f"C1: blocked-2's ruling differs from blocked-1's on {text!r}")
    for text in ("SH-SY5Y cells in the striatum", "HEK293 cells in the nucleus accumbens", "CHO cells in the dorsal striatum"):
        COUNT["refusals"] += 1  # a cell line given a region: the line is kept, the region never set
        cls, fields = R.c1_fields(A, text)
        ok(cls == "CELL_LINE" and fields["region"] is None and set(fields) == {"system", "preparation", "region"},
           f"refusal (a cell line given a region): {text!r} gave {cls} {fields}")
    for text in ("dorsal striatum", "nucleus accumbens shell"):
        refuse(c1, mk(t, text), f1["store"], "C1: not an in-vitro, compartment or cell-in-region place", "OUT no in-vitro")


# ---------------------------------------------------------------- C2
def part_c2(A, f1, fams):
    s = f1["store"]
    t = next(m for m in f1["cls"]["COMPLEX_FORM"] if m["kind"] in A.COMPLEX_KINDS)
    c2, audit_rule = R.make_c2(A, fams), A.RULES["COMPLEX_FORM"][0]
    labels = lambda m: sorted(A.short(s, i) for i in R.c2_audit(A, m, s)[2])  # noqa: E731
    for text, exp, want, members in (("D1/D2", None, "ADMIT GROUP{", ["DRD1", "DRD2"]),
                                     ("D(2/3)", None, "ADMIT GROUP{", ["DRD2", "DRD3"]),
                                     ("5-HT1A/1B receptors", None, "ADMIT GROUP{", ["HTR1A", "HTR1B"]),
                                     ("A2AR-D2R heteromers", "A2AR-D2 receptors heteromers", "ADMIT COMPLEX{",
                                      ["ADORA2A", "DRD2"])):
        m = mk(t, text, exp)
        admit(c2, m, s, want, "C2")
        ok(labels(m) == members, f"C2 members: {text!r} gave {labels(m)}, not {members}")
    # the family id applies to a GROUP only; a COMPLEX keeps its members (D-077 b). A fixture family {DRD1, DRD2}:
    mem = R.c2_audit(A, mk(t, "D1/D2"), s)[2]
    c2f = R.make_c2(A, dict(fams, **{"fam:FPLX:RSI10_FIXTURE": {R6.acc(i) for i in mem}}))
    admit(c2f, mk(t, "D1/D2"), s, "ADMIT FAMILY fam:FPLX:RSI10_FIXTURE {", "C2 a GROUP equal to one family")
    admit(c2f, mk(t, "D1/D2 heteromers"), s, "ADMIT COMPLEX{", "C2 a COMPLEX keeps its members (D-077 b)")
    ok(not R6.family_for({R6.acc(i) for i in mem}, fams), "C2: a real family equals {DRD1, DRD2}; the fixture is not synthetic")
    # refusals
    m = mk(t, "A2AR-D2R", "A2AR-D2 receptors")
    ok(audit_rule(m, s)[0], "C2 hyphen: the audit's own rule does not admit 'A2AR-D2R', so the refusal is not the ruling's")
    refuse(c2, m, s, "a hyphen form without a complex word", "hyphen form with no complex word")
    m = mk(t, "A2AR-CB1R", "A2A receptor-CB1 receptor")
    ok(audit_rule(m, s)[0], "C2 hyphen: the audit's own rule does not admit 'A2AR-CB1R', so the refusal is not the ruling's")
    refuse(c2, m, s, "a hyphen form without a complex word", "hyphen form with no complex word")
    refuse(c2, mk(t, "D1/D2 signalling cascade"), s, "a cascade", "cascade or process")
    refuse(c2, mk(t, "D1/D2 ratio"), s, "a ratio", "cascade or process")
    refuse(c2, mk(t, "D1/D2 neurons", kind="CELL_POPULATION"), s, "a cell population", "OUT kind CELL_POPULATION")


# ---------------------------------------------------------------- C4
def part_c4(A, B, f1, f2):
    s1, s2 = f1["store"], f2["store"]
    t1 = f1["cls"]["REGISTERED_CLASS:GENOTYPE_OR_STRAIN"][0]
    t2 = [m for _, m, _ in B.members(f2["inp"], "REGISTERED_CLASS:LOSS_OF_FUNCTION")][0]
    c4 = R.make_c4(A.GENO_FILLER | B.LOF_FILLER)
    g = lambda lab: "ADMIT GENOTYPE{" + lab + " loss of function}"  # noqa: E731
    for tm, s, text, exp, want in ((t1, s1, "D3R-deficient mice", "D3 receptor-deficient mice", g("DRD3")),
                                   (t1, s1, "mice lacking D(2) receptors", None, g("DRD2")),
                                   (t1, s1, "D(2) receptor-deficient mice", None, g("DRD2")),
                                   (t2, s2, "D3R knockout", "D3 dopamine receptor knockout", g("DRD3")),
                                   (t2, s2, "Genetic deletion of PDE10A", "Genetic deletion of Phosphodiesterase 10A",
                                    g("PDE10A")),
                                   (t2, s2, "genetic inactivation of A2ARs", "genetic inactivation of A2A receptors",
                                    g("ADORA2A")),
                                   (t2, s2, "conditional inactivation of A2ARs", "conditional inactivation of A2A receptors",
                                    g("ADORA2A"))):
        admit(c4, mk(tm, text, exp), s, want, "C4")
    admit(c4, mk(t2, "striatal D3R knockout", "striatal D3 dopamine receptor knockout"), s2,
          g("DRD3") + " (cell-type note: striatal", "C4 a cell-type qualifier kept as a note")
    # refusals
    for tm, s in ((t1, s1), (t2, s2)):
        refuse(c4, mk(tm, "D2R knock-in mice", "D2 receptor knock-in mice"), s, "a knock-in", "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "DAT knockin"), s, "a knock-in", "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "D2R mutant mice", "D2 receptor mutant mice"), s, "'mutant'", "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "ci3 mutant rats"), s, "'mutant'", "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "D1R transgenic mice", "D1 receptor transgenic mice"), s, "a transgenic line",
               "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "A(2A)R inactivation", "A(2A) adenosine receptor)R inactivation"), s,
               "a pharmacological 'inactivation'", "'inactivation' with no genetic or conditional")
        refuse(c4, mk(tm, "inactivation of A2ARs", "inactivation of A2A receptors"), s, "a pharmacological 'inactivation'",
               "'inactivation' with no genetic or conditional")
        refuse(c4, mk(tm, "delta-lacking GABAA receptors"), s, "'<subunit>-lacking <receptor>'", "subunit composition")
        refuse(c4, mk(tm, "ERK/MAPK deletion"), s, "a two-gene form", "two genes named")
        refuse(c4, mk(tm, "ChIs from Rhes knockout mice",
                      "cholinergic interneurons from Ras homolog enriched in striatum knockout mice"), s,
               "'X from <genotype>'", "a cell population of a genotype")
        refuse(c4, mk(tm, "Zzx7 knockout mice"), s, "a gene not in the store", "no store/rsi4 gene")
    # D-079 (a): the Q-allele alternative is anchored (Hdh-prefixed or standalone, case-sensitive), so a gene symbol with
    # q + digit (KCNQ1-5) is no longer read as a knock-in line; a Huntingtin Q-allele still is
    for tm, s in ((t1, s1), (t2, s2)):
        refuse(c4, mk(tm, "HdhQ200/200 mice"), s, "an Hdh Q-allele", "knock-in, mutant or transgenic")
        refuse(c4, mk(tm, "Q175 mice"), s, "a standalone Q-allele", "knock-in, mutant or transgenic")
        ok("knock-in, mutant or transgenic" not in c4(mk(tm, "Kcnq2 knockout mice"), s)[1],
           "C4 'Kcnq2 knockout mice' must not be refused as a knock-in line (D-079 (a))")
    q_only, word = re.compile(r"Q\d+(?:/\d+)?", re.I), re.compile(r"\b(?:knock-?ins?|mutants?|transgenic|Tg)\b", re.I)
    rows = list(f1["cls"]["REGISTERED_CLASS:GENOTYPE_OR_STRAIN"]) + [
        m for _, m, _ in B.members(f2["inp"], "REGISTERED_CLASS:LOSS_OF_FUNCTION")]
    texts = lambda m: [x for x in (m["name"], m.get("expanded")) if x]  # noqa: E731
    hit = sorted({m["name"] for m in rows if any(q_only.search(x) for x in texts(m)) and not any(word.search(x) for x in texts(m))})
    why = c4(mk(t2, "Kcnq2 knockout mice"), s2)[1]
    NOTES.append(f"C4 (D-079 (a), Q-allele anchored): 'Kcnq2 knockout mice' -> {why!r}; rows of this cycle with a "
                 f"q + digit and no knock-in/mutant/transgenic word: {len(hit)} {hit}")


# ---------------------------------------------------------------- C6
def part_c6(A, f1):
    s = f1["store"]
    t = f1["cls"]["REGISTERED_CLASS:MIXTURE"][0]
    c6 = R.make_c6(A)
    admit(c6, mk(t, "CPA and CGS 21680"), s, "ADMIT COMBINATION{CGS-21680,N6-CYCLOPENTYLADENOSINE}", "C6")
    admit(c6, mk(t, "Co-administration of MP-10 and haloperidol"), s, "ADMIT COMBINATION{HALOPERIDOL,MARDEPODECT}", "C6")
    for text, lab, field in (("(+/-)-sulpiride", "SULPIRIDE", "chirality 0 (racemic mixture)"),
                             ("(+/-)-SKF 38393", "SKF-38393", "chirality -1 (unspecified) and no '@'")):
        m = mk(t, text)
        admit(c6, m, s, "ADMIT RACEMATE -> " + lab, "C6 racemate")
        rc = R.c6_racemate(A, m, s)
        ok(rc and rc[1] and rc[1].startswith(field) and rc[2] is None, f"C6 racemate field: {text!r} gave {rc}")
    # refusals
    for text in ("typical and atypical antipsychotics", "traditional and novel antipsychotics",
                 "Psychostimulants and other drugs of abuse"):
        refuse(c6, mk(t, text), s, "a drug class as a mixture")
    refuse(c6, mk(t, "either haloperidol or clozapine"), s, "alternatives")
    refuse(c6, mk(t, "haloperidol followed by clozapine"), s, "a sequence")
    refuse(c6, mk(t, "adenosine A1 and A2A receptor agonist combination"), s, "the word 'combination' (B7)")
    sul = mk(t, "(+/-)-sulpiride")
    for rec, has in (({"chirality": 1, "molecule_structures": {"canonical_smiles": "CCN1CCC[C@H]1CNC(=O)c1ccccc1"}},
                      "chirality 1 and stereo centres"),
                     ({"chirality": 2, "molecule_structures": {"canonical_smiles": "CCN1CCCC1CNC(=O)c1ccccc1"}},
                      "chirality 2"),
                     ({"chirality": -1, "molecule_structures": {"canonical_smiles": "CCN1CCC[C@@H]1CNC(=O)c1ccccc1"}},
                      "chirality -1 and stereo centres")):
        with patched("chembl_record", lambda i, rec=rec: (rec, "fixture")):
            refuse(c6, sul, s, "a racemate of a stereo-specific id", "OUT racemate of SULPIRIDE: chembl:CHEMBL26's cached "
                   "record has " + has)
    with patched("chembl_record", lambda i: (None, None)):
        refuse(c6, sul, s, "a racemate whose record is not cached (D-075)", "no cached ChEMBL record of chembl:CHEMBL26")


# ---------------------------------------------------------------- C7
def part_c7(B, f2):
    s = f2["store"]
    ms = [m for _, m, _ in B.members(f2["inp"], "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER")]
    c7 = R.make_c7(B)
    erk = first(ms, "ERK")
    for text, fam in (("ERK", "ERK"), ("ERKs", "ERK"), ("Rap1", "RAP1"),
                      ("extracellular signal-regulated kinase (ERK)", "ERK")):
        admit(c7, first(ms, text), s, "ADMIT FAMILY fam:FPLX:" + fam + " over ", "C7")
    ok(not R.c7_test(B, erk, s, need_recommended=True)[0], "C7: v1.1's recommended-name requirement admits 'ERK'")
    # refusals
    for text in ("PP1", "PP-1", "protein phosphatase 1 (PP1)"):
        refuse(c7, first(ms, text), s, "'PP1': two FamPlex candidates", "2 FamPlex families share the name")
    with patched("uniprot_record", lambda a: {"gene": "ERK", "recommended": None, "files": ["fixture"]}):
        refuse(c7, erk, s, "a non-member whose primary gene name is the mention", "through its primary gene name (ERK)")
    with patched("uniprot_record", lambda a: {"gene": "EPHB2", "recommended": "ERK", "files": ["fixture"]}):
        refuse(c7, first(ms, "ERKs"), s, "a non-member whose cached recommended name is the mention",
               "through its recommended name (ERK)")
    refuse(c7, dict(erk, cands=["fam:FPLX:ERK", "uniprot:P00000"]), s, "a non-member not cached (D-075)",
           "no cached UniProt record")
    refuse(c7, dict(erk, name="mitogen-activated widget (ERK)"), s, "a long form grounding elsewhere", "long form")
    refuse(c7, dict(erk, name="EPHB2"), s, "a mention that is not the family's name", "own id or store label")


# ---------------------------------------------------------------- radioligands (C3, C5 not in this cycle)
def part_radioligand(A, B, f1, f2, fams):
    s1, s2 = f1["store"], f2["store"]
    t2 = next(m for m in f1["cls"]["COMPLEX_FORM"] if m["kind"] in A.COMPLEX_KINDS)
    t4 = [m for _, m, _ in B.members(f2["inp"], "REGISTERED_CLASS:LOSS_OF_FUNCTION")][0]
    erk = first([m for _, m, _ in B.members(f2["inp"], "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER")], "ERK")
    fns = (("C1", R.make_c1(A), f1["cls"][R.PLACE][0], s1), ("C2", R.make_c2(A, fams), t2, s1),
           ("C4", R.make_c4(A.GENO_FILLER | B.LOF_FILLER), t4, s2),
           ("C6", R.make_c6(A), f1["cls"]["REGISTERED_CLASS:MIXTURE"][0], s1), ("C7", R.make_c7(B), erk, s2))
    for text in ("[3H]raclopride", "[11C]raclopride", "[3H]SCH23390 and [3H]raclopride", "[125I]iodosulpride",
                 "[3H]spiperone binding sites"):
        for ru, fn, t, s in fns:
            refuse(fn, mk(t, text), s, f"a radioligand under {ru}")
    ok(not [n for ns in R.TARGETS.values() for n in ns if "RADIOLIGAND" in n or "NOT_ROUTED" in n],
       "C3/C5: a radioligand or not-routed target is in TARGETS")
    ok(sorted(set(R.RULING.values())) == ["C1", "C2", "C4", "C6", "C7"], "C3/C5: a ruling other than C1, C2, C4, C6, C7")


# ---------------------------------------------------------------- regression guard
def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).digest()


def digest():
    """sha256 over store/, the registered tools (tools/*.py but rsi10_*) and REGISTERED (closed paths never opened)."""
    files = []
    for dp, dn, fn in os.walk(os.path.join(MM, "store")):
        dn.sort()
        files += [os.path.join(dp, f) for f in sorted(fn)]
    tools = os.path.join(MM, "tools")
    files += [os.path.join(tools, f) for f in sorted(os.listdir(tools)) if f.endswith(".py") and not f.startswith("rsi10_")]
    files += [os.path.join(MM, *r.split("/")) for r in REGISTERED]
    h = hashlib.sha256()
    n = 0
    for p in files:
        if G.closed(p):
            continue
        h.update(os.path.relpath(p, MM).replace(os.sep, "/").encode())
        h.update(sha(p))
        n += 1
    return h.hexdigest(), n


def part_regression(before, doc, bad):
    after = digest()
    ok(after == before, f"regression: store/, a registered tool or a registry file changed ({before[1]} -> {after[1]} files)")
    git = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", "store", "tools", "registry", "runs"],
                         cwd=MM, capture_output=True, text=True)
    other = [x for x in git.stdout.splitlines() if not OURS.search(x[3:].strip().strip('"'))]
    ok(git.returncode == 0 and not other, f"regression: git status lists files outside this cycle {other[:5]}")
    for b, fs in R.PINS.items():
        for f, want in fs.items():
            ok(R6.sha_file(R.AUDITS + b + "/" + f) == want, f"regression: {b}/{f} sha256 is not the pinned one")
    ok(not bad, f"regression: rsi10_rules self-checks failed {bad}")
    ok(all(r["counts_equal"] and r["section_equal"] for ts in doc["reproduction"].values() for r in ts.values()),
       "regression: an audit count no longer reproduces")
    with open(R.OUT, encoding="utf-8") as f:
        ok(f.read().replace("\r\n", "\n") == R.dump(doc), "regression: runs/RSI-10/t1a.json differs from a fresh build "
                                                           "(rsi10_rules.py --check)")
    return after[1]


# ---------------------------------------------------------------- firewall
def part_firewall():
    for p in list(G.P4_CLOSED_FILES) + [os.path.join(MM, "registry", n) for n in ("bridge-v1.json", "thresholds-v1.json")]:
        try:
            open(p, "rb").close()
            FAILS.append("firewall: opened " + os.path.relpath(p, MM))
        except PermissionError:
            pass
        except OSError:
            FAILS.append("firewall: not refused (missing) " + os.path.relpath(p, MM))
    for m in G.P4_CLOSED_MODULES:
        try:
            __import__("panel." + m)
            FAILS.append("firewall: imported panel." + m)
        except PermissionError:
            pass
    for what, fn in (("lookup", lambda: socket.getaddrinfo("rest.uniprot.org", 443)),
                     ("url", lambda: urllib.request.urlopen("https://rest.uniprot.org/uniprotkb/P29323.json", timeout=1))):
        try:
            fn()
            FAILS.append("firewall: network %s allowed" % what)
        except PermissionError:
            pass
    for f in ("rsi10_rules.py", "rsi10_yields.py"):
        with open(os.path.join(HERE, f), encoding="utf-8") as fh:
            src = fh.read()
        ok(not [n for n in CLOSED_NAMES if n in src] and not re.search(r"\bpanel\b", src), f"firewall: {f} names a closed file")
    ok(getattr(R.build, "rsi5_scoped", False), "D-035: rsi10_rules.build runs unscoped")


def _audit(event, args):
    if OPENED["on"] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        OPENED["paths"].add(os.fsdecode(args[0]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with R6.rsi5_scope():
        _main()


def _main():
    sys.addaudithook(_audit)
    part_firewall()
    before = digest()
    OPENED["on"] = True
    A, _ = R.audit("blocked-1")
    B, _ = R.audit("blocked-2")
    f1, f2 = R.frame_b1(A), R.frame_b2(B)
    fams = R6.fplx_member_sets(R6.entities()[1])
    part_c1(A, B, f1, f2)
    part_c2(A, f1, fams)
    part_c4(A, B, f1, f2)
    part_c6(A, f1)
    part_c7(B, f2)
    part_radioligand(A, B, f1, f2, fams)
    doc, bad = R.build()
    OPENED["on"] = False
    shut = sorted(p for p in OPENED["paths"] if G.closed(p) or any(
        n.replace("\\", "/").lower() in p.replace("\\", "/").lower() for n in CLOSED_NAMES))
    ok(not shut, "firewall: the fixtures or the build opened %r" % shut[:5])
    n = part_regression(before, doc, bad)
    print("fixtures %d, refusals %d; opened during the fixtures and the build: %d paths; regression digest over %d files"
          % (COUNT["fixtures"], COUNT["refusals"], len(OPENED["paths"]), n))
    for x in NOTES:
        print("NOTE " + x)
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
