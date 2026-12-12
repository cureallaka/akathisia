"""The P5Q judging items (HANDOFF-2026-10-08h P1, P4, T4; registry/engine-x-v8.json, which keeps engine-x-v7.json and
through it engine-x-v3.json `on_demand_rendering`). No model call. A copy of items_p5r.py (unchanged) with P5Q's queue,
ids, files and network profile; the pure R2 rendering (r2_render, not_judged_reason) is imported from items_p5z.py, so
P5Z's rendering is the one used, as in P5V, P5U, P5S and P5R.

Items: every statement of runs/P5Q/queue.json (P5R's queued, unjudged statements that lie on a candidate path the
context rule keeps, in P5R's order, then the other GATED R1-SIGNOR and R2 statements on such paths by engine v4's
reachability order: engine v8's queue), in the queue's order, so a cap stop leaves the later items unjudged. Task
statement-check-v5 (prompt v5; gate-v2.json), as P5Z, P5V, P5U, P5S and P5R.
- R2: TEXT is always the reader's evidence sentence stored with the statement (evidence.quote in
  work/store-v3/statements.jsonl), never the title and abstract and never other full-text sentences; names as P5Z. A
  statement with no stored sentence is not judged (NO_EVIDENCE_SENTENCE).
- R1-SIGNOR: va-v4's rendering unchanged (items_v4.text_slot), as P5Z rendered it.
- A statement with a site is not judged (SITE_STATEMENT); SIGNOR-derived ACTIVE_FORM claims are retired.
- TITLE: the PubMed title (store v3's title cache, else the abstract cache, else PubMed for an R1-SIGNOR kind-3 item).
Files: names from work/p5q/ copies of the name tables (seeded once from work/p5r/, else p5s, p5u, p5v, p5z, p5y, p3b,
p3a, p2d); full text from work/p5q/ and then work/p5r/, work/p5s/, work/p5u/, work/p5v/, work/p5z/, work/p5y/ and
work/p2d/, written only to work/p5q/.
Outputs: work/items/p5q-judging.jsonl (the panel's items, with text; gitignored), runs/P5Q/judging/items.jsonl (per
queued statement, in queue order: ids, route, relation, verification, walk hops, candidate paths, text-slot kind,
sentence count, kind-3 reason, not-judged reason, names found, dropped and shown; no text) and
runs/P5Q/judging/items-frame.json.
Requests: profile P5Q (net_p5q.py): eutils.ncbi.nlm.nih.gov (at most 100) and rest.uniprot.org (at most 300 in all,
shared with engine v8's gene names) only.

    py -B discovery/mechmap/tools/panel/items_p5q.py --fetch   # online: fill the caches, write nothing
    py -B discovery/mechmap/tools/panel/items_p5q.py           # offline build (a cache miss is an error)
    py -B discovery/mechmap/tools/panel/items_p5q.py --check   # exit 1 when a written file is stale
"""
import collections
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, ".."))
for _p in (TOOLS, HERE):
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
import net_p5q  # noqa: E402  (first: it imports net and every earlier profile)
import ft_sentences as ft  # noqa: E402
import items as it  # noqa: E402
import items_v3 as iv3  # noqa: E402
import items_v4 as iv4  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402
import store_v3  # noqa: E402
from mmlib import Firewall  # noqa: E402
from items_p5z import not_judged_reason, r2_ends, r2_quote, r2_render  # noqa: E402,F401  (P5Z's rendering)

