"""The P2d item builders (HANDOFF-2026-10-06 P4, P5; registry/va-v4.json). No model call.

The v4 rendering (va-v4 `rendering`; used for calibration v4 and every later judging):
- names (P2, tools/names.py): each entity shown as `<label> ("<name as written>")` when one of its registered names
  occurs in the TEXT and survives the name guard, else `<label>`;
- text slot (va-v4 text_slot): kind 1, the curator SENTENCE parts (split on ' | ') that name both entities by a
  registered name passing the guard, joined with ' | '; else kind 2, up to 3 open-access full-text sentences that
  name both (P3, tools/ft_sentences.py), joined with ' | '; else kind 3, `<title> <abstract>`;
- source claim (P4, va-v4 active_form_from_signor): an ACTIVE_FORM statement from a SIGNOR row (extraction tool
  signor_getdata; the row's MECHANISM phosphorylation or dephosphorylation) is shown as the row's claim,
  `<enzyme> modifies <substrate> at <site>, making <substrate> more active` (row EFFECT up-regulates activity) or
  `less active` (down-regulates activity). Its two entities are the row's enzyme (the subject of the row's own
  statement in store v3, found through signor-index whether that statement was admitted, merged or quarantined;
  the row's ENTITYA name when it has no entity) and its substrate (the statement's object). Every other statement:
  items_v3.statement_text with each end shown with its name;
- sites as va-v3 (sites.py); a SITE_UNVERIFIED statement is never drawn (skipped, counted).
Entities of a statement: subject and object; for FORMS_COMPLEX with store v3's swap, the SIGNOR names exchange as
items_v3.names_pair; the SIGNOR name counts as a registered name only for a FAMILY end (va-v4 registered_names).
Fresh papers only (P5): no PMID in the six calibration and V-A files of P2, P2b and P2c.
Calibration v4 frame (va-v4 calibration.frame), in steps: SIGNOR rows whose PMID has at most 3 rows; each statement
the row gave (its own and its ACTIVE_FORM statement) admitted by store v3 (signor-index ADMITTED); fresh PMID; V3;
a name-free pre-filter (the hedge-free parts, joined, meet the relation family's verb rule: no statement it removes
could pass the later steps); text slot kind 1; the kind-1 TEXT meets the relation family's verb rule and has no hedge
word (verb_ok, hedged; va-v4 relation_verbs and hedge_words; the verb word_rule as written); for a statement with a
site (mechanism.site, or a source claim's state site), the kind-1 TEXT names a residue of that type (va-v2's site
clause, items_v2.residue_named). Brief corrections C1 and C2 (HANDOFF-2026-10-06 §10, recorded before registration):
a hedge entry matches at a word start like a verb stem, since va-v4 lists stems (possibl, propos, hypothes, presumab)
its whole-word rule can never match and P2C-D2's positive "contains no registered hedge word"; and the site clause,
since prompt v4 clears a statement only when the text reports its site. The frame doc also counts the frame the
literal whole-word hedge rule would have given (diagnostic, never drawn from).
Draw (va-v4 calibration, as va-v3's walk): the frame sorted by stmt_id, shuffled with the calibration seed; POS one
per PMID until 36; NEG walks on, never a POS PMID, each a distinct PMID, per type DIR, ENT, SIGN, SITE until 6 each.
DIR, ENT, SIGN: make_sc_calibration.corrupt (va-v1) on the statement, its quote the kind-1 TEXT; for a source claim,
DIR exchanges enzyme and substrate (not applicable when they are the same entity or the enzyme has none), ENT
replaces the substrate, SIGN does not apply (ACTIVE_FORM has no va-v1 swap). An ENT replacement that one of its own
registered names (guard applied) names in the TEXT does not apply either (skipped, counted). SITE: sites.corrupt_site
(va-v3) for a statement with mechanism.site.
R1-SIGNOR v4 (va-v4 frames[0], draw): admitted SIGNOR statements of store v3 (V1/V2/V3, vb.traversable), fresh PMID,
not a calibration-v4 PMID; sorted by stmt_id, shuffled with the draw seed, at most 2 per PMID, until 100.
Tracked outputs carry ids, enums, counts and short entity names only; item files with text go to work/items/, and
fetched full text to work/p2d/ (gitignored).
"""
import collections
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ft_sentences as ft  # noqa: E402
import items as it  # noqa: E402
import items_v2 as iv  # noqa: E402
import items_v3 as iv3  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import sites as sx  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS = os.path.join(MM, "runs", "P2D")
WORK_P2D = os.path.join(MM, "work", "p2d")
TASK = "statement-check-v4"
JUDGED_FILES = [("P2", "calibration-sc-v1.jsonl"), ("P2", "va-sample-v1.jsonl"),
                ("P2B", "calibration-sc-v2.jsonl"), ("P2B", "va-sample-v2.jsonl"),
                ("P2C", "calibration-sc-v3.jsonl"), ("P2C", "va-sample-v3.jsonl")]
