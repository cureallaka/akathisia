"""Offline self-test for the P2c tools (HANDOFF-2026-10-05c T1 s2) on the SYNTHETIC fixtures in tests/p2c/.

    py -B discovery/mechmap/tools/selftest_p2c.py      # -> "selftest PASS"

Covers: net_p2c (read order p2c -> p2b -> p2, earlier cap markers read as misses, writes only to http-p2c,
per-run and UTC-day caps, the host list, the C-side flag, net_p2b.install keeping P2C); peptide matching (exact,
two mismatches, three, centre mismatch, isoform-only hit, not found, canonical residue mismatch, the SIGNOR
SEQUENCE rule); site rendering; the SITE corruption off the equivalents list (and off its own recomputed list);
the fresh-paper exclusion; SIGNOR_ID deduplication, new rows and their candidates, and the merge rules of store
v3 (C-side, quarantine, duplicate of v2, merged duplicates); the item STATEMENT with sites and the names pairing;
R4(c) with the c-facts-v2 bytes unchanged, every time-slice role, and unexpected / missing additions reported;
the UniProt check on planted mismatches; every route-state branch of P7; the P2c panel self-test. The network is
never used: requests are served from temporary caches or fakes, and the real caches are not touched.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MM, "tests", "p2c"))
import net  # noqa: E402

net.set_offline(True)
import derive_c  # noqa: E402
import derive_r4c  # noqa: E402
import fixtures_p2c as F  # noqa: E402
import items_v3 as iv3  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import p2c_report  # noqa: E402
import sites as sx  # noqa: E402
import store_v3  # noqa: E402
import uniprot_ca_check as ucc  # noqa: E402

FAILS = []
N = [0]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


def raises(fn, exc):
    try:
        fn()
    except exc as e:
        return e
    except Exception as e:  # the wrong exception
        return ("WRONG", type(e).__name__, str(e)[:80])
    return None


@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2c-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
             net_p2c.COUNTS_P2C, net_p2c.LOCK_P2C, net_p2c.ROOTS_READ)
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache-p2")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p2b.CACHE_P2B = os.path.join(tmp, "cache-p2b")
        net_p2c.CACHE_P2C = os.path.join(tmp, "cache-p2c")
        net_p2c.COUNTS_P2C, net_p2c.LOCK_P2C = os.path.join(tmp, "counts-p2c.json"), os.path.join(tmp, "counts-p2c.json.lock")
        net_p2c.ROOTS_READ = (net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)
        net_p2c.install()
        net.OFFLINE = True
        yield tmp
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
         net_p2c.COUNTS_P2C, net_p2c.LOCK_P2C, net_p2c.ROOTS_READ) = saved
        net_p2c.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p2c._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


def counts(c):
    with open(net_p2c.COUNTS_P2C, "w", encoding="utf-8") as f:
        json.dump(c, f)


@contextlib.contextmanager
def fake_urlopen(status=200, body=b"{}"):
    saved = net_p2c.urllib.request.urlopen
    seen = []

    class R:
        def __init__(self):
            self.status = status

        def read(self):
            return body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake(req, timeout=None):
        seen.append(req.full_url)
        if status >= 400:
            raise urllib.error.HTTPError(req.full_url, status, "fixture", {}, io.BytesIO(body))
        return R()
    net_p2c.urllib.request.urlopen = fake
    try:
        yield seen
    finally:
        net_p2c.urllib.request.urlopen = saved


# ---------------------------------------------------------------- 1. net_p2c
def test_net_p2c():
    with temp_net():
        a = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXA&format=fasta"
        put(net.CACHE, a, "FIXTURE-P2")
        check(net.get(a)["body"] == "FIXTURE-P2", "the P2 root is read")
        put(net_p2b.CACHE_P2B, a, "FIXTURE-P2B")
        check(net.get(a)["body"] == "FIXTURE-P2B", "the P2b root is read before the P2 root")
        put(net_p2c.CACHE_P2C, a, "FIXTURE-P2C")
        check(net.get(a)["body"] == "FIXTURE-P2C", "the P2c root is read first")
        b = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXB&format=fasta"
        put(net_p2b.CACHE_P2B, b, "", status=0, cap_reached=True, final_failure=True)
        put(net.CACHE, b, "", status=0, cap_reached=True, final_failure=True)
        check(isinstance(raises(lambda: net.get(b), net.CacheMiss), net.CacheMiss), "P2b and P2 cap markers read as misses")
        net.OFFLINE = False
        counts({"requests": {"rest.uniprot.org": 800}, "last": {}})
        c = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXC&format=fasta"
        e = raises(lambda: net.get(c), net.CapReached)
        check(isinstance(e, net.CapReached) and not isinstance(e, net_p2c.DayStop), "UniProt per-run cap 800 raises CapReached")
        check(os.path.exists(net_p2c._root_path(net_p2c.CACHE_P2C, "GET", c))
              and not os.path.exists(net_p2c._root_path(net_p2b.CACHE_P2B, "GET", c))
              and not os.path.exists(net_p2c._root_path(net.CACHE, "GET", c)), "a cap marker is written to the P2c root only")
        d = "https://www.ebi.ac.uk/ols4/api/v2/ontologies/chebi/entities/FIX"
        counts({"requests": {"www.ebi.ac.uk": 5000}, "last": {}, "by_day": {"www.ebi.ac.uk": {net_p2c.utc_day(): 1000}}})
        e = raises(lambda: net.get(d), net_p2c.DayStop)
        check(isinstance(e, net_p2c.DayStop) and not os.path.exists(net_p2c._root_path(net_p2c.CACHE_P2C, "GET", d)),
              "EBI day cap 1,000 raises DayStop and caches nothing (no per-run cap)")
        counts({"requests": {}, "last": {}})
        g = "https://db.indra.bio/statements/from_agents?agent=FIX"
        check(isinstance(raises(lambda: net.get(g), ValueError), ValueError), "INDRA is not a P2c host (never asked live)")
        put(net.CACHE, g, "FIXTURE-G")
        check(net.get(g)["body"] == "FIXTURE-G", "a cached P2 record of that host is still read")
        u = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?term=akathisia%5Btiab%5D&tool=akathisia-research-program"
        check(isinstance(raises(lambda: net.get(u), net.FirewallMatch), net.FirewallMatch), "a B-side request naming a firewall term is refused")
        with fake_urlopen(200, b'{"ok": 1}') as seen:
            rec = net.get(u, cside=True)
        check(rec["status"] == 200 and len(seen) == 1 and os.path.exists(net_p2c._root_path(net_p2c.CACHE_P2C, "GET", u))
              and net_p2c.counts().get("eutils.ncbi.nlm.nih.gov") == 1, "a C-side E-utilities request skips the firewall, is counted and cached")
        v = "https://rest.uniprot.org/uniprotkb/search?query=akathisia"
        check(isinstance(raises(lambda: net.get(v, cside=True), ValueError), ValueError), "the C-side flag is for E-utilities only")
        net_p2b.install()
        check(net.request is net_p2c.request, "net_p2b.install() keeps profile P2C while it is installed")


# ---------------------------------------------------------------- 2. peptides, sites, rendering, SITE corruption
@contextlib.contextmanager
def site_cache():
    with temp_net():
        put(net_p2c.CACHE_P2C, sx.human_url(F.CANON_ACC), F.human_fasta())
        put(net_p2c.CACHE_P2C, sx.species_url(F.SYMBOL, "10090"), F.mouse_fasta())
        put(net_p2c.CACHE_P2C, sx.species_url(F.SYMBOL, "10116"), F.rat_fasta())
        yield


def test_peptides_and_sites():
    can = F.canonical()
    pep, c = sx.peptide_from_canonical(can, "S30")
    check(len(pep) == 15 and c == 7 and pep[c] == "S", "canonical 15-mer centred on the site")
    check(sx.find(pep, c, can) == [(30, 0)], "exact match at its own position")
    check(sx.find(pep, c, F.isoform()) == [(35, 0)], "isoform match, shifted")
    check(sx.find(pep, c, F.mouse()) == [(28, 2)], "two mismatches (not the centre) still match")
    three = list(F.mouse())
    three[28 - 1 - 3] = "W" if three[28 - 1 - 3] != "W" else "V"
    check(sx.find(pep, c, "".join(three)) == [], "three mismatches do not match")
    check(sx.find(pep, c, F.rat()) == [], "a centre mismatch does not match")
    check(sx.peptide_from_canonical(can, "S31") is None, "a canonical residue of another type gives no peptide")
    sig = F.signor_sequence(can, 30)
    check(sx.peptide_from_signor(sig, "S30") == (sig.upper(), 7), "SIGNOR SEQUENCE: the lower-case residue is the centre")
    check(sx.peptide_from_signor(sig.upper(), "S30") is None and sx.peptide_from_signor(sig, "T30") is None
          and sx.peptide_from_signor(sig[:3].lower() + sig[3:], "S30") is None,
          "SIGNOR SEQUENCE refused without exactly one lower-case residue of the site's type")
    with site_cache():
        S = sx.Sites()
        eq = S.equivalents(F.CANON_ACC, "S30", F.SYMBOL, sig)
        got = sorted((p["sequence"], p["position"], p["mismatches"]) for p in eq["positions"])
        check(eq["state"] == "VERIFIED" and eq["peptide_source"] == "SIGNOR_SEQUENCE"
              and got == [(F.CANON_ACC, 30, 0), (F.ISO_ACC, 35, 0), (F.MOUSE_ACC, 28, 2)], "S30 equivalents: canonical, isoform, mouse; not rat")
        check(sx.render("S30", eq) == f"S30 (also S35 in isoform {F.ISO_ACC}, S28 in mouse {F.MOUSE_ACC})", "render lists every other position")
        iso = F.isoform()
        eqi = S.equivalents(F.CANON_ACC, "T17", F.SYMBOL, iso[17 - 8:17 - 1] + "t" + iso[17:17 + 7])
        check(eqi["state"] == "VERIFIED" and [(p["sequence"], p["position"]) for p in eqi["positions"]] == [(F.ISO_ACC, 17)]
              and sx.render("T17", eqi) == f"T17 (also T17 in isoform {F.ISO_ACC})", "an isoform-only site (SIGNOR peptide) is found and rendered")
        eqn = S.equivalents(F.CANON_ACC, "S30", F.SYMBOL, "MMMMMMMsMMMMMMM")
        check(eqn["state"] == "SITE_UNVERIFIED" and eqn["reason"] == "PEPTIDE_NOT_FOUND", "a peptide found nowhere is SITE_UNVERIFIED")
        eqm = S.equivalents(F.CANON_ACC, "S31", F.SYMBOL)
        check(eqm["state"] == "SITE_UNVERIFIED" and eqm["reason"] == "CANONICAL_RESIDUE_MISMATCH", "a canonical residue mismatch is SITE_UNVERIFIED")
        put(net_p2c.CACHE_P2C, sx.human_url("P0FIXZ"), "", status=400)
        put(net_p2c.CACHE_P2C, sx.human_url("P0FIXN"), "")
        ez, en = S.equivalents("P0FIXZ", "S30", "FIXZ"), S.equivalents("P0FIXN", "S30", "FIXN")
        check(ez["state"] == "SITE_UNVERIFIED" and ez["reason"] == "LOOKUP_FAILED" and en["reason"] == "NO_SEQUENCE",
              "a failed human search is LOOKUP_FAILED, an empty one NO_SEQUENCE (recorded, not raised)")
        put(net_p2c.CACHE_P2C, sx.species_url("FIXB", "10090"), "", status=400)
        put(net_p2c.CACHE_P2C, sx.species_url("FIXB", "10116"), F.rat_fasta())
        eb = S.equivalents(F.CANON_ACC, "S50", "FIXB")
        check(eb["state"] == "VERIFIED" and {p["species"] for p in eb["positions"]} == {"HUMAN", "RAT"}
              and sx.species_url("FIXB", "10090") in S.failed, "a failed mouse search leaves mouse out and is counted")
        text = "FIXTURE: FIXK phosphorylates FIXA at Ser30; Ser5 is not."
        avoid = {30, 35, 28, 5}
        picks = set()
        for i in range(30):
            got = S.corrupt_site(eq, F.SYMBOL, text, 20261029, f"S-fixture{i:02d}")
            ok = got is not None and got[0][0] == "S" and int(got[0][1:]) not in avoid \
                and not any(p["position"] in avoid for p in got[1]["positions"]) and got[1]["state"] == "VERIFIED"
            check(ok, f"SITE corruption {i}: off the equivalents list and the text, and so is its own list")
            if got:
                picks.add(got[0])
        check(picks <= {"S12", "S50", "S60"} and "S23" not in picks and len(picks) >= 2,
              "SITE corruption candidates: S12, S50, S60 (S5 written in the text; S23's isoform position 28 is on the list)")
        a1 = S.corrupt_site(eq, F.SYMBOL, text, 20261029, "S-fixture00")
        a2 = S.corrupt_site(eq, F.SYMBOL, text, 20261029, "S-fixture00")
        check(a1 == a2, "SITE corruption is deterministic per (seed, stmt_id)")
        check(all((S.corrupt_site(eq, F.SYMBOL, text + " 48", 20261029, f"S-fixture{i:02d}") or ("S50",))[0] != "S50" for i in range(30)),
              "a candidate whose recomputed list holds a number written in the text (S50: mouse 48) is never chosen")
        check(S.corrupt_site(eq, F.SYMBOL, text + " 12 50 60", 20261029, "S-fixture00") is None, "no candidate: no corruption (None)")


# ---------------------------------------------------------------- 3. fresh papers
def test_fresh_papers():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2c-runs-")
    try:
        for (run, f), pm in zip(iv3.JUDGED_FILES, ("91001", "91002", "91003", "91004")):
            os.makedirs(os.path.join(tmp, run), exist_ok=True)
            with open(os.path.join(tmp, run, f), "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"item_id": "X-" + pm, "stmt_id": "S-" + pm, "pmid": pm}) + "\n")
        judged = iv3.judged_pmids(tmp)
        check(judged == {"91001", "91002", "91003", "91004"}, "every PMID of the four judged files is excluded")
        check(not iv3.fresh("91003", judged) and iv3.fresh("91005", judged) and not iv3.fresh(None, judged), "fresh(): judged PMIDs and missing PMIDs are not fresh")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- 4. store v3: dedup, new rows, merge
def test_store_v3_rules():
    with temp_net():
        put(net_p2b.CACHE_P2B, store_v3.FULL_URL, F.signor_body())
        rows, ds = store_v3.full_rows()
        check([r["SIGNOR_ID"] for r in rows] == ["SIGNOR-FIX1", "SIGNOR-FIX2"] and rows[0]["PMID"] == "90001",
              "full_rows: one row per SIGNOR_ID (the first), short lines dropped")
        check(ds["url"] == store_v3.FULL_URL and len(ds["body_sha256"]) == 64, "the dataset record carries the URL and body hash")
    new = store_v3.new_rows_of(rows, {"SIGNOR-FIX1"})
    check([r["SIGNOR_ID"] for r in new] == ["SIGNOR-FIX2"], "a row already in store v2 (same SIGNOR_ID) is not added twice")
    maps = json.load(open(os.path.join(MM, "registry", "mappings-v2.json"), encoding="utf-8"))
    base, af = store_v3.new_candidates(rows, maps)
    check(len(base) == 2 and all(c["extraction"]["run_id"] == "P2C" and c["relation"] == "PHOSPHORYLATES" and c["site"] == "S30" for c in base),
          "new rows map by the P2 SIGNOR rules with run id P2C")
    check(all(a["relation"] == "ACTIVE_FORM" and a["ref"].endswith(":ACTIVE_FORM") for a in af), "ACTIVE_FORM candidates follow mappings-v2")

    def rec(sid, side="B", dbr="signor:SIGNOR-A", subj="uniprot:P0FIXK"):
        return {"stmt_id": sid, "side": side, "subject": {"id": subj}, "object": {"id": "uniprot:P0FIX1"},
                "evidence": {"db_record": dbr}}

    def cand(ref):
        return {"ref": ref, "route": "R1", "source": "SIGNOR", "subj": None, "obj": None}
    newrecs = [(cand("signor:SIGNOR-C"), rec("S-c", side="C", dbr="signor:SIGNOR-C"), [], False),
               (cand("signor:SIGNOR-Q"), rec("S-q", dbr="signor:SIGNOR-Q"), ["UNRESOLVED"], False),
               (cand("signor:SIGNOR-V"), rec("S-v2", dbr="signor:SIGNOR-V"), [], False),
               (cand("signor:SIGNOR-B"), rec("S-dup", dbr="signor:SIGNOR-B"), [], True),
               (cand("signor:SIGNOR-A"), rec("S-dup", dbr="signor:SIGNOR-A"), [], False)]
    import collections
    st = collections.Counter()
    adm, quar, cside, used, idx, qc, qr = store_v3.classify_new(newrecs, {"S-v2"}, st)
    states = {e["ref"]: e["state"] for e in idx}
    check(states == {"signor:SIGNOR-C": "C_SIDE", "signor:SIGNOR-Q": "QUARANTINED:UNRESOLVED", "signor:SIGNOR-V": "DUPLICATE_OF_V2",
                     "signor:SIGNOR-B": "MERGED", "signor:SIGNOR-A": "ADMITTED"}, "merge states: C-side, quarantined, duplicate of v2, merged, admitted")
    check(list(adm) == ["S-dup"] and json.loads(adm["S-dup"])["evidence"]["db_record"] == "signor:SIGNOR-A"
          and st["new_duplicate_of_v2"] == 1 and st["new_duplicate_stmt_ids_merged"] == 1, "duplicates keep the smaller serialisation; a v2 duplicate is not added")
    check(len(quar) == 1 and qc[("R1", "UNRESOLVED")] == 1 and len(cside) == 1 and "uniprot:P0FIXK" in used, "quarantine, c-side and used entities")
    check([e["swapped"] for e in idx if e["ref"] == "signor:SIGNOR-B"] == [True], "the swap flag is carried into the index")
    import passb
    calls, saved = [], passb.pubmed_records

    def fake_records(pmids, stats=None):
        calls.append((list(pmids), passb.BATCH))
        if len(calls) == 1:  # the first pass: the batch holding 91002 fails as a whole (an HTTP 400 outage)
            stats["pubmed_failed_batches"] = 1
            return {p: {"title": "t"} for p in pmids if p not in ("91002", "91003")}
        return {p: {"title": "t"} for p in pmids if p != "91003"}  # 91003: PubMed has no record
    passb.pubmed_records = fake_records
    try:
        st2, pst2 = collections.Counter(), {}
        got = store_v3.pubmed_with_retry(["91001", "91002", "91003"], st2, pst2)
    finally:
        passb.pubmed_records = saved
    check(sorted(got) == ["91001", "91002"] and calls[1] == (["91002", "91003"], passb.BATCH // 2) and passb.BATCH == 200
          and st2["new_pmids_retried"] == 2 and st2["new_pmids_retried_with_record"] == 1,
          "after a failed batch, PMIDs without a record are asked once more at half the batch size; the batch size is restored")


# ---------------------------------------------------------------- 5. items: STATEMENT, names, site_of
def test_items():
    ents = {"uniprot:P0FIXK": {"id": "uniprot:P0FIXK", "kind": "PROTEIN", "label": "FIXK"},
            "uniprot:P0FIX1": {"id": "uniprot:P0FIX1", "kind": "PROTEIN", "label": "FIXA"}}
    eq = {"protein": "P0FIX1", "site": "S30", "state": "VERIFIED", "positions": [
        {"sequence": "P0FIX1", "species": "HUMAN", "residue": "S", "position": 30},
        {"sequence": "Q0FIX1", "species": "MOUSE", "residue": "S", "position": 28}]}
    t = iv3.statement_text("uniprot:P0FIXK", "PHOSPHORYLATES", "uniprot:P0FIX1", "S30", ents, "+1", {"S30": eq})
    check(t == "FIXK —PHOSPHORYLATES→ FIXA; site S30 (also S28 in mouse Q0FIX1)", "STATEMENT renders the site with its equivalents")
    t2 = iv3.statement_text("uniprot:P0FIX1@S30:p", "ACTIVE_FORM", "uniprot:P0FIX1", None, ents, "+1", {"S30": eq})
    check(t2 == "FIXA phosphorylated at S30 (also S28 in mouse Q0FIX1) —ACTIVE_FORM (+1)→ FIXA", "a protein state renders its site the same way")
    r = {"relation": "FORMS_COMPLEX", "evidence": {"db_record": "signor:SIGNOR-X"}, "mechanism": {"site": None},
         "subject": {"id": "uniprot:P0FIX1"}, "object": {"id": "uniprot:P0FIXK"}}
    row = {"ENTITYA": "FIXK", "ENTITYB": "FIXA"}
    check(iv3.names_pair(r, row, {"signor:SIGNOR-X": {"swapped": True}}) == ("FIXA", "FIXK")
          and iv3.names_pair(r, row, {"signor:SIGNOR-X": {"swapped": False}}) == ("FIXK", "FIXA"), "names follow the FORMS_COMPLEX swap")
    raf = dict(r, relation="ACTIVE_FORM")
    check(iv3.names_pair(raf, row, {}) == ("FIXA", "FIXA"), "an ACTIVE_FORM statement takes ENTITYB's name at both ends")
    check(iv3.site_of({"mechanism": {"site": "S30"}, "subject": {"id": "uniprot:P0FIXK"}, "object": {"id": "uniprot:P0FIX1"}}) == ("P0FIX1", "S30", "MECHANISM")
          and iv3.site_of({"mechanism": {"site": None}, "subject": {"id": "uniprot:P0FIX1@T22:p"}, "object": {"id": "uniprot:P0FIX1"}}) == ("P0FIX1", "T22", "SUBJECT_STATE")
          and iv3.site_of({"mechanism": {"site": None}, "subject": {"id": "uniprot:P0FIXK"}, "object": {"id": "chebi:1"}}) is None,
          "site_of: mechanism site, protein state, none")


# ---------------------------------------------------------------- 6. R4(c)
def test_r4c():
    v2_text, agg, verdicts, univ, cutoffs, rule = F.r4c_inputs()
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2c-r4c-")
    paths = {}
    try:
        for name, content in (("V2", v2_text), ("AGG", agg), ("VERD", verdicts), ("UNIV", univ), ("CUTOFFS", cutoffs),
                              ("RULE", rule), ("RETR", {"fixture": True})):
            p = os.path.join(tmp, name.lower() + (".jsonl" if name in ("V2", "VERD") else ".json"))
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                if name == "V2":
                    f.write(content)
                elif name == "VERD":
                    f.write("".join(json.dumps(v) + "\n" for v in content))
                else:
                    json.dump(content, f)
            paths[name] = p
        saved = {k: getattr(derive_r4c, k) for k in paths}
        saved_get, saved_dc = derive_r4c.cached_get, derive_c.cached_get
        asked = []

        def fake_get(url, offline):
            asked.append(url)
            if "esummary" in url:
                ids = url.split("id=")[1].split("&")[0].replace("%2C", ",").split(",")
                return {"result": {"uids": ids, **{i: {"sortpubdate": F.DATES.get(i, "")} for i in ids}}}
            term = urllib_unquote(url)
            year = None
            for c in ("2005/12/31", "2010/12/31", "2015/12/31"):
                if c in term:
                    year = str(int(c[:4]) + 1)
            n = sum(v for (name, y), v in F.COMENTION.items() if y == year and f'"{name}"' in term)
            return {"esearchresult": {"count": str(n)}}
        for k, p in paths.items():
            setattr(derive_r4c, k, p)
        derive_r4c.cached_get = fake_get
        try:
            text, meta_text, meta = derive_r4c.build(offline=True)
        finally:
            for k, v in saved.items():
                setattr(derive_r4c, k, v)
            derive_r4c.cached_get, derive_c.cached_get = saved_get, saved_dc
        check(text.startswith(v2_text) and text.count("\n") == v2_text.count("\n") + 4, "c-facts-v3 = the v2 bytes unchanged, then 4 additions")
        adds = [json.loads(l) for l in text[len(v2_text):].splitlines()]
        ids = [a["perturbation"]["id"] for a in adds]
        check(ids == ["chembl:CHEMBLFIX2", "chembl:CHEMBLFIX3", "chembl:CHEMBLFIX5", "chembl:CHEMBLFIX6"],
              "rule: ELEVATED and not already SEED_CAUSE (FIX1 is; FIX4 MIXED and FIX8 NOT_ELEVATED stay out); sorted by derive_c's key")
        by = {a["perturbation"]["id"]: a for a in adds}
        f2 = by.get("chembl:CHEMBLFIX2") or {}
        check(sorted(f2.get("r4_pmid_dates", {})) == ["90021", "90022"] and f2.get("r4_first_published") == "2008-05-01",
              "evidence = CLEARED HIGHER papers only; dates from PubMed")
        check(f2.get("time_slices") == {"2006-01-01": {"role": "EXCLUDED_PRIOR_MENTION", "prior_records": 3},
                                        "2011-01-01": {"role": "IN_SLICE"}, "2016-01-01": {"role": "IN_SLICE"}},
              "EXCLUDED_PRIOR_MENTION before the first paper when a prior co-mention exists; IN_SLICE after it")
        f5 = by.get("chembl:CHEMBLFIX5") or {}
        check(f5.get("time_slices") == {"2006-01-01": {"role": "HELD_OUT", "prior_records": 0},
                                        "2011-01-01": {"role": "HELD_OUT", "prior_records": 0}, "2016-01-01": {"role": "IN_SLICE"}},
              "HELD_OUT before the first paper with no prior co-mention")
        f6 = by.get("chembl:CHEMBLFIX6") or {}
        check(f6.get("r4_pmid_dates") == {} and f6.get("r4_first_published") is None
              and [v["role"] for v in f6.get("time_slices", {}).values()] == ["UNDATED"] * 3, "a fact with no HIGHER paper is UNDATED at every cutoff")
        f3 = by.get("chembl:CHEMBLFIX3") or {}
        check([v["role"] for v in f3.get("time_slices", {}).values()] == ["IN_SLICE"] * 3, "a paper before every cutoff: IN_SLICE throughout")
        check(all(a["status"] == "R4C_RULE_V1" and a["edge_ids"] == [] and a["polarity"] == "POS" and a["effect"] == "CAUSE" for a in adds),
              "additions: CAUSE, POS, status R4C_RULE_V1, no G0 edge")
        check(f2.get("fact_id") == "CF-" + __import__("hashlib").sha256(b"chembl:CHEMBLFIX2|CAUSE|POS").hexdigest()[:10]
              and f2.get("role_full_run") == "SEED_CAUSE" and f2.get("comention_names") == ["fixtwo", "Fixtwobrand"],
              "fact id, role and co-mention names by derive_c's rules")
        ex = meta["expected_additions"]
        check(ex["unexpected"] == ["CHEMBLFIX3"] and ex["missing"] == ["CHEMBLFIX9"], "an unexpected and a missing addition are reported, not forced")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def urllib_unquote(u):
    import urllib.parse
    return urllib.parse.unquote_plus(u)


# ---------------------------------------------------------------- 7. UniProt check
def test_uniprot_check():
    used, oc = ucc.reactions({"P0FIXE": F.uca_entry()}, F.FakeChebi())
    rx = used.get(("P0FIXE", "RHEA:90001"))
    check(oc == {"USED": 1, "NO_PUBMED": 1} and rx and rx["substrates"] == ["chebi:900003"]
          and rx["products"] == ["chebi:900001", "chebi:900002"], "re-placed sides with the right-to-left direction")
    st = [F.uca_statement("S-ok1", "CATALYZES_CONVERSION", "chebi:900003"),
          F.uca_statement("S-ok2", "INCREASES_AMOUNT", "chebi:900001"),
          F.uca_statement("S-bad-side", "INCREASES_AMOUNT", "chebi:900003"),
          F.uca_statement("S-bad-pmid", "INCREASES_AMOUNT", "chebi:900001", pmid="80002"),
          F.uca_statement("S-bad-enzyme", "CATALYZES_CONVERSION", "chebi:900003", enzyme="uniprot:P0OTHER"),
          F.uca_statement("S-bad-rx", "CATALYZES_CONVERSION", "chebi:900003", rhea="RHEA:99999")]
    n, mism, missing = ucc.confirm(st, used)
    got = {m["stmt_id"]: m["failed"] for m in mism}
    check(n == 6 and got == {"S-bad-side": ["PARTICIPANT"], "S-bad-pmid": ["PMID"], "S-bad-enzyme": ["ENZYME"], "S-bad-rx": ["REACTION"]},
          "every planted mismatch is caught, by id and test; the two true statements confirm")
    check(missing == ["P0FIXE#RHEA:90001:INCREASES_AMOUNT:chebi:900002"], "an expected statement with none in the store is listed apart")


# ---------------------------------------------------------------- 8. route states (P7)
def test_routes():
    chembl = {"statements_checked": 3, "all_confirmed": True}
    p2b = {"va": {"R2-V1": {"precision": 0.4}, "R2-V2": {"precision": 0.3}}}
    good_sig = {"precision": 0.95, "floor": 0.9, "state": "COMPLETE", "wilson95": [0.89, 0.98]}

    def st(cal, sig, uca):
        return {r["route"]: r["state"] for r in p2c_report.route_states(cal, sig, uca, chembl, p2b)}
    base = st({"verdict": "PASS"}, good_sig, {"statements_checked": 18, "mismatch_count": 0})
    check(base == {"R1-ChEMBL": "TRAVERSE", "R1-UniProt-CA": "TRAVERSE", "R1-SIGNOR": "TRAVERSE", "R2": "GATED", "R3": "GATED"},
          "all measurements pass: ChEMBL, UniProt CA and SIGNOR TRAVERSE; R2 and R3 GATED")
    check(st({"verdict": "PASS"}, good_sig, {"statements_checked": 18, "mismatch_count": 1})["R1-UniProt-CA"] == "GATED", "a UniProt mismatch gates the route")
    check(st({"verdict": "PASS"}, good_sig, None)["R1-UniProt-CA"] == "GATED", "no UniProt check file: GATED")
    check(st({"verdict": "PASS"}, good_sig, {"statements_checked": 0, "mismatch_count": 0})["R1-UniProt-CA"] == "GATED", "a check of no statement: GATED")
    check(st({"verdict": "FAIL"}, good_sig, None)["R1-SIGNOR"] == "GATED", "calibration FAIL gates SIGNOR")
    check(st({"verdict": "UNDERPOWERED"}, good_sig, None)["R1-SIGNOR"] == "GATED", "calibration UNDERPOWERED gates SIGNOR")
    check(st({"verdict": "INCOMPLETE"}, good_sig, None)["R1-SIGNOR"] == "GATED", "calibration INCOMPLETE gates SIGNOR")
    check(st({"verdict": "PASS"}, dict(good_sig, precision=0.8999), None)["R1-SIGNOR"] == "GATED", "precision below the floor gates SIGNOR")
    check(st({"verdict": "PASS"}, dict(good_sig, precision=0.9), None)["R1-SIGNOR"] == "TRAVERSE", "precision at the floor traverses")
    check(st({"verdict": "PASS"}, dict(good_sig, precision=None, state="NOT_DRAWN"), None)["R1-SIGNOR"] == "GATED", "no precision: GATED")
    check(st({"verdict": "PASS"}, dict(good_sig, state="INCOMPLETE"), None)["R1-SIGNOR"] == "GATED", "an incomplete R1-SIGNOR panel: GATED")
    rows = p2c_report.route_states({"verdict": "PASS"}, good_sig, None, chembl, p2b)
    check(all(r.get("basis_file") for r in rows), "every route row cites its file")


def test_panel():
    env = dict(os.environ, MM_RUN="P2C")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p2c.mjs")], capture_output=True, text=True, env=env, encoding="utf-8")
    check(r.returncode == 0 and "selftest PASS" in r.stdout, "panel statement-check-v3 self-test: " + (r.stdout.strip().splitlines() or ["(no output)"])[-1])


def main():
    test_net_p2c()
    test_peptides_and_sites()
    test_fresh_papers()
    test_store_v3_rules()
    test_items()
    test_r4c()
    test_uniprot_check()
    test_routes()
    test_panel()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else f"selftest FAIL ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
