"""SYNTHETIC fixtures for tools/selftest_p3d.py (HANDOFF-2026-10-08 T1). Every name, id and verdict here is invented
(fix- prefixes, UBERON:9…/CL:9… ids); nothing is read from the corpus or the literature."""

H, D, A = "construct:fix-hyperactivity", "construct:fix-dyskinesia", "construct:fix-aversion"
CONSTRUCTS = [H, D, A]

# place mentions (resolution v2 on tests/p3b's tables: 'striatal' -> UBERON:9000002 by the adjective table,
# 'fixal cortex' -> UBERON:9000010 and 'fixal nucleus' -> UBERON:9000014 by OLS4, 'fixal striatum' -> UBERON:9000001 (v1,
# found anywhere in a text), 'fixal liver' unresolved)
LIST_PLACE = "fixal cortex, fixal liver, and fixal nucleus"          # parts 1 and 3 resolve (OLS4), part 2 does not
LIST_ALL_BAD = "fixal liver and fixal kidney"
BRAIN_PLACES = ["brain", "whole brain", "rat brain", "Mouse brains", "brain regions"]
NOT_BRAIN = ["brain stem nuclei", "fixal liver"]
SLICE_PLACES = {"striatal slices": "UBERON:9000002", "slices of the fixal cortex": "UBERON:9000010",
                "acute coronal striatal slices": "UBERON:9000002"}
NOT_SLICE = ["striatal slice cultures", "fixal liver slices"]
POP_PLACES = {"fixal striatum fix neurons": ("CL:9000002", "UBERON:9000001"),
              "fix neurons in the fixal cortex": ("CL:9000002", "UBERON:9000010"),
              "striatal neurons": ("CL:0000540", "UBERON:9000002")}
NOT_POP = ["fixal liver fix neurons"]


def multi_doc():
    """A table-v4 document: one single row, one multi phrase (two constructs), one own-name phrase used, one unused."""
    return {"table": [{"phrase": "fix crawling", "construct": H, "direction": "SAME_DIRECTION", "source": "v2"}],
            "multi": [{"phrase": "fix twitching", "constructs": [
                {"copy": "c1", "construct": A, "direction": "SAME_DIRECTION", "source": "v3"},
                {"copy": "c2", "construct": D, "direction": "OPPOSITE_DIRECTION", "source": "v2"}]}],
            "own_name": [], "own_name_unused": [{"phrase": "fix orphan", "construct": H, "entered_for": [A, D]}]}


def per_sources():
    """[(source, {phrase: {construct: direction}})] for readout_v4.table_doc."""
    v2 = {"fix crawling": {H: "SAME_DIRECTION"}, "fix twitching": {D: "OPPOSITE_DIRECTION"},
          "fix hyperactivity": {A: "SAME_DIRECTION"}, "fix freezing": {D: "SAME_DIRECTION"}}
    v3 = {"fix twitching": {A: "SAME_DIRECTION"}, "fix hyperactivity": {H: "SAME_DIRECTION"}}
    v4 = {"fix freezing": {H: "SAME_DIRECTION"}, "fix trembling": {D: "SAME_DIRECTION"}}
    return [("v2", v2), ("v3", v3), ("v4", v4)]


V1_CLEARED = {H: ["fixomotion"]}


def gate_items():
    """Projection-like rows for the gate tests: (stmt_id, relation, state, subject, object, claim, reversal)."""
    return [
        ("S-p3c-held", "INCREASES_AMOUNT", "GENERIC", "chembl:CHEMBL0FIX", "chebi:99999", "FINDING", "UNKNOWN"),
        ("S-g1-adapt:p1", "ADAPTS_UP", "LATE_WITHDRAWAL", "chembl:CHEMBL0FIX", "uniprot:P0FIXD2R", "FINDING", "MONTHS_PLUS"),
        ("S-g2-nodrug:c1", "CONTRIBUTES_TO", "GENERIC", "CL:9000002", H, "FINDING", "UNKNOWN"),
        ("S-g3-drug", "INCREASES_AMOUNT", "ACUTE", "chembl:CHEMBL0FIX", "chebi:99999", "FINDING", "UNKNOWN"),
        ("S-g1-rev", "INCREASES_AMOUNT", "GENERIC", "uniprot:P0FIXD2R", "chebi:99999", "FINDING", "WEEKS"),
        ("S-prop", "INCREASES_AMOUNT", "GENERIC", "uniprot:P0FIXD2R", "chebi:99999", "PROPOSAL", "UNKNOWN"),
    ]
