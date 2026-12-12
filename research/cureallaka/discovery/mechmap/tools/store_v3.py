"""Store v3 (HANDOFF-2026-10-05c P2; SPEC v1.3 §17): store v2 plus every row of SIGNOR's full human dataset.

    py -B discovery/mechmap/tools/store_v3.py build            # offline: a cache miss is an error
    py -B discovery/mechmap/tools/store_v3.py build --online   # T2: phase 2 fills the caches it needs (profile P2C)
    py -B discovery/mechmap/tools/store_v3.py --check          # rebuild offline to a temp dir, compare bytes

Phase 1: store_v2.build, unchanged and offline, into a scratch directory under work/ (profile P2C reads the P2b
and P2 roots, which hold every request P2b made, so this is P2b's offline build). Its tracked files must equal
store/v2/ byte for byte (LF-normalised, as store_v2 --check compares them; the manifest carries the work files'
hashes), else the build stops. Hooks around store_v2's names capture, without changing its output: the resolver
and ChEBI cache it builds, the PubMed records it reads, and for every SIGNOR candidate the stmt_id store.record_of
gave it and whether the FORMS_COMPLEX order (store_v2.second_pass) swapped its ends.
Phase 2: the rows of the full human dataset (getData.php?organism=9606, one request, cached in P2b) whose
SIGNOR_ID no P2 SIGNOR query returned (r1_signor.all_rows over seeds-v1: the rows store v2 holds) are new. They
are mapped by the P2 SIGNOR rules (r1_signor.candidates, P2 brief P8) with mappings-v2.json and run id P2C, plus
their ACTIVE_FORM rows (cands_v2.signor_active_form, P2b brief P5), and resolved with phase 1's resolver
(store_v2.prefetch_new, resolve_all, second_pass). PubMed: a PMID phase 1 read keeps phase 1's record (its
routing and date); every other PMID the new candidates cite is fetched (passb.pubmed_records, numeric order),
routed (passb.side, P2 brief P4) and dated. ChEBI normalisation (store_v2.normalise, vocab-v3), records by
store.record_of with the sign rule of store_v2, validate_v3 on every record (a failure quarantines it).
Merge: store v2's admitted records unchanged; a new record whose stmt_id store v2 admitted is not added
(DUPLICATE_OF_V2, counted); duplicates among new records merge as store v2 merges them (the smaller
serialisation is kept). Quarantine and c-side: store v2's plus the new rows'. Admission for R2: store/v2's
admission file, byte for byte. Entities: store v2's set plus the ends of the new records (the resolver merges a
new row's names into an existing entity; such v2 entities are counted).
Outputs in work/store-v3/: statements.jsonl, quarantine.jsonl, c-side.jsonl, pubmed-titles.json,
pubmed-abstracts-r1.json, p7-candidates.json (store v2's), signor-index.jsonl (one line per SIGNOR candidate of
either phase: ref, signor_id, phase, stmt_id, swapped, state; read by the P2c item builders). Tracked in
store/v3/: the projection, entities.jsonl, quarantine-counts.json, the admission file, manifest.json.
Sorted keys, LF, UTF-8, no wall-clock time.
"""
import collections
import hashlib
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import admission  # noqa: E402
import cands_v2  # noqa: E402
import net  # noqa: E402
import net_p2c  # noqa: E402
import passb  # noqa: E402
import r1_signor  # noqa: E402
import store  # noqa: E402
import store_v2  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import stmt_id  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK = os.path.join(MM, "work")
WORK_V3 = os.path.join(WORK, "store-v3")
STORE_V3 = os.path.join(MM, "store", "v3")
RUN_ID = "P2C"
FULL_URL = "https://signor.uniroma2.it/getData.php?organism=9606"
WORK_FILES = ["statements.jsonl", "quarantine.jsonl", "c-side.jsonl", "pubmed-titles.json", "pubmed-abstracts-r1.json",
              "p7-candidates.json", "signor-index.jsonl"]
TOOLS_V3 = store_v2.TOOLS_V2 + ["net_p2c.py", "store_v3.py"]


def progress(msg):
    sys.stderr.write("store_v3: " + msg + "\n")
    sys.stderr.flush()


