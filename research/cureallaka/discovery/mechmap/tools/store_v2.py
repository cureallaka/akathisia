"""Store v2 (HANDOFF-2026-10-05b P3, P6, P7; SPEC v1.2 §17; Brief correction C2: `store.py build --version 2`).

    py -B discovery/mechmap/tools/store_v2.py build            # offline: a cache miss is an error
    py -B discovery/mechmap/tools/store_v2.py build --online   # T3: the pass that fills every cache it needs
    py -B discovery/mechmap/tools/store_v2.py --check          # rebuild offline to a temp dir, compare bytes

The P2 build (tools/store.py, unchanged and reused) plus:
- run id P2B; registry/mappings-v2.json (the v1 rows unchanged); vocab-v3.json through validate_v3.py;
- R2: P2's pages plus the completion pages (r2_complete.walk_v2); extraction.indra_hash on every R2 record;
  INDRA ActiveForm -> ACTIVE_FORM, Conversion -> CATALYZES_CONVERSION / INCREASES_AMOUNT (cands_v2.py);
- R1: SIGNOR ACTIVE_FORM (cands_v2.signor_active_form) and UniProt catalytic activity (r1_uniprot_ca.py);
- ChEBI normalisation (chebi.py) of every chebi: endpoint of a candidate with no quarantine reason; a water or
  hydron reaction participant of an INDRA Conversion is dropped (counted), as P4 drops UniProt's;
- the R2 admission sidecar (admission.compute) and the P7 full-text retry (passb_p2b.replay of its record).
Reproducing P2's requests: the P2-type candidates are generated, prefetched, resolved and PubMed-routed first,
as P2 did (same keys, batches and order, so every lookup P2 cached is a cache hit); the new candidates follow and
only their new keys are asked. The Europe PMC subset is P2's (vb-v1 endpoints, P2's criteria over the P2-type
candidates), read from the P2 cache root with P2's cap: its first cap marker ends the subset, as it did in P2.
P7: R2 records ADMITTED under P6 with locus OA_FULLTEXT that are V0, or V4 because their article answered 5xx
in P2, are listed in work/store-v2/p7-candidates.json; when runs/P2B/retrieval/fulltext-retry.json exists its
texts are replayed: a body -> the quote rule gives V2 (evidence.licence) or V4; FAILED_TWICE -> V4; otherwise
unchanged.
Outputs in work/store-v2/: statements.jsonl, quarantine.jsonl, c-side.jsonl, pubmed-titles.json,
pubmed-abstracts-r1.json (title and abstract of every PMID an admitted R1 statement cites: the V-A abstract
fallback), p7-candidates.json. Tracked in store/v2/: the projection (statements-b.jsonl[.gz]), entities.jsonl,
quarantine-counts.json, admission.jsonl[.gz], manifest.json. Sorted keys, LF, UTF-8, no wall-clock time.
"""
import collections
import json
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import admission  # noqa: E402
import cands_v2  # noqa: E402
import net  # noqa: E402
import net_p2b  # noqa: E402
import passb  # noqa: E402
import passb_p2b  # noqa: E402
import r1_chembl  # noqa: E402
import r1_signor  # noqa: E402
import r1_uniprot_ca  # noqa: E402
import r2_complete  # noqa: E402
import r2_indra  # noqa: E402
import store  # noqa: E402
import validate_v3  # noqa: E402
from chebi import Chebi  # noqa: E402
from famplex import COMMIT as FAMPLEX_COMMIT, FamPlex  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402
from resolve import Lookups, Quarantine, Resolver, entity  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_V2 = os.path.join(MM, "work", "store-v2")
STORE_V2 = os.path.join(MM, "store", "v2")
RUN_ID = "P2B"
VOCAB3 = load_registry("vocab-v3.json")
WORK_FILES = ["statements.jsonl", "quarantine.jsonl", "c-side.jsonl", "pubmed-titles.json", "pubmed-abstracts-r1.json",
              "p7-candidates.json"]
