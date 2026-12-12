"""V-A samples per route (HANDOFF-2026-10-05 P13; registry/va-v1.json `frames` and `draw`). No model call.

    py -B discovery/mechmap/tools/va.py            # -> runs/P2/va-sample-v1.jsonl + work/items/va-v1.jsonl
    py -B discovery/mechmap/tools/va.py --check    # exit 1 when stale

Frames: R1-SIGNOR (admitted SIGNOR statements with a sentence), R1-CHEMBL (n 0: no sentence to judge,
reported NOT_JUDGED), R2-V1, R2-V2 (admitted R2 statements at V1 / V2). Excluded: calibration items
and every statement sharing a PMID with one. Draw: each frame sorted by stmt_id, shuffled with
random.Random(<draw seed>), then taken in order, at most 2 statements per PMID, until n (the whole
frame when smaller). Item order in the work file: shuffled with the panel shuffle seed.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
from mmlib import load_registry  # noqa: E402

OUT = os.path.join(it.RUNS, "va-sample-v1.jsonl")
ITEMS_OUT = os.path.join(it.ITEMS, "va.jsonl")  # panel --name va
CAL = os.path.join(it.RUNS, "calibration-sc-v1.jsonl")


def in_frame(fid, s):
    tool, ver = s["extraction"]["tool"], s["evidence"].get("verification")
    if fid == "R1-SIGNOR":
        return tool == "signor_getdata" and bool((s["evidence"].get("quote") or "").strip())
    if fid == "R1-CHEMBL":
        return tool == "chembl_rest"
    if fid == "R2-V1":
        return s["extraction"]["route"] == "R2" and ver == "V1"
    if fid == "R2-V2":
        return s["extraction"]["route"] == "R2" and ver == "V2"
    raise ValueError(fid)


def build():
    va = load_registry("va-v1.json")
    stmts, ents, titles = it.load()
    cal = it.read_jsonl(CAL)
    cal_ids = {r["stmt_id"] for r in cal}
    cal_pm = {r["pmid"] for r in cal}
    rows, item_rows, info = [], [], {}
    for fr in va["frames"]:
        pop = sorted((s for s in stmts if it.admitted_va(s) and in_frame(fr["id"], s)
                      and s["stmt_id"] not in cal_ids and s["evidence"].get("pmid") not in cal_pm),
                     key=lambda s: s["stmt_id"])
        info[fr["id"]] = {"population": len(pop), "n": fr["n"]}
        if fr["n"] == 0:
            info[fr["id"]]["state"] = "NOT_JUDGED"
            continue
        order = list(pop)
        random.Random(va["draw"]["seed"]).shuffle(order)
        per_pm, take = {}, []
        for s in order:
            if len(take) == fr["n"]:
                break
            pm = s["evidence"].get("pmid")
            if per_pm.get(pm, 0) >= 2:
                continue
            per_pm[pm] = per_pm.get(pm, 0) + 1
            take.append(s)
        info[fr["id"]]["drawn"] = len(take)
        for s in take:
            iid = it.item_id(s["stmt_id"])
            rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": s["evidence"].get("pmid"), "frame": fr["id"],
                         "route": s["extraction"]["route"], "verification": s["evidence"]["verification"],
                         "scope": s["context"]["scope"], "species": s["context"]["species"],
                         "source_api": s["extraction"]["tool_version"] if s["extraction"]["route"] == "R2" else None})
            item_rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": s["evidence"].get("pmid"), "frame": fr["id"],
                              "task": "statement-check",
                              "slots": {"TITLE": titles.get(s["evidence"].get("pmid"), ""), "SENTENCE": s["evidence"].get("quote") or "",
                                        "STATEMENT": it.statement_text(s["subject"]["id"], s["relation"], s["object"]["id"],
                                                                       (s.get("mechanism") or {}).get("site"), ents)}})
    rows.sort(key=lambda r: (r["frame"], r["item_id"]))
    item_rows.sort(key=lambda r: r["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    return rows, item_rows, info


# ---------------------------------------------------------------- V-A v2 (HANDOFF-2026-10-05b P8; va-v2.json)
# `--version 2 [--fetch | --check]`. Frames over store v2 (work/store-v2), each statement admitted for use
# (admission.admitted_for_use) and traversable (vb.traversable: V1/V2/V3, FINDING, GENERIC, the scope rule; the
# r2-admission-v1 `frames` rule), fresh (no stmt_id or PMID a P2 panel judged) and not a calibration-v2 item or
# sharing its PMID (va-v1's frame exclusion, carried forward):
#   R1-SIGNOR  SIGNOR statements of the P2 store (stmt_id in store/statements-b, tool signor_getdata);
#   R2-V1 / R2-V2  R2 statements at V1 / V2, ADMITTED in store/v2/admission.
# Draw as va-v1 (frame sorted by stmt_id, random.Random(draw seed) shuffle, at most 2 per PMID, until n); items in
# work/items/va-v2.jsonl shuffled with the panel shuffle seed. TEXT: items_v2.signor_text for R1-SIGNOR (the full
# SENTENCE of the statement's SIGNOR row, read through store v2's db_record from the P2 SIGNOR cache), the evidence
# sentence for R2. Sensitivity (va-v2 `sensitivity`): P2's R2 V-A items and verdicts re-scored over the items whose
# stmt_id store v2's admission marks ADMITTED -> runs/P2B/va-sensitivity-v2.json (never used for a floor).
OUT_V2 = os.path.join(it.MM, "runs", "P2B", "va-sample-v2.jsonl")
ITEMS_OUT_V2 = os.path.join(it.ITEMS, "va-v2.jsonl")  # panel --name va-v2
CAL_V2 = os.path.join(it.MM, "runs", "P2B", "calibration-sc-v2.jsonl")
SENS_V2 = os.path.join(it.MM, "runs", "P2B", "va-sensitivity-v2.json")


def build_v2(online=False):
    import json
    import admission
    import net
    import net_p2b
    import r1_signor
    import store
    import vb
    import items_v2 as iv
    net_p2b.install()
    net.set_offline(not online)
    va = load_registry("va-v2.json")
    stmts, ents, titles, abstracts = iv.load_v2()
    adm = admission.read(iv.STORE_V2)
    p2_signor = {s["stmt_id"] for s in store.read_projection(it.STORE) if s["extraction"]["tool"] == "signor_getdata"}
    judged_ids, judged_pm = iv.p2_judged()
    cal = it.read_jsonl(CAL_V2)
    cal_ids, cal_pm = {r["stmt_id"] for r in cal}, {r["pmid"] for r in cal}
    with open(os.path.join(it.MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
        seeds = json.load(f)
    rows_by_id = {r["SIGNOR_ID"]: r for r in r1_signor.all_rows(seeds)[0]}

    def frame_of(s):
        if not (admission.admitted_for_use(s, adm) and vb.traversable(s)):
            return None
        if s["stmt_id"] in judged_ids or s["evidence"].get("pmid") in judged_pm:
            return None
        if s["stmt_id"] in cal_ids or s["evidence"].get("pmid") in cal_pm:
            return None
        v = s["evidence"].get("verification")
        if s["extraction"]["tool"] == "signor_getdata" and s["stmt_id"] in p2_signor and v in ("V1", "V2", "V3"):
            return "R1-SIGNOR"
        if s["extraction"]["route"] == "R2" and v in ("V1", "V2"):
            return "R2-" + v
        return None
    pops = {fr["id"]: [] for fr in va["frames"]}
    for s in stmts:
        f = frame_of(s)
        if f in pops:
            pops[f].append(s)
    rows, item_rows, info, drawn = [], [], {}, {}
    for fr in va["frames"]:
        pop = sorted(pops[fr["id"]], key=lambda s: s["stmt_id"])
        order = list(pop)
        random.Random(va["draw"]["seed"]).shuffle(order)
        per_pm, take = {}, []
        for s in order:
            if len(take) == fr["n"]:
                break
            pm = s["evidence"].get("pmid")
            if per_pm.get(pm, 0) >= 2:
                continue
            per_pm[pm] = per_pm.get(pm, 0) + 1
            take.append(s)
        drawn[fr["id"]] = take
        info[fr["id"]] = {"population": len(pop), "n": fr["n"], "drawn": len(take)}
    accs = set()
    for s in drawn.get("R1-SIGNOR", []):
        for end in (s["subject"]["id"], s["object"]["id"]):
            if end.startswith("uniprot:"):
                accs.add(end.split(":", 1)[1].split("@")[0])
    syn = iv.uniprot_names(sorted(accs))
    for fid, take in drawn.items():
        kinds = {}
        for s in take:
            pm = s["evidence"].get("pmid")
            site = (s.get("mechanism") or {}).get("site")
            if fid == "R1-SIGNOR":
                row = rows_by_id[s["evidence"]["db_record"].split(":", 1)[1]]
                na, nb = row["ENTITYA"], row["ENTITYB"]
                if s["relation"] == "FORMS_COMPLEX" and s["subject"]["id"] != row_entity_guess(s, row):
                    na, nb = nb, na
                ab = abstracts.get(pm) or {}
                text, kind, _ = iv.signor_text(row["SENTENCE"], iv.names_for(s["subject"]["id"], na, ents, syn),
                                               iv.names_for(s["object"]["id"], nb, ents, syn), site,
                                               ab.get("title") or titles.get(pm, ""), ab.get("abstract", ""))
            else:
                text, kind = s["evidence"].get("quote") or "", "EVIDENCE_SENTENCE"
            kinds[kind] = kinds.get(kind, 0) + 1
            iid = it.item_id(s["stmt_id"])
            rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": pm, "frame": fid,
                         "route": s["extraction"]["route"], "verification": s["evidence"]["verification"],
                         "scope": s["context"]["scope"], "species": s["context"]["species"], "relation": s["relation"],
                         "source_api": s["extraction"]["tool_version"] if s["extraction"]["route"] == "R2" else None,
                         "text_slot": kind})
            item_rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": pm, "frame": fid, "task": iv.TASK,
                              "slots": {"TITLE": titles.get(pm, ""), "TEXT": text,
                                        "STATEMENT": iv.statement_text(s["subject"]["id"], s["relation"], s["object"]["id"],
                                                                       site, ents, s.get("sign"))}})
        info[fid]["text_slot"] = dict(sorted(kinds.items()))
    rows.sort(key=lambda r: (r["frame"], r["item_id"]))
    item_rows.sort(key=lambda r: r["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    return rows, item_rows, info, sensitivity(adm)


def row_entity_guess(s, row):
    """The store id SIGNOR's ENTITYA became (FORMS_COMPLEX may swap the ends by id): the end whose UniProt
    accession is IDA, else the subject (no swap assumed)."""
    for end in (s["subject"]["id"], s["object"]["id"]):
        if end.startswith("uniprot:") and end.split(":", 1)[1].split("@")[0] == row["IDA"].split("-")[0]:
            return end
    return s["subject"]["id"]


def sensitivity(adm):
    import collections
    items = [r for r in it.read_jsonl(os.path.join(it.MM, "runs", "P2", "va-sample-v1.jsonl")) if r["frame"] in ("R2-V1", "R2-V2")]
    verd = {r["item_id"]: r for r in it.read_jsonl(os.path.join(it.MM, "runs", "P2", "va", "verdicts.jsonl"))}
    out = {}
    for fid in ("R2-V1", "R2-V2"):
        st = collections.Counter()
        for r in (x for x in items if x["frame"] == fid):
            a = adm.get(r["stmt_id"])
            key = "NOT_IN_STORE_V2" if a is None else ("ADMITTED" if a["admitted"] else a["reason"])
            st["items_" + key] += 1
            if key == "ADMITTED":
                st[(verd.get(r["item_id"]) or {}).get("final_state", "NO_VERDICT")] += 1
        c, j = st.get("CLEARED", 0), st.get("CLEARED", 0) + st.get("REJECTED", 0)
        out[fid] = dict(sorted(st.items())) | {"judged_admitted": j, "precision": round(c / j, 4) if j else None}
    return {"schema": "mechmap/p2b/va-sensitivity/v2", "registry": "va-v2.json sensitivity",
            "note": "P2 V-A verdicts re-scored over the P2 items r2-admission-v1 admits; reported, never used for a floor",
            "frames": out}


def main_v2(args):
    import json
    rows, item_rows, info, sens = build_v2(online="--fetch" in args)
    stext = json.dumps(sens, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if "--check" in args:
        ok = os.path.exists(OUT_V2) and open(OUT_V2, encoding="utf-8").read() == it.file_text(rows)
        ok = ok and os.path.exists(ITEMS_OUT_V2) and open(ITEMS_OUT_V2, encoding="utf-8").read() == it.file_text(item_rows)
        ok = ok and os.path.exists(SENS_V2) and open(SENS_V2, encoding="utf-8").read() == stext
        print("va v2 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", info)
        return
    it.dump_jsonl(OUT_V2, rows)
    it.dump_jsonl(ITEMS_OUT_V2, item_rows)
    with open(SENS_V2, "w", encoding="utf-8", newline="\n") as f:
        f.write(stext)
    print(info)
    print("sensitivity", {k: {kk: v[kk] for kk in ("judged_admitted", "precision")} for k, v in sens["frames"].items()})


def main():
    if sys.argv[1:3] == ["--version", "2"]:
        main_v2(sys.argv[3:])
        return
    rows, item_rows, info = build()
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == it.file_text(rows)
        ok = ok and os.path.exists(ITEMS_OUT) and open(ITEMS_OUT, encoding="utf-8").read() == it.file_text(item_rows)
        print("va --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    it.dump_jsonl(OUT, rows)
    it.dump_jsonl(ITEMS_OUT, item_rows)
    print(info)


if __name__ == "__main__":
    main()