CAL_OUT = os.path.join(RUNS, "calibration-sc-v4.jsonl")
CAL_FRAME = os.path.join(RUNS, "calibration-frame-v4.json")
CAL_ITEMS = os.path.join(it.ITEMS, "sc-calibration-v4.jsonl")  # panel --name sc-calibration-v4
VA_OUT = os.path.join(RUNS, "va-sample-v4.jsonl")
VA_FRAME = os.path.join(RUNS, "va-frame-v4.json")
VA_ITEMS = os.path.join(it.ITEMS, "va-v4.jsonl")  # panel --name va-v4
RENDER_OUT = os.path.join(RUNS, "rendering-v4.jsonl")
PMCID_FILE = os.path.join(WORK_P2D, "pmcids.json")
FULLTEXT_DIR = os.path.join(WORK_P2D, "fulltext")
KIND = {1: "SENTENCE", 2: "FULL_TEXT", 3: "ABSTRACT"}
STMT_RX = re.compile(r'"stmt_id": "(S-[0-9a-f]+)"')
CLAIM_EFFECT = {"up-regulates activity": "more active", "down-regulates activity": "less active"}
CLAIM_MECHANISMS = ("phosphorylation", "dephosphorylation")


# ---------------------------------------------------------------- fresh papers
def judged_pmids(runs_root=os.path.join(MM, "runs")):
    """Every PMID an earlier statement-check panel judged (the six files of P5)."""
    pms = set()
    for run, f in JUDGED_FILES:
        for r in it.read_jsonl(os.path.join(runs_root, run, f)):
            if r.get("pmid"):
                pms.add(str(r["pmid"]))
    return pms


def fresh(pmid, judged):
    return bool(pmid) and str(pmid) not in judged


# ---------------------------------------------------------------- verbs and hedges (va-v4 calibration)
COMPOSITE = {  # the prose entries of va-v4 relation_verbs, encoded here; selftest_p2d checks the registry still says these
    "PHOSPHORYLATES": "phosphorylat (not preceded by de)",
    "EXPRESSION_UP": "a word of INCREASES_AMOUNT together with express, transcri or mRNA",
    "EXPRESSION_DOWN": "a word of DECREASES_AMOUNT together with express, transcri or mRNA",
    "ACTIVE_FORM": "phosphorylat or dephosphorylat, together with a word of ACTIVATES or INHIBITS",
}
EXPRESSION_WORDS = ("express", "transcri", "mRNA")


def stem_at(stem, text):
    """A verb stem at a word start (va-v4 word_rule), case-insensitive."""
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(stem), text or "", re.IGNORECASE) is not None


def whole_word(word, text):
    """A hedge word as a whole word (va-v4 word_rule), case-insensitive."""
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", text or "", re.IGNORECASE) is not None


def phosphorylat(text):
    """'phosphorylat' at a word start, not preceded by de (a hyphenated de- included)."""
    return re.search(r"(?<![A-Za-z0-9])(?<!de-)phosphorylat", text or "", re.IGNORECASE) is not None


def verb_ok(relation, text, verbs):
    """True when the text holds a verb of the relation's family (va-v4 relation_verbs; composite entries as COMPOSITE)."""
    any_of = lambda fam: any(stem_at(s, text) for s in verbs[fam])  # noqa: E731
    if relation == "PHOSPHORYLATES":
        return phosphorylat(text)
    if relation in ("EXPRESSION_UP", "EXPRESSION_DOWN"):
        fam = "INCREASES_AMOUNT" if relation == "EXPRESSION_UP" else "DECREASES_AMOUNT"
        return any_of(fam) and any(stem_at(w, text) for w in EXPRESSION_WORDS)
    if relation == "ACTIVE_FORM":
        return (stem_at("phosphorylat", text) or stem_at("dephosphorylat", text)) and (any_of("ACTIVATES") or any_of("INHIBITS"))
    if relation in verbs and relation not in COMPOSITE:
        return any_of(relation)
    return False