TOOLS_V2 = store.TOOLS + ["net_p2b.py", "chebi.py", "r1_uniprot_ca.py", "r2_complete.py", "cands_v2.py", "admission.py",
                          "passb_p2b.py", "validate_v3.py", "store_v2.py"]
V2_TYPES = ("ActiveForm", "Conversion")
REACTION_SOURCES = ("UNIPROT_CA",)


def progress(msg):
    sys.stderr.write("store_v2: " + msg + "\n")
    sys.stderr.flush()


# ---------------------------------------------------------------- resolution
def view_spec(spec):
    """The P2 spec a new spec's lookups are prefetched through (store.prefetch reads P2 spec kinds only)."""
    if not spec:
        return spec
    if spec["src"] == "signor_state":
        return spec["base"]
    if spec["src"] == "uniprot":
        return {"src": "signor", "db": "UNIPROT", "id": spec["acc"], "name": None, "type": "protein"}
    if spec["src"] == "chebi_norm":
        return None
    return spec


def prefetch_new(res, cands):
    view = []
    for c in cands:
        v = dict(c)
        v["subj"], v["obj"] = view_spec(c.get("subj")), view_spec(c.get("obj"))
        view.append(v)
    store.prefetch(res, view)


def chebi_entity(res, ch, cid, resolved_by, names=()):
    if cid not in res.entities:
        lab = ch.label_any(cid)
        if lab is None:
            raise Quarantine("UNRESOLVED", f"{cid} has no OLS4 record")
        res.add(entity(cid, "SMALL_MOLECULE", lab, resolved_by, names, {"CHEBI": cid.split(":", 1)[1]}))
    return cid


def resolve_spec_v2(res, ch, spec):
    src = spec["src"]
    if src == "signor_state":
        b = spec["base"]
        eid, iso = res.signor_entity(b.get("name"), b.get("type"), b.get("id"), b.get("db"))
        if not str(eid).startswith("uniprot:"):
            raise Quarantine("UNRESOLVED", "a state of a non-protein")
        site = spec["site"]
        st = res.state(res.entities[eid], [{"mod_type": "phosphorylation", "residue": site[0], "position": site[1:],
                                            "is_modified": True}])
        return st["id"], iso, {}
    if src == "uniprot":
        e, iso = res.protein(spec["acc"], "UNIPROT_CA")
        return e["id"], iso, {}
    if src == "chebi_norm":
        return chebi_entity(res, ch, spec["id"], "UNIPROT_CA"), None, {}
    return store.resolve_spec(res, spec)


def resolve_all(res, ch, cands, stats, tgt_entity_of):
    """store.build's resolution loop, over the given candidates in order."""
    for c in cands:
        c["reasons"] = [c["map_reason"]] if c.get("map_reason") else []
        c["s_id"] = c["o_id"] = c["s_iso"] = c["o_iso"] = None
        if c["reasons"]:
            continue
        for role in ("subj", "obj"):
            spec = c.get(role)
            if not spec:
                continue
            try:
                eid, iso, extra = resolve_spec_v2(res, ch, spec)
                c[role[0] + "_id"], c[role[0] + "_iso"] = eid, iso
                if extra.get("species"):
                    c["species_fixed"] = extra["species"]
                if spec["src"] == "chembl_target":
                    tgt_entity_of[spec["id"]] = eid
            except Quarantine as q:
                c["reasons"].append(q.reason)
            except Exception as e:  # an unexpected input shape: quarantined and counted, never guessed
                c["reasons"].append("UNRESOLVED")
                stats["resolution_exception:" + type(e).__name__] += 1


