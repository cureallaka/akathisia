"""RSI-7 T1 self-test (HANDOFF-2026-10-14b §7 T1 step 2): tools/rsi7_rules.py's four foldings, a subregion-only case not
flagged, named subtypes flagged, v2 within RSI-6's refusals, no word table in the rules, the regression guard and the
firewall. Network closed (rsi4_guard, no urls, from rsi6_rules; rsi5_guard by rsi6_rules.rsi5_scope, D-035).

    py -B discovery/mechmap/tools/rsi7_selftest.py   -> PASS or FAIL with the failed items

The words below are the test's fixtures; tools/rsi7_rules.py must name none of the subtype words (part_no_table).
"""
import hashlib
import os
import re
import socket
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi7_rules as R7  # noqa: E402  (imports rsi6_rules: rsi4_guard with no url; rsi5_guard by scope)
import rsi5_guard as G  # noqa: E402

R6 = R7.R6
MM = R7.MM
FAILS = []
CLOSED_NAMES = ("controls-v1", "c-facts-", "cutoffs-v1", "heldout-rule-v1", "newdrugs-", "nulls-v1", "thresholds-v1",
                "runs/P5O/", "runs/P5N/vb.json", "runs/P6/", "runs\\p6\\", "Downloads", "bridge-v1", "gate-v2",
                "seats-v2", "registry/prompts/", "affinity-v1", "engagement/drugs.json")
# subtype words (the audit's named classes and subsets) the rules may never name
SUBTYPE_WORDS = ("striatopallidal", "striatonigral", "nigrostriatal", "direct", "indirect", "pathway", "enkephalin",
                 "encephalin", "ppenk", "adora2a", "a2a", "d1", "d2", "d1r", "d2r", "patch", "patchy", "matrix",
                 "striosome", "parvalbumin", "cholinergic", "interneuron", "astrocytes", "aldh1a1", "lesion",
                 "denervated", "depleted", "parkinsonian", "hydroxydopamine", "dyskinesia", "fos", "traped")
MSN, NEURON_DA, INTERNEURON = "CL:1001474", "CL:0000700", "CL:0000099"
NAC, STRIATUM = "UBERON:0001882", "UBERON:0002435"


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def part_abbreviation():
    ok("vta" in R7.defined_abbrevs("ventral tegmental area (VTA) neurons"), "abbrev: long form (SF) not folded")
    ok("vta" in R7.defined_abbrevs("VTA (ventral tegmental area)"), "abbrev: SF (long form) not folded")
    ok(not R7.defined_abbrevs("iSPNs and TANs (i.e., D2 cells)"), "abbrev: a gloss read as a definition")
    ok(not R7.defined_abbrevs("striatum (XQZ)"), "abbrev: an unmatched bracket read as a definition")
    ok(R7.content_words_v2("parvalbumin (PV) interneurons", [INTERNEURON]) == ["parvalbumin"],
       "abbrev: a defined short form must fold, its long form still judged")
    ok(R7.content_words_v2("MSN", [MSN]) == [], "abbrev: a registered name of the id must count (RSI-6)")


def part_morphology():
    for a, b in (("striatal", "striatum"), ("neurones", "neurons"), ("pallidal", "pallidus"), ("cortical", "cortex"),
                 ("hippocampal", "hippocampus"), ("interneurons", "interneuron")):
        ok(R7.share_stem(a, b) and R7.share_stem(b, a), f"stem: {a} ~ {b} not folded")
    for a, b in (("striatopallidal", "striatum"), ("striatonigral", "striatal"), ("nigrostriatal", "nigra"),
                 ("dorsomedial", "dorsal"), ("interneuron", "internal"), ("striosome", "striatum"), ("patch", "pathway"),
                 ("d1", "d2")):
        ok(not R7.share_stem(a, b), f"stem: {a} ~ {b} folded")
    ok(R7.content_words_v2("striatal medium spiny neurones", [MSN]) == [], "stem: adjective and spelling not folded")


def part_label_source():
    ok(INTERNEURON not in R6.slice_names(), "label: the fixture id is in r3-slice-v1 (pick another)")
    ok("interneurons" in R6.content_words("interneurons", [INTERNEURON]), "label: RSI-6 already had the label")
    ok(R7.content_words_v2("interneurons", [INTERNEURON]) == [], "label: an id outside r3-slice lacks its own label")


