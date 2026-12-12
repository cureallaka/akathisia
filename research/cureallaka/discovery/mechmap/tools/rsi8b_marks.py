"""RSI-8b: the store-precision audit's per-statement marks, carried into the repo, the removal list and the
marks-check pairs (HANDOFF-2026-10-19 §6 P5-P6, §7 T0-T1; D-045). No model call, no network, standard library only;
imports nothing from the repo's tools or the audit's code.

    py -B discovery/mechmap/tools/rsi8b_marks.py build      # runs/RSI-8b/{marks,removals,marks-check-pairs}.json
    py -B discovery/mechmap/tools/rsi8b_marks.py --check    # rebuild in memory, compare byte for byte (LF)

The audit (outside the repo) is read only when its sha256 equals AUDIT_SHA256. marks.json holds, for each statement
the audit refuses under R-SUBTYPE-DROP or R-SUBTYPE-PAREN: stmt_id, origin, the statement's verdict and class, and
per mention the name, verdict, reasons, lost words and the resolved ids with the labels the audit lists. Ids and
names only: no sentence or quote text is read from the audit or the store. The statement verdict (worst mention:
REAL, then OTHER, then FALSE_POSITIVE) and class (named class, else subset only, else subregion only) follow the
audit's stated rules; the build stops unless they reproduce the audit's own counts. No wall-clock in any output.

removals.json (P5): the REAL statements of class named class or subset only, the OTHER statements and the PAREN
statement, each with its reason and mark; subregion-only and FALSE_POSITIVE statements stay in. Written before any
marks-check verdict; the store (T2) removes it minus any statement the check finds NOT_CONFIRMED.
marks-check-pairs.json (P6, blind): every OTHER statement, then Random(SEED).sample of N_SAMPLE over the sorted
named-class or subset ids, in draw order; per mark-bearing mention the name, the words the audit says were lost and
each resolved, region and end-place id with its label looked up in LABEL_SOURCES (first non-empty), else LABEL_MISSING.
marks-check-verdicts.json (T1b): hand-written, one verdict and reason per pair; build checks it lists the pairs in
order on SCALE and writes its counts, and --check fails if they are stale.
"""
import collections
import hashlib
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MM))
RUNS = os.path.join(MM, "runs", "RSI-8b")
STORE_RSI6 = os.path.join(MM, "store", "rsi6")
AUDIT = "<work>/audits/store-precision/audit.json"
AUDIT_SHA256 = "89846a8bc28ff93645e36f2862b4570db74cad93b211061bc7ede1ecb5a8c3ca"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19.md"
VERSION = "rsi8b-marks/v1.1"  # v1.1: a mention's text is keyed mention, not name (the privacy gate's IDENTITY_KEYS)
DROP, PAREN = "R-SUBTYPE-DROP", "R-SUBTYPE-PAREN"
REAL, OTHER, FP = "REAL_SUBTYPE_LOST", "OTHER_RESOLUTION_ERROR", "FALSE_POSITIVE"
RANK = {REAL: 0, OTHER: 1, FP: 2}
NAMED_CLASSES = ("patch/matrix", "pathway", "cell class (interneuron, transmitter, molecular marker, glia)",
                 "lesion/genotype/disease state")  # the audit's NAMED_CLASSES, as its counts name them
SUBSET = "activity- or function-defined subset"
CLASS_NAMED = "named class (patch/matrix, cell class, pathway, lesion state)"
CLASS_SUBSET, CLASS_SUBREGION = "subset only", "subregion only"
ORIGINS = ("BASE", "RSI1_CANDIDATE", "RSI3_CANDIDATE", "RSI4_CANDIDATE")
REMOVED_CLASSES = (CLASS_NAMED, CLASS_SUBSET)
BY_MARK, BY_PAREN = "SUBTYPE_DROPPED_BY_MARK", "SUBTYPE_PAREN"
SEED, N_SAMPLE = 20261019, 30
ENTITIES = os.path.join(STORE_RSI6, "entities.jsonl")
SLICE = os.path.join(MM, "registry", "r3-slice-v1.json")
LABEL_SOURCES = ("discovery/mechmap/store/rsi6/entities.jsonl",
                 "discovery/mechmap/registry/r3-slice-v1.json resolution.regions + resolution.cell_populations")