def second_pass(res, cands, amap, aff, tgt_entity_of):
    """store.build's second loop: STATE_UNRESOLVED, complex order, ChEMBL relation and quant, NO_QUANT."""
    for c in cands:
        if c["route"] == "R2" and any(str(x or "").startswith("chembl:") for x in (c["s_id"], c["o_id"])):
            c["reasons"].append("STATE_UNRESOLVED")
        if c.get("relation") == "FORMS_COMPLEX" and c["s_id"] and c["o_id"] and c["o_id"] < c["s_id"]:
            c["s_id"], c["o_id"], c["s_iso"], c["o_iso"] = c["o_id"], c["s_id"], c["o_iso"], c["s_iso"]
        if c["source"] == "CHEMBL_MECHANISM" and c.get("relation"):
            row = amap.get(c["action_type"]) or {}
            te = res.entities.get(c["o_id"]) if c["o_id"] else None
            if row.get("relation_if_target_gene_starts_SLC") and te and te["kind"] == "PROTEIN" and str(te["label"]).upper().startswith("SLC"):
                c["relation"] = row["relation_if_target_gene_starts_SLC"]
            if store.VOCAB["relations"].get(c["relation"], {}).get("quant"):
                members = (te or {}).get("members")
                c["quant"] = r1_chembl.quant_for(c["drug"], c["target"], members, aff, tgt_entity_of)
        if c.get("relation") and VOCAB3["relations"].get(c["relation"], {}).get("quant") and not c.get("quant"):
            c["reasons"].append("NO_QUANT")


def p2_allowed(res, seeds, vb1):
    """P11's Europe PMC endpoints exactly as P2 computed them (vb-v1)."""
    seed_ids, vb_ids = store.allowed_endpoints(seeds, vb1)
    vb_members = set()
    for e in sorted(vb_ids):
        ent = res.entities.get(e)
        if e.startswith("fam:") and ent is None:
            try:
                ent = res.fplx_family(e.split(":", 2)[2], "VB_ENDPOINT") if e.startswith("fam:FPLX:") else None
            except Quarantine:
                ent = None
        vb_members.update((ent or {}).get("members", []))
    return seed_ids | vb_ids | vb_members, vb_ids


def normalise(res, ch, c, stats):
    """ChEBI normalisation of a resolved candidate's chebi: endpoints; marks dropped trivial participants."""
    for role in ("s", "o"):
        eid = c[role + "_id"]
        if not (eid and eid.startswith("chebi:")):
            continue
        m = ch.normalise(eid)
        if m != eid:
            try:
                chebi_entity(res, ch, m, "CHEBI_NEUTRAL_PARENT:" + eid, [(res.entities.get(eid) or {}).get("label")])
            except Quarantine as q:
                c["reasons"].append(q.reason)
                return
            c[role + "_id"] = m
            stats["chebi_endpoints_normalised"] += 1
    if c.get("indra_type") == "Conversion" and c["o_id"] and ch.trivial(c["o_id"]):
        c["drop"] = True
        stats["conversion_trivial_participants_dropped"] += 1


# ---------------------------------------------------------------- PubMed priority and Europe PMC (P2's rules)
def pmid_priority(cands, ok_end):
    prio = {}
    for c in cands:
        if c["reasons"]:
            continue
        if c["route"] == "R1":
            tier = 0
        elif c["locus"] == "ABSTRACT":
            tier = 1
        elif c["locus"] == "OA_FULLTEXT":
            tier = 2 if (c.get("pmcid") and ok_end(c["s_id"]) and ok_end(c["o_id"])) else 3
        else:
            tier = 4
        for p in c.get("pmid_candidates", []):
            prio[p] = min(prio.get(p, 9), tier)
    return sorted(prio, key=lambda p: (prio[p], int(p)))


