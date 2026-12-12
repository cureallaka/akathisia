"""Full-text retry for store v2 (HANDOFF-2026-10-05b P7; box E1; review-p2 P2-D6).

    py -B discovery/mechmap/tools/passb_p2b.py retry      # online (T4): for work/store-v2/p7-candidates.json
    py -B discovery/mechmap/tools/passb_p2b.py summary    # offline: replay the record, print outcome counts

Candidates (store_v2.py build writes them to work/store-v2/p7-candidates.json): R2 statements admitted under P6
that are V0 with locus OA_FULLTEXT, or V4 because their article answered 5xx in P2 (C9); their PMCIDs, sorted.
1. NCBI PMC: POST efetch db=pmc, at most 100 PMCIDs per request (sorted batches). Each <article> is mapped to
   its PMCID; body = the text of its <body>; licence = <license> xlink:href, else license-type, else its text
   (80 chars), else none (Brief correction C1).
2. Europe PMC for each PMCID PMC did not return with a body: GET /rest/PMC<n>/fullTextXML, two attempts with
   net's back-off between them on a 5xx ("fails twice"; a P2 failure is asked again, retry_failed). A DayStop
   (2,000 per UTC day) or the run's end leaves the PMCIDs not reached NOT_ATTEMPTED.
Outcome per PMCID: PMC_BODY, EPMC_BODY, FAILED_TWICE (PMC gave no body and Europe PMC failed or gave none: the
candidates become V4), NOT_ATTEMPTED (the candidates keep their verification).
Record: runs/P2B/retrieval/fulltext-retry.json (ids and counts only): the PMC batches as sent, the Europe PMC
PMCIDs asked, the outcome per PMCID. replay() rebuilds the texts from exactly these cached requests (offline).
pid work/passb-p2b.pid (refuses to start while another fetch driver is alive).
"""
import json
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2b  # noqa: E402
import passb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK = os.path.join(MM, "work")
CANDS = os.path.join(WORK, "store-v2", "p7-candidates.json")
RECORD = os.path.join(MM, "runs", "P2B", "retrieval", "fulltext-retry.json")
PID = os.path.join(WORK, "passb-p2b.pid")
PMC_BATCH = 100
XLINK = "{http://www.w3.org/1999/xlink}href"


def norm_pmcid(x):
    s = str(x or "").strip().upper()
    s = s[3:] if s.startswith("PMC") else s
    return "PMC" + s if s.isdigit() else None


def pmc_body(pmcids):
    return urllib.parse.urlencode({"db": "pmc", "id": ",".join(p[3:] for p in pmcids), "retmode": "xml", "tool": passb.TOOL})


def _licence(el_root):
    for el in el_root.iter():
        if isinstance(el.tag, str) and el.tag.endswith("license"):
            lic = el.get(XLINK) or el.get("license-type")
            if not lic:
                lic = re.sub(r"\s+", " ", " ".join(el.itertext())).strip()[:80] or None
            return lic
    return None


def parse_pmc(xml_text):
    """PMCID -> {body, licence} for every <article> in an efetch db=pmc response (body None when absent)."""
    out = {}
    try:
        root = ET.fromstring(xml_text.encode("utf-8"))
    except ET.ParseError:
        return out
    arts = [root] if root.tag == "article" else list(root.iter("article"))
    for a in arts:
        pid = None
        for aid in a.iter("article-id"):
            if aid.get("pub-id-type") in ("pmc", "pmcid"):
                pid = norm_pmcid(aid.text)
                if pid:
                    break
        if not pid:
            continue
        body = a.find(".//body")
        text = " ".join(body.itertext()) if body is not None else None
        out[pid] = {"body": text if text and text.strip() else None, "licence": _licence(a)}
    return out


def epmc_url(pmcid):
    return passb.EPMC + pmcid + "/fullTextXML"


def parse_epmc(rec):
    """{status, body, licence} from a Europe PMC fullTextXML record (as passb.europepmc parses it)."""
    if rec["status"] != 200:
        return {"status": rec["status"], "body": None, "licence": None}
    try:
        root = ET.fromstring(rec["body"].encode("utf-8"))
    except ET.ParseError:
        return {"status": "PARSE_ERROR", "body": None, "licence": None}
    body = root.find(".//body")
    text = " ".join(body.itertext()) if body is not None else None
    return {"status": 200, "body": text if text and text.strip() else None, "licence": _licence(root)}


def _stream(batches, epmc_list, get_post, get_get, on_text):
    """Walk PMC batches then Europe PMC asks, one response at a time; on_text(pmcid, body, licence, source) for
    every body; returns ({pmcid: True} for PMC bodies, {pmcid: True/False} Europe PMC body, firewall-term count).
    No body is kept past its callback."""
    pmc_has, epmc_has, fw = {}, {}, 0
    for chunk in batches:
        r = get_post(chunk)
        if r is not None and r["status"] == 200:
            for k, v in parse_pmc(r["body"]).items():
                if k in chunk and v["body"]:
                    pmc_has[k] = True
                    fw += 1 if passb.FW.hits(v["body"]) else 0
                    on_text(k, v["body"], v["licence"], "PMC")
    for p in epmc_list:
        t = parse_epmc(get_get(p))
        epmc_has[p] = bool(t["body"])
        if t["body"]:
            fw += 1 if passb.FW.hits(t["body"]) else 0
            on_text(p, t["body"], t["licence"], "EPMC")
    return pmc_has, epmc_has, fw


