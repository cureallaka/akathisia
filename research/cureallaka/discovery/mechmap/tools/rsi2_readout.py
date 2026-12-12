"""RSI-2 readout inventory and deterministic matches (HANDOFF-2026-10-13b T1, pinned rule P1). No model call.

    py -B discovery/mechmap/tools/rsi2_readout.py inventory [--check]   # runs/RSI-2/inventory.json
    py -B discovery/mechmap/tools/rsi2_readout.py matches [--check]     # runs/RSI-2/readout-matches.json
    py -B discovery/mechmap/tools/rsi2_readout.py review [--check]      # T2: runs/RSI-2/review-items.jsonl,
                                                                        # review-price.json; work/items/readout-review-rsi2.jsonl
    py -B discovery/mechmap/tools/rsi2_readout.py selftest              # fixtures only: no store, no network

The unmapped phrases are the object-side behaviour measures of every statement store rsi1's build quarantined as
UNMAPPED_READOUT, cause NO_PHRASE (work/rsi1/build/{r3e,r3f}/work/quarantine.jsonl; tools/rsi1_store.py --check
rebuilds them identically). A phrase is the store's own key, r3b_store.readout_norm of the name with the paper's
abbreviations expanded; a row is one quarantined statement.

P1 (no guessing): a phrase matches the cleared table (runs/P3E/readouts-v5-cleared.json: its rows, multi entries and own
name entries) only when its key equals a table phrase's key after these normalisations and no other:
- the store's own: r3b_store.readout_norm (case, hyphens to spaces, the store's two spelling pairs, a trailing
  bracketed abbreviation, the last word's plural), applied to both sides as every store already applies it;
- bracketed abbreviations anywhere: a ( ) or [ ] group of 1-12 characters with no space is removed (readout_norm's
  trailing rule at any position);
- plurals of every word: -ies -> -y, -ches/-shes/-xes/-sses/-zes -> drop -es, else a final -s not in -ss/-us/-is
  (words longer than two letters; -es and -ies rules on words longer than four);
- hyphens and spaces: removed.
The matched table entries' constructs and directions carry over and nothing else: one construct is a single row; two
or more constructs keep all of them as a multi entry (MULTI_READOUT); one construct with two directions, or a key on
the table's AMBIGUOUS list, is no match (CONFLICT). No synonym, no word dropped, no construct inferred.
`table_doc(doc, matches)` is the cleared table with the matched rows and multi entries added (source "rsi2-p1"); no
existing entry changes (checked), so every statement store rsi1 admitted is admitted unchanged (P2).

Per phrase the inventory gives rows, rows by run, papers, the P1 match (if equal), the constructs the earlier readout
reviews judged (v2 P3B, v3 P3C, v4 P3D, v5 P3E: an item with a verdict) and its state under tools/readout_v5.py's
candidate rule: V1_PHRASE, EXCLUDED_ON_PURPOSE, TABLE_PHRASE, JUDGED_ALL_SEVEN, FIREWALL, P1_MATCH, else TO_REVIEW.
Phrases by descending row count, ties by phrase (brief P4). No wall-clock.
"""
import collections
import hashlib
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import rsi2_guard  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_RSI2 = os.path.join(MM, "runs", "RSI-2")
INVENTORY = os.path.join(RUNS_RSI2, "inventory.json")
MATCHES = os.path.join(RUNS_RSI2, "readout-matches.json")
CLEARED_V5 = os.path.join(MM, "runs", "P3E", "readouts-v5-cleared.json")
QUARANTINE = {part: os.path.join(MM, "work", "rsi1", "build", part, "work", "quarantine.jsonl") for part in ("r3e", "r3f")}
REVIEWS = (("v2", "P3B"), ("v3", "P3C"), ("v4", "P3D"), ("v5", "P3E"))
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13b.md"
SOURCE = "rsi2-p1"
BRACKET = re.compile(r"\s*[\(\[][^()\[\]\s]{1,12}[\)\]]")
STATES = ("V1_PHRASE", "EXCLUDED_ON_PURPOSE", "TABLE_PHRASE", "JUDGED_ALL_SEVEN", "FIREWALL", "P1_MATCH", "TO_REVIEW")


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def dump(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def write_or_check(path, text, check):
    if check:
        ok = os.path.exists(path) and open(path, encoding="utf-8").read().replace("\r\n", "\n") == text
        print(f"{rel(path)} --check: " + ("OK" if ok else "STALE"))
        return 0 if ok else 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return 0


# ---------------------------------------------------------------- P1
def singular(w):
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and re.search(r"(ch|sh|x|ss|z)es$", w):
        return w[:-2]
    if len(w) > 2 and w.endswith("s") and not re.search(r"(ss|us|is)$", w):
        return w[:-1]
    return w


def p1_key(s):
    """The P1 key of a name as written (abbreviations already expanded) or of a table phrase: readout_norm's steps
    (NFKC, case, hyphens and dashes to spaces, its two spelling pairs, a bracketed abbreviation) with the bracket rule at
    any position and every word made singular, then spaces removed. Computed from the name, not from the store key,
    because readout_norm has already cut a last word's final s ("head twitches" -> "head twitche")."""
    t = unicodedata.normalize("NFKC", str(s or "")).lower()
    t = re.sub(r"[\-_‐-―]", " ", t)
    t = re.sub(r"\bbehaviour", "behavior", t)
    t = re.sub(r"\btravelled\b", "traveled", t)
    t = BRACKET.sub(" ", " " + t)
    return "".join(singular(w) for w in t.split())


def table_index(doc):
    """P1 key -> {(table phrase, construct, direction, entry kind)}, and the keys of the AMBIGUOUS list."""
    idx = collections.defaultdict(set)
    for r in doc["table"]:
        idx[p1_key(r["phrase"])].add((r["phrase"], r["construct"], r["direction"], "row"))
    for m in doc.get("multi") or []:
        for c in m["constructs"]:
            idx[p1_key(m["phrase"])].add((m["phrase"], c["construct"], c["direction"], "multi"))
    for o in doc.get("own_name") or []:
        idx[p1_key(o["phrase"])].add((o["phrase"], o["construct"], "SAME_DIRECTION", "own_name"))
    amb = {p1_key(x["phrase"]) for x in doc.get("own_name_unused") or []}
    return idx, amb


def match(names, idx, amb):
    """For the names as written (expanded) of one store key: None (no name's P1 key equals a table key), or {kind
    SINGLE|MULTI|CONFLICT, table_phrases, constructs [[construct, direction]]}. Names of one store key whose keys
    reach different table entries, or of which only some reach one, are a CONFLICT."""
    names = [names] if isinstance(names, str) else list(names)
    keys = {p1_key(n) for n in names}
    hit = {k for k in keys if k in idx or k in amb}
    if not hit:
        return None
    ents = set().union(*(idx.get(k, set()) for k in hit))
    if len(hit) < len(keys) or len({frozenset(idx.get(k, set())) for k in hit}) > 1:
        return {"kind": "CONFLICT", "table_phrases": sorted({p for p, _c, _d, _k in ents}),
                "constructs": [list(x) for x in sorted({(c, d) for _p, c, d, _k in ents})]}
    k = next(iter(hit))
    pairs = sorted({(c, d) for _p, c, d, _k in ents})
    by_c = collections.defaultdict(set)
    for c, d in pairs:
        by_c[c].add(d)
    kind = ("CONFLICT" if k in amb or any(len(d) > 1 for d in by_c.values())
            else "SINGLE" if len(by_c) == 1 else "MULTI")
    return {"kind": kind, "table_phrases": sorted({p for p, _c, _d, _k in ents}), "constructs": [list(x) for x in pairs]}


def table_doc(doc, matches, constructs_order=None):
    """The cleared table with the P1 matches added (module docstring); raises if an existing entry would change."""
    import readout_v3 as rv3
    order = constructs_order or rv3.constructs_order()
    import r3b_store as rbs
    out = json.loads(json.dumps(doc))
    have = {rbs.readout_norm(r["phrase"]) for r in out["table"]} | {rbs.readout_norm(m["phrase"]) for m in out["multi"]}
    for m in matches:
        if rbs.readout_norm(m["phrase"]) != m["phrase"] or m["phrase"] in have:
            raise ValueError(f"P1 match {m['phrase']!r} is not a new store key")
        if m["kind"] == "SINGLE":
            (c, d), = m["constructs"]
            out["table"].append({"construct": c, "direction": d, "phrase": m["phrase"], "source": SOURCE})
        elif m["kind"] == "MULTI":
            cs = sorted(m["constructs"], key=lambda x: order.index(x[0]))
            out["multi"].append({"phrase": m["phrase"], "constructs": [
                {"construct": c, "copy": f"c{i + 1}", "direction": d, "source": SOURCE} for i, (c, d) in enumerate(cs)]})
    old_rows = [json.dumps(r, sort_keys=True) for r in doc["table"]]
    old_multi = [json.dumps(r, sort_keys=True) for r in doc["multi"]]
    if [json.dumps(r, sort_keys=True) for r in out["table"][:len(old_rows)]] != old_rows or \
            [json.dumps(r, sort_keys=True) for r in out["multi"][:len(old_multi)]] != old_multi:
        raise ValueError("an existing table entry changed")
    return out


# ---------------------------------------------------------------- inputs
def unmapped_rows():
    rows = []
    for part, path in QUARANTINE.items():
        for q in read_jsonl(path):
            if q["reason"] == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE":
                rows.append((part, q))
    return rows


def abbreviations():
    """part -> pmid -> the paper's abbreviations, as each store's load_context builds them."""
    import r3b_store as rbs
    import r3c_store as rcs
    import r3e_store as res
    import r3f_store as rfs
    e = rbs.paper_abbreviations(rbs.EXTRACT_ITEMS)
    for p in (rcs.EXTRACT_ITEMS_C, res.EXTRACT_ITEMS_E):
        if os.path.exists(p):
            e.update(rbs.paper_abbreviations(p))
    f = rbs.paper_abbreviations(rfs.EXTRACT_ITEMS_F) if os.path.exists(rfs.EXTRACT_ITEMS_F) else {}
    return {"r3e": e, "r3f": f}


def judged_before():
    """{phrase: {constructs}} over readout reviews v2-v5 (an item with a verdict), as readout_v5.judged_pairs."""
    out = collections.defaultdict(set)
    for _v, run in REVIEWS:
        d = os.path.join(MM, "runs", run, "readout-review")
        done = {v["item_id"] for v in read_jsonl(os.path.join(d, "verdicts.jsonl"))}
        for t in read_jsonl(os.path.join(d, "items.jsonl")):
            if t["item_id"] in done:
                out[t["phrase"]].add(t["construct"])
    return out


def inventory_doc():
    import r3b_store as rbs
    import readout_v2 as rv2
    import readout_v3 as rv3
    from mmlib import Firewall, load_registry
    r1 = load_registry("r3-readouts-v1.json")
    cons = rv3.constructs_order(r1)
    v1, excl = rv2.v1_keys(r1)
    doc = read_json(CLEARED_V5)
    idx, amb = table_index(doc)
    in_table = ({rbs.readout_norm(r["phrase"]) for r in doc["table"]} | {rbs.readout_norm(m["phrase"]) for m in doc["multi"]}
                | {rbs.readout_norm(o["phrase"]) for k in ("own_name", "own_name_unused") for o in doc.get(k) or []})
    judged = judged_before()
    fw = Firewall()
    import r3b_resolve as rb
    rows = unmapped_rows()
    ab = abbreviations()
    by = collections.defaultdict(lambda: {"rows": 0, "by_run": collections.Counter(), "pmids": set(), "names": set(),
                                          "expanded": set()})
    key_mismatch = 0
    for part, q in rows:
        b = by[q["phrase"]]
        b["rows"] += 1
        b["by_run"][q["run"]] += 1
        b["pmids"].add(q["pmid"])
        name = q["statement"]["object"]["name"]
        b["names"].add(name)
        x = rb.expand(name, ab[part].get(q["pmid"], {}))
        key_mismatch += rbs.readout_norm(x) != q["phrase"]
        b["expanded"].add(x)
    if key_mismatch:
        raise ValueError(f"{key_mismatch} rows: readout_norm(expanded name) is not the stored phrase")
    phrases, states_ph, states_rows = [], collections.Counter(), collections.Counter()
    for ph in sorted(by, key=lambda p: (-by[p]["rows"], p)):
        b = by[ph]
        done = judged.get(ph) or set()
        m = match(sorted(b["expanded"]), idx, amb)
        if ph in v1:
            st = "V1_PHRASE"
        elif ph in excl:
            st = "EXCLUDED_ON_PURPOSE"
        elif ph in in_table:
            st = "TABLE_PHRASE"
        elif all(c in done for c in cons):
            st = "JUDGED_ALL_SEVEN"
        elif fw.hits(ph):
            st = "FIREWALL"
        elif m is not None and m["kind"] != "CONFLICT":
            st = "P1_MATCH"
        else:
            st = "TO_REVIEW"
        states_ph[st] += 1
        states_rows[st] += b["rows"]
        phrases.append({"phrase": ph, "rows": b["rows"], "rows_by_run": dict(sorted(b["by_run"].items())),
                        "pmids": len(b["pmids"]), "names_as_written": len(b["names"]), "p1_match": m,
                        "judged_before": [c for c in cons if c in done], "state": st,
                        "constructs_to_judge": [c for c in cons if c not in done] if st == "TO_REVIEW" else []})
    runs = collections.Counter(q["run"] for _p, q in rows)
    return {"schema": "mechmap/rsi2-inventory/v1", "brief": BRIEF + " T1 s1",
            "unit": "phrase = the store's normalised object-side behaviour measure (r3b_store.readout_norm of the name, "
                    "abbreviations expanded); row = one statement quarantined UNMAPPED_READOUT, cause NO_PHRASE",
            "inputs_sha256": {**{rel(p): sha_lf(p) for p in QUARANTINE.values()}, rel(CLEARED_V5): sha_lf(CLEARED_V5),
                              **{f"runs/{r}/readout-review/{n}": sha_lf(os.path.join(MM, "runs", r, "readout-review", n))
                                 for _v, r in REVIEWS for n in ("items.jsonl", "verdicts.jsonl")}},
            "p1_rule": "tools/rsi2_readout.py p1_key: readout_norm, bracketed abbreviations anywhere, every word "
                       "singular, hyphens and spaces removed; equality only",
            "state_rule": "readout_v5.candidates_doc's order: V1_PHRASE, EXCLUDED_ON_PURPOSE, TABLE_PHRASE (table v5 "
                          "row, multi or own-name phrase), JUDGED_ALL_SEVEN (reviews v2-v5), FIREWALL (terms-v1), "
                          "P1_MATCH, else TO_REVIEW (constructs not judged before)",
            "counts": {"rows": len(rows), "phrases": len(by),
                       "names_as_written": len({q["statement"]["object"]["name"] for _p, q in rows}),
                       "rows_by_run": dict(sorted(runs.items())),
                       "rows_by_part": dict(sorted(collections.Counter(p for p, _q in rows).items())),
                       "phrases_by_state": {s: states_ph.get(s, 0) for s in STATES},
                       "rows_by_state": {s: states_rows.get(s, 0) for s in STATES},
                       "p1_equal_keys": sum(1 for x in phrases if x["p1_match"]),
                       "phrases_judged_in_part_before": sum(1 for x in phrases if x["judged_before"]
                                                            and x["state"] == "TO_REVIEW")},
            "phrases": phrases}


def matches_doc(inv=None):
    inv = inv or read_json(INVENTORY)
    ms, kinds = [], collections.Counter()
    for x in inv["phrases"]:
        m = x["p1_match"]
        if m is None:
            continue
        kinds[m["kind"]] += 1
        if x["state"] == "P1_MATCH":
            ms.append({"phrase": x["phrase"], "rows": x["rows"], **m})
    doc = read_json(CLEARED_V5)
    aug = table_doc(doc, ms)
    return {"schema": "mechmap/rsi2-readout-matches/v1", "brief": BRIEF + " T1 s2 (P1)",
            "inventory_sha256": sha_lf(INVENTORY), "table": rel(CLEARED_V5), "table_sha256": sha_lf(CLEARED_V5),
            "rule": inv["p1_rule"], "source_label": SOURCE,
            "counts": {"equal_keys_by_kind": dict(sorted(kinds.items())), "matches": len(ms),
                       "rows": sum(m["rows"] for m in ms),
                       "table_rows_added": len(aug["table"]) - len(doc["table"]),
                       "multi_entries_added": len(aug["multi"]) - len(doc["multi"]),
                       "existing_entries_changed": 0, "table_unchanged": aug == doc},
            "matches": ms}


# ---------------------------------------------------------------- T2: the review set and its price (P4)
REVIEW_ITEMS = os.path.join(RUNS_RSI2, "review-items.jsonl")
REVIEW_PRICE = os.path.join(RUNS_RSI2, "review-price.json")
WORK_ITEMS = os.path.join(MM, "work", "items", "readout-review-rsi2.jsonl")
RATE_USD = 0.0022     # brief P4, from F4's measured rate
MARGIN = 0.15         # brief P4
CUTS = (0.5, 0.8)     # brief P4


def rsi2_item_id(construct, phrase):
    return "RR6-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def review_set(inv=None):
    """(full items, tracked rows, phrases in order) over the inventory's TO_REVIEW phrases in its order (rows
    descending, ties by phrase: brief P4), through tools/readout_v5.py build_items unchanged (one item per phrase and
    construct not judged before, constructs in r3-readouts-v1.json's order, slots MEASURE, CONSTRUCT_NAME and
    CONSTRUCT_DEFINITION from bridge-v1.json read only, task readout-review-v2, a firewall hit in a slot raises); the
    item id prefix is RR6- (review six, RSI-2) instead of RR5-, and the tracked rows keep item_id, phrase and construct."""
    import readout_v5 as rv5
    inv = inv or read_json(INVENTORY)
    phrases = [x for x in inv["phrases"] if x["state"] == "TO_REVIEW"]
    with rsi2_patched(rv5, item_id=rsi2_item_id):
        items, _tracked = rv5.build_items({"new": [{"phrase": x["phrase"], "constructs": x["constructs_to_judge"]}
                                                   for x in phrases]})
    tracked = [{"item_id": i["item_id"], "phrase": i["phrase"], "construct": i["construct"]} for i in items]
    return items, tracked, phrases


class rsi2_patched:
    def __init__(self, mod, **attrs):
        self.mod, self.attrs, self.old = mod, attrs, {}

    def __enter__(self):
        for k, v in self.attrs.items():
            self.old[k] = getattr(self.mod, k)
            setattr(self.mod, k, v)

    def __exit__(self, *exc):
        for k, v in self.old.items():
            setattr(self.mod, k, v)


def usd(n_items):
    return round(n_items * RATE_USD * (1 + MARGIN), 2)


def cut(phrases, target_rows):
    """The shortest prefix of the ordered review set whose rows reach target_rows, or None when even all do not."""
    rows = items = 0
    for i, x in enumerate(phrases, 1):
        rows += x["rows"]
        items += len(x["constructs_to_judge"])
        if rows >= target_rows:
            return {"phrases": i, "items": items, "rows": rows, "price_usd": usd(items)}
    return None


def price_doc(inv, tracked, phrases):
    c = inv["counts"]
    total_rows = c["rows"]
    rev_rows = sum(x["rows"] for x in phrases)
    excluded = [x for x in inv["phrases"] if x["state"] == "JUDGED_ALL_SEVEN"]
    ledgers = {}
    for v, run in (("v3", "P3C"), ("v5", "P3E")):
        ph = read_json(os.path.join(MM, "runs", run, "ledger.json"))["phases"][f"readout-review-{v}"]
        n = len(read_jsonl(os.path.join(MM, "runs", run, "readout-review", "items.jsonl")))
        ledgers[f"readout-review-{v}"] = {"costUsd": ph["costUsd"], "items": n}
    measured = sum(x["costUsd"] for x in ledgers.values()) / sum(x["items"] for x in ledgers.values())
    cuts = {}
    for f in CUTS:
        cuts[f"{int(f * 100)}pct_of_all_{total_rows}_rows"] = cut(phrases, f * total_rows) or {
            "reachable": False, "why": f"the review set covers {rev_rows} of {total_rows} rows "
                                       f"({round(rev_rows / total_rows, 4)}); the rest are JUDGED_ALL_SEVEN or "
                                       "EXCLUDED_ON_PURPOSE (inventory states)"}
        cuts[f"{int(f * 100)}pct_of_reviewable_{rev_rows}_rows"] = cut(phrases, f * rev_rows)
    return {"schema": "mechmap/rsi2-review-price/v1", "brief": BRIEF + " T2 s1 (P4)",
            "inventory_sha256": sha_lf(INVENTORY), "review_items": rel(REVIEW_ITEMS),
            "review_items_sha256": hashlib.sha256(it_text(tracked).encode("utf-8")).hexdigest(),
            "order": "phrases by descending row count, ties by phrase (brief P4); the items of a phrase together, "
                     "constructs in r3-readouts-v1.json's order",
            "item_rule": "tools/readout_v5.py build_items (unchanged): TO_REVIEW phrases x the constructs no earlier "
                         "review judged; task readout-review-v2 (registry/prompts/readout-review-v2.txt, unchanged); "
                         "firewall terms-v1 on every slot",
            "rate_usd_per_item": RATE_USD, "margin": MARGIN,
            "rate_measured_f4": {"ledgers": ledgers, "usd_per_item": round(measured, 6)},
            "price_rule": "items x rate x (1 + margin), rounded to the cent",
            "review_set": {"phrases": len(phrases), "items": len(tracked), "rows": rev_rows,
                           "share_of_all_rows": round(rev_rows / total_rows, 4), "price_usd": usd(len(tracked)),
                           "price_usd_without_margin": round(len(tracked) * RATE_USD, 2),
                           "items_by_constructs_per_phrase": dict(sorted(collections.Counter(
                               str(len(x["constructs_to_judge"])) for x in phrases).items()))},
            "cut_points": cuts,
            "not_in_the_set": {
                "JUDGED_ALL_SEVEN": {"phrases": len(excluded), "rows": sum(x["rows"] for x in excluded),
                                     "items_if_rejudged": 7 * len(excluded), "price_usd_if_rejudged": usd(7 * len(excluded)),
                                     "note": "already judged against every construct by reviews v2-v5 and entered for "
                                             "none; readout_v5's candidate rule never sends them again"},
                "EXCLUDED_ON_PURPOSE": {"phrases": c["phrases_by_state"]["EXCLUDED_ON_PURPOSE"],
                                        "rows": c["rows_by_state"]["EXCLUDED_ON_PURPOSE"]},
                "P1_MATCH": {"phrases": c["phrases_by_state"]["P1_MATCH"], "rows": c["rows_by_state"]["P1_MATCH"]}},
            "model_calls": 0}


def it_text(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


# ---------------------------------------------------------------- self-test
def selftest():
    import r3b_store as rbs
    import r3d_store as rds
    bad = []

    def ok(cond, what):
        print(("ok   " if cond else "FAIL ") + what)
        if not cond:
            bad.append(what)
    eq = [("Head-twitches (HTR)", "head twitch"), ("head twitches", "head-twitch"), ("pre-pulse inhibition", "prepulse inhibition"),
          ("Rearings", "rearing"), ("anxiety-like behaviours", "anxiety like behavior"),
          ("number of rears (NR) in the open field", "numbers of rear in the open-field"),
          ("vacuous chewing movements [VCMs]", "vacuous chewing movement"), ("Activities", "activity")]
    for a, b in eq:
        ok(p1_key(a) == p1_key(b), f"equal: {a!r} == {b!r}")
    ne = [("contralateral turning", "contralateral turning behavior"), ("self grooming behavior", "grooming behavior"),
          ("locomotion (24 h)", "locomotion"), ("deltaFosB", "FosB"), ("ipsilateral circling", "contralateral circling"),
          ("behavioral supersensitivity", "behavioral supersensitivity to apomorphine"), ("PPI", "prepulse inhibition")]
    for a, b in ne:
        ok(p1_key(a) != p1_key(b), f"not equal (no word dropped, no synonym): {a!r} != {b!r}")
    doc = {"table": [{"phrase": "head twitch", "construct": "construct:a", "direction": "SAME_DIRECTION", "source": "v1"},
                     {"phrase": "rearing", "construct": "construct:b", "direction": "SAME_DIRECTION", "source": "v2"},
                     {"phrase": "rearings frequency", "construct": "construct:c", "direction": "SAME_DIRECTION", "source": "v2"},
                     {"phrase": "rearing frequency", "construct": "construct:d", "direction": "SAME_DIRECTION", "source": "v3"},
                     {"phrase": "grooming bouts", "construct": "construct:a", "direction": "SAME_DIRECTION", "source": "v2"},
                     {"phrase": "grooming bout", "construct": "construct:a", "direction": "OPPOSITE_DIRECTION", "source": "v3"}],
           "multi": [{"phrase": "hyperactivity", "constructs": [
               {"construct": "construct:a", "copy": "c1", "direction": "SAME_DIRECTION", "source": "v2"},
               {"construct": "construct:b", "copy": "c2", "direction": "SAME_DIRECTION", "source": "v2"}]}],
           "own_name": [], "own_name_unused": [{"phrase": "motor output", "construct": "construct:c"}]}
    idx, amb = table_index(doc)
    m = match("head-twitches", idx, amb)
    ok(m and m["kind"] == "SINGLE" and m["constructs"] == [["construct:a", "SAME_DIRECTION"]], "SINGLE carries construct and direction")
    m = match("hyper-activity", idx, amb)
    ok(m and m["kind"] == "MULTI" and len(m["constructs"]) == 2, "a multi entry keeps all its constructs")
    m = match("rearing-frequency", idx, amb)
    ok(m and m["kind"] == "MULTI" and [c for c, _d in m["constructs"]] == ["construct:c", "construct:d"],
       "two table rows with different constructs keep both (MULTI_READOUT)")
    m = match("grooming-bouts", idx, amb)
    ok(m and m["kind"] == "CONFLICT", "one construct with two directions is a CONFLICT, no match")
    ok(match("motor outputs", idx, amb)["kind"] == "CONFLICT", "a key on the AMBIGUOUS list is no match")
    ok(match("locomotor sensitization", idx, amb) is None, "no equal key, no match")
    ok(match(["rearings", "rearing frequencies"], idx, amb)["kind"] == "CONFLICT",
       "names of one store key reaching different table entries are a CONFLICT")
    ok(match(["head twitches", "locomotor sensitization"], idx, amb)["kind"] == "CONFLICT",
       "names of one store key of which only some reach the table are a CONFLICT")
    ok(match(["head twitches", "Head-twitch (HTR)"], idx, amb)["kind"] == "SINGLE", "names agreeing on one entry match")
    order = ["construct:a", "construct:b", "construct:c", "construct:d"]
    ms = [{"phrase": "head twitche", "kind": "SINGLE", "constructs": [["construct:a", "SAME_DIRECTION"]]},
          {"phrase": "rearing frequence", "kind": "MULTI", "constructs": [["construct:d", "SAME_DIRECTION"], ["construct:c", "SAME_DIRECTION"]]}]
    aug = table_doc(doc, ms, order)
    single, multi, _amb = rds.table_v4(aug)
    ok(single.get("head twitche") == ("construct:a", "SAME_DIRECTION"), "an added row is found by the store's single lookup")
    ok([c for _cp, c, _d in multi.get("rearing frequence", [])] == ["construct:c", "construct:d"], "an added multi entry is found by the store's multi lookup, constructs in order")
    s0, m0, _a0 = rds.table_v4(doc)
    ok(all(single.get(k) == v for k, v in s0.items()) and all(multi.get(k) == v for k, v in m0.items()),
       "every existing single and multi lookup is unchanged")
    ok(table_doc(doc, [], order) == doc, "no match: the table is unchanged")
    try:
        table_doc(doc, [{"phrase": "rearing", "kind": "SINGLE", "constructs": [["construct:a", "SAME_DIRECTION"]]}], order)
        ok(False, "a match on an existing key is refused")
    except ValueError:
        ok(True, "a match on an existing key is refused")
    for p in ("head twitche", "rearing frequence", "anxiety like behavior"):
        ok(rbs.readout_norm(p) == p, f"readout_norm is idempotent on the store key {p!r}")
    print("rsi2_readout selftest:", "PASS" if not bad else f"FAIL ({len(bad)})")
    return 0 if not bad else 1


def main():
    a = sys.argv[1:]
    chk = "--check" in a
    rsi2_guard.install(network=False)
    if a[:1] == ["selftest"]:
        sys.exit(selftest())
    if a[:1] == ["inventory"]:
        doc = inventory_doc()
        rc = write_or_check(INVENTORY, dump(doc), chk)
        print(json.dumps(doc["counts"]))
        sys.exit(rc)
    if a[:1] == ["matches"]:
        doc = matches_doc()
        rc = write_or_check(MATCHES, dump(doc), chk)
        print(json.dumps(doc["counts"]))
        sys.exit(rc)
    if a[:1] == ["review"]:
        inv = read_json(INVENTORY)
        items, tracked, phrases = review_set(inv)
        doc = price_doc(inv, tracked, phrases)
        rc = write_or_check(REVIEW_ITEMS, it_text(tracked), chk)
        rc |= write_or_check(REVIEW_PRICE, dump(doc), chk)
        rc |= write_or_check(WORK_ITEMS, it_text(items), chk)
        print(json.dumps({k: doc[k] for k in ("review_set", "cut_points", "not_in_the_set")}))
        sys.exit(rc)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
