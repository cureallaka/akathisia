"""P5q engine v8: the search (HANDOFF-2026-10-08h P2; registry/engine-x-v8.json `context_rule.rule`). Engine v7's
search (search7.Searcher7, and through it v6's to v1's) is imported unchanged; every path rule, bridge, lane, output
and listing rule holds. The one change is the context rule (expression.ContextRule), a filter on paths:

- Each protein, family or complex node (a state through its base; levels.py places them only at L1 or L2) must be
  EXPRESSED or UNKNOWN_EXPRESSION in the tissue of the first placed node (L3 or L4) after it on the path, or in
  ANY_BRAIN when none follows. Levels never decrease except through AMOUNT_TO_ENTITY (which lands at L2), so the
  nodes waiting for a placed node are the tested nodes since the last placed one.
- Product states carry one more field, the pending mask: the targets in which every waiting tested node passes (ALL
  when none waits). A step into a placed node whose tissue is not in the mask fails, as does a step into an end with
  ANY_BRAIN not in it; a failing step goes to the terminal EXCLUDED_KEY, which product() then removes, so counting,
  listing, the VIA table and every exemplar see kept paths only. The rule depends on the node sequence alone, so a v2
  merge group is kept or excluded whole, and a record engine v8 lists is byte for byte engine v7's.
- With no rule (rule=None) the mask stays ALL and engine v8 is engine v7.
- context_strata(): the excluded paths, counted. The start's product without the rule (engine v7's), each stratum's
  merge groups enumerated as v7 counts them (STEP_BOUND), and each group's node sequence checked: kept, or excluded
  with the (node, tissue) pairs it fails on. A stratum past the bound gives the groups seen before it, as lower bounds.
Deterministic and offline.
"""
import collections

import v8path  # noqa: F401  (first: the import path)
from search import INF
from search7 import Searcher7
from expression import ALL

EXCLUDED_KEY = ("~CONTEXT_EXCLUDED", "EXCLUDED", "0", "CONTEXT_EXCLUDED")  # a terminal that is never a stratum


class Searcher8(Searcher7):
    def __init__(self, graph, levels, ends, rule=None, **kw):
        super().__init__(graph, levels, ends, **kw)
        self.rule = rule

    # ------------------------------------------------------------ product states: the pending mask
    def initial_state(self, start):
        P = super().initial_state(start)
        m = self.rule.mask(start.node) if self.rule is not None else None
        return P + (ALL if m is None else m,)

    def step_state(self, start, P, br):
        pend = P[-1]
        nxt, key = super().step_state(start, P[:-1], br)
        if self.rule is None:
            return (None if nxt is None else nxt + (ALL,)), key
        pend, ok = self.rule.step(pend, br[1])
        if not ok:
            return None, EXCLUDED_KEY
        if key is not None:
            return (None, key) if self.rule.at_end(pend) else (None, EXCLUDED_KEY)
        return nxt + (pend,), None

    def product(self, start):
        """engine v6's product with the failing steps' terminal removed (pg.context_failing_steps counts them)."""
        pg = super().product(start)
        pg.context_failing_steps = len(pg.term.pop(EXCLUDED_KEY, ()))
        pg.keys = [k for k in pg.keys if k != EXCLUDED_KEY]
        return pg

    # ------------------------------------------------------------ the excluded paths, counted
    def context_strata(self, start):
        """{stratum key: {"unfiltered", "finished", "kept", "excluded", "fails"}} over engine v7's product (module
        docstring); counts are of v2 merge groups; fails: (node, tissue) -> excluded groups failing on it."""
        if start.node in self.ends or self.rule is None:
            return {}
        rule, self.rule = self.rule, None
        try:
            pg = self.product(start)
            out = {}
            for key in pg.keys:
                rem, _succ = self.to_key(pg, key)
                if rem.get(0, INF) > self.hop_cap:
                    continue
                groups, finished, _steps = self.count_stratum(start, pg, key, rem)
                kept, fails = 0, collections.Counter()
                for mk in groups:
                    f = rule.check(mk[0])
                    if f:
                        fails.update(f)
                    else:
                        kept += 1
                out[key] = {"unfiltered": len(groups), "finished": finished, "kept": kept, "excluded": len(groups) - kept,
                            "fails": fails}
            self._ts_paths = {}
            return out
        finally:
            self.rule = rule


__all__ = ["EXCLUDED_KEY", "Searcher8"]
