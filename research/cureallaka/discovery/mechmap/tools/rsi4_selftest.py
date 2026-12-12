"""Self-test of resolution v6 (HANDOFF-2026-10-13d §7 T2 step 2): no network, no tracked file written.

    py -B discovery/mechmap/tools/rsi4_selftest.py [--fixtures-only]    # PASS or FAIL with the failing checks

Part A, fixtures (an in-memory ChEBI name index and bridge; every name, id and record is invented). SYNTHETIC cases:
the real bridge has neither (UniChem src1src7 gives each ChEBI id one ChEMBL id, and none of the 41 molecule records
fetched in T1 is a salt), so items 2 and 3 exist only as fixtures (orchestrator's notes for T2). Items: 1 a unique
bridge; 2 a ChEBI id whose ChEMBL ids have two parents (AMBIGUOUS); 3 a salt that maps to its parent, and two ChEMBL ids
with one parent; 4 a ChEBI id with no UniChem row; 5 a 3-character ChEBI synonym (SHORT_SYNONYM); 6 a stereo name
resolving only through its own ChEBI id; 7 Brief correction C3's classes, left unresolved; 8 the regression guard
(every outcome v4 or v5 decides, and every kind but DRUG, comes back unchanged; v6 with an empty bridge is v5).
Part B, real data (skipped with --fixtures-only): the loaded bridge classes store/rsi3's DRUG_VIA_CHEBI_ONLY hits as
runs/RSI-4/bridge.json counts them; tools/rsi3_store.py's build with v6 and an EMPTY bridge reproduces every file
`rsi3_store.py --check` compares, byte for byte; with the real bridge, every store/rsi3 statement key
(rsi1_store.key_of), its 109 candidates (42 RSI3 + 67 RSI1) included, is still admitted (P2, M3 = 0). Counts only.
"""
import collections
import json
import os
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_resolve as r6  # noqa: E402  (installs rsi3_guard and rsi4_guard, no host)

rs5, rs3s, r4s, rbr, rb = r6.rs5, r6.rs3s, r6.r4s, r6.rbr, r6.rb
FAILS = []


