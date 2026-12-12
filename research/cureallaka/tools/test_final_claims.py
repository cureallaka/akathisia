"""Synthetic contract regressions; none of these fixtures assert biomedical facts."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

VALIDATION = Path(__file__).resolve().parents[1] / "discovery/mechmap/validation"
sys.path.insert(0, str(VALIDATION))
from final_claims import assess, digest, display_hashes, make_item, text_hash
from projection import interpretation
from engine_adapter import reviewed_graph
from graph4 import Inputs4
import prepare
from unittest.mock import patch


def fixture():
    quote = "In synthetic preparation R, test compound A inhibits test target B."
    record = {"stmt_id": "FIXTURE-1", "side": "B", "subject": {"id": "chembl:FIXTURE_A"},
              "object": {"id": "uniprot:FIXTURE_B"}, "relation": "INHIBITS", "sign": "-1",
              "context": {"species": "FIXTURE", "scope": "IN_SCOPE", "region": "UBERON:FIXTURE_R"},
              "system_state": {"state": "BASELINE"}, "timescale": {}, "polarity": "SUPPORTS",
              "labels": {"claim_type": "FINDING"}, "mechanism": {},
              "evidence": {"pmid": "FIXTURE_NOT_A_PUBLICATION", "quote_sha256": text_hash(quote), "verification": "V1"},
              "extraction": {"route": "R3"}}
    entities = {eid: {"id": eid, "label": label} for eid, label in (
        ("chembl:FIXTURE_A", "test compound A"), ("uniprot:FIXTURE_B", "test target B"),
        ("UBERON:FIXTURE_R", "synthetic preparation R"), ("CL:FIXTURE_C", "test parent cell class C"))}
    return record, entities, quote


def reviewed(item):
    """Synthetic reviews of synthetic input, never copied to production receipts."""
    seats = {"a": {"model": "FIXTURE-MODEL-A", "family": "FIXTURE-A", "provider": "FIXTURE-P"},
             "b": {"model": "FIXTURE-MODEL-B", "family": "FIXTURE-B", "provider": "FIXTURE-Q"}}
    registration = {"schema": "final-claim-review-registration/v1", "status": "REGISTERED",
                    "prompt_sha256": item["prompt_sha256"], "items": {item["stmt_id"]: item["item_sha256"]}, "seats": seats}
    key = digest(registration)
    row = {k: item[k] for k in ("stmt_id", "claim_sha256", "prompt_sha256", "item_sha256")}
    row["registration_sha256"] = key
    row["judgements"] = []
    for seat, spec in seats.items():
        response = {"id": "FIXTURE-REQUEST-" + seat, "model": spec["model"], "provider": spec["provider"],
                    "choices": [{"finish_reason": "stop", "message": {"content": json.dumps({
                        "verdict": "SUPPORTED", "quote": item["review"]["source_text"]})}}]}
        row["judgements"].append(dict(spec, seat=seat, verdict="SUPPORTED", quote=item["review"]["source_text"],
                                      request_id=response["id"], response=response, response_sha256=digest(response)))
    return [row], {key: registration}


def graph_inputs(record, entities):
    return Inputs4(vocab={"relations": ["INHIBITS", "PROJECTS_TO"], "context_generic_relations": [],
                          "verification_traversed_default": ["V1", "V2", "V3"]},
                   route_states={"R3": "GATED"}, r2_admitted=set(), r3_gate={record["stmt_id"]: "CLEARED"},
                   p5x_cleared={record["stmt_id"]}, records=[record], entities=entities,
                   a_seeds=[], bridge={}, carried={record["stmt_id"]: "CLEARED"})


class FinalClaimTests(unittest.TestCase):
    def setUp(self):
        self.record, self.entities, self.quote = fixture()
        self.item = self.item_for()
        self.receipts, self.registrations = reviewed(self.item)

    def item_for(self, record=None, entities=None, **kwargs):
        rec = self.record if record is None else record
        return make_item(rec, entities or self.entities, quote=kwargs.pop("quote", self.quote),
                         interpretation=kwargs.pop("interpretation", interpretation(rec)), **kwargs)

    def test_valid_independent_final_reviews_clear(self):
        self.assertEqual(assess(self.item, self.receipts, self.registrations), ("CLEARED", []))

    def test_report_hash_encoding_is_lossless_without_obscuring_identifiers(self):
        raw = "0123456789abcdef" * 4
        report = display_hashes({"item_sha256": raw, "user_hash": raw, "stmt_id": raw})
        self.assertEqual(report["item_sha256"].replace("-", ""), raw)
        self.assertEqual(report["user_hash"], raw)
        self.assertEqual(report["stmt_id"], raw)

    def test_old_id_only_clearance_never_carries(self):
        self.assertEqual(assess(self.item, [{"stmt_id": "FIXTURE-1", "final_state": "CLEARED"}], {})[0], "NEEDS_REVIEW")

    def test_each_semantic_change_invalidates_approval(self):
        mutations = [("subject", {"id": "CL:FIXTURE_C"}), ("object", {"id": "CL:FIXTURE_C"}),
                     ("sign", "+1"), ("relation", "PROJECTS_TO"), ("polarity", "OPPOSES"),
                     ("context", {"species": "OTHER"}), ("system_state", {"state": "WITHDRAWAL"}),
                     ("timescale", {"onset": "CHRONIC"}), ("mechanism", {"site": "S1"}),
                     ("quant", {"dose": 2}), ("extraction", {"route": "R2"})]
        for field, value in mutations:
            with self.subTest(field=field):
                rec = copy.deepcopy(self.record)
                rec[field] = value
                self.assertNotEqual(assess(self.item_for(rec), self.receipts, self.registrations)[0], "CLEARED")

    def test_canonical_label_change_invalidates_approval(self):
        entities = copy.deepcopy(self.entities)
        entities["uniprot:FIXTURE_B"]["label"] = "broader target class"
        self.assertEqual(assess(self.item_for(entities=entities), self.receipts, self.registrations)[0], "NEEDS_REVIEW")

    def test_missing_final_label_is_not_replaced_by_alias(self):
        self.entities["uniprot:FIXTURE_B"]["label"] = None
        self.record["object"]["mention"] = "a persuasive original alias"
        self.assertIn("MISSING_RESOLVED_LABEL", self.item_for()["blockers"])

    def test_family_member_meanings_are_bound_and_cycles_fail_closed(self):
        self.entities["fam:FIXTURE"] = {"label": "test target family", "members": ["uniprot:FIXTURE_B"]}
        self.record["object"]["id"] = "fam:FIXTURE"
        item = self.item_for()
        receipts, regs = reviewed(item)
        self.entities["uniprot:FIXTURE_B"]["label"] = "another meaning"
        self.assertEqual(assess(self.item_for(), receipts, regs)[0], "NEEDS_REVIEW")
        self.entities["fam:FIXTURE"]["members"] = ["fam:FIXTURE"]
        self.assertIn("MISSING_RESOLVED_LABEL", self.item_for()["blockers"])

    def test_missing_and_wrong_source_text_block(self):
        self.assertIn("MISSING_SOURCE_TEXT", self.item_for(quote="")["blockers"])
        self.assertIn("SOURCE_TEXT_HASH_MISMATCH", self.item_for(quote="different")["blockers"])

    def test_unavailable_source_preserves_its_original_evidence_binding(self):
        item = self.item_for(quote="")
        self.assertEqual(item["review"]["final_claim"]["evidence"]["quote_sha256"], self.record["evidence"]["quote_sha256"])

    def test_regimen_must_be_materialized_and_match(self):
        import json
        regimen = {"duration": "fixture duration", "dose": 1}
        self.record["system_state"]["regimen"] = {"text_sha256": text_hash(json.dumps(regimen, sort_keys=True, ensure_ascii=False))}
        self.assertIn("MISSING_OR_MISMATCHED_REGIMEN_TEXT", self.item_for()["blockers"])
        item = self.item_for(regimen=regimen)
        self.assertFalse(item["blockers"])
        self.assertEqual(item["review"]["final_claim"]["claim"]["system_state"]["regimen"], regimen)

    def test_engine_activity_reading_is_explicit_and_bound(self):
        self.record["object"]["id"] = "var:CL:FIXTURE_C|UBERON:FIXTURE_R|firing_rate"
        item = self.item_for()
        view = item["review"]["final_claim"]["interpretation"]
        self.assertEqual(view["effective_object"]["id"], "var:CL:FIXTURE_C|CL:FIXTURE_C|activity")
        self.assertEqual(view["place_set"]["region"], "UBERON:FIXTURE_R")
        receipts, regs = reviewed(item)
        altered = copy.deepcopy(view)
        altered["edges"][0]["sign"] = "+1"
        self.assertNotEqual(assess(self.item_for(interpretation=altered), receipts, regs)[0], "CLEARED")

    def test_transmitter_reading_changes_invalidate_approval(self):
        self.record.update(subject={"id": "CL:FIXTURE_C"}, relation="PROJECTS_TO")
        classes = {"CL:FIXTURE_C": "GABAERGIC"}
        item = self.item_for(interpretation=interpretation(self.record, classes))
        receipts, regs = reviewed(item)
        changed = self.item_for(interpretation=interpretation(self.record, {"CL:FIXTURE_C": "GLUTAMATERGIC"}))
        self.assertEqual(assess(changed, receipts, regs)[0], "NEEDS_REVIEW")

    def test_registration_is_content_bound(self):
        next(iter(self.registrations.values()))["items"]["FIXTURE-1"] = "0" * 64
        self.assertEqual(assess(self.item, self.receipts, self.registrations)[0], "INSUFFICIENT")

    def test_same_family_or_wrong_served_identity_fails(self):
        for field, value in (("family", "FIXTURE-A"), ("provider", "UNREGISTERED"), ("model", "UNREGISTERED")):
            with self.subTest(field=field):
                receipts = copy.deepcopy(self.receipts)
                receipts[0]["judgements"][1][field] = value
                self.assertEqual(assess(self.item, receipts, self.registrations)[0], "INSUFFICIENT")

    def test_bad_quote_abstention_and_no_response_provenance_fail(self):
        for change in ({"quote": "not in source"}, {"verdict": "CANNOT_DETERMINE"}, {"filtered": True},
                       {"unparseable": True}, {"response_sha256": None}, {"request_id": None}):
            with self.subTest(change=change):
                receipts = copy.deepcopy(self.receipts)
                receipts[0]["judgements"][0].update(change)
                self.assertEqual(assess(self.item, receipts, self.registrations)[0], "INSUFFICIENT")

    def test_conflicting_receipts_fail_closed(self):
        receipts = copy.deepcopy(self.receipts)
        other = copy.deepcopy(receipts[0])
        other["judgements"][0]["verdict"] = "NOT_SUPPORTED"
        self.assertEqual(assess(self.item, receipts + [other], self.registrations)[0], "INSUFFICIENT")

    def test_two_negative_reviews_reject(self):
        for judge in self.receipts[0]["judgements"]:
            judge["verdict"] = "NOT_SUPPORTED"
            judge["response"]["choices"][0]["message"]["content"] = json.dumps({"verdict": "NOT_SUPPORTED", "quote": judge["quote"]})
            judge["response_sha256"] = digest(judge["response"])
        self.assertEqual(assess(self.item, self.receipts, self.registrations)[0], "REJECTED")

    def test_response_body_hash_and_parsed_verdict_are_checked(self):
        for mutation in ("missing", "hash", "parsed", "identity", "truncated"):
            with self.subTest(mutation=mutation):
                receipts = copy.deepcopy(self.receipts)
                j = receipts[0]["judgements"][0]
                if mutation == "missing":
                    j.pop("response")
                elif mutation == "hash":
                    j["response"]["id"] = "tampered"
                else:
                    if mutation == "parsed":
                        j["response"]["choices"][0]["message"]["content"] = '{"verdict":"NOT_SUPPORTED","quote":""}'
                    elif mutation == "identity":
                        j["response"]["provider"] = "unregistered provider"
                    else:
                        j["response"]["choices"][0]["finish_reason"] = "length"
                    j["response_sha256"] = digest(j["response"])
                self.assertEqual(assess(self.item, receipts, self.registrations)[0], "INSUFFICIENT")

    def test_new_review_can_replace_stale_version_in_append_only_log(self):
        rec = copy.deepcopy(self.record)
        rec["timescale"] = {"onset": "FIXTURE-NEW"}
        item = self.item_for(rec)
        receipts, regs = reviewed(item)
        self.assertEqual(assess(item, self.receipts + receipts, self.registrations | regs)[0], "CLEARED")

    def test_draft_registration_cannot_open_gate(self):
        registration = copy.deepcopy(next(iter(self.registrations.values())))
        registration["status"] = "DRAFT"
        sha = digest(registration)
        self.receipts[0]["registration_sha256"] = sha
        self.assertEqual(assess(self.item, self.receipts, {sha: registration})[0], "INSUFFICIENT")

    def test_same_family_extractor_exclusion_is_enforced(self):
        registration = copy.deepcopy(next(iter(self.registrations.values())))
        registration["excluded_reviewer_families"] = ["FIXTURE-A"]
        sha = digest(registration)
        self.receipts[0]["registration_sha256"] = sha
        self.assertEqual(assess(self.item, self.receipts, {sha: registration})[0], "INSUFFICIENT")

    def test_real_graph_adapter_blocks_old_carried_approval(self):
        inp = graph_inputs(self.record, self.entities)
        graph = reviewed_graph(inp, [], {}, {"FIXTURE-1": {"quote": self.quote}})
        self.assertFalse(graph.usable)
        self.assertEqual(inp.r3_gate["FIXTURE-1"], "CLEARED")  # no mutation

    def test_unbound_global_family_cannot_create_new_traversal(self):
        self.entities["fam:UNREVIEWED"] = {"label": "unreviewed family", "members": ["uniprot:FIXTURE_B"]}
        graph = reviewed_graph(graph_inputs(self.record, self.entities), self.receipts, self.registrations,
                               {"FIXTURE-1": {"quote": self.quote}})
        self.assertIn("FIXTURE-1", graph.usable)
        self.assertFalse(graph.family_steps("uniprot:FIXTURE_B"))

    def test_statement_review_does_not_enable_implicit_amount_proxy(self):
        self.record["object"]["id"] = "var:uniprot:FIXTURE_B|UBERON:FIXTURE_R|level"
        receipts, regs = reviewed(self.item_for())
        graph = reviewed_graph(graph_inputs(self.record, self.entities), receipts, regs,
                               {"FIXTURE-1": {"quote": self.quote}})
        self.assertIn("FIXTURE-1", graph.usable)
        self.assertFalse(graph.bridge_steps(self.record["object"]["id"]))

    def test_real_graph_accepts_bound_review_then_revokes_changed_claim(self):
        inp = graph_inputs(self.record, self.entities)
        texts = {"FIXTURE-1": {"quote": self.quote}}
        graph = reviewed_graph(inp, self.receipts, self.registrations, texts)
        self.assertIn("FIXTURE-1", graph.usable)
        inp.records[0]["sign"] = "+1"
        self.assertFalse(reviewed_graph(inp, self.receipts, self.registrations, texts).usable)

    def test_valid_review_does_not_bypass_existing_scope_gate(self):
        self.record["context"]["scope"] = "OUT_OF_SCOPE"
        receipts, regs = reviewed(self.item_for())
        graph = reviewed_graph(graph_inputs(self.record, self.entities), receipts, regs, {"FIXTURE-1": {"quote": self.quote}})
        self.assertFalse(graph.usable)
        self.assertEqual(graph.excluded["SCOPE"], 1)

    def test_newer_cache_recovers_only_hash_matching_text_without_rewriting_claim(self):
        import json
        with tempfile.TemporaryDirectory() as td:
            mm = Path(td)
            store = mm / "store/candidate"
            store.mkdir(parents=True)
            (store / "statements-b.jsonl").write_text(json.dumps(self.record) + "\n", encoding="utf-8")
            (store / "entities.jsonl").write_text("".join(json.dumps(e) + "\n" for e in self.entities.values()), encoding="utf-8")
            cache = mm / "work/rsi4/build/r3e/work"
            cache.mkdir(parents=True)
            original = copy.deepcopy(self.record)
            original["subject"] = {"id": "WRONG-ORIGINAL-ALIAS"}
            original["evidence"]["quote"] = self.quote
            path = cache / "statements.jsonl"
            path.write_text(json.dumps(original) + "\n", encoding="utf-8")
            with patch.object(prepare, "MM", mm):
                records, entities, texts = prepare.inputs(store)
                self.assertEqual(records[0]["subject"], self.record["subject"])
                self.assertEqual(texts["FIXTURE-1"]["quote"], self.quote)
                original["evidence"]["quote"] = "a mismatched cache text"
                path.write_text(json.dumps(original) + "\n", encoding="utf-8")
                self.assertIsNone(prepare.inputs(store)[2]["FIXTURE-1"]["quote"])


if __name__ == "__main__":
    unittest.main()
