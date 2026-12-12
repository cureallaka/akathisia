"""identity-v1: the repurposing ledger's ChEMBL parent identity (HANDOFF-2026-10-19-identity.md T2). Deterministic;
no model call; offline.

    py -B discovery/fingerprint/repurposing/identity_v1.py build      # -> repurposing/identity-v1.json
    py -B discovery/fingerprint/repurposing/identity_v1.py --check    # rebuild and compare; exit 1 on a difference

Reads only
  - the cached ChEMBL molecule.json batches and their manifest in ../.cache/chembl-parents-2026-10-19/ (gitignored;
    fetched from www.ebi.ac.uk on 2026-10-19 by the loop's ledger-parent audit). Every file's sha256 and byte length
    must match the manifest, and every page must be complete, or the build stops;
  - the molecule_chembl_id values of ledger-v1.json. The ledger is parsed with a key allowlist, so every other field,
    corpus_all_strata and every corpus-aggregate field included, is dropped on load and never read;
  - the ChEMBL entry of discovery/mechmap/registry/licences-v7.json.

Writes ids and names only: one record per ledger molecule (its ChEMBL parent, and pref_name, molecule_type, max_phase
and first_approval for the molecule and for the parent), one record per distinct parent with its ledger member ids,
the counts, and provenance. ledger-v1.json is not changed; per-drug counts should use `parents`.
A parent whose own ChEMBL record carries no molecule_hierarchy is taken as a root and marked own_hierarchy "none";
a parent that names another parent stops the build.
"""
import collections
import hashlib
import json
import os
import re
import sys
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(FP, "..", ".."))
CACHE = os.path.join(FP, ".cache", "chembl-parents-2026-10-19")
LEDGER = os.path.join(HERE, "ledger-v1.json")
LICENCES = os.path.join(ROOT, "discovery", "mechmap", "registry", "licences-v7.json")
OUT = os.path.join(HERE, "identity-v1.json")

LEDGER_KEYS = {"schema", "registration_id", "rows", "molecule_chembl_id"}
FIELDS = ("pref_name", "molecule_type", "max_phase", "first_approval")


class BuildError(Exception):
    pass


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def chembl_key(cid):
    m = re.fullmatch(r"CHEMBL(\d+)", cid)
    return (0, int(m.group(1)), cid) if m else (1, 0, cid)


def ledger_ids():
    """(schema, registration_id, rows read, sorted distinct molecule ids). Keys outside LEDGER_KEYS never survive parsing."""
    def keep(pairs):
        return {k: v for k, v in pairs if k in LEDGER_KEYS}
    with open(LEDGER, encoding="utf-8") as f:
        doc = json.load(f, object_pairs_hook=keep)
    ids = [r.get("molecule_chembl_id") for r in doc["rows"]]
    if not all(isinstance(i, str) and i for i in ids):
        raise BuildError("ledger row without molecule_chembl_id")
    return doc.get("schema"), doc.get("registration_id"), len(ids), sorted(set(ids), key=chembl_key)


def cached_records():
    """(manifest, file list, {molecule_chembl_id: record}) from the verified cache."""
    mpath = os.path.join(CACHE, "manifest.json")
    if not os.path.exists(mpath):
        raise BuildError("no cache at " + rel(CACHE) + " (HANDOFF-2026-10-19-identity.md T1 copies it)")
    with open(mpath, "rb") as f:
        mbytes = f.read()
    manifest = json.loads(mbytes)
    files, recs = [], {}
    for r in manifest["requests"]:
        name = os.path.basename(r["file"])
        with open(os.path.join(CACHE, name), "rb") as f:
            data = f.read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != r["sha256"] or len(data) != r["bytes"]:
            raise BuildError(f"{name}: sha256 or length differs from the manifest")
        if r["status"] != 200 or urlsplit(r["url"]).hostname != manifest["host"]:
            raise BuildError(f"{name}: status {r['status']} or host differs from the manifest")
        page = json.loads(data)
        mols = page["molecules"]
        meta = page["page_meta"]
        if meta.get("next") is not None or meta.get("total_count") != len(mols) or len(mols) != r["records_returned"]:
            raise BuildError(f"{name}: incomplete page")
        for m in mols:
            cid = m["molecule_chembl_id"]
            if cid in recs:
                raise BuildError(f"{cid}: cached twice")
            recs[cid] = m
        files.append({"file": name, "sha256": digest, "bytes": len(data), "records": len(mols)})
    manifest["_sha256"] = hashlib.sha256(mbytes).hexdigest()
    return manifest, files, recs


def phase(v):
    if v is None:
        return None
    x = float(v)
    return int(x) if x.is_integer() else x


def fields(m, prefix=""):
    return {prefix + "pref_name": m.get("pref_name"), prefix + "molecule_type": m.get("molecule_type"),
            prefix + "max_phase": phase(m.get("max_phase")), prefix + "first_approval": m.get("first_approval")}


