"""RSI-5 T1 (HANDOFF-2026-10-13e §1.2, P4, P7): ChEMBL mechanisms and affinity activities for the coverage list
(registry/r1-coverage-v1.json), then the targets and documents they cite, under tools/rsi5_guard.py.

    py -B discovery/mechmap/tools/rsi5_fetch.py            fetch what is not cached, write runs/RSI-5/fetch.json
    py -B discovery/mechmap/tools/rsi5_fetch.py --offline  rebuild fetch.json from the cache only (0 requests)
    py -B discovery/mechmap/tools/rsi5_fetch.py --check    rebuild offline and compare with fetch.json on disk

Batches (§1.2): mechanism.json and activity.json take at most 50 molecule ids per request (molecule_chembl_id__in),
paged by limit=1000/offset; target.json 10 ids, document.json 50. Each page is cached under work/cache/rsi5/ keyed by
sha256 of the URL (body + .meta.json). Every attempt is appended to runs/RSI-5/requests.jsonl (name, host, url, status,
bytes, error); the P7 caps (www.ebi.ac.uk 250, rest.uniprot.org 10, for the whole cycle) count its request lines.
One request per second. HTTP 5xx, 429 or a connection error is retried once; a failure after that, or any other HTTP
error, is cached as unavailable and its ids are counted unavailable (an offline rebuild replays it; it is never
re-requested). A cap reached when a page is first due leaves a cap marker in the cache and a cap_reached line in
requests.jsonl and stops that step; the cap is never raised. A batch with any page unavailable contributes no rows.

Affinity filter (P4; tools/panel/engagement.py docstring lines 10-11 and affinity() lines 97-124, read, never
imported): standard_type Ki or Kd, target_organism Homo sapiens, pchembl_value present; one line per drug x target
with n, median pChEMBL (3 d.p.) and the document ids, targets and documents in ChEMBL-number order. No `only=` (the
r1-coverage audit found it drops target_chembl_id). Rows are de-duplicated by activity_id; a row without a target id,
with an unparsable pchembl_value, outside the filter, or for a molecule outside the batch is dropped and counted.
`load()` returns the cached bundle (mechanisms by drug, affinity lines, target and document records) for T2; it reads
the cache only and installs no guard (its caller does). fetch.json is counts only and carries no wall-clock time.

Orchestrator rulings (method review #7). R7-6: every response is validated before anything is counted (JOIN below,
>= 95% non-null per response); an invalid step stops the fetch, fetch.json says INVALID_RESPONSE and holds no yield;
every yield is {n, unit} with unit drugs, lines or edges. R7-2: runs/RSI-5/pairs-t1.json lists every distinct
drug -> target pair with each hop labelled; the tool exits 1 when a hop that has a value has an empty label, and
whenever fetch.json's status is not DONE.

Orchestrator rulings D-024 (after S1c's INVALID_RESPONSE on one 2-row mechanism response). R7-6 applies per step:
all of a step's responses together must be >= 95% non-null on each join group (a single response is still invalid
when malformed, or empty where an empty page is not allowed). A ChEMBL mechanism record with no target_chembl_id
('Unknown', 'Supplement' or any other) is TARGETLESS_MECHANISM: counted, listed by drug in fetch.json, and kept out
of the join-field check. A drug with no activity row takes its store/rsi4 entity label, source named (confirmed).
"""
import collections
import hashlib
import http.client
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
COVERAGE = os.path.join(MM, "registry", "r1-coverage-v1.json")
CACHE = os.path.join(MM, "work", "cache", "rsi5")
RUNS = os.path.join(MM, "runs", "RSI-5")
REQUESTS = os.path.join(RUNS, "requests.jsonl")
OUT = os.path.join(RUNS, "fetch.json")
HEARTBEAT = os.path.join(MM, "work", "rsi5", "fetch-heartbeat.json")
UA = "akathisia-research-program/mechmap-rsi5 (python urllib)"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
CAPS = {"www.ebi.ac.uk": 250, "rest.uniprot.org": 10, "eutils.ncbi.nlm.nih.gov": 20}
# D-026 (rulings a, b): per-endpoint caps inside the host caps; a molecule or Complex Portal request also counts
# against www.ebi.ac.uk's 250
NAME_CAPS = {"pubmed_efetch": 20, "chembl_molecule": 3, "complex_portal": 12}
XML_NAMES = {"pubmed_efetch"}  # bodies cached and returned as text (passb.parse_pubmed reads them), not JSON
LIMIT = 1000
AFFINITY_FILTER = "&standard_type__in=Ki,Kd&target_organism=Homo%20sapiens&pchembl_value__isnull=false"
# name -> (endpoint, id field, ids per request, response key)
STEPS = {"chembl_mechanism": ("mechanism", "molecule_chembl_id", 50, "mechanisms"),
         "chembl_activity": ("activity", "molecule_chembl_id", 50, "activities"),
         "chembl_target": ("target", "target_chembl_id", 10, "targets"),
         "chembl_document": ("document", "document_chembl_id", 50, "documents")}
