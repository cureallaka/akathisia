#!/usr/bin/env python3
"""Tests for docs/TIER-CROSSWALK.json and tools/crosswalk.py.

    py -B tools/test_crosswalk.py
"""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "evaluation" / "gates"))

from gate0_schema import (  # noqa: E402
    EPISTEMIC, MODEL_SYSTEMS, SOURCE_CLASS_CEILING, TIERS)
from tools import crosswalk  # noqa: E402

AKAPATH_PIN = "a2bf0a41220ae36e4d2fb513bada9001f45e7540"


def entries():
    return json.loads(crosswalk.OUT.read_text(encoding="utf-8"))["entries"]


class CrosswalkTests(unittest.TestCase):
    def test_every_akapath_evidence_tier_present(self):
        try:
            raw = subprocess.run(["git", "-C", str(REPO_ROOT.parent / "akapath"), "show",
                                  f"{AKAPATH_PIN}:schema/enums.json"],
                                 capture_output=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("akapath repository not available at its pin")
        enums = json.loads(raw.decode("utf-8"))
        have = {(e["vocabulary"], e["label"]) for e in entries()}
        for label in enums["evidence_tiers"]:
            self.assertIn(("akapath-evidence-tier", label), have)
        for label in enums["design_classes"]:
            self.assertIn(("design-class", label), have)

    def test_every_resolver_design_class_present(self):
        src = (REPO_ROOT / "swarm" / "lib" / "resolve.mjs").read_text(encoding="utf-8")
        body = src.split("export function classifyPubTypes", 1)[1].split("export function", 1)[0]
        classes = set(re.findall(r'return "([A-Z_]+)"', body)) | {"REVIEW"}
        self.assertTrue({"RCT", "OTHER", "ANIMAL_OR_INVITRO"} <= classes)
        have = {e["label"] for e in entries() if e["vocabulary"] == "design-class"}
        self.assertEqual(classes - have, set())

    def test_ceiling_never_stronger_than_source_class_allows(self):
        for e in entries():
            sc, tier = e["source_class"], e["cureallaka_tier_ceiling"]
            if sc is None or tier is None:
                continue
            cap = SOURCE_CLASS_CEILING[sc]
            self.assertIsNotNone(cap, e)
            self.assertGreaterEqual(TIERS.index(tier), TIERS.index(cap), e)

    def test_vocabularies_and_bases(self):
        for e in entries():
            self.assertIn(e["cureallaka_tier_ceiling"], TIERS + [None])
            self.assertIn(e["source_class"], list(SOURCE_CLASS_CEILING) + [None])
            self.assertIn(e["model_system"], MODEL_SYSTEMS | {None})
            self.assertIn(e["akathisia_claim_epistemic"], EPISTEMIC | {None})
            self.assertTrue(e["basis"].strip(), e)

    def test_lookup_and_not_a_tier(self):
        self.assertEqual(crosswalk.lookup("akapath-evidence-tier",
                                          "case_report_human")["cureallaka_tier_ceiling"], "T4")
        nat = crosswalk.lookup("akagen-consensus", "not_a_tier")
        self.assertIsNone(nat["cureallaka_tier_ceiling"])
        self.assertIsNone(crosswalk.lookup("akapath-evidence-tier", "nonexistent"))

    def test_inferred_t1_ceilings_state_their_condition(self):
        # Ruling 7.5: a T1 ceiling on an INFERRED claim is reachable only with
        # reasoning_grounding (EPISTEMICS §3); the crosswalk must say so, not imply it.
        flagged = 0
        for e in entries():
            if e["cureallaka_tier_ceiling"] == "T1" and e["akathisia_claim_epistemic"] == "INFERRED":
                self.assertIn("reasoning_grounding", e["ceiling_condition"] or "", e)
                flagged += 1
            else:
                self.assertIsNone(e["ceiling_condition"], e)
        self.assertEqual(flagged, 6)

    def test_json_is_current(self):
        self.assertEqual(crosswalk.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
