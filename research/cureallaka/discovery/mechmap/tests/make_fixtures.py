"""Build the validator's fixtures deterministically (so every stmt_id is the true content hash).

    py -B discovery/mechmap/tests/make_fixtures.py

GOOD line 1 is a real, verified statement (SPEC.md Appendix A; PMID 12223546, quote checked against
the PubMed abstract 2026-10-04). Every other fixture is SYNTHETIC: ids and quotes say FIXTURE, and
no number in them is data. v2 (HANDOFF-2026-10-05 T1): context.scope on every fixture (NOT_ASSESSED on
the real one: no scope test was run on it), the v2 rules M18-M21 and the projection fixtures.
"""
import copy
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from mmlib import stmt_id  # noqa: E402

REAL = {
    "subject": {"id": "uniprot:O95622"},
    "relation": "NECESSARY_FOR",
    "object": {"id": "GO:0007195"},
    "sign": "0",
    "mechanism": {"via": None, "site": None},
    "context": {"species": "MOUSE", "system": "IN_VIVO", "preparation": "Adcy5 knockout", "region": "UBERON:0002435",
                "cell_population": None, "compartment": None, "scope": "NOT_ASSESSED"},
    "system_state": {"state": "GENERIC", "regimen": None},
    "timescale": {"onset": "UNKNOWN", "reversal": "NOT_APPLICABLE"},
    "quant": None,
    "polarity": "SUPPORTS",
    "evidence": {"pmid": "12223546", "published": "2002-09-15",
                 "quote": "the signal cascade from D2 to AC was completely abolished in AC5(-/-)",
                 "locus": "ABSTRACT", "verification": "V1"},
    "extraction": {"route": "R3", "tool": "spec-example", "tool_version": "1", "run_id": "fixture"},
    "panel": {"state": "NOT_RUN", "registration": None},
    "labels": {"tier": "T1", "source_class": "PRIMARY_PEER_REVIEWED", "epistemic": "OBSERVED",
               "provenance": "DIRECT", "claim_type": "FINDING", "model_system": "ANIMAL"},
    "side": "B",
}


def synth(**over):
    s = copy.deepcopy(REAL)
    s["subject"] = {"id": "uniprot:FIXTURE_A"}
    s["object"] = {"id": "uniprot:FIXTURE_B"}
    s["relation"], s["sign"] = "ACTIVATES", "+1"
    s["context"] = {"species": "RAT", "system": "SLICE", "preparation": "FIXTURE", "region": None,
                    "cell_population": None, "compartment": None, "scope": "IN_SCOPE"}
    s["evidence"] = {"pmid": "00000000", "published": "2000-01-01", "quote": "FIXTURE: synthetic sentence for validator tests.",
                     "locus": "ABSTRACT", "verification": "V1"}
    s["extraction"] = {"route": "R2", "tool": "fixture", "tool_version": "1", "run_id": "fixture"}
    for path, value in over.items():
        d = s
        keys = path.split("__")
        for k in keys[:-1]:
            d = d[k]
        if value is DELETE:
            d.pop(keys[-1], None)
        else:
            d[keys[-1]] = value
    return s


DELETE = object()


def finish(s, keep_id=None):
    s = copy.deepcopy(s)
    s["stmt_id"] = keep_id or stmt_id(s)
    return json.dumps(dict(sorted(s.items())), ensure_ascii=False, sort_keys=True)


GOOD = [
    REAL,
    synth(relation="BINDS", sign="0", quant={"measure": "Ki", "value": 1.0, "unit": "nM"}),
    synth(relation="ADAPTS_UP", sign="+1", system_state={"state": "ADAPTED", "regimen": {"drug": "chembl:FIXTURE_D", "dose_class": "standard", "duration": "weeks", "route": "oral"}},
          timescale={"onset": "WEEKS", "reversal": "UNKNOWN"}),
    synth(side="C", evidence__quote="FIXTURE: patients developed akathisia in this synthetic sentence."),
    synth(relation="CONTRIBUTES_TO", sign="+1", object={"id": "construct:fixture-construct"}),
    synth(relation="PHOSPHORYLATES", sign="+1", mechanism={"via": None, "site": "T34"}),
    synth(subject={"id": "fam:FPLX:FIXTURE_FAMILY"}, context__system="NOT_STATED", context__scope="OUT_OF_SCOPE"),
    synth(subject={"id": "fam:SIGNOR:SIGNOR-PF0"}, object={"id": "fam:CHEMBL:CHEMBL0"}, context__scope="NOT_ASSESSED"),
]

