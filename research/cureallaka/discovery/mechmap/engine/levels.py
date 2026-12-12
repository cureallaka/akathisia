"""P5x engine: levels, order and place (HANDOFF-2026-10-06c P3; engine-x-v1.json `levels`; templates-v3.json).

A node's level is set by the step that reaches it:
  L0  chembl: drugs (starts only)
  L1  a protein, family or complex reached from a drug by a drug-target relation (vocab-v3 relations with quant, the
      R3 prompt's "a drug or ligand acting on its target", or any R1-ChEMBL mechanism record)
  L2  any other protein, protein state, family, complex, chebi: or GO: node (family steps land on L2)
  L3  var: with a CL: or pop: place;  L4  var: with a UBERON: or proj: place, and proj:;
  L5  var: with the whole organism as place;  L6  construct:
Bare CL:/UBERON:/pop: places, c: terms and unknown kinds have no level (graph.py never makes edges to them).

Order (templates-v3 `order`): levels never decrease (FB1, the only feedback template, is OPEN); a step to the same
level is allowed only where templates-v3 marks the level repeatable (L2); one level up is allowed; L0 -> L2 is
allowed and recorded when a drug acts on a non-protein target (chebi:, GO:) by a drug-target relation; any other
skip makes the path a SHORTCUT (reported in its own table).

Place (templates-v3 `place_rule`): a path's place is the place of its last var: node, or of the last statement that
names a context cell population or region. A step that changes it (any different place id), or a statement whose own
context place differs from the var place it reaches, must be PROJECTS_TO, RELEASES, EXCITES or INHIBITS_FIRING. The
whole organism is not a cell population or region: reaching or leaving it changes no place.
"""
from graph import load_registry, node_kind, node_place

LEVEL_NAMES = ("L0", "L1", "L2", "L3", "L4", "L5", "L6")
PLACE_CHANGE_RELATIONS = frozenset({"PROJECTS_TO", "RELEASES", "EXCITES", "INHIBITS_FIRING"})
WHOLE_ORGANISM = "whole-organism"  # templates-v3 L5 place_kinds


class Levels:
    def __init__(self, vocab=None, templates=None):
        vocab = vocab or load_registry("vocab-v3.json")
        templates = templates or load_registry("templates-v3.json")
        self.drug_target_relations = frozenset(r for r, v in vocab["relations"].items() if v.get("quant"))
        self.repeatable = frozenset(i for i, n in enumerate(LEVEL_NAMES) if templates["levels"][n].get("repeatable"))
        self.hop_cap = int(templates["hop_cap"])

    def is_drug_target(self, edge):
        return edge.relation in self.drug_target_relations or edge.route == "R1-ChEMBL"

    @staticmethod
    def var_level(nid):
        place = node_place(nid)
        if place is None:
            return None
        if place.startswith(("CL:", "pop:")):
            return 3
        if place.startswith(("UBERON:", "proj:")):
            return 4
        if place == WHOLE_ORGANISM:
            return 5
        return None

    def level_reached(self, node, by_edge=None, from_kind=None):
        """Level of `node` when reached by `by_edge` (a statement edge) from a node of kind `from_kind`; by_edge None
        means a family step."""
        kind = node_kind(node)
        if kind == "DRUG":
            return 0
        if kind in ("PROTEIN", "FAMILY", "COMPLEX"):
            if by_edge is not None and from_kind == "DRUG" and self.is_drug_target(by_edge):
                return 1
            return 2
        if kind in ("STATE", "CHEBI", "GO"):
            return 2
        if kind == "VAR":
            return self.var_level(node)
        if kind == "PROJ":
            return 4
        if kind == "CONSTRUCT":
            return 6
        return None

    def transition(self, cur, new, by_edge=None, from_kind=None, node=None):
        """OK | L1_SKIP (allowed, recorded) | SKIP (shortcut) | DECREASE | REPEAT | UNLEVELLED (the last three refused)."""
        if new is None:
            return "UNLEVELLED"
        if new < cur:
            return "DECREASE"
        if new == cur:
            return "OK" if cur in self.repeatable else "REPEAT"
        if new == cur + 1:
            return "OK"
        if (cur == 0 and new == 2 and by_edge is not None and from_kind == "DRUG" and self.is_drug_target(by_edge)
                and node_kind(node) in ("CHEBI", "GO")):
            return "L1_SKIP"
        return "SKIP"


def place_after(cur_place, edge):
    """The path's place after `edge`, or False when the place rule refuses the step. The whole organism is neither a
    cell population nor a region, so reaching a whole-organism variable is a level change, not a change of place."""
    step_place = edge.ctx_place
    dst_place = node_place(edge.dst)
    if dst_place == WHOLE_ORGANISM:
        return dst_place if step_place is None or cur_place is None or step_place == cur_place \
            or edge.relation in PLACE_CHANGE_RELATIONS else False
    if cur_place == WHOLE_ORGANISM:
        cur_place = None
    changed = False
    if cur_place is not None:
        changed = (step_place is not None and step_place != cur_place) or (dst_place is not None and dst_place != cur_place)
    if step_place is not None and dst_place is not None and step_place != dst_place:
        changed = True
    if changed and edge.relation not in PLACE_CHANGE_RELATIONS:
        return False
    return dst_place or step_place or cur_place