def hedged(text, hedges):
    """A hedge entry at a word start, like a verb stem (brief correction C1); contains every whole-word match."""
    return any(stem_at(h, text) for h in hedges)


def hedged_whole(text, hedges):
    """va-v4 word_rule as written (a hedge word as a whole word): the diagnostic frame only (C1)."""
    return any(whole_word(h, text) for h in hedges)


def site_stated(r, text):
    """va-v2's site clause (C2): True for a statement without a site, else the text names a residue of its type."""
    so = iv3.site_of(r)
    return so is None or iv.residue_named(so[1], text)


def prefilter(row, r, verbs, hedges, hedge_fn):
    """The name-free pre-filter: the hedge-free SENTENCE parts, joined, meet the relation family's verb rule."""
    parts = (row["SENTENCE"] or "").split(" | ")
    free = " | ".join(p for p in parts if not hedge_fn(p, hedges))
    return bool(free) and verb_ok(r["relation"], free, verbs)


# ---------------------------------------------------------------- store
def load_store():
    return iv3.load_store()


def records_by_id(ids, work_dir=iv3.WORK_V3):
    """stmt_id -> record for the wanted ids, from store v3's statements and quarantine files (one scan each)."""
    want, out = set(ids), {}
    for f in ("statements.jsonl", "quarantine.jsonl"):
        if len(out) == len(want):
            break
        with open(os.path.join(work_dir, f), encoding="utf-8") as fh:
            for line in fh:
                m = STMT_RX.search(line)
                if m and m.group(1) in want and m.group(1) not in out:
                    out[m.group(1)] = json.loads(line)
    return out


def is_claim(r, row):
    """A SIGNOR-derived ACTIVE_FORM statement shown as its row's claim (P4)."""
    return (r["relation"] == "ACTIVE_FORM" and r["extraction"].get("tool") == "signor_getdata"
            and (row.get("MECHANISM") or "").strip() in CLAIM_MECHANISMS and (row.get("EFFECT") or "").strip() in CLAIM_EFFECT)


def main_ref(r):
    return r["evidence"]["db_record"]


class Ends:
    """The two entities a statement is judged on, and their SIGNOR names (module docstring)."""

    def __init__(self, recs, idx, ents, rows_by_id):
        self.recs, self.idx, self.ents, self.rows = recs, idx, ents, rows_by_id
        self.main = {}

    def prefetch_main(self, stmts):
        """Load the row's own statement for every source-claim statement (enzyme lookup)."""
        need = set()
        for r in stmts:
            if r["relation"] == "ACTIVE_FORM":
                e = self.idx.get(main_ref(r))
                if e and e.get("stmt_id") and e["stmt_id"] not in self.recs:
                    need.add(e["stmt_id"])
        need -= set(self.main)
        if need:
            self.main.update(records_by_id(need))

    def row_of(self, r):
        return self.rows.get(main_ref(r).split(":", 1)[1]) or {}

    def enzyme(self, r):
        e = self.idx.get(main_ref(r))
        sid = (e or {}).get("stmt_id")
        rec = self.recs.get(sid) or self.main.get(sid)
        eid = (rec or {}).get("subject", {}).get("id")
        return eid if eid and (nm.base_id(eid) in self.ents) else None

    def of(self, r):
        """{claim, a, b, na, nb, effect}: a/b entity ids (a may be None for a claim), na/nb SIGNOR names."""
        row = self.row_of(r)
        if is_claim(r, row):
            return {"claim": True, "a": self.enzyme(r), "b": r["object"]["id"], "na": row.get("ENTITYA"),
                    "nb": row.get("ENTITYB"), "effect": CLAIM_EFFECT[row["EFFECT"].strip()]}
        na, nb = iv3.names_pair(r, row, self.idx)
        return {"claim": False, "a": r["subject"]["id"], "b": r["object"]["id"], "na": na, "nb": nb, "effect": None}


