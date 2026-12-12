"""Self-test of resolution v4 (HANDOFF-2026-10-13 T2 step 2): fixtures only, no network, no store file.

Covers (brief T2 step 1): family names (R1 over descendants, R2 FamPlex names with a plural), variants (R3 symbol,
R4 ChEMBL spelling, R5 code form), plurals and hyphens, AMBIGUOUS kept (a non-member candidate, two registered ids,
two ChEMBL parents), what is never compared (a one-word symbol's final s, a dropped sign letter, a parenthesised part
alone, stereo and sign descriptors), the regression guard (every outcome Resolver3 resolves is returned unchanged; the
M3 key catches a changed end), and a reached cap (LOOKUP_CAP, replayed offline from the cached marker), a deferred
host (LOOKUP_DEFERRED) and the dry run (DRY_RUN, the URL predicted, nothing sent).

    py -B discovery/mechmap/tools/rsi1_selftest.py     # PASS or FAIL with the failing checks
"""
import json
import os
import shutil
import sys
import tempfile
import types
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402

rsi1_guard.install(network=False)

import famplex  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import rsi1_net  # noqa: E402
import rsi1_resolve as r4  # noqa: E402
import rsi1_store as r4s  # noqa: E402

FAILS = []


def ok(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        FAILS.append(what)


def search_url(q):
    return rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": q, "limit": "100"})


def mol(cid, pref, syns=(), parent=None):
    return {"molecule_chembl_id": cid, "pref_name": pref, "molecule_hierarchy": {"parent_chembl_id": parent or cid},
            "molecule_synonyms": [{"molecule_synonym": s} for s in syns]}


# ---------------------------------------------------------------- fixtures
FAMPLEX = {"entities.csv": "PKA\nPRKAC\nERK\nOpioid_receptor\nG_alpha\nG_q\nNFkappaB\nPDE10A\n",
           "relations.csv": "FPLX,PRKAC,isa,FPLX,PKA\nHGNC,PRKACA,isa,FPLX,PRKAC\nHGNC,MAPK1,isa,FPLX,ERK\n"
                            "HGNC,MAPK3,isa,FPLX,ERK\nHGNC,GNAS,isa,FPLX,G_alpha\n",
           "equivalences.csv": ""}
ENTS = {"fam:FPLX:PKA": {"id": "fam:FPLX:PKA", "kind": "FAMILY", "label": "PKA"},
        "fam:FPLX:PRKAC": {"id": "fam:FPLX:PRKAC", "kind": "FAMILY", "label": "PRKAC"},
        "fam:FPLX:ERK": {"id": "fam:FPLX:ERK", "kind": "FAMILY", "label": "ERK"},
        "uniprot:P29323": {"id": "uniprot:P29323", "kind": "PROTEIN", "label": "EPHB2"},
        "uniprot:P10415": {"id": "uniprot:P10415", "kind": "PROTEIN", "label": "BCL2"},
        "uniprot:P53539": {"id": "uniprot:P53539", "kind": "PROTEIN", "label": "FOSB"},
        "uniprot:Q9Y233": {"id": "uniprot:Q9Y233", "kind": "PROTEIN", "label": "PDE10A"},
        "uniprot:P00001": {"id": "uniprot:P00001", "kind": "PROTEIN", "label": "XYA"},
        "uniprot:P00002": {"id": "uniprot:P00002", "kind": "PROTEIN", "label": "XYB"}}
PROT_NAMES = {"uniprot:P29323": ["EPHB2", "ERK"], "uniprot:P10415": ["BCL2"], "uniprot:P53539": ["FOSB"],
              "uniprot:Q9Y233": ["PDE10A"], "uniprot:P00001": ["XY 12"], "uniprot:P00002": ["XY12"]}
FAMS = {"fam:FPLX:PKA": ["PKA"], "fam:FPLX:PRKAC": ["PKA", "PRKAC"], "fam:FPLX:ERK": ["ERK"]}
OWNERS = {"ephb2": ["P29323"], "erk": [], "bcl2": ["P10415"], "fosb": ["P53539"], "pde10a": ["Q9Y233"], "xy 12": [], "xy12": []}
# ChEMBL searches the unchanged chain makes (cached in the fixture), and the ones only R5 makes (MISS: not cached)
CHEMBL = {
    search_url("sk&f 38393"): [mol("CHEMBL286080", "SKF-38393")],
    search_url("epigallocatechin gallate"): [mol("CHEMBL297453", "(-)-EPIGALLOCATECHIN GALLATE")],
    search_url("abc-12"): [mol("CHEMBL1", "AB C12"), mol("CHEMBL2", "ABC 12")],
    search_url("abc 12"): [], search_url("abc12"): [],
    search_url("b-ht 920"): [],
    search_url("bht-920"): [mol("CHEMBL3", None, ["BHT-920"], parent="CHEMBL4")],
    search_url("bht 920"): [], search_url("bht920"): [],
}
ZQ = "zq77 1234x"   # the drug normal form of "ZQ-77 1234X" (r3b_resolve.normalise joins "zq-77")
MISS = {search_url("bht-920")} | {search_url(f) for f in r4.code_forms(ZQ)}
CHEMBL_LABELS = {rb.CHEMBL + "molecule/CHEMBL4.json": {"pref_name": None}}


def fake_base_module():
    """A store profile stand-in: every request is a cached negative, except the fixture answers and MISS."""
    def request(method, url, body=None, **_kw):
        if url in MISS:
            raise net.CacheMiss(url)
        if url in CHEMBL:
            return {"status": 200, "body": json.dumps({"molecules": CHEMBL[url]})}
        if url in CHEMBL_LABELS:
            return {"status": 200, "body": json.dumps(CHEMBL_LABELS[url])}
        if "molecule/search.json" in url:
            return {"status": 200, "body": json.dumps({"molecules": []})}
        return {"status": 200, "body": json.dumps({"results": [], "response": {"docs": []}})}
    return types.SimpleNamespace(__name__="fixture_base", request=request)


def resolvers(tmp):
    guard = lambda eid, name: nm.guard_reason(name, OWNERS, nm.own_accessions(nm.base_id(eid), ENTS))  # noqa: E731
    pools = rr.Pools([], PROT_NAMES, FAMS, {}, [], [], {}, guard)
    tables = {"receptor": [], "markers": {}, "regions": {}, "classes": {}, "tan_keys": set(), "striatum_ok": True,
              "msn": [], "neuron": None, "drug_universe": {}, "r2_small_molecules": set()}
    nmx = types.SimpleNamespace(owners=OWNERS)
    fam = r4.Families(famplex.FamPlex(texts=FAMPLEX), ENTS)
    sym = r4.SymbolIndex(pools, r4.table_guard(nmx, ENTS), fam)
    res3 = rc.Resolver3(pools, tables, rc.Web3(cap_file=None), universe={})
    res4 = r4.Resolver4(pools, tables, r4.Web4(None, os.path.join(tmp, "cap.json")), fam, sym, universe={})
    return res3, res4


def main():
    tmp = tempfile.mkdtemp(prefix="mm-rsi1-selftest-")
    saved = (rsi1_net.CACHE_RSI1, rsi1_net.COUNTS_RSI1, net.request, net.OFFLINE)
    try:
        rsi1_net.CACHE_RSI1 = os.path.join(tmp, "http-rsi1")
        rsi1_net.COUNTS_RSI1 = os.path.join(tmp, "counts.json")
        base = fake_base_module()
        rsi1_net.wrap(base)
        net.request = base.request
        net.set_offline(False)
        rsi1_net.set_caps({"www.ebi.ac.uk": None, "rest.uniprot.org": None})
        res3, res4 = resolvers(tmp)
        P, PF, D = "PROTEIN", "PROTEIN_FAMILY_OR_COMPLEX", "DRUG"

        # family names
        o = res4.resolve("PKA", P)
        ok(res3.resolve("PKA", P).state == "AMBIGUOUS" and (o.state, o.id, o.via) == ("RESOLVED", "fam:FPLX:PKA", "RSI1_FAMPLEX_FAMILY_OVER_DESCENDANTS"),
           "R1: PKA over its sub-family PRKAC -> fam:FPLX:PKA")
        o = res4.resolve("ERK", P)
        ok(o.state == "AMBIGUOUS" and set(o.cands) == {"fam:FPLX:ERK", "uniprot:P29323"}, "R1: ERK with a non-member (EPHB2) stays AMBIGUOUS")
        o = res4.resolve("opioid receptors", PF)
        ok((o.state, o.id, o.via) == ("RESOLVED", "fam:FPLX:Opioid_receptor", "RSI1_FAMPLEX_FAMILY_NAME")
           and res4.labels.get(o.id) == {"kind": "FAMILY", "label": "Opioid_receptor"}, "R2: a plural FamPlex family name -> fam:FPLX:Opioid_receptor, labelled")
        o = res4.resolve("opioid receptors", D)
        ok(o.state == "UNRESOLVED", "R2: never for a DRUG mention (the kind chooses the pool)")
        # variants: hyphens and separators
        o = res4.resolve("Bcl-2", P)
        ok((o.state, o.id, o.via) == ("RESOLVED", "uniprot:P10415", "RSI1_SYMBOL_VARIANT"), "R3: Bcl-2 -> BCL2 (hyphen removed)")
        o = res4.resolve("NF-κB", PF)
        ok((o.state, o.id) == ("RESOLVED", "fam:FPLX:NFkappaB"), "R3: NF-kappaB -> FamPlex NFkappaB (Greek spelled, hyphen removed)")
        o = res4.resolve("X-Y12", P)
        ok(o.state == "AMBIGUOUS" and set(o.cands) == {"uniprot:P00001", "uniprot:P00002"}, "R3: two registered ids with one key stay AMBIGUOUS")
        ok(res4.resolve("Galphas", P).state == "UNRESOLVED", "R3: a one-word symbol keeps its final s (Galphas never G_alpha)")
        ok(res4.resolve("∆FosB", P).state == "UNRESOLVED", "R3: no letter or sign is dropped (deltaFosB never FosB)")
        ok(res4.resolve("hM3D(Gq)", P).state == "UNRESOLVED", "R3: a parenthesised part is never used alone (hM3D(Gq) never G_q)")
        # ChEMBL spelling and code forms
        o = res4.resolve("SK&F 38393", D)
        ok(res3.resolve("SK&F 38393", D).state == "UNRESOLVED" and (o.state, o.id, o.via) == ("RESOLVED", "chembl:CHEMBL286080", "RSI1_CHEMBL_SPELLING_VARIANT")
           and res4.labels[o.id]["label"] == "SKF-38393", "R4: SK&F 38393 -> SKF-38393 over the cached search")
        ok(res4.resolve("epigallocatechin gallate", D).state == "UNRESOLVED", "R4: a ChEMBL name with a sign descriptor is never compared")
        ok(res4.resolve("(+)-SK&F 38393", D).state == "UNRESOLVED", "R4: a mention with a stereo descriptor is never compared")
        o = res4.resolve("ABC-12", D)
        ok(o.state == "AMBIGUOUS" and set(o.cands) == {"chembl:CHEMBL1", "chembl:CHEMBL2"}, "R4: two ChEMBL parents stay AMBIGUOUS")
        ok(r4.code_forms("b-ht 920") == ["bht 920", "bht-920", "bht920"] and r4.code_forms("u-50,488h") == ["u 50488h", "u-50488h", "u50488h"]
           and r4.code_forms("7-oh-dpat") == [] and r4.code_forms("cocaine with wc 10") == [], "R5: code forms (prefix and digit separators only)")
        # a deferred host: R5's uncached search is not sent
        o = res4.resolve("B-HT 920", D, ctx="deferred")
        ok((o.state, o.cls) == ("UNRESOLVED", "LOOKUP_DEFERRED") and not os.path.exists(rsi1_net.COUNTS_RSI1),
           "R5: a deferred host -> LOOKUP_DEFERRED, no request")
        # the dry run: recorded, not sent
        rsi1_net.dry(True)
        o = res4.resolve("B-HT 920", D, ctx="dry")
        rsi1_net.dry(False)
        ok((o.state, o.cls) == ("UNRESOLVED", "DRY_RUN") and search_url("bht-920") in rsi1_net.PREDICTED["www.ebi.ac.uk"]
           and not os.path.exists(rsi1_net.COUNTS_RSI1), "dry run: the URL is predicted and nothing is sent")
        # R5 resolving from the RSI1 cache (a record written by a live run)
        rec = {"method": "GET", "url": search_url("bht-920"), "request_body": "", "status": 200,
               "body": json.dumps({"molecules": CHEMBL[search_url("bht-920")]})}
        p = rsi1_net._path("GET", search_url("bht-920"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        o = res4.resolve("B-HT 920", D, ctx="cached")
        ok((o.state, o.id, o.via) == ("RESOLVED", "chembl:CHEMBL4", "RSI1_CODE_FORM_VARIANT")
           and res4.labels[o.id]["label"] == "BHT-920" + rc.NO_PREF, "R5: B-HT 920 -> the parent of BHT-920 (no preferred name: the matched name)")
        # a reached cap: LOOKUP_CAP, then replayed offline from the cached marker
        rsi1_net.set_caps({"www.ebi.ac.uk": 0, "rest.uniprot.org": 0})
        o = res4.resolve("ZQ-77 1234X", D, ctx="cap")
        ok((o.state, o.cls) == ("UNRESOLVED", "LOOKUP_CAP"), "a reached cap -> LOOKUP_CAP, never a crash")
        ok(rb.normalise("ZQ-77 1234X") == ZQ and rsi1_net.read_counts()["requests"].get("www.ebi.ac.uk", 0) == 0
           and os.path.exists(rsi1_net._path("GET", search_url(r4.code_forms(ZQ)[0]))),
           "a reached cap sends nothing and caches its marker")
        net.set_offline(True)
        res3b, res4b = resolvers(tmp)
        o = res4b.resolve("ZQ-77 1234X", D, ctx="cap")
        ok((o.state, o.cls) == ("UNRESOLVED", "LOOKUP_CAP"), "offline rebuild meets the same cap (cached marker)")
        net.set_offline(False)
        # the regression guard
        names = [("PDE10A", P), ("BCL2", P), ("EPHB2", P), ("PKA", P), ("ERK", P), ("PRKAC", PF), ("SKF-38393", D)]
        same = all(not (a.state == "RESOLVED") or (a.state, a.id, a.via, a.cands) == (b.state, b.id, b.via, b.cands)
                   for a, b in ((res3.resolve(n, k, ctx="g"), res4.resolve(n, k, ctx="g")) for n, k in names))
        ok(same and res4.resolve("PDE10A", P, ctx="g").id == "uniprot:Q9Y233",
           "regression guard: every outcome Resolver3 resolves is returned unchanged (PDE10A stays the protein, not FamPlex PDE10A)")
        r1 = {"stmt_id": "S-1", "subject": {"id": "chembl:CHEMBL1"}, "object": {"id": "uniprot:P10415"}, "sign": "+1",
              "relation": "INCREASES_AMOUNT", "system_state": {"state": "GENERIC"}, "context": {"region": "UBERON:1", "cell_population": None}}
        r2 = json.loads(json.dumps(r1))
        r2["object"]["id"] = "fam:FPLX:PKA"
        ok(r4s.key_of(r1) == r4s.key_of(json.loads(json.dumps(r1))) and r4s.key_of(r1) != r4s.key_of(r2),
           "regression guard: the M3 key catches a changed end")
        ok(len(r4.RULES) == 5 and [r["order"] for r in r4.RULES] == [1, 2, 3, 4, 5], "rules.json lists the five rules in order")
    finally:
        rsi1_net.CACHE_RSI1, rsi1_net.COUNTS_RSI1, net.request, off = saved
        net.set_offline(off)
        shutil.rmtree(tmp, ignore_errors=True)
    print("rsi1_selftest:", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
