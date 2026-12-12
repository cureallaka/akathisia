"""The R3b store (HANDOFF-2026-10-06d P3 pre-store and P6, T2/T4; registry/r3-resolution-v2.json, r3-readouts-v2.json).
No model call and no new reading: P3a's extraction (runs/P3A/extract/status.jsonl, work/p3a/extract/<pmid>.json) goes
through P3a's builder checks (tools/r3_store.py, imported, unchanged) with two changes:
- names: tools/r3b_resolve.py (v1 pools first; v2 only on what v1 left UNRESOLVED), with the paper's abbreviations
  (Schwartz and Hearst over the title and abstract of work/items/r3-extract.jsonl). A NEURON_AT_REGION population
  takes its region as its place; a stated place that differs from it makes the place AMBIGUOUS. A TAN with no stated
  place is placed in striatum.
- readouts: a BEHAVIOUR_MEASURE object is first matched as P3a matched it (the v1 CLEARED phrases); only when that
  finds no phrase (NO_PHRASE) is the phrase, after the abbreviation rule, normalised (readout_norm: lower case;
  hyphens and underscores to spaces; whitespace collapsed; behaviour -> behavior, travelled -> traveled; a trailing
  one-token parenthetical removed; a trailing plural s on the last word removed unless it ends in ss, us or is) and
  looked up by exact equality:
    pre   (P3): no v2 table; the statement is quarantined UNMAPPED_READOUT (NO_PHRASE) as P3a would, and the other
          checks are run with a probe construct: `candidate` is the normalised phrase when every other check passes
          (the readout is the only failing check), else null with `probe_reason` the first other failing check;
    build (P6): the cleared table runs/P3B/readouts-v2-cleared.json (v1 phrases SAME_DIRECTION, entered pairs with their
          direction; AMBIGUOUS phrases unused). SAME_DIRECTION: INCREASES_AMOUNT -> CONTRIBUTES_TO (+1), DECREASES_AMOUNT
          -> INHIBITS (-1); OPPOSITE_DIRECTION: INCREASES_AMOUNT -> INHIBITS (-1), DECREASES_AMOUNT -> CONTRIBUTES_TO (+1).
Every other check is P3a's (copied unchanged into Builder2.record below, after the readout step). A census looks up
every mention of every well-formed, quote-valid statement once (subject and object names, places), so every
v1-UNRESOLVED mention is looked up and counted by kind, outcome, lookup and unresolved class.
Outputs:
  pre:   work/store-r3b-pre/statements.jsonl, quarantine.jsonl (reason, cause, candidate, probe_reason, statement),
         census.json (counts only); nothing tracked.
  build: work/store-r3b/statements.jsonl, quarantine.jsonl, mentions.jsonl (names as written, for the rendering);
         store/r3b/statements-b.jsonl (projection as store/r3), entities.jsonl, quarantine-counts.json (by reason, by
         unresolved class, the census), manifest.json (tool hashes, registry files, the ChEMBL release). No wall-clock.

    py -B discovery/mechmap/tools/r3b_store.py tables [--fetch] [--check]   # runs/P3B/tables-check.json (P2)
    py -B discovery/mechmap/tools/r3b_store.py pre [--fetch]                # the pre-store (P3)
    py -B discovery/mechmap/tools/r3b_store.py build [--fetch]              # store r3b (P6)
    py -B discovery/mechmap/tools/r3b_store.py --check                      # rebuild offline to a temp dir, compare
    py -B discovery/mechmap/tools/r3b_store.py carry                        # every store/r3 statement carried over
"""
import collections
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import famplex  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3b  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3B = os.path.join(MM, "runs", "P3B")
WORK_P3B = os.path.join(MM, "work", "p3b")
WORK_PRE = os.path.join(MM, "work", "store-r3b-pre")
WORK_R3B = os.path.join(MM, "work", "store-r3b")
STORE_R3B = os.path.join(MM, "store", "r3b")
TABLES_CHECK = rb.TABLES_CHECK
CLEARED_V2 = os.path.join(RUNS_P3B, "readouts-v2-cleared.json")
EXTRACT_ITEMS = os.path.join(MM, "work", "items", "r3-extract.jsonl")
WORK_FILES = ["statements.jsonl", "quarantine.jsonl", "mentions.jsonl"]
STORE_FILES = ["statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json"]
TOOLS = rs.TOOLS + ["r3b_store.py", "r3b_resolve.py", "net_p3b.py", "famplex.py"]
REGISTRY = ["r3-slice-v1.json", "r3-readouts-v1.json", "r3-readouts-v2.json", "r3-resolution-v2.json", "vocab-v3.json",
            "mappings-v2.json", "r2-admission-v1.json", "seeds-v1.json", "drug-universe-v1.json"]
