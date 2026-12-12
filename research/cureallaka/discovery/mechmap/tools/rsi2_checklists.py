"""RSI-2 T7: the two blind-check lists, built from store/rsi2 and the build's own records (json and jsonl only).

    py -B discovery/mechmap/tools/rsi2_checklists.py write     # -> runs/RSI-2/m5-pairs.json, runs/RSI-2/readout-check.json
    py -B discovery/mechmap/tools/rsi2_checklists.py --check   # rebuild both in memory, compare bytes with the files
    py -B discovery/mechmap/tools/rsi2_checklists.py --dry     # build both in memory, print counts only, write nothing

m5-pairs.json (brief §1 ruling 5, D-179): every distinct (end, mention, id) on the subject and object ends of store/rsi2's
RSI2_CANDIDATE statements (as many as its manifest's counts.new_statements, D-190), with its statements and rows (qkeys), the id's kind and label (store/rsi2/entities.jsonl),
its hop and the flags below. The mention is the build's own name for the end (`names.SUBJECT` / `names.READOUT` of the
statement's line in run1's r3e/r3f `work/mentions.jsonl`), kept under the key `mention`, never `name` (D-059).
  hop      The build's records of how it resolved the mention: the run1 rule-hits.jsonl (r3e, r3f) and v5-hits.jsonl lines
           of the statement's part whose (name, id) is the end's (mention, id), or, for a var: end, the (mention, the id's
           entity part); each labelled `<log>/<part>:<rule | sources[/cls]>:<state>`. An end with no such line gets
           "NOT_RECORDED" (D-179): nothing is recomputed, and the orchestrator's blind reading of the label against the
           mention is that pair's check. `other_lines` lists, by label only, lines that share the mention or the id but
           not both, or sit in the other part; they are not the end's hop.
  F1       the pair is carried by >= 10% or >= 5 of the new statements.
  F2       a superset of ruling 5's F2: the mention is <= 5 characters and shares no content word with the label. The
           matched field and the abbreviation's long form are not tested (that needs the resolver's field and the
           sentence; this tool recomputes nothing and reads no sentence text), so every such short mention is listed.
  F3       a superset of "a ChEBI role or class": every chebi: end (or var: end on a chebi: entity); no ChEBI ontology
           is available offline, so the reading decides.
  label_missing  the label is None or empty (charter M5: listed for a label lookup).
  base_statements  how many of store/rsi2's base (non-candidate) statements carry the same (end, mention, id) in run1's
           mentions (context only; not a verdict).
readout-check.json: random.Random("2026-10-24").sample of 20 of the admitted rows (sorted qkeys), plus every admitted
row of a multi phrase; per row: qkey, B2 rank and first item id (runs/B2/readout.json by_phrase, its first_item's phrase
from runs/RSI-2/review-items.jsonl), the phrase (the cleared table's rsi2-b2 entry the row's readout mention, case- and
space-sensitive, names by exact string, as B2's by_phrase key does; D-181), and per statement its stmt_id, construct and direction from runs/RSI-2/readouts-rsi2-cleared.json.

No verdicts: nothing here marks a pair. No slot, quote or sentence text: hit lines' `ctx` is dropped on read; outputs
hold ids, qkeys, short names (mentions, phrases, labels), counts and sha256. No chain module is imported; no network.
Sorted keys, indent 1, LF. Both outputs are refused if any key is in the privacy gate's IDENTITY_KEYS (read by ast).
"""
import argparse
import ast
import collections
import hashlib
import json
import os
import random
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(TOOLS)
ROOT = os.path.dirname(os.path.dirname(MM))
GATE = os.path.join(ROOT, "evaluation", "gates", "gate_privacy.py")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-24.md T7 (§1 ruling 5; D-178, D-179, D-181, D-190)"
RUN1 = "work/rsi2/run1"
PARTS = ("r3e", "r3f")
STORE_ST = "store/rsi2/statements-b.jsonl"
STORE_ENT = "store/rsi2/entities.jsonl"
BUILD = RUN1 + "/rsi2/build.json"
MENTIONS = {p: f"{RUN1}/chain10/build/{p}/work/mentions.jsonl" for p in PARTS}
RULE_HITS = {p: f"{RUN1}/chain10/build/{p}/rule-hits.jsonl" for p in PARTS}
V5_HITS = RUN1 + "/chain10/build/v5-hits.jsonl"
CLEARED = "runs/RSI-2/readouts-rsi2-cleared.json"
REVIEW_ITEMS = "runs/RSI-2/review-items.jsonl"
B2 = "runs/B2/readout.json"
OUT_PAIRS = "runs/RSI-2/m5-pairs.json"
OUT_READOUT = "runs/RSI-2/readout-check.json"
SOURCE = "rsi2-b2"
CANDIDATE = "RSI2_CANDIDATE"
STORE_MAN = "store/rsi2/manifest.json"
with open(os.path.join(MM, *STORE_MAN.split("/")), encoding="utf-8") as _f:
    _COUNTS = json.load(_f)["counts"]   # proved against the store by rsi2_store.py --check (D-190)
