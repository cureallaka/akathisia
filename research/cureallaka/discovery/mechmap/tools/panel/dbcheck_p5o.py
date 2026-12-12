"""P5O: V-A for the database routes (HANDOFF-2026-10-11b P3, T3 s1; validation-amendment-1.json va_database_routes;
review-p5p-2026-10-11.json P5P-D6). No model call. Every R1-ChEMBL and R1-UniProt-CA statement of the V-A frame
(runs/P5O/va-sample.json database_recheck) is re-checked against its LIVE database record with the logic of
tools/chembl_check.py and tools/uniprot_ca_check.py (net_p5o.LIVE_PREFIXES: the records are never read from an
earlier run's cache; a rerun reads this run's own answers back, so the output is reproducible).

    py -B discovery/mechmap/tools/panel/dbcheck_p5o.py --dry-run   # the plan: statements and requests, no request
    py -B discovery/mechmap/tools/panel/dbcheck_p5o.py             # online -> runs/P5O/va-db.json
    py -B discovery/mechmap/tools/panel/dbcheck_p5o.py --check     # offline: exit 1 when va-db.json is stale

ChEMBL (www.ebi.ac.uk, at most 100 requests), chembl_check.py's tests on the live records:
  MECHANISM (db_record chembl_mechanism:<mec_id>; mechanism.json?mec_id__in=..., one request): SOURCE the live record
    exists; MOLECULE the statement's subject is chembl:<molecule_chembl_id or parent_molecule_chembl_id>; RELATION the
    action type through mappings-v1.json (INHIBITOR -> INHIBITS_TRANSPORT on a protein whose label starts SLC);
    TARGET the target resolves to the object; REFERENCE with PubMed refs the PMID is one of them, with none no PMID.
  AFFINITY (BINDS; db_record chembl_document:<id>): SOURCE an affinity-v1.jsonl line of the subject's molecule whose
    live target resolves to the object; RELATION BINDS; REFERENCE the PMID of the line's earliest-year live document
    with a PubMed id (document.json?document_chembl_id__in=...); ACTIVITY a live activity of (molecule, the line's
    target, the statement's document) exists (activity.json, one request per statement).
  Target resolution (resolve.Resolver.chembl_target): SINGLE PROTEIN with one component -> uniprot:<accession>;
    PROTEIN FAMILY, SELECTIVITY GROUP or PROTEIN COMPLEX -> the object when it is fam:CHEMBL:<target id>, or when its
    member set (the pool's entity) equals the components' uniprot accessions; anything else does not resolve.
UniProt-CA (rest.uniprot.org, at most 10): uniprot_ca_check.py's REACTION, ENZYME, RELATION, PARTICIPANT and PMID
  tests on the live entry (r1_uniprot_ca.place and direction, the registered rules).
Result per statement: MATCH (every test passes), MISMATCH (a record answered and a test failed, or no live source),
NOT_CHECKED (a tool failure or a cap: outside the denominator). Output: ids, enums and counts only.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, ".."))
MM = os.path.normpath(os.path.join(TOOLS, ".."))
for _p in (TOOLS, HERE):
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import net_p5o  # noqa: E402  (first: it imports net and every earlier profile)
import net  # noqa: E402

RUN_DIR = os.path.join(MM, "runs", "P5O")
OUT = os.path.join(RUN_DIR, "va-db.json")
SAMPLE = os.path.join(RUN_DIR, "va-sample.json")
API = "https://www.ebi.ac.uk/chembl/api/data/"
UNIPROT = "https://rest.uniprot.org/uniprotkb/"
FAMILY_TYPES = ("PROTEIN FAMILY", "SELECTIVITY GROUP", "PROTEIN COMPLEX")


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def statements(ids):
    """stmt_id -> record and the pool's entities (engine v8's pass-2 pool, read only)."""
    sys.path.insert(0, os.path.join(MM, "engine", "val1"))
    import pool as poolmod  # noqa: E402
    pl = poolmod.load_pool()
    return {s: pl.graph.usable[s] for s in ids}, pl.inp.entities


def chunks(xs, n):
    xs = list(xs)
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def get_list(endpoint, field, ids, key):
    """{id: record} from <endpoint>.json?<field>__in=..., 100 ids per request."""
    out, failed = {}, False
    for part in chunks(sorted(ids), 100):
        url = f"{API}{endpoint}.json?{field}__in={','.join(part)}&limit=1000"
        try:
            j = net.get_json(url)
        except Exception:  # a tool failure or the cap: those ids stay unanswered
            failed = True
            continue
        for r in (j or {}).get(key + "s") or []:
            out[str(r.get(field))] = r
    return out, failed


def resolves(t, obj, ents):
    if not t:
        return False
    comps = [c.get("accession") for c in t.get("target_components") or [] if c.get("accession")]
    tt = t.get("target_type")
    if tt == "SINGLE PROTEIN":
        return len(comps) == 1 and obj == "uniprot:" + comps[0]
    if tt in FAMILY_TYPES:
        if obj == "fam:CHEMBL:" + str(t.get("target_chembl_id")):
            return True
        mem = set((ents.get(obj) or {}).get("members") or [])
        return bool(mem) and mem == {"uniprot:" + a for a in comps}
    return False


def relation_of(m, t, mv1):
    row = {r["action_type"]: r for r in mv1["chembl_action_types"]}.get(m.get("action_type") or "") or {}
    rel = row.get("relation", "UNMAPPED")
    comps = (t or {}).get("target_components") or []
    lab = " ".join(str(s.get("component_synonym") or "") for c in comps for s in c.get("target_component_synonyms") or []
                   if s.get("syn_type") == "GENE_SYMBOL").upper()
    if row.get("relation_if_target_gene_starts_SLC") and (t or {}).get("target_type") == "SINGLE PROTEIN" and \
            any(w.startswith("SLC") for w in lab.split()):
        rel = row["relation_if_target_gene_starts_SLC"]
    return rel


def plan(sample, recs):
    mech = sorted({str(recs[s]["evidence"]["db_record"]).split(":", 1)[1] for s in sample.get("R1-ChEMBL", [])
                   if str(recs[s]["evidence"].get("db_record") or "").startswith("chembl_mechanism:")})
    binds = [s for s in sample.get("R1-ChEMBL", []) if not str(recs[s]["evidence"].get("db_record") or "").startswith("chembl_mechanism:")]
    return mech, binds


def check(dry=False):
    sample = load_json(SAMPLE)["database_recheck"]
    ids = [s for r in sorted(sample) for s in sample[r]]
    recs, ents = statements(ids)
    mv1 = load_json(os.path.join(MM, "registry", "mappings-v1.json"))
    aff = [json.loads(x) for x in open(os.path.join(MM, "registry", "affinity-v1.jsonl"), encoding="utf-8") if x.strip()]
    mech_ids, binds = plan(sample, recs)
    drugs = sorted({recs[s]["subject"]["id"].split(":", 1)[1] for s in binds})
    lines = [a for a in aff if a["chembl"] in set(drugs)]
    if dry:
        print(json.dumps({"dry_run": True, "statements": {r: len(v) for r, v in sample.items()},
                          "chembl_mechanism_statements": len(sample.get("R1-ChEMBL", [])) - len(binds),
                          "chembl_affinity_statements": len(binds), "mechanism_records": len(mech_ids),
                          "affinity_lines_of_their_drugs": len(lines),
                          "planned_requests_upper_bound": {"www.ebi.ac.uk": 1 + 2 + -(-len({a['target_chembl_id'] for a in lines}) // 100)
                                                           + -(-len({d for a in lines for d in a['document_chembl_ids']}) // 100) + len(binds),
                                                           "rest.uniprot.org": len(sample.get("R1-UniProt-CA", []))},
                          "caps": {h: c for h, (_g, c) in net_p5o.HOSTS.items()}}, sort_keys=True))
        return None
    rows = []
    # ChEMBL mechanisms
    mechs, f1 = get_list("mechanism", "mec_id", mech_ids, "mechanism")
    tids = {str(m.get("target_chembl_id")) for m in mechs.values() if m.get("target_chembl_id")}
    tids |= {a["target_chembl_id"] for a in lines}
    targets, f2 = get_list("target", "target_chembl_id", tids, "target")
    for s in sample.get("R1-ChEMBL", []):
        r = recs[s]
        ev = r["evidence"]
        dbr = str(ev.get("db_record") or "")
        failed, kind = [], "MECHANISM" if dbr.startswith("chembl_mechanism:") else "AFFINITY"
        if kind == "MECHANISM":
            m = mechs.get(dbr.split(":", 1)[1])
            if m is None:
                rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": kind,
                             "result": "NOT_CHECKED" if f1 else "MISMATCH", "failed": [] if f1 else ["SOURCE"]})
                continue
            t = targets.get(str(m.get("target_chembl_id")))
            if t is None and f2:
                rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": kind, "result": "NOT_CHECKED", "failed": []})
                continue
            subj = r["subject"]["id"]
            if subj not in ("chembl:" + str(m.get("molecule_chembl_id")), "chembl:" + str(m.get("parent_molecule_chembl_id"))):
                failed.append("MOLECULE")
            if r["relation"] != relation_of(m, t, mv1):
                failed.append("RELATION")
            if not resolves(t, r["object"]["id"], ents):
                failed.append("TARGET")
            refs = sorted({str(x.get("ref_id")).strip() for x in m.get("mechanism_refs") or []
                           if x.get("ref_type") == "PubMed" and str(x.get("ref_id") or "").strip().isdigit()}, key=int)
            if (refs and str(ev.get("pmid")) not in refs) or (not refs and ev.get("pmid")):
                failed.append("REFERENCE")
            rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": kind, "result": "MISMATCH" if failed else "MATCH",
                         "failed": failed})
    # ChEMBL affinity lines
    docs_needed = {d for a in lines for d in a["document_chembl_ids"]}
    docs, f3 = get_list("document", "document_chembl_id", docs_needed, "document")
    for s in binds:
        r = recs[s]
        ev = r["evidence"]
        mol = r["subject"]["id"].split(":", 1)[1]
        mine = [a for a in lines if a["chembl"] == mol and resolves(targets.get(a["target_chembl_id"]), r["object"]["id"], ents)]
        if not mine:
            unanswered = f2 or any(a["target_chembl_id"] not in targets for a in lines if a["chembl"] == mol)
            rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": "AFFINITY",
                         "result": "NOT_CHECKED" if unanswered else "MISMATCH", "failed": [] if unanswered else ["SOURCE"]})
            continue
        failed = []
        if r["relation"] != "BINDS":
            failed.append("RELATION")
        exp = set()
        for a in mine:
            ds = sorted(((docs[x].get("year") or 9999), int(docs[x]["pubmed_id"]), x) for x in a["document_chembl_ids"]
                        if x in docs and docs[x].get("pubmed_id"))
            exp.add(str(ds[0][1]) if ds else None)
        if f3 and not any(x in docs for a in mine for x in a["document_chembl_ids"]):
            rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": "AFFINITY", "result": "NOT_CHECKED", "failed": []})
            continue
        if (str(ev.get("pmid")) if ev.get("pmid") else None) not in exp:
            failed.append("REFERENCE")
        doc = str(ev.get("db_record") or "").split(":", 1)[1] if str(ev.get("db_record") or "").startswith("chembl_document:") else None
        act = None
        if doc:
            hits = 0
            for a in mine:
                url = (f"{API}activity.json?molecule_chembl_id={mol}&target_chembl_id={a['target_chembl_id']}"
                       f"&document_chembl_id={doc}&limit=1")
                try:
                    j = net.get_json(url)
                    hits += int(((j or {}).get("page_meta") or {}).get("total_count") or 0)
                    act = True if act is None else act
                except Exception:
                    act = act if act else None
                    continue
            if act is None:
                rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": "AFFINITY", "result": "NOT_CHECKED", "failed": []})
                continue
            if hits == 0:
                failed.append("ACTIVITY")
        else:
            failed.append("ACTIVITY")
        rows.append({"stmt_id": s, "route": "R1-ChEMBL", "kind": "AFFINITY", "result": "MISMATCH" if failed else "MATCH",
                     "failed": failed})
    # UniProt-CA
    if sample.get("R1-UniProt-CA"):
        import r1_uniprot_ca as r1u
        import uniprot_ca_check as ucc
        from chebi import Chebi
        accs = sorted({str(recs[s]["evidence"]["db_record"]).split("#")[0].split(":", 1)[1] for s in sample["R1-UniProt-CA"]})
        entries, failed_acc = {}, set()
        for acc in accs:
            try:
                entries[acc] = net.get_json(r1u.url(acc))
            except Exception:
                failed_acc.add(acc)
        used, _oc = ucc.reactions(entries, Chebi())
        for s in sample["R1-UniProt-CA"]:
            acc = str(recs[s]["evidence"]["db_record"]).split("#")[0].split(":", 1)[1]
            if acc in failed_acc:
                rows.append({"stmt_id": s, "route": "R1-UniProt-CA", "kind": "CATALYTIC_ACTIVITY", "result": "NOT_CHECKED",
                             "failed": []})
                continue
            _n, mism, _exp = ucc.confirm([recs[s]], used)
            f = mism[0]["failed"] if mism else []
            rows.append({"stmt_id": s, "route": "R1-UniProt-CA", "kind": "CATALYTIC_ACTIVITY",
                         "result": "MISMATCH" if f else "MATCH", "failed": f})
    rows.sort(key=lambda x: (x["route"], x["stmt_id"]))
    c = collections.Counter(f"{x['route']}|{x['kind']}|{x['result']}" for x in rows)
    return {"label": "REGISTERED", "schema": "mechmap/p5o/va-db/v1",
            "registry": "validation-amendment-1.json va_database_routes; review-p5p-2026-10-11.json P5P-D6",
            "rule": "tools/panel/dbcheck_p5o.py (module docstring): chembl_check.py and uniprot_ca_check.py logic against "
                    "the live records; MATCH / checked is the route's precision estimate (va.py)",
            "counts": dict(sorted(c.items())),
            "failed_tests": dict(sorted(collections.Counter(t for x in rows for t in x["failed"]).items())),
            "rows": rows}


def text(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    args = sys.argv[1:]
    net_p5o.install()
    net_p5o.LIVE_PREFIXES[:] = [API + "mechanism.json", API + "target.json", API + "document.json",
                                API + "activity.json", UNIPROT]
    if "--dry-run" in args:
        net.set_offline(True)
        check(dry=True)
        return 0
    net.set_offline("--check" in args)
    doc = check()
    if "--check" in args:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text(doc)
        print("dbcheck p5o --check: " + ("OK" if ok else "STALE"))
        return 0 if ok else 1
    os.makedirs(RUN_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text(doc))
    print(json.dumps(doc["counts"], sort_keys=True), "failed tests", json.dumps(doc["failed_tests"], sort_keys=True))
    print("requests (profile P5O)", json.dumps(net_p5o.counts(), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
