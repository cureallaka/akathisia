"""M1 gate items (discovery/mechmap/HANDOFF-2026-10-27 T2): the 7 candidate blocks of store/rsi11 as R3 items in their
encoded form (P2), in P3-style order. A copy of items_b3.py with M1's frame. Offline: no model call and no request of
any kind. The gate's driver is T3's.

    py -B discovery/mechmap/tools/panel/items_m1.py write
        # work/items/m1-gate.jsonl (the gate's items, with TEXT; gitignored)
        # runs/M1/gate/items.jsonl (one row per item: ids, block labels, sha256 of each slot; no slot text) and
        # runs/M1/gate/items-frame.json (the frame's counts); refused if an existing file differs
    py -B discovery/mechmap/tools/panel/items_m1.py --check
        # rebuilds all three in memory; exit 1 if any differs

Frame: every store/rsi11/statements-b.jsonl line that carries one of the 7 candidate labels (`<block>.label` =
RSI1/2/3/4/6/10/11_CANDIDATE), read byte for byte and selected by its labels, never through a loader that applies
STRIP (D-250). 649 label occurrences (PLAN.md:130); the manifest's both_blocks lists 32 rows (PLAN.md:132), 29 of them
store lines with RSI10 and RSI11 and 3 held lines outside the store, so 620 distinct lines.
R6 (D-247): the lines T1's date gate excludes (runs/M1/preconditions.json dategate.excluded_stmt_ids) are left out of
both item files; the frame counts them by block.
Order (P3-style): block (RSI1, RSI2, RSI3, RSI4, RSI6, RSI10, RSI11; a line in two blocks sorts under its first), then
stmt_id. One item per distinct line: `group` is its first block's label, `blocks` all its labels.
STATEMENT (P2, the encoded form): items_b3.py's, as its docstring states it, except that every end's label comes from
store/rsi11/entities.jsonl, the store's own table (it holds every end id of the frame; its labels equal rsi9's on every
id both hold).
Tracked, not judged (in this order, as items_b3): PROPOSAL (claim type; not CLEARED, D-251), LABEL_EMPTY,
DEFINITION_EMPTY, TEXT_EMPTY. TEXT = `<title> <abstract>` from the line's own run's PubMed load, replayed offline from
the cached efetch POSTs as items_b3 does (D-251): its LOADS and net_p5n.ROOTS_READ unchanged (both compared by ast
here, never imported); only this tool reads runs/P5N/r3f/selection.json and the cache roots, and only the four load
runs' own request keys. TEXT is never printed and goes only to the gitignored file.
Two counts must be 0, else nothing is written: STATEMENTs showing a ChEMBL id, and STATEMENTs showing an end's text form
(the `("` marker, or a name as written that the line keeps: rsi10.fixes[].mention, rsi6.fixes[].place_text and
site_text, as items_b3.text_form_shown tests the audit's mentions).
Item ids M1-<sha256('m1:' + stmt_id)[:12]>; task statement-check-v5; route R3.
"""
import ast
import collections
import hashlib
import json
import os
import re
import sys

os.environ["MM_NET_OFFLINE"] = "1"  # net.py's offline switch, set before net is imported

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, TOOLS)
import items as it  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402

MM = os.path.normpath(os.path.join(TOOLS, ".."))

