"""The P3d seat S audit and R3 diagnostic (HANDOFF-2026-10-08 P6, T4; registry/r3-slice-v3.json `seat_s_audit` and
`diagnostic`). No model call here; the panel runs through tools/panel/panel-p3d.mjs --name s-audit and
--name r3d-diagnostic. Neither clears anything nor changes an outcome (store/r3d/gate.jsonl reads neither).

    py -B discovery/mechmap/tools/p3d_audit.py audit-items [--check]   # work/items/s-audit-p3d.jsonl + runs/P3D/s-audit/items.jsonl
    py -B discovery/mechmap/tools/p3d_audit.py audit-report [--check]  # runs/P3D/s-audit.json
    py -B discovery/mechmap/tools/p3d_audit.py diag-items [--fetch] [--check]  # work/items/r3d-diagnostic.jsonl + runs/P3D/r3-diagnostic/items.jsonl
    py -B discovery/mechmap/tools/p3d_audit.py diag-report [--check]   # runs/P3D/r3-diagnostic/summary.json

Audit (as tools/s_audit.py, seed 20261082): the pool is the items J2 answered in P3d's judging
(runs/P3D/r3-judging); two strata (J2 SUPPORTED; J2 NOT_SUPPORTED or CANNOT_DETERMINE), each sorted by item id and
shuffled with one random.Random(20261082), SUPPORTED first, 30 each. A stratum with fewer than 30 is topped up from
P3c's judged items (runs/P3C/r3-judging, r3-twelve) on which J2 answered and that P3c's audit did not draw, sorted by
item id and shuffled with the same generator after both P3d strata. Each audit item is the judged item itself (same
task, prompt, slots and item id). Report: this run's agreement (s_audit.report), and all audits so far (P3c's and
P3d's items and S verdicts pooled; P3b had no audit).
Diagnostic (as tools/r3c_diag.py, seed 20261083): statements store/r3d/gate.jsonl marks CLEARED with source P3D,
drawn by tools/r3b_diag.py draw (PLACE, STATE, SIGN, ENT; 6 each; distinct PMIDs), rendered as the gate renders.
"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net_p3d  # noqa: E402
import r3_diag as rd  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_diag as rbd  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3c_diag as rcd  # noqa: E402
import r3d_gate as rdg  # noqa: E402
import s_audit as sa  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3D = rdg.RUNS_P3D
AUDIT_DIR = os.path.join(RUNS_P3D, "s-audit")
AUDIT_ITEMS = os.path.join(it.ITEMS, "s-audit-p3d.jsonl")
AUDIT_TRACKED = os.path.join(AUDIT_DIR, "items.jsonl")
AUDIT_REPORT = os.path.join(RUNS_P3D, "s-audit.json")
DIAG_DIR = os.path.join(RUNS_P3D, "r3-diagnostic")
DIAG_ITEMS = os.path.join(it.ITEMS, "r3d-diagnostic.jsonl")
DIAG_TRACKED = os.path.join(DIAG_DIR, "items.jsonl")
DIAG_SUMMARY = os.path.join(DIAG_DIR, "summary.json")
AUDIT_SEED = 20261082
DIAG_SEED = 20261083
N = sa.N_PER_STRATUM
P3D_SOURCES = (("P3D", rdg.RUN_DIR, "r3d-judging.jsonl"),)
P3C_SOURCES = tuple(x for x in sa.SOURCES if x[0] == "P3C")
P3C_AUDIT_DIR = sa.RUN_DIR


def _load(sources):
    out = []
    for name, d, items_name in sources:
        vp, ip = os.path.join(d, "verdicts.jsonl"), os.path.join(it.ITEMS, items_name)
        if os.path.exists(vp) and os.path.exists(ip):
            out.append((name, rs.read_jsonl(vp), rs.read_jsonl(ip)))
    return out


def strata(rows):
    sup = sorted((r for r in rows if r[1]["j2"]["verdict"] == "SUPPORTED"), key=lambda r: r[1]["item_id"])
    non = sorted((r for r in rows if r[1]["j2"]["verdict"] != "SUPPORTED"), key=lambda r: r[1]["item_id"])
    return sup, non


def draw(p3d_rows, p3c_rows, already, seed=AUDIT_SEED, n=N):
    """(SUPPORTED stratum, non-support stratum) of n each (module docstring)."""
    rng = random.Random(seed)
    sup, non = strata(p3d_rows)
    rng.shuffle(sup)
    rng.shuffle(non)
    sup, non = sup[:n], non[:n]
    if len(sup) < n or len(non) < n:
        taken = {r[1]["item_id"] for r in sup + non} | set(already)
        csup, cnon = strata([r for r in p3c_rows if r[1]["item_id"] not in taken])
        rng.shuffle(csup)
        rng.shuffle(cnon)
        sup = sup + csup[:n - len(sup)]
        non = non + cnon[:n - len(non)]
    return sup, non


def audit_report(tracked, verdicts, p3c_tracked, p3c_verdicts):
    doc = sa.report(tracked, verdicts)
    doc["schema"] = "mechmap/p3d/s-audit/v1"
    doc["registry"] = "r3-slice-v3.json seat_s_audit"
    allv = sa.report(list(p3c_tracked) + list(tracked), list(p3c_verdicts) + list(verdicts))
    doc["all_audits"] = {k: allv[k] for k in allv if k not in ("schema", "registry", "note")}
    doc["all_audits"]["runs"] = ["P3C", "P3D"]
    return doc


def _write(path, txt, check, label):
    if check:
        ok = os.path.exists(path) and open(path, encoding="utf-8").read().replace("\r\n", "\n") == txt
        print(f"{label} --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


def newly_cleared(rows, gate):
    g = {x["stmt_id"]: x for x in gate}
    return [r for r in rows if (g.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED"
            and (g.get(r["stmt_id"]) or {}).get("source") == "P3D"]


def diag_items(online=False):
    rows, recs, ents, nmx, mentions, _held = rdg.load_context(online)
    cleared = newly_cleared(rows, rs.read_jsonl(rdg.GATE))
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    texts = {p: rg.text_of(rec) for p, rec in recs.items()}
    try:
        places, pb, kind_of = rd.pools(nmx, ents_v3, ok_ids)
        drawn = rbd.draw(cleared, texts, places, pb, kind_of, DIAG_SEED)
        extra = set()
        for _, _, c in drawn:
            for k in ("subject", "object"):
                eid = c[k]["id"]
                for p in (rs.parse_var(eid)[:2] if eid.startswith("var:") else (eid,)):
                    if p not in ents:
                        extra.add(p)
        if extra:
            sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
            for row in rs.entity_rows(extra, ents_v3, sl, rdreg):
                ents[row["id"]] = row
        render = rbg.Render2(ents, nmx)
        names = set()
        for _, _, c in drawn:
            names |= render.guard_names(c, texts.get(c["evidence"]["pmid"], ""))
        nmx.prefetch_guard(names)
        items, tracked = [], []
        for ctype, r, c in drawn:
            pm = r["evidence"]["pmid"]
            rec = recs.get(pm) or {}
            render.set_mentions(r, mentions.get(r["stmt_id"]))
            iid = rdg.item_id(r["stmt_id"], ctype)
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "task": rdg.TASK,
                          "slots": {"TITLE": rec.get("title") or "", "TEXT": texts.get(pm, ""),
                                    "STATEMENT": render.statement(c, texts.get(pm, ""))}})
            tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "corrupted": rd.diff(r, c),
                            "polarity": r["polarity"]})
    finally:
        nmx.save()
    return items, tracked, len(cleared)


def diag_summary(tracked, verdicts):
    doc = rcd.summary(tracked, verdicts)
    doc["schema"] = "mechmap/p3d/r3-diagnostic/v1"
    doc["seed"] = DIAG_SEED
    return doc


def main():
    a = sys.argv[1:]
    sl = load_registry("r3-slice-v3.json")
    if f"seed {AUDIT_SEED}" not in sl["seat_s_audit"] or f"seed {DIAG_SEED}" not in sl["diagnostic"]:
        sys.exit("r3-slice-v3.json does not name the audit or diagnostic seed")
    chk = "--check" in a
    if a[:1] == ["audit-items"]:
        p3c_tr = rs.read_jsonl(os.path.join(P3C_AUDIT_DIR, "items.jsonl"))
        sup, non = draw(sa.pool(_load(P3D_SOURCES)), sa.pool(_load(P3C_SOURCES)), {t["item_id"] for t in p3c_tr})
        items, tracked = sa.audit_items(sup, non)
        if chk:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((AUDIT_ITEMS, items), (AUDIT_TRACKED, tracked)))
            print("s-audit-p3d items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(AUDIT_ITEMS, items)
        it.dump_jsonl(AUDIT_TRACKED, tracked)
        print("s-audit-p3d drawn", len(sup), "+", len(non), "seed", AUDIT_SEED, "by source",
              json.dumps(dict(sorted(collections.Counter(t["source"] for t in tracked).items()))))
        return
    if a[:1] == ["audit-report"]:
        vp = os.path.join(AUDIT_DIR, "verdicts.jsonl")
        cvp = os.path.join(P3C_AUDIT_DIR, "verdicts.jsonl")
        doc = audit_report(rs.read_jsonl(AUDIT_TRACKED), rs.read_jsonl(vp) if os.path.exists(vp) else [],
                           rs.read_jsonl(os.path.join(P3C_AUDIT_DIR, "items.jsonl")), rs.read_jsonl(cvp))
        _write(AUDIT_REPORT, json.dumps(doc, indent=1, sort_keys=True) + "\n", chk, "s-audit-p3d report")
        print(json.dumps({k: doc[k] for k in ("drawn", "drawn_by_source", "s_answered", "s_abstained", "s_j2_three_verdicts",
                                              "j2_non_supports_s_supported")}))
        print("all audits", json.dumps({k: doc["all_audits"][k] for k in ("s_answered", "s_j2_three_verdicts", "s_j1_three_verdicts")}))
        return
    if a[:1] == ["diag-items"]:
        items, tracked, n_cleared = diag_items("--fetch" in a)
        if chk:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((DIAG_ITEMS, items), (DIAG_TRACKED, tracked)))
            print("r3d-diagnostic items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(DIAG_ITEMS, items)
        it.dump_jsonl(DIAG_TRACKED, tracked)
        by = dict(collections.Counter(x["type"] for x in tracked))
        print("r3d-diagnostic items", len(items), json.dumps({t: by.get(t, 0) for t in rd.TYPES}), "cleared new statements",
              n_cleared, "requests", json.dumps(net_p3d.counts()))
        return
    if a[:1] == ["diag-report"]:
        vp = os.path.join(DIAG_DIR, "verdicts.jsonl")
        doc = diag_summary(rs.read_jsonl(DIAG_TRACKED), rs.read_jsonl(vp) if os.path.exists(vp) else [])
        _write(DIAG_SUMMARY, json.dumps(doc, indent=1, sort_keys=True) + "\n", chk, "r3d-diagnostic summary")
        print(json.dumps(doc["per_type"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