MISSING = "LABEL_MISSING"
VERDICTS = os.path.join(RUNS, "marks-check-verdicts.json")  # hand-written (T1b); the tool adds only its counts
SCALE = ("CONFIRMED", "NOT_CONFIRMED", "UNSURE")


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def dumps(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def load_audit():
    with open(AUDIT, "rb") as f:
        raw = f.read()
    got = hashlib.sha256(raw).hexdigest()
    if got != AUDIT_SHA256:
        sys.exit(f"rsi8b_marks: STOP audit sha256 {got} != pinned {AUDIT_SHA256}")
    return json.loads(raw.decode("utf-8"))


def store_ids():
    with open(os.path.join(STORE_RSI6, "statements-b.jsonl"), encoding="utf-8") as f:
        return {json.loads(line)["stmt_id"] for line in f if line.strip()}


def statement_class(mentions):
    cls = {c for m in mentions if m["verdict"] == REAL for c in m["reasons"]}
    if not cls:
        return None
    return CLASS_NAMED if cls & set(NAMED_CLASSES) else CLASS_SUBSET if SUBSET in cls else CLASS_SUBREGION


def drop_mention(c):
    return {"role": c["role"], "kind": c["mention_kind"], "mention": c["mention"], "verdict": c["verdict"],
            "reasons": list(c["reasons"]), "lost_words": list(c["residual_words"]),
            "resolved": [{"id": y["id"], "label": y["label"], "label_from": y["label_from"]} for y in c["resolved"]],
            "region": c["region"], "region_label": c["region_label"],
            "end_place": c["end_place"], "end_place_label": c["end_place_label"]}


def marks(audit):
    by = collections.OrderedDict()
    for c in audit[DROP]["cases"]:
        by.setdefault(c["stmt_id"], {"origin": c["origin"], "mentions": []})["mentions"].append(drop_mention(c))
    stmts = []
    for sid, s in by.items():
        if any(m["verdict"] not in RANK for m in s["mentions"]):
            sys.exit(f"rsi8b_marks: STOP {sid} has a mention verdict outside {sorted(RANK)}")
        verdict = min((m["verdict"] for m in s["mentions"]), key=RANK.get)
        stmts.append({"stmt_id": sid, "rule": DROP, "origin": s["origin"], "verdict": verdict,
                      "class": statement_class(s["mentions"]), "mentions": s["mentions"]})
    for c in audit[PAREN]["cases"]:
        stmts.append({"stmt_id": c["stmt_id"], "rule": PAREN, "origin": c["origin"], "verdict": None, "class": None,
                      "mentions": [{"role": c["role"], "mention": c["mention"], "entity": c["entity"],
                                    "resolved": [{"id": c["id"], "label": c["label"], "label_from": c["names_from"]}]}]})
    stmts.sort(key=lambda s: s["stmt_id"])
    return stmts


def counts(stmts):
    drop = [s for s in stmts if s["rule"] == DROP]
    return {"statements": len(stmts), "by_rule": {r: sum(1 for s in stmts if s["rule"] == r) for r in (DROP, PAREN)},
            "drop_by_verdict": {v: sum(1 for s in drop if s["verdict"] == v) for v in (REAL, OTHER, FP)},
            "drop_by_verdict_and_origin": {v: {o: sum(1 for s in drop if s["verdict"] == v and s["origin"] == o)
                                               for o in ORIGINS} for v in (REAL, OTHER, FP)},
            "real_by_class": {k: sum(1 for s in drop if s["class"] == k)
                              for k in (CLASS_NAMED, CLASS_SUBREGION, CLASS_SUBSET)},
            "drop_by_origin": {o: sum(1 for s in drop if s["origin"] == o) for o in ORIGINS},
            "drop_mentions": sum(len(s["mentions"]) for s in drop)}


def audit_agreement(audit, n):
    a, p = audit[DROP], audit[PAREN]
    want = {"drop_statements": a["statements_refused"], "drop_mentions": a["mentions_refused"],
            "drop_by_verdict": {v: a["statements_by_verdict"][v] for v in (REAL, OTHER, FP)},
            "unclassified": a["statements_by_verdict"]["UNCLASSIFIED"],
            "drop_by_verdict_and_origin": {v: a["statements_by_verdict_and_origin"][v] for v in (REAL, OTHER, FP)},
            "real_by_class": a["real_statements_by_class"], "drop_by_origin": a["by_origin"],
            "paren_statements": p["statements_refused"]}
    got = {"drop_statements": n["by_rule"][DROP], "drop_mentions": n["drop_mentions"],
           "drop_by_verdict": n["drop_by_verdict"], "unclassified": 0,
           "drop_by_verdict_and_origin": n["drop_by_verdict_and_origin"], "real_by_class": n["real_by_class"],
           "drop_by_origin": n["drop_by_origin"], "paren_statements": n["by_rule"][PAREN]}
    return {k: want[k] == got[k] for k in want}


def removal_reason(s):
    if s["rule"] == PAREN:
        return BY_PAREN
    if s["verdict"] == OTHER or (s["verdict"] == REAL and s["class"] in REMOVED_CLASSES):
        return BY_MARK
    return None


def mark_of(s):
    return {"rule": s["rule"], "verdict": s["verdict"], "class": s["class"]}


def removals_doc(stmts):
    rem = [s for s in stmts if removal_reason(s)]
    kept = [s for s in stmts if not removal_reason(s)]
    return {"schema": "mechmap/rsi8b-removals/v1", "brief": BRIEF + " T1", "tool": VERSION,
            "rule": "P5: R-SUBTYPE-DROP statements whose verdict is REAL_SUBTYPE_LOST with class named class or subset "
                    "only, or whose verdict is OTHER_RESOLUTION_ERROR, plus the R-SUBTYPE-PAREN statement; subregion "
                    "only and FALSE_POSITIVE stay in. Written before the marks check: T2 removes this list minus any "
                    "statement the check finds NOT_CONFIRMED (P6)",
            "audit_sha256": AUDIT_SHA256,
            "counts": {"removed": len(rem),
                       "by_reason": {r: sum(1 for s in rem if removal_reason(s) == r) for r in (BY_MARK, BY_PAREN)},
                       "by_mark": {"REAL_SUBTYPE_LOST " + CLASS_NAMED: sum(1 for s in rem if s["class"] == CLASS_NAMED),
                                   "REAL_SUBTYPE_LOST " + CLASS_SUBSET: sum(1 for s in rem if s["class"] == CLASS_SUBSET),
                                   OTHER: sum(1 for s in rem if s["verdict"] == OTHER),
                                   PAREN: sum(1 for s in rem if s["rule"] == PAREN)},
                       "by_origin": {o: sum(1 for s in rem if s["origin"] == o) for o in ORIGINS},
                       "marked_and_kept": {"REAL_SUBTYPE_LOST " + CLASS_SUBREGION:
                                           sum(1 for s in kept if s["class"] == CLASS_SUBREGION),
                                           FP: sum(1 for s in kept if s["verdict"] == FP)}},
            "removals": [{"stmt_id": s["stmt_id"], "origin": s["origin"], "reason": removal_reason(s),
                          "mark": mark_of(s)} for s in rem]}


def labeler():
    with open(ENTITIES, encoding="utf-8") as f:
        ents = {e["id"]: e.get("label") for e in (json.loads(line) for line in f if line.strip())}
    with open(SLICE, encoding="utf-8") as f:
        res = json.load(f)["resolution"]
    slc = {x["id"]: x.get("label") for x in res["regions"] + res["cell_populations"]}

    def lab(i, audit_label=None):
        if i is None:
            return None
        out = {"id": i, "label": MISSING, "label_source": None}
        for src, table in zip(LABEL_SOURCES, (ents, slc)):
            v = table.get(i)
            if v is not None and str(v).strip() not in ("", "None"):
                out = {"id": i, "label": v, "label_source": src}
                break
        if audit_label is not None and audit_label != out["label"]:
            out["audit_label"] = audit_label
        return out
    return lab


def pair(s, group, lab):
    ms = [m for m in s["mentions"] if m["verdict"] == s["verdict"]]
    return {"group": group, "stmt_id": s["stmt_id"], "origin": s["origin"], "audit_verdict": s["verdict"],
            "audit_class": s["class"] if s["verdict"] == REAL else OTHER,
            "mentions": [{"role": m["role"], "kind": m["kind"], "mention": m["mention"], "lost_words": m["lost_words"],
                          "audit_reasons": m["reasons"],
                          "resolved": [lab(y["id"], y["label"]) for y in m["resolved"]],
                          "region": lab(m["region"], m["region_label"]),
                          "end_place": lab(m["end_place"], m["end_place_label"])} for m in ms]}


def pairs_doc(stmts):
    lab = labeler()
    other = sorted(s["stmt_id"] for s in stmts if s["verdict"] == OTHER)
    population = sorted(s["stmt_id"] for s in stmts if s["verdict"] == REAL and s["class"] in REMOVED_CLASSES)
    drawn = random.Random(SEED).sample(population, N_SAMPLE)
    by = {s["stmt_id"]: s for s in stmts}
    entries = [pair(by[i], "OTHER", lab) for i in other] + [pair(by[i], "SAMPLE", lab) for i in drawn]
    labels = [x for e in entries for m in e["mentions"]
              for x in m["resolved"] + [m["region"], m["end_place"]] if x is not None]
    return {"schema": "mechmap/rsi8b-marks-check-pairs/v1", "brief": BRIEF + " T1a", "tool": VERSION,
            "blind": "committed before any verdict exists (P6, R7-2, R7-3); verdicts are a separate file and commit",
            "audit_sha256": AUDIT_SHA256,
            "groups": {"OTHER": {"rule": "every OTHER_RESOLUTION_ERROR statement, sorted by stmt_id", "n": len(other)},
                       "SAMPLE": {"rule": f"random.Random({SEED}).sample(population, {N_SAMPLE}), population = the "
                                          "sorted stmt_ids of REAL_SUBTYPE_LOST statements of class named class or "
                                          "subset only; listed in draw order",
                                  "population": len(population),
                                  "population_sha256": hashlib.sha256("\n".join(population).encode()).hexdigest(),
                                  "n": len(drawn),
                                  "by_class": {k: sum(1 for i in drawn if by[i]["class"] == k)
                                               for k in REMOVED_CLASSES}}},
            "mentions_listed": "the statement's mark-bearing mentions (mention verdict = statement verdict)",
            "label_sources": list(LABEL_SOURCES),
            "label_rule": "first source with a non-empty label for the id; else " + MISSING + ", never guessed; "
                          "audit_label is shown only where the audit's label differs",
            "labels": {"looked_up": len(labels), MISSING: sum(1 for x in labels if x["label"] == MISSING),
                       "differs_from_audit": sum(1 for x in labels if "audit_label" in x)},
            "verdict_scale": {"CONFIRMED": "the mention names something narrower than the label, so the statement "
                                           "over-generalises",
                              "NOT_CONFIRMED": "the label already carries what the mention means",
                              "UNSURE": "neither can be told from the names and ids"},
            "pairs": entries}


def verdicts_doc(pairs, stop):
    """T1b: the hand-written verdicts, checked against the pairs; counts and gate tallies generated here."""
    if not os.path.exists(VERDICTS):
        return None
    with open(VERDICTS, encoding="utf-8") as f:
        v = json.load(f)
    entries = v["verdicts"]
    if [(e["group"], e["stmt_id"]) for e in entries] != [(p["group"], p["stmt_id"]) for p in pairs["pairs"]]:
        stop.append("verdicts do not list the pairs in order")
    stop += [f"bad verdict or empty reason: {e['stmt_id']}" for e in entries
             if e["verdict"] not in SCALE or not str(e.get("reason") or "").strip()]
    tally = {g: {s: sum(1 for e in entries if e["group"] == g and e["verdict"] == s) for s in SCALE}
             for g in ("OTHER", "SAMPLE")}
    v["counts"] = {"pairs": len(entries), "by_group": tally,
                   "gate_inputs": {"SAMPLE NOT_CONFIRMED": tally["SAMPLE"]["NOT_CONFIRMED"],
                                   "OTHER NOT_CONFIRMED": tally["OTHER"]["NOT_CONFIRMED"],
                                   "UNSURE": tally["SAMPLE"]["UNSURE"] + tally["OTHER"]["UNSURE"]},
                   "gate": "P6: 0 NOT_CONFIRMED among the sampled, and none among OTHER that the orchestrator "
                           "agrees with; the orchestrator's blind check decides, not this file"}
    return dumps(v)


def docs():
    audit = load_audit()
    stmts = marks(audit)
    n = counts(stmts)
    agree = audit_agreement(audit, n)
    ids = store_ids()
    missing = [s["stmt_id"] for s in stmts if s["stmt_id"] not in ids]
    stop = [f"count disagrees with the audit: {k}" for k, ok in agree.items() if not ok]
    stop += [f"not in store/rsi6: {i}" for i in missing]
    if len({s["stmt_id"] for s in stmts}) != len(stmts):
        stop.append("a stmt_id is refused under both rules")
    m = {"schema": "mechmap/rsi8b-marks/v1", "brief": BRIEF + " T0", "tool": VERSION,
         "note": "the store-precision audit's own per-statement marks, carried as data (D-045): a dated correction "
                 "key for known statements, not a rule; ids and names only",
         "audit": {"path": AUDIT, "sha256": AUDIT_SHA256, "schema": audit["schema"], "commit": audit["commit"],
                   "rules_version": audit["rules_version"], "subtype_paren_version": audit["subtype_paren_version"],
                   "verdict_rules": audit[DROP]["verdict_rules"]},
         "statement_rules": {"verdict": "worst mention: REAL_SUBTYPE_LOST, then OTHER_RESOLUTION_ERROR, then "
                                        "FALSE_POSITIVE (the audit's rule)",
                             "class": "REAL statements only: named class if any REAL mention's reason is in "
                                      "named_classes, else subset only if one is '" + SUBSET + "', else subregion "
                                      "only (the audit's rule)",
                             "named_classes": list(NAMED_CLASSES)},
         "store": {"path": rel(os.path.join(STORE_RSI6, "statements-b.jsonl")),
                   "sha256_lf": sha_lf(os.path.join(STORE_RSI6, "statements-b.jsonl")),
                   "statements": len(ids), "marked_in_store": len(stmts) - len(missing),
                   "marked_not_in_store": len(missing)},
         "counts": n, "agrees_with_audit_counts": agree, "statements": stmts}
    pairs = pairs_doc(stmts)
    out = {os.path.join(RUNS, "marks.json"): dumps(m), os.path.join(RUNS, "removals.json"): dumps(removals_doc(stmts)),
           os.path.join(RUNS, "marks-check-pairs.json"): dumps(pairs)}
    v = verdicts_doc(pairs, stop)
    if v is not None:
        out[VERDICTS] = v
    return out, stop


def main():
    a = sys.argv[1:]
    if a[:1] not in (["build"], ["--check"]):
        sys.exit(__doc__)
    out, stop = docs()
    if stop:
        print("rsi8b_marks: STOP", stop)
        sys.exit(4)
    if a[0] == "--check":
        bad = [rel(p) for p, text in out.items()
               if not os.path.exists(p) or sha_lf(p) != hashlib.sha256(text.encode("utf-8")).hexdigest()]
        print("rsi8b_marks --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        sys.exit(1 if bad else 0)
    os.makedirs(RUNS, exist_ok=True)
    for p, text in out.items():
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", rel(p), sha_lf(p)[:16])
    m = json.loads(out[os.path.join(RUNS, "marks.json")])
    print("counts", json.dumps(m["counts"], ensure_ascii=False))
    print("agrees_with_audit_counts", json.dumps(m["agrees_with_audit_counts"]))
    print("store", json.dumps(m["store"]))
    r = json.loads(out[os.path.join(RUNS, "removals.json")])
    print("removals", json.dumps(r["counts"], ensure_ascii=False))
    p = json.loads(out[os.path.join(RUNS, "marks-check-pairs.json")])
    print("pairs", json.dumps({k: {x: y for x, y in g.items() if x != "rule"} for k, g in p["groups"].items()}),
          json.dumps(p["labels"]))
    if VERDICTS in out:
        print("verdicts", json.dumps({k: x for k, x in json.loads(out[VERDICTS])["counts"].items() if k != "gate"}))


if __name__ == "__main__":
    main()
