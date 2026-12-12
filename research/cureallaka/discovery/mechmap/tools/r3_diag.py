"""The R3 specificity diagnostic (HANDOFF-2026-10-06b P8, T5; registry/va-v5.json `r3_specificity_diagnostic`). No model
call here; J1 and J2 judge through tools/panel/panel-p3a.mjs --name r3-diagnostic, as P7 does (CLEARED only when both
return SUPPORTED). A diagnostic, never a gate.

    py -B discovery/mechmap/tools/r3_diag.py items     # work/items/r3-diagnostic.jsonl + runs/P3A/r3-diagnostic/items.jsonl

Draw: the R3 statements gate.jsonl marks CLEARED, sorted by stmt_id, shuffled with the seed 20261059; for each type in
the order PLACE, STATE, SIGN, ENT the walk takes the first statements the corruption applies to, from PMIDs not yet
used, until 6 (24 items, distinct PMIDs; fewer is reported as drawn).
Corruptions (one field each; the choice among candidates is uniform with random.Random("<seed>:<stmt_id>:<type>") over
the sorted candidates):
- PLACE: the place of a variable end (the object's first, else the subject's) becomes another registered place of the
  same kind (region for a region, cell population for a cell population; OK rows of slice-ids-check.json) that is not
  named in the TEXT (any of its names, whole word) and is neither inside nor around the current place by NEST below
  (so the corruption names a different place, not a part or a whole of it). A cell population that is its own place
  moves with it.
- STATE: ACUTE becomes ADAPTED, ADAPTED becomes ACUTE, NAIVE becomes ADAPTED (registry); the regimen is kept as is.
- SIGN: the relation becomes its opposite (make_sc_calibration.SWAP, plus EXCITES / INHIBITS_FIRING, ADAPTS_UP /
  ADAPTS_DOWN, AGONIZES / ANTAGONIZES, MODULATES_POSITIVELY / _NEGATIVELY, and CONTRIBUTES_TO / INHIBITS for a construct
  object).
- ENT: the object's entity (a variable's entity) becomes another entity of the same kind not named in the TEXT: a
  protein, family or complex from the seeds-v1 hand list and engagement rows, a small molecule from r2-admission-v1's
  28, a drug from the 56 A-seed drugs, a region or cell population from the slice (a cell population that is its own
  place moves with it), a construct from r3-readouts-v1 (not named: neither its name nor a cleared phrase occurs).
Items render as P7 (tools/r3_gate.py Render) with the corrupted record.
"""
import copy
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import items_v2 as iv  # noqa: E402
import make_sc_calibration as mk  # noqa: E402
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3a  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3_store as rs  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(MM, "runs", "P3A", "r3-diagnostic")
ITEMS = os.path.join(it.ITEMS, "r3-diagnostic.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
TYPES = ("PLACE", "STATE", "SIGN", "ENT")
STATE_SWAP = {"ACUTE": "ADAPTED", "ADAPTED": "ACUTE", "NAIVE": "ADAPTED"}
SIGN_SWAP = dict(mk.SWAP, EXCITES="INHIBITS_FIRING", INHIBITS_FIRING="EXCITES", ADAPTS_UP="ADAPTS_DOWN",
                 ADAPTS_DOWN="ADAPTS_UP", AGONIZES="ANTAGONIZES", ANTAGONIZES="AGONIZES",
                 MODULATES_POSITIVELY="MODULATES_NEGATIVELY", MODULATES_NEGATIVELY="MODULATES_POSITIVELY")
# The diagnostic's own exclusion table (whole -> parts among the registered places); it only removes PLACE candidates.
NEST = {
    "UBERON:0002435": ["UBERON:0005382", "UBERON:0005383", "UBERON:0001873", "UBERON:0001874", "UBERON:0001882",
                       "UBERON:0012170", "UBERON:0012171", "UBERON:0001883"],
    "UBERON:0005382": ["UBERON:0005383", "UBERON:0001873", "UBERON:0001874"],
    "UBERON:0005383": ["UBERON:0001873", "UBERON:0001874"],
    "UBERON:0001882": ["UBERON:0012170", "UBERON:0012171"],
    "CL:1001474": ["CL:4023029", "CL:4023026", "CL:4030052"],
    "CL:4023029": ["CL:4030052"],
    "CL:0000700": ["CL:4072007", "CL:4072006"],
}


def nested(a, b):
    return b in NEST.get(a, ()) or a in NEST.get(b, ())


def rng(seed, sid, ctype):
    return random.Random(f"{seed}:{sid}:{ctype}")


def named_in(names, text):
    return any(len(n) >= nm.MIN_LEN and nm.occurrences(n, text) for n in names if n)


def var_end(r):
    """The role ('object' first, else 'subject') of a variable end, or None."""
    for role in ("object", "subject"):
        if r[role]["id"].startswith("var:"):
            return role
    return None


def corrupt_place(r, text, places, seed):
    """places: [(id, kind, names)]; returns the corrupted record or None."""
    role = var_end(r)
    if role is None:
        return None
    e, p, meas = rs.parse_var(r[role]["id"])
    kind = "CL" if p.startswith("CL:") else "UBERON"
    cands = sorted(pid for pid, k, names in places
                   if k == kind and pid != p and not nested(pid, p) and not named_in(names, text))
    if not cands:
        return None
    new = rng(seed, r["stmt_id"], "PLACE").choice(cands)
    out = copy.deepcopy(r)
    out[role]["id"] = rs.var_id(new if e == p else e, new, meas)
    return out


def corrupt_state(r):
    st = r["system_state"]["state"]
    if st not in STATE_SWAP:
        return None
    out = copy.deepcopy(r)
    out["system_state"]["state"] = STATE_SWAP[st]
    return out


def corrupt_sign(r):
    rel, obj = r["relation"], r["object"]["id"]
    if obj.startswith("construct:"):
        new = {"CONTRIBUTES_TO": "INHIBITS", "INHIBITS": "CONTRIBUTES_TO"}.get(rel)
    else:
        new = SIGN_SWAP.get(rel)
    if not new:
        return None
    out = copy.deepcopy(r)
    out["relation"] = new
    return out


def corrupt_ent(r, text, pools_by_kind, kind_of, seed):
    """pools_by_kind: kind -> [(id, names)]; kind_of(id) -> kind of an entity id."""
    obj = r["object"]["id"]
    if obj.startswith("var:"):
        e, p, meas = rs.parse_var(obj)
    else:
        e, p, meas = obj, None, None
    base = nm.base_id(e) if not iv.STATE.match(e) else iv.STATE.match(e).group(1)
    kind = kind_of(base)
    cands = sorted(cid for cid, names in pools_by_kind.get(kind, []) if cid not in (base, r["subject"]["id"]) and not named_in(names, text))
    if not cands:
        return None
    new = rng(seed, r["stmt_id"], "ENT").choice(cands)
    out = copy.deepcopy(r)
    if p is None:
        out["object"]["id"] = new
    else:
        out["object"]["id"] = rs.var_id(new, new if e == p else p, meas)
    return out


def draw(cleared_rows, texts, places, pools_by_kind, kind_of, seed, n_per_type=6):
    """[(type, original record, corrupted record)] per the module docstring."""
    order = sorted(cleared_rows, key=lambda r: r["stmt_id"])
    random.Random(seed).shuffle(order)
    used, out = set(), []
    for ctype in TYPES:
        n = 0
        for r in order:
            if n == n_per_type:
                break
            pm = r["evidence"]["pmid"]
            if pm in used:
                continue
            text = texts.get(pm, "")
            if ctype == "PLACE":
                c = corrupt_place(r, text, places, seed)
            elif ctype == "STATE":
                c = corrupt_state(r)
            elif ctype == "SIGN":
                c = corrupt_sign(r)
            else:
                c = corrupt_ent(r, text, pools_by_kind, kind_of, seed)
            if c is None:
                continue
            out.append((ctype, r, c))
            used.add(pm)
            n += 1
    return out


def diff(a, b):
    """The changed fields of a corruption (ids and enums only)."""
    d = {}
    for k in ("subject", "object"):
        if a[k]["id"] != b[k]["id"]:
            d[k] = b[k]["id"]
    if a["relation"] != b["relation"]:
        d["relation"] = b["relation"]
    if a["system_state"]["state"] != b["system_state"]["state"]:
        d["state"] = b["system_state"]["state"]
    return d


def pools(nmx, ents_v3, ok_ids):
    """(places, pools_by_kind, kind_of) for the corruptions (module docstring)."""
    sl, rd = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    regions, cells = rr.slice_rows(sl, ok_ids)
    places = [(r["id"], "UBERON", [r["label"]] + list(r["names"])) for r in regions] + \
             [(r["id"], "CL", [r["label"]] + list(r["names"])) for r in cells]
    kinds = {}
    pb = {"UBERON": [(r["id"], [r["label"]] + list(r["names"])) for r in regions],
          "CL": [(r["id"], [r["label"]] + list(r["names"])) for r in cells]}
    for pid, k, _ in places:
        kinds[pid] = k
    for row in load_registry("seeds-v1.json")["rows"]:
        if row.get("check") == "OK" and row.get("id") and row["kind"] in ("PROTEIN", "FAMILY", "COMPLEX"):
            names = rr.seed_names(row) + nmx.registered(row["id"])
            pb.setdefault(row["kind"], []).append((row["id"], names))
            kinds[row["id"]] = row["kind"]
    for x in load_registry("r2-admission-v1.json")["small_molecule_endpoints"]["list"]:
        pb.setdefault("SMALL_MOLECULE", []).append((x["id"], [x["label"]] + list(nmx.small_molecule_names(x["id"]))))
        kinds[x["id"]] = "SMALL_MOLECULE"
    for d in rs.read_json(os.path.join(MM, "runs", "P0", "engagement", "drugs.json"))["drugs"]:
        pb.setdefault("DRUG", []).append(("chembl:" + d["chembl"], [d["label"]] + list(d.get("names") or [])))
        kinds["chembl:" + d["chembl"]] = "DRUG"
    cleared = rs.cleared_readouts()
    for row in rd["readouts"]:
        c = row["construct"]
        pb.setdefault("CONSTRUCT", []).append((c, [c.split(":", 1)[1].replace("-", " ")] + list(cleared.get(c, []))))
        kinds[c] = "CONSTRUCT"

    def kind_of(eid):
        if eid in kinds:
            return kinds[eid]
        return {"PROTEIN": "PROTEIN", "FAMILY": "FAMILY", "COMPLEX": "COMPLEX"}.get((ents_v3.get(eid) or {}).get("kind"),
                                                                                       (ents_v3.get(eid) or {}).get("kind"))
    for k in pb:
        pb[k] = sorted(pb[k])
    return places, pb, kind_of


def main():
    a = sys.argv[1:]
    if a[:1] != ["items"]:
        sys.exit(__doc__)
    net_p3a.install()
    net.set_offline("--fetch" not in a)
    va = load_registry("va-v5.json")["r3_specificity_diagnostic"]
    rows, recs, ents_r3, nmx = rg.load_context()
    ents_v3 = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    gate = {g["stmt_id"]: g for g in rs.read_jsonl(rg.GATE)}
    cleared = [r for r in rows if (gate.get(r["stmt_id"]) or {}).get("outcome") == "CLEARED"]
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    texts = {p: rg.text_of(rec) for p, rec in recs.items()}
    try:
        places, pb, kind_of = pools(nmx, ents_v3, ok_ids)
        drawn = draw(cleared, texts, places, pb, kind_of, va["seed"])
        # entity rows for every id a corrupted record shows (labels)
        extra = {}
        for _, _, c in drawn:
            for k in ("subject", "object"):
                eid = c[k]["id"]
                parts = rs.parse_var(eid)[:2] if eid.startswith("var:") else (eid,)
                for p in parts:
                    if p not in ents_r3:
                        extra[p] = p
        if extra:
            sl, rd = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
            for row in rs.entity_rows(set(extra), ents_v3, sl, rd):
                ents_r3[row["id"]] = row
        render = rg.Render(ents_r3, nmx)
        names = set()
        for _, _, c in drawn:
            names |= render.guard_names(c, texts.get(c["evidence"]["pmid"], ""))
        nmx.prefetch_guard(names)
        items, tracked = [], []
        for ctype, r, c in drawn:
            pm = r["evidence"]["pmid"]
            rec = recs.get(pm) or {}
            iid = rg.item_id(r["stmt_id"], ctype)
            items.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "task": rg.TASK,
                          "slots": {"TITLE": rec.get("title") or "", "TEXT": texts.get(pm, ""),
                                    "STATEMENT": render.statement(c, texts.get(pm, ""))}})
            tracked.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": pm, "type": ctype, "corrupted": diff(r, c)})
    finally:
        nmx.save()
    it.dump_jsonl(ITEMS, items)
    it.dump_jsonl(TRACKED_ITEMS, tracked)
    by = {t: sum(1 for x in tracked if x["type"] == t) for t in TYPES}
    print("r3-diagnostic items", len(items), by, "cleared statements", len(cleared), "requests", net_p3a.counts())


if __name__ == "__main__":
    main()
