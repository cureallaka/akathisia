"""rsi11_store_selftest.py — rsi11_store.py checked offline ($0; brief discovery/mechmap/HANDOFF-2026-10-25.md T2b,
D-217; the list is R11-S's design note work/rsi11/t2-design.md, its "Selftest" line).

  py -B discovery/mechmap/tools/rsi11_store_selftest.py

1. Repo pins (json only): rsi2_store's build preflight (its scope counts and pins, store/a3/rsi10, pool U) and the
   tool's (the 393 VALIDATION_M05 rows of work/rsi2/run1 chain10 and both quarantines' sha256, store/rsi2 against its
   manifest, the rule file's sha256 and scope); vocab-v3's eight quant relations; every input present; store/rsi2's
   projection premise: every line gives no code under validate_v3.check(line, projection=True).
2. a3_adopt_selftest.py's check-3 detector (its functions taken by ast, the module not imported) on both new files: the
   module-level hook before the first chain import and exactly one patch_chain call each, refused when the hook's
   variant or the patch_chain call is changed; this file calls no chain stage of the tool and runs every writer on a
   synthetic mm only; no chain stage ran and no P4-closed module is loaded.
3. Copies by AST: chain_modules == rsi2_store.chain_modules; key and GREEK == r3_resolve's (docstrings aside), and key
   on sample strings equal to r3_resolve's key compiled from its source.
4. The wrapper on a fake validate.check: M05, and only M05, dropped for route R3, each of the eight quant relations and
   quant None; other codes kept in order; any other route, relation or quant (absent, empty, partly filled) unchanged;
   m05_dropped on fake modules: swapped inside, restored after, refused when validate_v3.v2 is not validate.
5. The wrapper on the real modules: validate_v3.check reaches it (M05 dropped inside, kept outside); restored in
   finally, also on an error; validate_v3.check unchanged; nesting refused; the projection check refused inside.
6. F2_HOLD fixtures (ruling 4, D-214): CCPA-like held (containment, though a word is shared), DA-like admitted, no
   definition held, a definition without a long form held, AM251-like primary admitted, ACEA-like held, a label None
   held, two definitions of which one is not contained held, a PROTEIN abbreviation not tested, an end tested by its
   extraction kind; is_abbreviation, long_forms' window, contained's membership.
7. finish twice and compose on a synthetic mm in a temp folder outside the repo: run1 == run2 first; build.json's rows,
   listed, content_shared, identity and drops (new lines against 393, drops.extra); the label on every new line;
   no line with both blocks, no group_lines; compose: store/rsi2's bytes first, the
   F2_HOLD rows and lines, entity filtering, the manifest; refuses an existing store, run1 != run2 (a changed and an
   extra file), a changed input and a changed tool; compose_docs == the written store.
8. Refusals on synthetic variants: STOPS_RECORDED (a recorded stop, an identity difference, a logged output naming two
   rows, an IDENTITY_KEYS key in an entity line) and compose refusing it; a dangling entity id; a new line without
   its quote; block's and row_outcomes' stops.
9. The projection check (ruling 7) on fixtures made in-process from a store/rsi2 line (never written): base no code,
   each of the eight relations exactly [("M05", relation)], seven failing forms.
10. metrics and metrics --check on the synthetic mm (a fake M2 share): the counts, OK, DIFFERENT after a change, new
    only, a store file not its manifest's refused.
11. No IDENTITY_KEYS key in the dict literals of both files, nor in the synthetic build.json, new lines, manifest,
    store lines and metrics.json.
12. D-220: block keeps an RSI10_CANDIDATE rsi10 block of store/rsi2's rules_version (read from the base) beside the
    rsi11 block; another rules_version, another label, an rsi2 block beside it, and a base without exactly one rules
    version each a stop; finish and compose on a synthetic mm whose S-n3 carries the rsi10 block: admitted with both
    blocks, counted in build.json's both_blocks and the manifest, drops.extra listed; the scope rows on RSI-10's pair
    list not the rows that keep an rsi10 block: a stop.
13. D-222: the tool's entity_block on rsi10_store's stand-in: a GROUP id's line that is RSI-10's pair-list line, where
    the shape4 has the null placeholder and only a both-block line uses the id, accepted and listed (group_lines);
    the shape4's line not the placeholder (another value, another key), a line without an rsi10 block using the id,
    and a line that is not RSI-10's pair-list line each the one stop; finish and compose on a synthetic mm whose S-n3
    (both blocks) has the GROUP object: build.json's and the manifest's group_lines, the entity line in the store;
    compose refuses build.json group_lines that are not run1's entity lines.
14. D-228 (T2e): is_subunit on the name key; SUBUNIT_HOLD one-end fixtures ("alpha 1" on a PROTEIN end held,
    "alpha1-adrenoceptor" and "GABA-A alpha1" not held, "beta-2" held, a DRUG end named "alpha" not tested, an end
    tested by its extraction kind, PROTEIN_STATE as an entity kind only) and a line without mentions refused; finish
    and compose on a synthetic mm whose S-n4 (also F2-held) and S-n5 have a subunit object mention: the store, rows
    and counts by reason, the manifest's subunit_hold; compose --replace refused with no store, outside a git work
    tree (no HEAD manifest), when statements or entities differ from the manifest's sha256, when the manifest is not
    HEAD's and with an extra file (the store untouched each time), and accepted when all match (HEAD stood in for):
    a store composed without SUBUNIT_HOLD replaced by compose_docs' files; head_bytes against the repo's git (a
    never-edited tool file equal to HEAD's, an absent path None).
15. D-232 (T2f): object_entity and entity_kinds (store/rsi2's kind first, then the new entity lines); TARGET_SHAPE_HOLD
    one-line fixtures (TS-1 holds a DRUG, a SMALL_MOLECULE and a PROTEIN_STATE object, a var: of a CELL_POPULATION and
    an object with no entity line; keeps PROTEIN, FAMILY, GROUP and COMPLEX objects and an AGONIZES line on a var: of a
    PROTEIN; TS-2 holds a MODULATES_NEGATIVELY and a MODULATES_POSITIVELY line on a var: and keeps one on a PROTEIN;
    both on a MODULATES_* var: of a CELL_POPULATION); finish and compose on a synthetic mm whose S-n1 (AGONIZES) and
    S-n5 (MODULATES_NEGATIVELY) have a var: of a PROTEIN as object and S-n3 a PROTEIN_STATE: the store, rows and
    counts by reason, the manifest's target_shape_hold; metrics' TARGET_SHAPE_HOLD counts, a manifest composed
    before D-232 refused; metrics --replace refused with the files absent, outside a git work tree, a changed file
    and a HEAD that differs (the files untouched each time), accepted on HEAD's (HEAD stood in for), metrics --check
    OK after it; rule_errors on a rule file whose target_shape_hold kinds and relations differ (RULE_SHA stood in for).

Offline; a3's P1 hook and the no-network hook are installed first. Prints counts, ids and short mentions only; quote
text exists only in this file's synthetic fixtures (written to the temp folder) and, for check 9, in-process.
"""
import ast
import contextlib
import copy
import io
import json
import os
import re
import shutil
import sys
import tempfile
import traceback
import types
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: the P1 hook before any chain import (a3_adopt_selftest.py check 3)
P.install_no_network()
import rsi6_rules as R  # noqa: E402
import r3_store as rs  # noqa: E402
import r3_resolve as rr  # noqa: E402
import net  # noqa: E402

P.patch_chain("a3-1", R, rs, rr, net)  # this process's one patch_chain (D-166), before rsi2_store is imported
import rsi2_store as B  # noqa: E402
import rsi11_store as S  # noqa: E402
import rsi2_table as TB  # noqa: E402

OWN = os.path.basename(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "rsi11_store.py")
NOT_CALLED = ("build", "check", "chain", "chain_modules", "m2_share", "main")
WRITERS = ("finish", "compose", "compose_docs", "metrics", "metrics_doc")
QUANT8 = ("AGONIZES", "ANTAGONIZES", "BINDS", "INHIBITS_TRANSPORT", "INVERSE_AGONIZES", "MODULATES_NEGATIVELY",
          "MODULATES_POSITIVELY", "PARTIAL_AGONIZES")
M05 = S.M05_REASON
IDK = "na" + "me"  # an IDENTITY_KEYS key, spelled split so that check 11's dict-literal scan stays clean


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def put(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else B.jbytes(data))
    return p


def jl(rows):
    return b"".join((B.dumps(r) + "\n").encode("utf-8") for r in rows)


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return fn(*a, **kw), buf.getvalue()


def refused(fn, *a, **kw):
    """The Stop's text, or None when fn returned."""
    try:
        quiet(fn, *a, **kw)
    except S.Stop as e:
        return str(e)
    return None


def diffs(got, want):
    return [f"{k} {got.get(k)!r} (want {v!r})" for k, v in want.items() if got.get(k) != v]


def has(text, part):
    return isinstance(text, str) and part in text


# ---------------------------------------------------------------- AST helpers (checks 2, 3, 11)
def fn_node(path, name):
    for n in ast.parse(rd(path)).body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            b = n.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and \
                    isinstance(b[0].value.value, str):
                n.body = b[1:]
            return n
    return None


def fn_dump(path, name):
    """ast.dump of a module-level function without its docstring, or None."""
    n = fn_node(path, name)
    return None if n is None else ast.dump(n)


def const(path, name):
    for n in ast.parse(rd(path)).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
            return ast.literal_eval(n.value)
    return None


def adopt_detect():
    """a3_adopt_selftest.py's check-3 detector, its four functions and BASE taken by ast (the module is not imported)."""
    want = {"import_roots", "a3_pool_names", "calls", "detect"}
    keep = [n for n in ast.parse(rd(os.path.join(HERE, "a3_adopt_selftest.py"))).body
            if (isinstance(n, ast.FunctionDef) and n.name in want) or
            (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "BASE" for t in n.targets))]
    if len(keep) != 5:
        return None
    ns = {"ast": ast}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "a3_adopt_selftest.py (check 3)", "exec"), ns)
    return ns["detect"]


def tool_mods():
    """Module names under tools, top level only (.py stems and folder names)."""
    return {n[:-3] if n.endswith(".py") else n for n in os.listdir(HERE)
            if (n.endswith(".py") or os.path.isdir(os.path.join(HERE, n))) and not n.startswith(("__", "."))}


def call_name(n):
    f = n.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def patch_chain_calls(src):
    return sum(1 for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and call_name(n) == "patch_chain")


def mutated(src, what):
    """The source with every install_hook call's variant changed ("hook") or every patch_chain call renamed."""
    tree = ast.parse(src)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and call_name(n) == "install_hook" and what == "hook":
            n.args = [ast.Constant("a3-2")]
        elif isinstance(n, ast.Call) and call_name(n) == "patch_chain" and what == "patch_chain":
            if isinstance(n.func, ast.Attribute):
                n.func.attr = "patch_other"
            else:
                n.func.id = "patch_other"
    return ast.unparse(tree)


def forbidden_calls(src):
    """Calls of S./B. chain stages, and writers whose first argument is missing or an MM attribute (the repo); a
    function handed to quiet() or refused() counts as called with the arguments after it."""
    out = []
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n, ast.Call):
            continue
        f, args = n.func, n.args
        if isinstance(f, ast.Name) and f.id in ("quiet", "refused") and args and isinstance(args[0], ast.Attribute):
            f, args = args[0], args[1:]
        if not (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("S", "B")):
            continue
        if f.attr in NOT_CALLED:
            out.append(f"{f.value.id}.{f.attr} at line {n.lineno}")
        elif f.attr in WRITERS and (not args or (isinstance(args[0], ast.Attribute) and args[0].attr == "MM")):
            out.append(f"{f.value.id}.{f.attr} on the repo at line {n.lineno}")
    return out


def dict_keys(path):
    return {k.value.lower() for n in ast.walk(ast.parse(rd(path))) if isinstance(n, ast.Dict)
            for k in n.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}


# ---------------------------------------------------------------- the synthetic mm (checks 7, 8, 10, 11)
E1 = {"id": "chembl:CHEMBL1", "kind": "DRUG", "label": "SYNTHDRUG"}
E2 = {"id": "uniprot:P00001", "kind": "PROTEIN", "label": "SYNTHETIC RECEPTOR"}
EDA = {"id": "chembl:CHEMBL59", "kind": "SMALL_MOLECULE", "label": "DOPAMINE"}
ECPA = {"id": "chembl:CHEMBL9001", "kind": "DRUG", "label": "N6-CYCLOPENTYLADENOSINE"}
EAM = {"id": "chembl:CHEMBL9002", "kind": "DRUG", "label": "Am251"}
EADO = {"id": "chembl:CHEMBL9003", "kind": "DRUG", "label": "ADENOSINE"}
ECB1 = {"id": "uniprot:P00002", "kind": "PROTEIN", "label": "CANNABINOID RECEPTOR 1"}
EANA = {"id": "chembl:CHEMBL9004", "kind": "DRUG", "label": "ANANDAMIDE"}
NEW_ENTS = [EDA, ECPA, EAM, EADO, ECB1, EANA]
QT = {"S-n1": "Release of dopamine (DA) rose after the synthetic agonist.",
      "S-n2": "The agonist 2-chloro-N6-cyclopentyladenosine (CCPA) bound the receptor.",
      "S-n3": "AM251 blocked the synthetic receptor.",
      "S-n4": "NECA activated the synthetic receptor.",
      "S-n5": "CB1 was modulated by the synthetic compound.",
      "S-n6": "The agonist arachidonyl-2'-chloroethylamide (ACEA) was given.",
      "S-r0": "A synthetic reference line.", "S-l1": "A synthetic listed line.",
      "S-b1": "A synthetic base line.", "S-b2": "Another synthetic base line.", "S-b3": "A third synthetic base line."}