def sha_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- the full human dataset
def full_rows():
    """(rows deduplicated by SIGNOR_ID in file order, the cached record's sha256 and fetch date)."""
    rec = net.get(FULL_URL, timeout=600)
    if rec["status"] != 200:
        raise net.ToolFailure("SIGNOR full human dataset: HTTP " + str(rec["status"]))
    seen, rows = set(), []
    for line in rec["body"].split("\n"):
        if not line.strip():
            continue
        f = line.rstrip("\r").split("\t")
        if len(f) < 28:
            continue
        r = dict(zip(r1_signor.FIELDS, f[:28]))
        if r["SIGNOR_ID"] not in seen:
            seen.add(r["SIGNOR_ID"])
            rows.append(r)
    return rows, {"url": FULL_URL, "body_sha256": sha_text(rec["body"]), "fetched": rec.get("fetched")}


def v2_signor_ids(seeds):
    """SIGNOR_IDs of the rows store v2 holds (P2's per-seed queries, cached)."""
    rows, _ = r1_signor.all_rows(seeds)
    return {r["SIGNOR_ID"] for r in rows}


def new_rows_of(rows, v2ids):
    """Rows of the full dataset whose SIGNOR_ID store v2 does not hold (each row once: full_rows deduplicates)."""
    return [r for r in rows if r["SIGNOR_ID"] not in v2ids]


def new_candidates(new_rows, maps):
    """P2 SIGNOR candidates of the new rows (run id P2C), then their ACTIVE_FORM candidates."""
    saved = r1_signor.all_rows
    r1_signor.all_rows = lambda seeds: (new_rows, [])
    try:
        base = r1_signor.candidates(None, maps, RUN_ID)
    finally:
        r1_signor.all_rows = saved
    return base, cands_v2.signor_active_form(base, maps)


def signor_id_of(ref):
    return ref.split(":")[1]


# ---------------------------------------------------------------- phase 1 (store v2, captured)
class Phase1:
    """Hooks around store_v2.build's names; restored by uninstall()."""

    def __init__(self):
        self.res = self.ch = None
        self.records = {}
        self.signor = []
        self._swap = {}
        self._saved = {}

    def install(self):
        cap = self
        self._saved = {"Resolver": store_v2.Resolver, "Chebi": store_v2.Chebi, "second_pass": store_v2.second_pass,
                       "pubmed_records": passb.pubmed_records, "record_of": store.record_of}

        def resolver(*a, **k):
            cap.res = cap._saved["Resolver"](*a, **k)
            return cap.res

        def chebi(*a, **k):
            cap.ch = cap._saved["Chebi"](*a, **k)
            return cap.ch

        def second_pass(res, cands, *a):
            pre = {id(c): (c, c["s_id"], c["o_id"]) for c in cands if c.get("source") == "SIGNOR"}
            cap._saved["second_pass"](res, cands, *a)
            for k, (c, s, o) in pre.items():
                cap._swap[k] = (c, (c["s_id"], c["o_id"]) != (s, o))

        def pubmed_records(pmids, stats=None):
            out = cap._saved["pubmed_records"](pmids, stats)
            cap.records.update(out)
            return out

        def record_of(c, *a):
            r = cap._saved["record_of"](c, *a)
            if c.get("source") == "SIGNOR":
                sw = cap._swap.get(id(c))
                cap.signor.append({"ref": c["ref"], "db_record": c.get("db_record"), "stmt_id": r["stmt_id"],
                                   "swapped": bool(sw and sw[0] is c and sw[1])})
            return r
        store_v2.Resolver, store_v2.Chebi, store_v2.second_pass = resolver, chebi, second_pass
        passb.pubmed_records, store.record_of = pubmed_records, record_of

    def uninstall(self):
        if self._saved:
            store_v2.Resolver, store_v2.Chebi = self._saved["Resolver"], self._saved["Chebi"]
            store_v2.second_pass = self._saved["second_pass"]
            passb.pubmed_records, store.record_of = self._saved["pubmed_records"], self._saved["record_of"]
            self._saved = {}


def phase1(scratch):
    """Run store_v2.build into scratch/work and scratch/store; check it equals store/v2; return the capture."""
    cap = Phase1()
    cap.install()
    try:
        store_v2.build(False, os.path.join(scratch, "work"), os.path.join(scratch, "store"))
    finally:
        cap.uninstall()
    s = os.path.join(scratch, "store")
    bad = [n for n in store_v2.store_files(s)
           if not os.path.exists(os.path.join(store_v2.STORE_V2, n))
           or store.sha_lf(os.path.join(s, n)) != store.sha_lf(os.path.join(store_v2.STORE_V2, n))]
    if bad:
        raise RuntimeError("phase 1 is not store v2: " + ",".join(bad))
    return cap


