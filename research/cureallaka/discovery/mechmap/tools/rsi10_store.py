"""The RSI-10 candidate store: five scope rulings admitted through wrappers (HANDOFF-2026-10-19d §7 T2-1, P2-P5; D-085
G1-G3 and D-086, brief B13-B15). No model call, no network: importing tools/rsi10_rules.py imports tools/rsi6_rules.py,
which installs tools/rsi4_guard.py with no URL; rsi5_guard's closed list applies inside rsi6_rules.rsi5_scope around
main and every RSI-10 step, and rsi6_rules.chain_scope lifts it for the unchanged R3 chain alone (D-035, as RSI-6).

    py -B discovery/mechmap/tools/rsi10_store.py build      # store/rsi10/{statements-b.jsonl, entities.jsonl, manifest.json}
    py -B discovery/mechmap/tools/rsi10_store.py --check    # […]

Admission table: runs/RSI-10/pairs-t1.json (the blind-checked pair list), one entry per row and slot. Held before the
build: G1 (a C1 COMPARTMENT or CELL_LINE mention with a word outside the compartment words, their adjectives, the line's
description and G1's generic list: SUBTYPE_DROPPED with the words), G3 (a C2 form whose complex words are alternatives:
G3_ALTERNATIVE) and C4_NOTE_CONFLICT (a noted genotype whose id another pair uses without the note).
Build: rsi6_store's chain (rsi4_store's chain, Builder5/Builder6 wrapped by rsi6_rules.wrap, PlaceRules by RulesExt) with
RSI10Mixin outermost. An entity is admitted only where the chain raised UNRESOLVED_<role> or AMBIGUOUS_<role> on a table
row with the same row, role and mention; a place only where it raised UNRESOLVED_<role>_PLACE. CELL_IN_REGION needs one
CL id and one UBERON id (G2); the other C1 classes set context.system / preparation / compartment after the record is
built. P5 (SUBTYPE_PAREN, SUBTYPE_DROPPED) runs on every record an RSI-10 fix touched.
Compose: store/rsi9's lines byte for byte, then the new records in chain order; a record whose stmt_id or content_id,
or whose (pmid, quote_sha256), is already in store/rsi9 is listed (P4), not added. Entities: store/rsi9's lines, then
one line per new id (P2 id grammar, B14/B15: only cx: holds several members; a cx: id is a physical complex only when
its shape is COMPLEX). INERT: no engine loads store/rsi10. No wall-clock in any output.
"""
import collections
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

import rsi10_rules as R  # noqa: E402  (imports rsi6_rules: rsi4_guard with no URL; rsi5_guard's list by scope)
import rsi6_store as S6  # noqa: E402
import r3d_store  # noqa: E402
import r3e_store  # noqa: E402
import r3f_store  # noqa: E402
import p3d_places  # noqa: E402
import validate as V  # noqa: E402

R6 = R.R6
r4st, r4s = S6.r4st, S6.r4s
Q = R6.rs.Q
MM = R.MM
STORE_RSI9 = os.path.join(MM, "store", "rsi9")
STORE_RSI10 = os.path.join(MM, "store", "rsi10")
PAIRS = os.path.join(MM, "runs", "RSI-10", "pairs-t1.json")
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "manifest.json")
RSI9_LINES = {"statements-b.jsonl": 2125, "entities.jsonl": 797}
VERSION = "rsi10-store/v1.0"
LABEL = "RSI10_CANDIDATE"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19d.md"
TOOLS = ("rsi10_store.py", "rsi10_rules.py", "rsi6_store.py", "rsi6_rules.py")
STRIP = ("rsi4", "rsi3", "rsi1", "rsi6", "rsi10")
IDENTITY_KEYS = frozenset(("author", "author_flair_text", "author_name", "authorname", "avatar", "display_name", "name",
                           "permalink", "profile", "user", "username"))  # the privacy gate's (D-059, brief §0 rule 10)
# G1 (D-085, B13/B15): B6's compartment words, singular or plural ('cell bodies': cell is generic, body/bodies here)
G1_COMP = frozenset(("terminal", "terminals", "process", "processes", "membrane", "membranes", "spine", "spines", "body",
                     "bodies", "dendrite", "dendrites", "axon", "axons", "neuropil", "postsynaptic"))
G1_ADJ = frozenset(("dendritic", "axonal", "somatic", "synaptic"))
G1_GENERIC = frozenset(("cultured", "living", "primary", "proximal", "plasma", "discrete", "cluster", "clusters", "region",
                        "regions", "density", "densities", "close", "nerve", "cell", "cells", "line", "lines", "culture",
                        "cultures", "and", "or", "of", "the", "in", "to"))
G1_DESC = {"CHO": "chinese hamster ovary", "SH-SY5Y": "neuroblastoma", "PC12": "pheochromocytoma",
           "HEK293": "human embryonic kidney", "Sf9": "spodoptera frugiperda", "GBM": "glioblastoma"}