# (SUBJECT, OBJECT) mentions per new line; S-n1 has two mention lines
MENTIONS = {"S-n1": [("DA", "synthetic receptor"), ("dopamine", "SR")], "S-n2": [("CCPA", "A1R")],
            "S-n3": [("AM251", "SR")], "S-n4": [("NECA", "A2AR")], "S-n5": [("CB1", "SR")], "S-n6": [("ACEA", "CB1")]}
# D-228: in the subunit variant two more mention lines, each a bare Greek-letter subunit on the PROTEIN object
SUBUNIT_MENTIONS = {"S-n4": [("NECA", "alpha 1")], "S-n5": [("CB1", "beta-2")]}


def stmt(sid, rel, s, o, pmid, **kw):
    r = {"stmt_id": sid, "relation": rel, "sign": "+1", "quant": None, "subject": {"id": s["id"]},
         "object": {"id": o["id"]}, "evidence": {"pmid": pmid, "quote_sha256": B.sha(QT[sid].encode("utf-8"))},
         "extraction": {"route": "R3"}, "derivation": {"content_id": "C" + sid[1:]}, "panel": {"state": "NOT_JUDGED"}}
    r.update(kw)
    return r


def qrow(run, pmid, index, reason, rel=None, ks=None, ko=None, cause=None):
    q = {"run": run, "pmid": pmid, "index": index, "reason": reason,
         "statement": {"relation": rel, "subject": {"kind": ks}, "object": {"kind": ko}}}
    if cause:
        q["cause"] = cause
    return q


B1 = stmt("S-b1", "ACTIVATES", E1, E2, "100")
B2 = stmt("S-b2", "ACTIVATES", E1, E2, "200", rsi2={"label": "RSI2_CANDIDATE"})
R0 = stmt("S-r0", "ACTIVATES", E1, E2, "300", rsi4={"k": 0})
L1 = stmt("S-l1", "BINDS", E1, E2, "440")
N1 = stmt("S-n1", "AGONIZES", EDA, E2, "400", rsi4={"k": 1}, rsi6={"fixes": []})
N2 = stmt("S-n2", "ANTAGONIZES", ECPA, E2, "410")
N3 = stmt("S-n3", "PARTIAL_AGONIZES", EAM, E2, "420")
N4 = stmt("S-n4", "PARTIAL_AGONIZES", EADO, E2, "420")
N5 = stmt("S-n5", "MODULATES_NEGATIVELY", ECB1, E2, "450", derivation={"content_id": "C-b1"})  # B1's: content_shared
N6 = stmt("S-n6", "AGONIZES", EANA, ECB1, "460")
# D-220: an RSI-10 candidate block in store/rsi2's shape; in the rsi10 variants B3 carries it in the base, S-n3 as new
RSI10 = {"fixes": ["C2"], "label": S.LABEL10, "pairs": [], "row": "SYN10:1", "rules_version": "rsi10-rules/vS",
         "version": "rsi10-store/vS"}
B3 = stmt("S-b3", "ACTIVATES", E1, E2, "210", rsi10=RSI10)
RSI10_VARIANTS = ("rsi10", "rsi10pairs", "group")
# D-222: a GROUP id's line as RSI-10's pair list gives it (rsi10_store.ENT), and the chain's shape4 placeholder for it;
# in the group variant S-n3 (the both-block line) has it as its object
G = "cx:GROUP:uniprot:P00011+uniprot:P00012"
EG = {"id": G, "kind": "GROUP", "label": "GROUP{SR1, SR2}", "members": ["uniprot:P00011", "uniprot:P00012"],
      "shape": "GROUP"}
PH = {"id": G, "kind": None, "label": None}
GROUP_LINES = [{"id": G, "kind": "GROUP", "label": "GROUP{SR1, SR2}"}]
# D-232: in the target variant S-n1 (AGONIZES) and S-n5 (MODULATES_NEGATIVELY) have a var: of E2 as their object and S-n3
# a PROTEIN_STATE; both entity lines are the shape4's (as the build's VARIABLE lines are)
VE2 = {"id": "var:" + E2["id"] + "|synthetic place|activity", "kind": "VARIABLE", "label": "SYNTHETIC RECEPTOR ACTIVITY"}
EPS = {"id": "ps:SYNTHETIC_STATE", "kind": "PROTEIN_STATE", "label": "SYNTHETIC RECEPTOR STATE"}
TARGET_OBJ = {"S-n1": VE2, "S-n3": EPS, "S-n5": VE2}
SHAPE_REF, SHAPE_NEW = [R0, L1], [R0, N1, L1, N2, N3, N4, N5, N6]
QA, QB, QL, QC, QD, QF, QG = "P3A:400:0", "P3A:410:1", "P3A:440:0", "P3C:420:0", "P3E:430:2", "P5N:450:3", "P5N:460:0"
ROW_OF = {"S-n1": QA, "S-n2": QB, "S-n3": QC, "S-n4": QC, "S-n5": QF, "S-n6": QG}
QREF = {"r3e": [qrow("P3A", "400", 0, M05, "AGONIZES", "SMALL_MOLECULE", "PROTEIN"),
                qrow("P3A", "410", 1, M05, "ANTAGONIZES", "DRUG", "PROTEIN"),
                qrow("P3A", "440", 0, M05, "BINDS", "DRUG", "PROTEIN"),
                qrow("P3A", "500", 2, "UNMAPPED_READOUT", cause="NO_PHRASE"),
                qrow("P3C", "420", 0, M05, "PARTIAL_AGONIZES", "DRUG", "PROTEIN"),
                qrow("P3E", "430", 2, M05, "AGONIZES", "DRUG", "PROTEIN")],
        "r3f": [qrow("P5N", "450", 3, M05, "MODULATES_NEGATIVELY", "PROTEIN", "PROTEIN"),
                qrow("P5N", "460", 0, M05, "AGONIZES", "DRUG", "PROTEIN"),
                qrow("P5N", "470", 1, "UNRESOLVED")]}
QNEW = {"r3e": [qrow("P3A", "500", 2, "UNMAPPED_READOUT", cause="NO_PHRASE"),
                qrow("P3E", "430", 2, "UNRESOLVED", "AGONIZES", "DRUG", "PROTEIN")],
        "r3f": [qrow("P5N", "470", 1, "UNRESOLVED")]}
PART_OF = {"S-n1": "r3e", "S-n2": "r3e", "S-n3": "r3e", "S-n4": "r3e", "S-n5": "r3f", "S-n6": "r3f",
           "S-r0": "r3e", "S-l1": "r3e"}


def log_entry(q, sid, suffix="a", reason=None, qkeys=None):
    return {"qkeys": qkeys or [q], "unique": True, "suffix": suffix if sid else None, "stmt_id": sid, "reason": reason}


LOG = [log_entry(QA, "S-n1"), log_entry(QB, "S-n2"), log_entry(QL, "S-l1"), log_entry(QC, "S-n3"),
       log_entry(QC, "S-n4", "b"), log_entry(QD, None, reason="UNRESOLVED"), log_entry(QF, "S-n5"),
       log_entry(QG, "S-n6")]
DROPS = [{"stmt_id": s, "relation": r, "kept": []} for s, r in (
    ("S-n1", "AGONIZES"), ("S-n2", "ANTAGONIZES"), ("S-l1", "BINDS"), ("S-n3", "PARTIAL_AGONIZES"),
    ("S-n4", "PARTIAL_AGONIZES"), ("S-n5", "MODULATES_NEGATIVELY"), ("S-n6", "AGONIZES"))] + \
    [{"stmt_id": "S-d1", "relation": "AGONIZES", "kept": ["M04"]}]
VARIANTS = ("stop", "ident", "multi", "idkey", "dangling", "noquote")


def ids_used(r):
    return {r["subject"]["id"], r["object"]["id"]}


def make_entity_fn(skip=()):
    def entity_fn(lines, shape4):
        """rsi10_store.entity_lines' stand-in: the shape4 line of each id a block line uses that store/rsi2 lacks."""
        have, out = {E1["id"], E2["id"]}, []
        built = {i: e for i, (_b, e) in B.entity_rows(os.path.join(shape4, "entities.jsonl")).items()}
        for x in lines:
            for i in sorted(ids_used(x) - have):
                have.add(i)
                if i not in skip:
                    out.append(built[i])
        return out, [], []
    return entity_fn


def fake_t(ent, give=None):
    """rsi10_store's stand-in for S.entity_block (check 13, the group variant): STORE_RSI9, ENT, ids_used and
    entity_lines as rsi10_store.py:467-493 (ENT's line first, else the shape4's line; give overrides an id's line)."""
    t = types.SimpleNamespace(STORE_RSI9="synthetic-unpatched", ENT=ent, ids_used=ids_used)

    def entity_lines(new, shape4):
        old = set(B.entity_rows(os.path.join(t.STORE_RSI9, "entities.jsonl")))
        built = {i: e for i, (_b, e) in B.entity_rows(os.path.join(shape4, "entities.jsonl")).items()}
        want = sorted(set().union(*[t.ids_used(r) for r in new]) - old)
        return [(give or {}).get(i) or t.ENT.get(i) or built[i] for i in want]
    t.entity_lines = entity_lines
    return t


def qcounts(quar):
    return {"parts": {part: {"quarantined": S.M.cnt(q["reason"] for q in qs), "quarantined_total": len(qs),
                             "unmapped_readouts_by_cause": S.M.cnt(q["cause"] for q in qs if q.get("cause"))}
                      for part, qs in quar.items()}}


def write_c10(c10, quar, shape, ents, work=None):
    for part in S.PARTS:
        put(c10, f"build/{part}/work/quarantine.jsonl", jl(quar[part]))
    put(c10, f"{S.SHAPE4}/statements-b.jsonl", jl(shape))
    put(c10, f"{S.SHAPE4}/entities.jsonl", jl(ents))
    put(c10, f"{S.SHAPE4}/quarantine-counts.json", qcounts(quar))
    for part in S.PARTS if work is not None else ():
        put(c10, f"build/{part}/work/statements.jsonl", jl([x for x in work["statements"] if PART_OF[x["stmt_id"]] == part]))
        put(c10, f"build/{part}/work/mentions.jsonl", jl([x for x in work["mentions"] if PART_OF[x["stmt_id"]] == part]))


def work_files(variant):
    sts = [{"stmt_id": r["stmt_id"], "evidence": {"quote": QT[r["stmt_id"]]}} for r in SHAPE_NEW
           if not (variant == "noquote" and r["stmt_id"] == "S-n1")]
    more = SUBUNIT_MENTIONS if variant == "subunit" else {}
    mts = [{"names": {"SUBJECT": s, "OBJECT": o}, "pmid": "0", "stmt_id": sid}
           for sid, pairs in MENTIONS.items() for s, o in pairs + more.get(sid, [])]
    return {"statements": sts, "mentions": mts}


def run_finish(mm, k, variant=None):
    scope = S.m05_rows(mm)
    log = [dict(x) for x in LOG] + ([log_entry(QA, "S-n1", "z", qkeys=[QA, QB])] if variant == "multi" else [])
    stops = ["synthetic stop"] if variant == "stop" and k == 2 else []
    efn = make_entity_fn({EDA["id"]} if variant == "dangling" else ())
    if variant == "group":  # D-222: the tool's own entity step on rsi10_store's stand-in
        efn = lambda ls, d: S.entity_block(fake_t({G: EG}), mm, ls, d)  # noqa: E731
    checks = {"synthetic": True}
    if variant in RSI10_VARIANTS:  # build's checks.on_rsi10_pairs: S-n3's row, or (rsi10pairs) another row
        checks["on_rsi10_pairs"] = [QA] if variant == "rsi10pairs" else [QC]
    return quiet(S.finish, mm, S.run_dir(mm, k), scope, {"rsi2": {"synthetic": True}, "rsi11": S.m05_counts(scope)},
                 log, [dict(d) for d in DROPS], ids_used, efn, stops,
                 {"checks": checks, "p4_closed": "synthetic: no chain ran"})


