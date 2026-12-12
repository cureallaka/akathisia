"""RSI-5 T2 self-test (HANDOFF-2026-10-13e T2 step 2): tools/rsi5_r1cov.py on fixtures, the regression guard and
the firewall. Network closed (rsi5_guard, no urls); fixtures need no lookup (UniProt entries pre-loaded).

    py -B discovery/mechmap/tools/rsi5_selftest.py   -> PASS or FAIL with the failed items
"""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402
import rsi5_r1cov as B  # noqa: E402
import rsi5_fetch as F  # noqa: E402
import r1_chembl  # noqa: E402

MM = B.MM
FAILS = []
D = "CHEMBL2"  # a coverage drug (store/rsi4 DRUG entity)
SP, FAM, CPX, BAD, CELL, NOGENE = "CHEMBL990001", "CHEMBL990002", "CHEMBL990003", "CHEMBL990004", "CHEMBL990005", "CHEMBL990006"
DOC_PM, DOC_NOPM, DOC_NOPM2 = "CHEMBL880001", "CHEMBL880002", "CHEMBL880003"


def ok(cond, what):
    if not cond:
        FAILS.append(what)


def tgt(tid, ttype, accs):
    return {"target_chembl_id": tid, "pref_name": "fixture " + tid, "target_type": ttype, "organism": "Homo sapiens",
            "tax_id": 9606, "target_components": [{"accession": a} for a in accs]}


def fixture():
    mech = {D: [
        {"mec_id": 1, "action_type": "INHIBITOR", "target_chembl_id": SP, "mechanism_of_action": "x",
         "mechanism_refs": [{"ref_type": "PubMed", "ref_id": "200"}, {"ref_type": "PubMed", "ref_id": "100"}]},
        {"mec_id": 2, "action_type": "INHIBITOR", "target_chembl_id": SP, "mechanism_refs": [{"ref_type": "FDA", "ref_id": "label"}]},
        {"mec_id": 3, "action_type": "BLOCKER", "target_chembl_id": SP, "mechanism_refs": [{"ref_type": "PubMed", "ref_id": "300"}]},
        {"mec_id": 4, "action_type": "", "target_chembl_id": None, "mechanism_refs": []}]}
    line = lambda t, docs: {"chembl": D, "target_chembl_id": t, "n": 1, "median_pchembl": 7.5, "document_chembl_ids": docs}  # noqa: E731
    aff = [line(SP, [DOC_PM, DOC_NOPM]), line(FAM, [DOC_NOPM2]), line(CPX, [DOC_PM]), line(BAD, [DOC_PM]),
           line(CELL, [DOC_PM]), line(NOGENE, [DOC_PM])]
    targets = {SP: tgt(SP, "SINGLE PROTEIN", ["P90001"]), FAM: tgt(FAM, "PROTEIN FAMILY", ["P90002", "P90003"]),
               CPX: tgt(CPX, "PROTEIN COMPLEX", ["P90004", "P90005"]), BAD: tgt(BAD, "SINGLE PROTEIN", ["P99999"]),
               CELL: tgt(CELL, "CELL-LINE", []), NOGENE: tgt(NOGENE, "SINGLE PROTEIN", ["P90006"])}
    docs = {DOC_PM: {"document_chembl_id": DOC_PM, "pubmed_id": 555, "year": 2001},
            DOC_NOPM: {"document_chembl_id": DOC_NOPM, "pubmed_id": None, "year": 1999},
            DOC_NOPM2: {"document_chembl_id": DOC_NOPM2, "pubmed_id": None, "year": 1995}}
    data = {"drugs": [D], "mechanisms": mech, "affinity": aff, "targets": targets, "documents": docs}
    lk = B.R5Lookups(data, offline=True)
    genes = {"P90001": "GENEA", "P90002": "GENEB", "P90003": "GENEC", "P90004": "GENED", "P90005": "GENEE", "P90006": None}
    for a, g in genes.items():
        lk.acc[a] = {"acc": a, "gene": g, "taxon": 9606, "reviewed": True, "hgnc": [], "isoforms": []}
    lk.accs_done.update(list(genes) + ["P99999"])
    # D-026 lookups pre-loaded, so nothing is requested: PubMed records (passb.parse_pubmed's shape), the REGISTRY
    # drug's molecule, and an empty Complex Portal answer for the complex's first member
    rec = lambda pub, pts: {"title": "fixture title", "abstract": "", "mesh": [], "pubtypes": pts, "published": pub}  # noqa: E731
    lk.pm.update({"100": rec("2005-03-01", ["Journal Article"]), "200": rec("1998-07-15", ["Journal Article", "Review"]),
                  "555": rec("2001-06-15", ["Randomized Controlled Trial", "Journal Article"])})
    lk.mol[D] = {"molecule_chembl_id": D, "first_approval": 1976}
    lk.cp["P90004"] = []
    pairs, _ = F.pair_list([D], mech, aff, targets, {D: ("PRAZOSIN", "fixture")})
    return data, lk, pairs