G3_OR = re.compile(r"\s+or\s+", re.I)
ID_GRAMMAR = ("P2 (B14, accepted by D-086): only cx: holds several members (vocab-v2 entity_prefixes, M14). COMPLEX: "
              "'cx:' + '+'.join(sorted member ids) (SPEC.md :173); GROUP 'cx:GROUP:' + the same; COMBINATION "
              "'cx:COMBINATION:' + the same; GENOTYPE 'cx:GENOTYPE:<gene id>+LOSS_OF_FUNCTION'. Every such entity line "
              "carries its shape (GROUP, COMPLEX, COMBINATION or GENOTYPE) in both kind and shape; a cx: id is a physical "
              "complex only when its shape is COMPLEX. A C7 family keeps fam:FPLX:<X> (M19); a C6 racemate takes the "
              "listed compound's own chembl id.")
P4_RULE = ("P4: a record is listed, not added, when its stmt_id or derivation.content_id equals a store/rsi9 stmt_id or "
           "content_id (CONTENT), or its (evidence.pmid, evidence.quote_sha256) equals a store/rsi9 line's (QUOTE).")
CHOICES = [
    "G1 line runs: the longest run of tokens whose concatenation is an rsi10_rules.LINE_CANON key is removed first, left "
    "to right; the description words are B13's table for the lines found (HEK293T and the generic forms have none).",
    "G1 compartment words: B6's list in singular and plural; 'cell bodies' reads as cell (generic) plus body/bodies.",
    "C4: a GENOTYPE pair with a cell-type note whose id another pair uses without that note is held C4_NOTE_CONFLICT "
    "(one id cannot carry both readings).",
    "C1 places: admitted only where the chain raised UNRESOLVED_<role>_PLACE (s8.md). An end with an implied place is "
    "held C1_IMPLIED_PLACE; a COMPARTMENT, CELL_LINE or CULTURE end with a measure is held C1_VARIABLE_NEEDS_PLACE "
    "and never passes to RSI-6 fix b; two ends giving different values for one context field hold C1_CONTEXT_CONFLICT.",
    "C1 region: COMPARTMENT, CELL_LINE and CULTURE contribute no region; context.region stays as the chain builds it.",
    "Entities: admitted where the chain raised UNRESOLVED_<role> or AMBIGUOUS_<role>, the end's name equal to the pair's "
    "mention as written.",
    "A statement whose (pmid, statement) matches more than one quarantine row is not admitted (ROW_NOT_UNIQUE), as "
    "rsi6_store leaves its row None.",
    "P5 SUBTYPE_DROPPED skips the place mention of a COMPARTMENT, CELL_LINE or CULTURE end (G1 judged it before the "
    "build); CELL_IN_REGION places and every other end are judged as RSI-6 judges fixes b-d.",
    "The chain's mention counters stay the base's; they do not reach store/rsi10.",
    "The rsi10 block names its pairs as a sorted list, since one statement can take fixes from two pairs.",
]
TABLE, ROWIX, LOG, G1ROWS = {}, {}, [], []
ENT = {}


def hop(p, name):
    return next((h for h in p["hops"] if h["hop"] == name), None)


# ---------------------------------------------------------------- the admission table (G1-G3 before the build)
def g1(mention):
    """(lines found, leftover words) of one C1 mention (B13)."""
    t = R6.tokens(mention)
    lines, rest, i = [], [], 0
    while i < len(t):
        for j in range(len(t), i, -1):
            if "".join(t[i:j]) in R.LINE_CANON:
                lines.append(R.LINE_CANON["".join(t[i:j])])
                i = j
                break
        else:
            rest.append(t[i])
            i += 1
    ok = G1_COMP | G1_ADJ | G1_GENERIC | {w for ln in lines for w in G1_DESC.get(ln, "").split()}
    return lines, [w for w in rest if w not in ok]


def g3(A, mention):
    """The complex words of a C2 form that is an alternative (both a homo- and a hetero- form, or two joined by 'or')."""
    ws = list(A.COMPLEX_WORD.finditer(mention))
    low = [w.group(0).lower() for w in ws]
    if any(w.startswith("homo") for w in low) and any(w.startswith("hetero") for w in low):
        return low
    if any(G3_OR.fullmatch(mention[a.end():b.start()]) for a, b in zip(ws, ws[1:])):
        return low
    return None