PROBE = "construct:locomotor-hyperactivity"   # any registered construct: it only lets the other checks run (pre)


# ---------------------------------------------------------------- readouts (r3-readouts-v2 matching)
def readout_norm(s):
    t = unicodedata.normalize("NFKC", str(s or "")).lower()
    t = re.sub(r"[\-_‐-―]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\bbehaviour", "behavior", t)
    t = re.sub(r"\btravelled\b", "traveled", t)
    t = re.sub(r"\s+\([^()\s]{1,12}\)$", "", t).strip()
    w = t.split(" ")
    if w and len(w[-1]) > 2 and w[-1].endswith("s") and not re.search(r"(ss|us|is)$", w[-1]):
        w[-1] = w[-1][:-1]
    return " ".join(w)


def signed(rel, direction):
    up = rel == "INCREASES_AMOUNT"
    if direction == "SAME_DIRECTION":
        return ("CONTRIBUTES_TO", "+1") if up else ("INHIBITS", "-1")
    return ("INHIBITS", "-1") if up else ("CONTRIBUTES_TO", "+1")


def readouts_v2(doc):
    """normalised phrase -> (construct, direction) from readouts-v2-cleared.json; a key reaching two constructs or
    two directions is left out."""
    out, bad = {}, set()
    for row in doc["table"]:
        k = readout_norm(row["phrase"])
        v = (row["construct"], row["direction"])
        if k in out and out[k] != v:
            bad.add(k)
        out.setdefault(k, v)
    return {k: v for k, v in out.items() if k not in bad}


