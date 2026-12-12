"""RSI-7b T1b self-test (HANDOFF-2026-10-14c §6 T1b step 2): each list class used, a subregion-only
case not flagged (D-038), a named subtype still flagged, the no-subtype-terms generator rule, the
firewall including the wordlists file, and the regression guard over the registered stores.
Network closed (rsi4_guard, no urls, from rsi6_rules; rsi5_guard by rsi6_rules.rsi5_scope, D-035).

    py -B discovery/mechmap/tools/rsi7b_selftest.py   -> PASS or FAIL with the failed items

The words below are the test's fixtures; tools/rsi7b_rules.py must name none of the subtype words
(no_table), while registry/p5-wordlists-v1.json carries the sanctioned word-class terms.
"""
import hashlib
import os
import re
import socket
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi7b_rules as RB  # noqa: E402  (imports rsi7_rules -> rsi6_rules: rsi4_guard with no url)
import rsi7_rules as R7  # noqa: E402
import rsi6_rules as R6  # noqa: E402
import rsi5_guard as G  # noqa: E402

R7B = RB
MM = R6.MM
FAILS = []
CLOSED_NAMES = ("controls-v1", "c-facts-", "cutoffs-v1", "heldout-rule-v1", "newdrugs-", "nulls-v1", "thresholds-v1",
                "runs/P5O/", "runs/P5N/vb.json", "runs/P6/", "runs\\p6\\", "Downloads", "bridge-v1", "gate-v2",
                "seats-v2", "registry/prompts/", "affinity-v1", "engagement/drugs.json")
SUBTYPE_WORDS = ("striatopallidal", "striatonigral", "nigrostriatal", "direct", "indirect", "pathway", "enkephalin",
                 "encephalin", "ppenk", "adora2a", "a2a", "d1", "d2", "d1r", "d2r", "patch", "patchy", "matrix",
                 "striosome", "parvalbumin", "cholinergic", "interneuron", "astrocytes", "aldh1a1", "lesion",
                 "denervated", "depleted", "parkinsonian", "hydroxydopamine", "dyskinesia", "fos", "traped",
                 "gabaergic", "tans", "chis", "imsns", "msn", "dspn", "ispn")
MSN, NEURON_DA, INTERNEURON = "CL:1001474", "CL:0000700", "CL:0000099"
NAC, STRIATUM, GPE = "UBERON:0001882", "UBERON:0002435", "UBERON:0002476"


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def cw3(mention, ids, region=None, ctx=None):
    return RB.content_words_v3(mention, ids, region, "", ctx)


def part_abbreviation():
    ok(cw3("Acc neurons", ["CL:0000540"]) == [], "abbrev: 'Acc' not covered by the list")
    ok(cw3("PPTg", [GPE]) == [], "abbrev: 'PPTg' not covered")
    ok(cw3("substantia nigra pars compacta neurons", [INTERNEURON]) == [], "abbrev: a registered name still covers")
    ok(cw3("ZZZ neurons", [INTERNEURON]) == ["zzz"], "abbrev: an unknown token still survives")


def part_subregion():
    ok(cw3("DMS", [STRIATUM]) == [], "subregion: the DMS place short form not covered (D-038)")
    ok(cw3("DMS neurons", [MSN]) == [], "subregion: the DMS cell qualifier not covered (D-038)")
    ok(cw3("ventrolateral striatum (VLS)", [STRIATUM]) == [], "subregion: a positional qualifier not covered")
    ok(cw3("nucleus accumbens medial shell (NAc MSh) neurons", [INTERNEURON]) == [],
       "subregion: the medial-shell short form not covered")