def make_mm(root, variant=None):
    """A synthetic mechmap root: every input (placeholders where the tool only hashes), pool U, the rule file's
    bytes, store/rsi2 with its manifest, rsi2 run1 chain10 (the reference) and run1 and run2 finished from the same
    chain10 files."""
    mm = os.path.join(root, "mm" if variant is None else f"mm-{variant}")
    for r in S.INPUTS:
        put(mm, r, {"synthetic": r})
    pool_b = B.jbytes({"drugs": ["synthetic"]})
    put(mm, "registry/drug-universe-v1.json", pool_b)
    put(mm, "store/a3/manifest.json", {"pool": {"drugs": 1, "file": "registry/drug-universe-v1.json",
                                                "sha256": B.sha(pool_b)}})
    put(mm, S.RULE_FILE, B.read_bytes(S.path(S.MM, "rule")))
    v10 = variant in RSI10_VARIANTS
    base = {"statements-b.jsonl": jl([B1, B2] + ([B3] if v10 else [])), "entities.jsonl": jl([E1, E2])}
    for n, b in base.items():
        put(mm, f"store/rsi2/{n}", b)
    put(mm, "store/rsi2/manifest.json", dict(S.BASE, counts={"rsi2": S.BASE["counts"]}, files=[
        {"file": n, "bytes": len(b), "lines": sum(1 for x in b.split(b"\n") if x), "sha256": B.sha(b)}
        for n, b in base.items()]))
    write_c10(S.path(mm, "ref"), QREF, SHAPE_REF, [E1, E2])
    quar = dict(QNEW, r3f=QNEW["r3f"] + [qrow("P5N", "480", 0, "UNRESOLVED")]) if variant == "ident" else QNEW
    ents = [E1, E2] + ([dict(EDA, **{IDK: "synthetic"})] + NEW_ENTS[1:] if variant == "idkey" else NEW_ENTS) + \
        ([PH] if variant == "group" else []) + ([VE2, EPS] if variant == "target" else [])
    n3 = dict(N3, **{S.BLOCK10: RSI10}, **({"object": {"id": G}} if variant == "group" else {}))
    shape = [n3 if v10 and r is N3 else r for r in SHAPE_NEW]
    if variant == "target":
        shape = [dict(r, object={"id": TARGET_OBJ[r["stmt_id"]]["id"]}) if r["stmt_id"] in TARGET_OBJ else r
                 for r in shape]
    runs = []
    for k in (1, 2):
        write_c10(os.path.join(S.run_dir(mm, k), "chain10"), quar, shape, ents, work_files(variant))
        runs.append(run_finish(mm, k, variant))
    return mm, runs


def build_doc(mm, k):
    return json.loads(rd(os.path.join(S.run_dir(mm, k), S.BLOCK_KEY, "build.json")))


def fake_share(rows):
    return {"statements": len(rows), "by_grade": {"EXACT": len(rows)}, "exact_share": 1.0 if rows else None,
            "exact_or_family_share": 1.0 if rows else None}


# ---------------------------------------------------------------- fixtures from a store/rsi2 line (checks 5, 9)
def fixture(t, sid, rel=None, sign=None, route=None, quant=None, blk=True, drop_quant=False):
    """A copy of the store/rsi2 line t (in-process only, never written)."""
    x = copy.deepcopy(t)
    x["stmt_id"] = sid
    if rel:
        x["relation"] = rel
    if sign:
        x["sign"] = sign
    if route:
        x["extraction"]["route"] = route
    x["quant"] = quant
    if drop_quant:
        del x["quant"]
    if blk is True:
        x[S.BLOCK_KEY] = {"label": S.LABEL, "quant_status": S.QUANT_STATUS, "rule": S.RULE, "row": "SYN:1:0"}
    elif blk is not None:
        x[S.BLOCK_KEY] = blk
    return x


def sign_of(rel):
    return S.V3.VOCAB["relations"][rel]["sign"]


def codes(x):
    return [tuple(e) for e in S.V3.check(x, projection=True)]


@contextlib.contextmanager
def entered(v, v3, drops=None, state=None):
    with S.m05_dropped(v, v3, [] if drops is None else drops, {} if state is None else state):
        yield


def enter(v, v3):
    with entered(v, v3):
        pass


# ---------------------------------------------------------------- the checks
def check1(ctx):
    _scope2, c2, q2 = B.scope_counts(S.MM)
    errs = [f"rsi2 {e}" for e in B.pin_errors(c2, q2) + B.base_verified(S.MM)]
    errs += [] if B.sha_lf(B.path(S.MM, "pool")) == B.POOL_SHA else ["pool U sha256"]
    scope = S.m05_rows(S.MM)
    c, errs11 = S.pin_errors(S.MM, scope)
    errs += errs11
    errs += [] if S.QUANT_V3 == QUANT8 and set(S.PINS["by_relation"]) <= set(S.QUANT_V3) else \
        [f"vocab-v3 quant relations {S.QUANT_V3}"]
    errs += [f"input absent {r}" for r in S.INPUTS if not os.path.isfile(os.path.join(S.MM, *r.split("/")))]
    errs += [] if len(S.inputs_sha256(S.MM)) == len(set(S.INPUTS)) else ["inputs_sha256"]
    lines = [json.loads(x) for x in B.raw_lines(S.path(S.MM, "base", "statements-b.jsonl"))]
    pc, bad = S.projection_check(lines)
    errs += diffs(pc, {"base_lines": S.BASE["counts"]["statements"], "new_lines": 0, "failing": 0})
    t = [r for r in lines if str(r.get("sign")) == "+1" and r.get("relation") not in S.QUANT_V3 and
         S.BLOCK_KEY not in r and (r.get("extraction") or {}).get("route") == S.ROUTE]
    ctx["template"] = copy.deepcopy(t[0]) if t else None
    errs += [] if t else ["no store/rsi2 line to make fixtures from"]
    return errs, (f"repo pins: rsi2 rows {c2.get('rows')}, base and pool U verified; rsi11 rows {c['rows']}, qkeys "
                  f"{c['qkeys']} {c['by_part']} {c['by_run']}; quarantines' sha256, store/rsi2 == its manifest, rule "
                  f"file sha256 and scope; {len(S.QUANT_V3)} quant relations; {len(S.INPUTS)} inputs present; "
                  f"store/rsi2 projection: {pc['base_lines']} lines no code, failing {pc['failing']}")


def check2(ctx):
    detect = adopt_detect()
    if detect is None:
        return ["a3_adopt_selftest.py's check-3 detector not found by ast"], "detector"
    mods, errs = tool_mods(), []
    for name in ("rsi11_store.py", OWN):
        src = rd(os.path.join(HERE, name))
        why, chain = detect(src, mods)
        errs += [f"{name}: {why or 'no chain import seen'}"] if why or not chain else []
        n = patch_chain_calls(src)
        errs += [] if n == 1 else [f"{name}: {n} patch_chain calls"]
        for what in ("hook", "patch_chain"):
            why2, _ = detect(mutated(src, what), mods)
            errs += [] if why2 else [f"{name}: not refused with the {what} changed"]
    bad = forbidden_calls(rd(os.path.join(HERE, OWN)))
    errs += [f"this file calls {bad[:4]}"] if bad else []
    errs += [] if not B._CHAIN else ["a chain stage ran (rsi2_store._CHAIN is set)"]
    loaded = S.A3.closed_modules_loaded()
    errs += [f"P4-closed modules loaded {loaded}"] if loaded else []
    return errs, (f"check-3 detector: rsi11_store.py and {OWN} each hook first, one patch_chain call, refused with the "
                  f"hook's variant or patch_chain changed; this file calls none of S./B.{'/'.join(NOT_CALLED)} and "
                  f"runs {'/'.join(WRITERS)} on a synthetic mm only; no chain stage ran; no P4-closed module loaded")


def check3(ctx):
    rpath = os.path.join(HERE, "r3_resolve.py")
    errs = []
    a, b = fn_dump(TOOL, "chain_modules"), fn_dump(os.path.join(HERE, "rsi2_store.py"), "chain_modules")
    errs += [] if a and a == b else ["chain_modules != rsi2_store.chain_modules (ast)"]
    a, b = fn_dump(TOOL, "key"), fn_dump(rpath, "key")
    errs += [] if a and a == b else ["key != r3_resolve.key (ast, docstrings aside)"]
    g1, g2 = const(TOOL, "GREEK"), const(rpath, "GREEK")
    errs += [] if g1 and g1 == g2 == S.GREEK else ["GREEK != r3_resolve.GREEK"]
    ns = {"re": re, "unicodedata": unicodedata, "GREEK": g2}
    exec(compile(ast.Module(body=[fn_node(rpath, "key")], type_ignores=[]), "r3_resolve.py (key)", "exec"), ns)
    want = {"D2-receptor": "d2 receptor", "α2A-adrenoceptor": "alpha2a adrenoceptor", "  MK   801 ": "mk 801",
            "ΔFosB": "deltafosb", None: "", "N6–cyclopentyl": "n6 cyclopentyl",
            "µ-opioid": "mu opioid", "ＡＭ２５１": "am251", "Am251": "am251"}
    got = {k: S.key(k) for k in want}
    errs += [f"key({k!r}) {v!r}" for k, v in got.items() if v != want[k] or v != ns["key"](k)]
    return errs, (f"chain_modules == rsi2_store's; key and GREEK ({len(S.GREEK)} letters) == r3_resolve's by ast; key "
                  f"on {len(want)} samples == r3_resolve's key compiled from its source")


def check4(ctx):
    seen = []

    def orig(s, projection=False):
        seen.append(projection)
        return list(s["_codes"])
    drops = []
    w = S.quantless(orig, drops)
    errs = [] if w.rsi11_wrapped is orig else ["the wrapper does not carry rsi11_wrapped = orig"]
    three = lambda rel: [("M04", "x"), ("M05", rel), ("M17", "y")]  # noqa: E731

    def rec(rel, route="R3", quant=None, nq=False, cs=None):
        r = {"stmt_id": f"S-{rel}-{route}", "relation": rel, "extraction": {"route": route} if route else {},
             "_codes": three(rel) if cs is None else cs}
        if not nq:
            r["quant"] = quant
        return r
    for rel in S.QUANT_V3:
        got = w(rec(rel), True)
        errs += [] if got == [("M04", "x"), ("M17", "y")] else [f"{rel}: {got}"]
    other = sorted(r for r, v in S.V3.VOCAB["relations"].items() if not v.get("quant"))[0]
    keep = {"route R1": rec("AGONIZES", "R1"), "no route": rec("AGONIZES", None), f"relation {other}": rec(other),
            "quant {}": rec("AGONIZES", quant={}), "quant partly filled": rec("AGONIZES", quant={"measure": "Ki"}),
            "quant filled": rec("AGONIZES", quant={"measure": "Ki", "value": 1, "unit": "nM"}),
            "quant absent": rec("AGONIZES", nq=True)}
    for what, r in keep.items():
        got = w(r)
        errs += [] if got == r["_codes"] else [f"{what}: {got}"]
    got = w(rec("BINDS", cs=[("M04", "x")]))
    errs += [] if got == [("M04", "x")] else [f"no M05: {got}"]
    got = w(rec("BINDS", cs=[("M05", "BINDS")]))
    errs += [] if got == [] else [f"M05 only: {got}"]
    errs += [] if len(drops) == len(S.QUANT_V3) + 1 and drops[0] == {
        "stmt_id": f"S-{S.QUANT_V3[0]}-R3", "relation": S.QUANT_V3[0], "kept": ["M04", "M17"]} and \
        drops[-1]["kept"] == [] else [f"drops {len(drops)}"]
    errs += [] if seen[:len(S.QUANT_V3)] == [True] * len(S.QUANT_V3) and seen[len(S.QUANT_V3)] is False else \
        ["projection not passed through"]
    v = types.SimpleNamespace(check=orig)
    v3 = types.SimpleNamespace(v2=v, check=lambda s, projection=False: v.check(s, projection))
    d2, st = [], {}
    with entered(v, v3, d2, st):
        inside = (v.check is not orig, getattr(v.check, "rsi11_wrapped", None) is orig, v3.check(rec("BINDS")))
    errs += [] if inside == (True, True, [("M04", "x"), ("M17", "y")]) else [f"fake modules inside {inside[:2]}"]
    errs += [] if v.check is orig and st == {"restored": True, "v3_unchanged": True} and len(d2) == 1 else \
        [f"fake modules after {st}"]
    why = refused(enter, v, types.SimpleNamespace(v2=types.SimpleNamespace(), check=v3.check))
    errs += [] if has(why, "validate_v3.v2 is not") and v.check is orig else [f"v2 not v: {why}"]
    return errs, (f"quantless on a fake check: M05 dropped for R3 x {len(S.QUANT_V3)} quant relations x quant None, "
                  f"other codes kept in order; {len(keep)} out-of-scope forms and a list without M05 unchanged; "
                  f"{len(drops)} drops recorded; m05_dropped on fake modules swaps, restores, refuses v2 != v")


