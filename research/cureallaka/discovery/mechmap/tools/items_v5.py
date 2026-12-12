"""Calibration v5 (HANDOFF-2026-10-06b P2; registry/va-v5.json, gate-v2.json; review-p2d P2D-D1 to P2D-D3). No model
call. Extends items_v4 (P2d) through imports; items_v4 keeps its bytes.

Changes from calibration v4 (items_v4.build_calibration), and nothing else:
- fresh papers (va-v5 fresh_papers_only): no PMID in the eight files the registry lists (P2 to P2d calibration and
  V-A files);
- retired source claims (va-v5 retired, P2D-D3): an ACTIVE_FORM statement whose extraction tool is signor_getdata is
  never in the frame (step 2 drops it and counts it in `2x_signor_active_form_excluded`), so no item is shown as a
  source claim;
- site equivalents v5 (tools/sites_v5.py): va-v3's list plus the mature-chain position, also in the STATEMENT's
  rendering (`also Y992 in mature chain P00533`);
- the position rule (va-v5 calibration.frame, P2D-D2): a site statement is in the frame only when its kind-1 TEXT names
  the site's residue type at the site's position or at one of its listed equivalents (sites_v5.position_named). The
  equivalents need UniProt searches per protein, more than the P3a cap allows for the whole frame, so the rule is
  applied, like v4's SITE_UNVERIFIED rule, to each candidate the seeded walk reaches, before it is taken as POS or
  used for a NEG: a site statement that is not VERIFIED, or whose TEXT names no listed position, is skipped and
  counted (`walk_excluded`). Steps 1-8 are counted over the whole frame; the network-free diagnostic
  `diagnostic_own_position_named` counts the step-8 site statements whose TEXT names the site's own position.
Draw (va-v5 calibration): seed 20261049, POS 36 one per PMID, NEG 6 per type DIR, ENT, SIGN, SITE from further rows
of the same frame, distinct PMIDs, never a POS PMID; corruptions as va-v3 (make_sc_calibration.corrupt for DIR, ENT,
SIGN; sites.corrupt_site for SITE, now avoiding mature-chain positions too); the panel order shuffled with 20261050.
Outputs: runs/P3A/calibration-sc-v5.jsonl (ids, enums, short entity names, the rendering record; no text),
runs/P3A/calibration-frame-v5.json (counts), runs/P3A/site-equivalents-v5.jsonl (one row per drawn site statement
and per SITE corruption's new site), runs/P3A/rendering-v5.jsonl (per item the names found and dropped, the text
slot), and work/items/sc-calibration-v5.jsonl (the panel's items, with text; gitignored). Name tables persist in
work/p3a/ (seeded from work/p2d/ on first use).
"""
import collections
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v2 as iv  # noqa: E402
import items_v3 as iv3  # noqa: E402
import items_v4 as iv4  # noqa: E402
import names as nm  # noqa: E402
import sites_v5 as s5  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS = os.path.join(MM, "runs", "P3A")
WORK_P3A = os.path.join(MM, "work", "p3a")
TASK = "statement-check-v5"
CAL_OUT = os.path.join(RUNS, "calibration-sc-v5.jsonl")
CAL_FRAME = os.path.join(RUNS, "calibration-frame-v5.json")
CAL_ITEMS = os.path.join(it.ITEMS, "sc-calibration-v5.jsonl")  # panel --name sc-calibration-v5
EQ_OUT = os.path.join(RUNS, "site-equivalents-v5.jsonl")
RENDER_OUT = os.path.join(RUNS, "rendering-v5.jsonl")
GUARD_FILE = os.path.join(WORK_P3A, "guard-names.json")
UNIPROT_FILE = os.path.join(WORK_P3A, "uniprot-names.json")
KIND = iv4.KIND


# ---------------------------------------------------------------- fresh papers (eight files)
def judged_files(va=None):
    va = va or load_registry("va-v5.json")
    return list(va["fresh_papers_only"]["files"])


def judged_pmids(runs_root=os.path.join(MM, "runs"), files=None):
    """Every PMID in the files va-v5 fresh_papers_only lists (paths relative to MM, `runs/<R>/<file>`)."""
    pms = set()
    for rel in files or judged_files():
        for r in it.read_jsonl(os.path.join(runs_root, os.path.relpath(rel, "runs"))):
            if r.get("pmid"):
                pms.add(str(r["pmid"]))
    return pms


