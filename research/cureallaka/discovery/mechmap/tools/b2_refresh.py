"""B2 refresh check (HANDOFF-2026-10-20d T1, fact F1). Counts only: no model call, no network, no store written.

    py -B discovery/mechmap/tools/b2_refresh.py [--check]    # runs/B2/refresh.json

F1 is recomputed from the files and every figure compared with the brief's (F1 below, from b2-plan PLAN.md §1); any
difference exits 1 and prints the differing keys with both counts. Prints counts and ids only, never a phrase, a name,
a quote or an abstract, and refresh.json holds none either. Paths, sha_lf and the item id are rsi2_readout's own.
- inputs: the 10-13 quarantine inputs (work/rsi1/build/{r3e,r3f}/work/quarantine.jsonl, gitignored) hash as
  runs/RSI-2/inventory.json `inputs_sha256` records them (sha_lf: sha256 after CRLF -> LF; the raw sha256 beside it).
- review set: the inventory's TO_REVIEW phrases give phrases, rows and items (constructs_to_judge), the rows recounted
  per phrase from the 10-13 quarantine; runs/RSI-2/review-items.jsonl gives items, phrases, (phrase, construct) pairs,
  ids and order (P3), each equal to the inventory's, and its sha_lf equals review-price.json `review_items_sha256`;
  the gitignored text twin (work/items/readout-review-rsi2.jsonl) holds the same ids in the same order (ids only read).
- quarantine of record: work/rsi4/build/{r3e,r3f}/work/quarantine.jsonl, the file the chain reads at rsi10
  (rsi4_store.BUILD -> rsi6_store.RSI4_BUILD -> rsi10_store build_chain's S6.quarantine_rows(S6.RSI4_BUILD); the lines
  are found in the source text, not imported). Its UNMAPPED_READOUT / NO_PHRASE rows by part and run; their phrase keys
  against the inventory's; their rows by inventory state; the review set's rows recounted per phrase. Each 10-13 row is
  looked up on (run, pmid, subject name, object name): STILL_NO_PHRASE, OTHER_REASON or ABSENT; and the two NO_PHRASE
  multisets on (run, pmid, phrase, subject name, object name) must be equal.
- not mapped later: store/rsi10/statements-b.jsonl (store/rsi9's lines plus rsi10's): records and RSI-origin blocks
  counted; the rsi6 and rsi10 blocks' `row` (the quarantine qkey run:pmid:index) against the NO_PHRASE qkeys of the
  quarantine of record.
No wall-clock in the output.
"""
import collections
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi2_readout as r2  # noqa: E402  (read only: its paths, helpers and item id; imports rsi2_guard)

MM = r2.MM
OUT = os.path.join(MM, "runs", "B2", "refresh.json")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20d.md"
PARTS = ("r3e", "r3f")
RECORD = {part: os.path.join(MM, "work", "rsi4", "build", part, "work", "quarantine.jsonl") for part in PARTS}
RSI10 = os.path.join(MM, "store", "rsi10", "statements-b.jsonl")
CODE_POINTS = (("tools/rsi4_store.py", 'WORK_RSI4 = os.path.join(MM, "work", "rsi4")'),
               ("tools/rsi4_store.py", 'BUILD = os.path.join(WORK_RSI4, "build")'),
               ("tools/rsi6_store.py", "RSI4_BUILD = r4st.BUILD"),
               ("tools/rsi6_store.py", 'os.path.join(root, p, "work", "quarantine.jsonl")'),
               ("tools/rsi10_store.py", "S6.quarantine_rows(S6.RSI4_BUILD)"))