# ---------------------------------------------------------------- phase 2 (the new rows)
def pubmed_with_retry(fetch, st, pst):
    """passb.pubmed_records over the PMIDs to fetch. A failed batch is a tool failure (rule 4). E-utilities answers a
    transient back-end outage ("Failed to connect to PubOne service") with HTTP 400, outside net's retry class, so
    the PMIDs a failed batch left without a record are asked once more, in batches of half the size (new cache
    keys: the failure records stay cached). Whatever is still missing stays NOT_ROUTED."""
    got = passb.pubmed_records(fetch, pst)
    if pst.get("pubmed_failed_batches"):
        miss = [p for p in fetch if p not in got]
        saved, rst = passb.BATCH, {}
        passb.BATCH = saved // 2
        try:
            again = passb.pubmed_records(miss, rst)
        finally:
            passb.BATCH = saved
        got.update(again)
        st["new_pmids_retried"] = len(miss)
        st["new_pmids_retried_with_record"] = len(again)
        st["pubmed_retry_failed_batches"] = rst.get("pubmed_failed_batches", 0)
    return got


def phase2(cap, new_rows, maps, online, st, pst):
    """[(candidate, record, reasons, swapped)] for the new rows' candidates, in candidate order."""
    res, ch = cap.res, cap.ch
    base, af = new_candidates(new_rows, maps)
    cands = base + af
    st["new_rows"] = len(new_rows)
    st["new_candidates"] = len(cands)
    st["new_candidates_active_form"] = len(af)
    progress(f"phase 2: {len(new_rows)} new rows, {len(cands)} candidates")
    net.set_offline(not online)
    store_v2.prefetch_new(res, cands)
    progress(f"phase 2 prefetch done; P2c requests {net_p2c.counts()}")
    store_v2.resolve_all(res, ch, cands, st, {})
    pre = [(c["s_id"], c["o_id"]) for c in cands]
    store_v2.second_pass(res, cands, {}, {}, {})
    swapped = [(c["s_id"], c["o_id"]) != p for c, p in zip(cands, pre)]
    progress(f"phase 2 resolution done; P2c requests {net_p2c.counts()}")
    cited = store_v2.pmid_priority(cands, lambda x: False)
    fetch = [p for p in cited if p not in cap.records]
    st["new_pmids_cited"] = len(cited)
    st["new_pmids_with_phase1_record"] = len(cited) - len(fetch)
    st["new_pmids_fetched"] = len(fetch)
    got = pubmed_with_retry(fetch, st, pst)
    st["new_pmids_fetched_with_record"] = len(got)
    records = dict(cap.records)
    records.update(got)
    progress(f"phase 2 PubMed: {len(got)} new records of {len(fetch)}; P2c requests {net_p2c.counts()}")
    for c in cands:
        cand_pm = [p for p in c.get("pmid_candidates", []) if p in records]
        c["pmid"] = cand_pm[0] if cand_pm else (c["pmid_candidates"][0] if c.get("pmid_candidates") else None)
        rec = records.get(c["pmid"]) if c["pmid"] else None
        if c["pmid"] and rec is None:
            c["reasons"].append("NOT_ROUTED")
        c["side"] = passb.side(rec) if rec else "B"
        c["pubmed"] = rec
    for c in cands:
        if not c["reasons"]:
            store_v2.normalise(res, ch, c, st)
    progress(f"phase 2 normalised; P2c requests {net_p2c.counts()}")
    used_pm = sorted({c["pmid"] for c in cands if c["pmid"] and c["pmid"] in records}, key=int)
    pc = store.pubclass({p: records[p] for p in used_pm}) if used_pm else {}
    out = []
    for c, sw in zip(cands, swapped):
        r = store.record_of(c, pc, {}, maps["p10"], st)
        if c.get("sign"):
            r["sign"] = c["sign"]
        elif r["relation"] and r["sign"] is None:
            r["sign"] = store_v2.VOCAB3["relations"].get(r["relation"], {}).get("sign")
        r["stmt_id"] = stmt_id(r)
        reasons = list(c["reasons"])
        if not reasons and not (r["subject"] and r["object"] and r["relation"]):
            reasons.append("UNRESOLVED")
        if not reasons:
            errs = validate_v3.check(r)
            if errs:
                reasons.append("VALIDATION_" + errs[0][0])
        out.append((c, r, reasons, bool(sw)))
    return out, records


