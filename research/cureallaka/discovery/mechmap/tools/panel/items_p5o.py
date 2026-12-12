"""The P5O V-A items (HANDOFF-2026-10-11b P3, T1 s2, T3 s2; validation-v1.json va: "the statement-check prompt of
gate-v2.json and engine-x-v3's rendering"). No model call. A copy of items_p5q.py (its rendering unchanged: the pure
R2 rendering imported from items_p5z.py, R1-SIGNOR as va-v4 renders it) for the V-A sample's R1-SIGNOR and R2
statements, plus the R3 statements rendered as P3e rendered them (tools/r3e_gate.py Render3 over store/r3e,
imported unchanged; texts from the caches only).

Items: runs/P5O/va-sample.json panel_sample, routes in the order R1-SIGNOR, R2, R3 and each route in the sample's
(sorted stmt_id) order, so a cap stop leaves the later items. Task statement-check-v5 (prompt v5; gate-v2.json).
- R2: TEXT is the reader's evidence sentence stored with the statement; none: NOT_JUDGED (NO_EVIDENCE_SENTENCE).
- R1-SIGNOR: va-v4's rendering (items_v4.text_slot). A statement with a site is not judged (SITE_STATEMENT).
- R3: TITLE and TEXT the title and abstract, STATEMENT with each entity's standard name and its text form (P3e).
Files: names from work/p5o/ copies of the name tables (seeded once from work/p5q/, else earlier runs); full text from
work/p5o/ and the earlier runs' folders, written only to work/p5o/.
Outputs: work/items/p5o-va.jsonl (the panel's items, with text; gitignored), runs/P5O/va-panel/items.jsonl (per
sampled statement: ids, route, relation, verification, text-slot kind, not-judged reason; no text) and
runs/P5O/va-panel/items-frame.json.
Requests: profile P5O (net_p5o.py): eutils.ncbi.nlm.nih.gov (at most 200) only for these items; R3 texts offline.

    py -B discovery/mechmap/tools/panel/items_p5o.py --fetch   # online: fill the caches, write nothing
    py -B discovery/mechmap/tools/panel/items_p5o.py           # offline build (a cache miss is an error)
    py -B discovery/mechmap/tools/panel/items_p5o.py --check   # exit 1 when a written file is stale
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
import net_p5o  # noqa: E402  (first: it imports net and every earlier profile)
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
RUNS = os.path.join(MM, "runs", "P5O")
SAMPLE = os.path.join(RUNS, "va-sample.json")
OUT_DIR = os.path.join(RUNS, "va-panel")
ROWS_OUT = os.path.join(OUT_DIR, "items.jsonl")
FRAME_OUT = os.path.join(OUT_DIR, "items-frame.json")
ITEMS_OUT = os.path.join(it.ITEMS, "p5o-va.jsonl")
WORK_P5O = os.path.join(MM, "work", "p5o")
WORK_P5Q = os.path.join(MM, "work", "p5q")
WORK_P5R = os.path.join(MM, "work", "p5r")
WORK_P5S = os.path.join(MM, "work", "p5s")
WORK_P5U = os.path.join(MM, "work", "p5u")
WORK_P5V = os.path.join(MM, "work", "p5v")
WORK_P5Z = os.path.join(MM, "work", "p5z")
WORK_P5Y = os.path.join(MM, "work", "p5y")
GUARD_FILE = os.path.join(WORK_P5O, "guard-names.json")
UNIPROT_FILE = os.path.join(WORK_P5O, "uniprot-names.json")
PMCID_FILE = os.path.join(WORK_P5O, "pmcids.json")
FULLTEXT_DIR = os.path.join(WORK_P5O, "fulltext")
READ_FULLTEXT = (FULLTEXT_DIR, os.path.join(WORK_P5Q, "fulltext"), os.path.join(WORK_P5R, "fulltext"), os.path.join(WORK_P5S, "fulltext"), os.path.join(WORK_P5U, "fulltext"), os.path.join(WORK_P5V, "fulltext"), os.path.join(WORK_P5Z, "fulltext"), os.path.join(WORK_P5Y, "fulltext"), iv4.FULLTEXT_DIR)
READ_PMCID = (iv4.PMCID_FILE, os.path.join(WORK_P5Q, "pmcids.json"), os.path.join(WORK_P5Y, "pmcids.json"), os.path.join(WORK_P5Z, "pmcids.json"),
              os.path.join(WORK_P5V, "pmcids.json"), os.path.join(WORK_P5U, "pmcids.json"), os.path.join(WORK_P5S, "pmcids.json"),
              os.path.join(WORK_P5R, "pmcids.json"), PMCID_FILE)  # later files win
SEED_DIRS = [os.path.join(MM, "work", d) for d in ("p5q", "p5r", "p5s", "p5u", "p5v", "p5z", "p5y", "p3b", "p3a", "p2d")]
TASK = "statement-check-v5"
LABEL = "REGISTERED"
KIND = iv4.KIND  # 1 SENTENCE, 2 FULL_TEXT, 3 ABSTRACT


def item_id(stmt_id):
    return "P5O-" + hashlib.sha256(("p5o:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def names_table(ents):
    """nm.Names over work/p5o/ copies of the latest earlier tables (copied once; earlier files are never written)."""
    for mine in (GUARD_FILE, UNIPROT_FILE):
        if not os.path.exists(mine):
            for d in SEED_DIRS:
                theirs = os.path.join(d, os.path.basename(mine))
                if os.path.exists(theirs):
                    os.makedirs(WORK_P5O, exist_ok=True)
                    shutil.copyfile(theirs, mine)
                    break
    return nm.Names(ents, guard_file=GUARD_FILE, uniprot_file=UNIPROT_FILE)


class FullTextP5O(iv4.FullText):
    """items_v4.FullText with P5O files: PMCIDs and paragraphs read from work/p5o/ and the earlier runs' folders,
    written only to work/p5o/ (R1-SIGNOR kind 2 only)."""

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
def queue_rows(path=SAMPLE, routes=("R1-SIGNOR", "R2")):
    """The sample's R1-SIGNOR and R2 statements as queue rows (no candidate path or walk is recorded for V-A)."""
    with open(path, encoding="utf-8") as f:
        ps = json.load(f)["panel_sample"]
    return [{"stmt_id": s, "candidate_paths": None, "walk_hops": None} for r in routes for s in ps.get(r, [])]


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
    ftx = FullTextP5O()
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
        doc = {"label": LABEL, "schema": "mechmap/p5o/items-frame/v1",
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


def r3_items(order0):
    """(panel items, tracked rows) for the sample's R3 statements: tools/r3e_gate.py's context and Render3, offline (its
    own profile, reads only); item ids P5O-...; the order continues after the R1-SIGNOR and R2 items."""
    import r3e_gate as r3g
    with open(SAMPLE, encoding="utf-8") as f:
        want = json.load(f)["panel_sample"].get("R3", [])
    rows, recs, ents, nmx, mentions, _held, _rr = r3g.load_context(False)
    by = {r["stmt_id"]: r for r in rows}
    missing = [s for s in want if s not in by]
    if missing:
        raise SystemExit(f"{len(missing)} sampled R3 statements are not in work/r3e (first {missing[0]})")
    try:
        items, tracked = r3g.render_rows([("NEW", by[s]) for s in want], recs, r3g.Render3(ents, nmx), mentions)
    finally:
        nmx.save()
    out_items, out_rows = [], []
    for i, (itm, tr) in enumerate(zip(items, tracked)):
        r = by[tr["stmt_id"]]
        iid = item_id(tr["stmt_id"])
        empty = not (itm["slots"]["TEXT"] or "").strip()
        out_rows.append({"label": LABEL, "item_id": iid, "stmt_id": tr["stmt_id"], "pmid": str(tr["pmid"]), "route": "R3",
                         "relation": r["relation"], "verification": r["evidence"].get("verification"),
                         "order": order0 + i, "group": tr["group"], "activity_rendering": tr["activity_rendering"],
                         "not_judged": "NO_TEXT" if empty else None, "text_slot": "TITLE_AND_ABSTRACT",
                         "text_empty": empty, "title_empty": not (itm["slots"]["TITLE"] or "").strip()})
        if not empty:
            out_items.append({"item_id": iid, "stmt_id": tr["stmt_id"], "pmid": str(tr["pmid"]), "route": "R3",
                              "order": order0 + i, "task": TASK, "slots": itm["slots"]})
    return out_items, out_rows


def build_all():
    """R1-SIGNOR and R2 through build() (items_p5q's), then R3; one items file, one tracked file, one frame."""
    pairs, doc = build()
    rows = [json.loads(x) for x in dict(pairs)[ROWS_OUT].splitlines() if x.strip()]
    items = [json.loads(x) for x in dict(pairs)[ITEMS_OUT].splitlines() if x.strip()]
    r3i, r3r = r3_items(len(rows))
    net_p5o.install()  # r3e_gate installed its own (offline) profile
    rows += r3r
    items += r3i
    doc = dict(doc)
    doc.update({"registry": "validation-v1.json va (statement-check prompt of gate-v2.json, engine-x-v3's rendering); "
                            "R1-SIGNOR and R2 as items_p5q.py, R3 as tools/r3e_gate.py Render3",
                "queued": len(rows), "items": len(items),
                "by_route": dict(sorted(collections.Counter(x["route"] for x in rows if not x["not_judged"]).items())),
                "not_judged": dict(sorted(collections.Counter(x["not_judged"] for x in rows if x["not_judged"]).items())),
                "r3_text_empty": sum(1 for x in r3r if x["text_empty"])})
    return [(ROWS_OUT, it.file_text(rows)), (FRAME_OUT, iv3.doc_text(doc)), (ITEMS_OUT, it.file_text(items))], doc


def main():
    args = sys.argv[1:]
    net_p5o.install()
    net.set_offline("--fetch" not in args)
    pairs, doc = build_all()
    if "--check" in args:
        ok = iv3.check_files(pairs)
        print("items p5o --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps({k: doc[k] for k in ("items", "not_judged", "text_slot", "kind3_reasons",
                                                                  "name_lookups_failed")}, sort_keys=True))
        print("requests (profile P5O)", json.dumps(net_p5o.counts(), sort_keys=True))
        return
    iv3.write_files(pairs)
    print(json.dumps({k: v for k, v in doc.items() if k not in ("label", "schema", "registry")}, sort_keys=True))


if __name__ == "__main__":
    main()
