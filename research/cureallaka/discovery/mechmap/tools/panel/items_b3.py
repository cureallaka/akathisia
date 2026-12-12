"""B3 items (discovery/mechmap/HANDOFF-2026-10-20 T1): the 657 store-precision statements as R3 items in their encoded
form (P2), in P3's order. Offline: no model call and no request of any kind. The panel is tools/panel/panel-b3.mjs.

    py -B discovery/mechmap/tools/panel/items_b3.py [--check]
        # work/items/b3-judging.jsonl (the panel's items, with TEXT; gitignored)
        # runs/B3/judging/items.jsonl (one row per statement, no abstract text) and runs/B3/judging/items-frame.json

Frame: the stmt_ids of the store-precision audit (the loop's audits/store-precision/audit.json, sha256 checked), each
with its mark, the worst of its mentions as the B3 plan's count_frame.py ranks them (REAL_SUBTYPE_LOST, then
OTHER_RESOLUTION_ERROR, then FALSE_POSITIVE; a REAL statement's class from real_mentions_by_class: SUBREGION_ONLY,
SUBSET_ONLY or NAMED). Records from store/rsi4/statements-b.jsonl (all R3).
Order (P3): the removed (NAMED, SUBSET_ONLY, OTHER), then SUBREGION_ONLY, then FP; each group by stmt_id.
STATEMENT (P2, the encoded form), built here from the resolved record; the r3 renderer is not imported (D-098 B2):
  `<subject> —<RELATION>→ <object>` (r3_gate.py:120), `; site <site>` (:121-123), `; in state <STATE>` (:124-127; no
  regimen: a regimen is text as written) and the polarity sentence (r3_gate.py:47-49, :128-129). The relation name states
  the sign (checked: over the frame the sign is a function of the relation) and the arrow the direction.
  An end shows its label: store/rsi9/entities.jsonl for every id it holds, else store/rsi4's (D-098 B1); a family or a
  complex adds ` (protein family)` / ` (protein complex)` (r3_gate.py:94-101); a phospho state adds
  ` phosphorylated at <R><n>` (items_v2.STATE, r3_gate.py:104-109); a variable target|place|measure reads
  `<measure> of <target> in <place>`; a construct reads `<label> (<bridge-v1 definition>)` (r3_gate.py:116, the
  prompt's "shown with its definition"); a bare cell-population or region end, outside FORMS_COMPLEX and EXPRESSED_IN,
  reads `activity of <label>` (r3e_gate.py:53-54, 71-73, 81-84). No name as written, no regimen text, no ChEMBL id.
Tracked, not judged (in this order): PROPOSAL (claim type; r3f_gate.py:68), LABEL_EMPTY (an end part with no label; never
rendered from the text), DEFINITION_EMPTY (a construct with no bridge-v1 definition), TEXT_EMPTY (no title or abstract
offline; r3f_gate.py:88-92). TEXT = `<title> <abstract>` (r3_gate.py:143-144) from the statement's own run's PubMed load,
replayed offline from the cached efetch POSTs: the roots in net_p5n.ROOTS_READ's order, where an earlier root's
cap_reached, final_failure or non-answer status is not an answer (net_p5n.earlier_answer). net_p5n is not imported (it
registers an atexit write).
Two counts must be 0, else nothing is written: STATEMENTs showing a ChEMBL id, and STATEMENTs showing an end's text form
(an audit mention that differs from every label of the statement, or the quoted name-as-written marker `("`).
Item ids B3-<sha256('b3:' + stmt_id)[:12]>; task statement-check-v5; route R3.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, TOOLS)
import items as it  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402

MM = os.path.normpath(os.path.join(TOOLS, ".."))
AUDIT = r"<work>\audits\store-precision\audit.json"
AUDIT_SHA256 = "89846a8bc28ff93645e36f2862b4570db74cad93b211061bc7ede1ecb5a8c3ca"
RUN_DIR = os.path.join(MM, "runs", "B3", "judging")
ITEMS = os.path.join(it.ITEMS, "b3-judging.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
FRAME = os.path.join(RUN_DIR, "items-frame.json")
STATEMENTS = os.path.join(MM, "store", "rsi4", "statements-b.jsonl")
STATEMENTS_RSI9 = os.path.join(MM, "store", "rsi9", "statements-b.jsonl")
ENTS_RSI9 = os.path.join(MM, "store", "rsi9", "entities.jsonl")
ENTS_RSI4 = os.path.join(MM, "store", "rsi4", "entities.jsonl")
BRIDGE = os.path.join(MM, "registry", "bridge-v1.json")
TASK = "statement-check-v5"

POLARITY_TEXT = {"NULL_RESULT": "the paper reports that this was looked for and not found",    # r3_gate.py:47-49
                 "CONTRADICTS": "the paper reports evidence against this",
                 "MIXED": "the paper reports mixed results for this"}
CHEMBL_ID = re.compile(r"\bCHEMBL\d+\b", re.I)                                                 # r3c_gate.py:56
STATE = re.compile(r"^(uniprot:[A-Z0-9]+)@([A-Z])(\d+):p$")                                    # items_v2.py:40
BARE = ("CL:", "UBERON:", "pop:")                                                              # r3e_gate.py:53-54
CONTEXT_RELATIONS = ("FORMS_COMPLEX", "EXPRESSED_IN")

# The marks (the B3 plan's count_frame.py) and P3's groups.
RANK = {"REAL_SUBTYPE_LOST": 3, "OTHER_RESOLUTION_ERROR": 2, "FALSE_POSITIVE": 1}
SUBREGION, SUBSET = "subregion", "activity- or function-defined subset"
EXPECTED_MARKS = {"FP": 482, "NAMED": 91, "OTHER": 17, "SUBREGION_ONLY": 56, "SUBSET_ONLY": 11}
GROUP = {"NAMED": 0, "SUBSET_ONLY": 0, "OTHER": 0, "SUBREGION_ONLY": 1, "FP": 2}

# Each R3 gate's PubMed load (run_id -> its selection file and how the gate listed the pmids).
LOADS = {"P3A": ("runs/P3A/selection.json", "queries"), "P3C": ("runs/P3C/selection.json", "queries"),
         "P3E": ("runs/P3E/selection.json", "kept"), "P5N": ("runs/P5N/r3f/selection.json", "kept")}
ROOTS = ("http-p5n", "http-p5o", "http-p5q", "http-p5r", "http-p5s", "http-p5u", "http-p5v", "http-p5z", "http-p5y",
         "http-p3e", "http-p3d", "http-p3c", "http-p3b", "http-p3a", "http-p2d", "http-p2c", "http-p2b", "http")
ANSWER_STATUSES = (200, 400, 404)


def read_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def sha_lf(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def item_id(stmt_id):
    return "B3-" + hashlib.sha256(("b3:" + stmt_id).encode("utf-8")).hexdigest()[:12]


def parse_var(vid):
    """(entity, place, measure) of a var: id (r3_store.parse_var)."""
    entity, place, measure = vid[len("var:"):].rsplit("|", 2)
    return entity, place, measure


def construct_definitions(bridge):
    """construct id -> its bridge-v1 definition (readout_review.definitions: mappings first, then endpoints)."""
    out = {}
    for ct in bridge["c_terms"]:
        for m in ct["mappings"].values():
            out.setdefault(m["construct"], m["definition"])
    for e in bridge["separability_endpoints"]:
        out.setdefault(e["construct"], e["definition"])
    return out


def frame_marks(audit):
    """stmt_id -> mark, and stmt_id -> the audit's mentions (text forms; used only by the text-form check)."""
    drop = audit["R-SUBTYPE-DROP"]
    real_classes = set(drop["real_mentions_by_class"])
    by = collections.defaultdict(list)
    for c in drop["cases"]:
        by[c["stmt_id"]].append(c)
    marks = {}
    for sid, cs in by.items():
        worst = max(cs, key=lambda c: RANK[c["verdict"]])["verdict"]
        if worst == "FALSE_POSITIVE":
            marks[sid] = "FP"
        elif worst == "OTHER_RESOLUTION_ERROR":
            marks[sid] = "OTHER"
        else:
            cl = {x for c in cs if c["verdict"] == "REAL_SUBTYPE_LOST" for x in c["reasons"] if x in real_classes}
            marks[sid] = ("SUBREGION_ONLY" if cl <= {SUBREGION} else "SUBSET_ONLY" if cl <= {SUBSET}
                          else "MIXED_SUBREGION_SUBSET" if cl <= {SUBREGION, SUBSET} else "NAMED")
    mentions = {sid: sorted({c["mention"] for c in cs if (c.get("mention") or "").strip()}) for sid, cs in by.items()}
    return marks, mentions


