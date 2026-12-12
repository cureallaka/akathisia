"""P5x engine: system states and signs (HANDOFF-2026-10-06c P4; SPEC §4.3; templates-v3 state_rule and sign_rule).

  ACUTE path            ACUTE, GENERIC and NAIVE statements (P4)
  ADAPTED path          ADAPTED, GENERIC and NAIVE statements (P4)
  LATE_WITHDRAWAL path  LATE_WITHDRAWAL and GENERIC statements (templates-v3 state_rule; P4 names NAIVE only for
                        the two states above). It starts from the object of an ADAPTS_UP or ADAPTS_DOWN statement
                        whose reversal is MONTHS_PLUS or IRREVERSIBLE_REPORTED, with the drug's direct actions absent;
                        its first sign is the adaptation's sign. An adaptation whose reversal is UNKNOWN starts no path
                        and goes to the gap register.
Signs: a path's sign is the product of its step signs; UNKNOWN anywhere gives UNKNOWN. STATE_DEPENDENT resolves only
against a registered tone variable for the path's state; none is registered, so it is UNKNOWN (TONE is empty).
"""
PATH_STATES = {
    "ACUTE": frozenset({"ACUTE", "GENERIC", "NAIVE"}),
    "ADAPTED": frozenset({"ADAPTED", "GENERIC", "NAIVE"}),
    "LATE_WITHDRAWAL": frozenset({"LATE_WITHDRAWAL", "GENERIC"}),
}
ADAPTATION_RELATIONS = frozenset({"ADAPTS_UP", "ADAPTS_DOWN"})
LASTING_REVERSAL = frozenset({"MONTHS_PLUS", "IRREVERSIBLE_REPORTED"})
TONE = {}  # (state, target id) -> "+1" | "-1"; no tone variable is registered for any state


def holds(statement_state, path_state):
    return statement_state in PATH_STATES[path_state]


def step_sign(edge, path_state, tone=TONE):
    if edge.sign == "STATE_DEPENDENT":
        return tone.get((path_state, edge.dst), "UNKNOWN")
    return edge.sign


def multiply(a, b):
    """Product of two signs in {"+1", "-1", "0", "UNKNOWN"}; UNKNOWN wins over 0."""
    if a == "UNKNOWN" or b == "UNKNOWN":
        return "UNKNOWN"
    if a == "0" or b == "0":
        return "0"
    return "+1" if a == b else "-1"


def adaptation_edges(graph, drugs):
    """Usable ADAPTS_UP/ADAPTS_DOWN edges whose subject is one of `drugs`, in stmt_id order."""
    out = []
    for d in sorted(drugs):
        out += [e for e in graph.edges_from(d) if e.relation in ADAPTATION_RELATIONS]
    return sorted(out, key=lambda e: e.stmt_id)


def withdrawal_starts(graph, drugs):
    """(starts, unknown): starts are (adaptation edge, object node, first sign) for lasting reversals; unknown lists
    the adaptation edges whose reversal is UNKNOWN (gap register). Other reversals (reversing within weeks or less,
    or NOT_APPLICABLE) start nothing and are counted by the caller."""
    starts, unknown, other = [], [], []
    for e in adaptation_edges(graph, drugs):
        if e.reversal in LASTING_REVERSAL:
            starts.append((e, e.dst, e.sign))
        elif e.reversal in (None, "UNKNOWN"):
            unknown.append(e)
        else:
            other.append(e)
    return starts, unknown, other