BAD = [
    ("M01", synth(labels=DELETE)),
    ("M02", synth(relation="ACTIVATES_STRONGLY")),
    ("M03", synth(relation="ANTAGONIZES", sign="+1", quant={"measure": "Ki", "value": 1.0, "unit": "nM"})),
    ("M04", synth(relation="PHOSPHORYLATES", sign="+1")),
    ("M05", synth(relation="BINDS", sign="0")),
    ("M06", synth(context__species="DOG")),
    ("M07", synth(system_state={"state": "ACUTE", "regimen": None})),
    ("M08", synth(evidence={"published": "2000-01-01", "quote": "FIXTURE: no identifier.", "locus": "ABSTRACT", "verification": "V1"})),
    ("M09", synth(evidence__published="2000")),
    ("M10", synth(evidence__quote="")),
    ("M11", synth(labels__source_class="SECONDARY_REVIEW")),
    ("M12", synth(labels__epistemic="INFERRED")),
    ("M13", synth(evidence__quote="FIXTURE: patients developed akathisia in this synthetic sentence.")),
    ("M14", synth(subject={"id": "receptor/fixture"})),
    ("M15", None),
    ("M16", synth(relation="ADAPTS_UP", sign="+1", system_state={"state": "NAIVE", "regimen": {"drug": "chembl:FIXTURE_D"}},
                  timescale={"onset": "WEEKS", "reversal": "UNKNOWN"})),
    ("M17", synth(relation="CONTRIBUTES_TO", sign="+1")),
    ("M06", synth(context__system="NOT_REPORTED")),
    ("M06", synth(context__scope="PARTIAL")),
    ("M18", synth(context__scope=DELETE)),
    ("M19", synth(subject={"id": "fam:FIXTURE_NO_NAMESPACE"})),
    ("M19", synth(object={"id": "fam:HGNC:FIXTURE"})),
]


def project(line):
    """The tracked projection of a finished fixture line (vocab-v2 tracked_projection)."""
    s = json.loads(line)
    q = s["evidence"].pop("quote", None)
    if q is not None:
        s["evidence"]["quote_sha256"] = hashlib.sha256(q.encode("utf-8")).hexdigest()
    return json.dumps(s, ensure_ascii=False, sort_keys=True)


def projection_bad():
    """(code, line) pairs for projection mode."""
    good = finish(synth())
    out = []
    s = json.loads(project(good))
    s["evidence"].pop("quote_sha256")
    out.append(("M20", json.dumps(s, ensure_ascii=False, sort_keys=True)))
    s = json.loads(project(good))
    s["evidence"]["quote_sha256"] = "FIXTURE"
    out.append(("M20", json.dumps(s, ensure_ascii=False, sort_keys=True)))
    out.append(("M21", good))
    return out


def main():
    good_dir = os.path.join(HERE, "fixtures", "good")
    bad_dir = os.path.join(HERE, "fixtures", "bad")
    os.makedirs(good_dir, exist_ok=True)
    os.makedirs(bad_dir, exist_ok=True)
    with open(os.path.join(good_dir, "statements.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(finish(s) for s in GOOD) + "\n")
    with open(os.path.join(good_dir, "projection.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(project(finish(s)) for s in GOOD) + "\n")
    lines, expected = [], []
    for n, (code, s) in enumerate(BAD, 1):
        if code == "M15":
            lines.append(finish(synth(), keep_id="S-0000000000000000"))
        else:
            lines.append(finish(s))
        expected.append(f"statements.jsonl:{n} {code}")
    with open(os.path.join(bad_dir, "statements.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    plines = []
    for n, (code, line) in enumerate(projection_bad(), 1):
        plines.append(line)
        expected.append(f"projection.jsonl:{n} {code}")
    with open(os.path.join(bad_dir, "projection.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(plines) + "\n")
    with open(os.path.join(HERE, "expected_bad.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# <fixture file>:<line> <error code> — generated by make_fixtures.py\n" + "\n".join(expected) + "\n")
    print(f"fixtures: {len(GOOD)} good (+{len(GOOD)} projection), {len(BAD)} bad (+{len(plines)} projection)")


if __name__ == "__main__":
    main()
