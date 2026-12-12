"""R2 INDRA DB reader evidence for the seeds (HANDOFF-2026-10-05 P9; box I1).

    py -B discovery/mechmap/tools/r2_indra.py fetch      # detached in T4 (cap: net.py, 800 requests)
    py -B discovery/mechmap/tools/r2_indra.py summary                     # per-query record, offline

GET https://db.indra.bio/statements/from_agents?agent=<q>&format=json&ev_limit=50&max_stmts=200&offset=<n>
per seed r2 query, breadth-first (one page per unfinished query per round, seed order; see fetch), timeout
180 s, one retry after 30 s on a timeout or 5xx. Brief
correction C3: a query ends when a page returns fewer than max_stmts statements or next_offset is
null (end_of_statements is recorded, not trusted). Per query: pages, statements, evidences,
statements with more than 50 evidences (truncated), and COMPLETE, TRUNCATED (cap) or FAILED.
pid work/r2.pid, heartbeat work/r2.heartbeat.json, log work/r2.log. The per-query record is written to
runs/P2/retrieval/r2-queries.json (counts only).
Candidates: reader evidence only (source_api on READERS); database evidence dropped and counted;
any other source_api -> UNKNOWN_SOURCE. One record per (statement, evidence).
"""
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
from resolve import site_code  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK = os.path.join(MM, "work")
PID = os.path.join(WORK, "r2.pid")
HEART = os.path.join(WORK, "r2.heartbeat.json")
LOG = os.path.join(WORK, "r2.log")
RECORD = os.path.join(MM, "runs", "P2", "retrieval", "r2-queries.json")
MAX_STMTS = 200
EV_LIMIT = 50
ABSTRACT_SOURCES = {"pubmed", "xdd-pubmed", "cord19_abstract"}
OA_SOURCES = {"pmc_oa", "manuscripts", "cord19_pmc_xml"}


def page_url(q, offset):
    return "https://db.indra.bio/statements/from_agents?" + urllib.parse.urlencode(
        {"agent": q, "format": "json", "ev_limit": str(EV_LIMIT), "max_stmts": str(MAX_STMTS), "offset": str(offset)}, safe="@")


def queries(seeds):
    out = []
    for r in seeds["rows"]:
        if r["source"] == "A_SEED_DRUG":
            continue
        for q in r["r2_queries"]:
            if q not in out:
                out.append(q)
    return out


def get_page(q, offset):
    rec = net.get(page_url(q, offset), timeout=180, tries=2, backoff=30)
    if rec["status"] != 200:
        return None, rec
    return json.loads(rec["body"]), rec


def walk(q, offline=False):
    """Yield (offset, page json) for every cached/fetched page of a query; stops per C3.
    Returns via StopIteration value the query record."""
    rec = new_rec(q)
    offset = 0
    while True:
        try:
            page, raw = get_page(q, offset)
        except (net.CapReached, net.CacheMiss):
            # the pull stopped at the cap before this page (offline: the page is not in the cache)
            rec["status"] = "TRUNCATED"
            return rec
        if page is None:
            rec["status"] = "FAILED"
            rec["http_status"] = raw["status"]
            return rec
        end = add_page(rec, page)
        yield offset, page
        if end:
            return rec
        offset = page["next_offset"]


def record_of(q):
    """Walk every page of q (fetching misses unless offline) and return the query record."""
    g = walk(q)
    while True:
        try:
            next(g)
        except StopIteration as e:
            return e.value


def heartbeat(state):
    tmp = HEART + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, sort_keys=True)
    os.replace(tmp, HEART)


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg + "\n")


def new_rec(q):
    return {"query": q, "pages": 0, "statements": 0, "evidences": 0, "truncated_statements": 0, "status": "COMPLETE",
            "end_flags": []}


def add_page(rec, page):
    st = page.get("statements") or {}
    rec["pages"] += 1
    rec["statements"] += len(st)
    rec["evidences"] += sum(len(s.get("evidence") or []) for s in st.values())
    ec = page.get("evidence_counts") or {}
    rec["truncated_statements"] += sum(1 for h in st if (ec.get(h) or 0) > EV_LIMIT)
    rec["end_flags"].append(bool(page.get("end_of_statements")))
    return len(st) < MAX_STMTS or page.get("next_offset") is None


def fetch(seeds):
    """Breadth-first: each round asks every unfinished query for its next page, in seed order, so a reached
    cap leaves every query with its best-supported statements (INDRA orders statements by evidence count)
    rather than spending the cap on the single-evidence tail of the first queries. Each query is still
    paged by next_offset until its end (C3); pages already cached cost no request."""
    with open(PID, "w") as f:
        f.write(str(os.getpid()))
    qs = queries(seeds)
    state = {q: {"rec": new_rec(q), "offset": 0, "done": False} for q in qs}
    rnd = 0
    try:
        capped = False
        while not capped and any(not v["done"] for v in state.values()):
            rnd += 1
            for q in qs:
                v = state[q]
                if v["done"]:
                    continue
                try:
                    page, raw = get_page(q, v["offset"])
                except net.CapReached:
                    capped = True
                    break
                if page is None:
                    v["rec"]["status"], v["rec"]["http_status"], v["done"] = "FAILED", raw["status"], True
                    continue
                if add_page(v["rec"], page):
                    v["done"] = True
                else:
                    v["offset"] = page["next_offset"]
            c = net.counts().get("db.indra.bio", 0)
            done = sum(1 for v in state.values() if v["done"])
            total = sum(v["rec"]["statements"] for v in state.values())
            log(f"round {rnd}: queries finished {done}/{len(qs)}, statements {total}, requests {c}{' (cap reached)' if capped else ''}")
            heartbeat({"round": rnd, "queries_finished": done, "queries": len(qs), "requests_db.indra.bio": c,
                       "statements": total, "time": time.time()})
        # The record is re-derived from the cache by an offline walk (as `summary` does), so it also counts
        # pages cached earlier that this run had not reached when it stopped: the pages the store reads.
        net.set_offline(True)
        recs = [record_of(q) for q in qs]
        write_record(recs)
    finally:
        try:
            os.remove(PID)
        except OSError:
            pass
    return recs


