"""The P3e seat S audit and R3 diagnostic (HANDOFF-2026-10-08d P7, T5; registry/r3-slice-v4.json keeps r3-slice-v3's
`seat_s_audit` and `diagnostic` rules). No model call here; the panel runs through tools/panel/panel-p3e.mjs --name
s-audit and --name r3e-diagnostic. Neither clears anything nor changes an outcome (store/r3e/gate.jsonl reads neither).

    py -B discovery/mechmap/tools/p3e_audit.py audit-items [--check]   # work/items/s-audit-p3e.jsonl + runs/P3E/s-audit/items.jsonl
    py -B discovery/mechmap/tools/p3e_audit.py audit-report [--check]  # runs/P3E/s-audit.json
    py -B discovery/mechmap/tools/p3e_audit.py diag-items [--fetch] [--check]  # work/items/r3e-diagnostic.jsonl + runs/P3E/r3-diagnostic/items.jsonl
    py -B discovery/mechmap/tools/p3e_audit.py diag-report [--check]   # runs/P3E/r3-diagnostic/summary.json

Audit (as tools/p3d_audit.py, seed 20261085): the pool is the items J2 answered in P3e's judging (runs/P3E/r3-judging,
new and re-rendered items alike); two strata (J2 SUPPORTED; J2 NOT_SUPPORTED or CANNOT_DETERMINE), each sorted by item
id and shuffled with one random.Random(20261085), SUPPORTED first, 30 each. A stratum with fewer than 30 is topped up
from P3d's and then P3c's judged items on which J2 answered and that no earlier audit drew, sorted by item id and
shuffled with the same generator after both P3e strata. Each audit item is the judged item itself (same task, prompt,
slots and item id). Report: this run's agreement (s_audit.report), and all audits so far (P3c's, P3d's and P3e's items
and S verdicts pooled).
Diagnostic (as tools/p3d_audit.py, seed 20261086): statements store/r3e/gate.jsonl marks CLEARED with source P3E or
P3E_RERENDER, drawn by tools/r3b_diag.py draw (PLACE, STATE, SIGN, ENT; 6 each; distinct PMIDs), rendered as the gate
renders (tools/r3e_gate.py Render3).
"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net_p3e  # noqa: E402
import p3d_audit as p3d  # noqa: E402
import r3_diag as rd  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_diag as rbd  # noqa: E402
import r3c_diag as rcd  # noqa: E402
import r3d_gate as rdg  # noqa: E402
import r3e_gate as reg  # noqa: E402
import s_audit as sa  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3E = os.path.join(MM, "runs", "P3E")
AUDIT_DIR = os.path.join(RUNS_P3E, "s-audit")
AUDIT_ITEMS = os.path.join(it.ITEMS, "s-audit-p3e.jsonl")
AUDIT_TRACKED = os.path.join(AUDIT_DIR, "items.jsonl")
AUDIT_REPORT = os.path.join(RUNS_P3E, "s-audit.json")
DIAG_DIR = os.path.join(RUNS_P3E, "r3-diagnostic")
DIAG_ITEMS = os.path.join(it.ITEMS, "r3e-diagnostic.jsonl")
DIAG_TRACKED = os.path.join(DIAG_DIR, "items.jsonl")
DIAG_SUMMARY = os.path.join(DIAG_DIR, "summary.json")
AUDIT_SEED = 20261085
DIAG_SEED = 20261086
N = sa.N_PER_STRATUM
P3E_SOURCES = (("P3E", reg.RUN_DIR, "r3e-judging.jsonl"),)
TOPUP_SOURCES = (("P3D", rdg.RUN_DIR, "r3d-judging.jsonl"),) + p3d.P3C_SOURCES
EARLIER_AUDITS = (("P3C", p3d.P3C_AUDIT_DIR), ("P3D", p3d.AUDIT_DIR))
NEW_SOURCES = ("P3E", "P3E_RERENDER")


def draw(p3e_rows, topup_rows, already, seed=AUDIT_SEED, n=N):
    """(SUPPORTED stratum, non-support stratum) of n each (module docstring)."""
    rng = random.Random(seed)
    sup, non = p3d.strata(p3e_rows)
    rng.shuffle(sup)
    rng.shuffle(non)
    sup, non = sup[:n], non[:n]
    if len(sup) < n or len(non) < n:
        taken = {r[1]["item_id"] for r in sup + non} | set(already)
        csup, cnon = p3d.strata([r for r in topup_rows if r[1]["item_id"] not in taken])
        rng.shuffle(csup)
        rng.shuffle(cnon)
        sup = sup + csup[:n - len(sup)]
        non = non + cnon[:n - len(non)]
    return sup, non


def earlier_audits():
    """[(tracked, verdicts)] of P3c's and P3d's audits."""
    out = []
    for _name, d in EARLIER_AUDITS:
        vp = os.path.join(d, "verdicts.jsonl")
        out.append((rs.read_jsonl(os.path.join(d, "items.jsonl")), rs.read_jsonl(vp) if os.path.exists(vp) else []))
    return out


def audit_report(tracked, verdicts, earlier):
    doc = sa.report(tracked, verdicts)
    doc["schema"] = "mechmap/p3e/s-audit/v1"
    doc["registry"] = "r3-slice-v4.json keeps r3-slice-v3.json seat_s_audit"
    doc["seed"] = AUDIT_SEED
    allt = [t for tr, _v in earlier for t in tr] + list(tracked)
    allv = [v for _t, ve in earlier for v in ve] + list(verdicts)
    a = sa.report(allt, allv)
    doc["all_audits"] = {k: a[k] for k in a if k not in ("schema", "registry", "note")}
    doc["all_audits"]["runs"] = ["P3C", "P3D", "P3E"]
    return doc


def newly_cleared(rows, gate):
    g = {x["stmt_id"]: x for x in gate}
    return [r for r in rows if (g.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED"
            and (g.get(r["stmt_id"]) or {}).get("source") in NEW_SOURCES]


def diag_items(online=False):
    rows, recs, ents, nmx, mentions, _held, _rr = reg.load_context(online)
    cleared = newly_cleared(rows, rs.read_jsonl(reg.GATE))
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
        render = reg.Render3(ents, nmx)
        names = set()
        for _, _, c in drawn:
            names |= render.guard_names(c, texts.get(c["evidence"]["pmid"], ""))
        nmx.prefetch_guard(names)
        items, tracked = [], []
        for ctype, r, c in drawn:
            pm = r["evidence"]["pmid"]
            rec = recs.get(pm) or {}
            render.set_mentions(r, mentions.get(r["stmt_id"]))
            iid = reg.item_id(r["stmt_id"], ctype)
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "task": reg.TASK,
                          "slots": {"TITLE": rec.get("title") or "", "TEXT": texts.get(pm, ""),
                                    "STATEMENT": render.statement(c, texts.get(pm, ""))}})
            tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "corrupted": rd.diff(r, c),
                            "polarity": r["polarity"]})
    finally:
        nmx.save()
    return items, tracked, len(cleared)


def diag_summary(tracked, verdicts):
    doc = rcd.summary(tracked, verdicts)
    doc["schema"] = "mechmap/p3e/r3-diagnostic/v1"
    doc["seed"] = DIAG_SEED
    return doc


def main():
    a = sys.argv[1:]
    keeps = load_registry("r3-slice-v4.json")["keeps"]
    if "r3-slice-v3's S audit and diagnostic rules" not in keeps:
        sys.exit("r3-slice-v4.json does not keep r3-slice-v3's S audit and diagnostic rules")
    chk = "--check" in a
    if a[:1] == ["audit-items"]:
        already = {t["item_id"] for tr, _v in earlier_audits() for t in tr}
        sup, non = draw(sa.pool(p3d._load(P3E_SOURCES)), sa.pool(p3d._load(TOPUP_SOURCES)), already)
        items, tracked = sa.audit_items(sup, non)
        if chk:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((AUDIT_ITEMS, items), (AUDIT_TRACKED, tracked)))
            print("s-audit-p3e items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(AUDIT_ITEMS, items)
        it.dump_jsonl(AUDIT_TRACKED, tracked)
        print("s-audit-p3e drawn", len(sup), "+", len(non), "seed", AUDIT_SEED, "by source",
              json.dumps(dict(sorted(collections.Counter(t["source"] for t in tracked).items()))))
        return
    if a[:1] == ["audit-report"]:
        vp = os.path.join(AUDIT_DIR, "verdicts.jsonl")
        doc = audit_report(rs.read_jsonl(AUDIT_TRACKED), rs.read_jsonl(vp) if os.path.exists(vp) else [], earlier_audits())
        p3d._write(AUDIT_REPORT, json.dumps(doc, indent=1, sort_keys=True) + "\n", chk, "s-audit-p3e report")
        print(json.dumps({k: doc[k] for k in ("drawn", "drawn_by_source", "s_answered", "s_abstained", "s_j2_three_verdicts",
                                              "j2_non_supports_s_supported")}))
        print("all audits", json.dumps({k: doc["all_audits"][k] for k in ("s_answered", "s_j2_three_verdicts", "s_j1_three_verdicts")}))
        return
    if a[:1] == ["diag-items"]:
        items, tracked, n_cleared = diag_items("--fetch" in a)
        if chk:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((DIAG_ITEMS, items), (DIAG_TRACKED, tracked)))
            print("r3e-diagnostic items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(DIAG_ITEMS, items)
        it.dump_jsonl(DIAG_TRACKED, tracked)
        by = dict(collections.Counter(x["type"] for x in tracked))
        print("r3e-diagnostic items", len(items), json.dumps({t: by.get(t, 0) for t in rd.TYPES}), "cleared new statements",
              n_cleared, "requests", json.dumps(net_p3e.counts()))
        return
    if a[:1] == ["diag-report"]:
        vp = os.path.join(DIAG_DIR, "verdicts.jsonl")
        doc = diag_summary(rs.read_jsonl(DIAG_TRACKED), rs.read_jsonl(vp) if os.path.exists(vp) else [])
        p3d._write(DIAG_SUMMARY, json.dumps(doc, indent=1, sort_keys=True) + "\n", chk, "r3e-diagnostic summary")
        print(json.dumps(doc["per_type"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
