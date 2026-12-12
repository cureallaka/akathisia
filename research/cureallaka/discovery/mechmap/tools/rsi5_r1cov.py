"""RSI-5 R1 coverage builder (HANDOFF-2026-10-13e T2 and the T3 pre-step; P1, P3, P4, R7-2, D-026).

    py -B discovery/mechmap/tools/rsi5_r1cov.py            # fetch what §1.2 + D-026 allow (cached), write runs/RSI-5/pairs-t2.json
    py -B discovery/mechmap/tools/rsi5_r1cov.py --offline  # the same from the caches only (no request)
    py -B discovery/mechmap/tools/rsi5_r1cov.py --check    # offline rebuild, compare pairs-t2.json

Candidates are tools/r1_chembl.py's own `candidates()` (P1, unedited) over the coverage drugs, with its two
data readers swapped for the RSI-5 fetch (rsi5_fetch.load(): the mechanism records and the affinity lines of
engagement.affinity()'s filter); r1_chembl.affinity_lines() is never called (it reads affinity-v1.jsonl, P4).
Resolution follows tools/store.py's R1 path: the target through resolve.chembl_target (P6 by type, every
quarantine kept), the SLC rule, quant_for, NO_QUANT, store.py's PubMed step (the PMIDs of candidates with no reason
yet, in PMID order, efetch batches of passb.BATCH read by passb.parse_pubmed; a mechanism's PMID is its
earliest-published candidate with a record; side by passb.side; tier by store.pubclass), record_of's R1 branch,
validate.check, one record per stmt_id, side C kept out of the statements (store.py's c-side). D-026 widened §1.2
for this cycle (E-utilities efetch, ChEMBL molecule.json, Complex Portal); where a choice remains, the conservative
reading holds and is counted:
- drug subject: the coverage drug's store/rsi4 DRUG entity; molecule.json serves only r1_chembl's REGISTRY
  first_approval (candidates() runs once to learn the drugs it asks for, then again with their records);
- PubMed: NOT_ROUTED is not applied (it marks an E-utilities cap, not an R1 rule): a PMID with no record keeps
  store.py's no-record path (pmid = the first candidate, side B, tier None) and is counted; a V3 BINDS line without
  a record keeps its chosen ChEMBL document's year (YYYY-01-01, r1_chembl's year convention);
- Complex Portal: net.py's existing cache first, then one request per member accession resolve.complex_portal asks
  for; no unique curated human match leaves the complex on resolve's member-set id (counted).
T2 writes only runs/RSI-5/pairs-t2.json (R7-2: the list is checked before T3 builds store/r1cov); statements
are built in memory, labelled R1COV_CANDIDATE with run id RSI5 (P3). No verdicts here. Exit 1 when a pair
that resolved has an empty entity label.
"""
import collections
import hashlib
import json
import os
import sys
import urllib.parse
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402
import rsi5_fetch as F  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402
import r1_chembl  # noqa: E402
import store as S  # noqa: E402  (base_record, VOCAB, pubclass, validate: store.py's R1 pattern)
import validate  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402
from resolve import Lookups, Quarantine, Resolver  # noqa: E402

net.set_offline(True)  # net.py serves its existing cache only; RSI-5's requests go through rsi5_fetch.page()
MM = F.MM
RUNS = F.RUNS
OUT = os.path.join(RUNS, "pairs-t2.json")
PAIRS_T1 = F.PAIRS
ENTITIES = F.STORE_ENTITIES
F.HEARTBEAT = os.path.join(MM, "work", "rsi5", "r1cov-heartbeat.json")  # never the T1 fetch's heartbeat
LABEL = "R1COV_CANDIDATE"
RUN_ID = "RSI5"
RELEASE = "ChEMBL REST (release not recorded: §1.2 has no status endpoint)"
STATEMENT, QUARANTINED, C_SIDE = "STATEMENT", "QUARANTINED", "C_SIDE"
TARGETLESS = F.TARGETLESS
PUBMED = passb.EFETCH + "?db=pubmed&retmode=xml&tool=" + passb.TOOL + "&id="
COMPLEX_WS = "https://www.ebi.ac.uk/intact/complex-ws/search/%s?format=json"  # resolve.Lookups.complexes' URL
EXTERNAL = ("pubmed_efetch", "chembl_molecule", "complex_portal")  # D-026 rulings a and b
INPUTS = ("registry/r1-coverage-v1.json", "runs/RSI-5/fetch.json", "runs/RSI-5/pairs-t1.json",
          "registry/mappings-v1.json", "registry/vocab-v2.json", "store/rsi4/entities.jsonl")


