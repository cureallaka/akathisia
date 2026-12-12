"""Successor engine adapter: no legacy stmt_id verdict can open an unbound claim.

Use reviewed_graph(inputs, receipts, registrations, evidence_texts) for new runs.
It returns the existing Graph8 over an independent, final-reviewed input copy.
Historical Graph1-8 and registered outputs remain untouched for replay.
"""
import copy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
from final_claims import approved_records, make_item  # noqa: E402
from projection import interpretation  # noqa: E402

# The legacy graph module keeps its own name and source unchanged.
sys.path.insert(0, str(HERE.parent / "engine/v8"))
import v8path  # noqa: F401,E402
from graph8 import Graph8  # noqa: E402


def reviewed_graph(inputs, receipts, registrations, evidence_texts=None, classes=None):
    texts = copy.deepcopy(evidence_texts or {})
    for record in inputs.records:
        texts.setdefault(record["stmt_id"], {})["interpretation"] = interpretation(record, classes)
    accepted, audit = approved_records(inputs.records, inputs.entities, receipts, registrations, texts)
    view = copy.copy(inputs)
    view.records = accepted
    bound_ids = set()
    def collect(value):
        if isinstance(value, dict):
            if "id" in value:
                bound_ids.add(value["id"])
            for nested in value.values():
                collect(nested)
        elif isinstance(value, list):
            for nested in value:
                collect(nested)
    for record in accepted:
        item = make_item(record, inputs.entities, **texts[record["stmt_id"]])
        collect(item["review"]["final_claim"]["resolved_meanings"])
    # Unreviewed global family dictionaries must not create extra paths beside
    # an otherwise approved protein claim. Only bound definitions are retained.
    view.entities = {eid: copy.deepcopy(ent) for eid, ent in inputs.entities.items() if eid in bound_ids}
    ids = {r["stmt_id"] for r in accepted}
    # Bound reviews replace earlier id-only clearances, but leave registered route,
    # relation, polarity, source, state and scope gates in force.
    view.r3_gate = {sid: "CLEARED" for sid in ids}
    view.r3_source = {sid: "FINAL_RESOLVED_V1" for sid in ids}
    view.p5x_cleared = ids
    view.carried = {sid: "CLEARED" for sid in ids}
    # A legacy auxiliary-seat flag is not provenance for the new review.
    view.s_answered = set()
    view.ondemand_s = set()
    # A final statement review does not validate a cross-statement proxy bridge.
    view.markers = frozenset()
    graph = Graph8(view, 2, classes=classes)
    # Statement entailment does not validate amount->entity or marker->activity
    # proxy inferences. A separately registered path-level review is needed.
    graph.bridges = {}
    graph.bridge_counts = {name: {"steps": 0, "to_node_with_exit": 0} for name in graph.bridge_counts}
    graph.final_claim_audit = audit
    graph.final_claim_validation_version = "final-resolved-claim/v1"
    return graph
