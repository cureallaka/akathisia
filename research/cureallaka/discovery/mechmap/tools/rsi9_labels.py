"""RSI-9: store/rsi9, the UBERON:0000955 label repair of store/rsi8b (HANDOFF-2026-10-19b §3 T1). No model call, no
network (an audit hook refuses every socket and URL open); stdlib only, nothing imported from a store builder.

    py -B discovery/mechmap/tools/rsi9_labels.py build     # store/rsi9, runs/RSI-9/metrics.json
    py -B discovery/mechmap/tools/rsi9_labels.py --check   # rebuild in memory, compare byte for byte (LF); exit 1 on a difference

The label comes from the UBERON release RSI-3 cached (work/cache/rsi3/0576406318ebf38e_uberon-basic.obo, gitignored),
read by this file's own parser: [Term] stanzas only, and in each only its first id: and name: line. store/rsi9:
- statements-b.jsonl is store/rsi8b's, byte-identical (statements carry ids only, never a label);
- entities.jsonl is store/rsi8b's with UBERON:0000955 given kind REGION (the kind of every other UBERON id in the store)
  and the obo's name for it, and each VARIABLE placed in UBERON:0000955 relabelled by the store's own rule,
  f"{entity label} {measure.replace('_', ' ')} in {place label}" (tools/r3b_store.py:477 and tools/r3_store.py:407,
  read to confirm the rule, never imported); every other line byte-identical;
- manifest.json: the inputs with sha256, the label source (sha256, final_url, fetch date, licence) and the rule.
The store is INERT: no engine, run or registration loads it.

metrics.json compares the written lines with store/rsi8b's line by line: statements differing (must be 0), entity lines
differing (must be 13, 1 + 12) with the before and after of each, and the entity labels still null or still embedding a
raw UBERON:/CL: id after the repair (count and ids). The build stops (exit 4) if a must fails, if the rule does not
reproduce the 12 labels as they stand in store/rsi8b (place label falling back to the raw id, as r3b_store's lab() does),
or if any entity line does not round-trip through json.dumps. No wall-clock in any output.
"""
import collections
import hashlib
import json
import os
import re
import sys


def _no_network(event, args):
    if event.startswith("socket.") or event.startswith("urllib."):
        raise PermissionError("RSI9 no network: " + event)