MM = os.path.normpath(os.path.join(TOOLS, ".."))
RUNS = os.path.join(MM, "runs", "P5Q")
QUEUE = os.path.join(RUNS, "queue.json")
OUT_DIR = os.path.join(RUNS, "judging")
ROWS_OUT = os.path.join(OUT_DIR, "items.jsonl")
FRAME_OUT = os.path.join(OUT_DIR, "items-frame.json")
ITEMS_OUT = os.path.join(it.ITEMS, "p5q-judging.jsonl")
WORK_P5Q = os.path.join(MM, "work", "p5q")
WORK_P5R = os.path.join(MM, "work", "p5r")
WORK_P5S = os.path.join(MM, "work", "p5s")
WORK_P5U = os.path.join(MM, "work", "p5u")
WORK_P5V = os.path.join(MM, "work", "p5v")
WORK_P5Z = os.path.join(MM, "work", "p5z")
WORK_P5Y = os.path.join(MM, "work", "p5y")
GUARD_FILE = os.path.join(WORK_P5Q, "guard-names.json")
UNIPROT_FILE = os.path.join(WORK_P5Q, "uniprot-names.json")
PMCID_FILE = os.path.join(WORK_P5Q, "pmcids.json")
FULLTEXT_DIR = os.path.join(WORK_P5Q, "fulltext")
READ_FULLTEXT = (FULLTEXT_DIR, os.path.join(WORK_P5R, "fulltext"), os.path.join(WORK_P5S, "fulltext"), os.path.join(WORK_P5U, "fulltext"), os.path.join(WORK_P5V, "fulltext"), os.path.join(WORK_P5Z, "fulltext"), os.path.join(WORK_P5Y, "fulltext"), iv4.FULLTEXT_DIR)
READ_PMCID = (iv4.PMCID_FILE, os.path.join(WORK_P5Y, "pmcids.json"), os.path.join(WORK_P5Z, "pmcids.json"),
              os.path.join(WORK_P5V, "pmcids.json"), os.path.join(WORK_P5U, "pmcids.json"), os.path.join(WORK_P5S, "pmcids.json"),
              os.path.join(WORK_P5R, "pmcids.json"), PMCID_FILE)  # later files win
SEED_DIRS = [os.path.join(MM, "work", d) for d in ("p5r", "p5s", "p5u", "p5v", "p5z", "p5y", "p3b", "p3a", "p2d")]
TASK = "statement-check-v5"
LABEL = "EXPLORATORY"
KIND = iv4.KIND  # 1 SENTENCE, 2 FULL_TEXT, 3 ABSTRACT


