"""The P2 statement store (HANDOFF-2026-10-05 P12; SPEC §4.2 with v1.1).

    py -B discovery/mechmap/tools/store.py build            # offline: a cache miss is an error
    py -B discovery/mechmap/tools/store.py build --online   # the T5 s1 fetch pass (passb.py fetch)
    py -B discovery/mechmap/tools/store.py --check          # rebuild offline to a temp dir, compare bytes

Pipeline: candidates from R1 ChEMBL, R1 SIGNOR and R2 INDRA -> batched resolver lookups -> entity
resolution (P6) -> PubMed records for every cited PMID -> routing (P4 F3), context (P10), quote checks
and verification (P11, with the bounded Europe PMC subset) -> full records -> validator (full mode) ->
one record per stmt_id -> admitted / quarantined / C-side.
Outputs in work/store/: statements.jsonl (admitted, with quotes), quarantine.jsonl, c-side.jsonl,
pubmed-titles.json (the PubMed title of every PMID an admitted statement cites, for the P13 items).
Tracked in store/: statements-b.jsonl (projection: no evidence.quote, evidence.quote_sha256),
entities.jsonl (every entity an admitted or quarantined statement uses, plus the V-B family endpoints
whose member sets tools/vb.py matches against), quarantine-counts.json, manifest.json. Sorted keys, LF, UTF-8, no wall-clock time.
Quarantine reasons: the P12 closed list (plus any Brief correction in the brief's section 10).
"""
import collections
import copy
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import passb  # noqa: E402
import r1_chembl  # noqa: E402
import r1_signor  # noqa: E402
import r2_indra  # noqa: E402
import validate  # noqa: E402
from famplex import COMMIT as FAMPLEX_COMMIT, FamPlex  # noqa: E402
from mmlib import canonical, load_registry, stmt_id  # noqa: E402
from resolve import Lookups, Quarantine, Resolver  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_STORE = os.path.join(MM, "work", "store")
STORE = os.path.join(MM, "store")
RUN_ID = "P2"
EPMC_MAX_ARTICLES = 1000
WORK_FILES = ["statements.jsonl", "quarantine.jsonl", "c-side.jsonl", "pubmed-titles.json"]
PROJECTION_PLAIN_MAX = 50 * 2 ** 20  # bytes; above it the projection is tracked as a deterministic gzip
VOCAB = load_registry("vocab-v2.json")
REASONS = ["UNRESOLVED", "AMBIGUOUS", "NO_HUMAN_ORTHOLOGUE", "MULTI_MOD", "NO_FAMILY_MEMBERS", "NON_PROTEIN_TARGET",
           "UNMAPPED", "NO_SITE", "NO_SUBJECT", "NARY_COMPLEX", "STATE_UNRESOLVED", "NEGATED", "NO_TEXT", "NO_QUANT",
           "INDIRECT_EFFECT", "UNKNOWN_SOURCE"]
EXTRA_REASONS = ["NOT_ROUTED"]  # only with a Brief correction (P12); see the brief's section 10
TOOLS = ["net.py", "famplex.py", "resolve.py", "seeds.py", "r1_chembl.py", "r1_signor.py", "r2_indra.py", "passb.py",
         "store.py", "validate.py", "mmlib.py", "pubclass.mjs", "mappings.py"]


def progress(msg):
    """A phase line on stderr (monitoring only; outputs are unaffected)."""
    sys.stderr.write("store: " + msg + "\n")
    sys.stderr.flush()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def chembl_release():
    try:
        return net.get_json("https://www.ebi.ac.uk/chembl/api/data/status.json").get("chembl_db_version")
    except (net.CacheMiss, net.ToolFailure):
        return None