def p2_europepmc(pmcid):
    """passb.europepmc for a PMCID, read from the P2 cache root only: None at P2's cap marker."""
    n = str(pmcid).upper()
    n = n if n.startswith("PMC") else "PMC" + n
    path = net.cache_path("GET", passb.EPMC + n + "/fullTextXML")
    if not os.path.exists(path):
        raise net.CacheMiss("P2 Europe PMC record " + n)
    with open(path, encoding="utf-8") as f:
        rec = json.load(f)
    if rec.get("cap_reached"):
        return None
    if rec["status"] != 200:
        return {"status": rec["status"], "body": None, "licence": None}
    try:
        root = ET.fromstring(rec["body"].encode("utf-8"))
    except ET.ParseError:
        return {"status": "PARSE_ERROR", "body": None, "licence": None}
    body = root.find(".//body")
    text = " ".join(body.itertext()) if body is not None else None
    lic = None
    for el in root.iter():
        if el.tag.endswith("license"):
            lic = el.get("{http://www.w3.org/1999/xlink}href") or el.get("license-type")
            if not lic:
                lic = re.sub(r"\s+", " ", " ".join(el.itertext())).strip()[:80] or None
            break
    return {"status": 200, "body": text, "licence": lic}


def p2_texts(p2c, ok_end, stats):
    oa = [c for c in p2c if c["route"] == "R2" and c["locus"] == "OA_FULLTEXT" and not c["reasons"] and c["pmid"]
          and c["side"] == "B" and c.get("pmcid") and ok_end(c["s_id"]) and ok_end(c["o_id"])]
    arts, seen = [], set()
    for c in sorted(oa, key=lambda c: (int(c["pmid"]), c["pmcid"])):
        if c["pmcid"] not in seen:
            seen.add(c["pmcid"])
            arts.append(c["pmcid"])
            if len(arts) == store.EPMC_MAX_ARTICLES:
                break
    stats["epmc_eligible_candidates"] = len(oa)
    stats["epmc_articles_selected"] = len(arts)
    texts = {}
    for a in arts:
        t = p2_europepmc(a)
        if t is None:
            stats["epmc_cap_reached"] += 1
            break
        texts[a] = t
    stats["epmc_fulltexts_with_body"] = sum(1 for t in texts.values() if t["body"])
    stats["epmc_fulltexts_firewall_term"] = sum(1 for t in texts.values() if t["body"] and passb.FW.hits(t["body"]))
    return texts


def five_xx(t):
    return t is not None and isinstance(t.get("status"), int) and 500 <= t["status"] <= 599