BLOCKS = ("rsi1", "rsi3", "rsi4", "rsi6", "rsi8", "rsi8b", "rsi9", "rsi10", "r1cg")
F1 = {"inputs.sha256_lf_equal": 2,
      "review_set.phrases": 512, "review_set.rows": 711, "review_set.items": 3559,
      "review_set.phrases_by_rows": {"1": 376, "2": 101, "3": 20, "4": 9, "5": 2, "6": 2, "7": 1, "8": 1},
      "review_set.items_by_constructs_per_phrase": {"1": 2, "2": 2, "4": 1, "7": 507},
      "review_set.inventory_order_is_p3": True,
      "review_set.rows_recounted_10_13": 711, "review_set.phrases_rows_differ_10_13": 0,
      "review_items.items": 3559, "review_items.item_ids_distinct": 3559, "review_items.phrases": 512,
      "review_items.pairs_equal_inventory": True, "review_items.item_id_mismatches": 0,
      "review_items.order_equal_p3": True, "review_items.sha256_lf_equal_review_price": True,
      "review_items.text_twin_ids_equal": True, "inventory.sha256_lf_equal_review_price": True,
      "quarantine_of_record.code_points_found": len(CODE_POINTS),
      "quarantine_of_record.no_phrase_rows": 1424,
      "quarantine_of_record.no_phrase_by_part": {"r3e": 1392, "r3f": 32},
      "quarantine_of_record.no_phrase_by_run": {"P3A": 659, "P3C": 550, "P3E": 183, "P5N": 32},
      "quarantine_of_record.phrases": 862, "quarantine_of_record.phrases_outside_inventory": 0,
      "quarantine_of_record.inventory_phrases_without_row": 0,
      "quarantine_of_record.rows_by_inventory_state": {"EXCLUDED_ON_PURPOSE": 7, "JUDGED_ALL_SEVEN": 706,
                                                       "TO_REVIEW": 711},
      "quarantine_of_record.review_set_rows": 711, "quarantine_of_record.review_set_phrases_rows_differ": 0,
      "row_match_10_13.rows": 1424, "row_match_10_13.STILL_NO_PHRASE": 1424, "row_match_10_13.OTHER_REASON": 0,
      "row_match_10_13.ABSENT": 0, "row_match_10_13.multiset_equal": True,
      "rsi10_store.block_rows_in_no_phrase_qkeys": 0}