def offline_post(url, body, **kw):
    """net.post replaced by a read-only reader over the cached answers (module docstring)."""
    k = net.cache_key("POST", url, body)
    for i, root in enumerate(ROOTS):
        p = os.path.join(MM, "work", "cache", root, k[:2], k + ".json")
        if os.path.exists(p):
            rec = read_json(p)
            if i == 0 or (not rec.get("cap_reached") and not rec.get("final_failure")
                          and rec.get("status") in ANSWER_STATUSES):
                return rec
    raise net.CacheMiss(url)


def pubmed_loads(run_ids):
    """run_id -> {pmid: record}, each gate's load replayed in its own order."""
    net.set_offline(True)
    net.post = offline_post
    out = {}
    for rid in sorted(run_ids):
        if rid not in LOADS:
            continue
        rel, how = LOADS[rid]
        sel = read_json(os.path.join(MM, rel))
        pmids = ([p for q in sel["order"] for p in sel["queries"][q]["pmids"]] if how == "queries"
                 else list(sel["kept_pmids"]))
        out[rid] = passb.pubmed_records(pmids, {})
    return out


def text_of(rec):
    return f"{rec.get('title') or ''} {rec.get('abstract') or ''}".strip()


class Encoded:
    """P2's STATEMENT from the resolved record (module docstring). `parts` collects every end part the statement uses."""

    def __init__(self, ents9, ents4, defs):
        self.ents9, self.ents4, self.defs = ents9, ents4, defs

    def entity_row(self, eid):
        if eid in self.ents9:
            return self.ents9[eid], "rsi9"
        if eid in self.ents4:
            return self.ents4[eid], "rsi4"
        return None, None

    def label(self, eid, parts):
        m = STATE.match(eid)
        base = m.group(1) if m else eid
        e, src = self.entity_row(base)
        lab = ((e or {}).get("label") or "").strip()
        parts.append({"id": base, "label_from": src, "label_empty": not lab})
        if not lab:
            return None
        if e.get("kind") == "FAMILY":
            lab += " (protein family)"
        elif e.get("kind") == "COMPLEX":
            lab += " (protein complex)"
        parts[-1]["shown"] = lab
        return lab + (f" phosphorylated at {m.group(2)}{m.group(3)}" if m else "")

    def end(self, eid, relation, parts, flags):
        if eid.startswith("var:"):
            target, place, measure = parse_var(eid)
            t, p = self.label(target, parts), self.label(place, parts)
            return None if t is None or p is None else f"{measure.replace('_', ' ')} of {t} in {p}"
        if eid.startswith("construct:"):
            lab = self.label(eid, parts)
            d = (self.defs.get(eid) or "").strip()
            if not d:
                flags.add("DEFINITION_EMPTY")
            if lab is None or not d:
                return None
            parts[-1]["definition"] = d
            return f"{lab} ({d})"
        lab = self.label(eid, parts)
        if lab is not None and eid.startswith(BARE) and relation not in CONTEXT_RELATIONS:
            return "activity of " + lab
        return lab

    def statement(self, r):
        """(STATEMENT or None, the end parts, flags)."""
        parts, flags = [], set()
        s = self.end(r["subject"]["id"], r["relation"], parts, flags)
        o = self.end(r["object"]["id"], r["relation"], parts, flags)
        if any(p["label_empty"] for p in parts):
            flags.add("LABEL_EMPTY")
        if s is None or o is None:
            return None, parts, flags
        t = f"{s} —{r['relation']}→ {o}"
        site = (r.get("mechanism") or {}).get("site")
        if site:
            t += f"; site {site}"
        st = r["system_state"]
        if st["state"] != "GENERIC":
            t += f"; in state {st['state']}"
        if r.get("polarity") in POLARITY_TEXT:
            t += "; " + POLARITY_TEXT[r["polarity"]]
        return t, parts, flags