def part_builder():
    data, lk, pairs = fixture()
    calls = []
    orig = r1_chembl.affinity_lines
    r1_chembl.affinity_lines = lambda drugs: calls.append(drugs) or []
    try:
        stmts, quar, rows, counts, errors = B.build(data, lk, pairs_t1=pairs)
    finally:
        sentinel_back = r1_chembl.affinity_lines is not orig
        r1_chembl.affinity_lines = orig
    ok(not calls and sentinel_back, "firewall: r1_chembl.affinity_lines called or not restored")
    by_t = {r["target"]["chembl_id"]: r for r in rows}
    line = {x["ref"]: x for r in rows for x in r["lines"]}
    m1, m2, m3 = (line.get("chembl_mechanism:%d" % i) or {} for i in (1, 2, 3))
    pc = B.S.pubclass({p: lk.pm[p] for p in ("200", "555")})
    t200, t555 = ((pc.get(p) or {}).get("tier") for p in ("200", "555"))
    # dated mechanism line (D-026 a): V3 with PubMed refs; store.py takes the earliest-published PMID with a record
    # (200, 1998, not the lower-numbered 100), its PubMed date, and its pubclass tier; it passes M09
    ok(m1.get("verification") == "V3" and m1.get("source_class") == "CURATED_DATABASE" and m1.get("pmid") == "200"
       and m1.get("published") == "1998-07-15" and m1.get("tier") == t200 and t200 is not None
       and m1.get("relation") == "INHIBITS" and m1.get("status") == B.STATEMENT and not m1.get("reasons"),
       "dated V3 PubMed mechanism %r" % m1)
    # regulatory refs only: REGISTRY, V3, tier = REGISTRY's ceiling; published = the molecule's first_approval year
    ok(m2.get("verification") == "V3" and m2.get("source_class") == "REGISTRY" and m2.get("tier") == "T4"
       and m2.get("published") == "1976-01-01" and m2.get("status") == B.STATEMENT and D in lk.molecules_asked,
       "REGISTRY mechanism %r" % m2)
    ok(m3.get("relation") is None and m3.get("reasons") == ["UNMAPPED"] and m3.get("status") == B.QUARANTINED,
       "unmapped action type (BLOCKER) %r" % m3)
    ok(counts["targetless_mechanism_lines"]["n"] == 1 and "chembl_mechanism:4" not in line, "targetless counted only")
    ok(counts["blocker_lines_unmapped"]["n"] == 1, "BLOCKER counted")
    b_pm, b_nopm = line.get("chembl_affinity:%s|%s" % (D, SP)) or {}, line.get("chembl_affinity:%s|%s" % (D, FAM)) or {}
    # tiered BINDS line (D-026 a, c): the PubMed record's date over the document year, the pubclass tier
    ok(b_pm.get("status") == B.STATEMENT and b_pm.get("verification") == "V3" and b_pm.get("pmid") == "555"
       and b_pm.get("published") == "2001-06-15" and b_pm.get("tier") == t555 and t555 is not None
       and b_pm.get("side") == "B", "tiered BINDS with a PubMed document %r (pubclass %r)" % (b_pm, t555))
    ok(b_nopm.get("status") == B.STATEMENT and b_nopm.get("verification") == "V4" and not b_nopm.get("pmid")
       and b_nopm.get("published") == "1995-01-01" and b_nopm.get("tier") is None, "BINDS without a PubMed document %r" % b_nopm)
    ok(counts["lookups"]["pubmed"]["pmids_asked"] == 3 and counts["lookups"]["pubmed"]["records"] == 3
       and not counts["lookups"]["d026_pages_by_status"], "D-026 lookups served from the pre-loaded fixtures")
    s = {x["object"]["id"]: x for x in stmts}
    sp = s.get("uniprot:P90001") or {}
    ok(sp.get("relation") == "BINDS" and sp.get("rsi5") == {"label": "R1COV_CANDIDATE"}
       and sp.get("extraction", {}).get("run_id") == "RSI5" and sp.get("extraction", {}).get("route") == "R1"
       and sp.get("subject") == {"id": "chembl:" + D} and sp.get("evidence", {}).get("db_record") == "chembl_document:" + DOC_PM
       and (sp.get("quant") or {}).get("value") == 7.5, "R1 row shape and label %r" % sp)
    res = lambda t: (by_t.get(t) or {}).get("resolved") or {}  # noqa: E731
    ok(res(SP).get("entity_id") == "uniprot:P90001" and res(SP).get("entity_label") == "GENEA", "SINGLE PROTEIN")
    ok(res(FAM).get("entity_id") == "fam:CHEMBL:" + FAM and res(FAM).get("entity_kind") == "FAMILY", "PROTEIN FAMILY %r" % res(FAM))
    ok(res(CPX).get("entity_id") == "cx:uniprot:P90004+uniprot:P90005" and res(CPX).get("entity_kind") == "COMPLEX"
       and res(CPX).get("complex_portal") == {"result": "NO_UNIQUE_MATCH", "lookup": "NOT_ASKED"},
       "PROTEIN COMPLEX %r" % res(CPX))
    ok((by_t.get(BAD) or {}).get("quarantine", {}).get("reason") == "UNRESOLVED"
       and (line.get("chembl_affinity:%s|%s" % (D, BAD)) or {}).get("reasons") == ["UNRESOLVED"], "unresolved target quarantined")
    ok((by_t.get(CELL) or {}).get("quarantine", {}).get("reason") == "NON_PROTEIN_TARGET", "non-protein target quarantined")
    ok([e["target"] for e in errors] == [NOGENE], "R7-2 empty entity label caught %r" % errors)
    ok([r["rows"] for r in rows] == sorted((r["rows"] for r in rows), reverse=True), "sorted by rows")
    ok(all("verdict" not in r for r in rows), "no verdicts")


