"""Statement validator for the Mechanism Map store (SPEC.md §4 and §17; registry/vocab-v2.json).

Gate-0 style: every rule has an error code, a good fixture and a bad fixture
(tests/fixtures/good/*.jsonl must pass; each line of tests/fixtures/bad/*.jsonl must fail with the
code named in tests/expected_bad.txt). Fixture files named projection*.jsonl are checked in
projection mode.

    py -B discovery/mechmap/tools/validate.py <statements.jsonl> [...]
    py -B discovery/mechmap/tools/validate.py --projection <statements-b.jsonl> [...]
    py -B discovery/mechmap/tools/validate.py --selftest

v2 (HANDOFF-2026-10-05 T1): vocab-v2 (fam: prefix, context.system NOT_STATED, context.scope enum);
M18 context.scope required; M19 family id form; --projection for tracked records that carry
evidence.quote_sha256 instead of evidence.quote (M20, M21). Projection mode runs every full-mode
rule except the three that need the quote text (M10, M13, M15); the full records are checked in
full mode before projection (tools/store.py).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmlib import MM, Firewall, load_registry, stmt_id  # noqa: E402

VOCAB = load_registry("vocab-v2.json")
FIREWALL = Firewall()
TIER_RANK = {t: i for i, t in enumerate(VOCAB["tiers"])}  # T1=0 strongest
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
QUANT_RELATIONS = {r for r, v in VOCAB["relations"].items() if v.get("quant")}

# Error codes (one rule each; keep in step with tests/expected_bad.txt)
CODES = {
    "M01": "missing required field",
    "M02": "relation not in the vocabulary",
    "M03": "sign inconsistent with the relation",
    "M04": "relation-specific required field missing",
    "M05": "quant {measure,value,unit} missing on a binding/agonism/antagonism relation",
    "M06": "enum value not in the vocabulary",
    "M07": "regimen missing for a drug state",
    "M08": "evidence has no resolvable identifier",
    "M09": "evidence.published is not YYYY-MM-DD",
    "M10": "quote missing on a non-database statement",
    "M11": "tier above its source-class ceiling",
    "M12": "statement epistemic must be OBSERVED (or SPECULATIVE for a PROPOSAL)",
    "M13": "B-side statement whose quote matches the firewall terms",
    "M14": "entity id with an unknown prefix",
    "M15": "stmt_id does not match the content hash",
    "M16": "relation not allowed in this state",
    "M17": "CONTRIBUTES_TO must point at a construct",
    "M18": "context.scope missing",
    "M19": "family id not of the form fam:<FPLX|SIGNOR|CHEMBL>:<id>",
    "M20": "projection: evidence.quote_sha256 missing or not 64 hex on a quote-bearing statement",
    "M21": "projection: tracked record carries evidence.quote",
}
FAMILY_ID = re.compile(r"^fam:(" + "|".join(n["ns"] for n in VOCAB["family_ids"]["namespaces_in_precedence"]) + r"):\S+$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
REQUIRED = ["stmt_id", "subject", "relation", "object", "sign", "context", "system_state", "timescale",
            "polarity", "evidence", "extraction", "labels", "side"]


def get(d, dotted):
    for part in dotted.split("."):
        if not isinstance(d, dict) or part not in d:
            return None
        d = d[part]
    return d


def check(s, projection=False):
    errs = []
    for f in REQUIRED:
        if f not in s:
            errs.append(("M01", f))
    if errs:
        return errs
    rel = s["relation"]
    spec = VOCAB["relations"].get(rel)
    if spec is None:
        return [("M02", rel)]
    rsign, ssign = spec["sign"], str(s["sign"])
    ok = {"0": {"0", "UNKNOWN"}, "STATE_DEPENDENT": {"STATE_DEPENDENT", "UNKNOWN"}}.get(rsign, {rsign, "UNKNOWN"})
    if ssign not in ok:
        errs.append(("M03", f"{rel} sign {ssign}"))
    for req in spec.get("requires", []):
        if get(s, req) in (None, ""):
            errs.append(("M04", req))
    if rel in QUANT_RELATIONS:
        q = s.get("quant") or {}
        if not all(q.get(k) not in (None, "") for k in ("measure", "value", "unit")):
            errs.append(("M05", rel))
    if "states" in spec and get(s, "system_state.state") not in spec["states"]:
        errs.append(("M16", f"{rel} in {get(s, 'system_state.state')}"))
    if "object_kinds" in spec and not str(get(s, "object.id") or "").startswith("construct:"):
        errs.append(("M17", get(s, "object.id")))
    enums = [("context.species", "species"), ("context.system", "systems"), ("system_state.state", "states"),
             ("timescale.onset", "onset"), ("timescale.reversal", "reversal"), ("polarity", "polarity"),
             ("evidence.locus", "locus"), ("evidence.verification", "verification"), ("extraction.route", "routes"),
             ("labels.tier", "tiers"), ("labels.epistemic", "epistemic"), ("labels.provenance", "provenance"),
             ("labels.claim_type", "claim_type"), ("labels.model_system", "model_system"), ("side", "sides"),
             ("context.scope", "scope")]
    for path, key in enums:
        v = get(s, path)
        if v is not None and v not in VOCAB[key]:
            errs.append(("M06", f"{path}={v}"))
    if get(s, "system_state.state") in VOCAB["states_needing_regimen"] and not get(s, "system_state.regimen"):
        errs.append(("M07", get(s, "system_state.state")))
    ev = s.get("evidence") or {}
    if not any(ev.get(k) for k in ("pmid", "doi", "db_record")):
        errs.append(("M08", "evidence"))
    if not DATE.match(str(ev.get("published") or "")):
        errs.append(("M09", ev.get("published")))
    if get(s, "context.scope") is None:
        errs.append(("M18", "context.scope"))
    if projection:
        if "quote" in ev:
            errs.append(("M21", "evidence.quote"))
        qh = ev.get("quote_sha256")
        if (ev.get("locus") != "DATABASE" or qh is not None) and not SHA256.match(str(qh or "")):
            errs.append(("M20", str(qh)[:20]))
    elif ev.get("locus") != "DATABASE" and not (ev.get("quote") or "").strip():
        errs.append(("M10", "quote"))
    lab = s.get("labels") or {}
    ceiling = VOCAB["source_class_ceiling"].get(lab.get("source_class"))
    if ceiling and lab.get("tier") in TIER_RANK and TIER_RANK[lab["tier"]] < TIER_RANK[ceiling]:
        errs.append(("M11", f"{lab.get('tier')} > {lab.get('source_class')} ceiling {ceiling}"))
    epi, ct = lab.get("epistemic"), lab.get("claim_type")
    if not (epi == "OBSERVED" or (epi == "SPECULATIVE" and ct == "PROPOSAL")):
        errs.append(("M12", f"{epi}/{ct}"))
    if not projection and s.get("side") == "B" and FIREWALL.hits(ev.get("quote") or ""):
        errs.append(("M13", ",".join(FIREWALL.hits(ev.get("quote") or ""))))
    for who in ("subject", "object"):
        eid = str(get(s, f"{who}.id") or "")
        if not eid.startswith(tuple(VOCAB["entity_prefixes"])):
            errs.append(("M14", eid))
        elif eid.startswith("fam:") and not FAMILY_ID.match(eid):
            errs.append(("M19", eid))
    if not projection and s["stmt_id"] != stmt_id(s):
        errs.append(("M15", s["stmt_id"]))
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


def selftest():
    tests = os.path.join(MM, "tests")
    failures = 0
    good_dir = os.path.join(tests, "fixtures", "good")
    for name in sorted(os.listdir(good_dir)):
        with open(os.path.join(good_dir, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                errs = check(json.loads(line), name.startswith("projection"))
                if errs:
                    failures += 1
                    print(f"GOOD fixture failed: {name}:{n} {errs}")
    expected = {}
    with open(os.path.join(tests, "expected_bad.txt"), encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line:
                loc, code = line.split()
                expected[loc] = code
    seen = set()
    bad_dir = os.path.join(tests, "fixtures", "bad")
    for name in sorted(os.listdir(bad_dir)):
        with open(os.path.join(bad_dir, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                loc = f"{name}:{n}"
                codes = {c for c, _ in check(json.loads(line), name.startswith("projection"))}
                want = expected.get(loc)
                if want is None:
                    failures += 1
                    print(f"BAD fixture without an expected code: {loc} -> {sorted(codes)}")
                elif want not in codes:
                    failures += 1
                    print(f"BAD fixture {loc}: expected {want}, got {sorted(codes)}")
                seen.add(loc)
    for loc in sorted(set(expected) - seen):
        failures += 1
        print(f"expected_bad.txt names a missing fixture line: {loc}")
    untested = sorted(set(CODES) - set(expected.values()))
    if untested:
        failures += 1
        print(f"codes with no bad fixture: {untested}")
    print("selftest PASS" if failures == 0 else f"selftest FAIL ({failures})")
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