def classify_new(newrecs, v2_keys, st):
    """Phase 2's records into (new admitted {stmt_id: json}, quarantine [(key, json)], c-side [(stmt_id, json)],
    used entity ids, index entries, quarantine counts by (route, reason), by route). A record whose stmt_id store
    v2 admitted is not added (DUPLICATE_OF_V2); duplicates among new records keep the smaller serialisation, and
    an index entry is ADMITTED only for the candidate whose record was kept (else MERGED)."""
    new_admit, quar, cside, used, idx = {}, [], [], set(), []
    qcount, qroute = collections.Counter(), collections.Counter()
    for c, r, reasons, sw in newrecs:
        entry = {"ref": c["ref"], "signor_id": signor_id_of(c["ref"]), "phase": RUN_ID, "stmt_id": r["stmt_id"],
                 "swapped": sw}
        if r["side"] == "C" and not reasons:
            cside.append((r["stmt_id"], store.dumps(r)))
            idx.append(dict(entry, state="C_SIDE"))
            continue
        for who in ("subject", "object"):
            if r.get(who) and r[who].get("id"):
                used.add(r[who]["id"])
        if reasons:
            q = {"reason": reasons[0], "reasons": reasons, "route": c["route"], "source": c["source"], "ref": c["ref"],
                 "record": r, "raw_subject": store_v2.compact_spec(c.get("subj")),
                 "raw_object": store_v2.compact_spec(c.get("obj"))}
            quar.append(((c["route"], c["source"], c["ref"], r["stmt_id"]), store.dumps(q)))
            qcount[(c["route"], reasons[0])] += 1
            qroute[c["route"]] += 1
            idx.append(dict(entry, state="QUARANTINED:" + reasons[0]))
            continue
        k, s = r["stmt_id"], store.dumps(r)
        if k in v2_keys:
            st["new_duplicate_of_v2"] += 1
            idx.append(dict(entry, state="DUPLICATE_OF_V2"))
            continue
        if k in new_admit:
            st["new_duplicate_stmt_ids_merged"] += 1
            if s < new_admit[k]:
                new_admit[k] = s
        else:
            new_admit[k] = s
        idx.append(dict(entry, state="ADMITTED"))
    # an index entry is ADMITTED only for the candidate whose record was kept (its serialisation)
    kept = {k: json.loads(s)["evidence"].get("db_record") for k, s in new_admit.items()}
    for e in idx:
        if e["state"] == "ADMITTED" and kept.get(e["stmt_id"]) != "signor:" + e["signor_id"]:
            e["state"] = "MERGED"
    return new_admit, quar, cside, used, idx, qcount, qroute


# ---------------------------------------------------------------- merge and outputs
def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip()]