class R5Lookups(Lookups):
    """resolve.Lookups over the RSI-5 fetch: ChEMBL targets and documents from it (a miss is None, never a request);
    molecules, PubMed records, UniProt search and Complex Portal through rsi5_fetch.page() (cached in
    work/cache/rsi5, ledger requests.jsonl, caps rsi5_fetch.CAPS and NAME_CAPS). Anything already in self.mol,
    self.pm or self.cp is never requested (the self-test pre-loads its fixtures there)."""

    def __init__(self, data, offline):
        super().__init__()
        self.offline = offline
        self.tgt.update(data["targets"])
        self.doc.update(data["documents"])
        self.pages = collections.Counter()
        self.attempts = 0
        self.molecules_asked = set()
        self.pm = {}  # pmid -> passb record, None when PubMed returned none
        self.cp_lookup = {}  # accession -> NET_CACHE | RSI5_FETCH | UNAVAILABLE | CAP
        self.ext_pages = collections.Counter()
        self.ext_attempts = collections.Counter()
        self.pubmed_parse_failures = 0

    def _chembl_in(self, endpoint, field, ids, key, store, idkey):
        for i in ids:
            if i:
                store.setdefault(i, None)

    def _ext(self, name, url):
        st, j, meta = F.page(name, url, self.offline)
        self.ext_pages[name + ":" + st] += 1
        self.ext_attempts[name] += meta.get("attempts", 0)
        return (j if st == "ok" else None), st

    def molecule(self, mid):
        self.molecules_asked.add(mid)
        return self.mol.get(mid)

    def fetch_molecules(self, ids):
        todo = sorted({i for i in ids if i} - set(self.mol), key=F.num)
        for i in range(0, len(todo), 50):
            chunk = todo[i:i + 50]
            j, _ = self._ext("chembl_molecule", F.CHEMBL + "molecule.json?molecule_chembl_id__in=" + ",".join(chunk)
                             + "&limit=1000")
            for r in (j or {}).get("molecules", []):
                self.mol[r["molecule_chembl_id"]] = r
            for c in chunk:
                self.mol.setdefault(c, None)

    def pubmed_records(self, pmids):
        """passb.pubmed_records' batches through rsi5_fetch.page(): pmid -> record for every PMID PubMed returns."""
        want = {str(p) for p in pmids if str(p).isdigit()}
        todo = sorted(want - set(self.pm), key=int)
        for i in range(0, len(todo), passb.BATCH):
            chunk = todo[i:i + passb.BATCH]
            body, _ = self._ext("pubmed_efetch", PUBMED + ",".join(chunk))
            recs = {}
            if body is not None:
                try:
                    recs = passb.parse_pubmed(body)
                except ET.ParseError:
                    self.pubmed_parse_failures += 1
            for p in chunk:
                self.pm[p] = recs.get(p)
        return {p: self.pm[p] for p in sorted(want, key=int) if self.pm.get(p)}

    def _get_json(self, url):
        if urllib.parse.urlsplit(url).hostname != "rest.uniprot.org":
            raise PermissionError("RSI5_R1COV no request outside §1.2: " + url[:80])
        st, j, meta = F.page("uniprot_search", url, self.offline)
        self.pages[st] += 1
        self.attempts += meta.get("attempts", 0)
        if st == "cap":
            self.cap_hits += 1
            return None
        if st != "ok":
            self.http_failures += 1
            return None
        return j

    def complexes(self, acc):
        if acc not in self.cp:
            try:
                super().complexes(acc)
                self.cp_lookup[acc] = "NET_CACHE"
            except net.CacheMiss:
                j, st = self._ext("complex_portal", COMPLEX_WS % urllib.parse.quote(acc))
                self.cp[acc] = (j or {}).get("elements") or []
                self.cp_lookup[acc] = "RSI5_FETCH" if st == "ok" else st.upper()
        return self.cp[acc]


