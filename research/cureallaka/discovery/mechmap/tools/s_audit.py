"""The seat S audit (HANDOFF-2026-10-07b P7, T5; registry/r3-slice-v2.json `seat_s_audit`, review-p3b-2026-10-07.json
P3B-D2). No model call here; S judges alone through tools/panel/panel-p3c.mjs --name s-audit. The audit is recorded
apart: it never clears anything and never changes an outcome (store/r3c/gate.jsonl does not read it).

    py -B discovery/mechmap/tools/s_audit.py items [--check]   # work/items/s-audit.jsonl + runs/P3C/s-audit/items.jsonl
    py -B discovery/mechmap/tools/s_audit.py report [--check]  # runs/P3C/s-audit.json

Pool: the R3 items judged in P3b (runs/P3B/r3-judging) or P3c (runs/P3C/r3-judging and r3-twelve) on which J2 answered:
J2's call was neither a content-filter abstention nor unparseable. Two strata: J2 SUPPORTED, and J2 NOT_SUPPORTED or
CANNOT_DETERMINE. Draw: one random.Random(20261072); each stratum sorted by item id and shuffled with it (SUPPORTED
first), the first 30 of each taken (fewer when a stratum is smaller; reported). Each audit item is the judged item
itself (work/items/r3b-judging.jsonl, r3c-judging.jsonl or r3c-twelve.jsonl): the same task, prompt and slots J2
received, and its item id.
Report: on the items S answered (not filtered, not unparseable), S's agreement with J2 and with J1, as a fraction and
as Cohen's kappa, both on the three verdicts and on SUPPORTED versus not; and, of the J2 non-supports, how many S found
SUPPORTED and how many J1 and S both found SUPPORTED (the J1-and-S rule would have cleared them).
"""
import collections
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import r3_store as rs  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3C = os.path.join(MM, "runs", "P3C")
RUN_DIR = os.path.join(RUNS_P3C, "s-audit")
ITEMS = os.path.join(it.ITEMS, "s-audit.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
REPORT = os.path.join(RUNS_P3C, "s-audit.json")
SOURCES = (("P3B", os.path.join(MM, "runs", "P3B", "r3-judging"), "r3b-judging.jsonl"),
           ("P3C", os.path.join(RUNS_P3C, "r3-judging"), "r3c-judging.jsonl"),
           ("P3C", os.path.join(RUNS_P3C, "r3-twelve"), "r3c-twelve.jsonl"))
VERDICTS = ("SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE")
N_PER_STRATUM = 30
SEED = 20261072


def answered(seat):
    return bool(seat) and not seat.get("filtered") and not seat.get("unparseable") and seat.get("verdict") in VERDICTS


def pool(sources):
    """[(source, verdict row, judged item)] of items on which J2 answered. sources: [(name, verdicts, items)]."""
    out = []
    for name, verdicts, items in sources:
        by = {x["item_id"]: x for x in items}
        for v in verdicts:
            if answered(v.get("j2")) and v["item_id"] in by:
                out.append((name, v, by[v["item_id"]]))
    return out


def draw(rows, seed, n=N_PER_STRATUM):
    """(SUPPORTED stratum, non-support stratum), each the first n after a seeded shuffle of the item-id order."""
    rng = random.Random(seed)
    sup = sorted((r for r in rows if r[1]["j2"]["verdict"] == "SUPPORTED"), key=lambda r: r[1]["item_id"])
    non = sorted((r for r in rows if r[1]["j2"]["verdict"] != "SUPPORTED"), key=lambda r: r[1]["item_id"])
    rng.shuffle(sup)
    rng.shuffle(non)
    return sup[:n], non[:n]


def audit_items(sup, non):
    items, tracked = [], []
    for stratum, rows in (("J2_SUPPORTED", sup), ("J2_NOT_SUPPORTED_OR_CD", non)):
        for name, v, x in rows:
            items.append(dict(x))
            tracked.append({"item_id": x["item_id"], "stmt_id": x.get("stmt_id"), "pmid": x.get("pmid"), "source": name,
                            "stratum": stratum, "j1": (v.get("j1") or {}).get("verdict"), "j2": v["j2"]["verdict"],
                            "final_state": v.get("final_state")})
    return items, tracked


def kappa(pairs, labels):
    """Cohen's kappa of [(a, b)] over the labels; None when undefined (no pairs, or chance agreement 1)."""
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[x] * cb[x] for x in labels) / (n * n)
    if pe >= 1:
        return None
    return round((po - pe) / (1 - pe), 4)