def signor_derived_active_form(r):
    """va-v5 retired: an ACTIVE_FORM statement derived from a SIGNOR row (extraction tool signor_getdata)."""
    return r["relation"] == "ACTIVE_FORM" and r["extraction"].get("tool") == "signor_getdata"


# ---------------------------------------------------------------- names (persisted in work/p3a/)
def names_table(ents, guard_file=GUARD_FILE, uniprot_file=UNIPROT_FILE):
    """nm.Names over work/p3a/ copies of the P2d tables (copied once; the P2d files are never written)."""
    for mine, theirs in ((guard_file, nm.GUARD_FILE), (uniprot_file, nm.UNIPROT_FILE)):
        if not os.path.exists(mine) and os.path.exists(theirs):
            os.makedirs(os.path.dirname(mine), exist_ok=True)
            shutil.copyfile(theirs, mine)
    return nm.Names(ents, guard_file=guard_file, uniprot_file=uniprot_file)


# ---------------------------------------------------------------- sites v5
class SiteBookV5(iv3.SiteBook):
    """items_v3.SiteBook over sites_v5.SitesV5 (mature chain), plus the position rule's record."""

    def __init__(self, ents, rows_by_id, sites=None):
        super().__init__(ents, rows_by_id)
        self.sx = sites or s5.SitesV5()
        self.position_failed = set()

    def eligible(self, r, text):
        """The v5 frame's site rules for a candidate the walk reaches: True for a statement without a site; else its
        equivalents are VERIFIED and the text names the residue at a listed position."""
        if not self.drawable(r):
            return False
        so = iv3.site_of(r)
        if so is None:
            return True
        if not s5.position_named(so[1], self.of(r), text):
            self.position_failed.add(r["stmt_id"])
            return False
        return True


def show_end(eid, signor_name, ents, eqs, shown):
    """items_v4.show_end with the v5 site rendering."""
    if eid is None:
        return (signor_name or "?") + (f' ("{shown}")' if shown else "")
    m = iv.STATE.match(eid)
    if m:
        site = m.group(2) + m.group(3)
        return f"{nm.show_entity(eid, ents, shown)} phosphorylated at {s5.render(site, eqs[site])}"
    return nm.show_entity(eid, ents, shown)


def statement_v5(r, en, c, ents, eqs, shown):
    """The STATEMENT slot: items_v4.statement_v4 with the v5 site rendering (no source claim reaches v5)."""
    if en["claim"]:
        raise ValueError("a source claim reached calibration v5: " + r["stmt_id"])
    a, na, b, nb = iv4.display_ends(en, c)
    A = show_end(a, na, ents, eqs, shown.get(("a", a)))
    B = show_end(b, nb, ents, eqs, shown.get(("b", b)))
    rel = c.get("relation", r["relation"])
    site = c.get("site", (r.get("mechanism") or {}).get("site"))
    rel_s = f"{rel} ({r.get('sign')})" if rel == "ACTIVE_FORM" else rel
    return f"{A} —{rel_s}→ {B}" + (f"; site {s5.render(site, eqs[site])}" if site else "")


