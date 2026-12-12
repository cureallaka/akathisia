"""R1-SIGNOR v4 sample and the rendering record (HANDOFF-2026-10-06 P5, T2; registry/va-v4.json `frames`, `draw`):
items_v4.build_va. No model call. Runs after make_sc_calibration_v4.py (it reads calibration v4's PMIDs and
rendering records from runs/P2D/calibration-sc-v4.jsonl).

    py -B discovery/mechmap/tools/va_v4.py            # offline build (cache misses are errors)
    py -B discovery/mechmap/tools/va_v4.py --fetch    # online (profile P2D): fill the caches, write nothing
    py -B discovery/mechmap/tools/va_v4.py --check    # exit 1 when a written file is stale

Writes runs/P2D/va-sample-v4.jsonl, runs/P2D/va-frame-v4.json, runs/P2D/rendering-v4.jsonl (calibration then
R1-SIGNOR; per item the names found and dropped, the text-slot kind and the sentence count) and
work/items/va-v4.jsonl (the panel's items, with text; gitignored). Full text stays in work/p2d/.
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
    recs, idx, ents, titles, abstracts = iv4.load_store()
    cal_rows = it.read_jsonl(iv4.CAL_OUT)
    nmx, ftx = nm.Names(ents), iv4.FullText()
    try:
        out_rows, item_rows, doc = iv4.build_va(rows, recs, idx, ents, titles, abstracts, iv4.judged_pmids(), cal_rows,
                                                nmx, ftx)
    finally:
        nmx.save()
    return [(iv4.VA_OUT, it.file_text(out_rows)), (iv4.VA_FRAME, iv4.doc_text(doc)),
            (iv4.RENDER_OUT, it.file_text(iv4.rendering_rows(cal_rows, out_rows))),
            (iv4.VA_ITEMS, it.file_text(item_rows))], doc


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
        print("va v4 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(doc["frames"]))
        print("requests", net_p2d.counts())
        return
    iv4.write_files(pairs)
    print(json.dumps(doc["frames"]))


if __name__ == "__main__":
    main()