def store_drugs():
    with open(ENTITIES, encoding="utf-8") as f:
        return {e["id"]: e.get("label") or "" for e in map(json.loads, f) if e.get("kind") == "DRUG"}


def candidates(data, lk, maps):
    """r1_chembl.candidates() itself, its readers swapped for the RSI-5 fetch (P1, P4)."""
    seeds = {"rows": [{"source": "A_SEED_DRUG", "id": "chembl:" + d} for d in data["drugs"]]}
    mech = {d: sorted(ms, key=lambda m: m.get("mec_id") or 0) for d, ms in data["mechanisms"].items()}

    def affinity(drugs):
        ds = set(drugs)
        return [a for a in data["affinity"] if a["chembl"] in ds]
    saved = r1_chembl.mechanisms, r1_chembl.affinity_lines
    r1_chembl.mechanisms, r1_chembl.affinity_lines = (lambda d: mech.get(d, [])), affinity
    try:
        return r1_chembl.candidates(seeds, maps, lk, RELEASE, RUN_ID)
    finally:
        r1_chembl.mechanisms, r1_chembl.affinity_lines = saved


def prefetch(res, lk, tids):
    """Batch the UniProt lookups chembl_target will need (accessions; orthologue and FPLX genes) so the
    cycle's 10 UniProt requests suffice; anything missed is looked up (and capped) during resolution."""
    comps = lambda t: [c.get("accession") for c in (lk.tgt.get(t) or {}).get("target_components") or [] if c.get("accession")]  # noqa: E731
    accs = sorted({a for t in tids for a in comps(t)})
    lk.prefetch_accessions(accs)
    genes = {e["gene"] for e in (lk.acc.get(a.split("-")[0]) for a in accs) if e and e["taxon"] != 9606 and e["gene"]}
    for t in tids:
        if (lk.tgt.get(t) or {}).get("target_type") in ("PROTEIN FAMILY", "SELECTIVITY GROUP"):
            syms = {str(e["gene"]).upper() for e in (lk.acc.get(a.split("-")[0]) for a in comps(t)) if e and e["gene"]}
            fpl = res.fplx_symbol_sets().get(tuple(sorted(syms)))
            if fpl and len(fpl) == 1:
                genes.update(res.fp.closure(fpl[0]))
    lk.prefetch_genes(sorted(genes))