def check5(ctx):
    t = ctx.get("template")
    if t is None:
        return ["no template line (check 1)"], "real modules"
    V, V3 = S.V, S.V3
    orig, v3c = V.check, V3.check
    errs = diffs({"validate": V is sys.modules.get("validate"), "validate_v3": V3 is sys.modules.get("validate_v3"),
                  "v2": V3.v2 is V, "unwrapped": getattr(orig, "rsi11_wrapped", None) is None,
                  "r3_store": getattr(rs, "validate_v3", None) is V3},
                 {"validate": True, "validate_v3": True, "v2": True, "unwrapped": True, "r3_store": True})
    cases = {"in scope": fixture(t, "S-w1", "AGONIZES", "+1"), "in scope + M03": fixture(t, "S-w2", "AGONIZES", "-1"),
             "route R1": fixture(t, "S-w3", "AGONIZES", "+1", route="R1"),
             "quant partly filled": fixture(t, "S-w4", "AGONIZES", "+1", quant={"measure": "Ki"}),
             "quant absent": fixture(t, "S-w5", "AGONIZES", "+1", drop_quant=True)}
    out = {k: codes(x) for k, x in cases.items()}
    errs += [f"outside {k}: no M05 {v}" for k, v in out.items() if ("M05", "AGONIZES") not in v]
    drops, st = [], {}
    with entered(V, V3, drops, st):
        ins = {k: codes(x) for k, x in cases.items()}
        nested = refused(enter, V, V3)
        still = getattr(V.check, "rsi11_wrapped", None) is orig
        pc = refused(S.projection_check, [cases["in scope"]])
    want = {k: [e for e in v if e[0] != "M05"] if k.startswith("in scope") else v for k, v in out.items()}
    errs += [f"inside {k}: {ins[k]} (want {want[k]})" for k in cases if ins[k] != want[k]]
    errs += [] if has(nested, "already wrapped") and still else [f"nesting: {nested}"]
    errs += [] if has(pc, "wrapped") else [f"projection check inside: {pc}"]
    errs += [] if V.check is orig and V3.check is v3c and st == {"restored": True, "v3_unchanged": True} else \
        [f"after: {st}"]
    errs += [] if drops == [{"stmt_id": "S-w1", "relation": "AGONIZES", "kept": []},
                            {"stmt_id": "S-w2", "relation": "AGONIZES", "kept": ["M03"]}] else [f"drops {len(drops)}"]
    st2 = {}
    try:
        with entered(V, V3, [], st2):
            raise ValueError("synthetic error")
    except ValueError:
        pass
    errs += [] if V.check is orig and V3.check is v3c and st2 == {"restored": True, "v3_unchanged": True} else \
        [f"on an error: {st2}"]
    return errs, (f"real modules: validate_v3.check reaches the wrapper (M05 dropped for {sum(1 for k in cases if k.startswith('in scope'))} "
                  f"in-scope fixtures, {len(cases) - 2} others unchanged, M03 kept); restored after and on an error; "
                  f"validate_v3.check unchanged; nesting refused; projection check refused inside; r3_store's "
                  f"validate_v3 is this process's")


def check6(ctx):
    errs = []
    abbr = {"DA": True, "MP-10": True, "MK801": True, "AM251": True, "5-HT": True, "GABA": True, "A": False,
            "ABCDEF": False, "Da": False, "A B": False, "ab": False, "dopamine": False, None: False}
    errs += [f"is_abbreviation({k!r})" for k, v in abbr.items() if S.is_abbreviation(k) != v]
    lf = {("DA", "dopamine in the rat striatum (DA)"): [None],
          ("DA", "dopamine in rat striatum (DA)"): ["dopamine in rat striatum"],
          ("DA", "Release of dopamine (DA) rose"): ["dopamine"],
          ("CCPA", "The agonist 2-chloro-N6-cyclopentyladenosine (CCPA) bound"): ["2-chloro-N6-cyclopentyladenosine"],
          ("ACEA", "The agonist arachidonyl-2'-chloroethylamide (ACEA) was"): ["arachidonyl-2'-chloroethylamide"],
          ("QP", "the compound (QP) was given"): [None], ("NECA", "NECA activated it"): [],
          ("DA", "dopamine (DA) and the agent (DA)"): ["dopamine", "(DA) and the agent"]}
    errs += [f"long_forms{k}: {S.long_forms(*k)}" for k, v in lf.items() if S.long_forms(*k) != v]
    cont = {("dopamine", "DOPAMINE"): True, ("dopamine", "DOPAMINERGIC"): False,
            ("2-chloro-N6-cyclopentyladenosine", "N6-CYCLOPENTYLADENOSINE"): False,
            ("2-chloro-N6-cyclopentyladenosine", "2-CHLORO-N6-CYCLOPENTYLADENOSINE"): True,
            ("of 5 (5)", "OF 5"): False, ("dopamine", None): False}
    errs += [f"contained{k}" for k, v in cont.items() if S.contained(*k) != v]

    def one(mention, label, quote, kind="DRUG", xkind="DRUG", end="subject"):
        role = "SUBJECT" if end == "subject" else "OBJECT"
        e = {"id": "chembl:CHEMBL7", "kind": kind, "label": label}
        p = {"id": "uniprot:P00009", "kind": "PROTEIN", "label": "SYNTHETIC RECEPTOR"}
        r = {"stmt_id": "S-f", S.BLOCK_KEY: {"row": "SYN:2:0"}, end: {"id": e["id"]},
             ("object" if end == "subject" else "subject"): {"id": p["id"]}}
        other = "OBJECT" if role == "SUBJECT" else "SUBJECT"
        xk = {end: xkind, "object" if end == "subject" else "subject": "PROTEIN"}
        return S.f2_ends(r, quote, {role: {mention}, other: {"SR"}}, {e["id"]: e, p["id"]: p}, xk)
    cases = {  # what: (ends, held, primary, definitions, long_forms, contained) of the one abbreviation end
        "CCPA-like held": (one("CCPA", "N6-CYCLOPENTYLADENOSINE", QT["S-n2"]), True, False, 1, 1, 0),
        "DA-like admitted": (one("DA", "DOPAMINE", "The drug raised the release of dopamine (DA) here.",
                                 "SMALL_MOLECULE", "SMALL_MOLECULE", "object"), False, False, 1, 1, 1),
        "no definition held": (one("NECA", "ADENOSINE", QT["S-n4"]), True, False, 0, 0, 0),
        "definition without a long form held": (one("QP", "QUINPIROLE", "the compound (QP) was given"),
                                                True, False, 1, 0, 0),
        "AM251-like primary admitted": (one("AM251", "Am251", QT["S-n3"]), False, True, 0, 0, 0),
        "ACEA-like held": (one("ACEA", "ANANDAMIDE", QT["S-n6"]), True, False, 1, 1, 0),
        "label None held": (one("TTX", None, "tetrodotoxin (TTX) was given"), True, False, 1, 1, 0),
        "one of two definitions not contained, held": (one("DA", "DOPAMINE", "dopamine (DA) and the agent (DA)"),
                                                       True, False, 2, 2, 1),
        "tested by its extraction kind": (one("MK801", "GLUTAMATE RECEPTOR", "MK801 blocked it", "PROTEIN"),
                                          True, False, 0, 0, 0)}
    for what, (ends, held, primary, nd, nl, nc) in cases.items():
        got = [(x["held"], x["primary"], x["definitions"], x["long_forms"], x["contained"]) for x in ends]
        errs += [] if got == [(held, primary, nd, nl, nc)] else [f"{what}: {got}"]
    prot = one("CB1", "CANNABINOID RECEPTOR 1", "the receptor (CB1) here", "PROTEIN", "PROTEIN")
    errs += [] if prot == [] else [f"PROTEIN abbreviation tested: {len(prot)} ends"]
    x = cases["CCPA-like held"][0]
    errs += [] if x and {k for k in x[0]} == {"stmt_id", "row", "end", "kinds", "mention", "id", "label", "primary",
                                              "definitions", "long_forms", "contained", "held"} and \
        x[0]["kinds"] == {"entity": "DRUG", "extraction": "DRUG"} and x[0]["row"] == "SYN:2:0" else ["end record keys"]
    return errs, (f"F2_HOLD: {len(abbr)} is_abbreviation, {len(lf)} long_forms, {len(cont)} contained cases; "
                  f"{len(cases)} one-end fixtures ({sum(1 for v in cases.values() if v[1])} held, "
                  f"{sum(1 for v in cases.values() if not v[1])} admitted: DA-like by containment, AM251-like as "
                  f"primary); a PROTEIN abbreviation not tested")