def agreement(pairs, labels):
    n = len(pairs)
    return {"n": n, "agree": sum(1 for a, b in pairs if a == b),
            "fraction": round(sum(1 for a, b in pairs if a == b) / n, 4) if n else None, "kappa": kappa(pairs, labels)}


def report(tracked, s_verdicts):
    by = {v["item_id"]: v for v in s_verdicts}
    rows, abstained, missing = [], 0, 0
    for t in tracked:
        v = by.get(t["item_id"])
        if v is None:
            missing += 1
            continue
        s = v.get("s") or {}
        if not answered(s):
            abstained += 1
            continue
        rows.append((t, s["verdict"]))
    bin_ = lambda x: "SUPPORTED" if x == "SUPPORTED" else "NOT"  # noqa: E731
    out = {"schema": "mechmap/p3c/s-audit/v1", "registry": "r3-slice-v2.json seat_s_audit",
           "note": "a measurement only: S's audit verdicts clear nothing and change no outcome",
           "drawn": dict(sorted(collections.Counter(t["stratum"] for t in tracked).items())),
           "drawn_by_source": dict(sorted(collections.Counter(t["source"] for t in tracked).items())),
           "s_answered": len(rows), "s_abstained": abstained, "not_judged": missing,
           "s_verdicts_by_stratum": {k: dict(sorted(collections.Counter(s for t, s in rows if t["stratum"] == k).items()))
                                     for k in ("J2_SUPPORTED", "J2_NOT_SUPPORTED_OR_CD")}}
    for other in ("j2", "j1"):
        ps = [(s, t[other]) for t, s in rows if t[other] in VERDICTS]
        out[f"s_{other}_three_verdicts"] = agreement(ps, VERDICTS)
        out[f"s_{other}_supported_or_not"] = agreement([(bin_(a), bin_(b)) for a, b in ps], ("SUPPORTED", "NOT"))
    non = [(t, s) for t, s in rows if t["stratum"] == "J2_NOT_SUPPORTED_OR_CD"]
    out["j2_non_supports_judged_by_s"] = len(non)
    out["j2_non_supports_s_supported"] = sum(1 for _, s in non if s == "SUPPORTED")
    out["j2_non_supports_j1_and_s_supported"] = sum(1 for t, s in non if s == "SUPPORTED" and t["j1"] == "SUPPORTED")
    return out


def _sources():
    out = []
    for name, d, items_name in SOURCES:
        vp = os.path.join(d, "verdicts.jsonl")
        ip = os.path.join(it.ITEMS, items_name)
        if os.path.exists(vp) and os.path.exists(ip):
            out.append((name, rs.read_jsonl(vp), rs.read_jsonl(ip)))
    return out


def main():
    a = sys.argv[1:]
    seed = SEED
    if f"seed {SEED}" not in load_registry("r3-slice-v2.json")["seat_s_audit"]["items"]:
        sys.exit(f"r3-slice-v2.json seat_s_audit does not name seed {SEED}")
    if a[:1] == ["items"]:
        rows = pool(_sources())
        sup, non = draw(rows, seed)
        items, tracked = audit_items(sup, non)
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
            print("s-audit items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED_ITEMS, tracked)
        print("s-audit pool", len(rows), "drawn", len(sup), "+", len(non), "seed", seed,
              "by source", json.dumps(dict(sorted(collections.Counter(t["source"] for t in tracked).items()))))
        return
    if a[:1] == ["report"]:
        tracked = rs.read_jsonl(TRACKED_ITEMS)
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        doc = report(tracked, rs.read_jsonl(vp) if os.path.exists(vp) else [])
        txt = json.dumps(doc, indent=1, sort_keys=True) + "\n"
        if "--check" in a:
            ok = os.path.exists(REPORT) and open(REPORT, encoding="utf-8").read().replace("\r\n", "\n") == txt
            print("s-audit.json --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print(json.dumps({k: doc[k] for k in ("drawn", "s_answered", "s_abstained", "s_j2_supported_or_not",
                                              "s_j1_supported_or_not", "j2_non_supports_s_supported",
                                              "j2_non_supports_j1_and_s_supported")}))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
