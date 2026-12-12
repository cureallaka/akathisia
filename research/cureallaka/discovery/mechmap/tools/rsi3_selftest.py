"""Self-test of resolution v5 (HANDOFF-2026-10-13c T2 step 1): no network, no tracked file written.

    py -B discovery/mechmap/tools/rsi3_selftest.py [--fixtures-only]    # PASS or FAIL with the failing checks

Part A, fixtures (tiny HGNC / FamPlex / CL / UBERON / ChEBI files in a temp dir, read by tools/rsi3_sources.py's own
builders): a unique alias; an alias shared across sources (AMBIGUOUS); a previous symbol that is another gene's current
symbol (AMBIGUOUS); a gene with two UniProt accessions; a CL EXACT synonym (a RELATED one is not indexed); UBERON terms
under brain only; ChEBI: a SMALL_MOLECULE resolves to chebi:, a DRUG names only chebi: and stays UNRESOLVED as
DRUG_VIA_CHEBI_ONLY (the brief's item "a ChEBI drug via its ChEMBL cross-reference" is dropped by the orchestrator's
ruling on Brief correction C6); short keys; and the regression guard over every outcome kind v4 decides (RESOLVED,
AMBIGUOUS, a registered class, a lookup stop, an unrouted kind: each returned unchanged, the same object).
Part B, real data (skipped with --fixtures-only): the in-memory indexes equal runs/RSI-3/indexes.json's counts; the
store build of tools/rsi1_store.py with Resolver5 and EMPTY sources reproduces store/rsi1 byte for byte (v5 adds
nothing else to v4); with the real sources, every store/rsi1 statement key (rsi1_store.key_of), the 67 RSI1
candidates included, is still admitted (M3 = 0). Counts only are printed.
"""
import collections
import gzip
import json
import os
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_resolve as rs5  # noqa: E402  (installs rsi3_guard with no host)
import rsi3_sources as rs3  # noqa: E402
import rsi1_store as r4s  # noqa: E402

rb = rs5.rb
FAILS = []


def ok(cond, what):
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        FAILS.append(what)


# ---------------------------------------------------------------- Part A: fixtures
HGNC_ROWS = [  # symbol, name, alias_symbol, prev_symbol, uniprot_ids
    ("FXA1", "fixture alpha one", "FXALIAS|AB", "", "Q00001"),
    ("FXB2", "fixture beta two", "", "FXC3", "Q00002"),
    ("FXC3", "fixture gamma three", "", "", "Q00003"),
    ("FXD4", "fixture delta four", "FXSHARED", "", "Q00004"),
    ("FXE5", "fixture epsilon five", "", "", ""),
    ("FXF6", "fixture zeta six", "", "", "Q00006|Q00007"),
    # item 9 (T3b, R-SHORT-ALIAS)
    ("FXG7", "fixture eta seven", "FXL", "", "Q00008"),
    ("FXH8", "fixture theta eight", "", "FXP", "Q00009"),
    ("FXM", "fixture mu", "", "", "Q00010"),
    ("FXN", "fixture nu", "", "", "Q00011"),
    ("FXO15", "fixture omicron fifteen", "FXN", "", "Q00012"),
    ("FXR16", "fixture rho sixteen", "FXQ4", "", "Q00013"),
]
CL_OBO = """format-version: 1.2

[Term]
id: CL:9000001
name: fixture neuron
synonym: "fixneuron cell" EXACT []
synonym: "relatedfix cell" RELATED []

[Term]
id: CL:9000002
name: fixture gone cell
is_obsolete: true
"""
UBERON_OBO = """format-version: 1.2

[Term]
id: UBERON:0000955
name: brain

[Term]
id: UBERON:9000003
name: fixture grey matter

[Term]
id: UBERON:9000001
name: fixture nucleus
is_a: UBERON:9000003 ! fixture grey matter
relationship: part_of UBERON:0000955 ! brain

[Term]
id: UBERON:9000004
name: fixture area
relationship: part_of UBERON:9000001 ! fixture nucleus

[Term]
id: UBERON:9000005
name: fixture area
synonym: "fixture lobe" EXACT []

[Typedef]
id: part_of
"""