def resolve_all(cands, data, res, drugs):
    """tools/store.py's R1 step 3 (resolution, SLC rule, quant, NO_QUANT) and the V3 BINDS document year."""
    amap = {r["action_type"]: r for r in S.load_registry("mappings-v1.json")["chembl_action_types"]}
    tres = {}

    def target(tid):
        if tid not in tres:
            try:
                tres[tid] = res.chembl_target(tid)
            except Quarantine as q:
                tres[tid] = q
            except Exception as e:  # store.py: an unexpected input shape is quarantined and counted, never guessed
                tres[tid] = Quarantine("UNRESOLVED", "resolution_exception:" + type(e).__name__)
        return tres[tid]
    aff = {(a["chembl"], a["target_chembl_id"]): a for a in data["affinity"]}
    tgt_entity_of = {}
    for c in cands:
        c["reasons"] = [c["map_reason"]] if c.get("map_reason") else []
        c["s_id"] = c["o_id"] = c["s_iso"] = c["o_iso"] = None
        if c["reasons"]:
            continue
        if "chembl:" + c["drug"] in drugs:
            c["s_id"] = "chembl:" + c["drug"]
        else:
            c["reasons"].append("UNRESOLVED")
        t = target(c["target"])
        if isinstance(t, Quarantine):
            c["reasons"].append(t.reason)
        else:
            c["o_id"], c["species_fixed"] = t[0]["id"], t[1]
            tgt_entity_of[c["target"]] = c["o_id"]
    rel = S.VOCAB["relations"]
    for c in cands:
        if c["source"] == "CHEMBL_MECHANISM" and c.get("relation"):
            row = amap.get(c["action_type"]) or {}
            te = res.entities.get(c["o_id"]) if c["o_id"] else None
            if row.get("relation_if_target_gene_starts_SLC") and te and te["kind"] == "PROTEIN" and str(te["label"]).upper().startswith("SLC"):
                c["relation"] = row["relation_if_target_gene_starts_SLC"]
            if rel.get(c["relation"], {}).get("quant"):
                c["quant"] = r1_chembl.quant_for(c["drug"], c["target"], (te or {}).get("members"), aff, tgt_entity_of)
        if c.get("relation") and rel.get(c["relation"], {}).get("quant") and not c.get("quant"):
            c["reasons"].append("NO_QUANT")
        if c["source"] == "CHEMBL_BINDS" and c.get("verification") == "V3" and not c.get("published"):
            doc = data["documents"].get(c["db_record"].split(":", 1)[1]) or {}
            c["published"] = "%04d-01-01" % doc["year"] if doc.get("year") else None
    return tres


def pass_b(cands, records):
    """tools/store.py's step 5 for R1: the PMID (a mechanism's earliest-published candidate with a record), side, record."""
    for c in cands:
        cand_pm = [p for p in c.get("pmid_candidates", []) if p in records]
        if c["source"] == "CHEMBL_MECHANISM" and c.get("pmid_candidates"):
            cand_pm.sort(key=lambda p: (records[p]["published"] or "9999", int(p)))
        c["pmid"] = cand_pm[0] if cand_pm else (c["pmid_candidates"][0] if c.get("pmid_candidates") else None)
        rec = records.get(c["pmid"]) if c["pmid"] else None
        c["side"] = passb.side(rec) if rec else "B"
        c["pubmed"] = rec


def record_of(c, pc):
    """store.py record_of's R1 branch (published from the PubMed record first; tier by pubclass, REGISTRY's ceiling);
    validated before the RSI-5 label is added."""
    r = S.base_record(c)
    r["subject"] = {"id": c["s_id"]} if c["s_id"] else None
    r["object"] = {"id": c["o_id"]} if c["o_id"] else None
    r["relation"] = c.get("relation")
    r["sign"] = S.VOCAB["relations"].get(c.get("relation") or "", {}).get("sign")
    r["quant"] = c.get("quant")
    rec = c.get("pubmed")
    ev = {"pmid": c["pmid"], "db_record": c.get("db_record"), "published": (rec or {}).get("published") or c.get("published")}
    tclass = pc.get(c["pmid"]) if c["pmid"] else None
    r["context"]["species"] = c.get("species_fixed") or "NOT_STATED"
    r["labels"]["source_class"] = c.get("source_class")
    if c.get("source_class") == "REGISTRY":
        r["labels"]["tier"] = S.VOCAB["source_class_ceiling"]["REGISTRY"]
    else:
        r["labels"]["tier"] = (tclass or {}).get("tier")
    ev["locus"], ev["verification"] = "DATABASE", c["verification"]
    r["evidence"] = {k: v for k, v in ev.items() if v is not None}
    r["side"] = c["side"]
    r["stmt_id"] = stmt_id(r)
    reasons = list(c["reasons"])
    if not reasons and not (r["subject"] and r["object"] and r["relation"]):
        reasons.append("UNRESOLVED")
    if not reasons:
        errs = validate.check(r)
        if errs:
            reasons.append("VALIDATION_" + errs[0][0])
    r["rsi5"] = {"label": LABEL}
    return r, reasons


