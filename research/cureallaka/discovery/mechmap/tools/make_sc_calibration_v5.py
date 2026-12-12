"""Calibration v5 (HANDOFF-2026-10-06b P2, T2; registry/va-v5.json `calibration`): items_v5.build_calibration.
No model call.

    py -B discovery/mechmap/tools/make_sc_calibration_v5.py            # offline build (cache misses are errors)
    py -B discovery/mechmap/tools/make_sc_calibration_v5.py --fetch    # online (profile P3A): fill the caches, write nothing
    py -B discovery/mechmap/tools/make_sc_calibration_v5.py --check    # exit 1 when a written file is stale

Writes runs/P3A/calibration-sc-v5.jsonl, runs/P3A/calibration-frame-v5.json, runs/P3A/site-equivalents-v5.jsonl,
runs/P3A/rendering-v5.jsonl (ids, enums, counts and short entity names; no text) and
work/items/sc-calibration-v5.jsonl (the panel's items, with text; gitignored).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v5 as iv5  # noqa: E402
import net  # noqa: E402
import net_p3a  # noqa: E402
import store_v3  # noqa: E402


def build():
    rows, _ = store_v3.full_rows()
    recs, idx, ents, titles, _abstracts = iv5.iv4.load_store()
    nmx = iv5.names_table(ents)
    try:
        out_rows, item_rows, doc, eq_rows = iv5.build_calibration(rows, recs, idx, ents, titles, iv5.judged_pmids(), nmx)
    finally:
        nmx.save()
    return [(iv5.CAL_OUT, it.file_text(out_rows)), (iv5.CAL_FRAME, iv5.doc_text(doc)),
            (iv5.EQ_OUT, it.file_text(eq_rows)), (iv5.RENDER_OUT, it.file_text(iv5.rendering_rows(out_rows))),
            (iv5.CAL_ITEMS, it.file_text(item_rows))], doc


def main():
    args = sys.argv[1:]
    net_p3a.install()
    net.set_offline("--fetch" not in args)
    try:
        pairs, doc = build()
    except net_p3a.DayStop as e:
        print("stopped at a day cap:", e)
        print("requests", net_p3a.counts(), "today", net_p3a.day_counts())
        sys.exit(3)
    if "--check" in args:
        ok = iv5.check_files(pairs)
        print("calibration v5 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(doc["steps"]))
        print("requests", net_p3a.counts())
        return
    iv5.write_files(pairs)
    print(json.dumps(doc["steps"]))


if __name__ == "__main__":
    main()
