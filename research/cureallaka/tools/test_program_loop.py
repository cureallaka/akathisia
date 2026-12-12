"""End-to-end output propagation and no-op regressions, using synthetic inputs."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import program_loop as loop
from test_final_claims import fixture, reviewed
from final_claims import make_item
from projection import interpretation


class ProgramLoopTests(unittest.TestCase):
    def setUp(self):
        self.record, self.entities, self.quote = fixture()
        self.item = make_item(self.record, self.entities, quote=self.quote, interpretation=interpretation(self.record))
        self.receipts, self.regs = reviewed(self.item)
        self.config = {"external_cohort_candidates": [{"source_id": "FIXTURE-COHORT", "access": "REQUEST_REQUIRED",
                                                      "field_fitness": "NOT_VERIFIED", "verified_fields": []}]}
        self.oracle = [{"power_lane": "UNDERPOWERED", "n_named": 3}]
        self.graph = {"counts": {"nodes": 1, "edges": 1}}
        self.compounds = [{"molecule_chembl_id": "FIXTURE_A", "compound_label": "test compound A",
                           "max_phase": 4, "first_approval": 2000, "mec_id": "FIXTURE-MEC", "action_type": "INHIBITOR",
                           "target_chembl_id": "FIXTURE-TARGET"}]

    def build(self, receipts=None, items=None):
        return loop.build_products(self.config, [self.item] if items is None else items,
                                   [] if receipts is None else receipts, self.regs,
                                   self.oracle, self.graph, self.compounds, [])

    def test_unbound_clearance_cannot_reach_theory_or_translation(self):
        docs = self.build([{"stmt_id": "FIXTURE-1", "final_state": "CLEARED"}])
        self.assertEqual(docs["theory.json"]["accepted_final_claims"], [])
        self.assertEqual(docs["translation.json"]["counts"]["with_reviewed_mechanistic_claims"], 0)

    def test_valid_review_updates_all_three_outputs_without_evidence_promotion(self):
        before = self.build()
        after = self.build(self.receipts)
        for path in ("theory.json", "sources.json", "translation.json"):
            self.assertNotEqual(before[path], after[path], path)
        self.assertEqual(len(after["theory.json"]["accepted_final_claims"]), 1)
        self.assertEqual(after["sources.json"]["sources"][2]["accepted_final_claims"], 1)
        molecule = after["translation.json"]["rows"][0]
        self.assertEqual(molecule["reviewed_mechanistic_claim_ids"], ["FIXTURE-1"])
        self.assertEqual(molecule["current_access"], "UNKNOWN")
        self.assertEqual(set(molecule["phenotype_suitability"].values()), {"INSUFFICIENT"})
        self.assertEqual(before["sources.json"]["sources"][0], after["sources.json"]["sources"][0])
        self.assertFalse(after["theory.json"]["validated_replacement_model"])

    def test_changed_final_claim_withdraws_downstream_coverage(self):
        rec = copy.deepcopy(self.record)
        rec["sign"] = "+1"
        changed = make_item(rec, self.entities, quote=self.quote, interpretation=interpretation(rec))
        docs = self.build(self.receipts, [changed])
        self.assertEqual(docs["theory.json"]["accepted_final_claims"], [])
        self.assertEqual(docs["sources.json"]["sources"][2]["accepted_final_claims"], 0)
        self.assertEqual(docs["translation.json"]["counts"]["with_reviewed_mechanistic_claims"], 0)

    def test_no_source_text_or_patient_identifiers_in_outputs(self):
        text = json.dumps(self.build(self.receipts))
        self.assertNotIn(self.quote, text)
        self.assertNotIn('"user_hash"', text)

    def test_export_contains_only_summary_and_reproducible_artifact_hashes(self):
        docs = self.build(self.receipts)
        summary = loop.status_export(docs)
        self.assertEqual(summary["coverage"]["accepted_final_claims"], 1)
        self.assertNotIn(self.quote, json.dumps(summary))
        self.assertNotIn("rows", summary)
        self.assertEqual(set(summary["artifacts_sha256"]), set(docs))

    def test_every_next_action_targets_a_project_output_and_has_completion_rule(self):
        for job in self.build()["status.json"]["next_actions"]:
            self.assertIn(job["goal"], {"theory_discrimination", "layered_data", "translation_access"})
            self.assertIn(job["target_artifact"], {"theory.json", "sources.json", "translation.json"})
            self.assertTrue(job["completion_rule"])
            self.assertFalse(job["may_auto_execute"])

    def test_check_is_read_only_and_unchanged_run_preserves_files(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "build"
            docs = self.build(self.receipts)
            self.assertTrue(loop.write_outputs(out, docs, check=True))
            self.assertFalse(out.exists())
            self.assertTrue(loop.write_outputs(out, docs))
            mtimes = {p.name: p.stat().st_mtime_ns for p in out.iterdir()}
            self.assertFalse(loop.write_outputs(out, docs))
            self.assertEqual(mtimes, {p.name: p.stat().st_mtime_ns for p in out.iterdir()})
            self.assertFalse(loop.write_outputs(out, docs, check=True))

    def test_output_path_escape_refused(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                loop.write_outputs(Path(td), {"../escape.json": {}})

    def test_core_export_hash_mismatch_is_not_consumed(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "EXPORT.json").write_text(json.dumps({"artifacts": [{"id": "test", "path": "data.json",
                  "schema": "fixture/v1", "sha256": "0" * 64}]}), encoding="utf-8")
            (root / "data.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale core export"):
                loop.core_input(root, "test")

    def test_tracked_dependency_check_detects_changed_contract_without_private_caches(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            config = {"candidate_store": "discovery/mechmap/store/candidate",
                      "review_registrations": "program/reviews/registrations.json"}
            files = {"program/outputs-v1.json": config, "program/reviews/registrations.json": {}, "PROGRAM.json": {},
                     "discovery/mechmap/registry/vocab-v3.json": {}, "discovery/mechmap/registry/routes-v4.json": {},
                     "discovery/fingerprint/repurposing/ledger-v1.json": {"rows": []}}
            for path, obj in files.items():
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(obj), encoding="utf-8")
            (root / config["candidate_store"]).mkdir(parents=True)
            with patch.object(loop, "core_input", return_value={}), patch.object(loop, "pinned_experiments", return_value=[]), \
                    patch.object(loop, "builder_sources", return_value="fixture"), patch.object(loop, "inputs", side_effect=AssertionError("private cache read")):
                before = loop.current_tracked_inputs(root)
                config["output_contract_version"] = "changed"
                (root / "program/outputs-v1.json").write_text(json.dumps(config), encoding="utf-8")
                after = loop.current_tracked_inputs(root)
            self.assertNotEqual(before["contract_sha256"], after["contract_sha256"])
            self.assertEqual(before["oracle_sha256"], after["oracle_sha256"])


if __name__ == "__main__":
    unittest.main()