def build(online=False, work_dir=WORK_V3, store_dir=STORE_V3):
    net_p2c.install()
    net.set_offline(True)
    seeds = store.read_json(os.path.join(MM, "registry", "seeds-v1.json"))
    maps = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))
    rows, dataset = full_rows()
    v2ids = v2_signor_ids(seeds)
    new_rows = new_rows_of(rows, v2ids)
    os.makedirs(WORK, exist_ok=True)
    scratch = tempfile.mkdtemp(prefix="store-v3-phase1-", dir=WORK)
    try:
        progress("phase 1: store_v2.build (offline)")
        cap = phase1(scratch)
        progress(f"phase 1 equals store/v2; PubMed records {len(cap.records)}, SIGNOR candidates {len(cap.signor)}")
        w1, s1 = os.path.join(scratch, "work"), os.path.join(scratch, "store")
        v2_entity_lines = read_lines(os.path.join(s1, "entities.jsonl"))
        st, pst = collections.Counter(), {}
        newrecs, records = phase2(cap, new_rows, maps, online, st, pst)
        net.set_offline(True)
        # admitted: v2's lines unchanged, then the new ones
        admit = {}
        for line in read_lines(os.path.join(w1, "statements.jsonl")):
            admit[json.loads(line)["stmt_id"]] = line
        v2_keys = set(admit)
        new_admit, quar, cside, used, idx, qcount, qroute = classify_new(newrecs, v2_keys, st)
        admit.update(new_admit)
        st["new_admitted"] = len(new_admit)
        st["new_quarantined"] = len(quar)
        st["new_c_side"] = len(cside)
        progress(f"merge: v2 admitted {len(v2_keys)}, new admitted {len(new_admit)}, new quarantined {len(quar)}")
        # v2's SIGNOR candidates (phase 1) in the index: ADMITTED when the admitted record is theirs
        v2_dbrec = {}
        for e in cap.signor:
            if e["stmt_id"] in v2_keys and e["stmt_id"] not in v2_dbrec:
                v2_dbrec[e["stmt_id"]] = json.loads(admit[e["stmt_id"]])["evidence"].get("db_record")
        for e in cap.signor:
            if e["stmt_id"] in v2_keys:
                state = "ADMITTED" if v2_dbrec[e["stmt_id"]] == e["db_record"] else "MERGED"
            else:
                state = "NOT_ADMITTED"
            idx.append({"ref": e["ref"], "signor_id": signor_id_of(e["ref"]), "phase": "P2B", "stmt_id": e["stmt_id"],
                        "swapped": e["swapped"], "state": state})
        idx.sort(key=lambda e: (e["ref"], e["phase"], e["stmt_id"]))
        # quarantine and c-side: v2's lines plus the new ones, in v2's order keys
        q_all = []
        for line in read_lines(os.path.join(w1, "quarantine.jsonl")):
            q = json.loads(line)
            q_all.append(((q["route"], q["source"], q["ref"], q["record"]["stmt_id"]), line))
        q_all.extend(quar)
        q_all.sort(key=lambda x: x[0])
        n_quar = len(q_all)
        c_all = [(json.loads(l)["stmt_id"], l) for l in read_lines(os.path.join(w1, "c-side.jsonl"))] + cside
        c_all.sort(key=lambda x: x[0])
        keys = sorted(admit)
        os.makedirs(work_dir, exist_ok=True)
        store.write_lines(os.path.join(work_dir, "statements.jsonl"), (admit[k] for k in keys))
        store.write_lines(os.path.join(work_dir, "quarantine.jsonl"), (s for _, s in q_all))
        store.write_lines(os.path.join(work_dir, "c-side.jsonl"), (s for _, s in c_all))
        del q_all, c_all
        titles = store.read_json(os.path.join(w1, "pubmed-titles.json"))
        abstracts = store.read_json(os.path.join(w1, "pubmed-abstracts-r1.json"))
        for k in sorted(new_admit):
            d = json.loads(new_admit[k])
            p = d["evidence"].get("pmid")
            if p and p in records:
                titles.setdefault(p, records[p]["title"])
                if d["extraction"]["route"] == "R1":
                    abstracts.setdefault(p, {"title": records[p]["title"], "abstract": records[p]["abstract"]})
        store.write_json(os.path.join(work_dir, "pubmed-titles.json"), titles)
        store.write_json(os.path.join(work_dir, "pubmed-abstracts-r1.json"), abstracts)
        shutil.copyfile(os.path.join(w1, "p7-candidates.json"), os.path.join(work_dir, "p7-candidates.json"))
        store.write_jsonl(os.path.join(work_dir, "signor-index.jsonl"), idx)
        # tracked: projection, entities, quarantine counts, admission (v2's bytes), manifest
        adm = admission.read(s1)
        summ = []

        def proj():
            for k in keys:
                d = json.loads(admit[k])
                summ.append(store_v2.summary_v2(d, adm))
                yield store.projection(d)
        proj_name = store.write_projection(store_dir, proj())
        v2_ents = {json.loads(l)["id"]: l for l in v2_entity_lines}
        ids = sorted(set(v2_ents) | {e for e in used if e in cap.res.entities})
        ents = [cap.res.entities[e] for e in ids if e in cap.res.entities]
        st["entities_new"] = sum(1 for e in ids if e not in v2_ents)
        st["entities_v2_names_extended"] = sum(1 for e in ents if e["id"] in v2_ents and store.dumps(e) != v2_ents[e["id"]])
        store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), ents)
        qc_v2 = store.read_json(os.path.join(s1, "quarantine-counts.json"))
        new_by_reason = collections.Counter()
        for (_, rs), n in qcount.items():
            new_by_reason[rs] += n
        by_rr = collections.Counter({k: v for k, v in qc_v2["by_route_reason"].items()})
        for (rt, rs), n in qcount.items():
            by_rr[f"{rt}|{rs}"] += n
        qcounts = {"by_route_reason": dict(sorted(by_rr.items())), "closed_list": qc_v2["closed_list"],
                   "r2_dropped_database_evidence": qc_v2["r2_dropped_database_evidence"],
                   "signor_full_new_by_reason": dict(sorted(new_by_reason.items()))}
        store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qcounts)
        adm_name = [n for n in store_v2.store_files(s1) if n.startswith(admission.NAME)][0]
        shutil.copyfile(os.path.join(s1, adm_name), os.path.join(store_dir, adm_name))
        for other in (admission.NAME, admission.NAME + ".gz"):
            if other != adm_name and os.path.exists(os.path.join(store_dir, other)):
                os.remove(os.path.join(store_dir, other))
        man1 = store.read_json(os.path.join(s1, "manifest.json"))
        man = manifest(summ, n_quar, man1, qroute, st, pst,
                       work_dir, dataset, rows, v2ids, new_rows)
        man["projection_file"], man["admission_file"] = proj_name, adm_name
        store.write_json(os.path.join(store_dir, "manifest.json"), man)
        return man
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def tool_versions():
    return {t: store.sha_file(os.path.join(HERE, t))[:16] for t in TOOLS_V3 if os.path.exists(os.path.join(HERE, t))}