# ---------------------------------------------------------------- calibration v5
def build_calibration(rows, recs, idx, ents, titles, judged, nmx, va=None, book=None):
    """(run rows, item rows, frame doc, equivalents rows) for calibration v5 (module docstring)."""
    import make_sc_calibration as mk
    va = va or load_registry("va-v5.json")
    va4 = load_registry("va-v4.json")
    cal = va["calibration"]
    verbs, hedges = va4["calibration"]["relation_verbs"], va4["calibration"]["hedge_words"]  # va-v5: "as va-v4.json"
    by_id = {r["SIGNOR_ID"]: r for r in rows}
    per_pm = collections.Counter(r["PMID"].strip() for r in rows)
    info = collections.OrderedDict()
    info["rows"] = len(rows)
    s1 = [r for r in rows if r["PMID"].strip().isdigit() and per_pm[r["PMID"].strip()] <= 3]
    info["1_pmid_at_most_3_rows"] = len(s1)
    s2, retired = [], 0
    for row in s1:
        for ref in ("signor:" + row["SIGNOR_ID"], "signor:" + row["SIGNOR_ID"] + ":ACTIVE_FORM"):
            e = idx.get(ref)
            if e and e["state"] == "ADMITTED" and e["stmt_id"] in recs:
                r = recs[e["stmt_id"]]
                if signor_derived_active_form(r):
                    retired += 1
                    continue
                s2.append((row, r))
    info["2_statement_admitted_not_signor_active_form"] = len(s2)
    info["2x_signor_active_form_excluded"] = retired
    s3 = [(row, r) for row, r in s2 if iv4.fresh(r["evidence"].get("pmid"), judged)]
    info["3_fresh_pmid"] = len(s3)
    s4 = [(row, r) for row, r in s3 if r["evidence"].get("verification") == "V3"]
    info["4_V3"] = len(s4)
    s5w = [(row, r) for row, r in s4 if iv4.prefilter(row, r, verbs, hedges, iv4.hedged)]
    info["5_prefilter_hedge_free_parts_verb"] = len(s5w)
    ends = iv4.Ends(recs, idx, ents, by_id)
    namer = iv4.Namer(nmx, ents)
    cand = [(row, r, ends.of(r)) for row, r in s5w]
    accs = set()
    for _, _, en in cand:
        for x in (en["a"], en["b"]):
            if x and nm.base_acc(x):
                accs.add(nm.base_acc(x))
            for m in (ents.get(x or "") or {}).get("members") or []:
                if nm.base_acc(m):
                    accs.add(nm.base_acc(m))
    nmx.prefetch_uniprot(accs)
    gnames = set()
    for row, _, en in cand:
        gnames |= namer.candidates(en, (row["SENTENCE"] or "").split(" | "))
    nmx.prefetch_guard(gnames)
    frame = []
    for row, r, en in cand:
        both = iv4.kind1_parts(row["SENTENCE"], en, namer)
        if both:
            frame.append({"r": r, "row": row, "en": en, "text": " | ".join(both), "parts": len(both)})
    info["6_kind1"] = len(frame)
    frame = [f for f in frame if iv4.verb_ok(f["r"]["relation"], f["text"], verbs) and not iv4.hedged(f["text"], hedges)]
    info["7_kind1_text_verb_no_hedge"] = len(frame)
    frame = [f for f in frame if iv4.site_stated(f["r"], f["text"])]
    info["8_site_residue_type_named"] = len(frame)
    site_rows = [f for f in frame if iv3.site_of(f["r"]) is not None]
    info["8_with_site"] = len(site_rows)
    info["diagnostic_own_position_named"] = sum(1 for f in site_rows
                                                if s5.position_named(iv3.site_of(f["r"])[1], None, f["text"]))
    info["frame_distinct_pmids"] = len({f["r"]["evidence"]["pmid"] for f in frame})
    frame.sort(key=lambda f: f["r"]["stmt_id"])
    order = list(frame)
    random.Random(cal["seed"]).shuffle(order)
    book = book or SiteBookV5(ents, by_id)
    walk = collections.Counter()

    def ok(f):
        walk["evaluated"] += 1
        good = book.eligible(f["r"], f["text"])
        if not good:
            walk["excluded"] += 1
        return good

    seen = {}

    def eligible(f):  # one evaluation per statement, whichever pass reaches it first
        sid = f["r"]["stmt_id"]
        if sid not in seen:
            seen[sid] = ok(f)
        return seen[sid]

    pos, pos_pm = [], set()
    for f in order:
        if len(pos) == cal["pos"]:
            break
        pm = f["r"]["evidence"]["pmid"]
        if pm in pos_pm or not eligible(f):
            continue
        pos.append(f)
        pos_pm.add(pm)
    pos_ids = {f["r"]["stmt_id"] for f in pos}
    rest = [f for f in order if f["r"]["stmt_id"] not in pos_ids and f["r"]["evidence"]["pmid"] not in pos_pm]
    used = set(pos_pm)
    neg, skipped = [], collections.Counter()
    for ctype in cal["types"]:
        n = 0
        for f in rest:
            if n == cal["neg_per_type"]:
                break
            r, en = f["r"], f["en"]
            if r["evidence"]["pmid"] in used:
                continue
            if not eligible(f):
                continue
            extra = {}
            if ctype == "SITE":
                eq = book.of(r)
                if eq is None or (r.get("mechanism") or {}).get("site") is None:
                    continue
                got = book.sx.corrupt_site(eq, iv3.symbol_of(eq["protein"], ents), f["text"], cal["seed"], r["stmt_id"])
                if got is None:
                    continue
                cc, extra = {"site": got[0]}, {got[0]: got[1]}
            else:
                view = dict(r, evidence=dict(r["evidence"], quote=f["text"]))
                cc = mk.corrupt(view, ctype, cal["seed"], ents)
                if cc is None:
                    continue
            if ctype == "ENT" and namer.named(cc["object"], None, f["text"]):
                skipped["ENT_REPLACEMENT_NAMED_IN_TEXT"] += 1
                continue
            neg.append((f, ctype, cc, extra))
            used.add(r["evidence"]["pmid"])
            n += 1
    out_rows, item_rows, eq_rows = [], [], []
    for f, ctype, cc, extra in [(f, None, {}, {}) for f in pos] + neg:
        r, en = f["r"], f["en"]
        label = "POS" if ctype is None else "NEG"
        iid = it.item_id(r["stmt_id"], ctype)
        eqs = dict(iv3.site_map(r, book), **extra)
        shown, erecs = iv4.render_names(en, f["text"], namer, cc)
        site = iv3.site_of(r)
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": label, "type": ctype, "corrupted": cc or None, "relation": r["relation"],
                         "source_claim": False, "text_slot": KIND[1], "text_slot_kind": 1,
                         "signor_id": f["row"]["SIGNOR_ID"],
                         "site_position_named": s5.position_named(site[1], book.of(r), f["text"]) if site else None,
                         "rendering": {"item_id": iid, "frame": "CALIBRATION", "text_slot": KIND[1], "text_slot_kind": 1,
                                       "sentence_count": f["parts"], "source_claim": False, "entities": erecs,
                                       "kind3_reason": None, "firewall_sentences_dropped": 0}})
        item_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "label": label,
                          "type": ctype, "task": TASK,
                          "slots": {"TITLE": titles.get(r["evidence"]["pmid"], ""), "TEXT": f["text"],
                                    "STATEMENT": statement_v5(r, en, cc, ents, eqs, shown)}})
        eq = book.of(r)
        if eq is not None:
            base = {"item_id": iid, "stmt_id": r["stmt_id"], "frame": "CALIBRATION"}
            eq_rows.append(dict(base, role="STATEMENT", **_eq_fields(eq)))
            if (cc or {}).get("site"):
                eq_rows.append(dict(base, role="CORRUPTED_SITE", **_eq_fields(extra[cc["site"]])))
    out_rows.sort(key=lambda x: x["item_id"])
    item_rows.sort(key=lambda x: x["item_id"])
    eq_rows.sort(key=lambda x: (x["item_id"], x["role"]))
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    by_type = {t: sum(1 for x in neg if x[1] == t) for t in cal["types"]}
    pms = {x["pmid"] for x in out_rows}
    pos_rows = [x for x in out_rows if x["label"] == "POS"]
    info.update({
        "walk_evaluated": walk["evaluated"], "walk_excluded": walk["excluded"],
        "walk_excluded_site_unverified": len(book.unverified),
        "walk_excluded_site_unverified_by_reason": dict(sorted(collections.Counter(book.unverified.values()).items())),
        "walk_excluded_position_not_named": len(book.position_failed),
        "pos": len(pos), "neg": len(neg), "neg_by_type": by_type, "distinct_pmids_drawn": len(pms),
        "minimum_distinct_pmids": cal["minimum_distinct_pmids"],
        "pos_with_site": sum(1 for x in pos_rows if x["site_position_named"] is not None),
        "neg_skipped": dict(sorted(skipped.items())),
        "site_searches_failed": len(book.sx.failed),
        "signal_lookups_failed": len(book.sx.signal_failed),
        "mature_chain_positions_listed": sum(1 for x in eq_rows for p in x["positions"]
                                             if p.get("numbering") == s5.MATURE),
        "name_lookups_failed": len(nmx.failed),
        "state": "UNDERPOWERED" if (len(pos) < cal["pos"] or any(v < cal["neg_per_type"] for v in by_type.values())
                                    or len(pms) < cal["minimum_distinct_pmids"]) else "AS_REGISTERED"})
    doc = {"schema": "mechmap/p3a/calibration-frame/v5", "registry": "va-v5.json", "steps": dict(info),
           "walk_excluded_stmt_ids": sorted(set(book.unverified) | book.position_failed)}
    return out_rows, item_rows, doc, eq_rows


def _eq_fields(eq):
    return {k: eq[k] for k in ("protein", "site", "peptide_source", "positions", "state", "reason")}


def rendering_rows(cal_rows):
    """runs/P3A/rendering-v5.jsonl: one row per calibration item (the run rows' `rendering`), in item-id order."""
    return [x["rendering"] for x in cal_rows]


doc_text = iv4.doc_text
check_files = iv4.check_files
write_files = iv4.write_files