def p2(p):
    """(entity id, entity line or None) of a C2/C4/C6/C7 pair (P2, B14/B15)."""
    ent = hop(p, "entity")
    shape = ent["value"]
    if shape == "FAMILY":
        i = hop(p, "family")["value"]
        return i, {"id": i, "kind": "FAMILY", "label": i.split(":")[-1]}
    if shape == "RACEMATE":
        return hop(p, "racemate")["value"], None
    if shape == "GENOTYPE":
        gene, mode = hop(p, "gene")["value"], hop(p, "mode")["value"]
        members, i = [gene], f"cx:GENOTYPE:{gene}+{mode}"
    else:
        members = sorted(h["value"] for h in p["hops"] if h["hop"] == "member")
        fam = hop(p, "family")
        if shape == "GROUP" and fam:
            return fam["value"], {"id": fam["value"], "kind": "FAMILY", "label": fam["value"].split(":")[-1]}
        tag = {"COMPLEX": "", "GROUP": "GROUP:", "COMBINATION": "COMBINATION:"}[shape]
        i = "cx:" + tag + "+".join(members)
    for m in members:
        if "|" in m or "+" in m or not m.startswith(("uniprot:", "chembl:", "chebi:")):
            sys.exit(f"rsi10_store: member id {m} of {p['pair']} breaks the P2 grammar")
    line = {"id": i, "kind": shape, "label": ent["label"], "members": members, "shape": shape}
    if shape == "GENOTYPE":
        line["mode"] = mode
        if hop(p, "note"):
            line["note"] = hop(p, "note")["value"]
    return i, line


def admission_table(A):
    TABLE.clear()
    ENT.clear()
    del G1ROWS[:]
    with open(PAIRS, encoding="utf-8") as f:
        doc = json.load(f)
    pre, ids = {}, collections.defaultdict(list)
    for p in doc["pairs"]:
        held, words, entry = None, None, {}
        if p["ruling"] == "C1":
            cls = hop(p, "context")["value"]
            entry = {"context": cls, "fields": {h["hop"].split(".", 1)[1]: h["value"] for h in p["hops"]
                                                 if h["hop"].startswith("context.")}}
            if cls in ("COMPARTMENT", "CELL_LINE"):
                lines, left = g1(p["mention"])
                G1ROWS.append({"pair": p["pair"], "context": cls, "mention": p["mention"], "lines": lines,
                               "leftover": left, "verdict": "SUBTYPE_DROPPED" if left else "PASS"})
                if left:
                    held, words = "SUBTYPE_DROPPED", left
        else:
            if p["ruling"] == "C2":
                w = g3(A, p["mention"])
                if w:
                    held, words = "G3_ALTERNATIVE", w
            i, line = p2(p)
            entry = {"id": i, "shape": hop(p, "entity")["value"]}
            if line:
                ids[i].append((p["pair"], line))
        pre[p["pair"]] = (p, held, words, entry)
    for i, lst in sorted(ids.items()):
        notes = {line.get("note") for _pair, line in lst}
        if len(notes) > 1:
            for pair, line in lst:
                if line.get("note"):
                    p, _h, _w, entry = pre[pair]
                    pre[pair] = (p, "C4_NOTE_CONFLICT", [line["note"]], entry)
        keep = [line for pair, line in lst if pre[pair][1] is None]
        bare = [{k: v for k, v in x.items() if k != "note"} for x in keep]
        if any(json.dumps(x, sort_keys=True) != json.dumps(bare[0], sort_keys=True) for x in bare):
            sys.exit(f"rsi10_store: entity {i} has two different lines in the pair list")
        if keep:
            ENT[i] = keep[0]
    for pair, (p, held, words, entry) in pre.items():
        for r in p["rows"]:
            run, pmid, idx, role = r["row"].split("/")
            key = (f"{run}:{pmid}:{idx.split(':')[0]}", role, r["slot"])  # a ':c<n>' copy shares its statement's key
            if role != r["role"] or (key in TABLE and TABLE[key]["pair"] != pair) or r["row"] in TABLE.get(key, {}).get(
                    "rows", ()):
                sys.exit(f"rsi10_store: row {r['row']} {r['slot']} is listed twice or its role differs")
            TABLE.setdefault(key, dict(entry, pair=pair, ruling=p["ruling"], rows=[], role=role, slot=r["slot"],
                                       mention=p["mention"], held=held, words=words))["rows"].append(r["row"])
    return doc


# ---------------------------------------------------------------- the wrapper (outermost over rsi6_rules.wrap)
def held(reason, t=None, **detail):
    q = Q(reason)
    q.rsi10_held = dict({"role": t["role"], "slot": t["slot"], "pair": t["pair"]} if t else {}, **detail)
    return q