def write_fixtures(d):
    p = {k: os.path.join(d, k) for k in ("hgnc", "gmap", "ents", "cl", "uberon", "names", "xref")}
    with open(p["hgnc"], "w", encoding="utf-8", newline="\n") as f:
        f.write("hgnc_id\tsymbol\tname\tstatus\talias_symbol\talias_name\tprev_symbol\tprev_name\tuniprot_ids\n")
        for i, (s, n, a, pv, u) in enumerate(HGNC_ROWS, 1):
            f.write(f"HGNC:{i}\t{s}\t{n}\tApproved\t{a}\t\t{pv}\t\t{u}\n")
    with open(p["gmap"], "w", encoding="utf-8", newline="\n") as f:
        f.write("FXSHARED,FPLX,FXFAM,,\nFXFAMILY,FPLX,FXFAM,,\nFXOTHER,HGNC,1,,\n")
    with open(p["ents"], "w", encoding="utf-8", newline="\n") as f:
        f.write("FXFAM\n")
    for k, text in (("cl", CL_OBO), ("uberon", UBERON_OBO)):
        with open(p[k], "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    with gzip.open(p["names"], "wt", encoding="utf-8", newline="\n") as f:
        f.write("id\tcompound_id\tname\ttype\tstatus_id\tadapted\tlanguage_code\tascii_name\n")
        f.write("1\t1001\tfixturazine\tSYNONYM\t1\tF\ten\tfixturazine\n")
        f.write("2\t1002\t<i>fixtur</i>amol\tSYNONYM\t1\tF\ten\tfixturamol\n")
        f.write("3\t1003\tfixturine\tSYNONYM\t1\tF\tde\tfixturine\n")
    with gzip.open(p["xref"], "wt", encoding="utf-8", newline="\n") as f:
        f.write("id\tcompound_id\taccession_number\ttype\tstatus_id\tsource_id\n1\t1001\t50-00-0\tCAS\t1\t1\n")
    return p


def fake_resolver(sources):
    r = object.__new__(rs5.Resolver5)
    r.memo, r.labels, r.v5_hits, r.modifiers = {}, {}, {}, []
    r.fam = types.SimpleNamespace(ents={}, kind_label=lambda eid: ("FAMILY", eid.split(":")[-1]))
    r.sources = sources
    return r


def part_a():
    tmp = tempfile.mkdtemp(prefix="mm-rsi3-selftest-")
    try:
        p = write_fixtures(tmp)
        hg = rs3.hgnc(p["hgnc"])
        src = rs5.Sources.from_files(p["hgnc"], p["gmap"], p["ents"], p["cl"], p["uberon"], p["names"], p["xref"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    r = fake_resolver(src)
    OPEN = rb.Out("UNRESOLVED", cls="OTHER")

    def v5(name, kind, o=None, ctx="A"):
        return r.after_v4(o or OPEN, name, kind, {}, ctx)

    o = v5("FXALIAS", "PROTEIN")
    ok((o.state, o.id, o.via) == ("RESOLVED", "uniprot:Q00001", "RSI3_HGNC"), "1 unique alias -> uniprot:Q00001 " + repr(o))
    ok(r.labels.get("uniprot:Q00001") == {"kind": "PROTEIN", "label": "Q00001"}, "1 label of an HGNC-routed id is the accession")
    o = v5("fixture alpha one", "PROTEIN_FAMILY_OR_COMPLEX")
    ok(o.state == "RESOLVED" and o.id == "uniprot:Q00001", "1 a gene's full name, either protein kind")
    o = v5("FXSHARED", "PROTEIN")
    ok(o.state == "AMBIGUOUS" and set(o.cands) == {"uniprot:Q00004", "fam:FPLX:FXFAM"} and o.via == "RSI3_HGNC+FAMPLEX",
       "2 alias shared across sources (hgnc + famplex) -> AMBIGUOUS " + repr(o))
    o = v5("FXFAMILY", "PROTEIN_FAMILY_OR_COMPLEX")
    ok((o.state, o.id, o.via) == ("RESOLVED", "fam:FPLX:FXFAM", "RSI3_FAMPLEX")
       and r.labels.get("fam:FPLX:FXFAM", {}).get("kind") == "FAMILY", "2' a FamPlex grounding-map text alone resolves")
    ok(v5("FXOTHER", "PROTEIN") is OPEN, "2' a grounding row to another namespace is not indexed")
    o = v5("FXC3", "PROTEIN")
    ok(o.state == "AMBIGUOUS" and set(o.cands) == {"uniprot:Q00002", "uniprot:Q00003"},
       "3 previous symbol that is another gene's current symbol -> AMBIGUOUS " + repr(o))
    ok(hg.c["prev_symbol_is_another_genes_current"] == 1, "3 the index counts that previous symbol")
    o = v5("FXF6", "PROTEIN")
    ok(o.state == "AMBIGUOUS" and len(o.cands) == 2, "3' a gene with two UniProt accessions -> AMBIGUOUS")
    ok(v5("FXE5", "PROTEIN") is OPEN, "3' a gene without a UniProt accession is unmapped")
    o = v5("fixneuron cells", "CELL_POPULATION")
    ok((o.state, o.id, o.via) == ("RESOLVED", "CL:9000001", "RSI3_CL")
       and r.labels.get("CL:9000001") == {"kind": "CELL_POPULATION", "label": "fixture neuron"},
       "4 CL EXACT synonym (plural last word) -> CL:9000001, labelled by the term name " + repr(o))
    ok(v5("relatedfix cell", "CELL_POPULATION") is OPEN, "4 a RELATED synonym is not indexed")
    ok(v5("fixture gone cell", "CELL_POPULATION") is OPEN, "4 an obsolete term is not indexed")
    ok(v5("fixneuron cell", "PROTEIN") is OPEN, "4 the kind routes: a CL name never resolves a PROTEIN mention")
    print("n/a  5 'a ChEBI drug via its ChEMBL cross-reference': dropped by the orchestrator's ruling on C6 "
          "(no ChEMBL accession in database_accession); chebi_chembl keys:", len(src.ix["chebi_chembl"]))
    o = v5("fixturazine", "DRUG")
    ok((o.state, o.id, o.cls) == ("UNRESOLVED", None, "DRUG_VIA_CHEBI_ONLY")
       and r.v5_hits[("A", "fixturazine", "DRUG")]["cands"] == ["chebi:1001"],
       "5' a DRUG named only by chebi: stays UNRESOLVED, class DRUG_VIA_CHEBI_ONLY, counted " + repr(o))
    o = v5("fixturazine", "SMALL_MOLECULE")
    ok((o.state, o.id, o.via) == ("RESOLVED", "chebi:1001", "RSI3_CHEBI"), "5' a SMALL_MOLECULE resolves to chebi:")
    ok(v5("fixturamol", "SMALL_MOLECULE").id == "chebi:1002", "5' a ChEBI name with its tags stripped")
    ok(v5("fixturine", "SMALL_MOLECULE") is OPEN, "5' a non-English ChEBI name is not indexed")
    o = v5("fixture nucleus", "REGION")
    ok((o.state, o.id, o.via) == ("RESOLVED", "UBERON:9000001", "RSI3_UBERON"), "6 UBERON term part_of brain resolves")
    o = v5("fixture area", "REGION")
    ok((o.state, o.id) == ("RESOLVED", "UBERON:9000004"), "6 a name of a brain part and a non-brain term -> the brain part")
    ok(v5("fixture lobe", "REGION") is OPEN and v5("fixture grey matter", "REGION") is OPEN,
       "6 terms not under brain never resolve a REGION")
    ok(v5("brain", "REGION") is OPEN, "6 brain itself is not under brain (as the OLS ancestors rule)")
    ok(v5("AB", "PROTEIN") is OPEN, "7 a key shorter than MIN_LEN is never looked up")
    # the regression guard: every outcome v4 decides comes back unchanged (the same object), however the sources name it
    for o4 in (rb.Out("RESOLVED", "uniprot:P99999", ["uniprot:P99999"], "V1"),
               rb.Out("AMBIGUOUS", None, ["uniprot:P1", "uniprot:P2"], "V1"),
               rb.Out("UNRESOLVED", cls="MIXTURE"), rb.Out("UNRESOLVED", cls="LOOKUP_CAP"),
               rb.Out("UNRESOLVED", cls="LOOKUP_DEFERRED"), rb.Out("UNRESOLVED", cls="DRY_RUN")):
        ok(v5("FXALIAS", "PROTEIN", o4, ctx="G") is o4, "8 regression guard: v4 %s %s returned unchanged" % (o4.state, o4.cls or o4.id))
    ok(r.after_v4(OPEN, "FXALIAS", "BEHAVIOUR_MEASURE", {}, "G") is OPEN, "8 an unrouted kind is returned unchanged")
    ok(v5("FXALIAS", "PROTEIN") is v5("FXALIAS", "PROTEIN"), "8 memoised per (name, kind, ctx)")
    n_hits = len(r.v5_hits)
    ok(all(h["state"] in ("RESOLVED", "AMBIGUOUS") or h["cls"] == "DRUG_VIA_CHEBI_ONLY" for h in r.v5_hits.values())
       and n_hits == 12, "8 v5_hits records exactly the 12 changed outcomes (got %d)" % n_hits)
    # 9 R-SHORT-ALIAS (T3b): an HGNC alias / previous symbol keyed 3 characters or fewer does not resolve
    o = v5("FXL", "PROTEIN")
    ok((o.state, o.id, o.cls) == ("UNRESOLVED", None, "SHORT_ALIAS")
       and r.v5_hits.get(("A", "FXL", "PROTEIN"), {}).get("without_rule") == {"state": "RESOLVED", "id": "uniprot:Q00008"},
       "9 a 3-character HGNC alias ('FLI'-like) is SHORT_ALIAS " + repr(o))
    ok("uniprot:Q00008" not in r.labels, "9 a SHORT_ALIAS outcome adds no label")
    ok(v5("FXP", "PROTEIN_FAMILY_OR_COMPLEX").cls == "SHORT_ALIAS", "9 a 3-character HGNC previous symbol is SHORT_ALIAS")
    o = v5("FXN", "PROTEIN")
    ok(o.cls == "SHORT_ALIAS" and r.v5_hits.get(("A", "FXN", "PROTEIN"), {}).get("without_rule", {}).get("state") == "AMBIGUOUS",
       "9 a 3-character alias that is also another gene's symbol is SHORT_ALIAS, whatever the other ids")
    o = v5("FXM", "PROTEIN")
    ok((o.state, o.id) == ("RESOLVED", "uniprot:Q00010"), "9 a 3-character approved symbol still resolves")
    ok(v5("FXQ4", "PROTEIN").id == "uniprot:Q00013", "9 a 4-character alias still resolves")
    ok(v5("fixture eta seven", "PROTEIN").id == "uniprot:Q00008", "9 the short-aliased gene's approved name still resolves")


# ---------------------------------------------------------------- Part B: real data
def keyed(rows):
    """stmt_id -> rsi1_store.key_of (the M3 key)."""
    return {r["stmt_id"]: r4s.key_of(r) for r in rows}


def build_with(sources, root, label):
    made = []

    def lp(part, online, names_root):
        ctx, res, check = rs5.load_part(part, online, names_root, os.path.join(root, "caps"), sources)
        made.append(res)
        return ctx, res, check
    with r4s.patched(r4s, load_part=lp, LABEL=label):
        r4s.build(False, os.path.join(root, "build"), os.path.join(root, "store"), os.path.join(root, "runs"),
                  names_root=os.path.join(root, "names"))
    return made


def part_b():
    src = rs5.Sources.load()
    with open(rs3.OUT, encoding="utf-8") as f:
        t1 = json.load(f)["sources"]
    for s in rs5.SOURCE_ORDER:
        ix = src.ix[s]
        got = (len(ix), len(set().union(*ix.values())) if ix else 0, sum(1 for v in ix.values() if len(v) > 1))
        ok(got == (t1[s]["keys"], t1[s]["ids"], t1[s]["ambiguous_keys"]), "B1 %s keys/ids/ambiguous %s = indexes.json" % (s, got))
    ok(len(src.brain) > 1000, "B1 UBERON terms under brain: %d" % len(src.brain))
    k = rs5.rr.key("FLI")
    ok("uniprot:Q13045" in src.short_alias(k, src.ix["hgnc"].get(k, ())),
       "B1 real HGNC: 'FLI' (an alias of FLII, uniprot:Q13045) is a short alias")
    old = r4s.read_jsonl(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl"))
    old_keys = keyed(old)
    cand = [r["stmt_id"] for r in old if '"RSI1_CANDIDATE"' in json.dumps(r)]
    tmp = tempfile.mkdtemp(prefix="mm-rsi3-selftest-b-")
    try:
        e = os.path.join(tmp, "empty")
        build_with(rs5.Sources({}), e, r4s.LABEL)
        for n in ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json"):
            ok(r4s.sha_lf(os.path.join(e, "store", n)) == r4s.sha_lf(os.path.join(r4s.STORE_RSI1, n)),
               "B2 v5 with empty sources reproduces store/rsi1/%s byte for byte" % n)
        f = os.path.join(tmp, "full")
        made = build_with(src, f, "RSI3_CANDIDATE")
        new = r4s.read_jsonl(os.path.join(f, "store", "statements-b.jsonl"))
        new_keys = keyed(new)
        lost = [i for i, k in old_keys.items() if new_keys.get(i) != k]
        ok(len(cand) == 67 and all(new_keys.get(i) == old_keys[i] for i in cand),
           "B3 regression guard: the %d RSI1 candidates are all still admitted with the same key" % len(cand))
        ok(not lost, "B3 regression guard: M3 = %d of %d store/rsi1 statements missing or changed (rsi1_store.key_of)"
           % (len(lost), len(old_keys)))
        hits = collections.Counter((k[2], "+".join(h["sources"]), h["state"], h["cls"] or "-")
                                   for res in made for k, h in res.v5_hits.items())
        print("info B4 statements: store/rsi1 %d, v5 build %d (new keys %d); v5 changed outcomes (kind, sources, state, "
              "class): %s" % (len(old), len(new), len(set(new_keys) - set(old_keys)), json.dumps(sorted(hits.items()))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    part_a()
    if "--fixtures-only" not in sys.argv:
        part_b()
    print("rsi3_selftest:", "PASS" if not FAILS else f"FAIL ({len(FAILS)})")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