REGULATORY = {"DailyMed", "FDA"}  # tools/r1_chembl.py REGULATORY
# R7-6 (per step, D-024): join-field groups (a row passes a group when any of its fields is non-null); all of a step's
# responses together must pass each group in at least MIN_NONNULL of their rows (TARGETLESS_MECHANISM rows excluded),
# or the step is INVALID_RESPONSE and nothing downstream is counted
TARGETLESS = "TARGETLESS_MECHANISM"
JOIN = {"chembl_mechanism": (("molecule_chembl_id",), ("target_chembl_id",)),
        "chembl_activity": (("molecule_chembl_id",), ("target_chembl_id",)),
        "chembl_target": (("target_type",), ("target_components",)),
        "chembl_document": (("pubmed_id", "year"),)}
MIN_NONNULL = 0.95
PAIRS = os.path.join(RUNS, "pairs-t1.json")
# R7-2 drug-hop label fallback: §1.2 has no molecule endpoint, so a drug with no activity row has no ChEMBL
# molecule_pref_name in the fetch; its store/rsi4 entity label is used and its source named
STORE_ENTITIES = os.path.join(MM, "store", "rsi4", "entities.jsonl")
NO_PREF_NAME = "NO_PREF_NAME"
_USED = {}


class CapReached(RuntimeError):
    pass


def num(cid):
    return int(cid.replace("CHEMBL", ""))


def cache_path(url):
    return os.path.join(CACHE, hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".json")


def used(host):
    """Request lines in requests.jsonl for a host (the whole cycle; a retry is a request)."""
    if not _USED:
        _USED["n"] = collections.Counter()
        if os.path.exists(REQUESTS):
            for line in open(REQUESTS, encoding="utf-8"):
                r = json.loads(line)
                if r.get("kind") == "request":
                    _USED["n"][r["host"]] += 1
                    _USED["n"]["name:" + r["name"]] += 1
    return _USED["n"][host]


def _cap_hit(host, name):
    """(what, cap) for the first reached cap, host first, then the endpoint's (NAME_CAPS); else None."""
    if used(host) >= CAPS[host]:
        return host, CAPS[host]
    if name in NAME_CAPS and _USED["n"]["name:" + name] >= NAME_CAPS[name]:
        return name, NAME_CAPS[name]
    return None


def _append(path, rec):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def _beat(**kw):
    os.makedirs(os.path.dirname(HEARTBEAT), exist_ok=True)
    with open(HEARTBEAT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(kw, requests=dict(_USED.get("n") or {})), f, sort_keys=True)
        f.write("\n")


class SameHostOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if (urllib.parse.urlsplit(newurl).hostname or "").lower() != (urllib.parse.urlsplit(req.full_url).hostname
                                                                       or "").lower():
            raise PermissionError("RSI5_GUARD redirect to another host: %r" % newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _write_meta(path, meta):
    os.makedirs(CACHE, exist_ok=True)
    with open(path + ".meta.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=1, sort_keys=True)
        f.write("\n")


def _live(name, url, path):
    host = urllib.parse.urlsplit(url).hostname
    meta = {"name": name, "url": url, "attempts": 0, "status": None, "bytes": 0, "errors": []}
    while meta["attempts"] < 2:
        hit = _cap_hit(host, name)
        if hit:
            _append(REQUESTS, {"kind": "cap_reached", "name": name, "host": host, "url": url, "cap": hit[1],
                               "cap_on": hit[0]})
            if meta["attempts"] == 0:
                _write_meta(path, dict(meta, cap_reached=True, unavailable=True))
                raise CapReached("%s: cap %d reached" % hit)
            break
        meta["attempts"] += 1
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        status, body, err = None, b"", None
        try:
            with urllib.request.build_opener(SameHostOnly()).open(req, timeout=120) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, err = e.code, "HTTP %d" % e.code
        except urllib.error.URLError as e:
            if isinstance(e.reason, PermissionError):
                raise e.reason
            err = "URLError: " + str(e.reason)[:120]
        except (TimeoutError, ConnectionError, http.client.HTTPException) as e:
            err = type(e).__name__ + ": " + str(e)[:120]
        _USED["n"][host] += 1
        _USED["n"]["name:" + name] += 1
        if status == 200:
            try:
                ET.fromstring(body) if name in XML_NAMES else json.loads(body.decode("utf-8"))
            except (ValueError, ET.ParseError):
                status, err = None, "200 with a body that is not " + ("XML" if name in XML_NAMES else "JSON")
        _append(REQUESTS, {"kind": "request", "name": name, "host": host, "url": url, "status": status,
                           "bytes": len(body), "attempt": meta["attempts"], "error": err})
        time.sleep(1)
        if status == 200:
            os.makedirs(CACHE, exist_ok=True)
            with open(path, "wb") as f:
                f.write(body)
            meta.update(status=200, bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
            break
        meta["status"] = status
        meta["errors"].append(err)
        if status is not None and status != 429 and status < 500:
            break
        time.sleep(2)
    meta["unavailable"] = meta["status"] != 200
    _write_meta(path, meta)
    return meta


def page(name, url, offline):
    """('ok', json, meta) | ('unavailable', None, meta) | ('cap', None, meta); a cached cap marker replays as cap."""
    path = cache_path(url)
    if os.path.exists(path + ".meta.json"):
        with open(path + ".meta.json", encoding="utf-8") as f:
            meta = json.load(f)
    elif offline:
        raise SystemExit("not cached (offline): " + url)
    else:
        try:
            meta = _live(name, url, path)
        except CapReached:
            with open(path + ".meta.json", encoding="utf-8") as f:
                return "cap", None, json.load(f)
        _beat(status="RUNNING", step=name)
    if meta.get("cap_reached"):
        return "cap", None, meta
    if meta.get("unavailable"):
        return "unavailable", None, meta
    with open(path, encoding="utf-8") as f:
        return "ok", (f.read() if name in XML_NAMES else json.load(f)), meta


def nonnull(v):
    return v is not None and v != ""


def check_page(name, j):
    """R7-6: None when a response is valid, else the reason. Empty is valid only for mechanism and activity pages
    whose total_count is 0 (a drug may have neither); a target or document batch always names ids that exist. The
    join-field check is per step (D-024) and made in step()."""
    key = STEPS[name][3]
    if not isinstance(j, dict) or not isinstance(j.get(key), list) \
            or not isinstance((j.get("page_meta") or {}).get("total_count"), int):
        return "shape"
    if not j[key]:
        return None if j["page_meta"]["total_count"] == 0 and name in ("chembl_mechanism", "chembl_activity") else "empty"
    return None


def targetless(name, r):
    """D-024: a mechanism record with no target_chembl_id is TARGETLESS_MECHANISM (out of the join-field check)."""
    return name == "chembl_mechanism" and isinstance(r, dict) and not nonnull(r.get("target_chembl_id"))


def step(name, ids, offline, extra=""):
    """Rows of every batch of `ids`; per-batch outcome counts; the ids of batches without rows; R7-6 validation."""
    endpoint, field, size, key = STEPS[name]
    rows, lost, st, bad = [], [], collections.Counter(), collections.Counter()
    nn, checked, excluded = collections.Counter(), 0, 0
    batches =[ids[i:i + size] for i in range(0, len(ids), size)]
    for bi, chunk in enumerate(batches):
        base = CHEMBL + endpoint + ".json?" + field + "__in=" + ",".join(chunk) + extra
        got, offset, outcome = [], 0, "ok"
        while True:
            how, j, meta = page(name, base + "&limit=%d&offset=%d" % (LIMIT, offset), offline)
            st["pages"] += 1
            st["attempts"] += meta.get("attempts") or 0
            st["bytes"] += meta.get("bytes") or 0
            if how != "ok":
                outcome = how
                break
            why = check_page(name, j)
            if why:
                bad[why] += 1
            if why == "shape":
                outcome = "invalid"
                break
            for r in j[key]:
                if targetless(name, r):
                    excluded += 1
                    continue
                checked += 1
                for group in JOIN[name]:
                    nn["|".join(group)] += isinstance(r, dict) and any(nonnull(r.get(f)) for f in group)
            got += j[key]
            offset += LIMIT
            if offset >= j["page_meta"]["total_count"]:
                st["total_count"] += j["page_meta"]["total_count"]
                break
        st["batches_" + outcome] += 1
        if outcome == "ok":
            rows += got
        else:
            lost += chunk
        if outcome == "cap":  # the step stops; later batches are never requested
            st["batches_not_requested_after_cap"] += len(batches) - bi - 1
            lost += [x for c in batches[bi + 1:] for x in c]
            break
    st["batches"] = len(batches)
    st["rows"] = len(rows)
    groups = ["|".join(x) for x in JOIN[name]]
    under = [g for g in groups if nn[g] < MIN_NONNULL * checked]
    val = {"status": "INVALID_RESPONSE" if bad or under or st["rows"] != st["total_count"] else "VALID",
           "invalid_responses": dict(sorted(bad.items())), "rows_equal_total_count": st["rows"] == st["total_count"],
           "join_nonnull_rows": {g: "%d/%d" % (nn[g], checked) for g in groups},
           "join_groups_under_min_nonnull": under, "min_nonnull_per_step": MIN_NONNULL}
    if name == "chembl_mechanism":
        val["join_check_excluded_rows"] = {TARGETLESS: excluded}
    return rows, dict(sorted(st.items()), validation=val), lost


def affinity_lines(acts, drugs):
    """engagement.affinity()'s lines over `acts` (P4 filter re-checked client-side), and the drop counts."""
    want, seen, by, drop = set(drugs), set(), {}, collections.Counter()
    for a in acts:
        aid = a.get("activity_id")
        if aid is not None and aid in seen:
            drop["duplicate_activity_id"] += 1
            continue
        seen.add(aid)
        mid, tid = a.get("molecule_chembl_id"), a.get("target_chembl_id")
        if mid not in want:
            drop["molecule_outside_list"] += 1
            continue
        if not tid:
            drop["no_target_chembl_id"] += 1
            continue
        if a.get("standard_type") not in ("Ki", "Kd") or a.get("target_organism") != "Homo sapiens":
            drop["outside_filter"] += 1
            continue
        try:
            v = float(a.get("pchembl_value"))
        except (TypeError, ValueError):
            drop["pchembl_value_unparsable"] += 1
            continue
        t = by.setdefault((mid, tid), {"v": [], "docs": set()})
        t["v"].append(v)
        if a.get("document_chembl_id"):
            t["docs"].add(a["document_chembl_id"])
    order = {d: i for i, d in enumerate(drugs)}
    lines = [{"chembl": d, "target_chembl_id": tid, "n": len(t["v"]),
              "median_pchembl": round(statistics.median(t["v"]), 3),
              "document_chembl_ids": sorted(t["docs"], key=num)}
             for (d, tid), t in sorted(by.items(), key=lambda kv: (order[kv[0][0]], num(kv[0][1])))]
    return lines, dict(sorted(drop.items()))


def drug_names(drugs, arows):
    """R7-2 drug hop: (label, source). ChEMBL molecule_pref_name from the activity rows, NO_PREF_NAME where ChEMBL
    gives none; a drug with no activity row takes its store/rsi4 entity label. Also the drugs with two names."""
    seen = collections.defaultdict(collections.Counter)
    for a in arows:
        seen[a.get("molecule_chembl_id")][a.get("molecule_pref_name") or ""] += 1
    with open(STORE_ENTITIES, encoding="utf-8") as f:
        store = {e["id"]: e.get("label") or "" for e in map(json.loads, f)}
    out, conflicts = {}, []
    for d in drugs:
        if d in seen:
            named = sorted(n for n in seen[d] if n)
            if len(named) > 1:
                conflicts.append(d)
            out[d] = (named[0] if named else NO_PREF_NAME, "chembl_activity.molecule_pref_name")
        else:
            out[d] = (store.get("chembl:" + d, ""), "store/rsi4 entities.jsonl label (no molecule endpoint in §1.2)")
    return out, conflicts


def pair_list(drugs, mech, aff, tgt, names):
    """R7-2: every distinct drug -> target pair, each hop labelled; the pairs with an empty label on a hop that has a
    value (drug pref name, target pref name, target type, a component without its accession)."""
    pairs = {}
    for d, ms in mech.items():
        for m in ms:
            if m.get("target_chembl_id"):
                p = pairs.setdefault((d, m["target_chembl_id"]), {"mechanism_lines": [], "affinity_line": None})
                p["mechanism_lines"].append({"mec_id": m.get("mec_id"), "action_type": m.get("action_type"),
                                             "mechanism_of_action": m.get("mechanism_of_action"),
                                             "ref_types": sorted({r.get("ref_type") or "" for r in m.get("mechanism_refs") or []})})
    for a in aff:
        pairs.setdefault((a["chembl"], a["target_chembl_id"]), {"mechanism_lines": [], "affinity_line": None})[
            "affinity_line"] = {k: a[k] for k in ("n", "median_pchembl", "document_chembl_ids")}
    order = {d: i for i, d in enumerate(drugs)}
    rows, empty = [], []
    for d, tid in sorted(pairs, key=lambda k: (order[k[0]], num(k[1]))):
        p, t = pairs[(d, tid)], tgt.get(tid) or {}
        row = {"drug": {"chembl_id": d, "pref_name": names[d][0], "label_source": names[d][1]},
               "target": {"chembl_id": tid, "pref_name": t.get("pref_name"), "target_type": t.get("target_type"),
                          "organism": t.get("organism"),
                          "component_accessions": [c.get("accession") for c in t.get("target_components") or []]},
               "sources": [s for s, v in (("affinity", p["affinity_line"]), ("mechanism", p["mechanism_lines"])) if v],
               "mechanism_lines": p["mechanism_lines"], "affinity_line": p["affinity_line"]}
        holes = [h for h, v in (("drug.pref_name", row["drug"]["pref_name"]), ("target.pref_name", t.get("pref_name")),
                                ("target.target_type", t.get("target_type"))) if not nonnull(v)]
        if any(not nonnull(x) for x in row["target"]["component_accessions"]):
            holes.append("target.component_accessions")
        if holes:
            empty.append({"drug": d, "target": tid, "empty": holes})
        rows.append(row)
    return rows, empty


def bundle(offline):
    """(fetch.json, the data for T2, pairs-t1.json); the last two are None when a step is INVALID_RESPONSE."""
    with open(COVERAGE, encoding="utf-8") as f:
        drugs = [d["molecule_chembl_id"] for d in json.load(f)["drugs"]]
    head = {
        "schema": "mechmap/rsi5-fetch/v3", "brief": "HANDOFF-2026-10-13e.md T1 (R7-6, R7-2, D-024)", "tool": "tools/rsi5_fetch.py",
        "command": "py -B discovery/mechmap/tools/rsi5_fetch.py",
        "check": "py -B discovery/mechmap/tools/rsi5_fetch.py --check",
        "cache": "work/cache/rsi5/ (gitignored; keyed by sha256 of the URL); every attempt in runs/RSI-5/requests.jsonl",
        "inputs_sha256": {"registry/r1-coverage-v1.json (raw bytes)": hashlib.sha256(open(COVERAGE, "rb").read()).hexdigest(),
                          "store/rsi4/entities.jsonl (raw bytes; drug-hop label fallback only)":
                              hashlib.sha256(open(STORE_ENTITIES, "rb").read()).hexdigest()},
        "affinity_filter": "standard_type Ki or Kd, target_organism Homo sapiens, pchembl_value present (P4); no only=",
        "validation_rule": "R7-6 per step (D-024): over all of a step's responses together, each join group non-null "
                           "in >= 95% of rows ("
                           + "; ".join("%s: %s" % (k, ", ".join(" or ".join(g) for g in v)) for k, v in JOIN.items())
                           + "), mechanism records without target_chembl_id excluded as " + TARGETLESS + " (counted and "
                             "listed by drug under mechanisms); an empty target or document response, a malformed "
                             "response, or rows != total_count make the step INVALID_RESPONSE, and no count is made from it",
        "units": "every yield is {n, unit} with unit drugs, lines or edges (an edge = one distinct drug -> target pair); "
                 "other counts name their unit in the key"}
    steps = {}

    def stop_if_invalid():
        bad = sorted(k for k, v in steps.items() if v["validation"]["status"] != "VALID")
        if bad:
            return dict(head, status="INVALID_RESPONSE", invalid_steps=bad, steps=steps,
                        requests_this_fetch={"www.ebi.ac.uk": sum(s["attempts"] for s in steps.values()),
                                             "bytes": sum(s["bytes"] for s in steps.values()), "rest.uniprot.org": 0},
                        note="R7-6: no count is made from an invalid step and later steps are not requested")
        return None

    mrows, steps["chembl_mechanism"], mlost = step("chembl_mechanism", drugs, offline)
    arows, steps["chembl_activity"], alost = step("chembl_activity", drugs, offline, AFFINITY_FILTER)
    if stop_if_invalid():
        return stop_if_invalid(), None, None
    mech = collections.defaultdict(list)
    m_outside = 0
    for m in mrows:
        if m.get("molecule_chembl_id") in set(drugs):
            mech[m["molecule_chembl_id"]].append(m)
        else:
            m_outside += 1
    for d in mech:
        mech[d].sort(key=lambda m: m.get("mec_id") or 0)
    aff, drop = affinity_lines(arows, drugs)
    t_mech = {m["target_chembl_id"] for ms in mech.values() for m in ms if m.get("target_chembl_id")}
    t_aff = {a["target_chembl_id"] for a in aff}
    tids = sorted(t_mech | t_aff, key=num)
    trows, steps["chembl_target"], tlost = step("chembl_target", tids, offline)
    if stop_if_invalid():
        return stop_if_invalid(), None, None
    tgt = {t["target_chembl_id"]: t for t in trows if t.get("target_chembl_id") in set(tids)}
    dids = sorted({x for a in aff for x in a["document_chembl_ids"]}, key=num)
    drows, steps["chembl_document"], dlost = step("chembl_document", dids, offline)
    if stop_if_invalid():
        return stop_if_invalid(), None, None
    doc = {d["document_chembl_id"]: d for d in drows if d.get("document_chembl_id") in set(dids)}
    names, name_conflicts = drug_names(drugs, arows)
    prs, empty = pair_list(drugs, mech, aff, tgt, names)
    data = {"drugs": drugs, "mechanisms": dict(mech), "affinity": aff, "targets": tgt, "documents": doc,
            "drug_names": names, "pairs": prs,
            "unavailable": {"mechanism_drugs": mlost, "activity_drugs": alost, "targets": tlost, "documents": dlost}}
    refs = collections.Counter()
    for ms in mech.values():
        for m in ms:
            types = {r.get("ref_type") for r in m.get("mechanism_refs") or []}
            pm = any(r.get("ref_type") == "PubMed" and str(r.get("ref_id") or "").strip().isdigit()
                     for r in m.get("mechanism_refs") or [])
            refs["pubmed" if pm else "regulatory_only" if types and types <= REGULATORY else "other_or_none"] += 1
    d_aff = {a["chembl"] for a in aff}
    pm_docs = {d for d, r in doc.items() if r.get("pubmed_id")}
    doc_counts = {"cited": len(dids), "fetched": len(doc), "with_pubmed_id": len(pm_docs),
                  "unavailable_or_cap": len(dlost), "missing_from_responses": len(set(dids) - set(doc) - set(dlost)),
                  "affinity_lines_with_a_pubmed_document": sum(1 for a in aff if pm_docs & set(a["document_chembl_ids"]))}
    doc_counts = {"documents_" + k: v for k, v in doc_counts.items() if k != "affinity_lines_with_a_pubmed_document"}
    doc_counts["documents_with_year"] = sum(1 for r in doc.values() if r.get("year"))
    src = collections.Counter(tuple(p["sources"]) for p in prs)
    d_pair = {p["drug"]["chembl_id"] for p in prs}

    def y(n, unit):
        return {"n": n, "unit": unit}

    yields = {
        "coverage_drugs": y(len(drugs), "drugs"), "drugs_with_mechanisms": y(len(mech), "drugs"),
        "drugs_with_targeted_mechanisms": y(sum(1 for ms in mech.values() if any(m.get("target_chembl_id") for m in ms)), "drugs"),
        "drugs_with_affinity_lines": y(len(d_aff), "drugs"), "drugs_with_both": y(len(set(mech) & d_aff), "drugs"),
        "drugs_with_neither": y(sum(1 for d in drugs if d not in mech and d not in d_aff), "drugs"),
        "drugs_with_a_pair": y(len(d_pair), "drugs"),
        "mechanism_lines": y(sum(len(v) for v in mech.values()), "lines"),
        "mechanism_lines_with_a_target": y(sum(1 for ms in mech.values() for m in ms if m.get("target_chembl_id")), "lines"),
        "affinity_lines": y(len(aff), "lines"),
        "affinity_lines_with_a_pubmed_document": y(sum(1 for a in aff if pm_docs & set(a["document_chembl_ids"])), "lines"),
        "drug_target_pairs": y(len(prs), "edges"),
        "drug_target_pairs_mechanism_only": y(src[("mechanism",)], "edges"),
        "drug_target_pairs_affinity_only": y(src[("affinity",)], "edges"),
        "drug_target_pairs_both_sources": y(src[("affinity", "mechanism")], "edges")}
    lost = len(mlost) + len(alost) + len(tlost) + len(dlost)
    missing = len(set(tids) - set(tgt) - set(tlost)) + doc_counts["documents_missing_from_responses"]
    out = dict(head, **{
        "status": "DONE" if not (lost or missing or empty or name_conflicts) else "INCOMPLETE",
        "status_rule": "DONE only when every step is VALID (R7-6), nothing is unavailable, capped or missing from the "
                       "responses, no pair has an empty label (R7-2) and no drug has two ChEMBL names",
        "steps": steps,
        "requests_this_fetch": {"www.ebi.ac.uk": sum(s["attempts"] for s in steps.values()),
                                "bytes": sum(s["bytes"] for s in steps.values()), "rest.uniprot.org": 0},
        "yields": yields,
        "drug_ids_unavailable_or_cap": {"mechanism": len(mlost), "activity": len(alost)},
        "drug_label_sources_drugs": dict(sorted(collections.Counter(v[1] for v in names.values()).items())),
        "drugs_with_no_chembl_pref_name": sum(1 for v in names.values() if v[0] == NO_PREF_NAME),
        "drugs_with_two_chembl_names": len(name_conflicts),
        "mechanisms": {"mechanism_rows_for_molecules_outside_batch": m_outside,
                       "mechanism_lines_without_target_chembl_id": sum(1 for ms in mech.values() for m in ms if not m.get("target_chembl_id")),
                       "targetless_mechanism_label": TARGETLESS,
                       "targetless_mechanism_by_drug": {
                           d: {"lines": len(t), "action_types": sorted({m.get("action_type") or "" for m in t}),
                               "mechanism_of_action": sorted({m.get("mechanism_of_action") or "" for m in t})}
                           for d, t in ((d, [m for m in mech[d] if targetless("chembl_mechanism", m)]) for d in drugs if d in mech)
                           if t},
                       "mechanism_lines_by_action_type": dict(sorted(collections.Counter(m.get("action_type") or "" for ms in mech.values() for m in ms).items())),
                       "mechanism_lines_by_refs": dict(sorted(refs.items()))},
        "activities": {"activity_rows": len(arows), "activity_rows_dropped": drop,
                       "activity_rows_in_affinity_lines": sum(a["n"] for a in aff)},
        "targets": {"targets_reached": len(tids), "targets_from_mechanisms": len(t_mech), "targets_from_affinity": len(t_aff),
                    "targets_fetched": len(tgt), "targets_unavailable_or_cap": len(tlost),
                    "targets_missing_from_responses": len(set(tids) - set(tgt) - set(tlost)),
                    "targets_by_type": dict(sorted(collections.Counter(t.get("target_type") or "" for t in tgt.values()).items())),
                    "targets_without_components": sum(1 for t in tgt.values() if not t.get("target_components"))},
        "documents": doc_counts,
        "pairs_t1": {"file": "runs/RSI-5/pairs-t1.json", "pairs_with_an_empty_label_edges": len(empty)}})
    pairs_doc = dict({k: head[k] for k in ("brief", "tool", "command", "check")}, **{
        "schema": "mechmap/rsi5-pairs-t1/v1",
        "unit": "edges: one row per distinct drug -> target pair the fetch found (mechanism lines with a target, "
                "affinity lines); T2 adds the resolved store entity and its label, T3 the verdicts",
        "hops": "drug: ChEMBL id, pref_name (ChEMBL molecule_pref_name from the activity rows, NO_PREF_NAME where "
                "ChEMBL has none, else the store/rsi4 entity label; label_source names which); target: ChEMBL id, "
                "pref_name, target_type, organism, component accessions (target.json)",
        "counts": {"pairs_edges": len(prs), "drugs": len(d_pair), "targets": len({p["target"]["chembl_id"] for p in prs}),
                   "pairs_by_sources_edges": {"+".join(k): v for k, v in sorted(src.items())},
                   "pairs_with_an_empty_label_edges": len(empty)},
        "empty_label_pairs": empty, "pairs": prs})
    return out, data, pairs_doc


def load():
    """The cached bundle for T2 (cache only, no request)."""
    return bundle(True)[1]


def text(doc):
    return json.dumps(doc, indent=1, sort_keys=True) + "\n"


def main():
    a = sys.argv[1:]
    if a not in ([], ["--offline"], ["--check"]):
        sys.exit(__doc__)
    offline = bool(a)
    G.install(urls=() if offline else tuple(STEPS))
    if not offline:
        _beat(status="STARTING")
    try:
        doc, _, pairs = bundle(offline)
    except BaseException as e:
        if not offline:
            _beat(status="ERROR", error=type(e).__name__ + ": " + str(e)[:200])
        raise
    files = [(OUT, doc)] + ([(PAIRS, pairs)] if pairs is not None else [])
    if a == ["--check"]:
        same = all(os.path.exists(p) and open(p, encoding="utf-8").read() == text(d) for p, d in files)
        print("identical" if same else "DIFFERS")
        sys.exit(0 if same else 1)
    os.makedirs(RUNS, exist_ok=True)
    for p, d in files:
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text(d))
    if not offline:
        _beat(status=doc["status"], requests_this_fetch=doc["requests_this_fetch"])
    print(json.dumps({k: doc.get(k) for k in ("status", "invalid_steps", "requests_this_fetch", "yields")}, sort_keys=True))
    if pairs is not None and pairs["empty_label_pairs"]:
        print("R7-2: %d pairs have an empty label on a hop that has a value" % len(pairs["empty_label_pairs"]),
              file=sys.stderr)
    sys.exit(0 if doc["status"] == "DONE" else 1)


if __name__ == "__main__":
    main()
