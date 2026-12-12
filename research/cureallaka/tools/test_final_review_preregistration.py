"""Synthetic tests for repair bindings, blind controls, selection and costing."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preregister_final_review as prereg
import program_loop as loop
from test_final_claims import fixture, reviewed
from final_claims import assess, digest, display_hashes, read_display_hashes, text_hash
from prepare import apply_materializations


class PreregistrationTests(unittest.TestCase):
    def repaired_fixture(self, root):
        record, entities, quote = fixture()
        old = copy.deepcopy(record)
        source = quote + " The fictional protocol reports no additional result."
        eid = "uniprot:FIXTURE_B"
        entities[eid]["label"] = None
        manifest = {"schema": "final-claim-materializations/v1", "base_store": "discovery/mechmap/store/candidate",
                    "base_records_sha256": digest([record]),
                    "label_repairs": [{"id": eid, "expected_entity_sha256": digest(entities[eid]),
                                       "label": "test target B", "definition_source": {"url": "https://fixture.invalid/ontology", "response_sha256": "a" * 64}}],
                    "source_repairs": [{"stmt_id": record["stmt_id"], "expected_record_sha256": digest(record),
                                        "pmid": record["evidence"]["pmid"], "quote_sha256": text_hash(source),
                                        "source_response_sha256": "b" * 64, "reason": "FIXTURE_SOURCE_REBIND"}],
                    "text_cache": "discovery/mechmap/work/fixture/texts.jsonl"}
        mpath = root / "program/reviews/materializations-v1.json"
        mpath.parent.mkdir(parents=True)
        mpath.write_text(json.dumps(display_hashes(manifest)), encoding="utf-8")
        tpath = root / manifest["text_cache"]
        tpath.parent.mkdir(parents=True)
        tpath.write_text(json.dumps({"stmt_id": record["stmt_id"], "quote": source}) + "\n", encoding="utf-8")
        texts = {record["stmt_id"]: {"quote": None}}
        return record, entities, texts, manifest, old

    def test_exact_repair_changes_no_endpoint_and_preserves_previous_source_hash(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r, e, t, m, old = self.repaired_fixture(root)
            records, entities, texts = apply_materializations([r], e, t, root / m["base_store"], root=root)
            self.assertEqual(records[0]["subject"], old["subject"])
            self.assertEqual(records[0]["object"], old["object"])
            self.assertEqual(records[0]["evidence"]["previous_quote_sha256"], old["evidence"]["quote_sha256"])
            self.assertEqual(text_hash(texts[r["stmt_id"]]["quote"]), records[0]["evidence"]["quote_sha256"])
            self.assertEqual(entities["uniprot:FIXTURE_B"]["label"], "test target B")

    def test_ci_metadata_rebuild_matches_private_rebuild_without_text_cache(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r, e, t, m, _ = self.repaired_fixture(root)
            full = apply_materializations([copy.deepcopy(r)], copy.deepcopy(e), copy.deepcopy(t), root / m["base_store"], root=root)
            (root / m["text_cache"]).unlink()
            offline = apply_materializations([r], e, {}, root / m["base_store"], root=root, private_text=False)
            self.assertEqual(full[:2], offline[:2])

    def test_changed_base_record_or_source_text_cannot_be_repaired_silently(self):
        for mutation in ("record", "source"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                r, e, t, m, _ = self.repaired_fixture(root)
                if mutation == "record":
                    r["sign"] = "+1"
                else:
                    (root / m["text_cache"]).write_text(json.dumps({"stmt_id": r["stmt_id"], "quote": "tampered"}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    apply_materializations([r], e, t, root / m["base_store"], root=root)

    def test_display_hashes_round_trip_only_declared_hashes(self):
        obj = {"item_sha256": "a" * 64, "identity": "b" * 64}
        self.assertEqual(read_display_hashes(display_hashes(obj)), obj)

    def test_control_set_is_balanced_deterministic_and_key_is_hidden(self):
        items, answers = prereg.controls()
        self.assertEqual((items, answers), prereg.controls())
        self.assertEqual(len(items), 48)
        self.assertEqual(sum(a["expected"] == "SUPPORTED" for a in answers), 24)
        self.assertEqual({a["type"] for a in answers}, set(prereg.TYPES))
        self.assertTrue(all(not i["blockers"] for i in items))
        for item in items:
            self.assertNotIn('"expected":', json.dumps(prereg.messages(item)))
            self.assertNotIn('"type":', json.dumps(item["review"]["final_claim"]["claim"]))

    def test_supported_synthetic_control_cannot_enter_scientific_outputs(self):
        item = prereg.controls()[0][0]
        receipts, registrations = reviewed(item)
        self.assertEqual(assess(item, receipts, registrations), ("INSUFFICIENT", ["SYNTHETIC_CONTROL_EXCLUDED_FROM_SCIENTIFIC_OUTPUTS"]))

    def test_pilot_includes_repaired_claims_once_and_excludes_blocked(self):
        items, _ = prereg.controls()
        selected = prereg.pilot(items, {items[0]["stmt_id"]}, size=8)
        self.assertEqual(len(selected), 8)
        self.assertEqual(len({i["stmt_id"] for i in selected}), 8)
        self.assertIn(items[0], selected)
        items[0]["blockers"] = ["MISSING_SOURCE_TEXT"]
        self.assertNotIn(items[0], prereg.pilot(items, {items[0]["stmt_id"]}, size=8))

    def test_cost_reserves_all_billed_output_and_retry_without_cache_discount(self):
        items, _ = prereg.controls()
        seats = {"a": {"price_input_per_token": 0.000004, "price_output_per_token": 0.00002, "max_tokens": 4096},
                 "b": {"price_input_per_token": 0.000002, "price_output_per_token": 0.00001, "max_tokens": 4096}}
        cost = prereg.cost(items, seats)
        self.assertEqual(cost["first_attempt_calls"], 96)
        self.assertGreater(cost["input_reserve_tokens_per_seat"], cost["planning_input_tokens_per_seat"])
        self.assertAlmostEqual(cost["one_identical_retry_every_call_reservation_usd"], 2 * cost["first_attempt_reservation_usd"], places=3)
        self.assertGreaterEqual(cost["recommended_cap_usd"], 1.10 * cost["one_identical_retry_every_call_reservation_usd"])
        self.assertLess(cost["planning_usd_by_total_output_tokens_per_seat"]["512"], cost["planning_usd_by_total_output_tokens_per_seat"]["3072"])

    def test_commitment_requires_exact_committed_blob_and_current_working_copy(self):
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            plan = root / "program/reviews/registrations/fixture.json"
            plan.parent.mkdir(parents=True)
            blob = b'{"schema":"fixture"}\n'
            plan.write_bytes(blob)
            index = {"preregistrations": [{"path": plan.relative_to(root).as_posix(), "git_commit": "a" * 40,
                                          "file_sha256": hashlib.sha256(blob).hexdigest()}]}
            (root / "program/reviews/preregistrations.json").write_text(json.dumps(index), encoding="utf-8")
            with patch.object(loop.subprocess, "check_output", return_value=blob):
                self.assertTrue(loop.committed_plan(root, plan))
                plan.write_text("{}", encoding="utf-8")
                with self.assertRaises(ValueError):
                    loop.committed_plan(root, plan)


if __name__ == "__main__":
    unittest.main()