# ---------------------------------------------------------------- build
def build(online=False, work_dir=WORK_V2, store_dir=STORE_V2):
    net_p2b.install()
    net.set_offline(not online)
    seeds = store.read_json(os.path.join(MM, "registry", "seeds-v1.json"))
    maps = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))
    vb1 = load_registry("vb-v1.json")
    vb2 = load_registry("vb-v2.json")
    release = store.chembl_release()
    fp = FamPlex()
    lk = Lookups()
    res = Resolver(lk, fp)
    ch = Chebi()
    stats = collections.Counter()
    counters = {}
    # 1. candidates: the P2 types first, in P2's order, then the new ones
    r1_chembl.fetch(seeds, lk)
    a_chembl = r1_chembl.candidates(seeds, maps, lk, release, RUN_ID)
    a_signor = r1_signor.candidates(seeds, maps, RUN_ID)
    a_r2, b_r2 = cands_v2.r2_candidates(seeds, maps, RUN_ID, counters)
    p2c = a_chembl + a_signor + [c for c in a_r2 if c["indra_type"] not in V2_TYPES]
    af_signor = cands_v2.signor_active_form(a_signor, maps)
    ca = r1_uniprot_ca.candidates(seeds, ch, RUN_ID)
    newc = [c for c in a_r2 if c["indra_type"] in V2_TYPES] + b_r2 + af_signor + ca
    stats["candidates"] = len(p2c) + len(newc)
    stats["candidates_p2_types"] = len(p2c)
    stats["candidates_new"] = len(newc)
    stats["candidates_new_continuation_pages"] = len(b_r2)
    stats["candidates_new_indra_v2_types"] = sum(1 for c in a_r2 + b_r2 if c["indra_type"] in V2_TYPES)
    stats["candidates_new_signor_active_form"] = len(af_signor)
    stats["candidates_new_uniprot_ca"] = len(ca)
    progress(f"candidates P2-type {len(p2c)}, new {len(newc)}")
    # 2-3. P2's lookups and resolution, then the new candidates'
    amap = {r["action_type"]: r for r in maps["chembl_action_types"]}
    aff = {}
    for a in r1_chembl.affinity_lines(r1_chembl.a_seed_drugs(seeds)):
        aff[(a["chembl"], a["target_chembl_id"])] = a
    tgt_entity_of = {}
    store.prefetch(res, p2c)
    progress(f"P2 prefetch done; requests {net_p2b.counts()}")
    resolve_all(res, ch, p2c, stats, tgt_entity_of)
    second_pass(res, p2c, amap, aff, tgt_entity_of)
    allowed, vb1_ids = p2_allowed(res, seeds, vb1)

    def ok_end(x):
        return x is not None and (x in allowed or x.split("@")[0] in allowed)
    prefetch_new(res, newc)
    resolve_all(res, ch, newc, stats, tgt_entity_of)
    second_pass(res, newc, amap, aff, tgt_entity_of)
    progress(f"resolution done; requests {net_p2b.counts()}")
    # 4. PubMed: P2's PMID list first (the same batches), then the new PMIDs
    p2_pmids = pmid_priority(p2c, ok_end)
    new_pmids = [p for p in pmid_priority(newc, ok_end) if p not in set(p2_pmids)]
    pstats = {}
    records = passb.pubmed_records(p2_pmids, pstats)
    records.update(passb.pubmed_records(new_pmids, pstats))
    cands = p2c + newc
    stats["pmids_cited_all"] = len({p for c in cands for p in c.get("pmid_candidates", [])})
    stats["pmids_cited"] = len(p2_pmids) + len(new_pmids)
    stats["pmids_cited_new"] = len(new_pmids)
    stats["pmids_with_pubmed_record"] = len(records)
    progress(f"pubmed records {len(records)} of {len(p2_pmids) + len(new_pmids)}")
    pc = store.pubclass(records) if records else {}
    p10 = maps["p10"]
    # 5. per-candidate Pass B
    for c in cands:
        cand_pm = [p for p in c.get("pmid_candidates", []) if p in records]
        if c["source"] in ("CHEMBL_MECHANISM",) + REACTION_SOURCES and c.get("pmid_candidates"):
            cand_pm.sort(key=lambda p: (records[p]["published"] or "9999", int(p)))
        c["pmid"] = cand_pm[0] if cand_pm else (c["pmid_candidates"][0] if c.get("pmid_candidates") else None)
        rec = records.get(c["pmid"]) if c["pmid"] else None
        if c["pmid"] and rec is None:
            c["reasons"].append("NOT_ROUTED")
        c["side"] = passb.side(rec) if rec else "B"
        c["pubmed"] = rec
    # 6. P2's Europe PMC subset
    texts = p2_texts(p2c, ok_end, stats)
    progress(f"P2 Europe PMC texts {len(texts)}")
    # 7. ChEBI normalisation and trivial participants (after P2's selections, which used P2's ids)
    for c in cands:
        if not c["reasons"]:
            normalise(res, ch, c, stats)
    dropped = sum(1 for c in cands if c.get("drop"))
    cands = [c for c in cands if not c.get("drop")]
    del p2c, newc, a_chembl, a_signor, a_r2, b_r2, af_signor, ca
    progress(f"normalised; requests {net_p2b.counts()}")
    # 8. records
    admit, quar, cside = {}, [], []
    used = set()
    qcount, qroute = collections.Counter(), collections.Counter()
    dup = 0
    p7_info = {}
    for i in range(len(cands)):
        c, cands[i] = cands[i], None
        r = store.record_of(c, pc, texts, p10, stats)
        if c.get("sign"):
            r["sign"] = c["sign"]
        elif r["relation"] and r["sign"] is None:
            r["sign"] = VOCAB3["relations"].get(r["relation"], {}).get("sign")
        r["stmt_id"] = stmt_id(r)
        reasons = list(c["reasons"])
        if not reasons and not (r["subject"] and r["object"] and r["relation"]):
            reasons.append("UNRESOLVED")
        if not reasons:
            errs = validate_v3.check(r)
            if errs:
                reasons.append("VALIDATION_" + errs[0][0])
        if r["side"] == "C" and not reasons:
            cside.append((r["stmt_id"], store.dumps(r)))
            continue
        for who in ("subject", "object"):
            if r.get(who) and r[who].get("id"):
                used.add(r[who]["id"])
        if reasons:
            q = {"reason": reasons[0], "reasons": reasons, "route": c["route"], "source": c["source"], "ref": c["ref"],
                 "record": r, "raw_subject": compact_spec(c.get("subj")), "raw_object": compact_spec(c.get("obj"))}
            quar.append(((c["route"], c["source"], c["ref"], r["stmt_id"]), store.dumps(q)))
            qcount[(c["route"], reasons[0])] += 1
            qroute[c["route"]] += 1
            continue
        if c["route"] == "R2" and c["locus"] == "OA_FULLTEXT":
            t = texts.get(c.get("pmcid")) if c.get("pmcid") in texts else None
            p7_info[r["stmt_id"]] = {"pmcid": c.get("pmcid"), "p2_5xx": five_xx(t)}
        k, s = r["stmt_id"], store.dumps(r)
        if k in admit:
            dup += 1
            if s < admit[k]:
                admit[k] = s
        else:
            admit[k] = s
    stats["duplicate_stmt_ids_merged"] = dup
    stats["conversion_candidates_dropped"] = dropped
    stats["lookups_refused_at_cap"] = lk.cap_hits
    stats["lookups_http_failures"] = lk.http_failures
    keys = sorted(admit)
    progress(f"records: admitted {len(keys)}, quarantined {len(quar)}, c-side {len(cside)}")
    # 9. admission (P6) over the admitted R2 records
    r2recs = []
    for k in keys:
        d = json.loads(admit[k])
        if d["extraction"]["route"] == "R2":
            r2recs.append({"stmt_id": k, "extraction": {"route": "R2", "indra_hash": d["extraction"]["indra_hash"]},
                           "evidence": {"pmid": d["evidence"].get("pmid")},
                           "subject": {"id": d["subject"]["id"]}, "object": {"id": d["object"]["id"]}})
    adm_rows = admission.compute(r2recs, ch)
    adm = {a["stmt_id"]: a for a in adm_rows}
    del r2recs
    progress(f"admission: {collections.Counter(a['reason'] for a in adm_rows)}")
    # 10. P7: candidates, then the retry's texts when its record exists
    p7 = []
    for k in keys:
        info = p7_info.get(k)
        if not info or not adm.get(k, {}).get("admitted") or not info["pmcid"]:
            continue
        d = json.loads(admit[k])
        v = d["evidence"]["verification"]
        if v == "V0" or (v == "V4" and info["p2_5xx"]):
            p7.append((k, passb_p2b.norm_pmcid(info["pmcid"])))
    p7 = [(k, p) for k, p in p7 if p]
    p7c = {"schema": "mechmap/p2b/p7-candidates/v1", "stmt_ids": sorted(k for k, _ in p7),
           "pmcids": sorted({p for _, p in p7}, key=lambda p: int(p[3:]))}
    stats["p7_candidate_statements"] = len(p7)
    stats["p7_candidate_articles"] = len(p7c["pmcids"])
    apply_p7(admit, p7, passb_p2b.replay, stats)
    quar.sort(key=lambda x: x[0])
    cside.sort(key=lambda x: x[0])
    # 11. outputs
    os.makedirs(work_dir, exist_ok=True)
    store.write_lines(os.path.join(work_dir, "statements.jsonl"), (admit[k] for k in keys))
    store.write_lines(os.path.join(work_dir, "quarantine.jsonl"), (s for _, s in quar))
    store.write_lines(os.path.join(work_dir, "c-side.jsonl"), (s for _, s in cside))
    summ = [summary_v2(json.loads(admit[k]), adm) for k in keys]
    pms = sorted({s["pmid"] for s in summ if s["pmid"]}, key=int)
    store.write_json(os.path.join(work_dir, "pubmed-titles.json"), {p: records[p]["title"] for p in pms if p in records})
    r1pms = sorted({s["pmid"] for s in summ if s["pmid"] and s["route"] == "R1"}, key=int)
    store.write_json(os.path.join(work_dir, "pubmed-abstracts-r1.json"),
                     {p: {"title": records[p]["title"], "abstract": records[p]["abstract"]} for p in r1pms if p in records})
    store.write_json(os.path.join(work_dir, "p7-candidates.json"), p7c)
    proj_name = store.write_projection(store_dir, (store.projection(json.loads(admit[k])) for k in keys))
    used |= {e for e in vb2_endpoint_ids(vb2) if e.startswith(("fam:", "cx:"))}
    for e in sorted(vb2_endpoint_ids(vb2)):  # V-B v2 family endpoints need their member sets (tools/vb.py)
        if e.startswith("fam:FPLX:") and e not in res.entities:
            try:
                res.fplx_family(e.split(":", 2)[2], "VB_ENDPOINT")
            except Quarantine:
                pass
    ents = [res.entities[e] for e in sorted(used) if e in res.entities]
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), ents)
    qcounts = {"by_route_reason": {f"{rt}|{rs}": n for (rt, rs), n in sorted(qcount.items())},
               "closed_list": store.REASONS + ["VALIDATION_<Mnn>"] + store.EXTRA_REASONS,
               "r2_dropped_database_evidence": dict(sorted((counters.get("dropped_database") or {}).items()))}
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qcounts)
    adm_name = admission.write(store_dir, adm_rows)
    man = manifest(summ, len(quar), qroute, len(cside), stats, pstats, release, work_dir, adm_rows, seeds)
    man["projection_file"], man["admission_file"] = proj_name, adm_name
    store.write_json(os.path.join(store_dir, "manifest.json"), man)
    return man