def build(data, lk, maps=None, pairs_t1=None, keep=None):
    """(statements, quarantined, pair rows, counts, errors) for the fetched data; no file is written. `keep`, a dict,
    receives the resolver as keep["res"] (rsi5_store.py writes its entities)."""
    maps = maps or S.load_registry("mappings-v1.json")
    drugs = store_drugs()
    res = Resolver(lk)
    if keep is not None:
        keep["res"] = res
    cands = candidates(data, lk, maps)
    if lk.molecules_asked - set(lk.mol):  # D-026 (a): REGISTRY first_approval, then candidates() with the records
        lk.fetch_molecules(lk.molecules_asked)
        cands = candidates(data, lk, maps)
    targetless = [c for c in cands if c["source"] == "CHEMBL_MECHANISM" and not c.get("target")]
    cands = [c for c in cands if c.get("target")]  # ruling 2: TARGETLESS_MECHANISM lines are counted only
    tids = sorted({c["target"] for c in cands} | {p["target"]["chembl_id"] for p in (pairs_t1 or [])}, key=F.num)
    prefetch(res, lk, tids)
    tres = resolve_all(cands, data, res, drugs)
    pmids = {str(p) for c in cands if not c["reasons"] for p in c.get("pmid_candidates", [])}
    records = lk.pubmed_records(pmids)
    pc = S.pubclass(records) if records else {}
    pass_b(cands, records)
    pm = {"pmids_asked": len(pmids), "records": len(records), "parse_failures": lk.pubmed_parse_failures,
          "lines_pmid_without_record": sum(1 for c in cands if c["pmid"] in pmids and c["pubmed"] is None),
          "not_routed_applied": False}
    stmts, quar, cside, seen, dup, lines = [], [], 0, set(), 0, collections.defaultdict(list)
    for c in cands:
        r, reasons = record_of(c, pc)
        status = QUARANTINED if reasons else (C_SIDE if r["side"] == "C" else STATEMENT)
        if status == STATEMENT and r["stmt_id"] in seen:
            dup += 1
            status = "DUPLICATE_STMT_ID"
        lines[(c["drug"], c["target"])].append({
            "source": c["source"], "ref": c["ref"], "action_type": c.get("action_type"), "relation": c.get("relation"),
            "verification": c.get("verification"), "source_class": c.get("source_class"), "pmid": c["pmid"],
            "published": r["evidence"].get("published"), "tier": r["labels"]["tier"], "side": r["side"],
            "status": status, "reasons": reasons, "stmt_id": r["stmt_id"]})
        if status == STATEMENT:
            seen.add(r["stmt_id"])
            stmts.append(r)
        elif status == QUARANTINED:
            quar.append({"reason": reasons[0], "reasons": reasons, "source": c["source"], "ref": c["ref"], "record": r})
        elif status == C_SIDE:
            cside += 1
    rows, errors = [], []
    for p in pairs_t1 or []:
        d, tid = p["drug"]["chembl_id"], p["target"]["chembl_id"]
        row = json.loads(json.dumps(p))
        if row["drug"]["pref_name"] == F.NO_PREF_NAME:  # orchestrator ruling 1 (S2), as D-024 for drugs without rows
            row["drug"]["pref_name"] = drugs.get("chembl:" + d, "")
            row["drug"]["label_source"] = "store/rsi4 entities.jsonl label (ChEMBL molecule_pref_name absent; ruling 1)"
        t = tres.get(tid)
        if t is None:
            t = tres[tid] = _resolve_one(res, tid)
        if isinstance(t, Quarantine):
            row["resolved"] = None
            row["quarantine"] = {"reason": t.reason, "detail": t.detail}
        else:
            e, species = t
            row["resolved"] = {"entity_id": e["id"], "entity_label": e.get("label"), "entity_kind": e["kind"],
                               "resolved_by": e["resolved_by"], "species": species}
            if e["kind"] == "COMPLEX":
                ms = sorted(m.split(":", 1)[1] for m in e.get("members", []))
                row["resolved"]["complex_portal"] = {
                    "result": "FOUND" if e["id"].startswith("cx:CPX-") else "NO_UNIQUE_MATCH",  # resolve: cx:<CPX> | cx:<members>
                    "lookup": lk.cp_lookup.get(ms[0], "NOT_ASKED") if ms else "NO_MEMBERS"}
            row["quarantine"] = None
            if not str(e.get("label") or "").strip():
                errors.append({"drug": d, "target": tid, "entity_id": e["id"]})
        ls = lines.get((d, tid), [])
        row["lines"] = ls
        row["rows"] = sum(1 for x in ls if x["status"] == STATEMENT)
        row["relations"] = sorted({x["relation"] for x in ls if x["status"] == STATEMENT and x["relation"]})
        rows.append(row)
    rows.sort(key=lambda r: (-r["rows"], F.num(r["drug"]["chembl_id"]), F.num(r["target"]["chembl_id"])))
    counts = count(cands, targetless, stmts, quar, cside, dup, rows, lk, errors, pm)
    return stmts, quar, rows, counts, errors