sys.addaudithook(_no_network)

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(MM))
BASE = os.path.join(MM, "store", "rsi8b")
STORE = os.path.join(MM, "store", "rsi9")
RUNS = os.path.join(MM, "runs", "RSI-9")
OBO = os.path.join(MM, "work", "cache", "rsi3", "0576406318ebf38e_uberon-basic.obo")
META = OBO + ".meta.json"
LICENCES = os.path.join(MM, "registry", "licences-v7.json")
HOSTS = os.path.join(MM, "registry", "hosts-v6.json")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19b.md"
VERSION = "rsi9-labels/v1"
TERM, KIND = "UBERON:0000955", "REGION"
EXPECTED_ENTITY_LINES = 13  # brief §3 T1: 1 term + 12 variables
RULE = "f\"{entity label} {measure.replace('_', ' ')} in {place label}\""
RULE_SOURCES = (("r3b_store.py", 477), ("r3_store.py", 407))
RAW_ID = re.compile(r"\b(?:UBERON|CL):\d")
# Brief correction C2 (HANDOFF-2026-10-19b §10): neither the meta nor runs/RSI-3/sources.json records a fetch time.
FETCH = {"date": "2026-10-13",
         "basis": "the RSI-3 LOG (discovery/mechmap/HANDOFF-2026-10-13c.md line 347: rsi3_fetch.py exit 0 at 08:00Z) and "
                  "the cached file's mtime (2026-10-13T08:00:25Z); the meta has no fetch-time field (Brief correction C2)",
         "fetched_by": "RSI-3, tools/rsi3_fetch.py, under registry/hosts-v6.json and registry/licences-v7.json"}


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def dumps(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_lf(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def sha_lf(path):
    return sha(read_lf(path))


def lines_of(path, stop):
    data = read_lf(path)
    if data and not data.endswith(b"\n"):
        stop.append(rel(path) + ": no final newline")
    return [x + b"\n" for x in data.split(b"\n")[:-1]]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def entity_line(row):
    return (json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


# ---------------------------------------------------------------- the obo


def obo_terms(path):
    """Each [Term] stanza of an OBO file as {tag: (value, line number)} for its first id: and first name: line. Every
    other stanza type, every other tag and the header are skipped."""
    cur = None
    with open(path, encoding="utf-8", newline="") as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\r\n")
            if line.startswith("[") and line.endswith("]"):
                if cur:
                    yield cur
                cur = {} if line == "[Term]" else None
            elif cur is not None:
                for tag in ("id", "name"):
                    if tag not in cur and line.startswith(tag + ": "):
                        cur[tag] = (line[len(tag) + 2:].strip(), n)
    if cur:
        yield cur


def obo_labels(path, stop):
    out = {}
    for t in obo_terms(path):
        if "id" not in t:
            stop.append(f"obo: a [Term] without id: near line {min(v[1] for v in t.values())}")
            continue
        tid = t["id"][0]
        if tid in out:
            stop.append(f"obo: {tid} repeats (lines {out[tid]['id_line']} and {t['id'][1]})")
        out[tid] = {"label": t["name"][0] if "name" in t else None, "id_line": t["id"][1],
                    "name_line": t["name"][1] if "name" in t else None}
    return out


def release_of(meta):
    tags = [m.group(1) for _, u in meta.get("hops", []) for m in [re.search(r"/releases/download/(v[0-9-]+)/", u)] if m]
    return tags[0] if len(set(tags)) == 1 else None


# ---------------------------------------------------------------- the rule


def rule(entity_label, measure, place_label):
    return f"{entity_label} {measure.replace('_', ' ')} in {place_label}"


def rule_sources(stop):
    out = []
    for f, n in RULE_SOURCES:
        p = os.path.join(HERE, f)
        lines = read_lf(p).decode("utf-8").split("\n")
        text = lines[n - 1].strip() if len(lines) >= n else ""
        if "replace('_', ' ')} in {" not in text:
            stop.append(f"{rel(p)}:{n} no longer holds the label rule")
        out.append({"path": rel(p), "line": n, "line_text": text, "sha256_lf": sha_lf(p)})
    return out


# ---------------------------------------------------------------- the build


def docs():
    stop = []
    st_lines = lines_of(os.path.join(BASE, "statements-b.jsonl"), stop)
    en_lines = lines_of(os.path.join(BASE, "entities.jsonl"), stop)
    rows = [json.loads(x) for x in en_lines]
    bad_trip = [n + 1 for n, (x, r) in enumerate(zip(en_lines, rows)) if entity_line(r) != x]
    if bad_trip:
        stop.append(f"store/rsi8b/entities.jsonl lines that do not round-trip: {bad_trip[:10]}")
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows):
        stop.append("store/rsi8b/entities.jsonl: an id repeats")
    obo = obo_labels(OBO, stop)
    meta = load(META)
    term = obo.get(TERM) or {}
    label = term.get("label")
    if not label:
        stop.append(f"obo: no name for {TERM}")
    if TERM not in by_id:
        stop.append(f"store/rsi8b/entities.jsonl: no {TERM}")
    sources = rule_sources(stop)

    def lab(eid):
        r = by_id.get(eid) or {}
        return r.get("label") or eid  # r3b_store.py lab(): the raw id when the label is missing

    new_rows, changes, not_reproduced = [], [], []
    for n, r in enumerate(rows):
        after = r
        if r["id"] == TERM:
            after = dict(r, kind=KIND, label=label)
        elif r.get("kind") == "VARIABLE" and r.get("place") == TERM:
            if not (by_id.get(r["entity"]) or {}).get("label"):
                stop.append(f"{r['id']}: its entity has no label")
            if rule(lab(r["entity"]), r["measure"], lab(r["place"])) != r["label"]:
                not_reproduced.append(r["id"])
            after = dict(r, label=rule(lab(r["entity"]), r["measure"], label))
        new_rows.append(after)
    if not_reproduced:
        stop.append(f"the rule does not reproduce store/rsi8b's label of {not_reproduced}")
    out_en = [entity_line(r) for r in new_rows]
    out_st = list(st_lines)

    # every comparison below reads the lines as written, not the change list
    st_diff = [n + 1 for n, (a, b) in enumerate(zip(st_lines, out_st)) if a != b]
    en_diff = [n + 1 for n, (a, b) in enumerate(zip(en_lines, out_en)) if a != b]
    if len(out_st) != len(st_lines) or st_diff:
        stop.append(f"statements differ: {len(st_diff)}")
    if len(out_en) != len(en_lines) or len(en_diff) != EXPECTED_ENTITY_LINES:
        stop.append(f"entity lines differing {len(en_diff)}, expected {EXPECTED_ENTITY_LINES}")
    for n in en_diff:
        b, a = json.loads(en_lines[n - 1]), json.loads(out_en[n - 1])
        changes.append({"line": n, "id": b["id"], "kind": a.get("kind"),
                        "fields_changed": sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)),
                        "before": b, "after": a})

    def residual(rs):
        ids = sorted(r["id"] for r in rs if r.get("label") is None or RAW_ID.search(r["label"]))
        return {"count": len(ids), "ids": ids}

    # reported, not a gate: the rule against every other VARIABLE, and the store's other UBERON labels against the obo
    others = [r for r in rows if r.get("kind") == "VARIABLE" and r.get("place") != TERM]
    other_bad = sorted(r["id"] for r in others if rule(lab(r["entity"]), r["measure"], lab(r["place"])) != r["label"])
    ub = [r for r in rows if r["id"].startswith("UBERON:") and r["id"] != TERM]
    ub_diff = [{"id": r["id"], "kind": r.get("kind"), "label": r.get("label"), "mention": (obo.get(r["id"]) or {}).get("label")}
               for r in ub if (obo.get(r["id"]) or {}).get("label") != r.get("label")]
    touching = [json.loads(x) for x in st_lines if TERM.encode() in x]
    fields = collections.Counter()
    for s in touching:
        for k in ("subject", "object"):
            if TERM in (s.get(k) or {}).get("id", ""):
                fields[k + ".id"] += 1
        if (s.get("context") or {}).get("region") == TERM:
            fields["context.region"] += 1

    with open(OBO, "rb") as f:
        obo_raw = f.read()
    lic =[s for s in load(LICENCES).get("sources", []) if str(s.get("source", "")).startswith("UBERON")]
    if len(lic) != 1:
        stop.append(f"registry/licences-v7.json: {len(lic)} UBERON entries")
    lic = lic[0] if lic else {}
    if sha(obo_raw) != meta.get("sha256"):
        stop.append("obo sha256 differs from its meta's")
    label_source = {
        "path": rel(OBO), "gitignored": True, "sha256": sha(obo_raw), "bytes": len(obo_raw),
        "meta": {"path": rel(META), "sha256_lf": sha_lf(META), "url": meta.get("url"), "final_url": meta.get("final_url"),
                 "last_modified": meta.get("last_modified"), "release": release_of(meta)},
        "fetch_date": FETCH["date"], "fetch_date_basis": FETCH["basis"], "fetched_by": FETCH["fetched_by"],
        "licence": lic.get("licence"), "licence_record": "registry/licences-v7.json, entry " + str(lic.get("source")),
        "attribution": f"UBERON (uberon-basic.obo), release {release_of(meta)}, {lic.get('licence')}",
        "parser": "rsi9_labels.obo_terms: [Term] stanzas only; the first id: and first name: line of each",
        "terms_parsed": len(obo),
        "taken": [{"id": TERM, "mention": label, "obo_id_line": term.get("id_line"), "obo_name_line": term.get("name_line")}]}
    rule_doc = {"text": RULE, "place_label_fallback": "the raw id when the label is null (r3b_store.py lab()); how the "
                "12 labels came to embed UBERON:0000955", "sources": sources, "use": "read to confirm the rule, never imported"}
    note = "one label repair: UBERON:0000955 and the VARIABLE entities placed in it; no statement changed"
    inputs = {rel(p): sha_lf(p) for p in (os.path.join(BASE, n) for n in ("statements-b.jsonl", "entities.jsonl",
                                                                          "manifest.json"))}
    inputs.update({rel(p): sha_lf(p) for p in (META, LICENCES, HOSTS)})
    inputs[rel(OBO)] = sha(obo_raw)
    manifest = {"schema": "mechmap/rsi9-store/v1", "brief": BRIEF + " T1", "tool": VERSION, "note": note,
                "inert": "never loaded by any engine, run or registration",
                "base": "store/rsi8b",
                "build": "statements-b.jsonl is store/rsi8b's, byte-identical; entities.jsonl is store/rsi8b's with "
                         f"{TERM} given kind {KIND} and the obo label, and each VARIABLE placed in {TERM} relabelled by "
                         "the rule; every other line byte-identical",
                "statements_total": len(out_st), "entities_total": len(out_en), "entity_lines_changed": len(en_diff),
                "label_source": label_source, "rule": rule_doc, "inputs_sha256_lf": inputs,
                "tool_versions_sha256_16": {"rsi9_labels.py": sha_lf(os.path.abspath(__file__))[:16]}}
    metrics = {"schema": "mechmap/rsi9-metrics/v1", "brief": BRIEF + " §3 T1", "tool": VERSION, "note": note,
               "check": "py -B discovery/mechmap/tools/rsi9_labels.py --check",
               "statements": {"lines_rsi8b": len(st_lines), "lines_rsi9": len(out_st), "lines_differing": len(st_diff),
                              "must": 0, "touching_term": len(touching), "touching_term_by_field": dict(sorted(fields.items())),
                              "carry_labels": False},
               "entities": {"lines_rsi8b": len(en_lines), "lines_rsi9": len(out_en), "lines_differing": len(en_diff),
                            "must": EXPECTED_ENTITY_LINES,
                            "differing_by_kind": dict(sorted(collections.Counter(c["kind"] for c in changes).items())),
                            "changes": changes},
               "labels_null_or_raw_id": {"pattern": RAW_ID.pattern, "rsi8b": residual(rows), "rsi9": residual(new_rows)},
               "info": {"rule_reproduces_other_variable_labels": {"variables": len(others),
                                                                  "reproduced": len(others) - len(other_bad),
                                                                  "not_reproduced": other_bad},
                        "other_uberon_labels_vs_obo": {"ids": len(ub), "kinds": dict(collections.Counter(
                            r.get("kind") for r in ub)), "equal": len(ub) - len(ub_diff), "differing": ub_diff}},
               "label_source_sha256": sha(obo_raw),
               "M4": {"model_calls": 0, "usd": 0, "requests": 0}}
    out = {os.path.join(STORE, "statements-b.jsonl"): b"".join(out_st),
           os.path.join(STORE, "entities.jsonl"): b"".join(out_en),
           os.path.join(STORE, "manifest.json"): dumps(manifest).encode("utf-8"),
           os.path.join(RUNS, "metrics.json"): dumps(metrics).encode("utf-8")}
    return out, metrics, stop