class RSI10Mixin:
    """RSI-10's admissions over rsi6_rules.wrap(cls). Only a table row is admitted, only after the base raised its
    reason; a held row raises its rule's reason. Statements no RSI-10 fix touched are never re-judged."""

    def _rsi10_entry(self, role, slot, text):
        t = TABLE.get((getattr(self, "_rsi10_row", None), role, slot))
        if t is None or t["held"]:
            return None
        if t["mention"] != str(text):
            self._rsi10_miss.append({"role": role, "slot": slot, "pair": t["pair"], "as_written": str(text)})
            return None
        return t

    def _rsi10_fix(self, t, **info):
        if not any(f["role"] == t["role"] and f["slot"] == t["slot"] for f in self._rsi10_fixes):
            self._rsi10_fixes.append(dict({"ruling": t["ruling"], "pair": t["pair"], "rows": t["rows"],
                                           "role": t["role"], "slot": t["slot"], "mention": t["mention"]}, **info))

    @R6.scoped
    def record(self, s, *args, **kw):
        depth = getattr(self, "_rsi10_depth", 0)
        if depth == 0:
            ks = ROWIX.get((str(args[0] if args else kw.get("pmid")), S6.canon(s)), ())
            self._rsi10_row = ks[0] if len(ks) == 1 else None
            self._rsi10_fixes, self._rsi10_ctx, self._rsi10_miss = [], {}, []
        self._rsi10_depth = depth + 1
        try:
            out = super().record(s, *args, **kw)
        except Q as q:
            if depth == 0:
                q.rsi10 = {"fixes": list(self._rsi10_fixes), "miss": list(self._rsi10_miss)}
            raise
        finally:
            self._rsi10_depth = depth
        if depth == 0 and self._rsi10_fixes:
            fixes = list(self._rsi10_fixes)
            for r in (out if isinstance(out, list) else [out]):
                if not isinstance(r, dict) or not isinstance(s, dict):
                    continue
                paren = [k for k in ("subject", "object") if R6.subtype_paren(R6._field(s.get(k), "name"),
                                                                               R6._field(r.get(k), "id"))]
                if paren:
                    q = held("SUBTYPE_PAREN", ends=paren)
                    q.rsi10 = {"fixes": fixes, "miss": []}
                    raise q
                s2 = dict(s)
                for f in fixes:
                    if f["slot"] == "PLACE" and f.get("context") != "CELL_IN_REGION":
                        k = f["role"].lower()
                        s2[k] = dict(s2[k], place=None)
                drops = R6.subtype_drops(s2, r, fixes)
                if drops:
                    q = held("SUBTYPE_DROPPED", dropped=drops)
                    q.rsi10 = {"fixes": fixes, "miss": []}
                    raise q
                r["rsi10"] = {"label": LABEL, "version": VERSION, "rules_version": R.VERSION, "row": self._rsi10_row,
                              "pairs": sorted({f["pair"] for f in fixes}), "fixes": fixes}
        return out

    @R6.scoped
    def _resolve(self, e, role):
        try:
            return super()._resolve(e, role)
        except Q as q:
            if q.reason not in (f"UNRESOLVED_{role}", f"AMBIGUOUS_{role}"):
                raise
            t = self._rsi10_entry(role, "ENTITY", e.get("name"))
            if t is None:
                raise
            self.implied[role] = None
            self.names[role] = e["name"]
            self._rsi10_fix(t, base_reason=q.reason, id=t["id"], shape=t["shape"])
            return t["id"]

    @R6.scoped
    def _place(self, e, role):
        implied = (getattr(self, "implied", None) or {}).get(role)
        try:
            return super()._place(e, role)
        except Q as q:
            if q.reason != f"UNRESOLVED_{role}_PLACE":
                raise
            t = self._rsi10_entry(role, "PLACE", e.get("place"))
            if t is None:
                raise
            if implied:
                raise held("C1_IMPLIED_PLACE", t, implied=[str(x) for x in implied])
            f = t["fields"]
            if t["context"] == "CELL_IN_REGION":
                op = self.res2.resolve(f["cell_population"], "CELL_POPULATION", self.abbrevs, ctx=self.pmid)
                og = self.res2.place(f["region"], self.abbrevs, ctx=self.pmid)
                got = {"cell_population": [op.state, op.id if isinstance(op.id, str) else None],
                       "region": [og.state, og.id if isinstance(og.id, str) else None]}
                if not (op.state == "RESOLVED" and str(op.id).startswith("CL:") and og.state == "RESOLVED"
                        and str(og.id).startswith("UBERON:")):
                    raise held("G2_NOT_ONE_ID", t, resolved=got)
                self.pop_region[role] = og.id
                self.names[role + "_PLACE"] = str(e["place"])
                self.place_ids[role] = op.id
                self._rsi10_fix(t, base_reason=q.reason, context=t["context"], cell_population=op.id, region=og.id)
                return op.id
            if e.get("measure") not in (None, ""):
                raise held("C1_VARIABLE_NEEDS_PLACE", t, measure=str(e.get("measure")))
            ctx = {k: v for k, v in f.items() if k != "region"}
            self._rsi10_ctx[role] = ctx
            self.names[role + "_PLACE"] = str(e["place"])
            self._rsi10_fix(t, base_reason=q.reason, context=t["context"], **ctx)
            return None

    @R6.scoped
    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        r = super()._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        ctx = getattr(self, "_rsi10_ctx", None)
        if ctx:
            merged = {}
            for role in sorted(ctx):
                for k, v in ctx[role].items():
                    if merged.get(k, v) != v:
                        raise held("C1_CONTEXT_CONFLICT", field=k, values=[merged[k], v])
                    merged[k] = v
            r["context"].update(merged)
            r["stmt_id"] = r3d_store.stmt_id(r)
            errs = r3d_store.validate_v3.check(r)
            if errs:
                raise Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r