def parent_of(cid, recs):
    m = recs.get(cid)
    if m is None:
        raise BuildError(f"{cid}: no cached record")
    h = m.get("molecule_hierarchy")
    if not h or h.get("molecule_chembl_id") != cid or not h.get("parent_chembl_id"):
        raise BuildError(f"{cid}: no usable molecule_hierarchy")
    return h["parent_chembl_id"]


def own_hierarchy(pid, recs):
    """"self" when the parent's record names itself as parent; "none" when ChEMBL gives it no molecule_hierarchy
    (it is then a root: nothing above it). A parent that names another parent stops the build."""
    m = recs.get(pid)
    if m is None:
        raise BuildError(f"{pid}: parent has no cached record")
    h = m.get("molecule_hierarchy")
    if h is None:
        return "none"
    if h.get("molecule_chembl_id") != pid or h.get("parent_chembl_id") != pid:
        raise BuildError(f"{pid}: parent is not its own parent")
    return "self"


def licence_entry():
    with open(LICENCES, encoding="utf-8") as f:
        reg = json.load(f)
    hits = [s for s in reg["sources"] if s.get("source") == "ChEMBL"]
    if len(hits) != 1:
        raise BuildError("licences-v7.json: expected one ChEMBL entry, found " + str(len(hits)))
    return hits[0]


def result():
    schema, reg_id, n_rows, ids = ledger_ids()
    manifest, files, recs = cached_records()

    molecules, members = [], collections.defaultdict(list)
    for cid in ids:
        pid = parent_of(cid, recs)
        rec ={"molecule_chembl_id": cid, "parent_chembl_id": pid, "same_as_parent": pid == cid}
        rec.update(fields(recs[cid]))
        rec.update(fields(recs[pid], "parent_"))
        molecules.append(rec)
        members[pid].append(cid)

    in_ledger = set(ids)
    parents = []
    for pid in sorted(members, key=chembl_key):
        rec = {"parent_chembl_id": pid, "in_ledger": pid in in_ledger, "own_hierarchy": own_hierarchy(pid, recs),
               "members": sorted(members[pid], key=chembl_key), "n_members": len(members[pid])}
        rec.update(fields(recs[pid]))
        parents.append(rec)
    shared = [p for p in parents if p["n_members"] > 1]

    utcs = sorted(r["utc"] for r in manifest["requests"])
    days = sorted({u[:10] for u in utcs})
    endpoints = sorted({urlsplit(r["url"])._replace(query="", fragment="").geturl() for r in manifest["requests"]})
    lic = licence_entry()
    return {
        "schema": "fingerprint/repurposing/identity/v1",
        "built_by": rel(os.path.abspath(__file__)),
        "handoff": "discovery/fingerprint/repurposing/HANDOFF-2026-10-19-identity.md T2",
        "banner": ("ChEMBL parent identity of the repurposing ledger's molecules. Ids and names only. ledger-v1.json is "
                   "unchanged; per-drug counts should use `parents`, not ledger molecule ids."),
        "input": {"ledger": rel(LEDGER), "ledger_schema": schema, "ledger_registration_id": reg_id,
                  "ledger_rows_read": n_rows, "ledger_field_read": "molecule_chembl_id"},
        "counts": {"molecules": len(molecules),
                   "parent_differs": sum(1 for r in molecules if not r["same_as_parent"]),
                   "distinct_parents": len(parents),
                   "parents_shared": len(shared),
                   "molecules_under_shared_parents": sum(p["n_members"] for p in shared)},
        "provenance": {"host": manifest["host"], "endpoints": endpoints,
                       "retrieved": days[0] if len(days) == 1 else days[0] + ".." + days[-1],
                       "retrieved_utc_first": utcs[0], "retrieved_utc_last": utcs[-1],
                       "cache_dir": rel(CACHE), "manifest_sha256": manifest["_sha256"],
                       "cached_records": len(recs), "files": files,
                       "licence_registry": rel(LICENCES), "licence_entry": lic["source"], "licence": lic.get("licence")},
        "molecules": molecules,
        "parents": parents,
    }


def text(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def summary(r):
    c = r["counts"]
    return " ".join(f"{k}={c[k]}" for k in ("molecules", "parent_differs", "distinct_parents", "parents_shared",
                                             "molecules_under_shared_parents"))


def main():
    args = sys.argv[1:]
    if args not in (["build"], ["--check"]):
        print("usage: py -B discovery/fingerprint/repurposing/identity_v1.py build | --check")
        sys.exit(2)
    try:
        r = result()
    except BuildError as e:
        print("identity_v1: " + str(e))
        sys.exit(2)
    if args == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text(r)
        print("identity_v1 --check: " + ("OK" if ok else "STALE") + " " + summary(r))
        sys.exit(0 if ok else 1)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text(r))
    print("wrote " + rel(OUT) + " " + summary(r))


if __name__ == "__main__":
    main()
