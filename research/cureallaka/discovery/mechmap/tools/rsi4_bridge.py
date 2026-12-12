"""RSI-4 T1 (HANDOFF-2026-10-13d §7 T1, P1, P5; Brief correction C3): the ChEBI -> ChEMBL bridge, counts only.

    py -B discovery/mechmap/tools/rsi4_bridge.py --plan   offline: reachable ChEMBL ids and the requests a build needs
    py -B discovery/mechmap/tools/rsi4_bridge.py          fetch what is not cached (§1.2 caps), write the outputs
    py -B discovery/mechmap/tools/rsi4_bridge.py --check  rebuild offline (0 requests) and compare; exit 1 if different

Inputs: UniChem src1src7 (work/cache/rsi4/, runs/RSI-4/sources.json) and the store/rsi3 build's v5 hits
(work/rsi3/build/v5-hits.jsonl, `rsi3_store` v5_hits; `rsi3_store.py --check` keeps it current). Outputs:
work/rsi4/chebi-chembl.json (chebi:N -> [chembl:CHEMBLn], from UniChem), work/rsi4/molecules.json (CHEMBLn ->
{parent, pref_name, molecule_type}, from ChEMBL molecule records), runs/RSI-4/bridge.json (counts only, no names).

ChEMBL records: every ChEMBL id UniChem reaches from any ChEBI id of any DRUG_VIA_CHEBI_ONLY hit, then every parent
not yet fetched (so each parent's own record is held), in sorted batches of 50 (`&limit=50`: the API pages at 20).
The parent is molecule_hierarchy.parent_chembl_id, else the id itself (r3b_resolve.chembl, l422).

Outcome of a hit, first rule that applies (P1, P5, C3): SHORT_SYNONYM (normalised key of 3 characters or fewer, P5;
what the bridge would have given is counted beside it), SEVERAL_CHEBI (2+ ChEBI ids), NO_UNICHEM_ROW, NO_CHEMBL_RECORD
(any UniChem ChEMBL id without a molecule record, so the parent set is unknown), UNIQUE_PARENT, SEVERAL_PARENTS.
"""
import collections
import gzip
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_guard as G  # noqa: E402
import rsi4_fetch as F  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
HITS = os.path.join(MM, "work", "rsi3", "build", "v5-hits.jsonl")
WORK = os.path.join(MM, "work", "rsi4")
OUT = os.path.join(MM, "runs", "RSI-4", "bridge.json")
API = "https://www.ebi.ac.uk/chembl/api/data/molecule.json?molecule_chembl_id__in="
BATCH = 50
SHORT_MAX = 3
CLASSES = ("SHORT_SYNONYM", "SEVERAL_CHEBI", "NO_UNICHEM_ROW", "NO_CHEMBL_RECORD", "UNIQUE_PARENT", "SEVERAL_PARENTS")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def unichem():
    """chebi:N -> sorted [chembl:CHEMBLn] and the file's counts."""
    with gzip.open(F.cache_path(F.UNICHEM), "rt", encoding="utf-8") as f:
        lines = f.read().splitlines()
    to = collections.defaultdict(set)
    for ln in lines[1:]:
        chembl, chebi = ln.split("\t")
        to["chebi:" + chebi.split(":")[-1]].add("chembl:" + chembl)
    back = collections.Counter(c for v in to.values() for c in v)
    return {k: sorted(v) for k, v in sorted(to.items())}, {
        "header": lines[0].replace("'", ""), "rows": len(lines) - 1, "chebi_ids": len(to), "chembl_ids": len(back),
        "chebi_with_2plus_chembl": sum(1 for v in to.values() if len(v) > 1),
        "chembl_with_2plus_chebi": sum(1 for n in back.values() if n > 1)}


def drug_hits():
    with open(HITS, "rb") as f:
        raw = f.read()
    hits = [h for h in map(json.loads, raw.decode("utf-8").splitlines())
            if h.get("kind") == "DRUG" and h.get("cls") == "DRUG_VIA_CHEBI_ONLY"]
    return hits, sha(raw.replace(b"\r\n", b"\n"))


def batches(ids):
    ids = sorted(i.split(":", 1)[1] for i in ids)
    return [API + ",".join(ids[i:i + BATCH]) + "&limit=%d" % BATCH for i in range(0, len(ids), BATCH)]


