"""RSI-8 T2 self-test (HANDOFF-2026-10-16 §2 T2): the v2 delta terms used, the hyphen-concatenation
spelling rule, a named subtype still flagged, the R3 subregion exemption, the no-subtype validator
on the delta, the firewall including the v2 wordlists file, and the regression guard over the
registered stores. Network closed (rsi4_guard, no urls; rsi5_guard by rsi6_rules.rsi5_scope).

    py -B discovery/mechmap/tools/rsi7c_selftest.py   -> PASS or FAIL with the failed items
"""
import hashlib
import json
import os
import re
import socket
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi7c_rules as RC  # noqa: E402  (imports rsi7b_rules -> rsi7_rules -> rsi6_rules)
import rsi7b_rules as RB  # noqa: E402
import rsi7_rules as R7  # noqa: E402
import rsi6_rules as R6  # noqa: E402
import rsi5_guard as G  # noqa: E402
import rsi7c_wordlists as W2  # noqa: E402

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
NAC, STRIATUM, GPE, CA3 = "UBERON:0001882", "UBERON:0002435", "UBERON:0002476", "UBERON:0002248"


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def cw4(mention, ids, region=None, ctx=None):
    return RC.content_words_v4(mention, ids, region, "", ctx)


def part_v2_terms():
    ok(cw4("PPN neurons", [INTERNEURON]) == [], "v2: 'ppn' covered")
    ok(cw4("most striatal neurons", [MSN]) == [], "v2: 'most' covered")
    ok(cw4("co-cultured neurons", [INTERNEURON]) == [], "v2: the 'co' hyphen fragment covered")
    ok(cw4("cultured neurons", [INTERNEURON]) == [], "v2: 'cultured' covered")
    ok(cw4("isolated neurons", [INTERNEURON]) == [], "v2: 'isolated' covered")
    ok(cw4("mesencephalic neurons", [INTERNEURON]) == [], "v2: 'mesencephalic' covered")
    ok(cw4("synaptosomes from striatum", [STRIATUM]) == [], "v2: 'synaptosomes' covered")


def part_spelling_rule():
    got = cw4("CA-3", [CA3])
    ok(got == [], f"spelling: 'CA-3' covered when 'ca3' is a registered token (got {got})")
    ok(cw4("CA-3", [STRIATUM]) == [], "spelling: the rule reads the registered region names globally, as the region-words folding does")
    ok(cw4("ZZ-3", [STRIATUM]) == ["zz", "3"], "spelling: an unregistered compound's parts survive")


def part_named_flagged():
    for mention, ids, want in (("D1 receptor-expressing medium spiny neurons", [MSN], "d1"),
                               ("striatopallidal neurons", [MSN], "striatopallidal"),
                               ("GABAergic medium spiny neurons", [MSN], "gabaergic"),
                               ("striatal patch neurons", [MSN], "patch"),
                               ("nigrostriatal dopamine neurons", [NEURON_DA], "nigrostriatal")):
        ok(want in cw4(mention, ids), f"named: '{want}' in '{mention}' not flagged")
    ok(cw4("D2R neurons", [MSN]) == ["d2r"], "named: the 'd2r' marker survives (the W1 rule is unchanged)")


def part_r3_exemption():
    vocab = RC.residual_vocabulary()
    ok("d2r" in vocab and "gaba" in vocab, "R3: the residual vocabulary carries the marker survivors")
    ok(len(vocab) >= 20, "R3: the recorded residual vocabulary is substantial")


def part_no_subtype_terms():
    RC.load_v2()
    fails, _seen, _v1 = W2.validate_delta()
    ok(not fails, "generator: the v2 delta validator rejected the lists: %r" % fails[:4])
    src = open(os.path.join(HERE, "rsi7c_rules.py"), encoding="utf-8").read().lower()
    hit = [w for w in SUBTYPE_WORDS if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", src)]
    ok(not hit, "no table: rsi7c_rules.py names subtype words %r" % hit)
    reg = json.load(open(RC.V2_WORDLISTS, encoding="utf-8"))
    bad = [e["term"] for e in reg["entries"] if e["term"] in SUBTYPE_WORDS]
    ok(not bad, "no table: the v2 delta lists a subtype word %r" % bad)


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
    for p in (RC.V2_WORDLISTS, RC.HOLDOUT, RC.V1_VALIDATION_B):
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
    src = open(os.path.join(HERE, "rsi7c_rules.py"), encoding="utf-8").read()
    ok(not [n for n in CLOSED_NAMES if n in src] and "panel" not in src, "firewall: rsi7c_rules.py names a closed file")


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
    rows, paren, drop, unjoined = RC.run3()
    val, met, paren, drop = RC.validate(rows, paren, drop, unjoined, {"generator": RC.VERSION})
    ok(digest(stores) == before, "regression: a store changed during the run")
    ok(not val["flagged_outside_rsi6_refusals"], "run: v3 flagged a statement RSI-6 did not refuse")
    ok(val["R-SUBTYPE-PAREN"]["same"], "run: R-SUBTYPE-PAREN differs from the audit's case")
    t = val["targets"]
    print("validation: flagged %d, TP %d, FP %d (share %.4f); named %d/91, subset %d/11, other %d/17, "
          "subregion coverable %d (marker residual %d); holdout-v2 TP %d FP %d share %.4f FN %d; met %s"
          % (t["full"]["flagged_statements"], t["full"]["true_positives"], t["full"]["false_positives"],
             t["full"]["false_positive_share"], t["full"]["named_caught"], t["full"]["subset_caught"],
             t["full"]["other_caught"], t["full"]["subregion_only_flags_coverable"],
             t["full"]["subregion_only_flags_marker_residual"], t["holdout"]["true_positives"],
             t["holdout"]["false_positives"], t["holdout"]["false_positive_share"],
             t["holdout"]["false_negatives"], met))


def main():
    with R6.rsi5_scope():
        part_firewall()
        RC.load_v2()
        part_v2_terms()
        part_spelling_rule()
        part_named_flagged()
        part_r3_exemption()
        part_no_subtype_terms()
        part_firewall()
        part_run()
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
