"""Calibration v4 (HANDOFF-2026-10-06 P5, T2; registry/va-v4.json `calibration`): items_v4.build_calibration.
No model call.

    py -B discovery/mechmap/tools/make_sc_calibration_v4.py            # offline build (cache misses are errors)
    py -B discovery/mechmap/tools/make_sc_calibration_v4.py --fetch    # online (profile P2D): fill the caches, write nothing
    py -B discovery/mechmap/tools/make_sc_calibration_v4.py --check    # exit 1 when a written file is stale

Writes runs/P2D/calibration-sc-v4.jsonl (ids, enums, short entity names and the rendering record; no text),
runs/P2D/calibration-frame-v4.json (counts) and work/items/sc-calibration-v4.jsonl (the panel's items, with text;
gitignored). Name tables persist in work/p2d/ (guard-names.json, uniprot-names.json).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v4 as iv4  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p2d  # noqa: E402
import store_v3  # noqa: E402


def build():
    rows, _ = store_v3.full_rows()
    recs, idx, ents, titles, _abstracts = iv4.load_store()
    nmx = nm.Names(ents)
    try:
        out_rows, item_rows, doc = iv4.build_calibration(rows, recs, idx, ents, titles, iv4.judged_pmids(), nmx)
    finally:
        nmx.save()
    return [(iv4.CAL_OUT, it.file_text(out_rows)), (iv4.CAL_FRAME, iv4.doc_text(doc)),
            (iv4.CAL_ITEMS, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p2d.install()
    net.set_offline("--fetch" not in args)
    try:
        pairs, doc = build()
    except net_p2d.DayStop as e:
        print("stopped at a day cap:", e)
        print("requests", net_p2d.counts(), "today", net_p2d.day_counts())
        sys.exit(3)
    if "--check" in args:
        ok = iv4.check_files(pairs)
        print("calibration v4 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(doc["steps"]))
        print("requests", net_p2d.counts())
        return
    iv4.write_files(pairs)
    print(json.dumps(doc["steps"]))


if __name__ == "__main__":
    main()