def fam_name(eid, signor_name, ents):
    """The SIGNOR name, passed as a registered name only for a FAMILY end."""
    return signor_name if (ents.get(eid or "") or {}).get("kind") == "FAMILY" else None


# ---------------------------------------------------------------- naming tests
class Namer:
    """Names-in-text tests for one statement's two ends (a None end is named by its SIGNOR name only)."""

    def __init__(self, nmx, ents):
        self.nmx, self.ents = nmx, ents

    def named(self, eid, signor_name, text):
        if eid is None:
            return bool(signor_name) and len(signor_name) >= nm.MIN_LEN and bool(nm.occurrences(signor_name, text))
        return self.nmx.names_in(eid, text, fam_name(eid, signor_name, self.ents))

    def both(self, en, text):
        return self.named(en["a"], en["na"], text) and self.named(en["b"], en["nb"], text)

    def candidates(self, en, texts):
        """Registered names of both ends occurring in any text, unguarded (to batch the guard questions)."""
        out = set()
        for eid, sn in ((en["a"], en["na"]), (en["b"], en["nb"])):
            if eid is not None:
                out |= self.nmx.names_in_text_unguarded(eid, texts, fam_name(eid, sn, self.ents))
        return out

    def finding(self, eid, signor_name, text):
        if eid is None:
            occ = nm.occurrences(signor_name or "", text) if signor_name and len(signor_name) >= nm.MIN_LEN else []
            return {"found": [occ[0][1]] if occ else [], "dropped": [], "shown": occ[0][1] if occ else None, "surviving": len(occ[:1])}
        return self.nmx.find(eid, text, fam_name(eid, signor_name, self.ents))


def kind1_parts(sentence, en, namer):
    return [p for p in (sentence or "").split(" | ") if namer.both(en, p)]


# ---------------------------------------------------------------- STATEMENT (v4)
def display_ends(en, c):
    """(a, SIGNOR name of a, b, SIGNOR name of b) as the item shows them after its corruption c ({} for none):
    DIR exchanges the two ends (a source claim: enzyme and substrate); ENT replaces b (the object or substrate)."""
    a, na, b, nb = en["a"], en["na"], en["b"], en["nb"]
    if c.get("dir") or "subject" in c:
        return b, nb, a, na
    if "object" in c:
        return a, na, c["object"], None
    return a, na, b, nb


def show_end(eid, signor_name, ents, eqs, shown):
    """An end as shown: the entity (the SIGNOR name for an end without one) with its quoted name; a protein state
    as `<protein> ("<name>") phosphorylated at <site>`."""
    if eid is None:
        return (signor_name or "?") + (f' ("{shown}")' if shown else "")
    m = iv.STATE.match(eid)
    if m:
        site = m.group(2) + m.group(3)
        return f"{nm.show_entity(eid, ents, shown)} phosphorylated at {sx.render(site, eqs[site])}"
    return nm.show_entity(eid, ents, shown)


def statement_v4(r, en, c, ents, eqs, shown):
    """The STATEMENT slot (module docstring). c: the corruption ({} for POS); shown: (role, id) -> shown name."""
    a, na, b, nb = display_ends(en, c)
    A = show_end(a, na, ents, eqs, shown.get(("a", a)))
    B = show_end(b, nb, ents, eqs, shown.get(("b", b)))
    if en["claim"]:
        site = iv3.site_of(r)[1]
        return f"{A} modifies {B} at {sx.render(site, eqs[site])}, making {B} {en['effect']}"
    rel = c.get("relation", r["relation"])
    site = c.get("site", (r.get("mechanism") or {}).get("site"))
    rel_s = f"{rel} ({r.get('sign')})" if rel == "ACTIVE_FORM" else rel
    return f"{A} —{rel_s}→ {B}" + (f"; site {sx.render(site, eqs[site])}" if site else "")