def check7(ctx):
    mm, runs = make_mm(ctx["tmp"])
    ctx["mm"] = mm
    errs = [f"run{k} rc {rc}" for k, (rc, _o) in zip((1, 2), runs) if rc != 0]
    f1, f2 = B.run_files(S.run_dir(mm, 1)), B.run_files(S.run_dir(mm, 2))
    errs += [] if f1 == f2 and all(f"rsi11/{n}" in f1 for n in S.NEW_FILES) else ["run1 != run2 before compose"]
    b1 = build_doc(mm, 1)
    got = {"status": b1["status"], "stops": b1["stops"], "new_stmt_ids": b1["new_stmt_ids"],
           "new_entity_ids": b1["new_entity_ids"], "scope": b1["scope"]["qkeys"],
           "outcomes": {k: v["outcome"] for k, v in b1["rows"].items()},
           "held": {k: v["held"] for k, v in b1["rows"].items() if v["held"]},
           "added": {k: v["added"] for k, v in b1["rows"].items() if v["added"]},
           "listed": b1["listed"], "content_shared": b1["content_shared"],
           "identity": {k: v["ok"] for k, v in b1["identity"].items()},
           "drops": {k: b1["drops"][k] for k in ("calls", "stmt_ids", "with_other_codes", "other_codes",
                                                 "new_lines_not_dropped", "new_lines", "expected_new_lines", "extra")},
           "both_blocks": b1["both_blocks"], "group_lines": b1["group_lines"]}
    errs += diffs(got, {
        "status": "OK", "stops": [], "new_stmt_ids": ["S-n1", "S-n2", "S-n3", "S-n4", "S-n5", "S-n6"],
        "new_entity_ids": [e["id"] for e in NEW_ENTS], "scope": [QA, QB, QL, QC, QD, QF, QG],
        "outcomes": {QA: "ADMITTED", QB: "ADMITTED", QL: "LISTED", QC: "ADMITTED", QD: "HELD", QF: "ADMITTED",
                     QG: "ADMITTED"},
        "held": {QD: {"UNRESOLVED": 1}},
        "added": {QA: ["S-n1"], QB: ["S-n2"], QC: ["S-n3", "S-n4"], QF: ["S-n5"], QG: ["S-n6"]},
        "listed": [{"stmt_id": "S-l1", "match": "CHAIN10", "in_base": False, "row": QL}],
        "content_shared": [{"stmt_id": "S-n5", "content_id": "C-b1", "base": "S-b1", "row": QF}],
        "identity": {"quarantine_r3e": True, "quarantine_r3f": True, "statements": True, "entities": True},
        "drops": {"calls": 8, "stmt_ids": 8, "with_other_codes": 1, "other_codes": {"M04": 1},
                  "new_lines_not_dropped": [], "new_lines": 6, "expected_new_lines": 393,
                  "extra": [{"stmt_id": "S-d1", "relation": "AGONIZES", "row": None},
                            {"stmt_id": "S-l1", "relation": "BINDS", "row": QL}]},
        "both_blocks": {"rule": "D-220", "lines": 0, "rows": 0, "stmt_ids": [], "rsi10_label": "RSI10_CANDIDATE",
                        "rsi10_rules_versions": [], "rows_are_rsi10_pair_rows": None}, "group_lines": []})
    out1 = os.path.join(S.run_dir(mm, 1), S.BLOCK_KEY)
    raw1 = {json.loads(x)["stmt_id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[0]))}
    eraw1 = {json.loads(x)["id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[1]))}
    for sid, x in raw1.items():
        r = json.loads(x)
        want = {"label": S.LABEL, "quant_status": "QUANTLESS", "rule": "m05-r3-quantless-v1", "row": ROW_OF.get(sid)}
        if r.get(S.BLOCK_KEY) != want or "quant" not in r or r["quant"] is not None or any(k in r for k in S.STRIP):
            errs.append(f"{sid}: the label, quant null or a STRIP key")
    rc, _o = quiet(S.compose, mm)
    store = S.path(mm, "store")
    st, en = (B.read_bytes(os.path.join(store, n)) for n in S.STORE_FILES[:2])
    man = json.loads(rd(os.path.join(store, "manifest.json")))
    errs += [] if rc == 0 else [f"compose rc {rc}"]
    errs += [] if st == jl([B1, B2]) + raw1["S-n1"] + raw1["S-n3"] + raw1["S-n5"] else ["store statements"]
    errs += [] if en == jl([E1, E2]) + eraw1[EDA["id"]] + eraw1[EAM["id"]] + eraw1[ECB1["id"]] else \
        ["store entities (filtering)"]
    rows, f2 = man["rows"], man["f2_hold"]
    c = man["counts"]
    got = {"base": man["base"], "schema": man["schema"], "label": man["label"], "quant_status": man["quant_status"],
           "rows_by_outcome": c["rows_by_outcome"], "rows_held": c["rows_held"], "candidates": c["candidates"],
           "new_statements": c["new_statements"], "new_entity_lines": c["new_entity_lines"],
           "f2_held_lines": c["f2_held_lines"], "rsi11": c["rsi11"], "baseline": c["baseline"],
           "both_blocks": c["both_blocks"], "group_lines": [c["group_lines"], man["group_lines"]],
           "lines_held": f2["lines_held"], "rows_held_f2": f2["rows_held"],
           "ends": [(x["stmt_id"], x["end"], x["mention"], x["primary"], x["held"]) for x in f2["ends"]],
           "QB": {k: rows[QB].get(k) for k in ("outcome", "held", "held_before_f2", "added", "f2_held")},
           "QC": {k: rows[QC].get(k) for k in ("outcome", "added", "f2_held")},
           "files": {e["file"]: e["sha256"] for e in man["files"]}, "p4": man["p4"]["files"]}
    errs += diffs(got, {
        "base": "store/rsi2", "schema": S.SCHEMA, "label": S.LABEL, "quant_status": "QUANTLESS",
        "rows_by_outcome": {"ADMITTED": 3, "HELD": 3, "LISTED": 1},
        "rows_held": {"n": 3, "by_reason": {"F2_HOLD": 2, "UNRESOLVED": 1}}, "candidates": 6, "new_statements": 3,
        "new_entity_lines": 3, "f2_held_lines": 3, "rsi11": {"statements": 5, "entities": 5, "drug_entities": 2},
        "baseline": {"statements": 2, "entities": 2, "drug_entities": 1},
        "both_blocks": {"candidates": 0, "new_statements": 0, "f2_held_lines": 0, "subunit_held_lines": 0,
                        "target_shape_held_lines": 0},
        "group_lines": [{"candidates": 0, "new_entity_lines": 0}, []],
        "lines_held": ["S-n2", "S-n4", "S-n6"], "rows_held_f2": [QB, QG],
        "ends": [("S-n1", "SUBJECT", "DA", False, False), ("S-n2", "SUBJECT", "CCPA", False, True),
                 ("S-n3", "SUBJECT", "AM251", True, False), ("S-n4", "SUBJECT", "NECA", False, True),
                 ("S-n6", "SUBJECT", "ACEA", False, True)],
        "QB": {"outcome": "HELD", "held": {"F2_HOLD": 1}, "held_before_f2": {}, "added": [], "f2_held": ["S-n2"]},
        "QC": {"outcome": "ADMITTED", "added": ["S-n3"], "f2_held": ["S-n4"]},
        "files": {n: B.sha(B.read_bytes(os.path.join(store, n))) for n in S.STORE_FILES[:2]}, "p4": len(f1)})
    refusals = {"an existing store": (refused(S.compose, mm), "exists")}
    p = os.path.join(S.run_dir(mm, 2), "chain10", S.SHAPE4, "statements-b.jsonl")
    keep = B.read_bytes(p)
    put(mm, os.path.relpath(p, mm).replace(os.sep, "/"), keep + b"\n")
    refusals["run2 changed"] = (refused(S.compose_docs, mm), "run1 != run2")
    put(mm, os.path.relpath(p, mm).replace(os.sep, "/"), keep)
    extra = put(S.run_dir(mm, 2), "extra.txt", b"synthetic")
    refusals["run2 extra file"] = (refused(S.compose_docs, mm), "run1 != run2")
    os.remove(extra)
    p = os.path.join(mm, "store", "a3", "rsi10", "manifest.json")
    keep = B.read_bytes(p)
    put(mm, "store/a3/rsi10/manifest.json", {"synthetic": "changed"})
    refusals["a changed input"] = (refused(S.compose_docs, mm), "an input changed")
    put(mm, "store/a3/rsi10/manifest.json", keep)
    old = S.tools_sha256
    S.tools_sha256 = lambda: {"build": {}}
    try:
        refusals["a changed tool"] = (refused(S.compose_docs, mm), "a tool changed")
    finally:
        S.tools_sha256 = old
    errs += [f"refuses {k}: {v}" for k, (v, part) in refusals.items() if not has(v, part)]
    docs, _o = quiet(S.compose_docs, mm)
    errs += [] if docs == {n: B.read_bytes(os.path.join(store, n)) for n in S.STORE_FILES} else \
        ["compose_docs != the written store"]
    return errs, (f"synthetic mm: run1 == run2 ({len(f1)} files) before compose; {len(b1['rows'])} rows, "
                  f"{len(raw1)} new lines each labelled {S.LABEL}/QUANTLESS with its row, quant null, no STRIP key; "
                  f"compose: store/rsi2's bytes + {c['new_statements']} admitted lines, {c['new_entity_lines']} of "
                  f"{len(eraw1)} entity lines kept, F2_HOLD {f2['lines_held']} -> rows {f2['rows_held']}; refuses "
                  f"{', '.join(refusals)}; compose_docs == the store")


def check8(ctx):
    errs, seen = [], []
    for v in VARIANTS:
        mm, runs = make_mm(ctx["tmp"], v)
        rcs = [rc for rc, _o in runs]
        why = refused(S.compose, mm)
        absent = not os.path.exists(S.path(mm, "store"))
        stops = build_doc(mm, 2)["stops"]
        want = {"stop": ([0, 3], "run2: status STOPS_RECORDED", "synthetic stop"),
                "ident": ([3, 3], "run1: status STOPS_RECORDED", "identity: quarantine_r3f differs"),
                "multi": ([3, 3], "run1: status STOPS_RECORDED", "a logged output names 2 rows in scope"),
                "idkey": ([3, 3], "run1: status STOPS_RECORDED", "IDENTITY_KEYS keys"),
                "dangling": ([0, 0], "ids an admitted line uses have no entity line", None),
                "noquote": ([0, 0], "F2_HOLD: 1 new lines without a matching quote", None)}[v]
        ok = rcs == want[0] and has(why, want[1]) and absent and \
            (want[2] is None and stops == [] or any(has(s, want[2]) for s in stops))
        errs += [] if ok else [f"{v}: rcs {rcs}, compose {why}, store absent {absent}, run2 stops {stops[:2]}"]
        seen.append(v)
    base = [B1, B2]
    QT.update({f"S-x{i}": "synthetic" for i in range(1, 6)})
    rows4 = [stmt("S-x1", "AGONIZES", EDA, E2, "400", quant={"measure": "Ki"}),
             stmt("S-x2", "AGONIZES", EDA, E2, "400", extraction={"route": "R1"}),
             stmt("S-x3", "ACTIVATES", EDA, E2, "400"), stmt("S-x4", "AGONIZES", EDA, E2, "400", rsi2={"label": "x"}),
             stmt("S-x5", "AGONIZES", EDA, E2, "400", panel={"state": "JUDGED"}), dict(B1)]
    logged = {r["stmt_id"]: log_entry(QA, r["stmt_id"]) for r in rows4}
    lines, listed, shared, bstops = S.block(rows4, logged, set(), base)
    want = ["S-x1: quant is not null", "S-x2: extraction.route is not R3",
            "S-x3: relation is not a vocab-v3 quant relation", "S-x4: carries a block",
            "S-x5: panel.state is not NOT_JUDGED"]
    errs += [] if lines == [] and bstops == want and listed == [
        {"stmt_id": "S-b1", "match": "BASE", "in_base": True, "row": QA}] and shared == [] else \
        [f"block: {len(lines)} lines, stops {bstops}, listed {listed}"]
    scope = [{"qkey": QA, "part": "r3e", "relation": "AGONIZES"}, {"qkey": QB, "part": "r3e", "relation": "AGONIZES"}]
    log = [log_entry(QA, "S-y1"), log_entry(QB, None, reason=M05)]
    rows, rstops = S.row_outcomes(scope, log, set(), [], {"S-y1"}, {QB: [M05]})
    errs += [] if rows[QA]["outcome"] == "UNACCOUNTED" and rows[QB]["outcome"] == "HELD" and rstops == [
        f"{QA}: neither added, listed nor held", f"{QB}: still {M05} (the wrapper did not reach it)"] else \
        [f"row_outcomes: {rstops}"]
    return errs, (f"{len(seen)} variants refused by compose with no store written ({', '.join(seen)}); block's "
                  f"{len(want)} stops and a BASE listing; row_outcomes' UNACCOUNTED and still-{M05} stops")


def check9(ctx):
    t = ctx.get("template")
    if t is None:
        return ["no template line (check 1)"], "projection fixtures"
    good = [fixture(t, "S-p0", blk=None)] + [fixture(t, f"S-q{i}", rel, sign_of(rel)) for i, rel in
                                             enumerate(S.QUANT_V3)]
    bad = [fixture(t, "S-f1", "AGONIZES", "+1", blk={"label": S.LABEL, "quant_status": "QUANTIFIED"}),
           fixture(t, "S-f2", "AGONIZES", "-1"), fixture(t, "S-f3", "AGONIZES", "+1", blk=None), fixture(t, "S-f4"),
           fixture(t, "S-f5", "AGONIZES", "+1", blk={"label": "OTHER", "quant_status": S.QUANT_STATUS}),
           fixture(t, "S-f6", "AGONIZES", "+1", blk="x"),
           fixture(t, "S-f7", "AGONIZES", "+1", quant={"measure": "Ki", "value": 1, "unit": "nM"})]
    errs = [f"{x['stmt_id']}: {codes(x)}" for x in good[1:] if codes(x) != [("M05", x["relation"])]]
    errs += [] if codes(good[0]) == [] else ["the base fixture gives a code"]
    pc, failing = S.projection_check(good + bad)
    errs += diffs(dict(pc, ids=failing), {"base_lines": 2, "new_lines": len(S.QUANT_V3) + 6, "failing": 7,
                                         "ids": [x["stmt_id"] for x in bad]})
    pc2, f2 = S.projection_check(good)
    errs += [] if pc2 == {"base_lines": 1, "new_lines": len(S.QUANT_V3), "failing": 0} and f2 == [] else \
        [f"good only: {pc2}"]
    return errs, (f"projection check on in-process fixtures: base no code; {len(S.QUANT_V3)} new lines (one per quant "
                  f"relation) exactly M05; {len(bad)} failing forms (quant_status, M03 too, M05 without the block, no "
                  f"M05, label, block not a dict, quant filled)")


def check10(ctx):
    mm = ctx["mm"]
    rc, _o = quiet(S.metrics, mm, share=fake_share)
    p = {n: os.path.join(S.path(mm, "runs"), n) for n in ("metrics.json", "REPORT.md")}
    d = json.loads(rd(p["metrics.json"]))
    got = {"rc": rc, "statements": d["M1"]["statements"], "entities": d["M1"]["entities"],
           "drug_entities": d["M1"]["drug_entities"], "validation_m05": d["M1"]["validation_m05"],
           "rows_held_by_reason": d["M1"]["rows_held_by_reason"], "f2_held_lines": d["M1"]["f2_held_lines"],
           "M3": {k: d["M3"][k] for k in ("lost", "changed", "gained", "gained_is_block")},
           "M2": [d["M2"]["new"]["statements"], d["M2"]["baseline"]["statements"]], "M4": d["M4"]["usd"],
           "rows": d["rows"]["by_outcome"], "drops": d["drops"]["stmt_ids"]}
    errs = diffs(got, {"rc": 0, "statements": [2, 5, 3], "entities": [2, 5, 3], "drug_entities": [1, 2, 1],
                       "validation_m05": {"before": 7, "after": 0, "expected_after": 0},
                       "rows_held_by_reason": {"F2_HOLD": 2, "UNRESOLVED": 1}, "f2_held_lines": 3,
                       "M3": {"lost": 0, "changed": 0, "gained": 3, "gained_is_block": True}, "M2": [3, 2], "M4": 0,
                       "rows": {"ADMITTED": 3, "HELD": 3, "LISTED": 1}, "drops": 8})
    rc2, out2 = quiet(S.metrics, mm, check=True, share=fake_share)
    errs += [] if rc2 == 0 and out2.count("OK ") == 2 else [f"metrics --check rc {rc2}"]
    keep = B.read_bytes(p["REPORT.md"])
    put(mm, "runs/RSI-11/REPORT.md", keep + b"x\n")
    rc3, out3 = quiet(S.metrics, mm, check=True, share=fake_share)
    put(mm, "runs/RSI-11/REPORT.md", keep)
    errs += [] if rc3 == 1 and "DIFFERENT" in out3 else [f"a changed REPORT.md: rc {rc3}"]
    why = refused(S.metrics, mm, share=fake_share)
    errs += [] if has(why, "metrics writes new only") else [f"new only: {why}"]
    sp = os.path.join(S.path(mm, "store"), S.STORE_FILES[0])
    keep = B.read_bytes(sp)
    put(mm, "store/rsi11/" + S.STORE_FILES[0], keep + jl([B1]))
    why = refused(S.metrics, mm, check=True, share=fake_share)
    put(mm, "store/rsi11/" + S.STORE_FILES[0], keep)
    errs += [] if has(why, "is not its manifest's") else [f"a changed store file: {why}"]
    rc4, _o = quiet(S.metrics, mm, check=True, share=fake_share)
    errs += [] if rc4 == 0 else [f"metrics --check after the restores: rc {rc4}"]
    ctx["metrics"] = d
    return errs, (f"metrics on the synthetic mm (fake M2 share): M1 statements {d['M1']['statements']}, "
                  f"VALIDATION_M05 {d['M1']['validation_m05']['before']} -> {d['M1']['validation_m05']['after']}, M3 "
                  f"lost {d['M3']['lost']} changed {d['M3']['changed']} gained {d['M3']['gained']} (the block's); "
                  f"metrics --check OK, DIFFERENT after a change; new only; a changed store file refused")


def check11(ctx):
    ik = TB.identity_keys()
    errs = [] if TB.key_hits({IDK: 1}, ik) else ["key_hits does not see a known key"]
    for name in ("rsi11_store.py", OWN):
        hit = sorted(dict_keys(os.path.join(HERE, name)) & ik)
        errs += [f"{name} dict literal keys {hit}"] if hit else []
    mm = ctx["mm"]
    out1 = os.path.join(S.run_dir(mm, 1), S.BLOCK_KEY)
    docs = {"build.json": build_doc(mm, 1), "manifest.json": json.loads(rd(os.path.join(S.path(mm, "store"),
                                                                                       "manifest.json"))),
            "metrics.json": ctx.get("metrics") or {}}
    for n in S.NEW_FILES[:2]:
        docs[n] = [json.loads(x) for x in B.raw_lines(os.path.join(out1, n))]
    for n in S.STORE_FILES[:2]:
        docs["store " + n] = [json.loads(x) for x in B.raw_lines(os.path.join(S.path(mm, "store"), n))]
    for n, d in docs.items():
        hit = TB.key_hits(d, ik)
        errs += [f"{n}: {hit[:3]}"] if hit else []
    errs += [] if ctx.get("metrics") else ["no metrics.json (check 10)"]
    return errs, (f"no IDENTITY_KEYS key ({len(ik)} by ast) in the dict literals of rsi11_store.py and {OWN}, nor in "
                  f"the synthetic {', '.join(docs)}")


def check12(ctx):
    errs = []
    QT.update({f"S-z{i}": "synthetic" for i in range(1, 5)})
    QT.update({"S-b4": "synthetic", "S-b5": "synthetic"})
    b4 = stmt("S-b4", "ACTIVATES", E1, E2, "220", rsi10=dict(RSI10, label="OTHER", rules_version="rsi10-rules/vT"))
    b5 = stmt("S-b5", "ACTIVATES", E1, E2, "230", rsi10=dict(RSI10, rules_version="rsi10-rules/vT"))
    errs += [] if S.rsi10_versions([B1, B3, b4]) == ["rsi10-rules/vS"] else ["rsi10_versions: another label counted"]
    rows4 = [stmt("S-z1", "AGONIZES", EDA, E2, "400", rsi10=RSI10),
             stmt("S-z2", "AGONIZES", EDA, E2, "400", rsi10=dict(RSI10, rules_version="rsi10-rules/v0")),
             stmt("S-z3", "AGONIZES", EDA, E2, "400", rsi10=dict(RSI10, label="OTHER")),
             stmt("S-z4", "AGONIZES", EDA, E2, "400", rsi10=RSI10, rsi2={"label": "RSI2_CANDIDATE"})]
    logged = {r["stmt_id"]: log_entry(QA, r["stmt_id"]) for r in rows4}
    lines, listed, shared, bstops = S.block(rows4, logged, set(), [B1, B2, B3, b4])
    z1 = dict(rows4[0], **{S.BLOCK_KEY: {"label": S.LABEL, "quant_status": "QUANTLESS", "rule": S.RULE, "row": QA}})
    rv = "S-z{}: carries a block (rsi10 rules_version is not store/rsi2's RSI10_CANDIDATE lines')"
    want = [rv.format(2), "S-z3: carries a block (rsi10 label is not RSI10_CANDIDATE)", "S-z4: carries a block"]
    errs += [] if lines == [z1] and bstops == want and listed == [] and shared == [] else \
        [f"block: {len(lines)} lines, stops {bstops}"]
    for what, base in (("no RSI10_CANDIDATE base line", [B1, B2]), ("two base rules versions", [B1, B3, b5])):
        got = S.block(rows4[:1], logged, set(), base)
        errs += [] if got[0] == [] and got[3] == [rv.format(1)] else [f"{what}: {len(got[0])} lines, stops {got[3]}"]
    mm, runs = make_mm(ctx["tmp"], "rsi10")
    errs += [f"rsi10 run{k} rc {rc}" for k, (rc, _o) in zip((1, 2), runs) if rc != 0]
    b1 = build_doc(mm, 1)
    raw1 = {json.loads(x)["stmt_id"]: x for x in B.raw_lines(os.path.join(S.run_dir(mm, 1), S.BLOCK_KEY,
                                                                          S.NEW_FILES[0]))}
    both = [sid for sid, x in raw1.items() if S.BLOCK10 in json.loads(x)]
    n3 = json.loads(raw1["S-n3"])
    want11 = {"label": S.LABEL, "quant_status": "QUANTLESS", "rule": S.RULE, "row": QC}
    errs += [] if both == ["S-n3"] and n3[S.BLOCK10] == RSI10 and n3[S.BLOCK_KEY] == want11 else \
        [f"lines with both blocks {both}"]
    errs += diffs({"status": b1["status"], "stops": b1["stops"], "both_blocks": b1["both_blocks"],
                   "new_stmt_ids": b1["new_stmt_ids"], "extra": b1["drops"]["extra"]},
                  {"status": "OK", "stops": [], "new_stmt_ids": ["S-n1", "S-n2", "S-n3", "S-n4", "S-n5", "S-n6"],
                   "both_blocks": {"rule": "D-220", "lines": 1, "rows": 1, "stmt_ids": ["S-n3"],
                                   "rsi10_label": "RSI10_CANDIDATE", "rsi10_rules_versions": ["rsi10-rules/vS"],
                                   "rows_are_rsi10_pair_rows": True},
                   "extra": [{"stmt_id": "S-d1", "relation": "AGONIZES", "row": None},
                             {"stmt_id": "S-l1", "relation": "BINDS", "row": QL}]})
    rc, _o = quiet(S.compose, mm)
    store = S.path(mm, "store")
    man = json.loads(rd(os.path.join(store, "manifest.json")))
    st = B.read_bytes(os.path.join(store, S.STORE_FILES[0]))
    errs += diffs({"rc": rc, "counts": man["counts"]["both_blocks"], "both_blocks": man["both_blocks"],
                   "new_statements": man["counts"]["new_statements"]},
                  {"rc": 0, "counts": {"candidates": 1, "new_statements": 1, "f2_held_lines": 0, "subunit_held_lines": 0,
                                       "target_shape_held_lines": 0},
                   "both_blocks": b1["both_blocks"], "new_statements": 3})
    errs += [] if st == jl([B1, B2, B3]) + raw1["S-n1"] + raw1["S-n3"] + raw1["S-n5"] else ["store statements"]
    mmp, runsp = make_mm(ctx["tmp"], "rsi10pairs")
    pstops = build_doc(mmp, 2)["stops"]
    why = refused(S.compose, mmp)
    errs += [] if [r for r, _o in runsp] == [3, 3] and pstops == [
        "the 1 scope rows on RSI-10's pair list are not the 1 rows whose new lines keep an rsi10 block (D-220)"] and \
        has(why, "run1: status STOPS_RECORDED") and not os.path.exists(S.path(mmp, "store")) else \
        [f"rsi10pairs: rcs {[r for r, _o in runsp]}, stops {pstops[:2]}, compose {why}"]
    return errs, (f"D-220: block keeps an RSI10_CANDIDATE rsi10 block of store/rsi2's rules_version (read: "
                  f"{S.rsi10_versions([B1, B3, b4])}) beside the rsi11 block; {len(want)} stops (rules_version, "
                  f"label, an rsi2 block beside it) and 2 bases without exactly one rules version; synthetic mm: S-n3 "
                  f"admitted with both blocks, both_blocks lines {b1['both_blocks']['lines']} in build.json, manifest "
                  f"{man['counts']['both_blocks']}; drops.extra {[x['stmt_id'] for x in b1['drops']['extra']]}; "
                  f"pair rows not the rsi10 rows: a stop, compose refuses")


def check13(ctx):
    errs = []
    QT.update({"S-g1": "synthetic", "S-g2": "synthetic"})
    mm = os.path.join(ctx["tmp"], "mm-group-unit")
    put(mm, "store/rsi2/entities.jsonl", jl([E1, E2]))
    blk = {S.BLOCK_KEY: {"label": S.LABEL, "quant_status": "QUANTLESS", "rule": S.RULE, "row": QA}}
    xo = dict(stmt("S-n1", "AGONIZES", EDA, E2, "400"), **blk)
    xb = dict(stmt("S-g1", "AGONIZES", EDA, {"id": G}, "470", rsi10=RSI10), **blk)  # a both-block line
    xn = dict(stmt("S-g2", "ANTAGONIZES", EDA, {"id": G}, "480"), **blk)  # no rsi10 block
    stop = [f"entity {G}: not the new shape4's line"]
    cases = (("accepted", [xo, xb], PH, None, [], GROUP_LINES),
             ("shape4's line not the placeholder", [xo, xb], dict(PH, kind="GROUP"), None, stop, []),
             ("the placeholder with another key", [xo, xb], dict(PH, members=None), None, stop, []),
             ("a line without an rsi10 block uses the id", [xo, xb, xn], PH, None, stop, []),
             ("not RSI-10's pair-list line", [xo, xb], PH, {G: dict(EG, label="GROUP{SR1, SR3}")}, stop, []))
    for k, (what, lines, ph, give, wstops, wgroup) in enumerate(cases):
        shape4 = os.path.join(mm, f"shape4-{k}")
        put(shape4, "entities.jsonl", jl([E1, E2, EDA, ph]))
        t = fake_t({G: EG}, give)
        ents, stops, group = S.entity_block(t, mm, lines, shape4)
        ids = [e["id"] for e in ents]
        errs += [] if ids == [EDA["id"], G] and stops == wstops and group == wgroup and \
            t.STORE_RSI9 == "synthetic-unpatched" else [f"{what}: ents {ids}, stops {stops}, group_lines {group}"]
    mmg, runs = make_mm(ctx["tmp"], "group")
    errs += [f"group run{k} rc {rc}" for k, (rc, _o) in zip((1, 2), runs) if rc != 0]
    b1 = build_doc(mmg, 1)
    eraw1 = {json.loads(x)["id"]: x for x in B.raw_lines(os.path.join(S.run_dir(mmg, 1), S.BLOCK_KEY,
                                                                      S.NEW_FILES[1]))}
    errs += diffs({"status": b1["status"], "stops": b1["stops"], "group_lines": b1["group_lines"],
                   "both": b1["both_blocks"]["stmt_ids"], "line": eraw1.get(G), "ids_used": b1["ids_used"]["S-n3"]},
                  {"status": "OK", "stops": [], "group_lines": GROUP_LINES, "both": ["S-n3"], "line": jl([EG]),
                   "ids_used": sorted([EAM["id"], G])})
    rc, _o = quiet(S.compose, mmg)
    store = S.path(mmg, "store")
    man = json.loads(rd(os.path.join(store, "manifest.json")))
    en = B.read_bytes(os.path.join(store, S.STORE_FILES[1]))
    kept = jl([E1, E2]) + b"".join(eraw1.get(i, b"") for i in (EDA["id"], EAM["id"], G, ECB1["id"]))
    errs += diffs({"rc": rc, "counts": man["counts"]["group_lines"], "group_lines": man["group_lines"],
                   "new_entity_lines": man["counts"]["new_entity_lines"], "entities": en},
                  {"rc": 0, "counts": {"candidates": 1, "new_entity_lines": 1}, "group_lines": GROUP_LINES,
                   "new_entity_lines": 4, "entities": kept})
    for k in (1, 2):  # the same change in both runs, so run1 == run2 still holds
        p = os.path.join(S.run_dir(mmg, k), S.BLOCK_KEY, S.NEW_FILES[2])
        d = json.loads(rd(p))
        d["group_lines"][0]["label"] = "GROUP{SR1, SR3}"
        put(mmg, os.path.relpath(p, mmg).replace(os.sep, "/"), B.jbytes(d))
    why = refused(S.compose_docs, mmg)
    errs += [] if has(why, "group_lines (D-222)") else [f"compose_docs on changed group_lines: {why}"]
    return errs, (f"D-222: entity_block on rsi10_store's stand-in: {len(cases)} cases (accepted; shape4's line not "
                  f"the placeholder, the placeholder with another key, a line without an rsi10 block using the id, "
                  f"not RSI-10's pair-list line: each the one stop); group mm: S-n3's object {G} admitted, build.json "
                  f"group_lines {[g['id'] for g in b1['group_lines']]}, manifest counts {man['counts']['group_lines']}"
                  f"; compose refuses build.json group_lines that are not run1's entity lines")


def check14(ctx):
    errs = []
    sub = {"alpha 1": True, "alpha1": True, "beta-2": True, "β2": True, "α1A": True, "alpha(1)": True,
           "alpha (1)": True, "kappa": True, "mu": True, "delta 1b": True, "alpha1-adrenoceptor": False,
           "GABA-A alpha1": False, "alpha 12ab": False, "alpha-1 subunit": False, "epsilon 1": False, "a1": False,
           "": False, None: False}
    errs += [f"is_subunit({k!r})" for k, v in sub.items() if S.is_subunit(k) != v]

    def one(mention, kind="PROTEIN", xkind="PROTEIN", end="object"):
        role, oend = ("OBJECT", "subject") if end == "object" else ("SUBJECT", "object")
        e = {"id": "uniprot:P00009", "kind": kind, "label": "SYNTHETIC RECEPTOR"}
        d = {"id": "chembl:CHEMBL7", "kind": "DRUG", "label": "SYNTHDRUG"}
        r = {"stmt_id": "S-u", S.BLOCK_KEY: {"row": "SYN:3:0"}, end: {"id": e["id"]}, oend: {"id": d["id"]}}
        ents = {d["id"]: d} if kind is None else {e["id"]: e, d["id"]: d}
        return S.subunit_ends(r, {role: {mention}, ("SUBJECT" if role == "OBJECT" else "OBJECT"): {"SD"}}, ents,
                              {end: xkind, oend: "DRUG"})
    cases = {"alpha 1 on a PROTEIN end held": (one("alpha 1"), 1), "alpha1-adrenoceptor not held":
             (one("alpha1-adrenoceptor"), 0), "GABA-A alpha1 not held": (one("GABA-A alpha1"), 0),
             "beta-2 held": (one("beta-2"), 1), "a DRUG end named alpha not tested": (one("alpha", "DRUG", "DRUG"), 0),
             "PROTEIN_STATE entity held": (one("β2", "PROTEIN_STATE", None), 1),
             "tested by its extraction kind": (one("gamma(2)", None, "PROTEIN_FAMILY_OR_COMPLEX"), 1),
             "PROTEIN_STATE extraction kind not tested": (one("kappa", "DRUG", "PROTEIN_STATE"), 0),
             "a SUBJECT end held": (one("delta", end="subject"), 1)}
    errs += [f"{what}: {len(ends)} ends" for what, (ends, n) in cases.items() if len(ends) != n]
    x = cases["alpha 1 on a PROTEIN end held"][0]
    errs += [] if x == [{"stmt_id": "S-u", "row": "SYN:3:0", "end": "OBJECT", "mention": "alpha 1",
                         "kinds": {"entity": "PROTEIN", "extraction": "PROTEIN"}, "id": "uniprot:P00009",
                         "label": "SYNTHETIC RECEPTOR"}] else ["end record"]
    r = {"stmt_id": "S-u", S.BLOCK_KEY: {"row": "SYN:3:0"}, "subject": {"id": "a"}, "object": {"id": "b"}}
    errs += [] if has(refused(S.subunit_hold, [r], ({}, {}, {}, {"SYN:3:0": {}})), "SUBUNIT_HOLD: 1 new lines") else \
        ["a line without mentions not refused"]
    # finish and compose (D-228 (1)); compose --replace (D-228 (2)) over a store composed without SUBUNIT_HOLD
    mm, runs = make_mm(ctx["tmp"], "subunit")
    errs += [f"run{k} rc {rc}" for k, (rc, _o) in zip((1, 2), runs) if rc != 0]
    store = S.path(mm, "store")
    files = {n: os.path.join(store, n) for n in S.STORE_FILES}
    refusals = {"no store": (refused(S.compose, mm, replace=True), "absent")}
    out1 = os.path.join(S.run_dir(mm, 1), S.BLOCK_KEY)
    raw1 = {json.loads(x)["stmt_id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[0]))}
    eraw1 = {json.loads(x)["id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[1]))}
    real = S.subunit_hold
    S.subunit_hold = lambda cand, inputs: ([], set())  # the store as composed before D-228
    try:
        rc, _o = quiet(S.compose, mm)
    finally:
        S.subunit_hold = real
    old = {n: B.read_bytes(p) for n, p in files.items()}
    errs += [] if rc == 0 and old[S.STORE_FILES[0]] == jl([B1, B2]) + raw1["S-n1"] + raw1["S-n3"] + raw1["S-n5"] \
        else ["the store composed without SUBUNIT_HOLD"]
    refusals["plain compose over a store"] = (refused(S.compose, mm), "exists")
    refusals["outside a git work tree"] = (refused(S.compose, mm, replace=True), "not HEAD's")
    errs += [] if S.head_manifest(mm) is None else ["head_manifest outside the repo not None"]
    head = [old["manifest.json"]]
    real_head = S.head_manifest
    S.head_manifest = lambda m: head[0]
    try:
        for what, n, data, part in (("statements differ", S.STORE_FILES[0], old[S.STORE_FILES[0]] + b"{}\n",
                                     "statements-b.jsonl is not its manifest's"),
                                    ("entities differ", S.STORE_FILES[1], old[S.STORE_FILES[1]][:-1],
                                     "entities.jsonl is not its manifest's")):
            put(store, n, data)
            refusals[what] = (refused(S.compose, mm, replace=True), part)
            put(store, n, old[n])
        head[0] = old["manifest.json"] + b"\n"
        refusals["the manifest not HEAD's"] = (refused(S.compose, mm, replace=True), "not HEAD's")
        head[0] = old["manifest.json"]
        extra = put(store, "extra.txt", b"synthetic")
        refusals["an extra file"] = (refused(S.compose, mm, replace=True), "not exactly")
        os.remove(extra)
        errs += [] if {n: B.read_bytes(p) for n, p in files.items()} == old else ["the store changed by a refusal"]
        rc, o = quiet(S.compose, mm, replace=True)
    finally:
        S.head_manifest = real_head
    errs += [f"refuses {k}: {v}" for k, (v, part) in refusals.items() if not has(v, part)]
    new = {n: B.read_bytes(p) for n, p in files.items()}
    docs, _o = quiet(S.compose_docs, mm)
    errs += [] if rc == 0 and has(o, "compose --replace: removed") and new == docs and new != old else \
        [f"--replace accepted: rc {rc}"]
    errs += [] if new[S.STORE_FILES[0]] == jl([B1, B2]) + raw1["S-n1"] + raw1["S-n3"] else ["store statements"]
    errs += [] if new[S.STORE_FILES[1]] == jl([E1, E2]) + eraw1[EDA["id"]] + eraw1[EAM["id"]] else \
        ["store entities (filtering)"]
    man = json.loads(new["manifest.json"])
    c, sh, rows = man["counts"], man["subunit_hold"], man["rows"]
    got = {"rows_by_outcome": c["rows_by_outcome"], "rows_held": c["rows_held"], "new_statements": c["new_statements"],
           "new_entity_lines": c["new_entity_lines"], "f2_held_lines": c["f2_held_lines"],
           "subunit_held_lines": c["subunit_held_lines"], "held_lines": c["held_lines"], "rsi11": c["rsi11"],
           "both_blocks": c["both_blocks"], "pattern": sh["pattern"], "lines_held": sh["lines_held"],
           "rows_held_sub": sh["rows_held"], "f2_lines_held": man["f2_hold"]["lines_held"],
           "ends": [(x["stmt_id"], x["end"], x["mention"], x["id"], x["row"]) for x in sh["ends"]],
           "QF": {k: rows[QF].get(k) for k in ("outcome", "held", "held_before_f2", "added", "f2_held", "subunit_held")},
           "QC": {k: rows[QC].get(k) for k in ("outcome", "added", "f2_held", "subunit_held")}}
    errs += diffs(got, {
        "rows_by_outcome": {"ADMITTED": 2, "HELD": 4, "LISTED": 1},
        "rows_held": {"n": 4, "by_reason": {"F2_HOLD": 2, "SUBUNIT_HOLD": 1, "UNRESOLVED": 1}}, "new_statements": 2,
        "new_entity_lines": 2, "f2_held_lines": 3, "subunit_held_lines": 2, "held_lines": 4,
        "rsi11": {"statements": 4, "entities": 4, "drug_entities": 2},
        "both_blocks": {"candidates": 0, "new_statements": 0, "f2_held_lines": 0, "subunit_held_lines": 0,
                        "target_shape_held_lines": 0},
        "pattern": S.SUBUNIT_RE.pattern, "lines_held": ["S-n4", "S-n5"], "rows_held_sub": [QF],
        "f2_lines_held": ["S-n2", "S-n4", "S-n6"],
        "ends": [("S-n4", "OBJECT", "alpha 1", E2["id"], QC), ("S-n5", "OBJECT", "beta-2", E2["id"], QF)],
        "QF": {"outcome": "HELD", "held": {"SUBUNIT_HOLD": 1}, "held_before_f2": {}, "added": [], "f2_held": [],
               "subunit_held": ["S-n5"]},
        "QC": {"outcome": "ADMITTED", "added": ["S-n3"], "f2_held": ["S-n4"], "subunit_held": ["S-n4"]}})
    tool = "discovery/mechmap/tools/a3_adopt_selftest.py"
    hb = S.head_bytes(tool)
    errs += [] if hb is not None and hb.replace(b"\r\n", b"\n") == S.lf_bytes(os.path.join(P.ROOT, *tool.split("/"))) \
        else ["head_bytes of a never-edited tool file is not its bytes"]
    errs += [] if S.head_bytes("discovery/mechmap/tools/no-such-file.py") is None else ["head_bytes of an absent path"]
    return errs, (f"SUBUNIT_HOLD: {len(sub)} is_subunit cases, {len(cases)} one-end fixtures "
                  f"({sum(1 for v in cases.values() if v[1])} held), a line without mentions refused; compose: "
                  f"lines {sh['lines_held']} -> rows {sh['rows_held']}, held by reason {c['rows_held']['by_reason']}; "
                  f"--replace refuses {', '.join(refusals)} (store untouched), accepted when all match "
                  f"({c['new_statements']} admitted, was 3); head_bytes on the repo's git")


def check15(ctx):
    errs = []
    VP, VC = "var:uniprot:P00009|SYN|activity", "var:cl:C1|SYN|firing"
    oe = {VP: "uniprot:P00009", "var:fam:F1|SYN|level": "fam:F1", "var:cl:C1": "cl:C1",
          "uniprot:P00009": "uniprot:P00009", G: G, None: None}
    errs += [f"object_entity({k!r})" for k, v in oe.items() if S.object_entity(k) != v]
    kinds = {"chembl:CHEMBL7": "DRUG", "chembl:CHEMBL8": "SMALL_MOLECULE", "ps:S1": "PROTEIN_STATE",
             "uniprot:P00009": "PROTEIN", "fam:F1": "FAMILY", G: "GROUP", "cx:COMPLEX:S1": "COMPLEX",
             "cl:C1": "CELL_POPULATION", VP: "VARIABLE", VC: "VARIABLE"}

    def line(obj, rel="AGONIZES", sid="S-t"):
        return {"stmt_id": sid, S.BLOCK_KEY: {"row": "SYN:4:0"}, "relation": rel, "subject": {"id": "chembl:CHEMBL7"},
                "object": {"id": obj}}

    def ts(obj, rel="AGONIZES"):
        x = S.target_shape(line(obj, rel), kinds)
        return None if x is None else x["sub_rules"]
    cases = {"a DRUG object held": (ts("chembl:CHEMBL7"), ["TS-1"]),
             "a SMALL_MOLECULE object held": (ts("chembl:CHEMBL8"), ["TS-1"]),
             "a PROTEIN_STATE object held": (ts("ps:S1", "MODULATES_NEGATIVELY"), ["TS-1"]),
             "a var: of a CELL_POPULATION held": (ts(VC), ["TS-1"]),
             "an object with no entity line held": (ts("uniprot:P99999"), ["TS-1"]),
             "a var: whose entity has no line held": (ts("var:uniprot:P99999|SYN|level"), ["TS-1"]),
             "a PROTEIN object kept": (ts("uniprot:P00009"), None),
             "a FAMILY object kept": (ts("fam:F1", "ANTAGONIZES"), None),
             "a GROUP object kept": (ts(G, "BINDS"), None),
             "a COMPLEX object kept": (ts("cx:COMPLEX:S1", "INHIBITS_TRANSPORT"), None),
             "AGONIZES on a var: of a PROTEIN kept": (ts(VP), None),
             "MODULATES_NEGATIVELY on a var: held": (ts(VP, "MODULATES_NEGATIVELY"), ["TS-2"]),
             "MODULATES_POSITIVELY on a var: held": (ts(VP, "MODULATES_POSITIVELY"), ["TS-2"]),
             "MODULATES_NEGATIVELY on a PROTEIN kept": (ts("uniprot:P00009", "MODULATES_NEGATIVELY"), None),
             "MODULATES_POSITIVELY on a var: of a CELL_POPULATION both": (ts(VC, "MODULATES_POSITIVELY"),
                                                                          ["TS-1", "TS-2"])}
    errs += [f"{what}: {got} (want {want})" for what, (got, want) in cases.items() if got != want]
    errs += [] if S.target_shape(line(VC, "MODULATES_POSITIVELY"), kinds) == {
        "stmt_id": "S-t", "row": "SYN:4:0", "relation": "MODULATES_POSITIVELY", "id": VC, "entity": "cl:C1",
        "object_kind": "VARIABLE", "entity_kind": "CELL_POPULATION", "sub_rules": ["TS-1", "TS-2"]} else ["line record"]
    tl, th_ids = S.target_shape_hold([line(VC), line("uniprot:P00009", sid="S-k")], kinds)
    errs += [] if th_ids == {"S-t"} and [x["stmt_id"] for x in tl] == ["S-t"] else ["target_shape_hold"]
    # finish and compose (D-232 (1)) on the target variant
    mm, runs = make_mm(ctx["tmp"], "target")
    errs += [f"run{k} rc {rc}" for k, (rc, _o) in zip((1, 2), runs) if rc != 0]
    ek = S.entity_kinds(mm, [dict(E2, kind="DRUG"), EG])
    errs += [] if ek == {E1["id"]: "DRUG", E2["id"]: "PROTEIN", G: "GROUP"} else [f"entity_kinds {ek}"]
    out1 = os.path.join(S.run_dir(mm, 1), S.BLOCK_KEY)
    raw1 = {json.loads(x)["stmt_id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[0]))}
    eraw1 = {json.loads(x)["id"]: x for x in B.raw_lines(os.path.join(out1, S.NEW_FILES[1]))}
    rc, o = quiet(S.compose, mm)
    store = S.path(mm, "store")
    st, en = (B.read_bytes(os.path.join(store, n)) for n in S.STORE_FILES[:2])
    man = json.loads(rd(os.path.join(store, "manifest.json")))
    c, th, rows = man["counts"], man["target_shape_hold"], man["rows"]
    errs += [] if rc == 0 and has(o, "TARGET_SHAPE_HOLD lines 2") else [f"compose rc {rc}"]
    errs += [] if st == jl([B1, B2]) + raw1["S-n1"] else ["store statements"]
    errs += [] if en == jl([E1, E2]) + eraw1[EDA["id"]] + eraw1[VE2["id"]] else ["store entities (filtering)"]
    got = {"rows_by_outcome": c["rows_by_outcome"], "rows_held": c["rows_held"], "new_statements": c["new_statements"],
           "new_entity_lines": c["new_entity_lines"], "f2_held_lines": c["f2_held_lines"],
           "subunit_held_lines": c["subunit_held_lines"], "target_shape_held_lines": c["target_shape_held_lines"],
           "held_lines": c["held_lines"], "rsi11": c["rsi11"], "both": c["both_blocks"]["target_shape_held_lines"],
           "th": {k: th[k] for k in ("target_kinds", "ts2_relations", "lines_held", "rows_held", "by_sub_rule")},
           "lines": [(x["stmt_id"], x["relation"], x["entity"], x["object_kind"], x["entity_kind"], x["sub_rules"],
                      x["row"]) for x in th["lines"]],
           "QC": {k: rows[QC].get(k) for k in ("outcome", "held", "added", "f2_held", "target_shape_held")},
           "QF": {k: rows[QF].get(k) for k in ("outcome", "held", "added", "target_shape_held")},
           "QA": {k: rows[QA].get(k) for k in ("outcome", "added", "target_shape_held")}}
    errs += diffs(got, {
        "rows_by_outcome": {"ADMITTED": 1, "HELD": 5, "LISTED": 1},
        "rows_held": {"n": 5, "by_reason": {"F2_HOLD": 2, "F2_HOLD+TARGET_SHAPE_HOLD": 1, "TARGET_SHAPE_HOLD": 1,
                                            "UNRESOLVED": 1}},
        "new_statements": 1, "new_entity_lines": 2, "f2_held_lines": 3, "subunit_held_lines": 0,
        "target_shape_held_lines": 2, "held_lines": 5, "rsi11": {"statements": 3, "entities": 4, "drug_entities": 1},
        "both": 0,
        "th": {"target_kinds": list(S.TARGET_KINDS), "ts2_relations": list(S.TS2_RELATIONS),
               "lines_held": ["S-n3", "S-n5"], "rows_held": [QC, QF], "by_sub_rule": {"TS-1": 1, "TS-2": 1}},
        "lines": [("S-n3", "PARTIAL_AGONIZES", EPS["id"], "PROTEIN_STATE", "PROTEIN_STATE", ["TS-1"], QC),
                  ("S-n5", "MODULATES_NEGATIVELY", E2["id"], "VARIABLE", "PROTEIN", ["TS-2"], QF)],
        "QC": {"outcome": "HELD", "held": {"F2_HOLD": 1, "TARGET_SHAPE_HOLD": 1}, "added": [], "f2_held": ["S-n4"],
               "target_shape_held": ["S-n3"]},
        "QF": {"outcome": "HELD", "held": {"TARGET_SHAPE_HOLD": 1}, "added": [], "target_shape_held": ["S-n5"]},
        "QA": {"outcome": "ADMITTED", "added": ["S-n1"], "target_shape_held": []}})
    # metrics (D-232 (1)) and metrics --replace (D-232 (2)); HEAD stood in for
    p = {n: os.path.join(S.path(mm, "runs"), n) for n in ("metrics.json", "REPORT.md")}
    refusals = {"metrics --replace with the files absent": (refused(S.metrics, mm, replace=True, share=fake_share),
                                                            "absent")}

    def alt_share(rows):
        return {"statements": len(rows), "by_grade": {"NONE": len(rows)}, "exact_share": 0.0,
                "exact_or_family_share": 0.0}
    rc, _o = quiet(S.metrics, mm, share=alt_share)
    old = {n: B.read_bytes(q) for n, q in p.items()}
    d = json.loads(old["metrics.json"])
    errs += diffs({"rc": rc, "ts": d["M1"]["target_shape_held_lines"], "by": d["M1"]["target_shape_by_sub_rule"],
                   "rows": {k: d["rows"][k] for k in ("target_shape_held_lines", "held_lines", "admitted_statements")},
                   "report": has(old["REPORT.md"].decode("utf-8"), "TARGET_SHAPE_HOLD lines 2")},
                  {"rc": 0, "ts": 2, "by": {"TS-1": 1, "TS-2": 1},
                   "rows": {"target_shape_held_lines": 2, "held_lines": 5, "admitted_statements": 1}, "report": True})
    refusals["plain metrics over the files"] = (refused(S.metrics, mm, share=fake_share), "metrics writes new only")
    refusals["metrics --replace outside a git work tree"] = (refused(S.metrics, mm, replace=True, share=fake_share),
                                                             "is not HEAD's")
    errs += [] if S.head_of(p["metrics.json"]) is None else ["head_of outside the repo not None"]
    head = dict(old)
    real_head = S.head_of
    S.head_of = lambda q: head.get(os.path.basename(q))
    try:
        put(mm, "runs/RSI-11/REPORT.md", old["REPORT.md"] + b"x\n")
        refusals["metrics --replace on a changed file"] = (refused(S.metrics, mm, replace=True, share=fake_share),
                                                           "REPORT.md is not HEAD's")
        put(mm, "runs/RSI-11/REPORT.md", old["REPORT.md"])
        head["metrics.json"] = old["metrics.json"] + b"\n"
        refusals["metrics --replace when HEAD differs"] = (refused(S.metrics, mm, replace=True, share=fake_share),
                                                           "metrics.json is not HEAD's")
        head["metrics.json"] = old["metrics.json"]
        errs += [] if {n: B.read_bytes(q) for n, q in p.items()} == old else ["the metrics files changed by a refusal"]
        rc, o = quiet(S.metrics, mm, replace=True, share=fake_share)
    finally:
        S.head_of = real_head
    new = {n: B.read_bytes(q) for n, q in p.items()}
    rc2, o2 = quiet(S.metrics, mm, check=True, share=fake_share)
    errs += [] if rc == 0 and has(o, "metrics --replace: removed") and new != old and rc2 == 0 and \
        o2.count("OK ") == 2 else [f"metrics --replace accepted: rc {rc}, then --check rc {rc2}"]
    keep = B.read_bytes(os.path.join(store, "manifest.json"))
    m0 = json.loads(keep)
    del m0["counts"]["target_shape_held_lines"]
    put(store, "manifest.json", m0)
    refusals["metrics on a manifest composed before D-232"] = (refused(S.metrics, mm, check=True, share=fake_share),
                                                               "composed before D-232")
    put(store, "manifest.json", keep)
    # rule_errors on a rule file whose target_shape_hold differs (RULE_SHA stood in for)
    rule = json.loads(rd(S.path(mm, "rule")))
    rule["target_shape_hold"]["target_kinds"] = ["PROTEIN"]
    rule["target_shape_hold"]["ts_2_relations"] = ["MODULATES_NEGATIVELY"]
    rb, keep = B.jbytes(rule), B.read_bytes(S.path(mm, "rule"))
    put(mm, S.RULE_FILE, rb)
    real_sha = S.RULE_SHA
    S.RULE_SHA = B.sha(rb)
    try:
        rerrs = S.rule_errors(mm)
    finally:
        S.RULE_SHA = real_sha
        put(mm, S.RULE_FILE, keep)
    errs += [] if rerrs == [f"{S.RULE_FILE} target_shape_hold.target_kinds",
                            f"{S.RULE_FILE} target_shape_hold.ts_2_relations"] else [f"rule_errors {rerrs}"]
    errs += [] if S.rule_errors(mm) == [] else ["rule_errors on the repo's rule file bytes"]
    errs += [f"refuses {k}: {v}" for k, (v, part) in refusals.items() if not has(v, part)]
    return errs, (f"TARGET_SHAPE_HOLD: {len(oe)} object_entity cases, {len(cases)} one-line fixtures "
                  f"({sum(1 for v in cases.values() if v[1])} held); compose: lines {th['lines_held']} by sub-rule "
                  f"{th['by_sub_rule']} -> rows {th['rows_held']}, held by reason {c['rows_held']['by_reason']}, "
                  f"{c['new_statements']} admitted; metrics' counts; refuses {', '.join(refusals)}; metrics --replace "
                  f"accepted on HEAD's (stood in for), --check OK after it; rule_errors sees target_shape_hold")


ORDER = ((1, check1), (2, check2), (3, check3), (4, check4), (5, check5), (6, check6), (7, check7), (8, check8),
         (9, check9), (10, check10), (11, check11), (12, check12), (13, check13), (14, check14), (15, check15))


def main():
    tmp = tempfile.mkdtemp(prefix="rsi11-store-selftest-")
    root = os.path.normcase(os.path.abspath(P.ROOT))
    if os.path.normcase(os.path.abspath(tmp)).startswith(root + os.sep):
        print(f"rsi11_store_selftest: FAIL, the temp folder {tmp} is inside the repo")
        return 1
    print(f"rsi11_store_selftest: temp folder {tmp} (outside the repo)")
    ctx, passed = {"tmp": tmp}, 0
    try:
        for n, fn in ORDER:
            try:
                errs, what = fn(ctx)
            except Exception as e:  # a crash is a failed check, with where it happened
                tb = traceback.extract_tb(e.__traceback__)[-1]
                errs, what = [f"{type(e).__name__}: {e} ({os.path.basename(tb.filename)}:{tb.lineno})"], "crashed"
            passed += not errs
            print(f"{'ok' if not errs else 'FAIL'} {n}: {what}" + (f" -- {errs[:6]}" if errs else ""))
    finally:
        shutil.rmtree(tmp)
    print(f"rsi11_store_selftest: {passed} of {len(ORDER)} checks pass; temp folder removed")
    return 0 if passed == len(ORDER) else 1


if __name__ == "__main__":
    sys.exit(main())
