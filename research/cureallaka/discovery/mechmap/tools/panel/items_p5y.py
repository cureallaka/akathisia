"""The P5Y judging items (HANDOFF-2026-10-07 P1, P7, T4; brief correction C4: written before registration P5Y). No
model call.

Items: every statement of runs/P5Y/queue.json (the GATED R1-SIGNOR and R2 statements on pass-1 candidate paths), in the
queue's order (the candidate paths each lies on, then stmt_id), so a cap stop leaves the later items unjudged. Task
statement-check-v5 (prompt v5; gate-v2.json). Rendering: the P2d rules (registry/va-v4.json `rendering`) through
tools/items_v4.py's functions, imported unchanged, with SIGNOR-derived claims retired (va-v5 `retired`: engine v2 never
traverses one, so none is queued; one would be refused here, as would a site statement, since no queued statement has a
site and the site equivalents need searches this brief does not budget):
- names: items_v4.Namer and render_names over P5Y copies of the name tables (work/p5y/guard-names.json and
  uniprot-names.json, seeded once from work/p3b/, else work/p3a/, else work/p2d/; earlier files are never written);
- TEXT (va-v4 text_slot): kind 1, the source's sentence parts that name both entities: an R1-SIGNOR statement's curator
  SENTENCE parts (items_v4.kind1_parts), an R2 statement's own evidence sentence (its quote, the sentence its source
  extracted it from); else kind 2, up to 3 open-access full-text sentences that name both (items_v4.text_slot over a
  P5Y copy of FullText: work/p5y/pmcids.json and work/p5y/fulltext/, the P2d files read first and never written;
  firewall F2 applied); else kind 3, the PubMed title and abstract;
- STATEMENT: items_v4.statement_v4; TITLE: the PubMed title (store v3's title cache, else PubMed).
Outputs: work/items/p5y-judging.jsonl (the panel's items, with text; gitignored), runs/P5Y/judging/items.jsonl (per
item, in panel order: ids, route, relation, verification, candidate paths, the text-slot kind, the sentence count, the
kind-3 reason and the names found, dropped and shown; no text) and runs/P5Y/judging/items-frame.json (counts).
Requests: profile P5Y (tools/panel/net_p5y.py): eutils.ncbi.nlm.nih.gov and rest.uniprot.org only, at most 100 each.

    py -B discovery/mechmap/tools/panel/items_p5y.py --fetch   # online: fill the caches, write nothing
    py -B discovery/mechmap/tools/panel/items_p5y.py           # offline build (a cache miss is an error)
    py -B discovery/mechmap/tools/panel/items_p5y.py --check   # exit 1 when a written file is stale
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
import net_p5y  # noqa: E402  (first: it imports net and every earlier profile)
import ft_sentences as ft  # noqa: E402
import items as it  # noqa: E402
import items_v3 as iv3  # noqa: E402
import items_v4 as iv4  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402
import store_v3  # noqa: E402
from mmlib import Firewall  # noqa: E402

MM = os.path.normpath(os.path.join(TOOLS, ".."))
RUNS = os.path.join(MM, "runs", "P5Y")
QUEUE = os.path.join(RUNS, "queue.json")
OUT_DIR = os.path.join(RUNS, "judging")
ROWS_OUT = os.path.join(OUT_DIR, "items.jsonl")
FRAME_OUT = os.path.join(OUT_DIR, "items-frame.json")
ITEMS_OUT = os.path.join(it.ITEMS, "p5y-judging.jsonl")
WORK_P5Y = os.path.join(MM, "work", "p5y")
GUARD_FILE = os.path.join(WORK_P5Y, "guard-names.json")
UNIPROT_FILE = os.path.join(WORK_P5Y, "uniprot-names.json")
PMCID_FILE = os.path.join(WORK_P5Y, "pmcids.json")
FULLTEXT_DIR = os.path.join(WORK_P5Y, "fulltext")
SEED_DIRS = [os.path.join(MM, "work", d) for d in ("p3b", "p3a", "p2d")]
TASK = "statement-check-v5"
LABEL = "EXPLORATORY"
KIND = iv4.KIND


def item_id(stmt_id):
    return "P5Y-" + hashlib.sha256(("p5y:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def names_table(ents):
    """nm.Names over work/p5y/ copies of the latest earlier tables (copied once; earlier files are never written)."""
    for mine in (GUARD_FILE, UNIPROT_FILE):
        if not os.path.exists(mine):
            for d in SEED_DIRS:
                theirs = os.path.join(d, os.path.basename(mine))
                if os.path.exists(theirs):
                    os.makedirs(WORK_P5Y, exist_ok=True)
                    shutil.copyfile(theirs, mine)
                    break
    return nm.Names(ents, guard_file=GUARD_FILE, uniprot_file=UNIPROT_FILE)


class FullTextP5Y(iv4.FullText):
    """items_v4.FullText with P5Y files: PMCIDs and article paragraphs are read from work/p5y/ and then work/p2d/, and
    written only to work/p5y/."""

    def __init__(self):
        self.pmcid = dict(iv4._read_json(iv4.PMCID_FILE, {}))
        self.pmcid.update(iv4._read_json(PMCID_FILE, {}))
        self.paras = {}
        self.stats = collections.Counter()

    @staticmethod
    def _path(pmc):
        for d in (FULLTEXT_DIR, iv4.FULLTEXT_DIR):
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


def kind1_r2(quote, en, namer):
    """An R2 statement's kind-1 parts: its evidence sentence, when it names both entities."""
    return [quote] if quote and namer.both(en, quote) else []