# ---------------------------------------------------------------- the builder
class Builder2(rs.Builder):
    """P3a's Builder with resolution v2 and the v2 readout step (module docstring)."""

    def __init__(self, pools, res2, p10, mode, readouts2=None):
        super().__init__(pools, p10, None)
        self.res2, self.mode, self.readouts2 = res2, mode, readouts2 or {}
        self.pmid, self.abbrevs = None, {}
        self.detail = collections.Counter()   # (kind, state, via, class) per mention resolved
        self.implied = {}
        self.names = {}

    def start(self, pmid, abbrevs):
        self.pmid, self.abbrevs = pmid, abbrevs

    def _resolve(self, e, role):
        if e["kind"] == "BEHAVIOUR_MEASURE":
            raise rs.Q("UNMAPPED_READOUT")
        o = self.res2.resolve(e["name"], e["kind"], self.abbrevs, ctx=self.pmid)
        self.mentions[(e["kind"], o.state)] += 1
        self.detail[(e["kind"], o.state, o.via or "-", o.cls or "-")] += 1
        if o.state != "RESOLVED":
            raise rs.Q(f"{o.state}_{role}")
        self.implied[role] = (o.place, o.via) if o.place else None
        self.names[role] = e["name"]
        return o.id

    def _place(self, e, role):
        p = e.get("place")
        implied = self.implied.pop(role, None)
        if p in (None, "") or not str(p).strip():
            return implied[0] if implied else None
        o = self.res2.place(str(p), self.abbrevs, ctx=self.pmid)
        self.mentions[("PLACE", o.state)] += 1
        self.detail[("PLACE", o.state, o.via or "-", o.cls or "-")] += 1
        if o.state != "RESOLVED":
            raise rs.Q(f"{o.state}_{role}_PLACE")
        if implied and implied[1] == "NEURON_AT_REGION" and o.id != implied[0]:
            raise rs.Q(f"AMBIGUOUS_{role}_PLACE")
        self.names[role + "_PLACE"] = str(p)
        return o.id

    def record(self, s, pmid, pub, mesh, pclass):
        """rs.Builder.record with the v2 readout step; raises rs.Q (with .cause, .candidate, .probe_reason for a
        readout) or returns the full record."""
        self.names = {}
        rel = s["relation"]
        subj, obj = s["subject"], s["object"]
        sign = rs.VOCAB["relations"][rel]["sign"] if rel != "ACTIVE_FORM" else "UNKNOWN"
        if subj["kind"] == "BEHAVIOUR_MEASURE":
            self.unmapped_readouts["AS_SUBJECT"] += 1
            raise _rq("AS_SUBJECT")
        construct, candidate = None, None
        if obj["kind"] == "BEHAVIOUR_MEASURE":
            o = self.pools.readout(obj["name"])
            if rel not in rs.READOUT_RELATIONS:
                self.unmapped_readouts["RELATION"] += 1
                raise _rq("RELATION")
            if o.state == "RESOLVED":
                construct = o.id
                rel, sign = rs.READOUT_RELATIONS[rel]
            elif len(o.cands) > 1:
                self.unmapped_readouts["TWO_CONSTRUCTS"] += 1
                raise _rq("TWO_CONSTRUCTS")
            else:
                phrase = readout_norm(rb.expand(obj["name"], self.abbrevs))
                if self.mode == "build":
                    hit = self.readouts2.get(phrase)
                    if hit is None:
                        self.unmapped_readouts["NO_PHRASE"] += 1
                        raise _rq("NO_PHRASE", phrase=phrase)
                    construct = hit[0]
                    rel, sign = signed(rel, hit[1])
                    self.names["READOUT"] = obj["name"]
                else:
                    self.unmapped_readouts["NO_PHRASE"] += 1
                    candidate = phrase
                    construct = PROBE
                    rel, sign = rs.READOUT_RELATIONS[rel]
        try:
            r = self._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        except rs.Q as q:
            if candidate is not None:
                raise _rq("NO_PHRASE", phrase=candidate, probe_reason=q.reason)
            raise
        if candidate is not None:
            raise _rq("NO_PHRASE", phrase=candidate, candidate=candidate)
        return r

    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        """rs.Builder.record from the subject end on (unchanged)."""
        s_id, _s_site, s_place = self._end(subj, "SUBJECT", rel)
        if construct:
            o_id, mech_site, o_place = construct, None, None
        else:
            o_id, mech_site, o_place = self._end(obj, "OBJECT", rel)
        state = s["state"]
        reg = rs.regimen_of(s.get("regimen"))
        if state in ("GENERIC", "NAIVE"):
            reg = None
        elif reg is None:
            raise rs.Q("STATE_WITHOUT_REGIMEN")
        places = [p for p in (s_place, o_place) if p]
        regions = sorted({p for p in places if p.startswith("UBERON:")})
        cells = sorted({p for p in places if p.startswith("CL:")})
        system = s.get("system") if s.get("system") in rs.SYSTEMS else "NOT_STATED"
        claim = s["claim_type"]
        r = {
            "subject": {"id": s_id}, "relation": rel, "object": {"id": o_id}, "sign": sign,
            "mechanism": {"via": None, "site": mech_site},
            "context": {"species": passb.tag_species(mesh, self.p10), "system": system, "preparation": None,
                        "region": regions[0] if len(regions) == 1 else None,
                        "cell_population": cells[0] if len(cells) == 1 else None, "compartment": None,
                        "scope": passb.tag_scope(mesh, self.p10)},
            "system_state": {"state": state, "regimen": reg},
            "timescale": {"onset": "UNKNOWN", "reversal": rs.reversal_class(s.get("reversal"))},
            "quant": None, "polarity": s["polarity"],
            "evidence": {"pmid": pmid, "published": pub, "quote": s["quote"], "locus": "ABSTRACT", "verification": "V1"},
            "extraction": {"route": "R3", "tool": "r3_extract", "tool_version": "r3-extract-v1", "run_id": "P3A"},
            "panel": {"state": "NOT_JUDGED", "registration": None},
            "labels": {"tier": (pclass or {}).get("tier"), "source_class": (pclass or {}).get("source_class"),
                       "epistemic": "SPECULATIVE" if claim == "PROPOSAL" else "OBSERVED", "provenance": "DIRECT",
                       "claim_type": claim, "model_system": None},
            "side": "B",
        }
        r["stmt_id"] = stmt_id(r)
        errs = validate_v3.check(r)
        if errs:
            raise rs.Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r


