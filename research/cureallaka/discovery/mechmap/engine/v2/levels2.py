"""P5y engine v2: levels and path classes (HANDOFF-2026-10-07 P3; engine-x-v2.json `changes`).

Levels are v1's (levels.py, imported unchanged): L0 drugs, L1 drug targets, L2 signalling, L3 cell-population
variables, L4 circuit variables, L5 whole-organism variables, L6 constructs, each set by the step that reaches a node;
the place rule is v1's. engine-x-v2 changes the order rule and how a path is classed:
- L2, L3 and L4 may repeat (signalling, cell populations acting on one another, circuit chains); L1, L5 and L6 never
  repeat; levels never decrease (supersedes templates-v3's "L2 may repeat").
- A step may skip levels (v1's SKIP and L1_SKIP are both allowed); every skipped level is recorded on the path.
- FULL: the nodes between the start and the construct visit L1, L2, L3 and L4 (L5 is optional); for a start above L0,
  every one of those levels above the start (for a start at L1, L2 to L4). PARTIAL: at least one node between the
  start and the construct, and one or more of those levels missing (listed). SHORTCUT: nothing between the start and
  the construct.
"""
import graph2  # noqa: F401  (puts engine v1's modules on the import path)
from levels import LEVEL_NAMES, Levels  # noqa: F401  (LEVEL_NAMES is re-exported)

REPEATABLE = frozenset({2, 3, 4})
CLASS_LEVELS = (1, 2, 3, 4)
CLASSES = ("FULL", "PARTIAL", "SHORTCUT")


class Levels2(Levels):
    """v1's Levels with engine-x-v2's repeat rule. v1's transition() reads `repeatable`, so it allows L2-L4 repeats
    and still refuses DECREASE, REPEAT (at L0, L1, L5, L6) and UNLEVELLED; the v2 search allows SKIP and L1_SKIP."""

    def __init__(self, vocab=None, templates=None):
        super().__init__(vocab, templates)
        self.repeatable = REPEATABLE


def path_class(levels, start_level):
    """(class, missing levels) of a path's level sequence (integers; levels[0] is the start's)."""
    if len(levels) <= 2:
        return "SHORTCUT", []
    inner = set(levels[1:-1])
    missing = [lv for lv in CLASS_LEVELS if lv > start_level and lv not in inner]
    return ("PARTIAL" if missing else "FULL"), missing


def skipped(a, b):
    """The levels a step from level a to level b skips."""
    return list(range(a + 1, b))
