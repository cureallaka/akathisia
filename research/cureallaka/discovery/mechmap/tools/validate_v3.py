"""Statement validator on vocab-v3 (HANDOFF-2026-10-05b P3; SPEC v1.2 §17; registry/vocab-v3.json).

validate.py (vocab-v2) is one of the 13 files the P2 store manifest hashes (Brief correction C2), so v3 wraps
it: every v2 rule (M01-M21) runs with vocab-v3's tables, plus
  M03  ACTIVE_FORM: the sign must be +1 or -1 (vocab-v3 writes the relation's sign as "+1 or -1");
  M22  ACTIVE_FORM: subject uniprot:<acc>@<site>:p and object uniprot:<acc>, the same accession (a state is
       never inferred, so a subject without a site fails);
  M23  a UniProt catalytic-activity statement (extraction.tool uniprot_rest) with water or hydron as an
       endpoint (vocab-v3 trivial_reaction_participants are dropped, P4).
Fixtures: the v2 set (tests/fixtures, tests/expected_bad.txt) must behave under v3 as under v2, and the v3 set
(tests/p2b/fixtures, tests/p2b/expected_bad_v3.txt, made by tests/p2b/make_fixtures_v3.py) covers M03 for
ACTIVE_FORM, M22 and M23.

    py -B discovery/mechmap/tools/validate_v3.py [--projection] <statements.jsonl> [...]
    py -B discovery/mechmap/tools/validate_v3.py --selftest
"""
import contextlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate as v2  # noqa: E402
from mmlib import MM, load_registry  # noqa: E402

VOCAB = load_registry("vocab-v3.json")
CODES = dict(v2.CODES)
CODES.update({
    "M22": "ACTIVE_FORM subject is not a phospho-state of its object protein",
    "M23": "water or hydron as an endpoint of a UniProt catalytic-activity statement",
})
STATE = re.compile(r"^uniprot:([A-Z0-9]+)@[A-Z]\d+:p$")
TRIVIAL = {k.lower() for k in VOCAB["trivial_reaction_participants"]}


@contextlib.contextmanager
def _v3_tables():
    saved = (v2.VOCAB, v2.TIER_RANK, v2.QUANT_RELATIONS, v2.FAMILY_ID)
    v2.VOCAB = VOCAB
    v2.TIER_RANK = {t: i for i, t in enumerate(VOCAB["tiers"])}
    v2.QUANT_RELATIONS = {r for r, v in VOCAB["relations"].items() if v.get("quant")}
    v2.FAMILY_ID = re.compile(r"^fam:(" + "|".join(n["ns"] for n in VOCAB["family_ids"]["namespaces_in_precedence"]) + r"):\S+$")
    try:
        yield
    finally:
        v2.VOCAB, v2.TIER_RANK, v2.QUANT_RELATIONS, v2.FAMILY_ID = saved


def check(s, projection=False):
    with _v3_tables():
        errs = v2.check(s, projection)
    if any(c in ("M01", "M02") for c, _ in errs):
        return errs
    if s.get("relation") == "ACTIVE_FORM":
        errs = [e for e in errs if e[0] != "M03"]
        if str(s.get("sign")) not in ("+1", "-1"):
            errs.append(("M03", f"ACTIVE_FORM sign {s.get('sign')}"))
        sid = str(v2.get(s, "subject.id") or "")
        oid = str(v2.get(s, "object.id") or "")
        m = STATE.match(sid)
        if not m or oid != "uniprot:" + m.group(1):
            errs.append(("M22", f"{sid} -> {oid}"))
    if (s.get("extraction") or {}).get("tool") == "uniprot_rest":
        for who in ("subject", "object"):
            eid = str(v2.get(s, f"{who}.id") or "")
            if eid.lower() in TRIVIAL:
                errs.append(("M23", eid))
    return errs


def validate_file(path, projection=False):
    bad = 0
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            for code, detail in check(json.loads(line), projection):
                bad += 1
                print(f"{path}:{n}: {code} {CODES[code]} ({detail})")
    return bad


def _expected(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line:
                loc, code = line.split()
                out[loc] = code
    return out


def _run_set(fixtures_dir, expected_file, label):
    failures, seen = 0, set()
    good_dir = os.path.join(fixtures_dir, "good")
    for name in sorted(os.listdir(good_dir)):
        with open(os.path.join(good_dir, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                errs = check(json.loads(line), name.startswith("projection"))
                if errs:
                    failures += 1
                    print(f"{label} GOOD fixture failed: {name}:{n} {errs}")
    expected = _expected(expected_file)
    bad_dir = os.path.join(fixtures_dir, "bad")
    for name in sorted(os.listdir(bad_dir)):
        with open(os.path.join(bad_dir, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                loc = f"{name}:{n}"
                codes = {c for c, _ in check(json.loads(line), name.startswith("projection"))}
                want = expected.get(loc)
                if want is None or want not in codes:
                    failures += 1
                    print(f"{label} BAD fixture {loc}: expected {want}, got {sorted(codes)}")
                seen.add(loc)
    for loc in sorted(set(expected) - seen):
        failures += 1
        print(f"{label}: expected file names a missing fixture line: {loc}")
    return failures, set(expected.values())


def selftest():
    tests = os.path.join(MM, "tests")
    f1, codes1 = _run_set(os.path.join(tests, "fixtures"), os.path.join(tests, "expected_bad.txt"), "v2-set")
    f2, codes2 = _run_set(os.path.join(tests, "p2b", "fixtures"), os.path.join(tests, "p2b", "expected_bad_v3.txt"), "v3-set")
    failures = f1 + f2
    untested = sorted(set(CODES) - codes1 - codes2)
    if untested:
        failures += 1
        print(f"codes with no bad fixture: {untested}")
    if "M03" not in codes2:
        failures += 1
        print("no v3 fixture for the ACTIVE_FORM sign rule (M03)")
    print("validate_v3 selftest PASS" if failures == 0 else f"validate_v3 selftest FAIL ({failures})")
    return failures


def main():
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(1 if selftest() else 0)
    args = sys.argv[1:]
    projection = bool(args) and args[0] == "--projection"
    if projection:
        args = args[1:]
    if not args:
        sys.exit(__doc__)
    total = sum(validate_file(p, projection) for p in args)
    print(f"{total} error(s)")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