def _rq(cause, phrase=None, candidate=None, probe_reason=None):
    q = rs.Q("UNMAPPED_READOUT")
    q.cause, q.phrase, q.candidate, q.probe_reason = cause, phrase, candidate, probe_reason
    return q


# ---------------------------------------------------------------- inputs
def seed_names_files():
    """work/p3b/guard-names.json and uniprot-names.json start as copies of P3a's (the v1 lookups read the same
    answers); P3b adds to its own copies only."""
    os.makedirs(WORK_P3B, exist_ok=True)
    for n in ("guard-names.json", "uniprot-names.json"):
        dst, src = os.path.join(WORK_P3B, n), os.path.join(rs.WORK_P3A, n)
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copyfile(src, dst)


def paper_abbreviations(path=EXTRACT_ITEMS):
    out = {}
    for row in rs.read_jsonl(path):
        out[row["pmid"]] = rb.abbreviations(row.get("title") or "", row.get("abstract") or "")
    return out


def load_context(online):
    """Everything a build needs (net under profile P3B; offline unless online)."""
    import store
    net_p3b.install()
    net.set_offline(not online)
    sel = rs.read_json(os.path.join(rs.RUNS, "selection.json"))
    status = {r["pmid"]: r for r in rs.read_jsonl(os.path.join(rs.RUNS, "extract", "status.jsonl"))}
    pmids = list(sel["selected_for_extraction"])
    kept = [p for q in sel["order"] for p in sel["queries"][q]["pmids"]]
    recs = passb.pubmed_records(kept, {})
    pc = store.pubclass({p: recs[p] for p in pmids if p in recs})
    ents = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    seed_names_files()
    nmx = nm.Names(ents, guard_file=os.path.join(WORK_P3B, "guard-names.json"),
                   uniprot_file=os.path.join(WORK_P3B, "uniprot-names.json"))
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    pools = rs.load_pools(nmx, ents, rs.cleared_readouts(), ok_ids)
    answers = {}
    for p in pmids:
        if (status.get(p) or {}).get("status") == "OK":
            answers[p] = (rs.read_json(os.path.join(rs.EXTRACT_DIR, p + ".json")) or {}).get("statements") or []
    p10 = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))["p10"]
    return {"sel": sel, "status": status, "pmids": pmids, "recs": recs, "pc": pc, "ents": ents, "nmx": nmx,
            "ok_ids": ok_ids, "pools": pools, "answers": answers, "p10": p10, "abbrevs": paper_abbreviations()}


def resolver(ctx, check=None, web=None):
    check = check or rs.read_json(TABLES_CHECK)
    if check is None:
        raise FileNotFoundError("runs/P3B/tables-check.json (T2 s1) is missing")
    t = rb.tables_for(check)
    return rb.Resolver2(ctx["pools"], t, web or rb.Web()), check


# ---------------------------------------------------------------- the census (every mention looked up once)
def valid_statements(ctx):
    """[(pmid, index, statement, record)] of well-formed, quote-valid statements, in PMID then answer order, and the
    dropped counts."""
    out, dropped, n = [], collections.Counter(), 0
    for p in ctx["pmids"]:
        rec = ctx["recs"].get(p) or {}
        for i, s in enumerate(ctx["answers"].get(p, [])):
            n += 1
            if not rs.well_formed(s):
                dropped["EXTRACTION_MALFORMED"] += 1
                continue
            if not rs.quote_ok(s["quote"], rec.get("title"), rec.get("abstract")):
                dropped["EXTRACTION_QUOTE_INVALID"] += 1
                continue
            out.append((p, i, s, rec))
    return out, dropped, n