def render_names(en, text, namer, c=None):
    """(shown map for statement_v4, per-entity rendering records) for the item's ends after its corruption."""
    a, na, b, nb = display_ends(en, c or {})
    shown, recs = {}, []
    for role, eid, sn in (("a", a, na), ("b", b, nb)):
        f = namer.finding(eid, sn, text)
        shown[(role, eid)] = f["shown"]
        recs.append({"role": ("enzyme" if role == "a" else "substrate") if en["claim"] else ("subject" if role == "a" else "object"),
                     "id": eid, "found": f["found"], "dropped": f["dropped"], "shown": f["shown"]})
    return shown, recs


# ---------------------------------------------------------------- full text (kind 2), cached per article
def _read_json(p, default):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def _write_json(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True)
    os.replace(tmp, p)


class FullText:
    """PMCIDs (work/p2d/pmcids.json) and article paragraphs (work/p2d/fulltext/<PMCID>.json), fetched once."""

    def __init__(self):
        self.pmcid = _read_json(PMCID_FILE, {})
        self.paras = {}
        self.stats = collections.Counter()

    def prefetch(self, pmids):
        todo = sorted({str(p) for p in pmids} - set(self.pmcid), key=int)
        if todo:
            got = ft.pmc_ids(todo, self.stats)
            for p in todo:
                if p in got:
                    self.pmcid[p] = got[p]
            _write_json(PMCID_FILE, self.pmcid)
        need = sorted({self.pmcid.get(str(p)) for p in pmids if self.pmcid.get(str(p))} - set(self.paras))
        miss = [x for x in need if not os.path.exists(os.path.join(FULLTEXT_DIR, x + ".json"))]
        if miss:
            got = ft.pmc_paragraphs(miss, self.stats)
            for x in miss:
                if x in got:
                    _write_json(os.path.join(FULLTEXT_DIR, x + ".json"), {"paragraphs": got[x]})
        for x in need:
            p = os.path.join(FULLTEXT_DIR, x + ".json")
            self.paras[x] = _read_json(p, {}).get("paragraphs") if os.path.exists(p) else "UNFETCHED"

    def of(self, pmid):
        """(PMCID or None, paragraphs or None, reason when no body)."""
        pmc = self.pmcid.get(str(pmid))
        if str(pmid) not in self.pmcid:
            return None, None, "PUBMED_UNANSWERED"
        if not pmc:
            return None, None, "NO_PMCID"
        paras = self.paras.get(pmc)
        if paras == "UNFETCHED" or pmc not in self.paras:
            return pmc, None, "PMC_UNANSWERED"
        if not paras:
            return pmc, None, "NO_OA_BODY"
        return pmc, paras, None