def shows_activity(r):
    return r["relation"] not in CONTEXT_RELATIONS and (r["subject"]["id"].startswith(BARE) or r["object"]["id"].startswith(BARE))


def text_form_shown(st, parts, mentions):
    """True when the STATEMENT shows a name as written: the `("` marker, or an audit mention that differs from every
    label of the statement and still occurs once the labels and definitions are taken out."""
    if '("' in st:
        return True
    residual = st
    shown = sorted({p[k] for p in parts for k in ("shown", "definition") if p.get(k)}, key=len, reverse=True)
    for x in shown:
        residual = residual.replace(x, " ")
    labels = {p["shown"].casefold() for p in parts if p.get("shown")}
    for m in mentions:
        if m.casefold() in labels:
            continue
        if re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", residual, re.I):
            return True
    return False


def build():
    with open(AUDIT, "rb") as f:
        audit_sha = hashlib.sha256(f.read()).hexdigest()
    if audit_sha != AUDIT_SHA256:
        raise ValueError(f"audit.json sha256 {audit_sha} is not the registered {AUDIT_SHA256}")
    marks, mentions = frame_marks(read_json(AUDIT))
    got = dict(sorted(collections.Counter(marks.values()).items()))
    if got != EXPECTED_MARKS:
        raise ValueError(f"marks {got} are not the brief's {EXPECTED_MARKS}")
    recs = {r["stmt_id"]: r for r in read_jsonl(STATEMENTS) if r["stmt_id"] in marks}
    missing = sorted(set(marks) - set(recs))
    if missing:
        raise ValueError(f"{len(missing)} audited statements are not in store/rsi4 (first {missing[0]})")
    if any(r["extraction"]["route"] != "R3" for r in recs.values()):
        raise ValueError("a statement of the frame is not route R3")
    signs = collections.defaultdict(set)
    for r in recs.values():
        signs[r["relation"]].add(r["sign"])
    if any(len(v) > 1 for v in signs.values()):
        raise ValueError("the sign is not a function of the relation: the relation name would not state it")
    present = {r["stmt_id"] for r in read_jsonl(STATEMENTS_RSI9)}
    enc = Encoded({e["id"]: e for e in read_jsonl(ENTS_RSI9)}, {e["id"]: e for e in read_jsonl(ENTS_RSI4)},
                  construct_definitions(read_json(BRIDGE)))
    loads = pubmed_loads({r["extraction"]["run_id"] for r in recs.values()})
    order = sorted(recs.values(), key=lambda r: (GROUP[marks[r["stmt_id"]]], r["stmt_id"]))
    items, tracked = [], []
    n_chembl = n_textform = 0
    empty_ids = collections.Counter()
    for k, r in enumerate(order):
        sid, pmid = r["stmt_id"], str(r["evidence"]["pmid"])
        iid = item_id(sid)
        rec = loads.get(r["extraction"]["run_id"], {}).get(pmid) or {}
        text = text_of(rec)
        st, parts, flags = enc.statement(r)
        if st is not None:
            n_chembl += bool(CHEMBL_ID.search(st))
            n_textform += text_form_shown(st, parts, mentions.get(sid, []))
        for p in parts:
            if p["label_empty"]:
                empty_ids[p["id"]] += 1
        reason = ("PROPOSAL" if r["labels"]["claim_type"] == "PROPOSAL" else "LABEL_EMPTY" if "LABEL_EMPTY" in flags
                  else "DEFINITION_EMPTY" if "DEFINITION_EMPTY" in flags else "TEXT_EMPTY" if not text else None)
        tracked.append({"item_id": iid, "stmt_id": sid, "pmid": pmid, "route": "R3", "order": k, "group": marks[sid],
                        "present_rsi9": sid in present, "claim_type": r["labels"]["claim_type"],
                        "run_id": r["extraction"]["run_id"], "relation": r["relation"], "sign": r["sign"],
                        "polarity": r.get("polarity"), "subject_id": r["subject"]["id"], "object_id": r["object"]["id"],
                        "end_parts": [{k2: p[k2] for k2 in ("id", "label_from", "label_empty")} for p in parts],
                        "statement": st, "judged": reason is None, "not_judged": reason,
                        "activity_rendering": shows_activity(r), "text_empty": not text,
                        "title_empty": not (rec.get("title") or "").strip()})
        if reason is None:
            items.append({"item_id": iid, "stmt_id": sid, "pmid": pmid, "route": "R3", "order": k, "task": TASK,
                          "group": marks[sid], "slots": {"TITLE": rec.get("title") or "", "TEXT": text, "STATEMENT": st}})
    if n_chembl or n_textform:
        raise ValueError(f"STATEMENTs showing a ChEMBL id: {n_chembl}; showing a text form: {n_textform} (both must be 0)")
    cnt = lambda key: dict(sorted(collections.Counter(key(t) for t in tracked).items()))  # noqa: E731
    frame = {"schema": "mechmap/b3-items-frame/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-20.md T1",
             "audit": {"file": "<work>/audits/store-precision/audit.json", "sha256": audit_sha},
             "inputs_sha256_lf": {os.path.relpath(p, MM).replace("\\", "/"): sha_lf(p) for p in
                                  (STATEMENTS, STATEMENTS_RSI9, ENTS_RSI9, ENTS_RSI4, BRIDGE)},
             "order": "removed (NAMED, SUBSET_ONLY, OTHER), then SUBREGION_ONLY, then FP; each group by stmt_id",
             "task": TASK, "route": "R3", "statements": len(tracked), "items": len(items),
             "marks": cnt(lambda t: t["group"]), "mark_x_present_rsi9": cnt(lambda t: f"{t['group']}:{t['present_rsi9']}"),
             "claim_types": cnt(lambda t: t["claim_type"]), "not_judged": cnt(lambda t: t["not_judged"] or "JUDGED"),
             "judged_by_mark": dict(sorted(collections.Counter(t["group"] for t in tracked if t["judged"]).items())),
             "text_empty": sum(t["text_empty"] for t in tracked),
             "label_empty_statements": sum(any(p["label_empty"] for p in t["end_parts"]) for t in tracked),
             "label_empty_parts": dict(sorted(empty_ids.items())),
             "activity_rendering": sum(t["activity_rendering"] for t in tracked),
             "relation_sign": {k: sorted(v)[0] for k, v in sorted(signs.items())},
             "statements_showing_a_chembl_id": n_chembl, "statements_showing_a_text_form": n_textform,
             "pubmed_records_by_load": {k: len(v) for k, v in sorted(loads.items())},
             "first_item": items[0]["item_id"] if items else None, "last_item": items[-1]["item_id"] if items else None}
    return items, tracked, frame


def summary(items, tracked, frame):
    return " ".join(["b3 items", str(len(items)), "tracked", str(len(tracked)), "text_empty", str(frame["text_empty"]),
                     "label_empty", str(frame["label_empty_statements"]), "claim types", json.dumps(frame["claim_types"]),
                     "not_judged", json.dumps(frame["not_judged"]),
                     "chembl_id_shown", str(frame["statements_showing_a_chembl_id"]),
                     "text_form_shown", str(frame["statements_showing_a_text_form"])])


def main():
    a = sys.argv[1:]
    if a not in ([], ["--check"]):
        sys.exit(__doc__)
    items, tracked, frame = build()
    pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked)),
             (FRAME, json.dumps(frame, indent=2, sort_keys=True, ensure_ascii=False) + "\n")]
    print(summary(items, tracked, frame))
    if a == ["--check"]:
        def same(p, t):
            if not os.path.exists(p):
                return False
            with open(p, encoding="utf-8", newline="") as f:
                return f.read().replace("\r\n", "\n") == t
        ok = all(same(p, t) for p, t in pairs)
        print("b3 items --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in pairs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)


if __name__ == "__main__":
    main()