# ---------------------------------------------------------------- resolution
def prefetch(res, cands):
    """Batched lookups for every candidate that has no parse-level quarantine reason (only those are
    resolved; see build)."""
    lk = res.lk
    cands = [c for c in cands if not c.get("map_reason")]
    tids = sorted({c["obj"]["id"] for c in cands if c.get("obj") and c["obj"].get("src") == "chembl_target"})
    lk.prefetch_targets(tids)
    accs, genes, mols = set(), set(), set()
    for t in tids:
        for comp in (lk.target(t) or {}).get("target_components", []):
            if comp.get("accession"):
                accs.add(comp["accession"])
    for c in cands:
        for spec in (c.get("subj"), c.get("obj")):
            if not spec:
                continue
            if spec["src"] == "indra":
                refs = (spec["agent"] or {}).get("db_refs") or {}
                if refs.get("UP"):
                    accs.add(str(refs["UP"]))
                if refs.get("HGNC") and not refs.get("UP"):
                    genes.add(spec["agent"].get("name") or "")
                if refs.get("FPLX"):
                    genes.update(res.fp.closure(str(refs["FPLX"])))
                if refs.get("CHEMBL"):
                    mols.add(str(refs["CHEMBL"]))
            elif spec["src"] == "signor":
                if (spec.get("db") or "").upper() == "UNIPROT":
                    accs.add(spec["id"])
                fpl = res.fp.signor_to_fplx(spec["id"]) if (spec.get("db") or "").upper() == "SIGNOR" else None
                if fpl:
                    genes.update(res.fp.closure(fpl))
            elif spec["src"] == "chembl_molecule":
                mols.add(spec["id"])
    lk.prefetch_accessions(sorted(accs))
    for a in sorted(accs):
        e = lk.acc.get(a.split("-")[0])
        if e and e["taxon"] != 9606 and e["gene"]:
            genes.add(e["gene"])
    lk.prefetch_genes(sorted(g for g in genes if g))
    lk.prefetch_molecules(sorted(mols))


def resolve_spec(res, spec):
    """(entity id, isoform, extra) for a source agent spec; raises Quarantine."""
    src = spec["src"]
    if src == "chembl_molecule":
        return res.drug_or_chebi(spec["id"], None, (), "CHEMBL_MOLECULE")["id"], None, {}
    if src == "chembl_target":
        e, species = res.chembl_target(spec["id"])
        return e["id"], None, {"species": species}
    if src == "signor":
        eid, iso = res.signor_entity(spec.get("name"), spec.get("type"), spec.get("id"), spec.get("db"))
        return eid, iso, {}
    if src == "indra":
        eid, iso = res.indra_agent(spec["agent"])
        return eid, iso, {}
    if src == "location":
        return res.by_name(spec["name"], "PROCESS")["id"], None, {}
    raise Quarantine("UNRESOLVED", "unknown spec " + src)


# ---------------------------------------------------------------- records
def base_record(c):
    return {
        "subject": None, "relation": None, "object": None, "sign": None,
        "mechanism": {"via": None, "site": c.get("site")},
        "context": {"species": "NOT_STATED", "system": c.get("system") or "NOT_STATED", "preparation": c.get("preparation"),
                    "region": None, "cell_population": None, "compartment": None, "scope": c.get("scope") or "NOT_ASSESSED"},
        "system_state": {"state": "GENERIC", "regimen": None},
        "timescale": {"onset": "UNKNOWN", "reversal": "NOT_APPLICABLE"},
        "quant": None, "polarity": "SUPPORTS",
        "evidence": {}, "extraction": c["extraction"],
        "panel": {"state": "NOT_JUDGED", "registration": None},
        "labels": {"tier": None, "source_class": None, "epistemic": "OBSERVED", "provenance": "DIRECT",
                   "claim_type": c.get("claim_type") or "FINDING", "model_system": None},
        "side": "B",
    }


def projection(rec):
    p = copy.deepcopy(rec)
    q = p["evidence"].pop("quote", None)
    if q is not None:
        p["evidence"]["quote_sha256"] = hashlib.sha256(q.encode("utf-8")).hexdigest()
    return p


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(dumps(r) + "\n")


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


