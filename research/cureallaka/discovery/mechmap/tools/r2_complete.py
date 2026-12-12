"""INDRA completion for store v2 (HANDOFF-2026-10-05b P2; box I1).

    py -B discovery/mechmap/tools/r2_complete.py fetch      # detached in T3: the queries P2 left TRUNCATED
    py -B discovery/mechmap/tools/r2_complete.py summary    # offline: re-derive the record from the caches

Each query that runs/P2/retrieval/r2-queries.json records as TRUNCATED continues from the next offset of
its last P2 page, paged by next_offset as in P2 (C3; breadth-first rounds in record order, C7), through
net_p2b (new pages cached in work/cache/http-p2b/; the P2 cache is only read). It stops:
  END                at a page with fewer than max_stmts statements or no next_offset (C3);
  LOW_EVIDENCE_TAIL  after the first continuation page on which no statement has an evidence_counts value
                     of 2 or more (pages are sorted by evidence count, so no later statement could meet the
                     two-paper rule of r2-admission-v1.json);
  FAILED             a page that still fails after r2_indra.get_page's retry (a tool failure).
A reached UTC-day cap (DAY_CAP) or an HTTP 429 (429) pauses every unfinished query: the pause is recorded,
the driver sleeps until 00:00 UTC and resumes at the same page. A query still paused when the record is
written carries DAY_CAP or 429 as its stop reason.
pid work/r2-p2b.pid (refuses to start while work/r2.pid or work/passb.pid is alive), heartbeat
work/r2-p2b.heartbeat.json, log work/r2-p2b.log. Record: runs/P2B/retrieval/r2-completion.json (counts only).

walk_v2(q, ...) yields the pages store v2 reads for a query: every P2 page (r2_indra.walk for a query P2
completed; exactly the recorded P2 pages for a truncated one), then exactly the continuation pages the
completion record counts. A missing page is a cache miss (an error offline), never a silent truncation.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2b  # noqa: E402
import r2_indra  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK = os.path.join(MM, "work")
PID = os.path.join(WORK, "r2-p2b.pid")
HEART = os.path.join(WORK, "r2-p2b.heartbeat.json")
LOG = os.path.join(WORK, "r2-p2b.log")
P2_RECORD = os.path.join(MM, "runs", "P2", "retrieval", "r2-queries.json")
RECORD = os.path.join(MM, "runs", "P2B", "retrieval", "r2-completion.json")
MIN_EV = 2
RULE = ("P2b P2: continue each TRUNCATED query from its next offset; stop at END (C3), after the first page with "
        "no statement at evidence_counts >= 2 (LOW_EVIDENCE_TAIL), or FAILED; DAY_CAP / 429 pause until 00:00 UTC")


def read_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def p2_records():
    return {r["query"]: r for r in read_json(P2_RECORD)["queries"]}


def is_end(page):
    return len(page.get("statements") or {}) < r2_indra.MAX_STMTS or page.get("next_offset") is None


def low_tail(page):
    """True when no statement on the page has an evidence_counts value of MIN_EV or more."""
    ec = page.get("evidence_counts") or {}
    return not any((ec.get(h) or 0) >= MIN_EV for h in (page.get("statements") or {}))


def p2_pages(q, n):
    """The n pages P2 recorded for a truncated query: (offset, page) in order; each must be cached."""
    out, offset = [], 0
    for _ in range(n):
        page, raw = r2_indra.get_page(q, offset)
        if page is None:
            raise net.ToolFailure(f"P2 page of {q} at {offset} is not a 200 in the cache (HTTP {raw['status']})")
        out.append((offset, page))
        offset = page["next_offset"]
    return out


def new_qrec(q, p2rec):
    return {"query": q, "p2_pages": p2rec["pages"], "new_pages": 0, "new_statements": 0, "new_evidences": 0,
            "stop": None, "pauses": [], "first_offset": None, "p2_last_page_max_evidence_count": None}


def add(rec, page):
    st = page.get("statements") or {}
    rec["new_pages"] += 1
    rec["new_statements"] += len(st)
    rec["new_evidences"] += sum(len(s.get("evidence") or []) for s in st.values())


def heartbeat(state):
    tmp = HEART + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, sort_keys=True)
    os.replace(tmp, HEART)


def log(msg):
    os.makedirs(WORK, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg + "\n")


def write_record(recs, finished):
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    out = {"schema": "mechmap/p2b/r2-completion/v1", "rule": RULE, "finished": finished,
           "queries": recs,
           "by_stop": {s: sum(1 for r in recs if str(r["stop"]) == s) for s in sorted({str(r["stop"]) for r in recs})},
           "new_pages": sum(r["new_pages"] for r in recs), "new_statements": sum(r["new_statements"] for r in recs)}
    tmp = RECORD + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, RECORD)


def seconds_to_next_utc_day():
    t = time.time()
    return int(86400 - (t % 86400)) + 30


def fetch(sleep=time.sleep):
    """The completion driver (online). Returns the per-query records."""
    p2 = p2_records()
    qs = [r["query"] for r in read_json(P2_RECORD)["queries"] if r["status"] == "TRUNCATED"]
    state = {}
    for q in qs:
        pages = p2_pages(q, p2[q]["pages"])
        rec = new_qrec(q, p2[q])
        last = pages[-1][1]
        ec = last.get("evidence_counts") or {}
        rec["p2_last_page_max_evidence_count"] = max(ec.values()) if ec else None
        rec["first_offset"] = last["next_offset"]
        state[q] = {"rec": rec, "offset": last["next_offset"], "done": is_end(last)}
        if is_end(last):  # P2 already reached the end (not expected for a TRUNCATED query)
            rec["stop"] = "END"
    rnd = 0
    while any(not v["done"] for v in state.values()):
        rnd += 1
        paused = None
        for q in qs:
            v = state[q]
            if v["done"]:
                continue
            try:
                page, raw = r2_indra.get_page(q, v["offset"])
            except net_p2b.DayStop as e:
                paused = "429" if "429" in str(e) else "DAY_CAP"
                break
            if page is None:
                v["rec"]["stop"], v["rec"]["http_status"], v["done"] = "FAILED", raw["status"], True
                continue
            add(v["rec"], page)
            if is_end(page):
                v["rec"]["stop"], v["done"] = "END", True
            elif low_tail(page):
                v["rec"]["stop"], v["done"] = "LOW_EVIDENCE_TAIL", True
            else:
                v["offset"] = page["next_offset"]
        recs = [state[q]["rec"] for q in qs]
        c = net_p2b.counts().get("db.indra.bio", 0)
        done = sum(1 for v in state.values() if v["done"])
        log(f"round {rnd}: finished {done}/{len(qs)}, new pages {sum(r['new_pages'] for r in recs)}, "
            f"requests db.indra.bio {c} (today {net_p2b.day_counts().get('db.indra.bio', 0)})" + (f"; PAUSED {paused}" if paused else ""))
        heartbeat({"round": rnd, "finished": done, "queries": len(qs), "requests_db.indra.bio": c,
                   "paused": paused, "time": time.time()})
        if paused:
            for v in state.values():
                if not v["done"]:
                    v["rec"]["pauses"].append({"reason": paused, "day": net_p2b.utc_day()})
                    v["rec"]["stop"] = paused
            write_record(recs, False)
            wait = seconds_to_next_utc_day()
            log(f"paused ({paused}) until 00:00 UTC: sleeping {wait} s")
            sleep(wait)
            for v in state.values():
                if not v["done"]:
                    v["rec"]["stop"] = None
        else:
            write_record(recs, False)
    recs = [state[q]["rec"] for q in qs]
    write_record(recs, True)
    return recs


def walk_v2(q, p2rec, crec, part="all"):
    """(offset, page) for every page store v2 reads for query q (see the module docstring). part "p2" yields
    only the pages P2 read, "cont" only the continuation pages, "all" both in that order."""
    if p2rec["status"] != "TRUNCATED":
        if part == "cont":
            return
        g = r2_indra.walk(q)
        while True:
            try:
                yield next(g)
            except StopIteration:
                return
    pages = p2_pages(q, p2rec["pages"])
    if part != "cont":
        for off, page in pages:
            yield off, page
    if part == "p2":
        return
    offset = pages[-1][1]["next_offset"]
    for _ in range((crec or {}).get("new_pages", 0)):
        page, raw = r2_indra.get_page(q, offset)
        if page is None:
            raise net.ToolFailure(f"continuation page of {q} at {offset}: HTTP {raw['status']}")
        yield offset, page
        offset = page.get("next_offset")


def completion_records():
    """query -> completion record ({} when no completion record exists yet)."""
    if not os.path.exists(RECORD):
        return {}
    return {r["query"]: r for r in read_json(RECORD)["queries"]}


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
    if a[:1] == ["fetch"]:
        for other in (os.path.join(WORK, "r2.pid"), os.path.join(WORK, "passb.pid"), PID):
            if _alive(other):
                sys.exit(f"a fetch driver is running ({os.path.basename(other)}); not starting")
        os.makedirs(WORK, exist_ok=True)
        with open(PID, "w") as f:
            f.write(str(os.getpid()))
        try:
            recs = fetch()
        finally:
            try:
                os.remove(PID)
            except OSError:
                pass
        print("queries", len(recs), "by stop", {s: sum(1 for r in recs if str(r["stop"]) == s) for s in sorted({str(r["stop"]) for r in recs})},
              "new pages", sum(r["new_pages"] for r in recs))
        print("requests", net_p2b.counts())
        return
    if a[:1] == ["summary"]:
        net.set_offline(True)
        p2 = p2_records()
        cr = completion_records()
        for q, r in sorted(cr.items()):
            n = sum(1 for _ in walk_v2(q, p2[q], r))
            print(q, "pages", n, "stop", r["stop"])
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
