"""Calibration v3 (HANDOFF-2026-10-05c P4, T3; registry/va-v3.json `calibration`): items_v3.build_calibration.
No model call.

    py -B discovery/mechmap/tools/make_sc_calibration_v3.py            # offline build (cache misses are errors)
    py -B discovery/mechmap/tools/make_sc_calibration_v3.py --fetch    # online (profile P2C): fill the caches, write nothing
    py -B discovery/mechmap/tools/make_sc_calibration_v3.py --check    # exit 1 when a written file is stale

Writes runs/P2C/calibration-sc-v3.jsonl and runs/P2C/calibration-frame-v3.json (ids, enums, counts; no text) and
work/items/sc-calibration-v3.jsonl (the panel's items, with text; gitignored).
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
    recs, idx, ents, titles, _abstracts = iv3.load_store()
    out_rows, item_rows, doc, _book = iv3.build_calibration(rows, recs, idx, ents, titles, iv3.judged_pmids())
    return [(iv3.CAL_OUT, it.file_text(out_rows)), (iv3.CAL_FRAME, iv3.doc_text(doc)),
            (iv3.CAL_ITEMS, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p2c.install()
    net.set_offline("--fetch" not in args)
    pairs, doc = build()
    if "--check" in args:
        ok = iv3.check_files(pairs)
        print("calibration v3 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(doc["steps"]))
        print("requests", net_p2c.counts())
        return
    iv3.write_files(pairs)
    print(json.dumps(doc["steps"]))


if __name__ == "__main__":
    main()