def census(ctx, res2, stmts):
    """Counts over distinct mentions (pmid, kind, name as written): outcome, deciding lookup, unresolved class."""
    seen = {}
    for p, _i, s, _rec in stmts:
        ab = ctx["abbrevs"].get(p, {})
        for end in (s["subject"], s["object"]):
            if end["kind"] != "BEHAVIOUR_MEASURE":
                k = (p, end["kind"], end["name"])
                if k not in seen:
                    seen[k] = res2.resolve(end["name"], end["kind"], ab, ctx=p)
            pl = end.get("place")
            if pl not in (None, "") and str(pl).strip():
                k = (p, "PLACE", str(pl))
                if k not in seen:
                    seen[k] = res2.place(str(pl), ab, ctx=p)
    c = collections.Counter()
    for (_p, kind, _n), o in seen.items():
        v1 = "V1" if o.via == "V1" else "V2"
        c[(kind, o.state, v1, o.via or "-", o.cls or "-")] += 1
    rows = [{"kind": k, "state": st, "stage": v1, "via": via, "class": cls, "mentions": n}
            for (k, st, v1, via, cls), n in sorted(c.items())]
    v1_unres = sum(r["mentions"] for r in rows if r["stage"] == "V2")
    newly = collections.Counter((r["kind"], r["via"]) for r in rows if r["stage"] == "V2" and r["state"] == "RESOLVED"
                                for _ in range(r["mentions"]))
    still = collections.Counter((r["kind"], r["class"]) for r in rows if r["stage"] == "V2" and r["state"] == "UNRESOLVED"
                                for _ in range(r["mentions"]))
    amb = collections.Counter(r["kind"] for r in rows if r["stage"] == "V2" and r["state"] == "AMBIGUOUS"
                              for _ in range(r["mentions"]))
    return {"unit": "distinct (pmid, kind, name as written) mentions of well-formed, quote-valid statements",
            "mentions": len(seen), "v1_unresolved_looked_up": v1_unres, "rows": rows,
            "newly_resolved_by_kind_and_lookup": {f"{k}:{v}": n for (k, v), n in sorted(newly.items())},
            "newly_ambiguous_by_kind": dict(sorted(amb.items())),
            "still_unresolved_by_kind_and_class": {f"{k}:{c_}": n for (k, c_), n in sorted(still.items())}}