def part_phrasing():
    ok(cw3("spontaneously active dopamine neurons", [NEURON_DA]) == [], "phrasing: the state phrase not covered")
    ok(cw3("control striatum", [STRIATUM]) == [], "phrasing: 'control' not covered")
    ok(cw3("synaptic inputs to STN neurons", ["CL:0000540"]) == [], "phrasing/compartment: the inputs phrase not covered")
    ok(cw3("transient inactivation of MSNs", [MSN]) == [], "phrasing: the manipulation words not covered")
    ok(cw3("rat brain", [STRIATUM]) == [], "species/tissue: 'rat brain' not covered")
    ok(cw3("ipsilateral SNr", [STRIATUM]) == [], "side: 'ipsilateral' not covered")
    ok(cw3("CA-3", [STRIATUM]) == ["3"], "spelling: 'ca' covered, the digit survives")


def part_conjunction():
    ok(cw3("dorsolateral and ventromedial GPe", [GPE]) == [], "conj: two subregion terms around 'and' covered")
    ok(cw3("soma and dendrites of the striatopallidal neuron", [MSN]) == ["striatopallidal"],
       "conj: two compartment terms around 'and' covered; the marker word survives")
    ok(cw3("dorsal and ventral striatum", [NAC]) == ["and"], "conj: 'and' survives across region conjuncts")
    ok(cw3("nAc and DMS", [NAC]) == ["and"], "conj: 'and' survives across classes (abbr/subregion)")
    ok(cw3("left or right nucleus accumbens (NA)", [NAC]) == [], "conj: two side terms around 'or' covered")


def part_context_and_hyphen():
    ok(cw3("MSNs", [INTERNEURON], None, MSN) == [],
       "context: the row's context cell_population joins the cell check")
    ok(cw3("MSNs", [INTERNEURON]) == ["msns"], "context: without the context field it still survives")
    got = cw3("nigral-striatal dopamine neurons", [NEURON_DA])
    ok(got == ["nigral-striatal"], f"hyphen: a compound of two region words survives (got {got})")
    ok(cw3("caudate-putamen medium spiny neurons", [MSN, "UBERON:0005383"]) == [],
       "hyphen: a compound that is a registered name's own form does not survive")


def part_named_flagged():
    for mention, ids, want in (("D1 receptor-expressing medium spiny neurons", [MSN], "d1"),
                               ("striatopallidal neurons", [MSN], "striatopallidal"),
                               ("striatal patch neurons", [MSN], "patch"),
                               ("GABAergic medium spiny neurons", [MSN], "gabaergic"),
                               ("nigrostriatal dopamine neurons", [NEURON_DA], "nigrostriatal")):
        ok(want in cw3(mention, ids), f"named: '{want}' in '{mention}' not flagged")
    s = {"subject": {"name": "D2 MSNs", "place": None}, "object": {"name": "GABA", "place": None}}
    r = {"subject": {"id": MSN}, "object": {"id": "chebi:16865"}, "context": {"region": STRIATUM}}
    got = [d for d in scan_row(s, r)]
    ok(any(d["content_words"] == ["d2"] for d in got), "named: a row with a D2 MSN end not flagged by v2.0")


def scan_row(s, r):
    """The per-row scan of rsi7b_rules.run3 for one toy row."""
    ctx = r.get("context") or {}
    out = []
    for role in R6.ROLES:
        e = s.get(role.lower())
        e = e if isinstance(e, dict) else {"name": e}
        i = str(R6._field(r.get(role.lower()), "id") or "")
        if not i:
            continue
        parts = i[4:].split("|") if i.startswith("var:") else []
        checks = []
        if R6.end_entity(i).startswith("CL:"):
            checks.append(("cell", e.get("name"), [R6.end_entity(i)]))
        if R6.nonnull(e.get("place")):
            checks.append(("place", e.get("place"),
                           parts[1:2] if len(parts) > 2 else [x for x in (ctx.get("cell_population"), ctx.get("region")) if x]))
        for kind, text, ids in checks:
            w = RB.content_words_v3(text, ids, ctx.get("region"), "", ctx.get("cell_population"))
            if w:
                out.append({"role": role, "mention_kind": kind, "mention": str(text), "content_words": w})
    return out