def sha_raw(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def no_phrase(path):
    return [q for q in r2.read_jsonl(path) if q["reason"] == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE"]


def row_key(q):
    st = q["statement"]
    return (q["run"], str(q["pmid"]), st["subject"]["name"], st["object"]["name"])


def counted(c):
    return {str(k): v for k, v in sorted(c.items())}


def refresh_doc():
    inv = r2.read_json(r2.INVENTORY)
    price = r2.read_json(r2.REVIEW_PRICE)
    state = {x["phrase"]: x["state"] for x in inv["phrases"]}
    tr = [x for x in inv["phrases"] if x["state"] == "TO_REVIEW"]
    tr_rows = {x["phrase"]: x["rows"] for x in tr}

    inputs = {}
    for path in r2.QUARANTINE.values():
        rec = inv["inputs_sha256"].get(r2.rel(path))
        lf = r2.sha_lf(path)
        inputs[r2.rel(path)] = {"bytes": os.path.getsize(path), "sha256_raw": sha_raw(path), "sha256_lf": lf,
                                "inventory_sha256": rec, "equal": lf == rec}

    old = [q for path in r2.QUARANTINE.values() for q in no_phrase(path)]
    old_rows = collections.Counter(q["phrase"] for q in old)
    review_set = {"phrases": len(tr), "rows": sum(tr_rows.values()),
                  "items": sum(len(x["constructs_to_judge"]) for x in tr),
                  "phrases_by_rows": counted(collections.Counter(x["rows"] for x in tr)),
                  "items_by_constructs_per_phrase": counted(collections.Counter(len(x["constructs_to_judge"])
                                                                                for x in tr)),
                  "inventory_order_is_p3": [x["phrase"] for x in tr] == sorted(tr_rows, key=lambda p: (-tr_rows[p], p)),
                  "rows_recounted_10_13": sum(old_rows[p] for p in tr_rows),
                  "phrases_rows_differ_10_13": sum(old_rows[p] != n for p, n in tr_rows.items())}

    items = r2.read_jsonl(r2.REVIEW_ITEMS)
    want = [(x["phrase"], c) for x in tr for c in x["constructs_to_judge"]]
    got = [(i["phrase"], i["construct"]) for i in items]
    ids = [i["item_id"] for i in items]
    twin = [i["item_id"] for i in r2.read_jsonl(r2.WORK_ITEMS)] if os.path.exists(r2.WORK_ITEMS) else None
    review_items = {"path": r2.rel(r2.REVIEW_ITEMS), "bytes": os.path.getsize(r2.REVIEW_ITEMS),
                    "sha256_lf": r2.sha_lf(r2.REVIEW_ITEMS),
                    "sha256_lf_equal_review_price": r2.sha_lf(r2.REVIEW_ITEMS) == price["review_items_sha256"],
                    "items": len(items), "item_ids_distinct": len(set(ids)), "phrases": len({p for p, _c in got}),
                    "pairs_equal_inventory": sorted(got) == sorted(want),
                    "item_id_mismatches": sum(i["item_id"] != r2.rsi2_item_id(i["construct"], i["phrase"])
                                              for i in items),
                    "order_equal_p3": got == want,
                    "text_twin": r2.rel(r2.WORK_ITEMS), "text_twin_items": None if twin is None else len(twin),
                    "text_twin_ids_equal": twin == ids}
    inventory = {"path": r2.rel(r2.INVENTORY), "sha256_lf": r2.sha_lf(r2.INVENTORY),
                 "sha256_lf_equal_review_price": r2.sha_lf(r2.INVENTORY) == price["inventory_sha256"]}

    src = {}
    for f, line in CODE_POINTS:
        if f not in src:
            with open(os.path.join(MM, f), encoding="utf-8") as fh:
                src[f] = fh.read()
    found = [f"{f}: {line}" for f, line in CODE_POINTS if line in src[f]]
    allq = {part: r2.read_jsonl(path) for part, path in RECORD.items()}
    new = [(part, q) for part, rows in allq.items() for q in rows
           if q["reason"] == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE"]
    new_rows = collections.Counter(q["phrase"] for _p, q in new)
    record = {"files": {r2.rel(p): {"bytes": os.path.getsize(p), "sha256_lf": r2.sha_lf(p)} for p in RECORD.values()},
              "code_points": found, "code_points_found": len(found),
              "rows": sum(len(v) for v in allq.values()), "no_phrase_rows": len(new),
              "no_phrase_by_part": counted(collections.Counter(p for p, _q in new)),
              "no_phrase_by_run": counted(collections.Counter(q["run"] for _p, q in new)),
              "phrases": len(new_rows), "phrases_outside_inventory": sum(p not in state for p in new_rows),
              "inventory_phrases_without_row": sum(p not in new_rows for p in state),
              "rows_by_inventory_state": counted(collections.Counter(state.get(q["phrase"], "OUTSIDE_INVENTORY")
                                                                     for _p, q in new)),
              "review_set_rows": sum(new_rows[p] for p in tr_rows),
              "review_set_phrases_rows_differ": sum(new_rows[p] != n for p, n in tr_rows.items())}

    by_key = collections.defaultdict(set)
    for rows in allq.values():
        for q in rows:
            by_key[row_key(q)].add((q["reason"], q.get("cause")))
    status = collections.Counter("ABSENT" if row_key(q) not in by_key else
                                 "STILL_NO_PHRASE" if ("UNMAPPED_READOUT", "NO_PHRASE") in by_key[row_key(q)] else
                                 "OTHER_REASON" for q in old)
    row_match = {"key": "(run, pmid, statement subject name, statement object name)", "rows": len(old),
                 **{s: status.get(s, 0) for s in ("STILL_NO_PHRASE", "OTHER_REASON", "ABSENT")},
                 "multiset_equal": collections.Counter(row_key(q) + (q["phrase"],) for q in old)
                 == collections.Counter(row_key(q) + (q["phrase"],) for _p, q in new)}

    qkeys = {f"{q['run']}:{q['pmid']}:{q['index']}" for _p, q in new}
    nrec, blocks, block_rows, hit = 0, collections.Counter(), collections.Counter(), collections.Counter()
    for r in r2.read_jsonl(RSI10):
        nrec += 1
        for k in BLOCKS:
            if k in r:
                blocks[k] += 1
        for k in ("rsi6", "rsi10"):
            b = r.get(k)
            row = b.get("row") if isinstance(b, dict) else None
            if row:
                block_rows[k] += 1
                hit[k] += row in qkeys
    rsi10 = {"path": r2.rel(RSI10), "sha256_lf": r2.sha_lf(RSI10), "records": nrec,
             "rsi_blocks": counted(blocks), "rsi_blocks_total": sum(blocks.values()),
             "block_rows": counted(block_rows), "no_phrase_qkeys": len(qkeys),
             "block_rows_in_no_phrase_qkeys": sum(hit.values())}

    doc = {"schema": "mechmap/b2-refresh/v1", "brief": BRIEF + " T1 (F1)",
           "unit": "phrase = the store's normalised readout key; row = one statement quarantined UNMAPPED_READOUT, "
                   "cause NO_PHRASE; item = one (phrase, construct) of RSI-2's review set",
           "inputs": inputs, "inventory": inventory, "review_set": review_set, "review_items": review_items,
           "quarantine_of_record": record, "row_match_10_13": row_match, "rsi10_store": rsi10, "model_calls": 0}
    observed = {"inputs.sha256_lf_equal": sum(x["equal"] for x in inputs.values())}
    for k in F1:
        sec, _, key = k.partition(".")
        if sec != "inputs":
            observed[k] = doc[sec][key]
    diff = [{"key": k, "f1": F1[k], "observed": observed[k]} for k in F1 if observed[k] != F1[k]]
    doc["f1"] = {"source": BRIEF + " §3 F1; <work>/audits/b2-plan/PLAN.md §1",
                 "expected": F1, "differences": diff, "equal": not diff}
    return doc


def main():
    a = sys.argv[1:]
    if a not in ([], ["--check"]):
        sys.exit(__doc__)
    r2.rsi2_guard.install(network=False)
    doc = refresh_doc()
    rc = r2.write_or_check(OUT, r2.dump(doc), a == ["--check"])
    rs, ri, qr, rm = doc["review_set"], doc["review_items"], doc["quarantine_of_record"], doc["row_match_10_13"]
    print(f"inputs sha256_lf equal {sum(x['equal'] for x in doc['inputs'].values())}/{len(doc['inputs'])}; "
          f"review set {rs['phrases']} phrases, {rs['rows']} rows, {rs['items']} items; review-items {ri['items']} "
          f"(pairs equal {ri['pairs_equal_inventory']}, order {ri['order_equal_p3']}, twin {ri['text_twin_ids_equal']}); "
          f"record NO_PHRASE {qr['no_phrase_rows']} over {qr['phrases']} phrases {qr['no_phrase_by_part']}; "
          f"10-13 rows {rm['STILL_NO_PHRASE']} still / {rm['OTHER_REASON']} other / {rm['ABSENT']} absent; "
          f"rsi10 block rows in NO_PHRASE qkeys {doc['rsi10_store']['block_rows_in_no_phrase_qkeys']}")
    for d in doc["f1"]["differences"]:
        print(f"F1 DIFFERS {d['key']}: F1 {json.dumps(d['f1'])} observed {json.dumps(d['observed'])}")
    print("F1: " + ("EQUAL" if doc["f1"]["equal"] else f"{len(doc['f1']['differences'])} DIFFERENCE(S)"))
    sys.exit(rc or (0 if doc["f1"]["equal"] else 1))


if __name__ == "__main__":
    main()