def part_region_words():
    # D-038: subregion-only is not flagged; a region is not a subtype
    ok(R7.content_words_v2("dorsal striatum medium spiny neurons", [MSN]) == [], "region: subregion-only flagged")
    ok(R7.content_words_v2("nucleus accumbens shell", [NAC], NAC) == [], "region: accumbens shell flagged")
    ok(R7.content_words_v2("STN neurons", ["CL:0000540"]) == [], "region: a registered region abbreviation counted")
    ok(R7.content_words_v2("substantia nigra", [STRIATUM]) == [], "region: a whole region counted as a subtype")
    ok(not {"striatopallidal", "dopaminergic", "msn"} & R7.region_words(), "region: a cell name read as a region word")


def part_named_flagged():
    for mention, ids, want in (("D1 receptor-expressing medium spiny neurons", [MSN], "d1"),
                               ("striatopallidal neurons", [MSN], "striatopallidal"),
                               ("striatal patch neurons", [MSN], "patch"),
                               ("parvalbumin interneurons", [INTERNEURON], "parvalbumin"),
                               ("dopamine-denervated striatal neurons", [MSN], "denervated"),
                               ("nigrostriatal dopamine neurons", [NEURON_DA], "nigrostriatal")):
        ok(want in R7.content_words_v2(mention, ids), f"named: '{want}' in '{mention}' not flagged")
    s = {"subject": {"name": "D2 MSNs", "place": None}, "object": {"name": "GABA", "place": None}}
    r = {"subject": {"id": MSN}, "object": {"id": "chebi:16865"}, "context": {"region": STRIATUM}}
    got = R7.subtype_drops_v2(s, r)
    ok([x["content_words"] for x in got] == [["d2"]], "named: a row with a D2 MSN end not flagged by v2")
    ok(all(set(x["content_words"]) <= set(x["content_words_v1"]) for x in got), "v2 flagged a word RSI-6 did not")
    r2 = dict(r, context={"region": STRIATUM})
    ok(R7.subtype_drops_v2({"subject": {"name": "striatal MSNs"}, "object": {"name": "GABA"}}, r2) == [],
       "region: a striatal MSN end flagged")


def part_no_table():
    src = open(os.path.join(HERE, "rsi7_rules.py"), encoding="utf-8").read().lower()
    hit = [w for w in SUBTYPE_WORDS if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", src)]
    ok(not hit, "no table: rsi7_rules.py names subtype words %r" % hit)
    ok(not re.search(r"(?:frozenset|set|tuple)\(\(\s*\"[a-z]+\",\s*\"[a-z]+\"", src.split("non_content")[0]),
       "no table: rsi7_rules.py carries a literal word list")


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
    for m in G.P4_CLOSED_MODULES:
        try:
            __import__("panel." + m)
            FAILS.append("firewall: imported panel." + m)
        except PermissionError:
            pass
    for what, fn in (("lookup", lambda: socket.getaddrinfo("www.ebi.ac.uk", 443)),
                     ("url", lambda: urllib.request.urlopen("https://www.ebi.ac.uk/", timeout=1))):
        try:
            fn()
            FAILS.append("firewall: network %s allowed" % what)
        except PermissionError:
            pass
    src = open(os.path.join(HERE, "rsi7_rules.py"), encoding="utf-8").read()
    ok(not [n for n in CLOSED_NAMES if n in src] and "panel" not in src, "firewall: rsi7_rules.py names a closed file")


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
    rows, paren, drop, unjoined = R7.run()
    val, met = R7.validate(rows, paren, drop, unjoined)
    ok(digest(stores) == before, "regression: a store changed during the run")
    ok(not val["target"]["flagged_outside_rsi6_refusals"], "run: v2 flagged a statement RSI-6 did not refuse")
    ok(val["R-SUBTYPE-PAREN"]["same"], "run: R-SUBTYPE-PAREN differs from the audit's case")
    ok(met == val["target"]["met"] and (met or not os.path.exists(R7.REMOVALS)),
       "run: removals-t1.json exists while the P5 target is not met")
    print("validation: flagged %d, true positives %d, false positives %d (share %.4f), named %d/91, met %s"
          % (val["target"]["flagged_statements"], val["target"]["true_positives"], val["target"]["false_positives"],
             val["target"]["false_positive_share"], val["target"]["named_caught"], met))


def main():
    with R6.rsi5_scope():
        part_firewall()
        part_abbreviation()
        part_morphology()
        part_label_source()
        part_region_words()
        part_named_flagged()
        part_no_table()
        part_run()
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