def apply_p7(admit, p7, replay, stats):
    """P7 on the admitted records (admit: stmt_id -> record JSON; p7: [(stmt_id, PMCID)]). replay(on_text=...)
    streams each retried article's body and returns (FAILED_TWICE PMCIDs, firewall-term count). A body: the quote
    rule (passb.quote_passes; the body tokenised once per article) gives V2 with evidence.licence, or V4; FAILED_TWICE
    gives V4; anything else is left as it was. stmt_id must not change (verification is not in its core)."""
    by_p = collections.defaultdict(list)
    for k, p in p7:
        by_p[p].append(k)
    found = {}

    def on_text(p, body, lic, src):
        if p not in by_p or p in found:
            return
        t = " " + " ".join(passb.runs(body)) + " "
        passes = {}
        for k in by_p[p]:
            q = passb.runs(json.loads(admit[k])["evidence"].get("quote") or "")
            passes[k] = bool(q) and (" " + " ".join(q) + " ") in t
        found[p] = (passes, lic)
    rfailed, rfw = replay(on_text=on_text)
    for k, p in p7:
        d = json.loads(admit[k])
        ev = d["evidence"]
        if p in found:
            passes, lic = found[p]
            if passes[k]:
                ev["verification"] = "V2"
                if lic:
                    ev["licence"] = lic
                stats["p7_v2"] += 1
            else:
                ev["verification"] = "V4"
                stats["p7_v4_quote"] += 1
        elif p in rfailed:
            ev["verification"] = "V4"
            stats["p7_v4_failed_twice"] += 1
        else:
            continue
        d["stmt_id"] = stmt_id(d)
        if d["stmt_id"] != k:
            raise RuntimeError("P7 changed a stmt_id")
        admit[k] = store.dumps(d)
    stats["p7_fulltexts_with_firewall_term"] = rfw