def stale(out):
    return [rel(p) for p, b in out.items() if not os.path.exists(p) or sha_lf(p) != sha(b)]


def main():
    a = sys.argv[1:]
    if a not in (["build"], ["--check"]):
        sys.exit(__doc__)
    out, m, stop = docs()
    if stop:
        print("rsi9_labels: STOP", stop)
        sys.exit(4)
    st, en, res = m["statements"], m["entities"], m["labels_null_or_raw_id"]
    print("statements: lines", st["lines_rsi9"], "differing", st["lines_differing"], "(must 0); touching", TERM,
          st["touching_term"], json.dumps(st["touching_term_by_field"]))
    print("entities: lines", en["lines_rsi9"], "differing", en["lines_differing"], f"(must {en['must']})",
          json.dumps(en["differing_by_kind"]))
    for c in en["changes"]:
        print(f"  line {c['line']} {c['id']}: {json.dumps({k: c['before'].get(k) for k in c['fields_changed']})} -> "
              f"{json.dumps({k: c['after'].get(k) for k in c['fields_changed']})}")
    print("labels null or embedding a raw UBERON:/CL: id: rsi8b", res["rsi8b"]["count"], "rsi9", res["rsi9"]["count"],
          res["rsi9"]["ids"])
    i = m["info"]
    print("info: rule reproduces", i["rule_reproduces_other_variable_labels"]["reproduced"], "of",
          i["rule_reproduces_other_variable_labels"]["variables"], "other VARIABLE labels; other UBERON labels equal to obo",
          i["other_uberon_labels_vs_obo"]["equal"], "of", i["other_uberon_labels_vs_obo"]["ids"])
    if a == ["--check"]:
        bad = stale(out)
        print("rsi9_labels --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        sys.exit(1 if bad else 0)
    for d in (STORE, RUNS):
        os.makedirs(d, exist_ok=True)
    for p, b in out.items():
        with open(p, "wb") as f:
            f.write(b)
        print("wrote", rel(p), len(b), sha(b)[:16])


if __name__ == "__main__":
    main()