# ---------------------------------------------------------------- tables (P2)
def tables(online, check_only=False):
    ctx = load_context(online)
    web = rb.Web()
    reg = load_registry("r3-resolution-v2.json")
    try:
        doc = rb.verify_tables(reg, web, ctx["pools"], famplex.FamPlex())
    finally:
        ctx["nmx"].save()
    txt = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if check_only:
        ok = os.path.exists(TABLES_CHECK) and open(TABLES_CHECK, encoding="utf-8").read().replace("\r\n", "\n") == txt
        print("tables-check --check: " + ("OK" if ok else "STALE"))
        return 0 if ok else 1
    os.makedirs(RUNS_P3B, exist_ok=True)
    with open(TABLES_CHECK, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print(json.dumps(doc["counts"]))
    print("chembl", json.dumps(doc["chembl"]), "requests", net_p3b.counts())
    return 0


# ---------------------------------------------------------------- the build
def run(mode, online=False, work_dir=None, store_dir=STORE_R3B):
    import store
    ctx = load_context(online)
    res2, check = resolver(ctx)
    readouts2 = None
    if mode == "build":
        doc = rs.read_json(CLEARED_V2)
        if doc is None:
            raise FileNotFoundError("runs/P3B/readouts-v2-cleared.json (T4 s2) is missing")
        readouts2 = readouts_v2(doc)
    work_dir = work_dir or (WORK_PRE if mode == "pre" else WORK_R3B)
    b = Builder2(ctx["pools"], res2, ctx["p10"], mode, readouts2)
    try:
        stmts, dropped, n_extracted = valid_statements(ctx)
        cen = census(ctx, res2, stmts)
        admitted, quarantine, mentions = {}, [], {}
        for p, i, s, rec in stmts:
            b.start(p, ctx["abbrevs"].get(p, {}))
            try:
                r = b.record(s, p, rec.get("published"), rec.get("mesh") or [], ctx["pc"].get(p))
            except rs.Q as q:
                row = {"pmid": p, "index": i, "reason": q.reason, "statement": s}
                if q.reason == "UNMAPPED_READOUT":
                    row.update({"cause": getattr(q, "cause", None), "phrase": getattr(q, "phrase", None),
                                "candidate": getattr(q, "candidate", None), "probe_reason": getattr(q, "probe_reason", None)})
                quarantine.append(row)
                continue
            if r["stmt_id"] in admitted:
                dropped["DUPLICATE"] += 1
                continue
            admitted[r["stmt_id"]] = r
            mentions[r["stmt_id"]] = {"stmt_id": r["stmt_id"], "pmid": p, "names": dict(sorted(b.names.items()))}
    finally:
        ctx["nmx"].save()
    rows = sorted(admitted.values(), key=lambda r: r["stmt_id"])
    os.makedirs(work_dir, exist_ok=True)
    store.write_jsonl(os.path.join(work_dir, "statements.jsonl"), rows)
    store.write_jsonl(os.path.join(work_dir, "quarantine.jsonl"), quarantine)
    qreasons = collections.Counter(q["reason"] for q in quarantine)
    qcauses = collections.Counter(q.get("cause") for q in quarantine if q["reason"] == "UNMAPPED_READOUT")
    qc = {"dropped": dict(sorted(dropped.items())), "quarantined": dict(sorted(qreasons.items())),
          "quarantined_total": len(quarantine), "unmapped_readouts_by_cause": dict(sorted(qcauses.items())),
          "mentions_by_kind_and_outcome": {f"{k}:{o}": v for (k, o), v in sorted(b.mentions.items())},
          "mentions_by_kind_outcome_lookup_class": {f"{k}:{o}:{v}:{c}": n for (k, o, v, c), n in sorted(b.detail.items())},
          "census": cen}
    if mode == "pre":
        qc["candidate_statements"] = sum(1 for q in quarantine if q.get("candidate"))
        qc["no_phrase_not_candidate_by_probe_reason"] = dict(sorted(collections.Counter(
            q["probe_reason"] for q in quarantine if q.get("cause") == "NO_PHRASE" and not q.get("candidate")).items()))
        qc["admitted"] = len(rows)
        qc["statements_extracted"] = n_extracted
        store.write_json(os.path.join(work_dir, "census.json"), qc)
        return qc
    store.write_jsonl(os.path.join(work_dir, "mentions.jsonl"), [mentions[r["stmt_id"]] for r in rows])
    store.write_jsonl(os.path.join(store_dir, "statements-b.jsonl"), [rs.projection(r) for r in rows])
    sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    ids = {r[k]["id"] for r in rows for k in ("subject", "object")}
    ids |= {x for i in list(ids) if i.startswith("var:") for x in rs.parse_var(i)[:2]}
    ids |= {m.group(1) for i in list(ids) for m in [rs.iv.STATE.match(i)] if m}
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), entity_rows(ids, ctx["ents"], sl, rdreg, res2, check))
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qc)
    st_counts = collections.Counter((ctx["status"].get(p) or {}).get("status") or "NOT_RUN" for p in ctx["pmids"])
    cnt = lambda f: dict(sorted(collections.Counter(f(r) for r in rows).items()))  # noqa: E731
    man = {"schema": "mechmap/r3b-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-06d.md P6",
           "registry": REGISTRY, "chembl": check.get("chembl"),
           "papers_selected": len(ctx["pmids"]), "papers_by_extraction_status": dict(sorted(st_counts.items())),
           "statements_extracted": n_extracted, "admitted": len(rows), "quarantined": len(quarantine),
           "dropped": dict(sorted(dropped.items())),
           "admitted_by_relation": cnt(lambda r: r["relation"]), "admitted_by_level": cnt(rs.stmt_level),
           "admitted_by_state": cnt(lambda r: r["system_state"]["state"]),
           "admitted_by_claim_type": cnt(lambda r: r["labels"]["claim_type"]),
           "admitted_by_polarity": cnt(lambda r: r["polarity"]),
           "admitted_by_object_level": cnt(lambda r: rs.level_of(r["object"]["id"])),
           "admitted_by_subject_level": cnt(lambda r: rs.level_of(r["subject"]["id"])),
           "admitted_by_species": cnt(lambda r: r["context"]["species"]),
           "admitted_by_scope": cnt(lambda r: r["context"]["scope"]),
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: rs.sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "inputs_sha256": {"runs/P3A/selection.json": rs.sha_lf(os.path.join(rs.RUNS, "selection.json")),
                             "runs/P3B/tables-check.json": rs.sha_lf(TABLES_CHECK),
                             "runs/P3B/readouts-v2-cleared.json": rs.sha_lf(CLEARED_V2)}}
    store.write_json(os.path.join(store_dir, "manifest.json"), man)
    return man, qc