def _resolve_one(res, tid):
    try:
        return res.chembl_target(tid)
    except Quarantine as q:
        return q
    except Exception as e:
        return Quarantine("UNRESOLVED", "resolution_exception:" + type(e).__name__)


def count(cands, targetless, stmts, quar, cside, dup, rows, lk, errors, pm):
    C = collections.Counter
    src = lambda c: "mechanism" if c["source"] == "CHEMBL_MECHANISM" else "binds"  # noqa: E731
    ok = [r for r in rows if r["resolved"]]
    st_lines = [x for r in rows for x in r["lines"] if x["status"] == STATEMENT]
    by_source_tier = collections.defaultdict(C)
    for x in st_lines:
        by_source_tier[x["source"]][str(x["tier"])] += 1
    cx = [r["resolved"]["complex_portal"] for r in ok if r["resolved"].get("complex_portal")]
    asked = sorted(lk.molecules_asked)
    return {
        "unit": "lines (one mechanism record or one affinity line = one candidate), statements, edges (distinct drug -> "
                "target pairs), drugs, requests",
        "candidate_lines": dict(C(src(c) for c in cands)),
        "targetless_mechanism_lines": {"n": len(targetless), "unit": "lines", "rule": "ruling 2: counted only, no pair, "
                                       "no statement", "action_types": sorted({c.get("action_type") or "" for c in targetless})},
        "blocker_lines_unmapped": {"n": sum(1 for c in cands if c.get("action_type") == "BLOCKER"), "unit": "lines",
                                   "rule": "ruling 3 / C1: mappings-v1.json chembl_action_types has no BLOCKER"},
        "statements": {"n": len(stmts), "unit": "statements",
                       "by_source": dict(sorted(C(x["source"] for x in st_lines).items())),
                       "by_relation": dict(sorted(C(s["relation"] for s in stmts).items())),
                       "by_verification": dict(sorted(C(s["evidence"]["verification"] for s in stmts).items())),
                       "by_source_class": dict(sorted(C(s["labels"]["source_class"] for s in stmts).items())),
                       "by_tier": dict(sorted(C(str(s["labels"]["tier"]) for s in stmts).items())),
                       "by_source_tier": {k: dict(sorted(v.items())) for k, v in sorted(by_source_tier.items())},
                       "with_pmid": sum(1 for s in stmts if s["evidence"].get("pmid")),
                       "with_published": sum(1 for s in stmts if s["evidence"].get("published")),
                       "tier_none": sum(1 for s in stmts if s["labels"]["tier"] is None)},
        "c_side_lines": {"n": cside, "unit": "lines", "rule": "store.py: passb.side C, no reason -> c-side, not a statement"},
        "duplicate_stmt_id_lines": dup,
        "quarantined_lines": {"n": len(quar), "unit": "lines", "by_reason": dict(sorted(C(q["reason"] for q in quar).items()))},
        "drugs_with_a_statement": len({s["subject"]["id"] for s in stmts}),
        "pairs": {"n": len(rows), "unit": "edges", "resolved": len(ok),
                  "quarantined_by_reason": dict(sorted(C(r["quarantine"]["reason"] for r in rows if r["quarantine"]).items())),
                  "resolved_by_entity_kind": dict(sorted(C(r["resolved"]["entity_kind"] for r in ok).items())),
                  "with_rows": sum(1 for r in rows if r["rows"]),
                  "complex_portal": dict(sorted(C("%s/%s" % (x["result"], x["lookup"]) for x in cx).items())),
                  "resolved_with_an_empty_entity_label": len(errors)},
        "lookups": {"uniprot_pages_by_status": dict(sorted(lk.pages.items())), "uniprot_attempts_in_cache_metas": lk.attempts,
                    "uniprot_cap_hits": lk.cap_hits, "uniprot_http_failures": lk.http_failures,
                    "d026_pages_by_status": dict(sorted(lk.ext_pages.items())),
                    "d026_attempts_in_cache_metas": dict(sorted(lk.ext_attempts.items())),
                    "molecules": {"asked": len(asked), "with_record": sum(1 for m in asked if lk.mol.get(m)),
                                  "with_first_approval": sum(1 for m in asked if (lk.mol.get(m) or {}).get("first_approval"))},
                    "pubmed": pm,
                    "complex_portal_lookups": dict(sorted(C(lk.cp_lookup.values()).items()))},
    }


