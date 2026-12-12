"""The RSI-10 metrics and precision list (HANDOFF-2026-10-19d §7 T2-2, D-075 split; P3, P7; given rulings D-089, B17).
No model call, no network: importing tools/rsi6_store.py imports tools/rsi6_rules.py (rsi4_guard with no URL) and
rsi4_store (rsi3_guard with no host); main runs inside rsi6_rules.rsi5_scope. Reads store/rsi10, store/rsi9,
runs/RSI-10/pairs-t1.json, store/v3 (M2) and the extractor answers (the quote-overlap test only); writes nothing else.

    py -B discovery/mechmap/tools/rsi10_metrics.py build     # runs/RSI-10/metrics.json and new-pairs.json
    py -B discovery/mechmap/tools/rsi10_metrics.py --check   # rebuild into a temp dir, compare byte for byte

metrics.json: M1 admitted by ruling (store/rsi10's RSI10_CANDIDATE lines against the manifest's admission record), M2
corroboration (rsi1_store.m2, unchanged), M3 regressions (store/rsi10's store/rsi9 prefix byte for byte; git status of
store/rsi9, rsi8b, rsi6; their --check runs are in the brief's LOG), M4 points and $0, M5 the precision list's summary,
M6 connectivity (rsi4_pairs.connectivity, store/rsi10 against store/rsi9). new-pairs.json: every pair behind an admitted
statement, with S10's verdict (OK, WRONG or UNSURE) and a reason of at most 12 words, read against the pair list's hops
and the statement's quote. The file holds names and ids only: no reason may share a run of QUOTE_RUN words with the
quote of a statement the pair admits. No wall-clock in any output.
"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_store as S6  # noqa: E402  (rsi6_rules: rsi4_guard no URL; rsi4_store: rsi3_guard no host)

R6, r4s, rp = S6.R, S6.r4s, S6.rp
MM = R6.MM
STORE10 = os.path.join(MM, "store", "rsi10")
STORE9 = os.path.join(MM, "store", "rsi9")
PAIRS = os.path.join(MM, "runs", "RSI-10", "pairs-t1.json")
RUNS = os.path.join(MM, "runs", "RSI-10")
RUN_FILES = ("metrics.json", "new-pairs.json")
RSI9_LINES = {"statements-b.jsonl": 2125, "entities.jsonl": 797}
PROTECTED = ("store/rsi9", "store/rsi8b", "store/rsi6")
EXTRACT = {"P3A": "work/p3a/extract", "P3C": "work/p3c/extract", "P3E": "work/p3e/extract", "P5N": "work/p5n/r3f/extract"}
VERSION = "rsi10-metrics/v1.0"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19d.md"
LABEL = "RSI10_CANDIDATE"
MAX_WORDS = 12
QUOTE_RUN = 5
IDENTITY_KEYS = frozenset(("author", "author_flair_text", "author_name", "authorname", "avatar", "display_name", "name",
                           "permalink", "profile", "user", "username"))  # the privacy gate's (D-059, brief §0 rule 10)
GIVEN = {"D-089 (B16 c)": "the 7 SUBTYPE_DROPPED holds whose places lie outside r3-slice-v1 stay held this cycle",
         "D-089 (B16 d)": "a C1 variable whose only place is its compartment borrows no other place, so C1 admits 1 row"}
# S10's verdicts (P7): hand-written over pairs-t1.json's hops and each admitted statement's ends and quote.
VERDICTS = {
    "C1-024": ("OK", "PDE10A placed at plasma membrane and spines; three listed words kept."),
    "C2-004": ("OK", "A2AR plus CB1R with a complex word: COMPLEX of ADORA2A, CNR1."),
    "C2-020": ("OK", "PET signal cannot separate D2 from D3; GROUP fits."),
    "C2-021": ("OK", "PET binding of D2/D3 in three regions; GROUP of DRD2, DRD3."),
    "C4-003": ("OK", "Paper uses D2 knockout mice; deficiency word, DRD2 loss fits."),
    "C4-005": ("OK", "D3R-deficient mice are DRD3 knockouts; loss word present."),
    "C4-006": ("OK", "PDE10A deletion stated as genetic; loss of function fits."),
    "C4-007": ("OK", "Gnal knockout animals; GNAL loss of function."),
    "C4-008": ("OK", "Same paper names A2A-R(-/-) mutant mice; genetic loss, not drug."),
    "C4-010": ("OK", "MOR knockout mice compared with wild type; OPRM1 loss."),
    "C4-011": ("OK", "RGS9 knockout mice; RGS9 loss of function."),
    "C4-013": ("OK", "Gaolf removed only in D1-SPNs: a conditional GNAL deletion line."),
    "C6-001": ("OK", "Racemic SKF 38393; its ChEMBL record is stereo-unspecified."),
    "C6-004": ("UNSURE", "Slash form; text does not show co-given rather than sequential."),
    "C6-006": ("OK", "Cocaine with raclopride given together; COMBINATION fits."),
    "C6-007": ("OK", "CPA is N6-cyclopentyladenosine beside CGS 21680; both given together."),
    "C6-008": ("OK", "Both antagonists named, SCH23390 and sulpiride, given concomitantly; not classes."),
    "C6-009": ("OK", "MDMA plus ethanol given together; COMBINATION fits."),
    "C6-011": ("OK", "SB 243213 with quinpirole called one combination."),
    "C6-012": ("OK", "SCH23390 with raclopride given together; COMBINATION fits."),
    "C6-014": ("OK", "SKF38393 with quinpirole given together, synergy measured."),
    "C7-001": ("OK", "ERK as kinase of KCNQ2; family name, EPHB2 alias only."),
    "C7-003": ("OK", "Long form plus (ERK) grounds to the ERK family."),
    "C7-004": ("OK", "Rap1 isoform unstated; RAP1 family fits."),
}
# Statement notes (not verdicts): findings on an admitted statement that the pair does not cause.
NOTES = {
    "S-2174779a187b0f31": "Rows 5 and 6 of P3C:36070693 (two sites) share this stmt_id; S414 kept.",
    "S-4d5895611906eeb5": "Object construct comes from the base readout register; no drug given.",
    "S-15d81eff7afd9980": "Ventral striatum resolved to nucleus accumbens by the base resolver.",
}
CHOICES = [
    "A pair is behind an admitted statement when its id is in the statement's rsi10.pairs; one entry per pair, its "
    "statements in store order.",
    "Verdicts are on the pair as built (mention, ruling, resolved id or context, the other end) and on whether the "
    "statement it admits reads right against its quote; a base-chain issue the pair does not cause is a statement note.",
    "M1's by-ruling key joins a statement's rulings with '+' when its fixes come from two rulings.",
    "M3 compares raw lines (bytes, LF) of store/rsi10's prefix with store/rsi9; protected stores by git status "
    "(tracked changes and untracked files); the three --check runs are external and logged.",
    "M6 counts store/rsi10 against store/rsi9 with rsi4_pairs.connectivity unchanged: a variable reads as its entity, so "
    "a new cx: or GENOTYPE entity is a new end.",
]


# ---------------------------------------------------------------- readers
def raw_lines(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n").split(b"\n")[:-1]


def jsonl(path):
    return [json.loads(x) for x in raw_lines(path)]


def dumps(x):
    return json.dumps(x, sort_keys=True, indent=1, ensure_ascii=False) + "\n"


def write(path, x):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(x))


def cnt(xs):
    return dict(sorted(collections.Counter(xs).items()))


def keys_of(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(k)
            keys_of(v, out)
    elif isinstance(x, list):
        for v in x:
            keys_of(v, out)
    return out


def words(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower())


def quote_of(row):
    run, pmid, ix = row.split(":")[:3]
    with open(os.path.join(MM, EXTRACT[run], pmid + ".json"), encoding="utf-8") as f:
        return json.load(f)["statements"][int(ix)]["quote"]


def shares_run(reason, quote, n=QUOTE_RUN):
    q = words(quote)
    grams = {tuple(q[i:i + n]) for i in range(len(q) - n + 1)}
    r = words(reason)
    return [" ".join(r[i:i + n]) for i in range(len(r) - n + 1) if tuple(r[i:i + n]) in grams]


# ---------------------------------------------------------------- the precision list
def end(ident, lab):
    return {"id": ident, "label": lab.get(ident) or ""} if ident else None


def stmt_view(r, lab):
    c = r.get("context") or {}
    v = {"stmt_id": r["stmt_id"], "row": r["rsi10"]["row"], "subject": end(r["subject"]["id"], lab),
         "relation": r["relation"], "sign": r["sign"], "polarity": r["polarity"],
         "object": end(r["object"]["id"], lab), "state": (r.get("system_state") or {}).get("state")}
    for k in ("region", "cell_population"):
        if c.get(k):
            v[k] = end(c[k], lab)
    for k in ("compartment", "preparation", "system"):
        if c.get(k) not in (None, "NOT_STATED"):
            v[k] = c[k]
    if (r.get("mechanism") or {}).get("site"):
        v["site"] = r["mechanism"]["site"]
    if r["stmt_id"] in NOTES:
        v["note"] = NOTES[r["stmt_id"]]
    return v


def precision_list(new, lab, man):
    pl = {p["pair"]: p for p in r4s.read_json(PAIRS)["pairs"]}
    behind = collections.defaultdict(list)
    for r in new:
        for k in r["rsi10"]["pairs"]:
            behind[k].append(r)
    errors, res = [], []
    for k in sorted(behind):
        p = pl.get(k)
        if p is None:
            errors.append(k + ": admitted, not in the pair list")
            continue
        fx = [f for r in behind[k] for f in r["rsi10"]["fixes"] if f["pair"] == k]
        f0 = fx[0]
        verdict, reason = VERDICTS.get(k, ("UNJUDGED", None))
        if verdict not in ("OK", "WRONG", "UNSURE"):
            errors.append(k + ": admitted, no verdict")
        if reason and len(reason.split()) > MAX_WORDS:
            errors.append(k + ": reason over %d words" % MAX_WORDS)
        overlap = sorted({g for r in behind[k] for g in shares_run(reason, quote_of(r["rsi10"]["row"]))})
        if overlap:
            errors.append(k + ": reason shares %d-word runs with a quote: %s" % (QUOTE_RUN, overlap))
        x = {"pair": k, "ruling": p["ruling"], "mention": p["mention"], "role": f0["role"], "slot": f0["slot"],
             "flags_set": sorted(f for f, v in (p.get("flags") or {}).items() if v.get("set")),
             "rows_admitted": sorted({row for f in fx for row in f["rows"]}),
             "statements": [stmt_view(r, lab) for r in behind[k]], "verdict": verdict, "reason": reason}
        if f0.get("id"):
            x["resolved"] = end(f0["id"], lab)
            x["shape"] = f0.get("shape")
            ent = ENTS.get(f0["id"]) or {}
            if ent.get("members"):
                x["members"] = [end(m, lab) for m in ent["members"]]
        else:
            x["context"] = {c: f0[c] for c in ("context", "compartment", "preparation", "system", "cell_population",
                                               "region") if f0.get(c)}
        res.append(x)
    extra = sorted(set(VERDICTS) - set(behind))
    errors += [k + ": verdict for a pair behind no admitted statement" for k in extra]
    wrong = [x["pair"] for x in res if x["verdict"] == "WRONG"]
    flags = collections.Counter(f for x in res for f in x["flags_set"])
    doc = {"schema": "mechmap/rsi10-new-pairs/v1", "brief": BRIEF + " §6 P7, §7 T2-2 (D-075)", "tool": VERSION,
           "check": "py -B discovery/mechmap/tools/rsi10_metrics.py --check",
           "unit": "every pair of runs/RSI-10/pairs-t1.json behind a store/rsi10 RSI10_CANDIDATE statement, with the "
                   "statements it admits (ids and store labels only)",
           "rule": {"verdict": "S10, hand-written in tools/rsi10_metrics.py VERDICTS over the pair list's hops and each "
                               "admitted statement's ends and quote: OK, WRONG or UNSURE, a reason of at most %d words; "
                               "blind to the orchestrator's verdicts" % MAX_WORDS,
                    "names_only": "no quote text: a reason sharing a run of %d words with an admitted statement's "
                                  "quote stops the build" % QUOTE_RUN,
                    "wrong": "a WRONG pair stops adoption; it is fixed by a general rule only (P7)",
                    "note": "a statement note records a finding the pair does not cause; it is not a verdict"},
           "given_rulings": GIVEN,
           "summary": {"pairs": len(res), "statements": sum(len(x["statements"]) for x in res),
                       "admitted_statements_store": len(new),
                       "pairs_by_ruling": cnt(x["ruling"] for x in res),
                       "verdicts": cnt(x["verdict"] for x in res),
                       "verdicts_by_ruling": {g: cnt(x["verdict"] for x in res if x["ruling"] == g)
                                              for g in sorted({x["ruling"] for x in res})},
                       "flags_set_on_judged": dict(sorted(flags.items())),
                       "unsure": [{"pair": x["pair"], "reason": x["reason"]} for x in res if x["verdict"] == "UNSURE"],
                       "wrong_admitted": wrong, "statement_notes": len(NOTES), "errors": errors},
           "pairs": res}
    stmt_pairs = {r["stmt_id"] for x in res for r in x["statements"]}
    if stmt_pairs != {r["stmt_id"] for r in new}:
        errors.append("statements without a judged pair: %s" % sorted({r["stmt_id"] for r in new} - stmt_pairs))
    return doc, errors + [w + ": WRONG, admitted" for w in wrong]


# ---------------------------------------------------------------- metrics
def git_status(paths):
    p = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--"] + list(paths), cwd=MM,
                       capture_output=True, text=True, check=True)
    return p.stdout.strip().splitlines()


def m3(lines10, lines9):
    out, regress = {}, 0
    for name, n in RSI9_LINES.items():
        a, b = lines10[name], lines9[name]
        diff = [i + 1 for i in range(n) if i >= len(a) or i >= len(b) or a[i] != b[i]]
        out[name] = {"rsi9_lines": len(b), "rsi10_lines": len(a), "prefix_lines_compared": n,
                     "prefix_lines_differing": diff, "rsi9_line_count_as_pinned": len(b) == n}
        regress += len(diff) + (len(b) != n)
    gs = git_status(PROTECTED)
    regress += len(gs)
    return {"against": "store/rsi9 (P3)", "prefix": out,
            "protected_stores": {"stores": list(PROTECTED), "git_status_porcelain": gs,
                                 "external": "py -B tools/rsi9_labels.py --check, py -B tools/rsi8b_store.py --check, "
                                             "py -B tools/rsi6_store.py --check: results in the brief's LOG (S10)"},
            "regressions": regress}


def m1(new, man):
    by_rule = cnt("+".join(sorted({f["ruling"] for f in r["rsi10"]["fixes"]})) for r in new)
    rows_per_stmt = collections.Counter(s for g in man["admitted_rows"].values() for rows in g.values()
                                        for ids in rows.values() for s in ids)
    man_ids = {s for g in man["admitted_by_ruling"].values() for s in g["stmt_ids"]}
    unexplained = sorted(r["stmt_id"] for r in new if r["rsi10"].get("label") != LABEL or not r["rsi10"]["fixes"]
                         or (r.get("panel") or {}).get("state") != "NOT_JUDGED")
    return {"new_statements": len(new), "by_ruling": by_rule,
            "by_ruling_manifest": {g: {k: v[k] for k in ("pairs", "rows", "statements")}
                                   for g, v in sorted(man["admitted_by_ruling"].items())},
            "by_pair": cnt(k for r in new for k in r["rsi10"]["pairs"]),
            "rows": man["counts"], "manifest_stmt_ids_equal_store": man_ids == {r["stmt_id"] for r in new},
            "statements_behind_2plus_rows": sorted(s for s, n in rows_per_stmt.items() if n >= 2),
            "held_by_rule": {k: {"pairs": len(v), "rows": sum(len(x) for x in v.values())}
                             for k, v in sorted(man["held_by_rule"].items())},
            "p4_listed": {"pairs": len(man["p4_listed"]),
                          "rows": sum(len(v) for v in man["p4_listed"].values())},
            "unexplained_new_statements": unexplained, "given_rulings": GIVEN}


def build(runs):
    lines10 = {n: raw_lines(os.path.join(STORE10, n)) for n in RSI9_LINES}
    lines9 = {n: raw_lines(os.path.join(STORE9, n)) for n in RSI9_LINES}
    rows10 = [json.loads(x) for x in lines10["statements-b.jsonl"]]
    rows9 = [json.loads(x) for x in lines9["statements-b.jsonl"]]
    ENTS.clear()
    ENTS.update({e["id"]: e for e in (json.loads(x) for x in lines10["entities.jsonl"])})
    lab = {k: e.get("label") or "" for k, e in ENTS.items()}
    new = rows10[RSI9_LINES["statements-b.jsonl"]:]
    man = r4s.read_json(os.path.join(STORE10, "manifest.json"))
    np_doc, errors = precision_list(new, lab, man)
    share, _ = r4s.m2()
    M3 = m3(lines10, lines9)
    m = {"schema": "mechmap/rsi10-metrics/v1", "brief": BRIEF + " §7 T2-2 (D-075)", "tool": VERSION,
         "store": man["version"], "rules": man["rules_version"], "pairs_version": man["pairs_version"],
         "check": "py -B discovery/mechmap/tools/rsi10_metrics.py --check", "choices": CHOICES,
         "inputs_sha256": {f"store/rsi10/{n}": r4s.sha_lf(os.path.join(STORE10, n))
                           for n in ("statements-b.jsonl", "entities.jsonl", "manifest.json")},
         "M1": m1(new, man),
         "M2": {"rule": "tools/rsi1_store.py m2(), unchanged: (subject, object, sign) against store/v3 R1 records; a cx: "
                        "id has no store/v3 entity, so it grades EXACT or NONE only",
                "rsi10_new": share(new),
                "by_ruling": {g: share([r for r in new if g in {f["ruling"] for f in r["rsi10"]["fixes"]}])
                              for g in sorted({f["ruling"] for r in new for f in r["rsi10"]["fixes"]})}},
         "M3": M3,
         "M4": {"model_calls": 0, "usd": 0, "requests": 0, "network": "none",
                "points": "from the loop ledger, not this file"},
         "M5": {k: np_doc["summary"][k] for k in ("pairs", "statements", "verdicts", "unsure", "wrong_admitted")},
         "M6": {"rule": "tools/rsi4_pairs.py connectivity (P7), unchanged; reported, not a gate",
                "rsi10": rp.connectivity(rows10, rows9, "store/rsi9")}}
    bad = sorted((keys_of(m, set()) | keys_of(np_doc, set())) & IDENTITY_KEYS)
    errors += ["identity key in output: " + k for k in bad]
    write(os.path.join(runs, "metrics.json"), m)
    write(os.path.join(runs, "new-pairs.json"), np_doc)
    stop = errors + [f"M3 regressions {M3['regressions']}"] * bool(M3["regressions"]) + [
        "unexplained " + i for i in m["M1"]["unexplained_new_statements"]] + (
        [] if m["M1"]["manifest_stmt_ids_equal_store"] else ["manifest admission record differs from the store"])
    return m, np_doc, stop


ENTS = {}


def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi10-metrics-check-")
    try:
        _, _, stop = build(tmp)
        bad = [n for n in RUN_FILES if not os.path.exists(os.path.join(RUNS, n))
               or r4s.sha_lf(os.path.join(tmp, n)) != r4s.sha_lf(os.path.join(RUNS, n))]
        print("rsi10_metrics --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        for s in stop:
            print("STOP", s)
        return 0 if not bad and not stop else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    with R6.rsi5_scope():
        _main()


def _main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] != ["build"]:
        sys.exit(__doc__)
    m, np_doc, stop = build(RUNS)
    print("M1", json.dumps({k: m["M1"][k] for k in ("new_statements", "by_ruling", "manifest_stmt_ids_equal_store",
                                                     "statements_behind_2plus_rows", "unexplained_new_statements")}))
    print("M2", json.dumps(m["M2"]["rsi10_new"]))
    print("M3 regressions", m["M3"]["regressions"], "| git status", m["M3"]["protected_stores"]["git_status_porcelain"])
    print("M5", json.dumps(m["M5"]))
    print("M6", json.dumps(m["M6"]["rsi10"]))
    for s in stop:
        print("STOP", s)
    sys.exit(1 if stop else 0)


if __name__ == "__main__":
    main()
