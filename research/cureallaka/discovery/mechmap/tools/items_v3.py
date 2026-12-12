"""The P2c item builders (HANDOFF-2026-10-05c P3, P4; registry/va-v3.json). No model call.

Calibration v3 (make_sc_calibration_v3.py) and the R1-SIGNOR sample (va_v3.py) are drawn from store v3
(work/store-v3/statements.jsonl, its signor-index.jsonl and store/v3/entities.jsonl), whose SIGNOR records are
the full human dataset mapped by the P2 rules: the same statements va-v2's calibration frame re-derived per run.
Fresh papers only (va-v3 fresh_papers_only, P4): no PMID in runs/P2/calibration-sc-v1.jsonl,
runs/P2/va-sample-v1.jsonl, runs/P2B/calibration-sc-v2.jsonl or runs/P2B/va-sample-v2.jsonl.
Calibration frame (va-v2 calibration frame, P2b's steps over store v3): SIGNOR rows whose PMID has at most 3 rows
in the dataset; the row's statement (not its ACTIVE_FORM statement, which va-v2's frame never held) admitted by
store v3 (mapped, resolved, side B after routing, validate_v3-clean); fresh PMID; V3; some sentence part names
both entities and, for a site row, a part that names both names a residue of the site's type (items_v2).
Draw (va-v2 rules, va-v3 seed): the frame sorted by stmt_id, shuffled; POS one per PMID until 24; NEG walks on,
never a POS PMID, each a distinct PMID, per type DIR, ENT, SIGN, SITE until 6 each. DIR, ENT, SIGN: va-v1's
corruptions (make_sc_calibration.corrupt; ENT from store v3's entities). SITE: sites.corrupt_site (va-v3).
R1-SIGNOR frame (va-v3 frames[0]): admitted SIGNOR statements of store v3 (V1/V2/V3, traversable as vb.py
says), fresh PMID, not a calibration-v3 PMID; drawn as va-v2 (sorted by stmt_id, shuffled with the draw seed, at
most 2 per PMID, until 100).
Sites (P3): a statement with a site (mechanism.site, or a protein state uniprot:<acc>@<site>:p) is drawn only when
sites.Sites.equivalents finds its peptide (VERIFIED); a SITE_UNVERIFIED statement is skipped and counted, and the
walk goes on (the registered rule, nothing else). Site peptide: the SEQUENCE of the statement's SIGNOR row.
Slots: TITLE (PubMed title); TEXT: calibration, the SENTENCE parts joined with ' | ' (kind SENTENCE); R1-SIGNOR,
items_v2.signor_text (SENTENCE, else ABSTRACT_FALLBACK); STATEMENT as items_v2.statement_text (P2b P8) with every
site rendered by sites.render. Names (items_v2.names_for): the row's ENTITYA for the subject and ENTITYB for the
object, exchanged when store v3's FORMS_COMPLEX order swapped them (signor-index `swapped`); an ACTIVE_FORM
statement is about ENTITYB (its state and itself), so both ends take ENTITYB's name.
Tracked outputs carry ids, enums and positions only; item files with text go to work/items/ (gitignored).
"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v2 as iv  # noqa: E402
import sites as sx  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS = os.path.join(MM, "runs", "P2C")
WORK_V3 = os.path.join(MM, "work", "store-v3")
STORE_V3 = os.path.join(MM, "store", "v3")
TASK = "statement-check-v3"
JUDGED_FILES = [("P2", "calibration-sc-v1.jsonl"), ("P2", "va-sample-v1.jsonl"),
                ("P2B", "calibration-sc-v2.jsonl"), ("P2B", "va-sample-v2.jsonl")]
CAL_OUT = os.path.join(RUNS, "calibration-sc-v3.jsonl")
CAL_FRAME = os.path.join(RUNS, "calibration-frame-v3.json")
CAL_ITEMS = os.path.join(it.ITEMS, "sc-calibration-v3.jsonl")  # panel --name sc-calibration-v3
VA_OUT = os.path.join(RUNS, "va-sample-v3.jsonl")
VA_FRAME = os.path.join(RUNS, "va-frame-v3.json")
VA_ITEMS = os.path.join(it.ITEMS, "va-v3.jsonl")  # panel --name va-v3


# ---------------------------------------------------------------- inputs
def judged_pmids(runs_root=os.path.join(MM, "runs")):
    """Every PMID an earlier panel judged (the four item files of P4)."""
    pms = set()
    for run, f in JUDGED_FILES:
        for r in it.read_jsonl(os.path.join(runs_root, run, f)):
            if r.get("pmid"):
                pms.add(str(r["pmid"]))
    return pms


def fresh(pmid, judged):
    return bool(pmid) and str(pmid) not in judged


def load_store(work_dir=WORK_V3, store_dir=STORE_V3):
    """(admitted SIGNOR records by stmt_id, signor index by ref, entities, titles, R1 abstracts)."""
    recs = {}
    with open(os.path.join(work_dir, "statements.jsonl"), encoding="utf-8") as f:
        for line in f:
            if '"signor_getdata"' in line:
                r = json.loads(line)
                if r["extraction"]["tool"] == "signor_getdata":
                    recs[r["stmt_id"]] = r
    idx = {e["ref"]: e for e in it.read_jsonl(os.path.join(work_dir, "signor-index.jsonl"))}
    ents = {e["id"]: e for e in it.read_jsonl(os.path.join(store_dir, "entities.jsonl"))}
    with open(os.path.join(work_dir, "pubmed-titles.json"), encoding="utf-8") as f:
        titles = json.load(f)
    with open(os.path.join(work_dir, "pubmed-abstracts-r1.json"), encoding="utf-8") as f:
        abstracts = json.load(f)
    return recs, idx, ents, titles, abstracts


def ref_of(r):
    return r["evidence"]["db_record"] + (":ACTIVE_FORM" if r["relation"] == "ACTIVE_FORM" else "")


def names_pair(r, row, idx):
    """(SIGNOR name for the subject, for the object) of a record from this row (module docstring)."""
    if r["relation"] == "ACTIVE_FORM":
        return row["ENTITYB"], row["ENTITYB"]
    na, nb = row["ENTITYA"], row["ENTITYB"]
    if (idx.get(ref_of(r)) or {}).get("swapped"):
        na, nb = nb, na
    return na, nb


# ---------------------------------------------------------------- sites
def site_of(r):
    """(accession, site, where) of a site statement, else None (where: MECHANISM, SUBJECT_STATE, OBJECT_STATE;
    accession None when the site's protein is not a UniProt protein)."""
    site = (r.get("mechanism") or {}).get("site")
    if site:
        o = r["object"]["id"]
        return (o.split(":", 1)[1].split("@")[0] if o.startswith("uniprot:") else None), site, "MECHANISM"
    for who in ("subject", "object"):
        m = iv.STATE.match(r[who]["id"])
        if m:
            return m.group(1).split(":", 1)[1], m.group(2) + m.group(3), who.upper() + "_STATE"
    return None


def symbol_of(acc, ents):
    return (ents.get("uniprot:" + acc) or {}).get("label")


class SiteBook:
    """Equivalents per statement (cached per stmt_id) and the counts the frame docs report."""

    def __init__(self, ents, rows_by_id):
        self.sx = sx.Sites()
        self.ents = ents
        self.rows = rows_by_id
        self.eq = {}
        self.unverified = {}

    def of(self, r):
        """None for a statement without a site, else its equivalents record."""
        so = site_of(r)
        if so is None:
            return None
        sid = r["stmt_id"]
        if sid not in self.eq:
            acc, site, _ = so
            if acc is None:
                e = {"protein": None, "site": site, "peptide_source": None, "positions": [], "state": "SITE_UNVERIFIED",
                     "reason": "NO_PROTEIN"}
            else:
                row = self.rows.get(r["evidence"]["db_record"].split(":", 1)[1]) or {}
                e = self.sx.equivalents(acc, site, symbol_of(acc, self.ents), row.get("SEQUENCE"))
            self.eq[sid] = e
        return self.eq[sid]

    def drawable(self, r):
        e = self.of(r)
        if e is not None and e["state"] != "VERIFIED":
            self.unverified[r["stmt_id"]] = e["reason"]
            return False
        return True


# ---------------------------------------------------------------- STATEMENT
def show_v3(eid, ents, eqs):
    m = iv.STATE.match(eid or "")
    if m:
        base = ents.get(m.group(1)) or {}
        site = m.group(2) + m.group(3)
        return f"{base.get('label') or m.group(1)} phosphorylated at {sx.render(site, eqs[site])}"
    return it.show(eid, ents)


def statement_text(subject, relation, obj, site, ents, sign, eqs):
    """items_v2.statement_text with every site rendered by sites.render (eqs: site -> equivalents)."""
    rel = f"{relation} ({sign})" if relation == "ACTIVE_FORM" else relation
    t = f"{show_v3(subject, ents, eqs)} —{rel}→ {show_v3(obj, ents, eqs)}"
    return t + (f"; site {sx.render(site, eqs[site])}" if site else "")


def site_map(r, book):
    e = book.of(r)
    return {e["site"]: e} if e else {}


# ---------------------------------------------------------------- calibration v3
def build_calibration(rows, recs, idx, ents, titles, judged):
    """(run rows, item rows, frame doc, site book) for calibration v3 (module docstring)."""
    import make_sc_calibration as mk
    va = load_registry("va-v3.json")
    cal = va["calibration"]
    by_id = {r["SIGNOR_ID"]: r for r in rows}
    per_pm = collections.Counter(r["PMID"].strip() for r in rows)
    info = collections.OrderedDict()
    info["rows"] = len(rows)
    s1 = [r for r in rows if r["PMID"].strip().isdigit() and per_pm[r["PMID"].strip()] <= 3]
    info["1_pmid_at_most_3_rows"] = len(s1)
    s2 = []
    for row in s1:
        e = idx.get("signor:" + row["SIGNOR_ID"])
        if e and e["state"] == "ADMITTED" and e["stmt_id"] in recs:
            s2.append((row, recs[e["stmt_id"]]))
    info["2_statement_admitted"] = len(s2)
    s3 = [(row, r) for row, r in s2 if fresh(r["evidence"].get("pmid"), judged)]
    info["3_fresh_pmid"] = len(s3)
    s4 = [(row, r) for row, r in s3 if r["evidence"].get("verification") == "V3"]
    info["4_V3"] = len(s4)
    syn = iv.uniprot_names(sorted({x.split(":", 1)[1].split("@")[0] for _, r in s4
                                   for x in (r["subject"]["id"], r["object"]["id"]) if x.startswith("uniprot:")}))
    frame = []
    for row, r in s4:
        na, nb = names_pair(r, row, idx)
        text, why = iv.calibration_text(row["SENTENCE"], iv.names_for(r["subject"]["id"], na, ents, syn),
                                        iv.names_for(r["object"]["id"], nb, ents, syn), (r.get("mechanism") or {}).get("site"))
        if why:
            continue
        frame.append({"r": r, "text": text, "signor_id": row["SIGNOR_ID"]})
    info["5_names_both_and_site"] = len(frame)
    info["frame_distinct_pmids"] = len({f["r"]["evidence"]["pmid"] for f in frame})
    frame.sort(key=lambda f: f["r"]["stmt_id"])
    order = list(frame)
    random.Random(cal["seed"]).shuffle(order)
    book = SiteBook(ents, by_id)
    pos, pos_pm = [], set()
    for f in order:
        if len(pos) == cal["pos"]:
            break
        pm = f["r"]["evidence"]["pmid"]
        if pm in pos_pm or not book.drawable(f["r"]):
            continue
        pos.append(f)
        pos_pm.add(pm)
    pos_ids = {f["r"]["stmt_id"] for f in pos}
    rest = [f for f in order if f["r"]["stmt_id"] not in pos_ids and f["r"]["evidence"]["pmid"] not in pos_pm]
    used = set(pos_pm)
    neg = []
    for ctype in cal["types"]:
        n = 0
        for f in rest:
            if n == cal["neg_per_type"]:
                break
            r = f["r"]
            if r["evidence"]["pmid"] in used:
                continue
            if ctype == "SITE":
                eq = book.of(r)
                if eq is None or (r.get("mechanism") or {}).get("site") is None:
                    continue
                if not book.drawable(r):
                    continue
                got = book.sx.corrupt_site(eq, symbol_of(eq["protein"], ents), f["text"], cal["seed"], r["stmt_id"])
                if got is None:
                    continue
                cc, extra = {"site": got[0]}, {got[0]: got[1]}
            else:
                view = dict(r, evidence=dict(r["evidence"], quote=f["text"]))
                cc = mk.corrupt(view, ctype, cal["seed"], ents)
                if cc is None or not book.drawable(r):
                    continue
                extra = {}
            neg.append((f, ctype, cc, extra))
            used.add(r["evidence"]["pmid"])
            n += 1
    out_rows, item_rows = [], []
    for f in pos:
        r = f["r"]
        iid = it.item_id(r["stmt_id"])
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": "POS", "type": None, "corrupted": None, "text_slot": "SENTENCE", "signor_id": f["signor_id"]})
        item_rows.append(cal_item(iid, f, {}, {}, titles, ents, book, "POS", None))
    for f, ctype, cc, extra in neg:
        r = f["r"]
        iid = it.item_id(r["stmt_id"], ctype)
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": "NEG", "type": ctype, "corrupted": cc, "text_slot": "SENTENCE", "signor_id": f["signor_id"]})
        item_rows.append(cal_item(iid, f, cc, extra, titles, ents, book, "NEG", ctype))
    out_rows.sort(key=lambda x: x["item_id"])
    item_rows.sort(key=lambda x: x["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    by_type = {t: sum(1 for x in neg if x[1] == t) for t in cal["types"]}
    pms = {x["pmid"] for x in out_rows}
    info.update({"pos": len(pos), "neg": len(neg), "neg_by_type": by_type, "distinct_pmids_drawn": len(pms),
                 "minimum_distinct_pmids": cal["minimum_distinct_pmids"],
                 "site_unverified_skipped": len(book.unverified),
                 "site_unverified_by_reason": dict(sorted(collections.Counter(book.unverified.values()).items())),
                 "site_searches_failed": len(book.sx.failed),
                 "state": "UNDERPOWERED" if (len(pos) < cal["pos"] or any(v < cal["neg_per_type"] for v in by_type.values())
                                             or len(pms) < cal["minimum_distinct_pmids"]) else "AS_REGISTERED"})
    doc = {"schema": "mechmap/p2c/calibration-frame/v3", "registry": "va-v3.json", "steps": dict(info),
           "site_unverified_stmt_ids": sorted(book.unverified)}
    return out_rows, item_rows, doc, book


def cal_item(iid, f, c, extra, titles, ents, book, label, ctype):
    r = f["r"]
    subj = c.get("subject", r["subject"]["id"])
    obj = c.get("object", r["object"]["id"])
    rel = c.get("relation", r["relation"])
    site = c.get("site", (r.get("mechanism") or {}).get("site"))
    eqs = dict(site_map(r, book), **extra)
    return {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "label": label, "type": ctype,
            "task": TASK, "slots": {"TITLE": titles.get(r["evidence"]["pmid"], ""), "TEXT": f["text"],
                                    "STATEMENT": statement_text(subj, rel, obj, site, ents, r.get("sign"), eqs)}}


# ---------------------------------------------------------------- V-A v3 (R1-SIGNOR)
def build_va(rows, recs, idx, ents, titles, abstracts, judged, cal_rows):
    """(run rows, item rows, frame doc, site book) for the R1-SIGNOR sample (module docstring)."""
    import vb
    va = load_registry("va-v3.json")
    fr = va["frames"][0]
    assert fr["id"] == "R1-SIGNOR"
    by_id = {r["SIGNOR_ID"]: r for r in rows}
    cal_pm = {str(x["pmid"]) for x in cal_rows}
    info = collections.OrderedDict()
    pop0 = [r for r in recs.values() if r["evidence"].get("verification") in ("V1", "V2", "V3") and vb.traversable(r)]
    info["1_admitted_signor_traversable"] = len(pop0)
    pop1 = [r for r in pop0 if fresh(r["evidence"].get("pmid"), judged)]
    info["2_fresh_pmid"] = len(pop1)
    pop = sorted((r for r in pop1 if str(r["evidence"].get("pmid")) not in cal_pm), key=lambda r: r["stmt_id"])
    info["3_not_calibration_v3_pmid"] = len(pop)
    info["frame_distinct_pmids"] = len({r["evidence"].get("pmid") for r in pop})
    order = list(pop)
    random.Random(va["draw"]["seed"]).shuffle(order)
    book = SiteBook(ents, by_id)
    per_pm, take = {}, []
    for r in order:
        if len(take) == fr["n"]:
            break
        pm = r["evidence"].get("pmid")
        if per_pm.get(pm, 0) >= 2 or not book.drawable(r):
            continue
        per_pm[pm] = per_pm.get(pm, 0) + 1
        take.append(r)
    accs = {x.split(":", 1)[1].split("@")[0] for r in take for x in (r["subject"]["id"], r["object"]["id"])
            if x.startswith("uniprot:")}
    syn = iv.uniprot_names(sorted(accs))
    out_rows, item_rows, kinds = [], [], collections.Counter()
    for r in take:
        pm = r["evidence"].get("pmid")
        row = by_id[r["evidence"]["db_record"].split(":", 1)[1]]
        na, nb = names_pair(r, row, idx)
        ab = abstracts.get(pm) or {}
        site = (r.get("mechanism") or {}).get("site")
        text, kind, _ = iv.signor_text(row["SENTENCE"], iv.names_for(r["subject"]["id"], na, ents, syn),
                                       iv.names_for(r["object"]["id"], nb, ents, syn), site,
                                       ab.get("title") or titles.get(pm, ""), ab.get("abstract", ""))
        kinds[kind] += 1
        iid = it.item_id(r["stmt_id"])
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "frame": "R1-SIGNOR", "route": "R1",
                         "verification": r["evidence"]["verification"], "scope": r["context"]["scope"],
                         "species": r["context"]["species"], "relation": r["relation"], "source_api": None,
                         "text_slot": kind, "signor_id": row["SIGNOR_ID"]})
        item_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "frame": "R1-SIGNOR", "task": TASK,
                          "slots": {"TITLE": titles.get(pm, ""), "TEXT": text,
                                    "STATEMENT": statement_text(r["subject"]["id"], r["relation"], r["object"]["id"], site,
                                                                ents, r.get("sign"), site_map(r, book))}})
    out_rows.sort(key=lambda x: x["item_id"])
    item_rows.sort(key=lambda x: x["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    info.update({"n": fr["n"], "drawn": len(take), "text_slot": dict(sorted(kinds.items())),
                 "site_unverified_skipped": len(book.unverified),
                 "site_unverified_by_reason": dict(sorted(collections.Counter(book.unverified.values()).items())),
                 "site_searches_failed": len(book.sx.failed)})
    doc = {"schema": "mechmap/p2c/va-frame/v3", "registry": "va-v3.json", "frames": {"R1-SIGNOR": dict(info)},
           "site_unverified_stmt_ids": sorted(book.unverified)}
    return out_rows, item_rows, doc, book


# ---------------------------------------------------------------- file helpers
def doc_text(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def check_files(pairs):
    """True when every (path, text) pair matches the file on disk (LF)."""
    for path, text in pairs:
        if not os.path.exists(path):
            return False
        with open(path, encoding="utf-8") as f:
            if f.read().replace("\r\n", "\n") != text:
                return False
    return True


def write_files(pairs):
    for path, text in pairs:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