def write_projection(store_dir, rows):
    """store/statements-b.jsonl, or, when it would exceed PROJECTION_PLAIN_MAX bytes, the same bytes as a
    deterministic gzip (mtime 0) in store/statements-b.jsonl.gz, so no tracked file reaches the 100 MB
    push limit; the other name is removed. Returns the file name written."""
    data = "".join(dumps(r) + "\n" for r in rows).encode("utf-8")
    os.makedirs(store_dir, exist_ok=True)
    plain, gz = os.path.join(store_dir, "statements-b.jsonl"), os.path.join(store_dir, "statements-b.jsonl.gz")
    if len(data) <= PROJECTION_PLAIN_MAX:
        out, other, blob = plain, gz, data
    else:
        out, other, blob = gz, plain, gzip.compress(data, compresslevel=9, mtime=0)
    with open(out, "wb") as f:
        f.write(blob)
    if os.path.exists(other):
        os.remove(other)
    return os.path.basename(out)


def read_projection(store_dir):
    gz = os.path.join(store_dir, "statements-b.jsonl.gz")
    if os.path.exists(gz):
        text = gzip.decompress(open(gz, "rb").read()).decode("utf-8")
    else:
        with open(os.path.join(store_dir, "statements-b.jsonl"), encoding="utf-8") as f:
            text = f.read()
    return [json.loads(l) for l in text.split("\n") if l.strip()]


def store_files(store_dir):
    proj = "statements-b.jsonl.gz" if os.path.exists(os.path.join(store_dir, "statements-b.jsonl.gz")) else "statements-b.jsonl"
    return [proj, "entities.jsonl", "quarantine-counts.json", "manifest.json"]


