"""P5z engine v3: starts (HANDOFF-2026-10-08b P2; engine-x-v3.json `changes.binds`, `changes.late_withdrawal`). Offline.
Engine v2's starts.py (imported unchanged) finds the starts and their bases; v3 adds:

- Q2 LATE_WITHDRAWAL also starts from every Q1 drug (start kind LATE_WITHDRAWAL_STATEMENT; the drug's direct actions
  absent, so its first step is a LATE_WITHDRAWAL statement), besides the starts from the objects of lasting
  adaptations (start kind LASTING_ADAPTATION). Every other start has no start kind.
- Each drug start carries `binds`: target id -> sign, for the targets its CHEMBL_MECHANISM or GTOPDB_ACTION basis
  names (A_SEED names none). A ChEMBL row names its statement's target; a GtoPdb row names DRD2 (uniprot:P14416) or
  ADORA2A (uniprot:P29274). The sign is the action's vocab-v3 sign: ANTAGONIZES and INVERSE_AGONIZES -1, AGONIZES +1,
  PARTIAL_AGONIZES STATE_DEPENDENT (resolved against the tone table for the start's state: none is registered, so
  UNKNOWN), any other relation its vocab-v3 sign; a GtoPdb action is read as the relation of the same name. A BINDS
  row names its target and is no action. A target whose rows give one sign takes it; no action, or actions of
  different signs, give UNKNOWN. The search steps along a BINDS statement only from the start drug to a target in
  `binds`, with that sign (search3.py).
"""
import v3path  # noqa: F401
from graph import LABEL  # noqa: F401
from levels import LEVEL_NAMES
from search import Start
from search2 import Start2
from starts import ADORA2A, ATTRIBUTION, DRD2, load_gtopdb, start_counts, starts_of  # noqa: F401  (re-exported)
from starts import starts_doc as starts_doc2
from states3 import TONE, resolve

GTOPDB_TARGET = {"DRD2": DRD2, "ADORA2A": ADORA2A}
GTOPDB_RELATION = {"agonist": "AGONIZES", "full agonist": "AGONIZES", "partial agonist": "PARTIAL_AGONIZES",
                   "antagonist": "ANTAGONIZES", "inverse agonist": "INVERSE_AGONIZES"}
BINDS_BASES = ("CHEMBL_MECHANISM", "GTOPDB_ACTION")
START_KINDS = ("LASTING_ADAPTATION", "LATE_WITHDRAWAL_STATEMENT")


class Start3(Start2):
    """v2's Start2 plus `binds` (target -> sign) and `start_kind` (LATE_WITHDRAWAL starts only)."""

    def __init__(self, *a, binds=None, start_kind=None, **kw):
        super().__init__(*a, **kw)
        self.binds = dict(binds or {})
        self.start_kind = start_kind


def binds_of(basis, vocab, state, tone=TONE):
    """target -> sign for one drug's basis rows (module docstring)."""
    signs = {}
    for row in basis.get("CHEMBL_MECHANISM", ()):
        rel = row["relation"]
        sign = None if rel == "BINDS" else str(vocab["relations"].get(rel, {}).get("sign", "UNKNOWN"))
        signs.setdefault(row["target"], set()).add(sign)
    for row in basis.get("GTOPDB_ACTION", ()):
        target = GTOPDB_TARGET.get(row["target"])
        if target is None:
            continue
        rel = GTOPDB_RELATION.get(str(row["action"]).strip().lower())
        signs.setdefault(target, set()).add(None if rel is None else str(vocab["relations"][rel]["sign"]))
    out = {}
    for target, ss in sorted(signs.items()):
        known = {resolve(s, state, target, tone) for s in ss if s is not None}
        out[target] = known.pop() if len(known) == 1 else "UNKNOWN"
    return out


def upgrade(st, drugs, vocab, start_kind=None):
    """A v2 start as a Start3, with its drug's binds map."""
    q = "Q3" if st.question == "Q3" else "Q1"
    ev = drugs.get(q, {}).get(st.node)
    binds = binds_of(ev["basis"], vocab, st.state) if ev is not None else {}
    return Start3(st.question, st.state, st.node, st.level, st.focus, st.origin, st.first_sign, basis=st.basis,
                  start_sign=st.start_sign, binds=binds, start_kind=start_kind)


def starts_of3(graph, levels, inp):
    """(starts sorted by v1's Start.key, drugs as v2, adaptations of the Q1 drugs as v2)."""
    starts2, drugs, adapt = starts_of(graph, levels, inp)
    out = []
    for st in starts2:
        kind = "LASTING_ADAPTATION" if st.state == "LATE_WITHDRAWAL" else None
        out.append(upgrade(st, drugs, inp.vocab, kind))
    for d, ev in sorted(drugs["Q1"].items()):
        st = Start2("Q2", "LATE_WITHDRAWAL", d, 0, next(s.focus for s in starts2 if s.question == "Q1" and s.node == d),
                    basis=sorted(ev["basis"]))
        out.append(upgrade(st, drugs, inp.vocab, "LATE_WITHDRAWAL_STATEMENT"))
    return sorted(out, key=Start.key), drugs, adapt


def start_counts3(starts):
    """v2's counts, plus "<question>|<state>|<start kind>" rows for the LATE_WITHDRAWAL starts."""
    out = start_counts(starts)
    for st in starts:
        if st.start_kind:
            row = out.setdefault(f"{st.question}|{st.state}|{st.start_kind}", {"starts": 0})
            row["starts"] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def starts_doc(starts, drugs, inp, pass_no=1):
    doc = starts_doc2(starts, drugs, inp, pass_no)
    doc.update({
        "schema": "mechmap/p5z/starts/v1", "registry": "engine-x-v3.json",
        "rule": doc["rule"] + "; v3: LATE_WITHDRAWAL also from the Q1 drugs (start kind LATE_WITHDRAWAL_STATEMENT); "
                              "a BINDS step only from the start drug to a target its CHEMBL_MECHANISM or GTOPDB_ACTION "
                              "basis names, with that action's sign",
        "counts": start_counts3(starts),
        "starts": [{"question": st.question, "state": st.state, "start": st.node, "start_level": LEVEL_NAMES[st.level],
                    "basis": list(st.basis), "start_sign": st.start_sign, "start_kind": st.start_kind,
                    "binds": dict(sorted(st.binds.items())),
                    "origin_stmt_id": st.origin.stmt_id if st.origin else None} for st in starts],
    })
    return doc