def manifest(summ, n_quar, man1, qroute_new, st, pst, work_dir, dataset, rows, v2ids, new_rows):
    def cnt(f, rows_=summ):
        return dict(sorted(collections.Counter(s[f] for s in rows_).items()))
    use = [s for s in summ if s["admitted_for_use"]]
    qroute = collections.Counter(man1["quarantined_by_route"])
    qroute.update(qroute_new)
    n_c = sum(1 for _ in open(os.path.join(work_dir, "c-side.jsonl"), encoding="utf-8"))
    return {
        "schema": "mechmap/p2c/store-manifest/v1",
        "brief": "HANDOFF-2026-10-05c P2",
        "store_v2_manifest_sha256": store.sha_lf(os.path.join(store_v2.STORE_V2, "manifest.json")),
        "signor_dataset": dict(dataset, rows=len(rows), rows_in_store_v2=sum(1 for r in rows if r["SIGNOR_ID"] in v2ids),
                               rows_new=len(new_rows)),
        "admitted": len(summ), "quarantined": n_quar, "c_side": n_c,
        "admitted_by_route": cnt("route"),
        "admitted_by_source": cnt("source"),
        "admitted_by_verification": cnt("verification"),
        "admitted_by_scope": cnt("scope"),
        "admitted_by_species": cnt("species"),
        "admitted_by_relation": cnt("relation"),
        "admission_r2_by_reason": man1["admission_r2_by_reason"],
        "admitted_for_use": len(use),
        "admitted_for_use_by_route": cnt("route", use),
        "admitted_for_use_by_verification": cnt("verification", use),
        "by_side": {"B_admitted": len(summ), "C": n_c},
        "quarantined_by_route": dict(sorted(qroute.items())),
        "pipeline_v2": man1["pipeline"],
        "pipeline_new": dict(sorted({**st, **pst}.items())),
        "work_store_sha256": {n: store.sha_file(os.path.join(work_dir, n)) for n in WORK_FILES},
        "tool_versions_sha256_16": tool_versions(),
        "famplex_commit": man1["famplex_commit"], "chembl_release": man1["chembl_release"],
        "indra_query_dates": man1["indra_query_dates"],
    }


def store_files(store_dir):
    return store_v2.store_files(store_dir)


def check():
    tmp = tempfile.mkdtemp(prefix="store-v3-check-", dir=WORK)
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        build(False, w, s)
        bad = []
        for d_new, d_old, names in ((w, WORK_V3, WORK_FILES), (s, STORE_V3, store_files(s))):
            for n in names:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if not os.path.exists(b) or store.sha_lf(a) != store.sha_lf(b):
                    bad.append(n)
        print("store_v3 --check: identical" if not bad else "store_v3 --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        try:
            man = build(online="--online" in a)
        except net_p2c.DayStop as e:
            print("DAY STOP (resume after 00:00 UTC; every response so far is cached):", e)
            print("requests", net_p2c.counts(), "today", net_p2c.day_counts())
            sys.exit(3)
        print("admitted", man["admitted"], "quarantined", man["quarantined"], "c_side", man["c_side"],
              "admitted_for_use", man["admitted_for_use"])
        print("by route", man["admitted_by_route"])
        print("by source", man["admitted_by_source"])
        print("by verification", man["admitted_by_verification"])
        print("signor dataset", {k: v for k, v in man["signor_dataset"].items() if k.startswith("rows")})
        print("new", {k: v for k, v in man["pipeline_new"].items() if k.startswith(("new_", "entities_"))})
        print("requests", net_p2c.counts(), "today", net_p2c.day_counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