def keyed10(cls):
    """RSI10Mixin over rsi6_rules.wrap(cls); every output of a statement with a table row is logged (rsi6_store.keyed)."""
    W6 = R6.wrap(cls)
    W = type("RSI10" + W6.__name__, (RSI10Mixin, W6), {})
    qkeys = {k[0] for k in TABLE}

    @R6.scoped
    def records(self, s, pmid, pub, mesh, pclass):
        outs = W.records(self, s, pmid, pub, mesh, pclass)
        ks = ROWIX.get((str(pmid), S6.canon(s)), ())
        hit = [k for k in ks if k in qkeys]
        for sfx, r, _names in outs:
            if not hit:
                break
            ok = isinstance(r, dict)
            x = (r.get("rsi10") if ok else getattr(r, "rsi10", None)) or {}
            LOG.append({"qkeys": hit, "unique": len(ks) == 1, "suffix": sfx or None,
                        "stmt_id": r["stmt_id"] if ok else None, "reason": None if ok else r.reason,
                        "fixes": x.get("fixes", []), "miss": x.get("miss", []),
                        "held": None if ok else getattr(r, "rsi10_held", None), "rsi10": x if ok else None,
                        "rsi6": r.get("rsi6") if ok else None})
        return outs
    return type("K" + W.__name__, (W,), {"records": records})


# ---------------------------------------------------------------- build
def build_chain(base):
    del LOG[:]
    ROWIX.clear()
    ix = collections.defaultdict(set)
    for q in S6.quarantine_rows(S6.RSI4_BUILD):
        ix[(str(q["pmid"]), S6.canon(q["statement"]))].add(S6.qkey(q))
    ROWIX.update({k: sorted(v) for k, v in ix.items()})
    known = {k for v in ROWIX.values() for k in v}
    missing = sorted({row for (q, _r, _s), t in TABLE.items() if q not in known for row in t["rows"]})
    if missing:
        sys.exit(f"rsi10_store: pair-list rows not in the RSI-4 build's quarantine: {missing[:5]}")
    out, mid_store, mid_runs, names_root, cap_dir = r4st.paths(base)
    for d in (mid_store, mid_runs):
        os.makedirs(d, exist_ok=True)
    pr_base = p3d_places.PlaceRules
    with r4s.patched(r3e_store, Builder5=keyed10(r3e_store.Builder5)), \
            r4s.patched(r3f_store, Builder6=keyed10(r3f_store.Builder6)), \
            r4s.patched(p3d_places, PlaceRules=lambda res2: R6.RulesExt(pr_base(res2))), R6.chain_scope():
        r4st.rv6.build_rsi3(r4st.rv6.Bridge.load(), out, mid_store, mid_runs, names_root, cap_dir)
    shape4 = os.path.join(base, "build-rsi4-shape")
    os.makedirs(shape4, exist_ok=True)
    with R6.chain_scope():
        r4st.compose(out, mid_store, shape4)
    return shape4


def raw_lines(path):
    with open(path, "rb") as f:
        b = f.read().replace(b"\r\n", b"\n")
    return [x + b"\n" for x in b.split(b"\n") if x]