def vb2_endpoint_ids(vb2):
    out = set()
    for link in vb2["links"]:
        for part in [link] + list(link.get("composition") or []):
            for k in ("subject", "object"):
                if part.get(k):
                    out.add(part[k].split("@")[0])
    return out


def compact_spec(spec):
    if spec and spec.get("src") == "signor_state":
        return {"src": "signor_state", "base": spec["base"], "site": spec["site"]}
    return store.compact_spec(spec)


def summary_v2(r, adm):
    s = store.summary(r)
    s["admitted_for_use"] = admission.admitted_for_use(r, adm)
    return s


def indra_dates(seeds):
    p2 = r2_complete.p2_records()
    cr = r2_complete.completion_records()
    ds = set()
    for q in r2_indra.queries(seeds):
        for off, _page in r2_complete.walk_v2(q, p2[q], cr.get(q)):
            path = net_p2b.cached_path("GET", r2_indra.page_url(q, off))
            if path:
                with open(path, encoding="utf-8") as f:
                    rec = json.load(f)
                if rec.get("fetched"):
                    ds.add(rec["fetched"])
    return {"first": min(ds), "last": max(ds)} if ds else None


def tool_versions():
    return {t: store.sha_file(os.path.join(HERE, t))[:16] for t in TOOLS_V2 if os.path.exists(os.path.join(HERE, t))}