def entity_rows(ids, ents, sl, rdreg, res2, check):
    """rs.entity_rows, with the kind and label of ids a v2 lookup or a verified table resolved (a variable's and a
    protein state's label built from those)."""
    extra = dict(rb.table_labels(check))
    extra.update(res2.labels)
    base_rows = {r["id"]: r for r in rs.entity_rows(set(ids), ents, sl, rdreg)}

    def lab(eid):
        r = base_rows.get(eid) or rs.entity_rows({eid}, ents, sl, rdreg)[0]
        return r.get("label") or (extra.get(eid) or {}).get("label") or eid

    out = []
    for eid in sorted(ids):
        row = base_rows[eid]
        if row.get("kind") is None and eid in extra:
            row = {"id": eid, "kind": extra[eid]["kind"], "label": extra[eid]["label"]}
        elif row.get("kind") == "VARIABLE":
            row = dict(row, label=f"{lab(row['entity'])} {row['measure'].replace('_', ' ')} in {lab(row['place'])}")
        elif row.get("kind") == "PROTEIN_STATE":
            m = rs.iv.STATE.match(eid)
            if m and m.group(1) not in ents and m.group(1) in extra:
                row = dict(row, label=f"{extra[m.group(1)]['label']} phosphorylated at {m.group(2)}{m.group(3)}")
        out.append(row)
    return out


def tool_versions():
    out = {}
    for t in TOOLS:
        p = os.path.join(HERE, t)
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    return out


def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3b-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        run("build", False, w, s)
        bad = []
        for d_new, d_old, names_ in ((w, WORK_R3B, WORK_FILES), (s, STORE_R3B, STORE_FILES)):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if n == "manifest.json":
                    if rs.read_json(a) != rs.read_json(b):
                        bad.append(n)
                elif not os.path.exists(b) or rs.sha_lf(a) != rs.sha_lf(b):
                    bad.append(n)
        print("r3b_store --check: identical" if not bad else "r3b_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def carry_over(r3_rows=None, r3b_rows=None):
    """[stmt_id] of store/r3 projection rows missing from, or different in, store/r3b."""
    r3 = r3_rows if r3_rows is not None else rs.read_jsonl(os.path.join(rs.STORE_R3, "statements-b.jsonl"))
    r3b = r3b_rows if r3b_rows is not None else rs.read_jsonl(os.path.join(STORE_R3B, "statements-b.jsonl"))
    by = {r["stmt_id"]: r for r in r3b}
    return [r["stmt_id"] for r in r3 if by.get(r["stmt_id"]) != r]


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["tables"]:
        sys.exit(tables("--fetch" in a, "--check" in a))
    if a[:1] == ["pre"]:
        qc = run("pre", "--fetch" in a)
        print(json.dumps({k: qc[k] for k in ("statements_extracted", "admitted", "quarantined_total", "dropped",
                                             "candidate_statements")}))
        print("quarantine", json.dumps(qc["quarantined"]))
        print("readouts", json.dumps(qc["unmapped_readouts_by_cause"]))
        c = qc["census"]
        print("census mentions", c["mentions"], "v1-unresolved looked up", c["v1_unresolved_looked_up"])
        print("newly resolved", json.dumps(c["newly_resolved_by_kind_and_lookup"]))
        print("newly ambiguous", json.dumps(c["newly_ambiguous_by_kind"]))
        print("still unresolved", json.dumps(c["still_unresolved_by_kind_and_class"]))
        print("requests", net_p3b.counts())
        return
    if a[:1] == ["build"]:
        man, qc = run("build", "--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "statements_extracted", "admitted", "quarantined", "dropped")}))
        print("by relation", json.dumps(man["admitted_by_relation"]))
        print("by level", json.dumps(man["admitted_by_level"]), "by state", json.dumps(man["admitted_by_state"]))
        print("quarantine", json.dumps(qc["quarantined"]))
        print("requests", net_p3b.counts())
        return
    if a[:1] == ["carry"]:
        bad = carry_over()
        print("carry-over: " + ("every store/r3 statement identical in store/r3b" if not bad else f"{len(bad)} DIFFERENT or missing"))
        sys.exit(1 if bad else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