def part_no_subtype_terms():
    RB.load_wordlists()
    import rsi7b_wordlists as W
    fails, _seen = W.validate_entries()
    ok(not fails, "generator: the wordlists validator rejected the lists: %r" % fails[:4])
    src = open(os.path.join(HERE, "rsi7b_rules.py"), encoding="utf-8").read().lower()
    hit = [w for w in SUBTYPE_WORDS if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", src)]
    ok(not hit, "no table: rsi7b_rules.py names subtype words %r" % hit)
    reg = json.load(open(RB.WORDLISTS, encoding="utf-8"))
    bad = [e["term"] for e in reg["entries"] if e["term"] in SUBTYPE_WORDS]
    ok(not bad, "no table: the registry lists a subtype word %r" % bad)


def part_firewall():
    for p in list(G.P4_CLOSED_FILES) + [os.path.join(MM, "registry", n) for n in ("bridge-v1.json", "thresholds-v1.json")]:
        try:
            open(p, "rb").close()
            FAILS.append("firewall: opened " + os.path.relpath(p, MM))
        except PermissionError as e:
            ok("RSI5_GUARD" in str(e) or ("RSI4_GUARD" in str(e) and p not in G.P4_CLOSED_FILES),
               "firewall: wrong refusal " + p)
        except OSError:
            FAILS.append("firewall: not refused (missing) " + os.path.relpath(p, MM))
    for p in (RB.WORDLISTS, RB.HOLDOUT):
        try:
            open(p, "rb").close()
        except PermissionError:
            FAILS.append("firewall: the registered file is refused: " + os.path.relpath(p, MM))
    for what, fn in (("lookup", lambda: socket.getaddrinfo("www.ebi.ac.uk", 443)),
                     ("url", lambda: urllib.request.urlopen("https://www.ebi.ac.uk/", timeout=1))):
        try:
            fn()
            FAILS.append("firewall: network %s allowed" % what)
        except PermissionError:
            pass
    src = open(os.path.join(HERE, "rsi7b_rules.py"), encoding="utf-8").read()
    ok(not [n for n in CLOSED_NAMES if n in src] and "panel" not in src, "firewall: rsi7b_rules.py names a closed file")


def digest(roots):
    h = hashlib.sha256()
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn.sort()
            for f in sorted(fn):
                with open(os.path.join(dp, f), "rb") as fh:
                    h.update(f.encode() + hashlib.sha256(fh.read()).digest())
    return h.hexdigest()


def part_run():
    stores = [os.path.join(MM, "store", s) for s in ("rsi6", "rsi4", "rsi3", "rsi1", "r1cov", "r1cg")]
    before = digest(stores)
    rows, paren, drop, unjoined = RB.run3()
    val, met, paren, drop = RB.validate(rows, paren, drop, unjoined, {"generator": RB.VERSION})
    ok(digest(stores) == before, "regression: a store changed during the run")
    ok(not val["flagged_outside_rsi6_refusals"], "run: v2.0 flagged a statement RSI-6 did not refuse")
    ok(val["R-SUBTYPE-PAREN"]["same"], "run: R-SUBTYPE-PAREN differs from the audit's case")
    t = val["targets"]
    print("validation: flagged %d, TP %d, FP %d (share %.4f); named %d/91, subset %d/11, other %d/17, "
          "subregion flags %d; holdout TP %d FP %d share %.4f FN %d; met %s"
          % (t["full"]["flagged_statements"], t["full"]["true_positives"], t["full"]["false_positives"],
             t["full"]["false_positive_share"], t["full"]["named_caught"], t["full"]["subset_caught"],
             t["full"]["other_caught"], t["full"]["subregion_only_flags"], t["holdout"]["true_positives"],
             t["holdout"]["false_positives"], t["holdout"]["false_positive_share"],
             t["holdout"]["false_negatives"], met))


import json  # noqa: E402


def main():
    with R6.rsi5_scope():
        part_firewall()
        RB.load_wordlists()
        part_abbreviation()
        part_subregion()
        part_phrasing()
        part_conjunction()
        part_context_and_hyphen()
        part_named_flagged()
        part_no_subtype_terms()
        part_run()
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