def manifest(summ, n_quar, qroute, n_c, stats, pstats, release, work_dir, adm_rows, seeds):
    def cnt(f, rows=summ):
        return dict(sorted(collections.Counter(s[f] for s in rows).items()))
    use = [s for s in summ if s["admitted_for_use"]]
    return {
        "schema": "mechmap/p2b/store-manifest/v1",
        "brief": "HANDOFF-2026-10-05b P3, P6, P7",
        "admitted": len(summ), "quarantined": n_quar, "c_side": n_c,
        "admitted_by_route": cnt("route"),
        "admitted_by_source": cnt("source"),
        "admitted_by_verification": cnt("verification"),
        "admitted_by_scope": cnt("scope"),
        "admitted_by_species": cnt("species"),
        "admitted_by_relation": cnt("relation"),
        "admission_r2_by_reason": dict(sorted(collections.Counter(a["reason"] for a in adm_rows).items())),
        "admitted_for_use": len(use),
        "admitted_for_use_by_route": cnt("route", use),
        "admitted_for_use_by_verification": cnt("verification", use),
        "by_side": {"B_admitted": len(summ), "C": n_c},
        "quarantined_by_route": dict(sorted(qroute.items())),
        "pipeline": dict(sorted({**stats, **pstats}.items())),
        "work_store_sha256": {n: store.sha_file(os.path.join(work_dir, n)) for n in WORK_FILES},
        "tool_versions_sha256_16": tool_versions(),
        "famplex_commit": FAMPLEX_COMMIT, "chembl_release": release,
        "indra_query_dates": indra_dates(seeds),
    }


def store_files(store_dir):
    out = store.store_files(store_dir)
    adm = admission.NAME + ".gz" if os.path.exists(os.path.join(store_dir, admission.NAME + ".gz")) else admission.NAME
    return out + [adm]


def check():
    tmp = tempfile.mkdtemp(prefix="mm-store-v2-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        build(False, w, s)
        bad = []
        for d_new, d_old, names in ((w, WORK_V2, WORK_FILES), (s, STORE_V2, store_files(s))):
            for n in names:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if not os.path.exists(b) or store.sha_lf(a) != store.sha_lf(b):
                    bad.append(n)
        print("store_v2 --check: identical" if not bad else "store_v2 --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        man = build(online="--online" in a)
        print("admitted", man["admitted"], "quarantined", man["quarantined"], "c_side", man["c_side"],
              "admitted_for_use", man["admitted_for_use"])
        print("by route", man["admitted_by_route"], "by verification", man["admitted_by_verification"])
        print("admission", man["admission_r2_by_reason"])
        print("requests", net_p2b.counts(), "today", net_p2b.day_counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