def dumps(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def compose(shape4):
    """(new statement lines, P4-listed records, admitted stmt ids by LOG) in chain order."""
    old = [json.loads(x) for x in raw_lines(os.path.join(STORE_RSI9, "statements-b.jsonl"))]
    ids9 = {}
    for r in old:
        ids9.setdefault(r["stmt_id"], r["stmt_id"])
        c = (r.get("derivation") or {}).get("content_id")
        if c:
            ids9.setdefault(c, r["stmt_id"])
    quotes9 = {}
    for r in old:
        ev = r.get("evidence") or {}
        if ev.get("quote_sha256"):
            quotes9.setdefault((str(ev.get("pmid")), ev["quote_sha256"]), r["stmt_id"])
    lab = {}
    for x in LOG:
        if x["stmt_id"] and x["rsi10"]:
            lab.setdefault(x["stmt_id"], (x["rsi10"], x["rsi6"]))
    new, listed, seen = [], [], set()
    for r in r4s.read_jsonl(os.path.join(shape4, "statements-b.jsonl")):
        if r["stmt_id"] not in lab and not r.get("rsi10"):
            continue
        seen.add(r["stmt_id"])
        x10, x6 = lab.get(r["stmt_id"]) or (r.get("rsi10"), r.get("rsi6"))
        line = {k: v for k, v in r.items() if k not in STRIP}
        line["rsi10"] = dict(x10, rsi6_fixes=[{k: v for k, v in f.items() if k != "rule"}
                                              for f in ((x6 or r.get("rsi6") or {}).get("fixes") or [])])
        c = (r.get("derivation") or {}).get("content_id")
        hit = ids9.get(r["stmt_id"]) or (ids9.get(c) if c else None)
        ev = r.get("evidence") or {}
        qhit = quotes9.get((str(ev.get("pmid")), ev.get("quote_sha256")))
        if hit or qhit:
            listed.append({"stmt_id": r["stmt_id"], "match": "CONTENT" if hit else "QUOTE", "rsi9": hit or qhit,
                           "pairs": x10["pairs"]})
            continue
        if (r.get("panel") or {}).get("state") != "NOT_JUDGED":
            sys.exit(f"rsi10_store: {r['stmt_id']} panel.state is not NOT_JUDGED")
        new.append(line)
    absent = sorted(set(lab) - seen)
    return new, listed, absent


def ids_used(r):
    out = set()
    for k in ("subject", "object"):
        i = str((r.get(k) or {}).get("id") or "")
        if i:
            out.add(i)
            if i.startswith("var:"):
                out.update(x for x in i[4:].split("|")[:2] if x)
    ctx = r.get("context") or {}
    out.update(x for x in (ctx.get("region"), ctx.get("cell_population")) if x)
    return out


def entity_lines(new, shape4):
    old = {json.loads(x)["id"]: json.loads(x) for x in raw_lines(os.path.join(STORE_RSI9, "entities.jsonl"))}
    built = {e["id"]: e for e in r4s.read_jsonl(os.path.join(shape4, "entities.jsonl"))}
    want = sorted(set().union(*[ids_used(r) for r in new]) - set(old)) if new else []
    lines, labels = [], {i: e.get("label") for i, e in old.items()}
    for i in want:
        if i in ENT:
            lines.append((i, ENT[i]))
        elif not i.startswith("var:") and i in built:
            lines.append((i, built[i]))
        elif not i.startswith("var:"):
            sys.exit(f"rsi10_store: no entity line for {i}")
    labels.update({i: e["label"] for i, e in lines})
    for i in want:
        if i.startswith("var:"):
            ent, place, measure = i[4:].split("|")
            if not labels.get(ent) or not labels.get(place):
                sys.exit(f"rsi10_store: no label for a part of {i}")
            lines.append((i, {"entity": ent, "id": i, "kind": "VARIABLE", "measure": measure, "place": place,
                              "label": f"{labels[ent]} {measure.replace('_', ' ')} in {labels[place]}"}))
    lines.sort(key=lambda x: x[0])
    for i, e in lines:
        if not e.get("label") or "UBERON:" in e["label"] or "CL:" in e["label"]:
            sys.exit(f"rsi10_store: entity {i} has no readable label: {e.get('label')!r}")
    return [e for _i, e in lines]


def outcomes(new, listed, absent):
    """{(row key, row id): (state, reason, stmt ids)} for every pair-list row; a ':c<n>' row reads its copy's outputs."""
    ids_new = {r["stmt_id"] for r in new}
    p4 = {x["stmt_id"]: x["match"] for x in listed}
    by_q = collections.defaultdict(list)
    for x in LOG:
        for k in x["qkeys"]:
            by_q[k].append(x)
    res = {}
    for key0, t in sorted(TABLE.items()):
        for row in t["rows"]:
            res[(key0, row)] = outcome(t, key0, row, by_q, ids_new, p4, absent)
    return res


def outcome(t, key0, row, by_q, ids_new, p4, absent):
    """(state, reason, stmt ids) of one pair-list row, from the LOG outputs of its statement (and copy)."""
    q, role, slot = key0
    idx = row.split("/")[2]
    sfx = ":" + idx.split(":", 1)[1] if ":" in idx else ""
    if t["held"]:
        return ("HELD", t["held"], [])
    xs = [x for x in by_q.get(q, []) if (x["suffix"] or "").endswith(sfx)]
    mine = [x for x in xs if any(f["role"] == role and f["slot"] == slot for f in x["fixes"])]
    hx = [x for x in xs if x["held"] and x["held"].get("role") == role and x["held"].get("slot") == slot]
    sids = sorted({x["stmt_id"] for x in mine if x["stmt_id"]})
    if any(s in ids_new for s in sids):
        return ("ADMITTED", None, [s for s in sids if s in ids_new])
    if any(s in p4 for s in sids):
        return ("P4_LISTED", "P4_" + sorted(p4[s] for s in sids if s in p4)[0], sids)
    if sids:
        return ("HELD", "NOT_IN_SHAPE4" if set(sids) & set(absent) else "UNEXPLAINED", sids)
    if mine or hx:
        return ("HELD", sorted({x["reason"] for x in mine + hx if x["reason"]})[0], [])
    if not xs:
        return ("HELD", "NOT_SEEN", [])
    if not all(x["unique"] for x in xs):
        return ("HELD", "ROW_NOT_UNIQUE", [])
    if any(m["role"] == role and m["slot"] == slot for x in xs for m in x["miss"]):
        return ("HELD", "MENTION_MISMATCH", [])
    if any(x["stmt_id"] for x in xs):
        return ("HELD", "BUILT_WITHOUT_RSI10", [])
    return ("HELD", "NOT_REACHED:" + sorted({x["reason"] for x in xs if x["reason"]})[0], [])


def report(res, new, listed):
    held_by = collections.defaultdict(lambda: collections.defaultdict(list))
    adm = collections.defaultdict(lambda: collections.defaultdict(dict))
    p4 = collections.defaultdict(dict)
    for (key0, row), (state, reason, sids) in res.items():
        t = TABLE[key0]
        if state == "ADMITTED":
            adm[t["ruling"]][t["pair"]][row + "#" + t["slot"]] = sids
        elif state == "P4_LISTED":
            p4[t["pair"]][row + "#" + t["slot"]] = {"reason": reason, "stmt_ids": sids}
        else:
            held_by[reason][t["pair"]].append(row + "#" + t["slot"])
    detail = collections.defaultdict(dict)  # a build-time hold's own words: P5's dropped words, G2's ids, the measure
    for x in LOG:
        h = x["held"]
        if not h or x["reason"] is None:
            continue
        d = dict({k: v for k, v in h.items() if k not in ("role", "slot", "pair")}, reason=x["reason"],
                 statement_row=x["qkeys"][0], suffix=x["suffix"])
        for pair in sorted({h["pair"]} if h.get("pair") else {f["pair"] for f in x["fixes"]}):
            detail[pair][dumps(d)] = d
    by_ruling = {}
    for ru in sorted({t["ruling"] for t in TABLE.values()}):
        st = sorted({r["stmt_id"] for r in new if any(f["ruling"] == ru for f in r["rsi10"]["fixes"])})
        rows = sum(len(v) for v in adm.get(ru, {}).values())
        by_ruling[ru] = {"statements": len(st), "rows": rows, "pairs": sorted(adm.get(ru, {})),
                         "stmt_ids": st}
    return {"admitted_by_ruling": by_ruling,
            "admitted_rows": {ru: {p: dict(sorted(v.items())) for p, v in sorted(d.items())} for ru, d in sorted(adm.items())},
            "p4_listed": {p: dict(sorted(v.items())) for p, v in sorted(p4.items())},
            "held_by_rule": {k: {p: sorted(v) for p, v in sorted(d.items())} for k, d in sorted(held_by.items())},
            "held_detail": {p: [d[k] for k in sorted(d)] for p, d in sorted(detail.items())},
            "counts": {"table_rows": len(res), "admitted_rows": sum(1 for s, _r, _i in res.values() if s == "ADMITTED"),
                       "p4_listed_rows": sum(1 for s, _r, _i in res.values() if s == "P4_LISTED"),
                       "held_rows": sum(1 for s, _r, _i in res.values() if s == "HELD"),
                       "new_statements": len(new), "p4_listed_statements": len(listed)}}


def out_ok(path, root):
    p, r = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(root))
    if not (p == r or p.startswith(r + os.sep)):
        raise PermissionError("rsi10_store: not an RSI-10 output " + path)
    return path