def sha(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def document(offline):
    data = F.load()
    if data is None:
        raise SystemExit("rsi5_fetch.load(): the fetch is not VALID")
    with open(PAIRS_T1, encoding="utf-8") as f:
        t1 = json.load(f)
    lk = R5Lookups(data, offline)
    _, _, rows, counts, errors = build(data, lk, pairs_t1=t1["pairs"])
    doc = {"schema": "mechmap/rsi5-pairs-t2/v2",
           "brief": "HANDOFF-2026-10-13e.md T2 (R7-2; rulings 1-3 of S2) and the T3 pre-step (D-026 rulings a-c)",
           "tool": "tools/rsi5_r1cov.py", "command": "py -B discovery/mechmap/tools/rsi5_r1cov.py",
           "check": "py -B discovery/mechmap/tools/rsi5_r1cov.py --check",
           "inputs_sha256": {k: sha(k) for k in INPUTS},
           "unit": "edges: pairs-t1.json's rows, each with its resolved store entity (resolve.chembl_target) or its "
                   "quarantine, and its lines (source, relation, verification, pmid, published, tier, side, status); "
                   "rows = its lines that become statements; sorted by rows (descending), then drug and target ChEMBL "
                   "number. No verdicts.",
           "choices": __doc__.split("Resolution follows", 1)[1].split("T2 writes", 1)[0].strip(),
           "counts": counts, "empty_entity_label_pairs": errors, "pairs": rows}
    return doc, errors


def main():
    a = sys.argv[1:]
    if a not in ([], ["--offline"], ["--check"]):
        sys.exit(__doc__)
    offline = bool(a)
    G.install(urls=() if offline else ("uniprot_search",) + EXTERNAL)
    doc, errors = document(offline)
    if a == ["--check"]:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == F.text(doc)
        print("identical" if same else "DIFFERS")
        sys.exit(0 if same and not errors else 1)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(F.text(doc))
    print(json.dumps(doc["counts"], sort_keys=True))
    if errors:
        print("R7-2: %d resolved pairs have an empty entity label" % len(errors), file=sys.stderr)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