N_EXPECTED = _COUNTS["new_statements"]    # distinct new statements (D-190; was a pin, D-176)
ROWS_EXPECTED = _COUNTS["rows_admitted"]  # admitted rows (D-190; was a pin, D-176)
SEED = "2026-10-24"
SAMPLE = 20
F1_SHARE, F1_MIN = 0.10, 5
F2_MAX = 5
STOP = frozenset("a an and as at by for from in into of on or the to via with".split())

INPUTS = [STORE_ST, STORE_ENT, STORE_MAN, BUILD, *MENTIONS.values(), *RULE_HITS.values(), V5_HITS, CLEARED, REVIEW_ITEMS, B2]


def fail(msg):
    sys.exit(f"rsi2_checklists: {msg}")


def need(cond, msg):
    if not cond:
        fail(msg)


def path(rel):
    return os.path.join(MM, *rel.split("/"))


def load_json(rel):
    with open(path(rel), encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(rel):
    with open(path(rel), encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def sha256(rel):
    with open(path(rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def fold(s):
    return " ".join((s or "").casefold().split())


def content_words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").casefold())
            if len(w) >= 2 and re.search(r"[a-z]", w) and w not in STOP}


def var_entity(eid):
    """The entity part of a var: id (var:<entity>|<place>|<property>), else None."""
    return eid[4:].split("|")[0] if eid.startswith("var:") else None


def identity_keys():
    """The privacy gate's IDENTITY_KEYS, read by ast (never imported)."""
    with open(GATE, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "IDENTITY_KEYS" for t in node.targets):
            return frozenset(ast.literal_eval(node.value))
    fail("IDENTITY_KEYS not found in the privacy gate")


def all_keys(doc):
    if isinstance(doc, dict):
        for k, v in doc.items():
            yield k
            yield from all_keys(v)
    elif isinstance(doc, list):
        for v in doc:
            yield from all_keys(v)


def dump(doc):
    return (json.dumps(doc, sort_keys=True, indent=1) + "\n").encode("ascii")


# ---------------------------------------------------------------- inputs
def candidates():
    st = load_jsonl(STORE_ST)
    cand = {s["stmt_id"]: s for s in st if s.get("rsi2")}
    need(len(cand) == N_EXPECTED, f"{len(cand)} rsi2 lines in {STORE_ST}, expected {N_EXPECTED}")
    need(all(CANDIDATE in json.dumps(s["rsi2"]) for s in cand.values()), f"an rsi2 block without {CANDIDATE}")
    base = {s["stmt_id"]: s for s in st if not s.get("rsi2")}
    return cand, base


def admitted_rows(cand):
    rows = load_json(BUILD)["rows"]
    adm = {q: r for q, r in rows.items() if r.get("outcome") == "ADMITTED"}
    need(len(adm) == ROWS_EXPECTED, f"{len(adm)} ADMITTED rows in {BUILD}, expected {ROWS_EXPECTED}")
    need(all(r.get("added") for r in adm.values()), "an ADMITTED row with no added statement")
    added = {s for r in adm.values() for s in r["added"]}
    need(added == set(cand), f"the admitted rows' statements ({len(added)}) are not the {len(cand)} candidates")
    return {q: list(r["added"]) for q, r in adm.items()}


def mentions(stmt_ids):
    """stmt_id -> (part, SUBJECT mention, READOUT mention), for the statements asked."""
    out = {}
    for part, rel in MENTIONS.items():
        for m in load_jsonl(rel):
            if m["stmt_id"] in stmt_ids:
                need(m["stmt_id"] not in out, f"two mention lines for {m['stmt_id']}")
                out[m["stmt_id"]] = (part, m["names"].get("SUBJECT"), m["names"].get("READOUT"))
    return out


def hit_lines():
    """Every rule-hits / v5-hits line as (label, part, name, id); ctx is dropped on read."""
    out = []
    for part, rel in RULE_HITS.items():
        for h in load_jsonl(rel):
            h.pop("ctx", None)
            out.append((f"rule-hits/{part}:{h.get('rule')}:{h.get('state')}", part, h.get("name"), h.get("id")))
    for h in load_jsonl(V5_HITS):
        h.pop("ctx", None)
        field = "+".join(h.get("sources") or []) + (f"/{h['cls']}" if h.get("cls") else "")
        out.append((f"v5-hits/{h.get('part')}:{field}:{h.get('state')}", h.get("part"), h.get("name"), h.get("id")))
    return out


# ---------------------------------------------------------------- m5-pairs
def build_pairs():
    cand, base = candidates()
    rows = admitted_rows(cand)
    ments = mentions(set(cand) | set(base))
    need(all(s in ments for s in cand), "a candidate statement with no mention line")
    ents = {e["id"]: e for e in load_jsonl(STORE_ENT)}
    hits = hit_lines()
    by_name = collections.defaultdict(set)
    by_id = collections.defaultdict(set)
    for i, h in enumerate(hits):
        by_name[h[2]].add(i)
        by_id[h[3]].add(i)
    stmt_rows = collections.defaultdict(set)
    for q, sids in rows.items():
        for s in sids:
            stmt_rows[s].add(q)

    pairs = {}
    for sid, s in cand.items():
        part, subj, readout = ments[sid]
        for end, mention in (("subject", subj), ("object", readout)):
            need(isinstance(mention, str) and mention.strip(), f"{sid}: no {end} mention")
            p = pairs.setdefault((end, mention, s[end]["id"]), {"stmts": set(), "parts": set()})
            p["stmts"].add(sid)
            p["parts"].add(part)
    base_count = collections.Counter()
    for sid, s in base.items():
        if sid in ments:
            _, subj, readout = ments[sid]
            base_count[("subject", subj, s["subject"]["id"])] += 1
            base_count[("object", readout, s["object"]["id"])] += 1

    out = []
    for (end, mention, eid), p in pairs.items():
        ent_id = var_entity(eid)
        targets = {eid} | ({ent_id} if ent_id else set())
        hop, other = collections.Counter(), collections.Counter()
        for i in sorted(by_name.get(mention, set()).union(*(by_id.get(t, set()) for t in targets))):
            label, hpart, hname, hid = hits[i]
            if hname == mention and hid in targets and hpart in p["parts"]:
                hop[(label, "exact" if hid == eid else "var_entity")] += 1
            elif hname == mention and hid in targets:
                other[(label, "same_mention_and_id_other_part")] += 1
            elif hname == mention:
                other[(label, "same_mention_other_id")] += 1
            else:
                other[(label, "same_id_other_mention")] += 1
        ent = ents.get(eid) or {}
        label = ent.get("label")
        n = len(p["stmts"])
        f1 = n >= F1_MIN or n >= F1_SHARE * len(cand)
        f2 = len(mention.strip()) <= F2_MAX and not (content_words(mention) & content_words(label))
        f3 = eid.startswith("chebi:") or bool(ent_id and ent_id.startswith("chebi:"))
        hop_labels = sorted({k[0] for k in hop})
        out.append({
            "end": end,
            "mention": mention,
            "id": eid,
            "kind": ent.get("kind"),
            "label": label,
            "label_missing": not (isinstance(label, str) and label.strip()),
            "statements": sorted(p["stmts"]),
            "n_statements": n,
            "rows": sorted({q for s in p["stmts"] for q in stmt_rows[s]}),
            "parts": sorted(p["parts"]),
            "hop": "; ".join(hop_labels) if hop_labels else "NOT_RECORDED",
            "hop_lines": [{"label": k[0], "match": k[1], "lines": v} for k, v in sorted(hop.items())],
            "other_lines": [{"label": k[0], "relation": k[1], "lines": v} for k, v in sorted(other.items())],
            "flags": [f for f, on in (("F1", f1), ("F2", f2), ("F3", f3)) if on],
            "base_statements": base_count.get((end, mention, eid), 0),
        })
    out.sort(key=lambda r: (r["end"] != "subject", r["id"], r["mention"]))

    def tally(pred):
        return sum(1 for r in out if pred(r))
    counts = {
        "candidates": len(cand),
        "admitted_rows": len(rows),
        "pairs": len(out),
        "pairs_by_end": dict(collections.Counter(r["end"] for r in out)),
        "flagged_F1": tally(lambda r: "F1" in r["flags"]),
        "flagged_F2": tally(lambda r: "F2" in r["flags"]),
        "flagged_F3": tally(lambda r: "F3" in r["flags"]),
        "flagged_any": tally(lambda r: r["flags"]),
        "hop_not_recorded": tally(lambda r: r["hop"] == "NOT_RECORDED"),
        "hop_not_recorded_by_end": dict(collections.Counter(r["end"] for r in out if r["hop"] == "NOT_RECORDED")),
        "hop_var_entity": tally(lambda r: any(h["match"] == "var_entity" for h in r["hop_lines"])),
        "label_missing": tally(lambda r: r["label_missing"]),
        "pairs_in_base": tally(lambda r: r["base_statements"]),
    }
    doc = {
        "schema": "mechmap/rsi2/m5-pairs/v1",
        "brief": BRIEF,
        "store": "store/rsi2",
        "unit": f"one pair = one distinct (end, mention, id) on the subject or object end of the {N_EXPECTED} RSI2_CANDIDATE "
                "statements; statements are store stmt_ids, rows are the admitted rows' qkeys (build.json rows[qkey].added)",
        "rules": {
            "hop": "run1 rule-hits.jsonl / v5-hits.jsonl lines of the statement's part with (name, id) = (mention, id), or "
                   "(mention, the var: id's entity part); else NOT_RECORDED (D-179: nothing recomputed; the blind reading "
                   "of the label against the mention is the pair's check)",
            "F1": f"carried by >= 10% or >= 5 of the {N_EXPECTED} statements",
            "F2": "superset: mention <= 5 characters sharing no content word with the label; field and long form not tested",
            "F3": "superset: every chebi: end (or var: end on a chebi: entity); role or class decided by the reading",
            "label_missing": "label None or empty (listed for a label lookup)",
            "base_statements": "store/rsi2 base statements with the same (end, mention, id) in run1's mentions; context, not a verdict",
        },
        "inputs_sha256": {rel: sha256(rel) for rel in INPUTS if rel not in (CLEARED, REVIEW_ITEMS, B2)},
        "counts": counts,
        "pairs": out,
    }
    return doc


# ---------------------------------------------------------------- readout-check
def build_readout():
    cand, _ = candidates()
    rows = admitted_rows(cand)
    # A row's phrase is the `phrase` of its UNMAPPED_READOUT / NO_PHRASE line in a3-1's chain10 quarantine, the store
    # key the RSI-2 table was built on (rsi2_readout.py:181-187, :226-227); joined by qkey, built as rsi6_store.qkey
    # builds it, then to the table and B2 by string equality, no normalisation, no chain import (D-181 ruling 1).
    quarantine = [f"work/a3/a3-1/run1/chain10/build/{p}/work/quarantine.jsonl" for p in PARTS]
    phrase_of = {}
    for rel in quarantine:
        for q in load_jsonl(rel):
            if q["reason"] == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE":
                k = f"{q['run']}:{q['pmid']}:{q['index']}"
                need(phrase_of.setdefault(k, q["phrase"]) == q["phrase"], f"{k}: two phrases in the a3-1 quarantine")
    cleared = load_json(CLEARED)
    single = collections.defaultdict(list)
    for t in cleared["table"]:
        if t.get("source") == SOURCE:
            single[t["phrase"]].append(t)
    multi = collections.defaultdict(list)
    for e in cleared["multi"]:
        cs = [c for c in e["constructs"] if c.get("source") == SOURCE]
        if cs:
            multi[e["phrase"]].append(cs)
    item_phrase = {}
    for it in load_jsonl(REVIEW_ITEMS):
        item_phrase.setdefault(it["item_id"], it["phrase"])
    b2 = {}
    for e in load_json(B2)["by_phrase"]:
        ph = item_phrase.get(e["first_item"])
        need(ph is not None, f"B2 first_item {e['first_item']} not in {REVIEW_ITEMS}")
        need(ph not in b2, "two B2 by_phrase entries for one phrase")
        b2[ph] = (e["rank"], e["first_item"])

    recs = {}
    for q, sids in rows.items():
        need(q in phrase_of, f"{q}: no UNMAPPED_READOUT / NO_PHRASE line in the a3-1 quarantine")
        phrase = phrase_of[q]
        is_multi = phrase in multi
        need(is_multi != (phrase in single), f"{q}: its phrase is in {'both' if is_multi else 'neither'} of the "
                                              f"rsi2-b2 table and multi entries")
        need(not is_multi or len(multi[phrase]) == 1, f"{q}: two multi entries for its phrase")
        need(phrase in b2, f"{q}: its phrase has no B2 by_phrase entry")
        entries = multi[phrase][0] if is_multi else single[phrase]
        stmts = []
        for s in sorted(sids):
            obj = cand[s]["object"]["id"]
            hit = [c for c in entries if c["construct"] == obj]
            need(len(hit) == 1, f"{q}: {len(hit)} rsi2-b2 entries for statement {s}'s construct")
            stmts.append({"stmt_id": s, "construct": obj, "direction": hit[0]["direction"]})
        rank, first = b2[phrase]
        recs[q] = {"qkey": q, "phrase": phrase, "b2_rank": rank, "first_item_id": first, "multi": is_multi,
                   "statements": stmts}
    need(len(recs) == len(rows) == ROWS_EXPECTED, f"{len(recs)} of {len(rows)} admitted rows joined")
    order = sorted(recs)
    sample = set(random.Random(SEED).sample(order, SAMPLE))
    listed = [dict(recs[q], sampled=q in sample) for q in order if q in sample or recs[q]["multi"]]
    counts = {
        "admitted_rows": len(rows),
        "rows_joined": len(recs),
        "multi_rows": sum(r["multi"] for r in recs.values()),
        "sampled": len(sample),
        "sampled_multi": sum(recs[q]["multi"] for q in sample),
        "rows_listed": len(listed),
        "rows_listed_multi": sum(r["multi"] for r in listed),
        "statements_listed": sum(len(r["statements"]) for r in listed),
    }
    return {
        "schema": "mechmap/rsi2/readout-check/v1",
        "brief": BRIEF,
        "store": "store/rsi2",
        "rule": f'random.Random("{SEED}").sample of {SAMPLE} of the {ROWS_EXPECTED} admitted rows (qkeys sorted), plus '
                f"every admitted row of a multi phrase; a row's phrase is the phrase of its UNMAPPED_READOUT / NO_PHRASE "
                f"line in a3-1's chain10 quarantine (qkey run:pmid:index), joined by string equality to {CLEARED} "
                f"({SOURCE} entries: construct and direction) and to {B2} by_phrase (B2 rank and first item id)",
        "seed": SEED,
        "inputs_sha256": {rel: sha256(rel) for rel in (STORE_ST, BUILD, *quarantine, CLEARED, REVIEW_ITEMS, B2)},
        "counts": counts,
        "rows": listed,
    }


# ---------------------------------------------------------------- main
def build_all():
    docs = {OUT_PAIRS: build_pairs(), OUT_READOUT: build_readout()}
    keys = identity_keys()
    for rel, doc in docs.items():
        hits = sorted({k for k in all_keys(doc) if k in keys})
        need(not hits, f"{rel}: IDENTITY_KEYS keys {hits[:5]}")
    return {rel: dump(doc) for rel, doc in docs.items()}, docs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["write"], help="write both lists")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="rebuild both lists in memory and compare bytes")
    g.add_argument("--dry", action="store_true", help="build both lists in memory and print counts only")
    a = ap.parse_args()
    if sum((a.cmd == "write", a.check, a.dry)) != 1:
        ap.error("give exactly one of write, --check, --dry")
    blobs, docs = build_all()
    if a.dry:
        for rel, doc in docs.items():
            print(f"{rel} (dry, not written): {len(blobs[rel])} bytes; counts {json.dumps(doc['counts'], sort_keys=True)}")
        return 0
    if a.check:
        bad = 0
        for rel, blob in blobs.items():
            if not os.path.exists(path(rel)):
                print(f"{rel} --check: MISSING")
                bad += 1
                continue
            with open(path(rel), "rb") as f:
                same = f.read() == blob
            print(f"{rel} --check: {'identical' if same else 'DIFFERENT'}")
            bad += not same
        return 1 if bad else 0
    for rel, blob in blobs.items():
        with open(path(rel), "wb") as f:
            f.write(blob)
        lines = blob.count(b"\n")
        print(f"wrote {rel}: {lines} lines, sha256 {hashlib.sha256(blob).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