def write(store, rsi9_name, new_lines):
    out_ok(store, store)
    os.makedirs(store, exist_ok=True)
    with open(out_ok(os.path.join(store, rsi9_name), store), "wb") as f:
        f.write(b"".join(raw_lines(os.path.join(STORE_RSI9, rsi9_name))))
        f.write("".join(dumps(x) + "\n" for x in new_lines).encode("utf-8"))


def build(base, store):
    A, _aj = R.audit("blocked-1")
    doc = admission_table(A)
    shape4 = build_chain(base)
    new, listed, absent = compose(shape4)
    ents = entity_lines(new, shape4)
    res = outcomes(new, listed, absent)
    rep = report(res, new, listed)
    write(store, "statements-b.jsonl", new)
    write(store, "entities.jsonl", ents)
    rep_inputs = {r4s.rel(p): r4s.sha_lf(p) for p in (os.path.join(STORE_RSI9, "statements-b.jsonl"),
                                                      os.path.join(STORE_RSI9, "entities.jsonl"), PAIRS)}
    rep_inputs.update({f"work/rsi4/build/{p}/work/quarantine.jsonl": r4s.sha_lf(
        os.path.join(S6.RSI4_BUILD, p, "work", "quarantine.jsonl")) for p in r4st.PARTS})
    man = {"schema": "mechmap/rsi10-store-manifest/v1", "version": VERSION, "rules_version": R.VERSION,
           "pairs_version": doc["version"], "brief": BRIEF + " §7 T2-1 (P2-P5; B13-B15: D-085 G1-G3, D-086)",
           "command": "py -B discovery/mechmap/tools/rsi10_store.py build", "label": LABEL, "inert": True,
           "build": "tools/rsi4_store.py's chain, unchanged, with Builder5/Builder6 wrapped by rsi6_rules.wrap and "
                    "rsi10_store.RSI10Mixin outermost, PlaceRules by RulesExt; store/rsi9's lines carried byte for byte",
           "rsi9_lines": RSI9_LINES, "id_grammar": ID_GRAMMAR, "p4_rule": P4_RULE, "choices": CHOICES,
           "g1": {"rule": "B13 G1: leftover words of each C1 COMPARTMENT / CELL_LINE mention after the line run, the "
                          "compartment words, their adjectives, the line's description (B13 table) and G1's generic list",
                  "description_table": G1_DESC, "rows": G1ROWS},
           "inputs_sha256": rep_inputs, "audit_pins": R.PINS,
           "tools_sha256": {f"tools/{t}": r4s.sha_lf(os.path.join(HERE, t)) for t in TOOLS},
           "chain_admitted_absent_from_shape4": absent, **rep}
    r4s.write_json(out_ok(os.path.join(store, "manifest.json"), store), man)
    return man, new, ents