def write_record(recs):
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    out = {"schema": "mechmap/p2/r2-queries/v1", "rule": "C3 end rule; ev_limit 50; max_stmts 200",
           "queries": [{k: v for k, v in r.items() if k != "end_flags"} | {"end_of_statements_true_pages": sum(r["end_flags"])} for r in recs]}
    with open(RECORD, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")


def candidates(seeds, maps, run_id, counters):
    """Candidate dicts for every reader evidence of every statement (deduplicated by statement hash and
    evidence source_hash). counters: dict filled with dropped/unknown counts."""
    readers = set(maps["indra"]["reader_source_apis"])
    dbs = set(maps["indra"]["database_source_apis"])
    tmap = maps["indra"]["types"]
    seen = set()
    out = []
    for q in queries(seeds):
        for _off, page in walk(q):
            for h, s in sorted((page.get("statements") or {}).items()):
                for i, ev in enumerate(s.get("evidence") or []):
                    key = (str(h), str(ev.get("source_hash", i)))
                    if key in seen:
                        continue
                    seen.add(key)
                    api = ev.get("source_api")
                    if api in dbs:
                        counters.setdefault("dropped_database", {}).setdefault(api, 0)
                        counters["dropped_database"][api] += 1
                        continue
                    c = make(s, h, ev, run_id, tmap)
                    if api not in readers:
                        c["map_reason"] = c["map_reason"] or "UNKNOWN_SOURCE"
                        c["unknown_source"] = True
                    out.append(c)
    return out


def agents_of(s):
    t = s.get("type")
    if t == "Complex":
        return None, None, s.get("members") or []
    if t in ("Phosphorylation", "Dephosphorylation") or "enz" in s or "sub" in s:
        return s.get("enz"), s.get("sub"), None
    if t == "Translocation":
        return s.get("agent"), None, None
    return s.get("subj"), s.get("obj"), None


def make(s, h, ev, run_id, tmap):
    t = s.get("type")
    rule = tmap.get(t, "UNMAPPED")
    subj, obj, members = agents_of(s)
    reason, rel, site = None, None, None
    if rule == "UNMAPPED":
        reason = "UNMAPPED"
    elif t == "Complex":
        if len(members) == 2:
            rel = "FORMS_COMPLEX"
            subj, obj = members[0], members[1]  # ordered by resolved id in tools/store.py
        else:
            reason = "NARY_COMPLEX"
    elif t in ("Phosphorylation", "Dephosphorylation"):
        site = site_code(s.get("residue"), s.get("position"))
        rel = rule if site else None
        reason = None if site else "NO_SITE"
    else:
        rel = rule
    if reason is None and subj is None:
        reason = "NO_SUBJECT"
    epi = ev.get("epistemics") or {}
    ann = ev.get("annotations") or {}
    cs = ann.get("content_source")
    text = ev.get("text") or ""
    if reason is None and epi.get("negated"):
        reason = "NEGATED"
    if reason is None and not text.strip():
        reason = "NO_TEXT"
    locus = "ABSTRACT" if cs in ABSTRACT_SOURCES else ("OA_FULLTEXT" if cs in OA_SOURCES else "V4")
    tr = ev.get("text_refs") or {}
    pmid = str(ev.get("pmid") or tr.get("PMID") or "").strip()
    obj_spec = None
    if t == "Translocation":
        obj_spec = {"src": "location", "name": s.get("to_location")} if s.get("to_location") else None
        if reason is None and obj_spec is None:
            reason = "NO_SUBJECT"
    elif obj is not None:
        obj_spec = {"src": "indra", "agent": obj}
    return {
        "route": "R2", "source": "INDRA", "ref": f"indra:{h}:{ev.get('source_hash', '')}",
        "subj": {"src": "indra", "agent": subj} if subj is not None else None, "obj": obj_spec,
        "relation": rel, "map_reason": reason, "site": site, "indra_type": t,
        "pmid_candidates": [pmid] if pmid.isdigit() else [], "pmid": None, "db_record": None,
        "doi": tr.get("DOI"), "pmcid": tr.get("PMCID"),
        "quote_raw": text, "locus": locus, "content_source": cs, "source_api": ev.get("source_api"),
        "verification": None, "source_class": None, "claim_type": "PROPOSAL" if epi.get("hypothesis") else "FINDING",
        "extraction": {"route": "R2", "tool": "indra_db_rest", "tool_version": ev.get("source_api"), "run_id": run_id},
    }


def main():
    a = sys.argv[1:]
    with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
        seeds = json.load(f)
    if a[:1] == ["fetch"]:
        recs = fetch(seeds)
        print("queries", len(recs), "statuses", {s: sum(1 for r in recs if r["status"] == s) for s in sorted({r["status"] for r in recs})})
        print("requests", net.counts())
        return
    if a[:1] == ["summary"]:
        net.set_offline(True)
        recs = [record_of(q) for q in queries(seeds)]
        write_record(recs)
        print("queries", len(recs), "statements", sum(r["statements"] for r in recs), "evidences", sum(r["evidences"] for r in recs))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