# ---------------------------------------------------------------- calibration v4
def build_calibration(rows, recs, idx, ents, titles, judged, nmx, va=None):
    """(run rows, item rows, frame doc) for calibration v4 (module docstring); each run row carries its rendering
    record (`rendering`)."""
    import make_sc_calibration as mk
    va = va or load_registry("va-v4.json")
    cal = va["calibration"]
    verbs, hedges = cal["relation_verbs"], cal["hedge_words"]
    by_id = {r["SIGNOR_ID"]: r for r in rows}
    per_pm = collections.Counter(r["PMID"].strip() for r in rows)
    info = collections.OrderedDict()
    info["rows"] = len(rows)
    s1 = [r for r in rows if r["PMID"].strip().isdigit() and per_pm[r["PMID"].strip()] <= 3]
    info["1_pmid_at_most_3_rows"] = len(s1)
    s2 = []
    for row in s1:
        for ref in ("signor:" + row["SIGNOR_ID"], "signor:" + row["SIGNOR_ID"] + ":ACTIVE_FORM"):
            e = idx.get(ref)
            if e and e["state"] == "ADMITTED" and e["stmt_id"] in recs:
                s2.append((row, recs[e["stmt_id"]]))
    info["2_statement_admitted"] = len(s2)
    s3 = [(row, r) for row, r in s2 if fresh(r["evidence"].get("pmid"), judged)]
    info["3_fresh_pmid"] = len(s3)
    s4 = [(row, r) for row, r in s3 if r["evidence"].get("verification") == "V3"]
    info["4_V3"] = len(s4)
    s5w = [(row, r) for row, r in s4 if prefilter(row, r, verbs, hedges, hedged_whole)]  # superset: diagnostic path
    s5 = {r["stmt_id"] for row, r in s5w if prefilter(row, r, verbs, hedges, hedged)}
    info["5_prefilter_hedge_free_parts_verb"] = len(s5)
    ends = Ends(recs, idx, ents, by_id)
    ends.prefetch_main([r for _, r in s5w])
    namer = Namer(nmx, ents)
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
    frame6w, no_enzyme = [], 0
    for row, r, en in cand:
        if r["stmt_id"] in s5 and en["claim"] and en["a"] is None:
            no_enzyme += 1
        both = kind1_parts(row["SENTENCE"], en, namer)
        if not both:
            continue
        frame6w.append({"r": r, "row": row, "en": en, "text": " | ".join(both), "parts": len(both)})
    frame = [f for f in frame6w if f["r"]["stmt_id"] in s5]
    info["6_kind1"] = len(frame)
    frame = [f for f in frame if verb_ok(f["r"]["relation"], f["text"], verbs) and not hedged(f["text"], hedges)]
    info["7_kind1_text_verb_no_hedge"] = len(frame)
    frame = [f for f in frame if site_stated(f["r"], f["text"])]
    info["8_site_named"] = len(frame)
    info["frame_distinct_pmids"] = len({f["r"]["evidence"]["pmid"] for f in frame})
    info["frame_source_claims"] = sum(1 for f in frame if f["en"]["claim"])
    info["claims_without_enzyme_entity_at_step5"] = no_enzyme
    lit = [f for f in frame6w if verb_ok(f["r"]["relation"], f["text"], verbs) and not hedged_whole(f["text"], hedges)]
    info["diagnostic_frame_literal_whole_word_hedges"] = {"7_verb_no_whole_word_hedge": len(lit),
                                                          "8_site_named": sum(1 for f in lit if site_stated(f["r"], f["text"]))}
    frame.sort(key=lambda f: f["r"]["stmt_id"])
    order = list(frame)
    random.Random(cal["seed"]).shuffle(order)
    book = iv3.SiteBook(ents, by_id)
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
    neg, skipped = [], collections.Counter()
    for ctype in cal["types"]:
        n = 0
        for f in rest:
            if n == cal["neg_per_type"]:
                break
            r, en = f["r"], f["en"]
            if r["evidence"]["pmid"] in used:
                continue
            extra = {}
            if ctype == "SITE":
                eq = book.of(r)
                if eq is None or (r.get("mechanism") or {}).get("site") is None or not book.drawable(r):
                    continue
                got = book.sx.corrupt_site(eq, iv3.symbol_of(eq["protein"], ents), f["text"], cal["seed"], r["stmt_id"])
                if got is None:
                    continue
                cc, extra = {"site": got[0]}, {got[0]: got[1]}
            elif en["claim"]:
                if ctype == "DIR":
                    if en["a"] is None or nm.base_id(en["a"]) == nm.base_id(en["b"]):
                        continue
                    cc = {"dir": True}
                elif ctype == "ENT":
                    view = dict(r, evidence=dict(r["evidence"], quote=f["text"]))
                    cc = mk.corrupt(view, "ENT", cal["seed"], ents)
                else:
                    cc = None  # SIGN: ACTIVE_FORM has no va-v1 swap
                if cc is None or not book.drawable(r):
                    continue
            else:
                view = dict(r, evidence=dict(r["evidence"], quote=f["text"]))
                cc = mk.corrupt(view, ctype, cal["seed"], ents)
                if cc is None or not book.drawable(r):
                    continue
            if ctype == "ENT" and namer.named(cc["object"], None, f["text"]):
                skipped["ENT_REPLACEMENT_NAMED_IN_TEXT"] += 1
                continue
            neg.append((f, ctype, cc, extra))
            used.add(r["evidence"]["pmid"])
            n += 1
    out_rows, item_rows = [], []
    for f, ctype, cc, extra in [(f, None, {}, {}) for f in pos] + neg:
        r, en = f["r"], f["en"]
        label = "POS" if ctype is None else "NEG"
        iid = it.item_id(r["stmt_id"], ctype)
        eqs = dict(iv3.site_map(r, book), **extra)
        shown, erecs = render_names(en, f["text"], namer, cc)
        site = iv3.site_of(r)
        site_named = iv.residue_named(site[1], f["text"]) if site else None
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": label, "type": ctype, "corrupted": cc or None, "relation": r["relation"],
                         "source_claim": en["claim"], "text_slot": KIND[1], "text_slot_kind": 1,
                         "signor_id": f["row"]["SIGNOR_ID"], "site_named_in_text": site_named,
                         "rendering": {"item_id": iid, "frame": "CALIBRATION", "text_slot": KIND[1], "text_slot_kind": 1,
                                       "sentence_count": f["parts"], "source_claim": en["claim"], "entities": erecs,
                                       "kind3_reason": None, "firewall_sentences_dropped": 0}})
        item_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "label": label,
                          "type": ctype, "task": TASK,
                          "slots": {"TITLE": titles.get(r["evidence"]["pmid"], ""), "TEXT": f["text"],
                                    "STATEMENT": statement_v4(r, en, cc, ents, eqs, shown)}})
    out_rows.sort(key=lambda x: x["item_id"])
    item_rows.sort(key=lambda x: x["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    by_type = {t: sum(1 for x in neg if x[1] == t) for t in cal["types"]}
    pms = {x["pmid"] for x in out_rows}
    pos_rows = [x for x in out_rows if x["label"] == "POS"]
    info.update({
        "pos": len(pos), "neg": len(neg), "neg_by_type": by_type, "distinct_pmids_drawn": len(pms),
        "minimum_distinct_pmids": cal["minimum_distinct_pmids"],
        "pos_source_claims": sum(1 for x in pos_rows if x["source_claim"]),
        "pos_with_site": sum(1 for x in pos_rows if x["site_named_in_text"] is not None),
        "pos_site_not_named_in_text": sum(1 for x in pos_rows if x["site_named_in_text"] is False),
        "neg_skipped": dict(sorted(skipped.items())),
        "site_unverified_skipped": len(book.unverified),
        "site_unverified_by_reason": dict(sorted(collections.Counter(book.unverified.values()).items())),
        "site_searches_failed": len(book.sx.failed),
        "name_lookups_failed": len(nmx.failed),
        "state": "UNDERPOWERED" if (len(pos) < cal["pos"] or any(v < cal["neg_per_type"] for v in by_type.values())
                                    or len(pms) < cal["minimum_distinct_pmids"]) else "AS_REGISTERED"})
    doc = {"schema": "mechmap/p2d/calibration-frame/v4", "registry": "va-v4.json", "steps": dict(info),
           "site_unverified_stmt_ids": sorted(book.unverified)}
    return out_rows, item_rows, doc


# ---------------------------------------------------------------- R1-SIGNOR v4
def text_slot(row, en, namer, ftx, fw, pm, title, abstract):
    """(TEXT, kind, sentence count, kind-3 reason, firewall sentences dropped): va-v4 text_slot order."""
    both = kind1_parts(row.get("SENTENCE"), en, namer)
    if both:
        return " | ".join(both), 1, len(both), None, 0
    _pmc, paras, why = ftx.of(pm)
    if paras:
        kept, nfw = ft.select(paras, lambda s: namer.both(en, s), lambda s: bool(fw.hits(s)))
        if kept:
            return " | ".join(kept), 2, len(kept), None, nfw
        return f"{title or ''} {abstract or ''}".strip(), 3, 0, "NO_SENTENCE_NAMES_BOTH", nfw
    return f"{title or ''} {abstract or ''}".strip(), 3, 0, why, 0


def build_va(rows, recs, idx, ents, titles, abstracts, judged, cal_rows, nmx, ftx, va=None):
    """(run rows, item rows, frame doc) for the R1-SIGNOR v4 sample (module docstring); each run row carries its
    rendering record (`rendering`)."""
    import vb
    va = va or load_registry("va-v4.json")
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
    info["3_not_calibration_v4_pmid"] = len(pop)
    info["frame_distinct_pmids"] = len({r["evidence"].get("pmid") for r in pop})
    order = list(pop)
    random.Random(va["draw"]["seed"]).shuffle(order)
    book = iv3.SiteBook(ents, by_id)
    per_pm, take = {}, []
    for r in order:
        if len(take) == fr["n"]:
            break
        pm = r["evidence"].get("pmid")
        if per_pm.get(pm, 0) >= 2 or not book.drawable(r):
            continue
        per_pm[pm] = per_pm.get(pm, 0) + 1
        take.append(r)
    ends = Ends(recs, idx, ents, by_id)
    ends.prefetch_main(take)
    namer = Namer(nmx, ents)
    ens = {r["stmt_id"]: ends.of(r) for r in take}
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
    for r in take:
        gnames |= namer.candidates(ens[r["stmt_id"]], (ends.row_of(r).get("SENTENCE") or "").split(" | "))
    nmx.prefetch_guard(gnames)
    need_ft = [r["evidence"].get("pmid") for r in take
               if not kind1_parts(ends.row_of(r).get("SENTENCE"), ens[r["stmt_id"]], namer)]
    ftx.prefetch(need_ft)
    gnames = set()
    for r in take:
        _p, paras, _w = ftx.of(r["evidence"].get("pmid"))
        if paras and r["evidence"].get("pmid") in need_ft:
            sents = [s for para in paras for s in ft.split_sentences(para)]
            gnames |= namer.candidates(ens[r["stmt_id"]], sents)
    nmx.prefetch_guard(gnames)
    fw = Firewall()
    out_rows, item_rows, kinds = [], [], collections.Counter()
    for r in take:
        pm = r["evidence"].get("pmid")
        row, en = ends.row_of(r), ens[r["stmt_id"]]
        ab = abstracts.get(pm) or {}
        text, kind, nsent, why, nfw = text_slot(row, en, namer, ftx, fw, pm, ab.get("title") or titles.get(pm, ""),
                                                ab.get("abstract", ""))
        kinds[KIND[kind]] += 1
        iid = it.item_id(r["stmt_id"])
        shown, erecs = render_names(en, text, namer)
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "frame": "R1-SIGNOR", "route": "R1",
                         "verification": r["evidence"]["verification"], "scope": r["context"]["scope"],
                         "species": r["context"]["species"], "relation": r["relation"], "source_api": None,
                         "source_claim": en["claim"], "text_slot": KIND[kind], "text_slot_kind": kind,
                         "signor_id": row.get("SIGNOR_ID"),
                         "rendering": {"item_id": iid, "frame": "R1-SIGNOR", "text_slot": KIND[kind], "text_slot_kind": kind,
                                       "sentence_count": nsent, "source_claim": en["claim"], "entities": erecs,
                                       "kind3_reason": why, "firewall_sentences_dropped": nfw}})
        item_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "frame": "R1-SIGNOR", "task": TASK,
                          "slots": {"TITLE": titles.get(pm, ""), "TEXT": text,
                                    "STATEMENT": statement_v4(r, en, {}, ents, iv3.site_map(r, book), shown)}})
    out_rows.sort(key=lambda x: x["item_id"])
    item_rows.sort(key=lambda x: x["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    info.update({"n": fr["n"], "drawn": len(take), "text_slot": dict(sorted(kinds.items())),
                 "source_claims": sum(1 for x in out_rows if x["source_claim"]),
                 "kind3_reasons": dict(sorted(collections.Counter(x["rendering"]["kind3_reason"] for x in out_rows
                                                             if x["rendering"]["kind3_reason"]).items())),
                 "fulltext_requests_failed": dict(sorted((k, v) for k, v in ftx.stats.items())),
                 "site_unverified_skipped": len(book.unverified),
                 "site_unverified_by_reason": dict(sorted(collections.Counter(book.unverified.values()).items())),
                 "site_searches_failed": len(book.sx.failed),
                 "name_lookups_failed": len(nmx.failed)})
    doc = {"schema": "mechmap/p2d/va-frame/v4", "registry": "va-v4.json", "frames": {"R1-SIGNOR": dict(info)},
           "site_unverified_stmt_ids": sorted(book.unverified)}
    return out_rows, item_rows, doc


# ---------------------------------------------------------------- the rendering record
def rendering_rows(cal_rows, va_rows):
    """runs/P2D/rendering-v4.jsonl: one row per item (the run rows' `rendering`), calibration first, then
    R1-SIGNOR, each in item-id order."""
    return [x["rendering"] for x in cal_rows] + [x["rendering"] for x in va_rows]


def doc_text(doc):
    return iv3.doc_text(doc)


check_files = iv3.check_files
write_files = iv3.write_files