def keys_of(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(k.lower())
            keys_of(v, out)
    elif isinstance(x, list):
        for v in x:
            keys_of(v, out)
    return out


def verify(store):
    """Errors of one built store: the rsi9 prefix, projection validation, labels and identity keys."""
    errs = []
    for n, k in RSI9_LINES.items():
        mine, base = raw_lines(os.path.join(store, n)), raw_lines(os.path.join(STORE_RSI9, n))
        if len(base) != k or mine[:k] != base:
            errs.append(f"{n}: the first {k} lines are not store/rsi9's")
    st = [json.loads(x) for x in raw_lines(os.path.join(store, "statements-b.jsonl"))[RSI9_LINES["statements-b.jsonl"]:]]
    en = {json.loads(x)["id"]: json.loads(x) for x in raw_lines(os.path.join(store, "entities.jsonl"))}
    if len({r["stmt_id"] for r in st}) != len(st):
        errs.append("duplicate new stmt_id")
    for r in st:
        e = V.check(r, projection=True)
        if e:
            errs.append(f"{r['stmt_id']} {e}")
        if (r.get("rsi10") or {}).get("label") != LABEL or (r.get("panel") or {}).get("state") != "NOT_JUDGED":
            errs.append(f"{r['stmt_id']} label or panel")
        for i in ids_used(r):
            if i not in en:
                errs.append(f"{r['stmt_id']} uses {i} with no entity line")
    for i, e in en.items():
        if i.startswith("cx:") and e.get("shape") not in ("GROUP", "COMPLEX", "COMBINATION", "GENOTYPE"):
            errs.append(f"{i} has no shape")
        if not e.get("label") or "UBERON:" in str(e["label"]) or "CL:" in str(e["label"]):
            errs.append(f"{i} label {e.get('label')!r}")
    with open(os.path.join(store, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    bad = (keys_of(st, set()) | keys_of(list(en.values()), set()) | keys_of(man, set())) & IDENTITY_KEYS
    if bad:
        errs.append(f"identity keys {sorted(bad)}")
    return errs


def show(man):
    for g in man["g1"]["rows"]:
        print("G1", g["pair"], g["context"], json.dumps(g["mention"], ensure_ascii=False), "lines", g["lines"],
              "leftover", g["leftover"], "->", g["verdict"])
    for k, d in man["held_by_rule"].items():
        print("HELD", k, json.dumps(d, ensure_ascii=False))
    for ru, d in man["admitted_by_ruling"].items():
        print("ADMITTED", ru, "statements", d["statements"], "rows", d["rows"], "pairs", d["pairs"])
    print("P4", json.dumps(man["p4_listed"], ensure_ascii=False))
    print("counts", json.dumps(man["counts"]), "absent", man["chain_admitted_absent_from_shape4"])


def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi10-check-")
    try:
        st = os.path.join(tmp, "rsi10")
        build(os.path.join(tmp, "chain"), st)
        bad = [r4s.rel(os.path.join(STORE_RSI10, n)) for n in STORE_FILES
               if not os.path.exists(os.path.join(STORE_RSI10, n))
               or r4s.sha_lf(os.path.join(st, n)) != r4s.sha_lf(os.path.join(STORE_RSI10, n))]
        errs = verify(STORE_RSI10) if not bad else []
        print("rsi10_store --check:", "identical" if not bad and not errs else "DIFFERENT " + ",".join(bad + errs))
        return 0 if not bad and not errs else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    with R6.rsi5_scope():
        _main()


def _main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] != ["build"]:
        sys.exit(__doc__)
    tmp = tempfile.mkdtemp(prefix="mm-rsi10-build-")
    try:
        man, _new, _ents = build(os.path.join(tmp, "chain"), STORE_RSI10)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    show(man)
    errs = verify(STORE_RSI10)
    if errs or man["chain_admitted_absent_from_shape4"] or "UNEXPLAINED" in man["held_by_rule"]:
        print("rsi10_store: STOP", errs[:10])
        sys.exit(4)


if __name__ == "__main__":
    main()