def outcome_of(p, pmc_has, epmc_asked, epmc_has):
    if pmc_has.get(p):
        return "PMC_BODY"
    if p in epmc_asked:
        return "EPMC_BODY" if epmc_has.get(p) else "FAILED_TWICE"
    return "NOT_ATTEMPTED"


def retry(pmcids, log=print, on_text=lambda *a: None):
    """Online: the PMC pass, then the Europe PMC fallback. Returns the record dict (also written)."""
    pmcids = sorted({p for p in (norm_pmcid(x) for x in pmcids) if p}, key=lambda p: int(p[3:]))
    batches, pmc_has, fw = [], {}, 0
    for i in range(0, len(pmcids), PMC_BATCH):
        chunk = pmcids[i:i + PMC_BATCH]
        try:
            rec = net.post(passb.EFETCH, pmc_body(chunk))
        except net.CapReached as e:
            log(f"PMC stopped at batch {i // PMC_BATCH}: {e}")
            break
        batches.append(chunk)
        h, _, f = _stream([chunk], [], lambda c, rec=rec: rec, None, on_text)
        pmc_has.update(h)
        fw += f
        log(f"PMC batch {len(batches)}: {len(chunk)} asked, {len(h)} with body")
    asked_pmc = {p for b in batches for p in b}
    epmc_asked, epmc_has = [], {}
    for p in pmcids:
        if p not in asked_pmc or pmc_has.get(p):
            continue
        try:
            # P7 / review-p2 P2-D6: back-off on 5xx, and an article that fails twice is V4: two attempts
            rec = net.get(epmc_url(p), retry_failed=True, tries=2)
        except net.CapReached as e:  # DayStop included
            log(f"Europe PMC stopped after {len(epmc_asked)}: {e}")
            break
        epmc_asked.append(p)
        _, e_has, f = _stream([], [p], None, lambda q, rec=rec: rec, on_text)
        epmc_has.update(e_has)
        fw += f
        if len(epmc_asked) % 100 == 0:
            log(f"Europe PMC {len(epmc_asked)} asked")
    out = record(pmcids, batches, epmc_asked, pmc_has, epmc_has, fw)
    write_record(out)
    return out


def record(pmcids, batches, epmc_asked, pmc_has, epmc_has, fw):
    ea = set(epmc_asked)
    outcomes = {p: outcome_of(p, pmc_has, ea, epmc_has) for p in pmcids}
    return {"schema": "mechmap/p2b/fulltext-retry/v1", "rule": "HANDOFF-2026-10-05b P7 (tools/passb_p2b.py)",
            "pmcids": pmcids, "pmc_batches": batches, "epmc_asked": epmc_asked, "outcomes": outcomes,
            "by_outcome": {o: sum(1 for v in outcomes.values() if v == o) for o in sorted(set(outcomes.values()))},
            "fulltexts_with_firewall_term": fw}


def write_record(out):
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    with open(RECORD, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")


def read_record():
    if not os.path.exists(RECORD):
        return None
    with open(RECORD, encoding="utf-8") as f:
        return json.load(f)


def replay(rec=None, on_text=lambda *a: None):
    """Offline: stream every body the record's requests return to on_text(pmcid, body, licence, source), one
    response at a time, and return (FAILED_TWICE set, firewall-term count). An outcome that differs from the
    record is an error. No record: (empty set, 0)."""
    rec = rec if rec is not None else read_record()
    if rec is None:
        return set(), 0
    pmc_has, epmc_has, fw = _stream(rec["pmc_batches"], rec["epmc_asked"],
                                    lambda c: net.post(passb.EFETCH, pmc_body(c)), lambda p: net.get(epmc_url(p)), on_text)
    ea = set(rec["epmc_asked"])
    failed = set()
    for p in rec["pmcids"]:
        o = outcome_of(p, pmc_has, ea, epmc_has)
        if o != rec["outcomes"][p]:
            raise net.ToolFailure(f"replay of {p}: {o} != recorded {rec['outcomes'][p]}")
        if o == "FAILED_TWICE":
            failed.add(p)
    return failed, fw


def _alive(pidfile):
    try:
        pid = int(open(pidfile).read().strip())
    except (OSError, ValueError):
        return False
    import subprocess
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
    except Exception:
        return True
    return str(pid) in out


def main():
    a = sys.argv[1:]
    net_p2b.install()
    if a[:1] == ["retry"]:
        for other in ("r2.pid", "passb.pid", "r2-p2b.pid", "passb-p2b.pid"):
            if _alive(os.path.join(WORK, other)):
                sys.exit(f"a fetch driver is running ({other}); not starting")
        with open(CANDS, encoding="utf-8") as f:
            cands = json.load(f)
        with open(PID, "w") as f:
            f.write(str(os.getpid()))
        try:
            out = retry(cands["pmcids"])
        finally:
            try:
                os.remove(PID)
            except OSError:
                pass
        print("pmcids", len(out["pmcids"]), "pmc batches", len(out["pmc_batches"]), "epmc asked", len(out["epmc_asked"]),
              "by outcome", out["by_outcome"], "firewall-term full texts", out["fulltexts_with_firewall_term"])
        print("requests", net_p2b.counts(), "today", net_p2b.day_counts())
        return
    if a[:1] == ["summary"]:
        net.set_offline(True)
        n = {"PMC": 0, "EPMC": 0}
        failed, fw = replay(on_text=lambda p, b, l, s: n.__setitem__(s, n[s] + 1))
        print("bodies", n, "failed twice", len(failed), "firewall-term full texts", fw)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