def item_id(stmt_id):
    return "P5Q-" + hashlib.sha256(("p5q:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def names_table(ents):
    """nm.Names over work/p5q/ copies of the latest earlier tables (copied once; earlier files are never written)."""
    for mine in (GUARD_FILE, UNIPROT_FILE):
        if not os.path.exists(mine):
            for d in SEED_DIRS:
                theirs = os.path.join(d, os.path.basename(mine))
                if os.path.exists(theirs):
                    os.makedirs(WORK_P5Q, exist_ok=True)
                    shutil.copyfile(theirs, mine)
                    break
    return nm.Names(ents, guard_file=GUARD_FILE, uniprot_file=UNIPROT_FILE)


class FullTextP5Q(iv4.FullText):
    """items_v4.FullText with P5Q files: PMCIDs and paragraphs read from work/p5q/, work/p5r/, work/p5s/, work/p5u/, work/p5v/, work/p5z/, work/p5y/ and work/p2d/,
    written only to work/p5q/ (R1-SIGNOR kind 2 only)."""

    def __init__(self):
        self.pmcid = {}
        for p in READ_PMCID:
            self.pmcid.update(iv4._read_json(p, {}))
        self.paras = {}
        self.stats = collections.Counter()

    @staticmethod
    def _path(pmc):
        for d in READ_FULLTEXT:
            p = os.path.join(d, pmc + ".json")
            if os.path.exists(p):
                return p
        return None

    def prefetch(self, pmids):
        todo = sorted({str(p) for p in pmids} - set(self.pmcid), key=int)
        if todo:
            got = ft.pmc_ids(todo, self.stats)
            mine = iv4._read_json(PMCID_FILE, {})
            for p in todo:
                if p in got:
                    self.pmcid[p] = mine[p] = got[p]
            iv4._write_json(PMCID_FILE, mine)
        need = sorted({self.pmcid.get(str(p)) for p in pmids if self.pmcid.get(str(p))} - set(self.paras))
        miss = [x for x in need if not self._path(x)]
        if miss:
            got = ft.pmc_paragraphs(miss, self.stats)
            for x in miss:
                if x in got:
                    iv4._write_json(os.path.join(FULLTEXT_DIR, x + ".json"), {"paragraphs": got[x]})
        for x in need:
            p = self._path(x)
            self.paras[x] = iv4._read_json(p, {}).get("paragraphs") if p else "UNFETCHED"


# ---------------------------------------------------------------- build
def queue_rows(path=QUEUE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["queue"]


def build(queue=None):
    queue = queue if queue is not None else queue_rows()
    want = [q["stmt_id"] for q in queue]
    recs_all = iv4.records_by_id(want)
    missing = [s for s in want if s not in recs_all]
    if missing:
        raise SystemExit(f"{len(missing)} queued statements are not in work/store-v3 (first {missing[0]})")
    skip = {s: not_judged_reason(recs_all[s]) for s in want}
    judge = [s for s in want if not skip[s]]
    signor_recs, idx, ents, titles, abstracts = iv4.load_store()
    rows, _ = store_v3.full_rows()
    by_id = {x["SIGNOR_ID"]: x for x in rows}
    ends = iv4.Ends(signor_recs, idx, ents, by_id)
    nmx = names_table(ents)
    ftx = FullTextP5Q()
    namer = iv4.Namer(nmx, ents)
    is_r2 = {s: recs_all[s]["extraction"]["route"] == "R2" for s in want}
    try:
        ens, rowof = {}, {}
        for s in judge:
            r = recs_all[s]
            if is_r2[s]:
                ens[s], rowof[s] = r2_ends(r), {}
            else:
                ens[s], rowof[s] = ends.of(r), ends.row_of(r)
        accs = set()
        for en in ens.values():
            for x in (en["a"], en["b"]):
                if x and nm.base_acc(x):
                    accs.add(nm.base_acc(x))
                for m in (ents.get(x or "") or {}).get("members") or []:
                    if nm.base_acc(m):
                        accs.add(nm.base_acc(m))
        nmx.prefetch_uniprot(accs)
        gnames = set()
        for s in judge:
            r = recs_all[s]
            texts = [r2_quote(r)] if is_r2[s] else (rowof[s].get("SENTENCE") or "").split(" | ")
            gnames |= namer.candidates(ens[s], texts)
        nmx.prefetch_guard(gnames)
        signor = [s for s in judge if not is_r2[s]]
        need_ft = sorted({recs_all[s]["evidence"].get("pmid") for s in signor
                          if not iv4.kind1_parts(rowof[s].get("SENTENCE"), ens[s], namer)}, key=lambda p: int(p))
        ftx.prefetch(need_ft)
        gnames = set()
        for s in signor:
            pm = recs_all[s]["evidence"].get("pmid")
            _p, paras, _w = ftx.of(pm)
            if paras and pm in need_ft:
                gnames |= namer.candidates(ens[s], [x for para in paras for x in ft.split_sentences(para)])
        nmx.prefetch_guard(gnames)
        fw = Firewall()
        kind3_pm = []
        for s in signor:
            pm = recs_all[s]["evidence"].get("pmid")
            if pm in need_ft and pm not in abstracts:
                _p, paras, _w = ftx.of(pm)
                if not (paras and ft.select(paras, lambda x, en=ens[s]: namer.both(en, x), lambda x: bool(fw.hits(x)))[0]):
                    kind3_pm.append(pm)
        pubmed_stats = {}
        recs_pm = passb.pubmed_records(sorted(set(kind3_pm), key=int), pubmed_stats) if kind3_pm else {}
        cand = {q["stmt_id"]: q["candidate_paths"] for q in queue}
        walk = {q["stmt_id"]: q["walk_hops"] for q in queue}
        out_rows, item_rows, kinds = [], [], collections.Counter()
        for order, s in enumerate(want):
            r = recs_all[s]
            pm = str(r["evidence"].get("pmid"))
            route = "R2" if is_r2[s] else "R1-SIGNOR"
            base = {"label": LABEL, "item_id": item_id(s), "stmt_id": s, "pmid": pm, "route": route, "relation": r["relation"],
                    "verification": r["evidence"].get("verification"), "walk_hops": walk[s], "candidate_paths": cand[s], "order": order}
            if skip[s]:
                kinds["NOT_JUDGED"] += 1
                out_rows.append({**base, "not_judged": skip[s], "text_slot": None, "text_slot_kind": None, "sentence_count": 0,
                                 "kind3_reason": None, "firewall_sentences_dropped": 0, "entities": [], "text_empty": True,
                                 "title_empty": None})
                continue
            ab = abstracts.get(pm) or recs_pm.get(pm) or {}
            title = titles.get(pm) or ab.get("title") or ""
            if is_r2[s]:
                text, stmt, erecs, _why = r2_render(r, namer, ents)
                kind, nsent, why, nfw = 1, 1, None, 0
            else:
                text, kind, nsent, why, nfw = iv4.text_slot(rowof[s], ens[s], namer, ftx, fw, r["evidence"].get("pmid"),
                                                            ab.get("title") or title, ab.get("abstract", ""))
                shown, erecs = iv4.render_names(ens[s], text, namer)
                stmt = iv4.statement_v4(r, ens[s], {}, ents, {}, shown)
            kinds[KIND[kind]] += 1
            out_rows.append({**base, "not_judged": None, "text_slot": KIND[kind], "text_slot_kind": kind, "sentence_count": nsent,
                             "kind3_reason": why, "firewall_sentences_dropped": nfw, "entities": erecs,
                             "text_empty": not text.strip(), "title_empty": not title.strip()})
            item_rows.append({"item_id": base["item_id"], "stmt_id": s, "pmid": pm, "route": route, "order": order, "task": TASK,
                              "slots": {"TITLE": title, "TEXT": text, "STATEMENT": stmt}})
        doc = {"label": LABEL, "schema": "mechmap/p5q/items-frame/v1",
               "registry": "engine-x-v8.json (engine-x-v3.json on_demand_rendering, kept by v4 to v8); va-v4.json rendering (R1-SIGNOR); gate-v2.json",
               "task": TASK, "queued": len(want), "items": len(item_rows),
               "by_route": dict(sorted(collections.Counter(x["route"] for x in out_rows if not x["not_judged"]).items())),
               "not_judged": dict(sorted(collections.Counter(x["not_judged"] for x in out_rows if x["not_judged"]).items())),
               "text_slot": dict(sorted(kinds.items())),
               "kind3_reasons": dict(sorted(collections.Counter(x["kind3_reason"] for x in out_rows if x["kind3_reason"]).items())),
               "text_empty": sum(1 for x in out_rows if x["text_empty"] and not x["not_judged"]),
               "title_empty": sum(1 for x in out_rows if x["title_empty"]),
               "r2_names_shown": dict(sorted(collections.Counter(
                   sum(1 for e in x["entities"] if e["shown"]) for x in out_rows if x["route"] == "R2" and not x["not_judged"]).items())),
               "fulltext_requests_failed": dict(sorted(ftx.stats.items())), "pubmed": dict(sorted(pubmed_stats.items())),
               "name_lookups_failed": len(nmx.failed)}
        doc["r2_names_shown"] = {str(k): v for k, v in doc["r2_names_shown"].items()}
    finally:
        nmx.save()
    return [(ROWS_OUT, it.file_text(out_rows)), (FRAME_OUT, iv3.doc_text(doc)), (ITEMS_OUT, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p5q.install()
    net.set_offline("--fetch" not in args)
    pairs, doc = build()
    if "--check" in args:
        ok = iv3.check_files(pairs)
        print("items p5q --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps({k: doc[k] for k in ("items", "not_judged", "text_slot", "kind3_reasons",
                                                                  "name_lookups_failed")}, sort_keys=True))
        print("requests (profile P5Q)", json.dumps(net_p5q.counts(), sort_keys=True))
        return
    iv3.write_files(pairs)
    print(json.dumps({k: v for k, v in doc.items() if k not in ("label", "schema", "registry")}, sort_keys=True))


if __name__ == "__main__":
    main()
