"""P5z engine v3: system states and signs (HANDOFF-2026-10-08b P2; engine-x-v3.json `changes.unsigned_steps`,
`changes.late_withdrawal`). Builds on engine v2's states2.py, imported unchanged.

- LATE_WITHDRAWAL paths now also start from the Q1 drugs, with the drug's direct actions absent, as v2's
  EARLY_WITHDRAWAL: a step from the start drug must be a LATE_WITHDRAWAL statement (LATE_WITHDRAWAL and GENERIC
  statements otherwise, as v1). A path from a lasting adaptation never steps from a drug (levels never decrease).
- NECESSARY_FOR and PROJECTS_TO steps have sign UNKNOWN (vocab-v3 gives both 0), so a path through one is UNSIGNED.
- SIGNED: a path whose net sign is +1 or -1; UNSIGNED: 0, UNKNOWN, or a STATE_DEPENDENT sign left unresolved (no tone
  variable is registered, so it is UNKNOWN).
"""
import v3path  # noqa: F401
from states2 import PATH_STATES, TONE, holds, multiply, withdrawal_starts  # noqa: F401  (re-exported)
from states2 import step_sign as step_sign2

UNKNOWN_SIGN_RELATIONS = frozenset({"NECESSARY_FOR", "PROJECTS_TO"})
WITHDRAWAL_STATES = frozenset({"EARLY_WITHDRAWAL", "LATE_WITHDRAWAL"})
SIGN_TABLES = ("SIGNED", "UNSIGNED")


def step_allowed(edge, path_state, from_kind):
    """The state rule for one step: in a withdrawal state a step from the start drug must be in that state."""
    if not holds(edge.state, path_state):
        return False
    return not (path_state in WITHDRAWAL_STATES and from_kind == "DRUG" and edge.state != path_state)


def step_sign(edge, path_state, tone=TONE):
    if edge.relation in UNKNOWN_SIGN_RELATIONS:
        return "UNKNOWN"
    return step_sign2(edge, path_state, tone)


def resolve(sign, path_state, target, tone=TONE):
    """A vocab-v3 sign for a path state: STATE_DEPENDENT resolves only against a registered tone variable."""
    if sign == "STATE_DEPENDENT":
        return tone.get((path_state, target), "UNKNOWN")
    return sign


def sign_table(net_sign):
    return "SIGNED" if net_sign in ("+1", "-1") else "UNSIGNED"