def ok(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        FAILS.append(what)


# ---------------------------------------------------------------- Part A: fixtures (all invented)
NAMES = {  # name -> ChEBI ids (the name index v5 looks up)
    "fixtudrine": {"chebi:2001"}, "fixtuplex": {"chebi:2002"}, "fixtudrine hydrochloride": {"chebi:2003"},
    "fixtudrine mesylate": {"chebi:2004"}, "fixtunone": {"chebi:2005"}, "FXZ": {"chebi:2006"},
    "(S)-fixtudrine": {"chebi:2007"}, "(R)-fixtudrine": {"chebi:2008"}, "fixtulost": {"chebi:2009"},
    "FXY": {"chebi:2010"}, "FXZ4": {"chebi:2011"}, "fixtumix": {"chebi:2012", "chebi:2013"}}
UNICHEM = {  # chebi:N -> chembl:CHEMBLn
    "chebi:2001": ["chembl:CHEMBL9001"], "chebi:2002": ["chembl:CHEMBL9002", "chembl:CHEMBL9003"],
    "chebi:2003": ["chembl:CHEMBL9004"], "chebi:2004": ["chembl:CHEMBL9001", "chembl:CHEMBL9007"],
    "chebi:2006": ["chembl:CHEMBL9005"], "chebi:2007": ["chembl:CHEMBL9006"], "chebi:2009": ["chembl:CHEMBL9999"],
    "chebi:2011": ["chembl:CHEMBL9008"], "chebi:2012": ["chembl:CHEMBL9009"], "chebi:2013": ["chembl:CHEMBL9010"]}
PARENT = {"CHEMBL9001": "CHEMBL9001", "CHEMBL9002": "CHEMBL9002", "CHEMBL9003": "CHEMBL9003",
          "CHEMBL9004": "CHEMBL9001", "CHEMBL9005": "CHEMBL9005", "CHEMBL9006": "CHEMBL9006",
          "CHEMBL9007": "CHEMBL9001", "CHEMBL9008": "CHEMBL9008", "CHEMBL9009": "CHEMBL9009",
          "CHEMBL9010": "CHEMBL9010"}  # CHEMBL9004 and CHEMBL9007 are salts of CHEMBL9001; CHEMBL9999 has no record


def fixture_bridge():
    return r6.Bridge(UNICHEM, {k: {"parent": p, "pref_name": None, "molecule_type": "Small molecule"}
                               for k, p in PARENT.items()})


def fake(cls, bridge):
    r = object.__new__(cls)
    r.memo, r.labels, r.v5_hits, r.modifiers = {}, {}, {}, []
    r.fam = types.SimpleNamespace(ents={}, kind_label=lambda eid: ("FAMILY", eid.split(":")[-1]))
    r.sources = rs5.Sources({"chebi": {rs5.rr.key(n): set(ids) for n, ids in NAMES.items()}})
    r.bridge = bridge
    return r


def part_a():
    r = fake(r6.Resolver6, fixture_bridge())
    OPEN = rb.Out("UNRESOLVED", cls="OTHER")

    def v6(name, kind="DRUG", o=None, ctx="A"):
        return r.after_v4(o or OPEN, name, kind, {}, ctx)

    def hit(name, kind="DRUG", ctx="A"):
        return r.v5_hits.get((ctx, name, kind)) or {}

    def unchanged(name, chebi):
        o, h = v6(name), hit(name)
        return ((o.state, o.id, o.cls) == ("UNRESOLVED", None, rs5.DRUG_CHEBI) and "bridge" not in h
                and h.get("sources") == ["chebi"] and h.get("cands") == chebi)

    o = v6("fixtudrine")
    ok((o.state, o.id, o.via) == ("RESOLVED", "chembl:CHEMBL9001", "RSI4_UNICHEM")
       and r.labels.get("chembl:CHEMBL9001") == {"kind": "DRUG", "label": "fixtudrine"}
       and {k: hit("fixtudrine").get(k) for k in ("sources", "bridge", "chebi", "cls")}
       == {"sources": ["chebi", "unichem"], "bridge": "UNIQUE_PARENT", "chebi": ["chebi:2001"], "cls": None},
       "1 unique bridge: chebi:2001 -> chembl:CHEMBL9001 via RSI4_UNICHEM, labelled by its key, hit replaced " + repr(o))
    o = v6("fixtuplex")
    ok(o.state == "AMBIGUOUS" and set(o.cands) == {"chembl:CHEMBL9002", "chembl:CHEMBL9003"} and o.via == "RSI4_UNICHEM"
       and hit("fixtuplex").get("bridge") == "SEVERAL_PARENTS" and "chembl:CHEMBL9002" not in r.labels,
       "2 SYNTHETIC two ChEMBL ids with two parents -> AMBIGUOUS, no label " + repr(o))
    o = v6("fixtudrine hydrochloride")
    ok((o.state, o.id) == ("RESOLVED", "chembl:CHEMBL9001") and hit("fixtudrine hydrochloride").get("bridge") == "UNIQUE_PARENT",
       "3 SYNTHETIC a salt (CHEMBL9004) resolves to its parent CHEMBL9001, never to the salt " + repr(o))
    o = v6("fixtudrine mesylate")
    ok((o.state, o.id) == ("RESOLVED", "chembl:CHEMBL9001"), "3 SYNTHETIC parent and salt ids collapse to one parent " + repr(o))
    ok(unchanged("fixtunone", ["chebi:2005"]) and r.bridge.classify(hit("fixtunone"))[0] == "NO_UNICHEM_ROW",
       "4 no UniChem row: v5's outcome and hit unchanged (DRUG_VIA_CHEBI_ONLY), classed NO_UNICHEM_ROW")
    o = v6("FXZ")
    ok((o.state, o.id, o.cls) == ("UNRESOLVED", None, "SHORT_SYNONYM")
       and hit("FXZ").get("without_rule") == {"state": "RESOLVED", "id": "chembl:CHEMBL9005"}
       and "chembl:CHEMBL9005" not in r.labels,
       "5 a 3-character ChEBI synonym the bridge would resolve -> SHORT_SYNONYM, without_rule kept, no label " + repr(o))
    ok(unchanged("FXY", ["chebi:2010"]) and r.bridge.classify(hit("FXY"))[:2] == ("SHORT_SYNONYM", "NO_UNICHEM_ROW"),
       "5 a 3-character key the bridge would not decide: v5's outcome unchanged, classed SHORT_SYNONYM as bridge.json")
    ok(v6("FXZ4").id == "chembl:CHEMBL9008", "5 a 4-character key still resolves")
    ok(rs5.rr.key("(S)-fixtudrine") != rs5.rr.key("fixtudrine"), "6 the stereo descriptor is part of the key")
    o = v6("(S)-fixtudrine")
    ok((o.state, o.id) == ("RESOLVED", "chembl:CHEMBL9006"), "6 a stereo name resolves through its own ChEBI id " + repr(o))
    ok(unchanged("(R)-fixtudrine", ["chebi:2008"]),
       "6 a stereo name whose own ChEBI id has no UniChem row stays DRUG_VIA_CHEBI_ONLY, never the racemate's CHEMBL9001")
    ok(v6("(S,S)-fixtudrine") is OPEN, "6 a stereo name ChEBI lacks is not looked up without its descriptor")
    ok(unchanged("fixtumix", ["chebi:2012", "chebi:2013"]) and r.bridge.classify(hit("fixtumix"))[0] == "SEVERAL_CHEBI",
       "7 C3 SEVERAL_CHEBI: unchanged (unresolved), counted by class")
    ok(unchanged("fixtulost", ["chebi:2009"]) and r.bridge.classify(hit("fixtulost"))[0] == "NO_CHEMBL_RECORD",
       "7 C3 NO_CHEMBL_RECORD: unchanged (unresolved), counted by class")
    # 8 the regression guard
    for o4 in (rb.Out("RESOLVED", "chembl:CHEMBL1", ["chembl:CHEMBL1"], "V1"),
               rb.Out("AMBIGUOUS", None, ["chembl:CHEMBL1", "chembl:CHEMBL2"], "V1"),
               rb.Out("UNRESOLVED", cls="MIXTURE"), rb.Out("UNRESOLVED", cls="LOOKUP_CAP"),
               rb.Out("UNRESOLVED", cls="LOOKUP_DEFERRED"), rb.Out("UNRESOLVED", cls="DRY_RUN")):
        ok(v6("fixtudrine", o=o4, ctx="G") is o4, "8 v4 %s %s returned unchanged" % (o4.state, o4.cls or o4.id))
    o = v6("fixtudrine", "SMALL_MOLECULE")
    ok((o.state, o.id, o.via) == ("RESOLVED", "chebi:2001", "RSI3_CHEBI") and "bridge" not in hit("fixtudrine", "SMALL_MOLECULE"),
       "8 a SMALL_MOLECULE keeps v5's chebi: resolution; only DRUG goes through the bridge")
    ok(r.after_v4(OPEN, "fixtudrine", "BEHAVIOUR_MEASURE", {}, "G") is OPEN, "8 an unrouted kind is returned unchanged")
    ok(v6("fixtudrine") is v6("fixtudrine"), "8 memoised per (name, kind, ctx)")
    v5r, e6 = fake(rs5.Resolver5, None), fake(r6.Resolver6, r6.Bridge())
    same = []
    for n in sorted(NAMES) + ["(S,S)-fixtudrine"]:
        for kind in ("DRUG", "SMALL_MOLECULE"):
            a, b = v5r.after_v4(OPEN, n, kind, {}, "E"), e6.after_v4(OPEN, n, kind, {}, "E")
            same.append((a.state, a.id, a.cls, sorted(a.cands or ()), a.via) == (b.state, b.id, b.cls, sorted(b.cands or ()), b.via))
    ok(all(same) and v5r.v5_hits == e6.v5_hits and v5r.labels == e6.labels,
       "8 v6 with an empty bridge = v5 on all %d fixture outcomes, hits and labels" % len(same))
    nb = fake(r6.Resolver6, None)
    ok(nb.after_v4(OPEN, "fixtudrine", "SMALL_MOLECULE", {}, "N").id == "chebi:2001", "8 no bridge is needed off the DRUG branch")
    try:
        nb.after_v4(OPEN, "fixtudrine", "DRUG", {}, "N")
        ok(False, "8 a DRUG hit with no bridge raises")
    except RuntimeError:
        ok(True, "8 a DRUG hit with no bridge raises")
    changed = collections.Counter((h.get("bridge") or "-", h["state"], h["cls"] or "-") for h in r.v5_hits.values())
    print("info A v6 hits (bridge, state, class):", json.dumps(sorted(changed.items())))
    part_a9()


# 9 R-STEREO-SHADOW (T3c ruling 1): its own fixture bridge, so items 1-8 keep the empty shadow
NAMES9 = {"FXAMP": {"chebi:2014"}, "(S)-FXAMP": {"chebi:2015"}, "fxself": {"chebi:2016"}, "fxshort": {"chebi:2018"},
          "FXQ": {"chebi:2019"}}
UNICHEM9 = {"chebi:2014": ["chembl:CHEMBL9011"], "chebi:2015": ["chembl:CHEMBL9012"], "chebi:2016": ["chembl:CHEMBL9013"],
            "chebi:2018": ["chembl:CHEMBL9014"], "chebi:2019": ["chembl:CHEMBL9015"]}
SHADOW9 = [("FXAMP", "chebi:2014"), ("(S)-FXAMP", "chebi:2015"), ("fxself", "chebi:2016"), ("L-fxself", "chebi:2016"),
           ("(R)-FXNEW", "chebi:2017"), ("(+)-fxshort", "chebi:2020"), ("(RS)-FXQ", "chebi:2021"),
           ("2-fxnot", "chebi:2022"), ("S-", "chebi:2023")]


def part_a9():
    sh = r6.shadow_of(SHADOW9)
    ok(sh == {"fxamp": {"chebi:2015"}, "fxself": {"chebi:2016"}, "fxnew": {"chebi:2017"}, "fxshort": {"chebi:2020"},
              "fxq": {"chebi:2021"}},
       "9 shadow_of removes one leading descriptor ((S)-, L-, (R)-, (+)-, (RS)-), never a locant, never to an empty key")
    ok(all(r6.STEREO_LEAD.match(n) for n in ("(±)-x", "(+/-)-x", "(--)-x", "(R,S)-x", "DL-x", "dl-x", "D-x", "R-x",
                                              "levo-x", "dextrox", "rac-x", "racemic x", "±x", "(−)-x", "(rs)-x"))
       and not any(r6.STEREO_LEAD.match(n) for n in ("N-x", "2-x", "(2S)-x", "(E)-x", "Lx", "D-2-x", "raclopride")),
       "9 STEREO_LEAD: the ruling's and STEREO_RX's leading forms, and no locant, (2S), (E) or bare letter")
    r = fake(r6.Resolver6, r6.Bridge(UNICHEM9, {"CHEMBL90%02d" % i: {"parent": "CHEMBL90%02d" % i, "pref_name": None,
                                                                      "molecule_type": "Small molecule"} for i in range(11, 16)}, sh))
    r.sources = rs5.Sources({"chebi": {rs5.rr.key(n): set(ids) for n, ids in NAMES9.items()}})

    def v6(name):
        return r.after_v4(rb.Out("UNRESOLVED", cls="OTHER"), name, "DRUG", {}, "S")
    o, h = v6("FXAMP"), r.v5_hits.get(("S", "FXAMP", "DRUG")) or {}
    ok((o.state, o.id, o.cls, list(o.cands), o.via) == ("AMBIGUOUS", None, "STEREO_SHADOW", ["chebi:2014", "chebi:2015"], "RSI4_UNICHEM")
       and {k: h.get(k) for k in ("bridge", "cls", "shadow", "without_rule", "chebi")}
       == {"bridge": "UNIQUE_PARENT", "cls": "STEREO_SHADOW", "shadow": ["chebi:2015"],
           "without_rule": {"state": "RESOLVED", "id": "chembl:CHEMBL9011"}, "chebi": ["chebi:2014"]}
       and "chembl:CHEMBL9011" not in r.labels,
       "9 a bare acronym shadowed by another id's stereo-prefixed name is STEREO_SHADOW (AMBIGUOUS, no label) " + repr(o))
    ok((v6("(S)-FXAMP").state, v6("(S)-FXAMP").id) == ("RESOLVED", "chembl:CHEMBL9012"),
       "9 the stereo-prefixed name itself still resolves through its own ChEBI id")
    ok(v6("fxself").id == "chembl:CHEMBL9013", "9 a key shadowed only by its own ChEBI id's stereo name still resolves")
    ok(v6("FXNEW").state == "UNRESOLVED" and v6("FXNEW").cls == "OTHER",
       "9 the removed descriptor never makes a match: a key ChEBI names only with a descriptor is not looked up")
    o = v6("FXQ")
    ok((o.state, o.cls) == ("UNRESOLVED", "SHORT_SYNONYM"), "9 P5 comes first: a shadowed 3-character key stays SHORT_SYNONYM " + repr(o))
    ok(v6("fxshort").cls == "STEREO_SHADOW", "9 a (+)- shadow blocks a 7-character key")


# ---------------------------------------------------------------- Part B: real data
def keyed(rows):
    return {x["stmt_id"]: r4s.key_of(x) for x in rows}


def build(bridge, root, sources):
    p = {k: os.path.join(root, k) for k in ("build", "store", "runs", "names", "caps")}
    r6.build_rsi3(bridge, p["build"], p["store"], p["runs"], p["names"], p["caps"], sources)
    return p


def part_b():
    br = r6.Bridge.load()
    with open(rbr.OUT, encoding="utf-8") as f:
        bj = json.load(f)
    ok((len(br.to), len(br.mols)) == (bj["inputs"]["unichem"]["chebi_ids"], bj["chembl"]["records"]),
       "B1 bridge loaded: %d ChEBI ids, %d ChEMBL records (= bridge.json)" % (len(br.to), len(br.mols)))
    hits = [h for h in r4s.read_jsonl(rbr.HITS) if h.get("kind") == "DRUG" and h.get("cls") == rs5.DRUG_CHEBI]
    got = collections.Counter(br.classify(h)[0] for h in hits)
    want = {c: v["outcomes"] for c, v in bj["outcomes"].items() if v["outcomes"]}
    ok(dict(got) == want, "B1 store/rsi3's %d DRUG_VIA_CHEBI_ONLY hits classed as bridge.json counts them %s"
       % (len(hits), json.dumps(dict(sorted(got.items())))))
    src = rs5.Sources.load()
    r = fake(r6.Resolver6, br)
    r.sources = src
    o = {n: r.after_v4(rb.Out("UNRESOLVED", cls="OTHER"), n, "DRUG", {}, "B5") for n in ("AMPA", "CNQX")}
    ha = r.v5_hits.get(("B5", "AMPA", "DRUG")) or {}
    ok((o["AMPA"].state, o["AMPA"].cls) == ("AMBIGUOUS", "STEREO_SHADOW") and ha.get("chebi") == ["chebi:28812"]
       and "chebi:34018" in (ha.get("shadow") or ()) and (ha.get("without_rule") or {}).get("id") == "chembl:CHEMBL41873",
       "B5 real data: 'AMPA' (chebi:28812) no longer resolves; STEREO_SHADOW by chebi:34018 '(S)-AMPA' " + repr(o["AMPA"]))
    ok((o["CNQX"].state, o["CNQX"].id, o["CNQX"].via) == ("RESOLVED", "chembl:CHEMBL222418", "RSI4_UNICHEM"),
       "B5 real data: 'CNQX' still resolves to chembl:CHEMBL222418 " + repr(o["CNQX"]))
    print("info B5 shadow index: %d keys, %d ChEBI ids" % (len(br.shadow), len(set().union(*br.shadow.values()))))
    tmp = tempfile.mkdtemp(prefix="mm-rsi4-selftest-b-")
    try:
        e = build(r6.Bridge(), os.path.join(tmp, "empty"), src)
        pairs = [(os.path.join(e["store"], n), os.path.join(rs3s.STORE_RSI3, n)) for n in rs3s.STORE_FILES]
        pairs += [(os.path.join(e["runs"], n), os.path.join(rs3s.RUNS_RSI3, n)) for n in ("metrics.json", "new-pairs.json")]
        pairs.append((os.path.join(e["build"], "v5-hits.jsonl"), os.path.join(rs3s.BUILD, "v5-hits.jsonl")))
        pairs += [(os.path.join(e["build"], p, "work", n), os.path.join(rs3s.BUILD, p, "work", n))
                  for p in rs3s.PARTS for n in rs3s.WORK_FILES]
        bad = [r4s.rel(b) for a, b in pairs if not os.path.exists(b) or r4s.sha_lf(a) != r4s.sha_lf(b)]
        ok(not bad, "B2 v6 with an empty bridge reproduces all %d files rsi3_store --check compares, byte for byte%s"
           % (len(pairs), (": DIFFERENT " + ",".join(bad)) if bad else ""))
        f = build(br, os.path.join(tmp, "full"), src)
        old = r4s.read_jsonl(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl"))
        new = r4s.read_jsonl(os.path.join(f["store"], "statements-b.jsonl"))
        ok3, nk = keyed(old), keyed(new)
        cand = [x["stmt_id"] for x in old if "rsi3" in x or "rsi1" in x]
        lost = [i for i, k in ok3.items() if nk.get(i) != k]
        ok(len(cand) == 109 and all(nk.get(i) == ok3[i] for i in cand),
           "B3 regression guard: the %d store/rsi3 candidates (RSI3 + RSI1) are all still admitted with the same key" % len(cand))
        ok(not lost, "B3 regression guard: M3 = %d of %d store/rsi3 statements missing or changed (rsi1_store.key_of)"
           % (len(lost), len(ok3)))
        h6 = [h for h in r4s.read_jsonl(os.path.join(f["build"], "v5-hits.jsonl")) if h.get("bridge")]
        print("info B4 statements: store/rsi3 %d, v6 build %d (keys new to store/rsi3 %d); v6 changed outcomes "
              "(bridge, state, class): %s" % (len(old), len(new), len(set(nk) - set(ok3)), json.dumps(sorted(
                  collections.Counter((h["bridge"], h["state"], h["cls"] or "-") for h in h6).items()))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    part_a()
    if "--fixtures-only" not in sys.argv:
        part_b()
    print("rsi4_selftest:", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