def text_slot(r, row, en, namer, ftx, fw, title, abstract):
    """(TEXT, kind, sentence count, kind-3 reason, firewall sentences dropped) in va-v4 text_slot order."""
    if r["extraction"]["route"] == "R2":
        both = kind1_r2((r["evidence"].get("quote") or "").strip(), en, namer)
        if both:
            return " | ".join(both), 1, len(both), None, 0
        return iv4.text_slot({"SENTENCE": None}, en, namer, ftx, fw, r["evidence"].get("pmid"), title, abstract)
    return iv4.text_slot(row, en, namer, ftx, fw, r["evidence"].get("pmid"), title, abstract)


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
    for s in want:
        r = recs_all[s]
        if iv3.site_of(r) is not None or (r["relation"] == "ACTIVE_FORM" and r["extraction"].get("tool") == "signor_getdata"):
            raise SystemExit(f"{s}: a site statement or a SIGNOR-derived claim is not rendered by this builder")
    signor_recs, idx, ents, titles, abstracts = iv4.load_store()
    rows, _ = store_v3.full_rows()
    by_id = {x["SIGNOR_ID"]: x for x in rows}
    ends = iv4.Ends(signor_recs, idx, ents, by_id)
    nmx = names_table(ents)
    ftx = FullTextP5Y()
    namer = iv4.Namer(nmx, ents)
    try:
        ens, rowof = {}, {}
        for s in want:
            r = recs_all[s]
            if r["extraction"]["route"] == "R2":
                ens[s], rowof[s] = {"claim": False, "a": r["subject"]["id"], "b": r["object"]["id"], "na": None, "nb": None,
                                    "effect": None}, {}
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

        def kind1(s):
            r = recs_all[s]
            if r["extraction"]["route"] == "R2":
                return kind1_r2((r["evidence"].get("quote") or "").strip(), ens[s], namer)
            return iv4.kind1_parts(rowof[s].get("SENTENCE"), ens[s], namer)

        gnames = set()
        for s in want:
            r = recs_all[s]
            texts = [r["evidence"].get("quote") or ""] if r["extraction"]["route"] == "R2" else (rowof[s].get("SENTENCE") or "").split(" | ")
            gnames |= namer.candidates(ens[s], texts)
        nmx.prefetch_guard(gnames)
        need_ft = sorted({recs_all[s]["evidence"].get("pmid") for s in want if not kind1(s)}, key=lambda p: int(p))
        ftx.prefetch(need_ft)
        gnames = set()
        for s in want:
            pm = recs_all[s]["evidence"].get("pmid")
            _p, paras, _w = ftx.of(pm)
            if paras and pm in need_ft:
                gnames |= namer.candidates(ens[s], [x for para in paras for x in ft.split_sentences(para)])
        nmx.prefetch_guard(gnames)
        fw = Firewall()
        kind3_pm = []
        for s in want:
            pm = recs_all[s]["evidence"].get("pmid")
            if not kind1(s) and pm not in abstracts:
                _p, paras, _w = ftx.of(pm)
                if not (paras and ft.select(paras, lambda x, en=ens[s]: namer.both(en, x), lambda x: bool(fw.hits(x)))[0]):
                    kind3_pm.append(pm)
        pubmed_stats = {}
        recs_pm = passb.pubmed_records(sorted(set(kind3_pm), key=int), pubmed_stats) if kind3_pm else {}
        cand = {q["stmt_id"]: q["candidate_paths"] for q in queue}
        out_rows, item_rows, kinds = [], [], collections.Counter()
        for order, s in enumerate(want):
            r = recs_all[s]
            pm = str(r["evidence"].get("pmid"))
            ab = abstracts.get(pm) or recs_pm.get(pm) or {}
            title = titles.get(pm) or ab.get("title") or ""
            text, kind, nsent, why, nfw = text_slot(r, rowof[s], ens[s], namer, ftx, fw, ab.get("title") or title,
                                                    ab.get("abstract", ""))
            kinds[KIND[kind]] += 1
            iid = item_id(s)
            shown, erecs = iv4.render_names(ens[s], text, namer)
            route = "R2" if r["extraction"]["route"] == "R2" else "R1-SIGNOR"
            out_rows.append({"label": LABEL, "item_id": iid, "stmt_id": s, "pmid": pm, "route": route, "relation": r["relation"],
                             "verification": r["evidence"].get("verification"), "candidate_paths": cand[s], "order": order,
                             "text_slot": KIND[kind], "text_slot_kind": kind, "sentence_count": nsent, "kind3_reason": why,
                             "firewall_sentences_dropped": nfw, "entities": erecs,
                             "text_empty": not text.strip(), "title_empty": not title.strip()})
            item_rows.append({"item_id": iid, "stmt_id": s, "pmid": pm, "route": route, "order": order, "task": TASK,
                              "slots": {"TITLE": title, "TEXT": text, "STATEMENT": iv4.statement_v4(r, ens[s], {}, ents, {}, shown)}})
        doc = {"label": LABEL, "schema": "mechmap/p5y/items-frame/v1", "registry": "va-v4.json rendering; gate-v2.json",
               "task": TASK, "items": len(item_rows), "by_route": dict(sorted(collections.Counter(x["route"] for x in out_rows).items())),
               "text_slot": dict(sorted(kinds.items())),
               "kind3_reasons": dict(sorted(collections.Counter(x["kind3_reason"] for x in out_rows if x["kind3_reason"]).items())),
               "text_empty": sum(1 for x in out_rows if x["text_empty"]), "title_empty": sum(1 for x in out_rows if x["title_empty"]),
               "fulltext_requests_failed": dict(sorted(ftx.stats.items())), "pubmed": dict(sorted(pubmed_stats.items())),
               "name_lookups_failed": len(nmx.failed)}
    finally:
        nmx.save()
    return [(ROWS_OUT, it.file_text(out_rows)), (FRAME_OUT, iv3.doc_text(doc)), (ITEMS_OUT, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p5y.install()
    net.set_offline("--fetch" not in args)
    pairs, doc = build()
    if "--check" in args:
        ok = iv3.check_files(pairs)
        print("items p5y --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps({k: doc[k] for k in ("items", "text_slot", "kind3_reasons", "name_lookups_failed")}, sort_keys=True))
        print("requests (profile P5Y)", json.dumps(net_p5y.counts(), sort_keys=True))
        return
    iv3.write_files(pairs)
    print(json.dumps({k: v for k, v in doc.items() if k not in ("label", "schema", "registry")}, sort_keys=True))


if __name__ == "__main__":
    main()