def sha_lf(path):
    """sha256 for --check: text outputs compared LF-normalised (a CRLF checkout of a tracked file is the
    same file, as register.py treats it); the gzip projection byte for byte."""
    with open(path, "rb") as f:
        data = f.read()
    if not path.endswith(".gz"):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pubclass(records):
    """pmid -> {design_class, source_class, tier} through tools/pubclass.mjs (classifyPubTypes)."""
    tmpdir = tempfile.mkdtemp(prefix="mm-pubclass-")
    try:
        inp, out = os.path.join(tmpdir, "in.json"), os.path.join(tmpdir, "out.json")
        with open(inp, "w", encoding="utf-8") as f:
            json.dump({p: {"pubtypes": r["pubtypes"], "title": r["title"], "mesh": r["mesh"]} for p, r in records.items()}, f)
        r = subprocess.run(["node", os.path.join(HERE, "pubclass.mjs"), inp, out], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("pubclass.mjs failed: " + r.stderr[-400:])
        return read_json(out)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def tool_versions():
    return {t: sha_file(os.path.join(HERE, t))[:16] for t in TOOLS if os.path.exists(os.path.join(HERE, t))}


def allowed_endpoints(seeds, vb):
    """P11: seed entities, V-B link endpoints and the members of V-B family endpoints."""
    ok = {r["id"] for r in seeds["rows"] if r.get("id") and r["check"] == "OK"}
    return ok, {e for link in vb["links"] for e in (link["subject"], link["object"])}


def build(online=False, work_dir=WORK_STORE, store_dir=STORE):
    net.set_offline(not online)
    seeds = read_json(os.path.join(MM, "registry", "seeds-v1.json"))
    maps = read_json(os.path.join(MM, "registry", "mappings-v1.json"))
    vb = load_registry("vb-v1.json")
    release = chembl_release()
    fp = FamPlex()
    lk = Lookups()
    res = Resolver(lk, fp)
    stats = collections.Counter()
    counters = {}
    # 1. candidates (r1_chembl.fetch first: the same batched lookups, in the same order, as T3's fetch,
    #    so an offline rebuild asks the cache for the same URLs)
    r1_chembl.fetch(seeds, lk)
    cands = r1_chembl.candidates(seeds, maps, lk, release, RUN_ID)
    cands += r1_signor.candidates(seeds, maps, RUN_ID)
    cands += r2_indra.candidates(seeds, maps, RUN_ID, counters)
    stats["candidates"] = len(cands)
    progress(f"candidates {len(cands)}")
    # 2-3. lookups and resolution
    prefetch(res, cands)
    progress(f"prefetch done; requests {net.counts()}")
    amap = {r["action_type"]: r for r in maps["chembl_action_types"]}
    aff = {}
    for a in r1_chembl.affinity_lines(r1_chembl.a_seed_drugs(seeds)):
        aff[(a["chembl"], a["target_chembl_id"])] = a
    tgt_entity_of = {}
    for c in cands:
        c["reasons"] = [c["map_reason"]] if c.get("map_reason") else []
        c["s_id"] = c["o_id"] = c["s_iso"] = c["o_iso"] = None
        if c["reasons"]:
            continue  # quarantined at parse level (P7-P9): its agents are not resolved (no lookups)
        for role in ("subj", "obj"):
            spec = c.get(role)
            if not spec:
                continue
            try:
                eid, iso, extra = resolve_spec(res, spec)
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
            if VOCAB["relations"].get(c["relation"], {}).get("quant"):
                members = (te or {}).get("members")
                c["quant"] = r1_chembl.quant_for(c["drug"], c["target"], members, aff, tgt_entity_of)
        if c.get("relation") and VOCAB["relations"].get(c["relation"], {}).get("quant") and not c.get("quant"):
            c["reasons"].append("NO_QUANT")
    # P11's Europe PMC endpoints: seed entities, V-B link endpoints and the members of V-B family endpoints
    seed_ids, vb_ids = allowed_endpoints(seeds, vb)
    vb_members = set()
    for e in sorted(vb_ids):
        ent = res.entities.get(e)
        if e.startswith("fam:") and ent is None:
            try:
                ent = res.fplx_family(e.split(":", 2)[2], "VB_ENDPOINT") if e.startswith("fam:FPLX:") else None
            except Quarantine:
                ent = None
        vb_members.update((ent or {}).get("members", []))
    allowed = seed_ids | vb_ids | vb_members

    def ok_end(x):
        return x is not None and (x in allowed or x.split("@")[0] in allowed)
    progress("resolution done")
    # 4. PubMed
    # Only candidates with no quarantine reason yet need a record (routing, context, quote checks); their
    # PMIDs are fetched in priority order, each tier in PMID order: R1; R2 abstract; R2 OA full text
    # eligible for the Europe PMC check (both endpoints allowed, a PMCID); other R2 OA; the rest. A reached
    # E-utilities cap so leaves the least useful records unfetched (those statements: NOT_ROUTED).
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
    pmids = sorted(prio, key=lambda p: (prio[p], int(p)))
    pstats = {}
    records = passb.pubmed_records(pmids, pstats)
    stats["pmids_cited_all"] = len({p for c in cands for p in c.get("pmid_candidates", [])})
    stats["pmids_cited"] = len(pmids)
    stats["pmids_with_pubmed_record"] = len(records)
    progress(f"pubmed records {len(records)} of {len(pmids)}")
    pc = pubclass(records) if records else {}
    p10 = maps["p10"]
    # 5. per-candidate Pass B
    for c in cands:
        cand_pm = [p for p in c.get("pmid_candidates", []) if p in records]
        if c["source"] == "CHEMBL_MECHANISM" and c.get("pmid_candidates"):
            cand_pm.sort(key=lambda p: (records[p]["published"] or "9999", int(p)))
        c["pmid"] = cand_pm[0] if cand_pm else (c["pmid_candidates"][0] if c.get("pmid_candidates") else None)
        rec = records.get(c["pmid"]) if c["pmid"] else None
        if c["pmid"] and rec is None:
            c["reasons"].append("NOT_ROUTED")
        c["side"] = passb.side(rec) if rec else "B"
        c["pubmed"] = rec
    # 6. Europe PMC subset (P11)
    oa = [c for c in cands if c["route"] == "R2" and c["locus"] == "OA_FULLTEXT" and not c["reasons"] and c["pmid"]
          and c["side"] == "B" and c.get("pmcid") and ok_end(c["s_id"]) and ok_end(c["o_id"])]
    arts, seen_arts = [], set()
    for c in sorted(oa, key=lambda c: (int(c["pmid"]), c["pmcid"])):
        if c["pmcid"] not in seen_arts:
            seen_arts.add(c["pmcid"])
            arts.append(c["pmcid"])
            if len(arts) == EPMC_MAX_ARTICLES:
                break
    stats["epmc_eligible_candidates"] = len(oa)
    stats["epmc_articles_selected"] = len(arts)
    texts = {}
    for a in arts:
        try:
            texts[a] = passb.europepmc(a)
        except net.CapReached:
            stats["epmc_cap_reached"] += 1
            break
    stats["epmc_fulltexts_with_body"] = sum(1 for t in texts.values() if t["body"])
    stats["epmc_fulltexts_firewall_term"] = sum(1 for t in texts.values() if t["body"] and passb.FW.hits(t["body"]))
    progress(f"europe pmc articles {len(texts)}; requests {net.counts()}")
    # 7. records: kept as JSON strings and counted on the fly (a large R2 pull must fit in memory);
    #    each candidate is released once its record is built
    admit, quar, cside = {}, [], []
    used = set()
    qcount, qroute = collections.Counter(), collections.Counter()
    dup = 0
    for i in range(len(cands)):
        c, cands[i] = cands[i], None
        r = record_of(c, pc, texts, p10, stats)
        reasons = list(c["reasons"])
        if not reasons and not (r["subject"] and r["object"] and r["relation"]):
            reasons.append("UNRESOLVED")
        if not reasons:
            errs = validate.check(r)
            if errs:
                reasons.append("VALIDATION_" + errs[0][0])
        if r["side"] == "C" and not reasons:
            cside.append((r["stmt_id"], dumps(r)))
            continue
        for who in ("subject", "object"):
            if r.get(who) and r[who].get("id"):
                used.add(r[who]["id"])
        if reasons:
            q = {"reason": reasons[0], "reasons": reasons, "route": c["route"], "source": c["source"], "ref": c["ref"],
                 "record": r, "raw_subject": compact_spec(c.get("subj")), "raw_object": compact_spec(c.get("obj"))}
            quar.append(((c["route"], c["source"], c["ref"], r["stmt_id"]), dumps(q)))
            qcount[(c["route"], reasons[0])] += 1
            qroute[c["route"]] += 1
            continue
        k, s = r["stmt_id"], dumps(r)
        if k in admit:
            dup += 1
            if s < admit[k][0]:
                admit[k] = (s, summary(r))
        else:
            admit[k] = (s, summary(r))
    stats["duplicate_stmt_ids_merged"] = dup
    stats["lookups_refused_at_cap"] = lk.cap_hits
    stats["lookups_http_failures"] = lk.http_failures
    keys = sorted(admit)
    quar.sort(key=lambda x: x[0])
    cside.sort(key=lambda x: x[0])
    progress(f"records: admitted {len(keys)}, quarantined {len(quar)}, c-side {len(cside)}")
    # 8. outputs
    write_lines(os.path.join(work_dir, "statements.jsonl"), (admit[k][0] for k in keys))
    write_lines(os.path.join(work_dir, "quarantine.jsonl"), (s for _, s in quar))
    write_lines(os.path.join(work_dir, "c-side.jsonl"), (s for _, s in cside))
    pms = sorted({admit[k][1]["pmid"] for k in keys if admit[k][1]["pmid"]}, key=int)
    write_json(os.path.join(work_dir, "pubmed-titles.json"), {p: records[p]["title"] for p in pms if p in records})
    proj_name = write_projection(store_dir, (projection(json.loads(admit[k][0])) for k in keys))
    used |= {e for e in vb_ids if e.startswith(("fam:", "cx:"))}  # V-B's member sets (tools/vb.py)
    ents = [res.entities[e] for e in sorted(used) if e in res.entities]
    write_jsonl(os.path.join(store_dir, "entities.jsonl"), ents)
    qcounts = {"by_route_reason": {f"{rt}|{rs}": n for (rt, rs), n in sorted(qcount.items())},
               "closed_list": REASONS + ["VALIDATION_<Mnn>"] + EXTRA_REASONS,
               "r2_dropped_database_evidence": dict(sorted((counters.get("dropped_database") or {}).items()))}
    write_json(os.path.join(store_dir, "quarantine-counts.json"), qcounts)
    man = manifest([admit[k][1] for k in keys], len(quar), qroute, len(cside), stats, pstats, release, work_dir)
    man["projection_file"] = proj_name
    write_json(os.path.join(store_dir, "manifest.json"), man)
    return man


def record_of(c, pc, texts, p10, stats):
    """The full statement record of a candidate after resolution and Pass B (P7-P12)."""
    r = base_record(c)
    r["subject"] = {"id": c["s_id"]} if c["s_id"] else None
    r["object"] = {"id": c["o_id"]} if c["o_id"] else None
    if c["s_iso"]:
        r["subject"]["isoform"] = c["s_iso"]
    if c["o_iso"]:
        r["object"]["isoform"] = c["o_iso"]
    r["relation"] = c.get("relation")
    r["sign"] = VOCAB["relations"].get(c.get("relation") or "", {}).get("sign")
    r["quant"] = c.get("quant")
    ev = {}
    if c["pmid"]:
        ev["pmid"] = c["pmid"]
    if c.get("db_record"):
        ev["db_record"] = c["db_record"]
    if c.get("doi") and not c["pmid"]:
        ev["doi"] = c["doi"]
    if c.get("pmcid"):
        ev["pmcid"] = c["pmcid"]
    rec = c["pubmed"]
    ev["published"] = (rec or {}).get("published") or c.get("published")
    tclass = pc.get(c["pmid"]) if c["pmid"] else None
    if c["route"] == "R1":
        r["context"]["species"] = c.get("species_fixed") or "NOT_STATED"
        r["labels"]["source_class"] = c.get("source_class")
        if c.get("source_class") == "REGISTRY":
            r["labels"]["tier"] = VOCAB["source_class_ceiling"]["REGISTRY"]
        else:
            r["labels"]["tier"] = (tclass or {}).get("tier")
        ev["locus"], ev["verification"] = "DATABASE", c["verification"]
        if c["source"] == "SIGNOR":
            parts = c.get("quote_parts") or [c.get("quote_raw") or ""]
            chosen, inabs = parts[0], False
            if rec:
                for part in parts:
                    if passb.quote_passes(part, rec["title"]) or passb.quote_passes(part, rec["abstract"]):
                        chosen, inabs = part, True
                        break
            ev["quote"], ev["quote_in_abstract"] = chosen, inabs
    else:
        if rec:
            r["context"]["species"] = passb.tag_species(rec["mesh"], p10)
            r["context"]["system"] = passb.tag_system(rec["mesh"], rec["pubtypes"], p10)
            r["context"]["scope"] = passb.tag_scope(rec["mesh"], p10)
        r["labels"]["source_class"] = (tclass or {}).get("source_class")
        r["labels"]["tier"] = (tclass or {}).get("tier")
        if c.get("claim_type") == "PROPOSAL":
            r["labels"]["epistemic"] = "SPECULATIVE"
        ev["quote"] = c.get("quote_raw") or ""
        loc = c["locus"]
        if loc == "ABSTRACT":
            ev["locus"] = "ABSTRACT"
            if rec and (passb.quote_passes(ev["quote"], rec["title"]) or passb.quote_passes(ev["quote"], rec["abstract"])):
                ev["verification"] = "V1"
            else:
                ev["verification"] = "V4"
                if not c["reasons"]:
                    stats["r2_quote_not_in_abstract"] += 1
        elif loc == "OA_FULLTEXT":
            ev["locus"] = "OA_FULLTEXT"
            t = texts.get(c.get("pmcid")) if c.get("pmcid") in texts else None
            if t is None:
                ev["verification"] = "V0"
            elif t["body"] and passb.quote_passes(ev["quote"], t["body"]):
                ev["verification"] = "V2"
                ev["licence"] = t["licence"]
            else:
                ev["verification"] = "V4"
        else:
            ev["locus"] = None
            ev["verification"] = "V4"
    r["evidence"] = {k: v for k, v in ev.items() if v is not None}
    r["side"] = c["side"]
    r["stmt_id"] = stmt_id(r)
    return r


def compact_spec(spec):
    """A quarantine record's raw agent, without the INDRA agent's nested detail."""
    if not spec or spec.get("src") != "indra":
        return spec
    a = spec.get("agent") or {}
    return {"src": "indra", "name": a.get("name"), "db_refs": a.get("db_refs"), "mods": len(a.get("mods") or [])}


def summary(r):
    """The fields the manifest counts, for one admitted record."""
    return {"route": r["extraction"]["route"], "source": r["extraction"]["tool"] + ":" + str(r["extraction"]["tool_version"]),
            "verification": r["extraction"]["route"] + "|" + r["evidence"]["verification"], "scope": r["context"]["scope"],
            "species": r["context"]["species"], "relation": r["relation"], "pmid": r["evidence"].get("pmid")}


def write_lines(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s in lines:
            f.write(s + "\n")


def manifest(summ, n_quar, qroute, n_c, stats, pstats, release, work_dir):
    def cnt(f):
        return dict(sorted(collections.Counter(s[f] for s in summ).items()))
    dates = indra_dates()
    return {
        "schema": "mechmap/p2/store-manifest/v1",
        "brief": "HANDOFF-2026-10-05 P12",
        "admitted": len(summ), "quarantined": n_quar, "c_side": n_c,
        "admitted_by_route": cnt("route"),
        "admitted_by_source": cnt("source"),
        "admitted_by_verification": cnt("verification"),
        "admitted_by_scope": cnt("scope"),
        "admitted_by_species": cnt("species"),
        "admitted_by_relation": cnt("relation"),
        "by_side": {"B_admitted": len(summ), "C": n_c},
        "quarantined_by_route": dict(sorted(qroute.items())),
        "pipeline": dict(sorted({**stats, **pstats}.items())),
        "work_store_sha256": {n: sha_file(os.path.join(work_dir, n)) for n in WORK_FILES},
        "tool_versions_sha256_16": tool_versions(),
        "famplex_commit": FAMPLEX_COMMIT, "chembl_release": release,
        "indra_query_dates": dates,
    }


def indra_dates():
    """First and last UTC fetch date over the cached R2 pages."""
    seeds = read_json(os.path.join(MM, "registry", "seeds-v1.json"))
    ds = set()
    for q in r2_indra.queries(seeds):
        off = 0
        while True:
            p = net.cache_path("GET", r2_indra.page_url(q, off))
            if not os.path.exists(p):
                break
            rec = read_json(p)
            if rec.get("fetched"):
                ds.add(rec["fetched"])
            if rec["status"] != 200:
                break
            j = json.loads(rec["body"])
            if len(j.get("statements") or {}) < r2_indra.MAX_STMTS or j.get("next_offset") is None:
                break
            off = j["next_offset"]
    return {"first": min(ds), "last": max(ds)} if ds else None


def check():
    tmp = tempfile.mkdtemp(prefix="mm-store-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        build(False, w, s)
        bad = []
        for d_new, d_old, names in ((w, WORK_STORE, WORK_FILES),
                                    (s, STORE, store_files(s))):
            for n in names:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if not os.path.exists(b) or sha_lf(a) != sha_lf(b):
                    bad.append(n)
        print("store --check: identical" if not bad else "store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        man = build(online="--online" in a)
        print("admitted", man["admitted"], "quarantined", man["quarantined"], "c_side", man["c_side"])
        print("by route", man["admitted_by_route"], "by verification", man["admitted_by_verification"])
        print("requests", net.counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
