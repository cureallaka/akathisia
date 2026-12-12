"""P5y engine v2: system states and signs (HANDOFF-2026-10-07 P4; engine-x-v2.json `starts.Q2`, `changes.bare_nodes`).
Builds on v1's states.py, imported unchanged.

  ACUTE path             ACUTE, GENERIC and NAIVE statements (as v1)
  ADAPTED path           ADAPTED, GENERIC and NAIVE statements (as v1)
  EARLY_WITHDRAWAL path  EARLY_WITHDRAWAL and GENERIC statements, from a Q1 drug; the drug's direct actions are absent,
                         so a step from the start drug must be an EARLY_WITHDRAWAL statement
  LATE_WITHDRAWAL path   as v1: LATE_WITHDRAWAL and GENERIC statements, from the object of a lasting adaptation
                         (MONTHS_PLUS or IRREVERSIBLE_REPORTED) with the adaptation's sign; UNKNOWN reversal: no start
Signs as v1, plus one rule: a PROJECTS_TO step's sign is UNKNOWN (vocab-v3 gives the relation 0 because its sign comes
from the transmitter), so a path through it has net sign UNKNOWN.
"""
import graph2  # noqa: F401  (puts engine v1's modules on the import path)
from states import PATH_STATES as V1_PATH_STATES  # noqa: F401
from states import TONE, multiply, withdrawal_starts  # noqa: F401  (re-exported)

PATH_STATES = dict(V1_PATH_STATES, EARLY_WITHDRAWAL=frozenset({"EARLY_WITHDRAWAL", "GENERIC"}))


def holds(statement_state, path_state):
    return statement_state in PATH_STATES[path_state]


def step_allowed(edge, path_state, from_kind):
    """The state rule for one step, with EARLY_WITHDRAWAL's: a step from the start drug must be EARLY_WITHDRAWAL."""
    if not holds(edge.state, path_state):
        return False
    return not (path_state == "EARLY_WITHDRAWAL" and from_kind == "DRUG" and edge.state != "EARLY_WITHDRAWAL")


def step_sign(edge, path_state, tone=TONE):
    if edge.relation == "PROJECTS_TO":
        return "UNKNOWN"
    if edge.sign == "STATE_DEPENDENT":
        return tone.get((path_state, edge.dst), "UNKNOWN")
    return edge.sign