def records(urls, offline):
    got, metas = {}, []
    for url in urls:
        meta = F.fetch("chembl_molecules", url, offline)
        metas.append(meta)
        if meta.get("status") != 200:
            raise SystemExit("ChEMBL batch failed (logged as a tool failure): %s %s" % (meta.get("status"),
                                                                                      meta.get("errors")))
        with open(F.cache_path(url), encoding="utf-8") as f:
            doc = json.load(f)
        mols = doc["molecules"]
        if (doc.get("page_meta") or {}).get("total_count") != len(mols):
            raise SystemExit("ChEMBL batch paged: total_count %s, returned %d" % (
                (doc.get("page_meta") or {}).get("total_count"), len(mols)))
        for m in mols:
            mid = m["molecule_chembl_id"]
            got[mid] = {"parent": (m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or mid,
                        "pref_name": m.get("pref_name"), "molecule_type": m.get("molecule_type")}
    return got, metas


def classify(h, to, mols):
    """(class, parents or None) of one hit; SHORT_SYNONYM keys are classified as if unguarded, beside."""
    cands = h["cands"]
    if len(cands) > 1:
        cls, parents = "SEVERAL_CHEBI", None
    elif not to.get(cands[0]):
        cls, parents = "NO_UNICHEM_ROW", None
    elif any(c.split(":", 1)[1] not in mols for c in to[cands[0]]):
        cls, parents = "NO_CHEMBL_RECORD", None
    else:
        parents = sorted({mols[c.split(":", 1)[1]]["parent"] for c in to[cands[0]]})
        cls = "UNIQUE_PARENT" if len(parents) == 1 else "SEVERAL_PARENTS"
    if len(h["key"]) <= SHORT_MAX:  # the normalised key as written, spaces counted (rsi3 R-SHORT-ALIAS's len(k))
        return "SHORT_SYNONYM", cls, parents
    return cls, None, parents


def build(offline, plan=False):
    to, uc = unichem()
    hits, hits_sha = drug_hits()
    reach = sorted({c for h in hits for b in h["cands"] for c in to.get(b, ())})
    first = batches(reach)
    if plan:
        print("hits", len(hits), "reachable chembl ids", len(reach), "first-round requests", len(first),
              "cap", F.CAPS["chembl_molecules"], "already used", F.used("chembl_molecules"))
        return None
    mols, metas = records(first, offline)
    more = sorted({"chembl:" + m["parent"] for m in mols.values()} - {"chembl:" + k for k in mols})
    mols2, metas2 = records(batches(more), offline)
    mols.update(mols2)
    metas += metas2

    per = {c: {"outcomes": 0, "keys": set(), "chebi_ids": set(), "parents": set()} for c in CLASSES}
    short_would = collections.Counter()
    for h in hits:
        cls, would, parents = classify(h, to, mols)
        p = per[cls]
        p["outcomes"] += 1
        p["keys"].add(h["key"])
        p["chebi_ids"].update(h["cands"])
        if cls == "UNIQUE_PARENT":
            p["parents"].update(parents)
        if would:
            short_would[would] += 1
    salts = sum(1 for k, m in mols.items() if m["parent"] != k)
    uq = per["UNIQUE_PARENT"]
    uq_salt = sum(1 for h in hits if classify(h, to, mols)[0] == "UNIQUE_PARENT"
                  and any(mols[c.split(":", 1)[1]]["parent"] != c.split(":", 1)[1] for c in to[h["cands"][0]]))

    os.makedirs(WORK, exist_ok=True)
    files = {"chebi-chembl.json": to, "molecules.json": dict(sorted(mols.items()))}
    texts = {k: json.dumps(v, indent=0, sort_keys=True, ensure_ascii=False) + "\n" for k, v in files.items()}
    doc = {
        "schema": "mechmap/rsi4-bridge/v1", "brief": "HANDOFF-2026-10-13d.md §7 T1, P1, P5; Brief correction C3",
        "tool": "tools/rsi4_bridge.py",
        "inputs": {"unichem": dict(uc, sha256=sha(open(F.cache_path(F.UNICHEM), "rb").read())),
                   "v5_hits": {"path": "work/rsi3/build/v5-hits.jsonl", "sha256_lf": hits_sha,
                               "drug_via_chebi_only_outcomes": len(hits)}},
        "chembl": {"reachable_ids": len(reach), "parents_fetched_after": len(more),
                   "records": len(mols), "records_salt_or_child": salts,
                   "requests": sum(m.get("attempts") or 0 for m in metas),
                   "bytes": sum(m.get("bytes") or 0 for m in metas),
                   "cap": F.CAPS["chembl_molecules"], "batch": BATCH},
        "outcomes": {c: {"outcomes": per[c]["outcomes"], "distinct_keys": len(per[c]["keys"]),
                         "distinct_chebi_ids": len(per[c]["chebi_ids"])} for c in CLASSES},
        "unique_parent": {"distinct_parents": len(uq["parents"]), "outcomes_via_a_salt_or_child": uq_salt},
        "short_synonym_without_rule": dict(sorted(short_would.items())),
        "work_files": {k: {"path": "work/rsi4/" + k, "sha256": sha(t.encode("utf-8"))} for k, t in texts.items()},
        "rule": "P1: one ChEBI id, at least one UniChem ChEMBL id, all with records, parents collapsing to one id; "
                "P5: a key of 3 characters or fewer never resolves through the bridge",
    }
    assert sum(v["outcomes"] for v in doc["outcomes"].values()) == len(hits)
    return texts, json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def main(a):
    if "--plan" in a or "--check" in a:
        G.install(urls=())
    else:
        G.install(urls=("chembl_molecules",))
    if "--plan" in a:
        return build(True, plan=True)
    texts, text = build("--check" in a)
    if "--check" in a:
        bad = [k for k, t in texts.items() if open(os.path.join(WORK, k), encoding="utf-8").read() != t]
        with open(OUT, encoding="utf-8") as f:
            bad += [] if f.read() == text else ["bridge.json"]
        print("rsi4_bridge --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        sys.exit(1 if bad else 0)
    for k, t in texts.items():
        with open(os.path.join(WORK, k), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    d = json.loads(text)
    print(json.dumps({"chembl": d["chembl"], "outcomes": d["outcomes"], "unique_parent": d["unique_parent"],
                      "short": d["short_synonym_without_rule"]}))


if __name__ == "__main__":
    main(sys.argv[1:])
