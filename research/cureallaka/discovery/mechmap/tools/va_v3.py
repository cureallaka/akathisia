"""V-A v3: the R1-SIGNOR sample (HANDOFF-2026-10-05c P4, T3; registry/va-v3.json `frames`, `draw`):
items_v3.build_va over store v3, after calibration v3 (its PMIDs leave the frame). No model call.

    py -B discovery/mechmap/tools/va_v3.py            # offline build (cache misses are errors)
    py -B discovery/mechmap/tools/va_v3.py --fetch    # online (profile P2C): fill the caches, write nothing
    py -B discovery/mechmap/tools/va_v3.py --check    # exit 1 when a written file is stale

Writes runs/P2C/va-sample-v3.jsonl and runs/P2C/va-frame-v3.json (ids, enums, counts; no text) and
work/items/va-v3.jsonl (the panel's items, with text; gitignored).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v3 as iv3  # noqa: E402
import net  # noqa: E402
import net_p2c  # noqa: E402
import store_v3  # noqa: E402


def build():
    rows, _ = store_v3.full_rows()
    recs, idx, ents, titles, abstracts = iv3.load_store()
    cal_rows = it.read_jsonl(iv3.CAL_OUT)
    out_rows, item_rows, doc, _book = iv3.build_va(rows, recs, idx, ents, titles, abstracts, iv3.judged_pmids(), cal_rows)
    return [(iv3.VA_OUT, it.file_text(out_rows)), (iv3.VA_FRAME, iv3.doc_text(doc)),
            (iv3.VA_ITEMS, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p2c.install()
    net.set_offline("--fetch" not in args)
    pairs, doc = build()
    if "--check" in args:
        ok = iv3.check_files(pairs)
        print("va v3 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(doc["frames"]))
        print("requests", net_p2c.counts())
        return
    iv3.write_files(pairs)
    print(json.dumps(doc["frames"]))


if __name__ == "__main__":
    main()
