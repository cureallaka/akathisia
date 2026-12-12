"""Resolution v2 with P3c's name fixes (HANDOFF-2026-10-07b P4; registry/r3-slice-v2.json `resolution_fixes`,
review-p3b-2026-10-07.json P3B-D5 and P3B-D6). No model call. Built on tools/r3b_resolve.py (imported unchanged:
store/r3b's manifest hashes it): every lookup, its order and its outcome are P3b's; only the names an entity is shown
with change, and failed lookups are sent again.

1. A drug-universe hit (lookup DRUG_UNIVERSE) takes the universe's label (registry/drug-universe-v1.json) as its
   standard name. (P3b recorded names only for ChEMBL-route hits, so these entities were shown by their id.)
2. A ChEMBL hit whose parent record has no preferred name shows the ChEMBL name it matched (a molecule synonym, or a
   salt form's preferred name), marked "(ChEMBL, no preferred name)", never a bare id. The name kept is the first
   that matched, in ChEMBL's result order (molecules, then the preferred name before the synonyms), so a rebuild from
   the cache reproduces it. A hit with a preferred name keeps P3b's label.
3. The mentions P3b left LOOKUP_FAILED are looked up again: net profile P3C (tools/net_p3c.py) reads an earlier run's
   failed record as a miss, so the request is sent once more; the outcome is whatever the host now answers.
A lookup cap reached in P3c is persisted in work/p3c/lookup-cap.json (P3b's file is not read or written).
"""
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r3b_resolve as rb  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_P3C = os.path.join(MM, "work", "p3c")
CAP_FILE = os.path.join(WORK_P3C, "lookup-cap.json")
NO_PREF = " (ChEMBL, no preferred name)"


class Web3(rb.Web):
    """rb.Web with the ChEMBL name each parent was matched by (`matched`: parent id -> name as ChEMBL writes it)."""

    def __init__(self, cap_file=CAP_FILE, fw=None):
        super().__init__(cap_file=cap_file, fw=fw)
        self.matched = {}

    def chembl(self, spellings, drug_norm):
        """rb.Web.chembl (the same requests, matching and parents), recording the first matching name per parent."""
        parents = set()
        for s in spellings:
            j = self.get_json(rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"}), s)
            for m in (j or {}).get("molecules") or []:
                names = [m.get("pref_name")] + [x.get("molecule_synonym") for x in m.get("molecule_synonyms") or []]
                hit = next((x for x in names if x and drug_norm(x) == s), None)
                if hit is None:
                    continue
                mid = m.get("molecule_chembl_id")
                par = (m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or mid
                if mid == par and m.get("pref_name"):
                    self.labels["chembl:" + par] = m["pref_name"]
                self.matched.setdefault("chembl:" + par, hit)
                parents.add("chembl:" + par)
        return parents


def universe_labels(du=None):
    """chembl id -> the universe's label (registry/drug-universe-v1.json)."""
    du = du or load_registry("drug-universe-v1.json")
    return {"chembl:" + d["chembl"]: d["label"] for d in du["drugs"] if d.get("chembl") and d.get("label")}


class Resolver3(rb.Resolver2):
    """rb.Resolver2 with fixes 1 and 2 (module docstring); every outcome is Resolver2's."""

    def __init__(self, v1, tables, web, reg=None, universe=None):
        super().__init__(v1, tables, web, reg)
        self.universe = universe if universe is not None else universe_labels()
        self.name_fixes = {}   # id -> "DRUG_UNIVERSE_LABEL" | "CHEMBL_MATCHED_NAME"

    def _chain(self, n, u, kind):
        o = super()._chain(n, u, kind)
        if kind == "DRUG" and o is not None and o.state == "RESOLVED" and o.via == "DRUG_UNIVERSE":
            lab = self.universe.get(o.id)
            if lab:
                self.labels[o.id] = {"kind": "DRUG", "label": lab}
                self.name_fixes[o.id] = "DRUG_UNIVERSE_LABEL"
        return o

    def _chembl(self, d):
        o = super()._chembl(d)
        if o and o.state == "RESOLVED" and not self.web.chembl_label(o.id):
            hit = (getattr(self.web, "matched", None) or {}).get(o.id)
            if hit:
                self.labels[o.id] = {"kind": "DRUG", "label": hit + NO_PREF}
                self.name_fixes[o.id] = "CHEMBL_MATCHED_NAME"
        return o