RUN_DIR = os.path.join(MM, "runs", "M1", "gate")
ITEMS = os.path.join(it.ITEMS, "m1-gate.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
FRAME = os.path.join(RUN_DIR, "items-frame.json")
STORE = os.path.join(MM, "store", "rsi11")
STATEMENTS = os.path.join(STORE, "statements-b.jsonl")
ENTS = os.path.join(STORE, "entities.jsonl")
MANIFEST = os.path.join(STORE, "manifest.json")
PRECONDITIONS = os.path.join(MM, "runs", "M1", "preconditions.json")
BRIDGE = os.path.join(MM, "registry", "bridge-v1.json")
ITEMS_B3 = os.path.join(HERE, "items_b3.py")
NET_P5N = os.path.join(HERE, "net_p5n.py")
RSI10_STORE = os.path.join(TOOLS, "rsi10_store.py")  # IDENTITY_KEYS, read by ast
TASK = "statement-check-v5"

POLARITY_TEXT = {"NULL_RESULT": "the paper reports that this was looked for and not found",    # r3_gate.py:47-49
                 "CONTRADICTS": "the paper reports evidence against this",
                 "MIXED": "the paper reports mixed results for this"}
CHEMBL_ID = re.compile(r"\bCHEMBL\d+\b", re.I)                                                 # r3c_gate.py:56
STATE = re.compile(r"^(uniprot:[A-Z0-9]+)@([A-Z])(\d+):p$")                                    # items_v2.py:40
BARE = ("CL:", "UBERON:", "pop:")                                                              # r3e_gate.py:53-54
CONTEXT_RELATIONS = ("FORMS_COMPLEX", "EXPRESSED_IN")

# M1's frame: the 7 candidate blocks in P3-style order, and the counts the brief names.
BLOCKS = ("rsi1", "rsi2", "rsi3", "rsi4", "rsi6", "rsi10", "rsi11")
LABEL = {b: b.upper() + "_CANDIDATE" for b in BLOCKS}
EXPECTED_OCCURRENCES = {"RSI1_CANDIDATE": 61, "RSI2_CANDIDATE": 45, "RSI3_CANDIDATE": 42, "RSI4_CANDIDATE": 62,
                        "RSI6_CANDIDATE": 21, "RSI10_CANDIDATE": 76, "RSI11_CANDIDATE": 342}    # PLAN.md table; T1
EXPECTED_TOTAL = 649                                                                           # PLAN.md:130
EXPECTED_BOTH_ROWS = 32                                                                        # PLAN.md:132

# items_b3.py's PubMed loads and cache roots (D-251: unchanged; build() compares them by ast).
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


def sha_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest() if t else None


def rel(p):
    return os.path.relpath(p, MM).replace("\\", "/")


def item_id(stmt_id):
    return "M1-" + hashlib.sha256(("m1:" + stmt_id).encode("utf-8")).hexdigest()[:12]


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


def ast_value(path, name):
    """The value node of the module-level `name = ...` in path (read by ast, never imported)."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return node.value
    raise ValueError(f"{rel(path)} has no module-level {name}")


def cache_root(ref):
    """The cache folder one element of net_p5n.ROOTS_READ names (`CACHE_P5N`, `net_p5o.CACHE_P5O`, `net.CACHE`): the
    last argument of its `os.path.join(..., "cache", "<root>")`, read by ast in the module that defines it."""
    if isinstance(ref, ast.Name):
        mod, attr = "net_p5n", ref.id
    elif isinstance(ref, ast.Attribute) and isinstance(ref.value, ast.Name):
        mod, attr = ref.value.id, ref.attr
    else:
        raise ValueError("net_p5n.ROOTS_READ holds an element that is neither a name nor a module attribute")
    found = [p for p in (os.path.join(TOOLS, mod + ".py"), os.path.join(HERE, mod + ".py")) if os.path.exists(p)]
    if len(found) != 1:
        raise ValueError(f"module {mod} is found {len(found)} times under tools/ and tools/panel/, not once")
    v = ast_value(found[0], attr)
    args = v.args if isinstance(v, ast.Call) else []
    if len(args) < 2 or not all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in args[-2:]) \
            or args[-2].value != "cache":
        raise ValueError(f"{mod}.{attr} is not os.path.join(..., \"cache\", \"<root>\")")
    return args[-1].value


def check_reuse():
    """D-251: LOADS and ROOTS are items_b3's, and ROOTS is net_p5n.ROOTS_READ in its order."""
    for name, mine in (("LOADS", LOADS), ("ROOTS", ROOTS), ("ANSWER_STATUSES", ANSWER_STATUSES)):
        if ast.literal_eval(ast_value(ITEMS_B3, name)) != mine:
            raise ValueError(f"{name} is not items_b3.py's")
    v = ast_value(NET_P5N, "ROOTS_READ")
    if not isinstance(v, ast.Tuple) or tuple(cache_root(e) for e in v.elts) != ROOTS:
        raise ValueError("ROOTS is not net_p5n.ROOTS_READ")
    if ast.literal_eval(ast_value(NET_P5N, "ANSWER_STATUSES")) != ANSWER_STATUSES:
        raise ValueError("ANSWER_STATUSES is not net_p5n's")


def identity_keys():
    """rsi10_store.IDENTITY_KEYS (the privacy gate's list), read by ast."""
    return {n.value for n in ast.walk(ast_value(RSI10_STORE, "IDENTITY_KEYS"))
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def keys_of(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from keys_of(v)
    elif isinstance(o, list):
        for v in o:
            yield from keys_of(v)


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
        rel_, how = LOADS[rid]
        sel = read_json(os.path.join(MM, rel_))
        pmids = ([p for q in sel["order"] for p in sel["queries"][q]["pmids"]] if how == "queries"
                 else list(sel["kept_pmids"]))
        out[rid] = passb.pubmed_records(pmids, {})
    return out


def text_of(rec):
    return f"{rec.get('title') or ''} {rec.get('abstract') or ''}".strip()


class Encoded:
    """P2's STATEMENT from the resolved record (module docstring). `parts` collects every end part the statement uses."""

    def __init__(self, ents, defs):
        self.ents, self.defs = ents, defs

    def label(self, eid, parts):
        m = STATE.match(eid)
        base = m.group(1) if m else eid
        e = self.ents.get(base)
        lab = ((e or {}).get("label") or "").strip()
        parts.append({"id": base, "label_from": "rsi11" if e is not None else None, "label_empty": not lab})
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
    """True when the STATEMENT shows a name as written: the `("` marker, or a mention that differs from every label of
    the statement and still occurs once the labels and definitions are taken out (items_b3.text_form_shown)."""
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


def mentions_of(r):
    """The names as written the line keeps (module docstring)."""
    out = [f.get("mention") for f in (r.get("rsi10") or {}).get("fixes") or []]
    for f in (r.get("rsi6") or {}).get("fixes") or []:
        out += [f.get("place_text"), f.get("site_text")]
    return [m for m in out if isinstance(m, str) and m.strip()]


def labels_of(r):
    """The candidate labels a line carries, in block order; a block key without its label is an error."""
    out = []
    for b in BLOCKS:
        if b in r:
            if not (isinstance(r[b], dict) and r[b].get("label") == LABEL[b]):
                raise ValueError(f"{r['stmt_id']}: block key {b} does not carry {LABEL[b]}")
            out.append(LABEL[b])
    return out


def build():
    check_reuse()
    manifest, pre = read_json(MANIFEST), read_json(PRECONDITIONS)
    files = {f["file"]: f for f in manifest["files"]}
    for p in (STATEMENTS, ENTS):
        if sha_lf(p) != files[os.path.basename(p)]["sha256"]:
            raise ValueError(f"{rel(p)} is not the file its manifest lists")
    if sha_lf(MANIFEST) != pre["store"]["manifest_sha256"] or sha_lf(STATEMENTS) != pre["store"]["statements"]["sha256"]:
        raise ValueError("store/rsi11 is not the store T1 tested (runs/M1/preconditions.json store)")

    # The lines, byte for byte (D-250), selected by their labels.
    with open(STATEMENTS, "rb") as f:
        raw = f.read()
    store = [json.loads(x) for x in raw.split(b"\n") if x.strip()]
    if len({r["stmt_id"] for r in store}) != len(store):
        raise ValueError("a stmt_id occurs twice in store/rsi11")
    recs, labs = {}, {}
    for r in store:
        lb = labels_of(r)
        if lb:
            recs[r["stmt_id"]], labs[r["stmt_id"]] = r, lb
    occ = collections.Counter(x for lb in labs.values() for x in lb)
    occurrences = {LABEL[b]: occ[LABEL[b]] for b in BLOCKS}
    if occurrences != EXPECTED_OCCURRENCES or sum(occurrences.values()) != EXPECTED_TOTAL:
        raise ValueError(f"label occurrences {occurrences} are not the brief's {EXPECTED_OCCURRENCES}")
    distinct = len(recs)
    if distinct > EXPECTED_TOTAL:
        raise ValueError("more distinct lines than label occurrences")

    # both_blocks: the manifest's rows, its store lines and its held lines.
    bb = manifest["both_blocks"]
    bb_ids = set(bb["stmt_ids"])
    if (bb["rows"], bb["lines"], len(bb_ids)) != (EXPECTED_BOTH_ROWS,) * 3:
        raise ValueError("the manifest's both_blocks is not 32 rows")
    store_ids = {r["stmt_id"] for r in store}
    both = {s for s, lb in labs.items() if lb == [LABEL["rsi10"], LABEL["rsi11"]]}
    held = bb_ids - store_ids
    held_lists = set(manifest["f2_hold"]["lines_held"]) | set(manifest["target_shape_hold"]["lines_held"])
    if both != bb_ids & store_ids or not held <= held_lists:
        raise ValueError("the store's RSI10+RSI11 lines are not the manifest's both_blocks minus its held lines")
    pairs = collections.Counter("+".join(lb) for lb in labs.values() if len(lb) > 1)
    if sum(occurrences.values()) - distinct != sum((len(lb) - 1) for lb in labs.values()):
        raise ValueError("occurrences and distinct lines do not agree")

    # R6 (D-247): T1's date-gated lines are left out and counted.
    dg = pre["dategate"]
    gated = set(dg["excluded_stmt_ids"])
    if dg["excluded"] != len(gated):
        raise ValueError("preconditions.json dategate.excluded is not the length of its stmt_id list")
    gated_by_block = {LABEL[b]: sum(LABEL[b] in labs[s] for s in gated if s in labs) for b in BLOCKS}
    gated_distinct = len(gated & set(labs))

    if any(r["extraction"]["route"] != "R3" for r in recs.values()):
        raise ValueError("a line of the frame is not route R3")
    signs = collections.defaultdict(set)
    for r in recs.values():
        signs[r["relation"]].add(r["sign"])
    if any(len(v) > 1 for v in signs.values()):
        raise ValueError("the sign is not a function of the relation: the relation name would not state it")

    enc = Encoded({e["id"]: e for e in read_jsonl(ENTS)}, construct_definitions(read_json(BRIDGE)))
    kept = [r for s, r in recs.items() if s not in gated]
    loads = pubmed_loads({r["extraction"]["run_id"] for r in kept})
    first = {b: i for i, b in enumerate(LABEL[b] for b in BLOCKS)}
    order = sorted(kept, key=lambda r: (first[labs[r["stmt_id"]][0]], r["stmt_id"]))
    items, tracked = [], []
    n_chembl = n_textform = 0
    empty_ids = collections.Counter()
    for k, r in enumerate(order):
        sid, pmid = r["stmt_id"], str(r["evidence"]["pmid"])
        iid = item_id(sid)
        rec = loads.get(r["extraction"]["run_id"], {}).get(pmid) or {}
        text, title = text_of(rec), rec.get("title") or ""
        st, parts, flags = enc.statement(r)
        if st is not None:
            n_chembl += bool(CHEMBL_ID.search(st))
            n_textform += text_form_shown(st, parts, mentions_of(r))
        for p in parts:
            if p["label_empty"]:
                empty_ids[p["id"]] += 1
        reason = ("PROPOSAL" if r["labels"]["claim_type"] == "PROPOSAL" else "LABEL_EMPTY" if "LABEL_EMPTY" in flags
                  else "DEFINITION_EMPTY" if "DEFINITION_EMPTY" in flags else "TEXT_EMPTY" if not text else None)
        tracked.append({"item_id": iid, "stmt_id": sid, "pmid": pmid, "route": "R3", "order": k,
                        "group": labs[sid][0], "blocks": labs[sid], "claim_type": r["labels"]["claim_type"],
                        "run_id": r["extraction"]["run_id"], "relation": r["relation"], "sign": r["sign"],
                        "polarity": r.get("polarity"), "subject_id": r["subject"]["id"], "object_id": r["object"]["id"],
                        "end_parts": [{k2: p[k2] for k2 in ("id", "label_from", "label_empty")} for p in parts],
                        "statement_sha256": sha_text(st), "title_sha256": sha_text(title), "text_sha256": sha_text(text),
                        "judged": reason is None, "not_judged": reason,
                        "activity_rendering": shows_activity(r), "text_empty": not text, "title_empty": not title.strip()})
        if reason is None:
            items.append({"item_id": iid, "stmt_id": sid, "pmid": pmid, "route": "R3", "order": k, "task": TASK,
                          "group": labs[sid][0], "blocks": labs[sid],
                          "slots": {"TITLE": title, "TEXT": text, "STATEMENT": st}})
    if n_chembl or n_textform:
        raise ValueError(f"STATEMENTs showing a ChEMBL id: {n_chembl}; showing a text form: {n_textform} (both must be 0)")
    if gated & {t["stmt_id"] for t in tracked} or len(tracked) + gated_distinct != distinct:
        raise ValueError("R6: the items and the date-gated lines do not partition the frame's distinct lines")

    cnt = lambda key: dict(sorted(collections.Counter(key(t) for t in tracked).items()))  # noqa: E731
    by_block = lambda keep: {LABEL[b]: sum(LABEL[b] in t["blocks"] for t in tracked if keep(t)) for b in BLOCKS}  # noqa: E731
    frame = {"schema": "mechmap/m1-items-frame/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-27.md T2",
             "rulings": ["D-247 R6", "D-250", "D-251"],
             "inputs_sha256_lf": {rel(p): sha_lf(p) for p in
                                  (STATEMENTS, ENTS, MANIFEST, BRIDGE, PRECONDITIONS, ITEMS_B3, NET_P5N)},
             "loads_sha256_lf": {rid: sha_lf(os.path.join(MM, LOADS[rid][0])) for rid in sorted(loads)},
             "order": "block (RSI1, RSI2, RSI3, RSI4, RSI6, RSI10, RSI11; a line in two blocks under its first), then stmt_id",
             "task": TASK, "route": "R3", "store_lines": len(store),
             "occurrences_by_block": occurrences, "occurrences": sum(occurrences.values()),
             "both_blocks": {"manifest_rows": bb["rows"], "manifest_lines": bb["lines"], "rule": bb["rule"],
                             "store_lines": len(both), "held_lines_outside_store": len(held),
                             "label_pairs": dict(sorted(pairs.items()))},
             "distinct": distinct,
             "date_gated": {"by_block": gated_by_block, "distinct": gated_distinct, "cutoff": dg["cutoff"],
                            "field": dg["field"], "source": rel(PRECONDITIONS)},
             "statements": len(tracked), "items": len(items),
             "proposal_lines": sum(t["claim_type"] == "PROPOSAL" for t in tracked),
             "items_by_group": dict(sorted(collections.Counter(t["group"] for t in items).items())),
             "judged_by_block": by_block(lambda t: t["judged"]),
             "not_judged_by_block": by_block(lambda t: not t["judged"]),
             "claim_types": cnt(lambda t: t["claim_type"]), "not_judged": cnt(lambda t: t["not_judged"] or "JUDGED"),
             "run_ids": cnt(lambda t: t["run_id"]),
             "text_empty": sum(t["text_empty"] for t in tracked),
             "title_empty": sum(t["title_empty"] for t in tracked),
             "label_empty_statements": sum(any(p["label_empty"] for p in t["end_parts"]) for t in tracked),
             "label_empty_parts": dict(sorted(empty_ids.items())),
             "activity_rendering": sum(t["activity_rendering"] for t in tracked),
             "relation_sign": {k: sorted(v)[0] for k, v in sorted(signs.items())},
             "statements_showing_a_chembl_id": n_chembl, "statements_showing_a_text_form": n_textform,
             "pubmed_records_by_load": {k: len(v) for k, v in sorted(loads.items())},
             "first_item": items[0]["item_id"] if items else None, "last_item": items[-1]["item_id"] if items else None}
    bad = identity_keys() & (set(keys_of(items)) | set(keys_of(tracked)) | set(keys_of(frame)))
    if bad:
        raise ValueError(f"a privacy-gate identity key would be written: {sorted(bad)}")
    return items, tracked, frame


def summary(frame):
    return " ".join(["m1 items", str(frame["items"]), "tracked", str(frame["statements"]),
                     "occurrences", str(frame["occurrences"]), "distinct", str(frame["distinct"]),
                     "both_blocks", f"{frame['both_blocks']['manifest_rows']}/{frame['both_blocks']['store_lines']}",
                     "date_gated", str(frame["date_gated"]["distinct"]), "proposal", str(frame["proposal_lines"]),
                     "not_judged", json.dumps(frame["not_judged"]), "text_empty", str(frame["text_empty"]),
                     "label_empty", str(frame["label_empty_statements"]),
                     "chembl_id_shown", str(frame["statements_showing_a_chembl_id"]),
                     "text_form_shown", str(frame["statements_showing_a_text_form"])])


def main():
    a = sys.argv[1:]
    if a not in (["write"], ["--check"]):
        sys.exit(__doc__)
    try:
        items, tracked, frame = build()
    except (ValueError, KeyError, net.CacheMiss) as e:
        sys.exit(f"items_m1: {type(e).__name__}: {e}")
    pairs = [(ITEMS, it.file_text(items)), (TRACKED_ITEMS, it.file_text(tracked)),
             (FRAME, json.dumps(frame, indent=2, sort_keys=True, ensure_ascii=False) + "\n")]
    print(summary(frame))

    def live(p):
        if not os.path.exists(p):
            return None
        with open(p, encoding="utf-8", newline="") as f:
            return f.read().replace("\r\n", "\n")
    differ = [rel(p) for p, t in pairs if live(p) != t]
    if a == ["--check"]:
        print("m1 items --check: " + ("OK" if not differ else "STALE " + ", ".join(differ)))
        sys.exit(1 if differ else 0)
    refused = [rel(p) for p, t in pairs if live(p) is not None and live(p) != t]
    if refused:
        sys.exit("items_m1 write: refused, these files exist and differ: " + ", ".join(refused))
    done = []
    for p, t in pairs:
        if live(p) is None:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
            done.append(f"{rel(p)} written")
        else:
            done.append(f"{rel(p)} unchanged")
    print("items_m1 write: " + ", ".join(done))


if __name__ == "__main__":
    main()