def tree_sha(rel):
    h = hashlib.sha256()
    for root, _, files in sorted(os.walk(os.path.join(MM, rel))):
        for n in sorted(files):
            p = os.path.join(root, n)
            h.update(os.path.relpath(p, MM).encode() + b"\0" + open(p, "rb").read())
    return h.hexdigest()


def part_regression():
    """M3 / P2: a full offline build leaves store/v3 and store/rsi4 byte-identical and equal to HEAD."""
    before = {d: tree_sha(os.path.join("store", d)) for d in ("v3", "rsi4")}
    doc, _ = B.document(True)
    after = {d: tree_sha(os.path.join("store", d)) for d in ("v3", "rsi4")}
    ok(before == after, "regression: store tree changed during the build")
    ok(doc["counts"]["pairs"]["n"] == 769, "real build pairs %r" % doc["counts"]["pairs"]["n"])
    git = subprocess.run(["git", "status", "--porcelain", "--", "store/v3", "store/rsi4"], cwd=MM,
                         capture_output=True, text=True)
    ok(git.returncode == 0 and git.stdout.strip() == "", "regression: git status store/v3 store/rsi4 %r" % git.stdout[:200])


def part_firewall():
    for p in G.P4_CLOSED_FILES:
        try:
            open(p, "rb").close()
            FAILS.append("firewall: opened " + os.path.relpath(p, MM))
        except PermissionError as e:
            ok("RSI5_GUARD" in str(e), "firewall: wrong refusal " + p)
    try:
        r1_chembl.affinity_lines([D])
        FAILS.append("firewall: r1_chembl.affinity_lines read affinity-v1.jsonl")
    except PermissionError:
        pass
    for m in G.P4_CLOSED_MODULES:
        try:
            __import__("panel." + m)
            FAILS.append("firewall: imported panel." + m)
        except PermissionError:
            pass
    src = open(os.path.join(HERE, "rsi5_r1cov.py"), encoding="utf-8").read()
    ok("engagement" not in src.replace("engagement.affinity()", "") and "newdrugs" not in src, "firewall: builder names a closed module")


def main():
    G.install(urls=())
    part_firewall()
    part_builder()
    part_regression()
    print("FAIL\n" + "\n".join(FAILS) if FAILS else "PASS")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
