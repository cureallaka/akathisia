"""rsi11_store.py — RSI-11's store: R3 binding/agonism/antagonism statements admitted without a quant, labelled
quant-less, on store/rsi2 ($0, offline; owner D-212, orchestrator D-213 rulings 1-8, D-214, D-220, D-222, D-228,
D-232).

Brief discovery/mechmap/HANDOFF-2026-10-25.md T2; rule registry/m05-r3-quantless-v1.json. P4 is closed for the whole
process: a3_pool.install_hook("a3-1") runs at module level before any chain import, then rsi2_store is imported and its
functions are reused (RSI-2's route C, D-213 ruling 1: its table, base, pins and patched; never a copy). The one chain
stage a process runs goes through this file's chain_modules, a copy of rsi2_store.chain_modules (the selftest compares
the two by AST), called at most once per process (chain()).

Commands (from the repo root):
  py -B discovery/mechmap/tools/rsi11_store.py build --run K      one wrapped build -> work/rsi11/runK/ (new only)
  py -B discovery/mechmap/tools/rsi11_store.py compose            run1 == run2 for every file -> store/rsi11/ (new only)
  py -B discovery/mechmap/tools/rsi11_store.py compose --replace  the same over the committed store/rsi11 (D-228 (2))
  py -B discovery/mechmap/tools/rsi11_store.py --check --run K    a fresh runK (K >= 3) == run1; compose ==
                                                                  store/rsi11; the projection check (ruling 7)
  py -B discovery/mechmap/tools/rsi11_store.py metrics            runs/RSI-11/metrics.json + REPORT.md (new only)
  py -B discovery/mechmap/tools/rsi11_store.py metrics --replace  the same over HEAD's two files (D-232 (2))
  py -B discovery/mechmap/tools/rsi11_store.py metrics --check    both rebuilt in memory == the files, byte for byte

build (one process): rsi2_store's pins on its inputs, and this tool's (the 393 VALIDATION_M05 rows of work/rsi2/run1
chain10, store/rsi2 against its manifest, the rule file's sha256 and scope); install_guards; chain_modules; then, as
rsi2_store.build (r3e_store.CLEARED_V5 = the RSI-2 table, rsi10_store.keyed10 wrapped to log every output of the 393
rows, rsi10_store.STORE_RSI9 = store/a3/rsi10; all restored on exit), under rsi5_scope: rsi10_rules.audit("blocked-1"),
admission_table, and around build_chain only validate.check swapped for quantless (ruling 1: the code M05, and only
M05, is dropped when the record's extraction.route is R3, its relation one of vocab-v3's eight quant relations and its
quant None; restored in finally) -> runK/chain10. Then P4's identity check against work/rsi2/run1/chain10 (the
quarantines minus the 393 rows; the shape4 statements minus the new logged lines, byte for byte; the entities a
superset whose extra ids only the new lines use), the rsi11 block (ruling 2; a new line's RSI10_CANDIDATE rsi10 block of
store/rsi2's rules_version is kept beside it, D-220), the wrapper's drops, the entity lines (rsi10_store.entity_lines
against store/rsi2; one may differ from the shape4's only as D-222's group_lines), each row's outcome, and
runK/rsi11/{new-statements.jsonl, new-entities.jsonl, build.json} (no K, path or time inside, so run1 == run2 can
hold for every file). A stop is recorded (status STOPS_RECORDED, exit 3) and compose refuses it.

compose: run1 == run2 (P4), the inputs and tools unchanged, store/rsi2 verified; F2_HOLD (ruling 4, D-214),
SUBUNIT_HOLD (D-228 (1)) and TARGET_SHAPE_HOLD (D-232 (1): TS-1 an object whose entity is not a PROTEIN, FAMILY, GROUP
or COMPLEX, TS-2 a MODULATES_* line on a var: object) over the new lines, each line's quote read in-process only
(never written or printed); store/rsi11 = store/rsi2's bytes + the admitted lines, and store/rsi2's entity lines + the
new ones an admitted line uses; the manifest (base store/rsi2). It refuses an existing store/rsi11; --replace (D-228
(2)) instead requires one that holds exactly its three files, statements and entities hashing (LF) to its manifest's
sha256 and the manifest equal to HEAD's (git show HEAD:discovery/mechmap/store/rsi11/manifest.json), else refuses; the
new files are composed in memory first, and only then are the three removed and written anew. metrics --replace
(D-232 (2)) likewise requires runs/RSI-11/metrics.json and REPORT.md each equal to HEAD's (LF bytes), else refuses.
Exit 0 OK, 1 refused, 2 usage, 3 stops recorded.
"""
import argparse
import collections
import contextlib
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: the P1 hook before any chain import (a3_adopt_selftest.py check 3)

import rsi2_store as B  # noqa: E402  (its own install_hook("a3-1") is a repeat and returns, a3_pool.py:225-231)
import a3_store as A3  # noqa: E402  (installs nothing on import: install_guards, closed_modules_loaded)
import a3_m3 as M  # noqa: E402  (installs nothing on import: read_rows, compare_rows, drug_ids, cnt)
import rsi2_table as TB  # noqa: E402  (stdlib only: identity_keys, key_hits)
import validate as V  # noqa: E402  (stdlib + mmlib: check, the module attribute every check site reaches)
import validate_v3 as V3  # noqa: E402  (stdlib + mmlib: VOCAB, check -> v2.check, validate_v3.py:50-52)

VERSION = "rsi11-store/v1"
SCHEMA = "mechmap/rsi11-store/v1"
BUILD_SCHEMA = "mechmap/rsi11-build/v1"
METRICS_SCHEMA = "mechmap/rsi11-metrics/v1"
VARIANT = B.VARIANT
BRIEF = "discovery/mechmap/HANDOFF-2026-10-25.md"
DESIGN = ("the brief's §1 (D-213 rulings 1-8, D-214), D-220, D-222, D-228, D-232 and R11-S's design note "
          "work/rsi11/t2-design.md (gitignored)")
RULE = "m05-r3-quantless-v1"
RULE_FILE = "registry/m05-r3-quantless-v1.json"
RULE_SHA = "5c330ef93b5d5bfd5e13d927da7790598f27ccbf4fc6277f6a5d330bafbc9036"  # (LF) after D-232
LABEL = "RSI11_CANDIDATE"
BLOCK_KEY = "rsi11"
QUANT_STATUS = "QUANTLESS"
F2_HOLD = "F2_HOLD"
SUBUNIT_HOLD = "SUBUNIT_HOLD"
# D-228 (1): a bare Greek-letter subunit designation, on the name key (key() spells the Greek letters out)
SUBUNIT_RE = re.compile(r"^(alpha|beta|gamma|delta|kappa|mu)[ -]?\(?[0-9]*[a-z]?\)?$")
SUBUNIT_KINDS = ("PROTEIN", "PROTEIN_FAMILY_OR_COMPLEX", "PROTEIN_STATE")  # an end's entity kind
SUBUNIT_XKINDS = ("PROTEIN", "PROTEIN_FAMILY_OR_COMPLEX")  # an end's extraction kind
TARGET_SHAPE_HOLD = "TARGET_SHAPE_HOLD"
TARGET_KINDS = ("PROTEIN", "FAMILY", "GROUP", "COMPLEX")  # D-232 TS-1: the object's entity kinds a line keeps
TS2_RELATIONS = ("MODULATES_NEGATIVELY", "MODULATES_POSITIVELY")  # D-232 TS-2: held on a var: object
VAR = "var:"  # a variable id: var:<entity>|<place>|<variable>; its entity is the part before the first |
M05_REASON = "VALIDATION_M05"
ROUTE = "R3"
BLOCK10 = "rsi10"
LABEL10 = "RSI10_CANDIDATE"  # D-220: the one rsi10 label a new line may keep; its rules_version is read from store/rsi2
MM = B.MM
PARTS = B.PARTS
SHAPE4 = B.SHAPE4
STORE_FILES = B.STORE_FILES
STRIP = B.STRIP
NEW_FILES = ("new-statements.jsonl", "new-entities.jsonl", "build.json")
REL = {"ref": ("work", "rsi2", "run1", "chain10"), "base": ("store", "rsi2"), "work": ("work", "rsi11"),
       "store": ("store", "rsi11"), "runs": ("runs", "RSI-11"), "rule": tuple(RULE_FILE.split("/"))}
QUANT_V3 = tuple(sorted(r for r, v in V3.VOCAB["relations"].items() if v.get("quant")))
F2_KINDS = ("DRUG", "SMALL_MOLECULE")
ENDS = (("SUBJECT", "subject"), ("OBJECT", "object"))
INPUTS = B.INPUTS + ("store/rsi2/manifest.json", "store/rsi2/statements-b.jsonl", "store/rsi2/entities.jsonl",
                     RULE_FILE, "registry/vocab-v3.json",
                     "work/rsi2/run1/chain10/build/r3e/work/quarantine.jsonl",
                     "work/rsi2/run1/chain10/build/r3f/work/quarantine.jsonl",
                     "work/rsi2/run1/chain10/build-rsi4-shape/statements-b.jsonl",
                     "work/rsi2/run1/chain10/build-rsi4-shape/entities.jsonl",
                     "work/rsi2/run1/chain10/build-rsi4-shape/quarantine-counts.json")
TOOLS = dict(B.TOOLS, build=B.TOOLS["build"] + ("rsi11_store.py",),
             rsi11=("a3_m3.py", "rsi2_table.py", "validate.py", "validate_v3.py", "r3_resolve.py"))
# brief F1 and §2, R11-T's V4 (on disk): the rows in scope, rsi2 run1 chain10's quarantine rows held VALIDATION_M05
PINS = {"rows": 393, "qkeys": 393, "by_part": {"r3e": 372, "r3f": 21},
        "by_run": {"P3A": 249, "P3C": 101, "P3E": 22, "P5N": 21},
        "by_relation": {"AGONIZES": 128, "ANTAGONIZES": 200, "BINDS": 17, "INHIBITS_TRANSPORT": 13,
                        "MODULATES_NEGATIVELY": 14, "MODULATES_POSITIVELY": 12, "PARTIAL_AGONIZES": 9}}
REF_QUARANTINE = {"r3e": "2b833bd24e96eed0fec8c344ceea9caf04f038d7d05f8d065312c28b3d3e95e5",
                  "r3f": "10f4036f8a5e68e86f681f50f81bdf4bd1d58b827fa6de630067200713aad664"}
# brief F6: store/rsi2/manifest.json
BASE = {"base": "store/a3/rsi10", "schema": "mechmap/rsi2-store/v1", "version": "rsi2-store/v1.1",
        "counts": {"statements": 2185, "entities": 831, "drug_entities": 165}}
# D-220: the dropped stmt_ids that are new lines, one per row in scope; recorded, not a stop. 389 (brief §1 ruling 1) is
# m05-yield's name-deduplicated count of the same rows, not a count of this build's lines.
DROPS_EXPECTED = 393
RULING = {"D-212": "[…].",
          "D-213": "ruling 1: RSI-2's route C by import of rsi2_store, validate.check swapped around build_chain only, "
                   "M05 only dropped (route R3, a vocab-v3 quant relation, quant None); ruling 2: quant stays null, "
                   "block key rsi11 {label RSI11_CANDIDATE, quant_status QUANTLESS, rule, row}; ruling 3: a row "
                   "newly held by another code stays quarantined; ruling 4: F2_HOLD in the compose, new lines only; "
                   "ruling 7: the projection check; ruling 8: the engine preconditions are recorded, not acted on",
          "D-214": "F2_HOLD (c) is containment: a line is held unless every content word of the long form is in the "
                   "key of the id's label; no definition found holds it",
          "D-217": "T2 in two sessions: T2a this tool (offline), T2b its selftest",
          "D-220": "a new line whose only block is rsi10, labelled RSI10_CANDIDATE with the rules_version store/rsi2's "
                   "RSI10_CANDIDATE lines carry (read at build time), is admitted with its rsi10 block kept and the "
                   "rsi11 block added; any other block, label or rules version stops; drops.extra lists the dropped "
                   "stmt_ids that are not new lines (never a stop); 393 new lines expected (one per row), not 389",
          "D-222": "a new entity line may differ from the new shape4's line for its id only when it is RSI-10's "
                   "pair-list line for the id as rsi10_store.entity_lines gives it, the shape4's line is exactly the "
                   "placeholder {id, kind null, label null}, and only both-block lines (D-220) use the id; every other "
                   "mismatch stops; build.json and the manifest list them (group_lines: id, kind, label)",
          "D-228": "(1) SUBUNIT_HOLD, new lines only, in the compose beside F2_HOLD: a line is held when an end whose "
                   "entity kind is PROTEIN, PROTEIN_FAMILY_OR_COMPLEX or PROTEIN_STATE (or whose extraction kind is "
                   "PROTEIN or PROTEIN_FAMILY_OR_COMPLEX) has a mention whose name key is a bare Greek-letter subunit "
                   "designation (SUBUNIT_RE); its qkey keeps reason SUBUNIT_HOLD, as F2_HOLD; base lines are never "
                   "touched. (2) compose --replace removes the three committed store/rsi11 files only when statements "
                   "and entities hash (LF) to the sha256 the existing manifest records and the manifest equals "
                   "HEAD's; otherwise it refuses; then it composes as compose",
          "D-232": "(1) TARGET_SHAPE_HOLD, new lines only, in the compose beside F2_HOLD and SUBUNIT_HOLD (base lines "
                   "never touched): TS-1 holds a new line whose object's entity (a var: id read as the entity before "
                   "its first |) is not of kind PROTEIN, FAMILY, GROUP or COMPLEX in the entities the compose uses; "
                   "TS-2 also holds a MODULATES_POSITIVELY or MODULATES_NEGATIVELY line whose object is a var: id; the "
                   "held reason is TARGET_SHAPE_HOLD with the sub-rule per line, counted like the other holds (SPEC "
                   "App. B lines 1112-1122). (2) metrics --replace rewrites runs/RSI-11/metrics.json and REPORT.md "
                   "only when each equals git show HEAD:<path>; otherwise it refuses; plain metrics still refuses "
                   "existing files"}
CHOICES = ["A logged line whose stmt_id is in rsi2 run1 chain10's shape4 is listed CHAIN10, one whose stmt_id is a "
           "store/rsi2 line's is listed BASE; neither is added. rsi2_store's QUOTE (D-164) and MULTI_CONFLICT "
           "(D-186) tests are not applied: they belong to RSI-2's table rows, not to the M05 rows.",
           "A new line must carry quant null (the key present), extraction.route R3, a vocab-v3 quant relation, no "
           "rsi2 or rsi11 block and panel.state NOT_JUDGED; an rsi10 block only with label RSI10_CANDIDATE and the "
           "rules_version of store/rsi2's RSI10_CANDIDATE lines (exactly one, read at build time), kept beside the "
           "rsi11 block and counted under both_blocks (D-220); anything else is a stop.",
           "A scope row on RSI-10's pair list is not a stop by itself (D-220): the rows on the pair list must be "
           "exactly the rows whose new lines keep an rsi10 block, else a stop.",
           "A new line whose stmt_id or derivation.content_id equals a store/rsi2 line's stmt_id or content_id is "
           "added and named under content_shared (as rsi2_store).",
           "The wrapper's drops are summarised by distinct stmt_id and recorded, not a stop: those that are new lines "
           "(expected 393, one per row; D-220) and, under extra, those that are not (stmt_id, relation, the row when "
           "the log has it, else null); a row still VALIDATION_M05 after the build is a stop (the wrapper did not "
           "reach it).",
           "A row's outcome: ADMITTED (>= 1 added line), LISTED (lines, every one listed), HELD (no shape4 line; its "
           "quarantine lines by reason, ruling 3); anything else is a stop. In the compose an ADMITTED row whose "
           "every added line F2_HOLD holds becomes HELD with reason F2_HOLD; a row with some held lines stays "
           "ADMITTED and lists them under f2_held.",
           "F2_HOLD tests an end when its entity kind (the build's shape4 entities) or its extraction kind (rsi2 "
           "run1's quarantine row of the line's rsi11.row) is DRUG or SMALL_MOLECULE, and every distinct mention of "
           "that role in the build's mentions.jsonl for the line's stmt_id; one held mention holds the line.",
           "F2_HOLD (b): primary when r3_resolve's name key of the mention equals that of the id's label in the "
           "build's shape4 entities (a None or missing label keys as the empty string).",
           "F2_HOLD (c): the long forms are Schwartz-Hearst's findBestLongForm over the at most min(|A| + 5, 2|A|) "
           "whitespace words before each exact \"(<ABBR>)\" in the line's own quote (the build's work "
           "statements.jsonl, matched by quote_sha256); S-H's later acceptance tests are not applied. Content words "
           "are the alnum runs of the long form's name key with >= 3 letters; contained = every content word is a "
           "word of the label's key (membership, not substring); a long form with no content word is not "
           "contained. A line is held unless primary, or every definition found yields a contained long form (a "
           "definition with no long form, or no definition, holds it).",
           "Entity lines: rsi10_store.entity_lines against store/rsi2 (STORE_RSI9 for that call only); compose keeps "
           "those an admitted line uses (ids_used) and refuses an id an admitted line uses that neither store/rsi2 "
           "nor a kept line defines.",
           "A non-var entity line that is not the new shape4's line for its id is a stop (rsi2_store.entity_block), "
           "except D-222's group_lines (RSI-10's pair-list line, the shape4's null placeholder, only both-block "
           "lines using the id), as the base's one GROUP line; build.json lists them, and the manifest lists the "
           "build's with counts.group_lines (candidates, and new_entity_lines: those an admitted line uses).",
           "compose refuses unless run1 and run2 are OK with the same files and sha256, the inputs and tools "
           "unchanged and store/rsi2 equal to its manifest.",
           "SUBUNIT_HOLD (D-228): an end is tested when its entity kind (the build's shape4 entities) is one of "
           "SUBUNIT_KINDS or its extraction kind (rsi2 run1's quarantine row of the line's rsi11.row) one of "
           "SUBUNIT_XKINDS; every distinct mention of that role in the build's mentions.jsonl whose name key "
           "SUBUNIT_RE matches is listed and holds the line. A line both holds hold is listed under each "
           "(f2_held, subunit_held); a row whose every added line is held becomes HELD, its held lines counted by "
           "reason (held_before_f2 keeps the build's held); a row with some held lines stays ADMITTED.",
           "compose --replace (D-228): store/rsi11 must hold exactly its three files, statements-b.jsonl and "
           "entities.jsonl hashing (LF) to the sha256 its manifest records, and the manifest's LF bytes must equal "
           "HEAD's (git show HEAD:<its path from the repo root>, local git; a store outside the repo has none); "
           "else a refusal. The new files are composed in memory first and the check repeated; only then are the "
           "three files and the folder removed and the new files written (new only).",
           "TARGET_SHAPE_HOLD (D-232): the kinds are read from the entities the compose uses, store/rsi2's entity "
           "lines first, then run1's new entity lines for the ids store/rsi2 lacks (all of them, before any hold), "
           "not from the build's shape4 entities, whose cx: GROUP lines are D-222's null placeholders; an object's "
           "entity is its id, or for a var: id the text between var: and the first |; an entity with no line has no "
           "kind and TS-1 holds the line. A line TS-1 and TS-2 both hold lists both sub-rules and counts once; a "
           "line also held by F2_HOLD or SUBUNIT_HOLD is listed under each (target_shape_held), and a row whose "
           "every added line is held becomes HELD with its held lines counted by reason, as SUBUNIT_HOLD.",
           "metrics --replace (D-232): runs/RSI-11/metrics.json and REPORT.md must each exist and their LF bytes "
           "equal HEAD's (git show HEAD:<path from the repo root>, local git; a file outside the repo has none), "
           "else a refusal; the new files are computed in memory first and the check repeated; only then are the "
           "two removed and written anew (new only). Plain metrics still refuses an existing file."]
INERT = ("RSI-11: inert; no engine loads store/rsi11 (ruling 8: before one does, quant_status must survive "
         "rsi10_store's STRIP of block keys and quant-less R3 lines must be date-gated). New paths only (brief P1): "
         "the base lines are store/rsi2's byte for byte; every new line carries rsi11.label RSI11_CANDIDATE, "
         "quant_status QUANTLESS, the rule and its row qkey; quant stays null.")
P4_CLOSED = ("[…] at module level, a3_store.install_guards, "
             "patch_chain through this file's chain_modules)")
PROSE = (
    "RSI-11 admits the R3 binding, agonism and antagonism statements that M05 alone held (R3 never extracts a quant)",
    "on store/rsi2 as an inert rsi11 block (owner D-212; D-213 rulings 1-8; D-214). Every block line carries",
    "rsi11.label RSI11_CANDIDATE, quant_status QUANTLESS, the rule m05-r3-quantless-v1 and its row qkey; quant stays",
    "null.",
    "",
    "M1 counts the composed store against store/rsi2; its quarantine rows compare rsi2 run1 chain10's build with this",
    "build (VALIDATION_M05 after: expected 0). Rows newly held by another code stay quarantined (ruling 3); a new line",
    "whose abbreviation end F2_HOLD holds (ruling 4, D-214), or whose protein end's mention is a bare Greek-letter",
    "subunit (SUBUNIT_HOLD, D-228), or whose object is not a molecular target (TARGET_SHAPE_HOLD, D-232: TS-1 an",
    "object whose entity is not a PROTEIN, FAMILY, GROUP or COMPLEX, TS-2 a MODULATES_* line on a variable), is held,",
    "not admitted. M2 grades the block's (subject, object, sign) against store/v3's R1 records beside the baseline",
    "share; it is reported, not a gate. M3 must be 0 lost and 0 changed, the gained ids being the block's. M4 is $0.",
    "validate.py --projection reports M05 on every new line by design (ruling 7); rsi11_store.py --check requires",
    "exactly that and no other code. No engine loads store/rsi11 (ruling 8). The new mention -> id pairs (ruling 5)",
    "and a relation sample (ruling 6) are checked blind by the orchestrator before adoption.",
)

Stop = B.Stop  # one refusal type: rsi2_store's raises are this tool's


def path(mm, key, *more):
    return os.path.join(mm, *REL[key], *more)


def run_dir(mm, k):
    return path(mm, "work", f"run{k}")


def lf_bytes(p):
    return B.read_bytes(p).replace(b"\r\n", b"\n")


def inputs_sha256(mm):
    return {r: B.sha_lf(os.path.join(mm, *r.split("/"))) for r in INPUTS}


def tools_sha256():
    return {k: {n: B.sha_lf(os.path.join(HERE, n)) for n in v} for k, v in TOOLS.items()}


# ---------------------------------------------------------------- copies (the selftest compares each by AST)
def chain_modules(variant):
    import rsi6_rules as R
    import r3_store as rs
    import r3_resolve as rr
    import net
    P.patch_chain(variant, R, rs, rr, net)
    return R, net


def chain():
    """The process's one chain stage: this file's chain_modules once, stored where rsi2_store.chain() looks, so that
    patch_chain never runs twice; then rsi2_store.chain() (no P4-closed module loaded)."""
    if "R" not in B._CHAIN:
        B._CHAIN["R"], B._CHAIN["net"] = chain_modules(VARIANT)
    return B.chain()


# r3_resolve.GREEK and r3_resolve.key (r3_resolve.py:46, :55-62), the name key of ruling 4 (b) and (c)
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "Δ": "delta",
         "κ": "kappa", "μ": "mu", "µ": "mu"}


def key(s):
    """The name key (module docstring)."""
    t = unicodedata.normalize("NFKC", str(s or ""))
    for g, w in GREEK.items():
        t = t.replace(g, w)
    t = t.casefold()
    t = re.sub("[\\-‐-―]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- the wrapper (ruling 1)
def quantless(orig, drops):
    """validate.check's stand-in: orig(s, projection), unchanged, except that the code M05, and only M05, is dropped
    when the record's extraction.route is R3, its relation one of vocab-v3's eight quant relations and its quant None
    (a partly filled quant keeps M05); every other code is returned as before, so the callers still raise it. Each
    drop is recorded {stmt_id, relation, kept}."""
    def check(s, projection=False):
        errs = orig(s, projection)
        if not any(e[0] == "M05" for e in errs):
            return errs
        if (s.get("extraction") or {}).get("route") != ROUTE or s.get("relation") not in QUANT_V3 or \
                "quant" not in s or s["quant"] is not None:
            return errs
        kept = [e for e in errs if e[0] != "M05"]
        drops.append({"stmt_id": s.get("stmt_id"), "relation": s.get("relation"), "kept": sorted({e[0] for e in kept})})
        return kept
    check.rsi11_wrapped = orig
    return check


@contextlib.contextmanager
def m05_dropped(v, v3, drops, state):
    """validate.check -> quantless(validate.check), restored in finally (also on an error). Refuses a nested swap and a
    validate_v3 whose v2 is not v; state records whether validate.check was restored and whether validate_v3.check is
    still the object seen at entry."""
    orig, v3check = v.check, v3.check
    if getattr(orig, "rsi11_wrapped", None) is not None:
        raise Stop("validate.check is already wrapped")
    if v3.v2 is not v:
        raise Stop("validate_v3.v2 is not the module validate")
    v.check = quantless(orig, drops)
    try:
        yield
    finally:
        v.check = orig
        state["restored"] = v.check is orig
        state["v3_unchanged"] = v3.check is v3check


def drops_summary(drops, new_ids, logged):
    """The wrapper's drops by distinct stmt_id: relations, the other codes they kept (ruling 3); those that are new
    lines (expected 393, one per row; D-220) and, under extra, those that are not: stmt_id, relation and the row when
    logged = {stmt_id: its first log entry} has it, else null (ids only; recorded, never a stop)."""
    rel, kept = {}, collections.defaultdict(set)
    for d in drops:
        rel.setdefault(d["stmt_id"], d["relation"])
        kept[d["stmt_id"]].update(d["kept"])
    new = set(new_ids)
    extra = [{"stmt_id": s, "relation": rel[s], "row": logged[s]["qkeys"][0] if s in logged else None}
             for s in sorted(rel, key=str) if s not in new]
    return {"calls": len(drops), "stmt_ids": len(rel), "new_lines": len(set(rel) & new),
            "expected_new_lines": DROPS_EXPECTED, "extra": extra,
            "stmt_id_missing": sum(1 for d in drops if not d["stmt_id"]), "by_relation": M.cnt(rel.values()),
            "with_other_codes": sum(1 for v in kept.values() if v), "other_codes": M.cnt(c for v in kept.values() for c in v),
            "new_lines_not_dropped": sorted(new - set(rel))}


# ---------------------------------------------------------------- inputs, scope and pins (json only)
def m05_rows(mm):
    """The rows in scope: rsi2 run1 chain10's quarantine rows held VALIDATION_M05, in part and file order, with their
    relation and their ends' extraction kinds."""
    out = []
    for part in PARTS:
        for q in B.quarantine_lines(path(mm, "ref", "build"), part):
            if q.get("reason") != M05_REASON:
                continue
            st = q.get("statement") or {}
            out.append({"qkey": B.qkey(q), "part": part, "run": q["run"], "pmid": str(q["pmid"]),
                        "relation": st.get("relation"),
                        "kinds": {end: (st.get(end) or {}).get("kind") for _role, end in ENDS}})
    return out


def m05_counts(scope):
    return {"rows": len(scope), "qkeys": len({s["qkey"] for s in scope}), "by_part": M.cnt(s["part"] for s in scope),
            "by_run": M.cnt(s["run"] for s in scope), "by_relation": M.cnt(str(s["relation"]) for s in scope)}


def base_verified(mm):
    """[] when store/rsi2's statements and entities equal its manifest's files (LF bytes, lines, sha256) and the
    manifest's base, schema, version and counts are brief F6's."""
    with open(path(mm, "base", "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    errs = [f"store/rsi2/manifest.json {k}" for k in ("base", "schema", "version") if man.get(k) != BASE[k]]
    if (man.get("counts") or {}).get("rsi2") != BASE["counts"]:
        errs.append("store/rsi2/manifest.json counts.rsi2")
    files = man.get("files") or []
    if sorted(e.get("file") for e in files) != sorted(STORE_FILES[:2]):
        errs.append("store/rsi2/manifest.json files")
    for e in files:
        b = lf_bytes(path(mm, "base", e["file"]))
        if B.sha(b) != e.get("sha256") or len(b) != e.get("bytes") or \
                len(B.raw_lines(path(mm, "base", e["file"]))) != e.get("lines"):
            errs.append(f"store/rsi2/{e['file']}")
    return errs


def rule_errors(mm):
    """The rule file pinned by sha256 (LF), and this tool's constants equal to its scope and label."""
    if B.sha_lf(path(mm, "rule")) != RULE_SHA:
        return [f"{RULE_FILE} sha256 (LF) is not RULE_SHA"]
    with open(path(mm, "rule"), encoding="utf-8") as f:
        r = json.load(f)
    lab, sc, sub = r.get("label") or {}, r.get("scope") or {}, r.get("subunit_hold") or {}
    ts = r.get("target_shape_hold") or {}
    return [f"{RULE_FILE} {m}" for c, m in (
        (sub.get("pattern") == SUBUNIT_RE.pattern, "subunit_hold.pattern"),
        (tuple(sub.get("entity_kinds") or ()) == SUBUNIT_KINDS, "subunit_hold.entity_kinds"),
        (tuple(sub.get("extraction_kinds") or ()) == SUBUNIT_XKINDS, "subunit_hold.extraction_kinds"),
        (tuple(ts.get("target_kinds") or ()) == TARGET_KINDS, "target_shape_hold.target_kinds"),
        (tuple(ts.get("ts_2_relations") or ()) == TS2_RELATIONS, "target_shape_hold.ts_2_relations"),
        (r.get("rule") == RULE, "rule"), (sc.get("code_dropped") == "M05", "scope.code_dropped"),
        (tuple(sc.get("relations") or ()) == QUANT_V3, "scope.relations != vocab-v3's quant set"),
        (len(QUANT_V3) == 8, "vocab-v3 quant relations are not 8"), (lab.get("block_key") == BLOCK_KEY, "label.block_key"),
        (lab.get("marker") == LABEL, "label.marker"), (lab.get("quant_status") == QUANT_STATUS, "label.quant_status"),
        (lab.get("rule") == RULE, "label.rule")) if not c]


def pin_errors(mm, scope):
    c = m05_counts(scope)
    errs = [f"{k} {c.get(k)!r} (pinned {v!r})" for k, v in PINS.items() if c.get(k) != v]
    errs += [f"rsi2 run1 chain10 {p} quarantine sha256" for p, h in REF_QUARANTINE.items()
             if B.sha_lf(path(mm, "ref", "build", p, "work", "quarantine.jsonl")) != h]
    return c, errs + base_verified(mm) + rule_errors(mm)


# ---------------------------------------------------------------- the build (one process)
def group_lines(T, lines, ents, shape4):
    """D-222: the new entity lines that may differ from the new shape4's line for their id, as {id, kind, label} by id.
    All three must hold: the line is RSI-10's pair-list line for the id (rsi10_store.ENT, as entity_lines gives it),
    the shape4's line is exactly the placeholder {id, kind null, label null}, and every new line that uses the id
    (rsi10_store.ids_used) is a both-block line (D-220). Any other difference stays rsi2_store.entity_block's stop."""
    built = {i: e for i, (_b, e) in B.entity_rows(os.path.join(shape4, "entities.jsonl")).items()}
    out = []
    for e in ents:
        i = e["id"]
        if i.startswith("var:") or built.get(i) == e:
            continue
        users = [x for x in lines if i in T.ids_used(x)]
        if i in T.ENT and e == T.ENT[i] and built.get(i) == {"id": i, "kind": None, "label": None} and users and \
                all(BLOCK10 in x and BLOCK_KEY in x for x in users):
            out.append({"id": i, "kind": e.get("kind"), "label": e.get("label")})
    return sorted(out, key=lambda g: g["id"])


def entity_block(T, mm, lines, shape4):
    """rsi2_store.entity_block with rsi10_store.STORE_RSI9 -> store/rsi2 for this call only (restored, also on an
    error): (the entity lines of ids the new lines use that store/rsi2 lacks, stops, group_lines); the "not the new
    shape4's line" stop of an id group_lines accepts (D-222), and only that stop, is removed."""
    old = T.STORE_RSI9
    T.STORE_RSI9 = path(mm, "base")
    try:
        ents, stops = B.entity_block(T, lines, shape4)
    finally:
        T.STORE_RSI9 = old
    group = group_lines(T, lines, ents, shape4)
    ok = {f"entity {g['id']}: not the new shape4's line" for g in group}
    return ents, [s for s in stops if s not in ok], group


def build(k, mm=MM):
    run = run_dir(mm, k)
    if k < 1:
        raise Stop("--run needs K >= 1")
    if os.path.exists(run):
        raise Stop(f"{B.rel(mm, run)} exists (build writes new only)")
    _scope2, counts2, qrows2 = B.scope_counts(mm)
    errs = B.pin_errors(counts2, qrows2) + B.base_verified(mm) + \
        ([] if B.sha_lf(B.path(mm, "pool")) == B.POOL_SHA else ["pool U"])
    scope = m05_rows(mm)
    counts, errs11 = pin_errors(mm, scope)
    if errs + errs11:
        raise Stop("pins: " + "; ".join(errs + errs11))
    inputs0 = inputs_sha256(mm)
    R, _net = chain()
    import rsi10_store as T
    import r3e_store
    errs = [m for c, m in ((T.R6 is R, "rsi10_store.R6 is not chain_modules' rsi6_rules"),
                           (tuple(T.STRIP) == STRIP, "rsi10_store.STRIP"),
                           (tuple(T.S6.r4st.PARTS) == PARTS, "the RSI-4 build's parts"),
                           (os.path.normcase(os.path.abspath(T.S6.RSI4_BUILD)) ==
                            os.path.normcase(os.path.abspath(B.path(mm, "rsi4"))), "rsi6_store.RSI4_BUILD")) if not c]
    if errs:
        raise Stop("; ".join(errs))
    keys = {s["qkey"] for s in scope}
    log, drops, state, stops = [], [], {}, []
    os.makedirs(run)
    factory = B.logging_keyed10(T.keyed10, T.ROWIX, T.S6.canon, keys, log)
    with B.patched(T, r3e_store, B.path(mm, "table"), B.path(mm, "base"), factory):
        with R.rsi5_scope():
            d0 = R.protected_digest()
            A, _ = T.R.audit("blocked-1")
            T.admission_table(A)
            with m05_dropped(V, V3, drops, state):
                shape4 = T.build_chain(os.path.join(run, "chain10"))
            d1 = R.protected_digest()
    if os.path.normcase(os.path.abspath(shape4)) != os.path.normcase(os.path.join(run, "chain10", SHAPE4)):
        stops.append("build_chain's shape4 is not runK/chain10/build-rsi4-shape")
    bad = B.scope_rowix(T.ROWIX, keys)
    on_pairs = sorted(keys & {x[0] for x in T.TABLE})
    builders = [n for n in ("r3_store", "r3b_store", "r3c_store", "r3d_store", "r3e_store", "r3f_store")
                if getattr(sys.modules.get(n), "validate_v3", V3) is not V3]
    stops += [f"{len(bad)} scope rows without their own ROWIX key, first {bad[:3]}"] if bad else []
    stops += [] if d0 == d1 else ["rsi6_rules.protected_digest changed during the build"]
    stops += [] if inputs_sha256(mm) == inputs0 else ["an input changed during the build"]
    stops += [] if state.get("restored") else ["validate.check was not restored"]
    stops += [] if state.get("v3_unchanged") else ["validate_v3.check changed during the build"]
    stops += [f"builders whose validate_v3 is not this process's: {builders}"] if builders else []
    loaded = A3.closed_modules_loaded()
    stops += [f"P4-closed modules loaded: {loaded}"] if loaded else []
    extra = {"checks": {"rowix_own_key": not bad, "on_rsi10_pairs": on_pairs, "protected_digest_unchanged": d0 == d1,
                        "closed_modules_loaded": loaded, "rsi10_table_pairs": len(T.TABLE),
                        "validate_check_restored": bool(state.get("restored")),
                        "validate_v3_check_unchanged": bool(state.get("v3_unchanged")),
                        "builders_other_validate_v3": builders},
             "p4_closed": P4_CLOSED}
    return finish(mm, run, scope, {"rsi2": counts2, "rsi11": counts}, log, drops, T.ids_used,
                  lambda ls, d: entity_block(T, mm, ls, d), stops, extra)


# ---------------------------------------------------------------- identity check, block, rows
def rsi10_versions(base):
    """D-220: the rules_versions store/rsi2's RSI10_CANDIDATE lines carry (read at build time, never typed)."""
    return sorted({r[BLOCK10].get("rules_version") for r in base
                   if isinstance(r.get(BLOCK10), dict) and r[BLOCK10].get("label") == LABEL10}, key=str)


def rsi10_refused(b, versions):
    """D-220: None when a new line may keep its rsi10 block b (label RSI10_CANDIDATE and the rules_version, exactly
    one, of store/rsi2's RSI10_CANDIDATE lines), else why not."""
    if not isinstance(b, dict):
        return "rsi10 block is not a dict"
    why = ([] if b.get("label") == LABEL10 else [f"rsi10 label is not {LABEL10}"]) + \
        ([] if len(versions) == 1 and b.get("rules_version") == versions[0] else
         ["rsi10 rules_version is not store/rsi2's RSI10_CANDIDATE lines'"])
    return ", ".join(why) or None


def block(rows4, logged, ref_ids, base):
    """The rsi11 block over the new shape4 records in chain order: (lines, listed, content_shared, stops); logged =
    {stmt_id: its first log entry}; base = store/rsi2's records. A new line's rsi10 block is kept only as D-220 says
    (rsi10_refused); any other block is a stop."""
    versions = rsi10_versions(base)
    base_ids = {r["stmt_id"] for r in base}
    ids2 = {}
    for r in base:
        ids2.setdefault(r["stmt_id"], r["stmt_id"])
        c = (r.get("derivation") or {}).get("content_id")
        if c:
            ids2.setdefault(c, r["stmt_id"])
    lines, listed, shared, stops = [], [], [], []
    for r in rows4:
        sid, x = r["stmt_id"], logged.get(r["stmt_id"])
        if x is None:
            continue
        row = x["qkeys"][0]
        if sid in ref_ids or sid in base_ids:
            listed.append({"stmt_id": sid, "match": "CHAIN10" if sid in ref_ids else "BASE", "in_base": sid in base_ids,
                           "row": row})
            continue
        b10 = r.get(BLOCK10)
        why10 = rsi10_refused(b10, versions) if b10 else None
        bad = [m for c, m in (("quant" in r and r["quant"] is None, "quant is not null"),
                              ((r.get("extraction") or {}).get("route") == ROUTE, "extraction.route is not R3"),
                              (r.get("relation") in QUANT_V3, "relation is not a vocab-v3 quant relation"),
                              (not any(r.get(b) for b in ("rsi2", BLOCK_KEY)), "carries a block"),
                              (not why10, f"carries a block ({why10})"),
                              ((r.get("panel") or {}).get("state") == "NOT_JUDGED", "panel.state is not NOT_JUDGED"))
               if not c]
        if bad:
            stops.append(f"{sid}: " + ", ".join(bad))
            continue
        c = (r.get("derivation") or {}).get("content_id")
        hit = ids2.get(sid) or (ids2.get(c) if c else None)
        if hit:
            shared.append({"stmt_id": sid, "content_id": c, "base": hit, "row": row})
        line = {k: v for k, v in r.items() if k not in STRIP or (k == BLOCK10 and b10)}  # D-220: rsi10 kept
        line[BLOCK_KEY] = {"label": LABEL, "quant_status": QUANT_STATUS, "rule": RULE, "row": row}
        lines.append(line)
    return lines, listed, shared, stops


def row_outcomes(scope, log, added_ids, listed, shape4_ids, quar):
    """{qkey: outcome record}, stops: ADMITTED (>= 1 added line), LISTED (lines, every one listed), HELD (no shape4
    line; its quarantine lines by reason, ruling 3); else UNACCOUNTED, a stop, as is a row still VALIDATION_M05 (the
    wrapper did not reach it)."""
    by_q = collections.defaultdict(list)
    for x in log:
        for k in x["qkeys"]:
            by_q[k].append(x)
    lst = {x["stmt_id"]: x["match"] for x in listed}
    out, stops = {}, []
    for s in scope:
        k = s["qkey"]
        xs = by_q.get(k, [])
        ids = sorted({x["stmt_id"] for x in xs if x["stmt_id"]})
        added = [i for i in ids if i in added_ids]
        held = M.cnt(quar.get(k, []))
        rec = {"part": s["part"], "relation": s["relation"], "logged": len(xs), "added": added,
               "listed": {i: lst[i] for i in ids if i in lst}, "held": held,
               "absent": [i for i in ids if i not in shape4_ids]}
        rec["outcome"] = ("ADMITTED" if added else "LISTED" if rec["listed"] else "HELD" if held and not
                          [i for i in ids if i in shape4_ids] else "UNACCOUNTED")
        if rec["outcome"] == "UNACCOUNTED":
            stops.append(f"{k}: neither added, listed nor held")
        if M05_REASON in held:
            stops.append(f"{k}: still {M05_REASON} (the wrapper did not reach it)")
        out[k] = rec
    return out, stops


def held_by_reason(rows):
    return M.cnt("+".join(v["held"]) for v in rows.values() if v["outcome"] == "HELD")


def finish(mm, run, scope, counts, log, drops, ids_used, entity_fn, stops, extra):
    """Everything after the chain: identity check, block, entities, rows, the drops, runK/rsi11/'s files."""
    c10, ref = os.path.join(run, "chain10"), path(mm, "ref")
    shape4 = os.path.join(c10, SHAPE4)
    keys = {s["qkey"] for s in scope}
    stops = list(stops) + [f"a logged output names {len(x['qkeys'])} rows in scope" for x in log if len(x["qkeys"]) != 1]
    logged = {}
    for x in log:
        if x["stmt_id"]:
            logged.setdefault(x["stmt_id"], x)
    ref_ids = {json.loads(b)["stmt_id"] for b in B.raw_lines(os.path.join(ref, SHAPE4, "statements-b.jsonl"))}
    logged_new = set(logged) - ref_ids
    ident = B.identity(c10, ref, keys, logged_new, ids_used)
    stops += [f"identity: {k} differs (first at {v.get('first_diff')})" for k, v in ident.items() if not v["ok"]]
    base = [json.loads(b) for b in B.raw_lines(path(mm, "base", "statements-b.jsonl"))]
    rows4 = [json.loads(b) for b in B.raw_lines(os.path.join(shape4, "statements-b.jsonl"))]
    lines, listed, shared, bstops = block(rows4, logged, ref_ids, base)
    ents, estops, group = entity_fn(lines, shape4)
    stops += bstops + estops
    quar = collections.defaultdict(list)
    for part in PARTS:
        for q in B.quarantine_lines(os.path.join(c10, "build"), part):
            if B.qkey(q) in keys:
                quar[B.qkey(q)].append(q["reason"] + (":" + q["cause"] if q.get("cause") else ""))
    rows, rstops = row_outcomes(scope, log, {x["stmt_id"] for x in lines}, listed, {r["stmt_id"] for r in rows4}, quar)
    stops += rstops
    ids10 = [x["stmt_id"] for x in lines if BLOCK10 in x]
    rows10 = sorted({x[BLOCK_KEY]["row"] for x in lines if BLOCK10 in x})
    pairs = (extra.get("checks") or {}).get("on_rsi10_pairs")
    if pairs is not None and rows10 != sorted(pairs):
        stops.append(f"the {len(pairs)} scope rows on RSI-10's pair list are not the {len(rows10)} rows whose new "
                     f"lines keep an rsi10 block (D-220)")
    both = {"rule": "D-220", "lines": len(ids10), "rows": len(rows10), "stmt_ids": ids10, "rsi10_label": LABEL10,
            "rsi10_rules_versions": rsi10_versions(base),
            "rows_are_rsi10_pair_rows": None if pairs is None else rows10 == sorted(pairs)}
    dsum = drops_summary(drops, [x["stmt_id"] for x in lines], logged)
    quarantine = dict(B.quarantine_m1(ref, c10), before="work/rsi2/run1/chain10 (rsi2 run1)",
                      after="work/rsi11/run<k>/chain10")
    doc = dict(extra, **{
        "schema": BUILD_SCHEMA, "version": VERSION, "variant": VARIANT, "brief": BRIEF, "design": DESIGN,
        "rule": {"file": RULE_FILE, "rule": RULE, "sha256": RULE_SHA}, "pins": counts,
        "scope": {"rows": len(scope), "qkeys": [s["qkey"] for s in scope]},
        "log": [{k: x[k] for k in ("qkeys", "unique", "suffix", "stmt_id", "reason")} for x in log],
        "drops": dsum, "identity": ident, "rows": rows, "listed": listed, "content_shared": shared, "both_blocks": both,
        "group_lines": group,
        "absent_from_shape4": sorted(set(logged) - {r["stmt_id"] for r in rows4}),
        "new_stmt_ids": [x["stmt_id"] for x in lines], "new_entity_ids": [e["id"] for e in ents],
        "ids_used": {x["stmt_id"]: sorted(ids_used(x)) for x in lines},
        "quarantine": quarantine, "inputs_sha256": inputs_sha256(mm), "tools_sha256": tools_sha256(),
        "pool": B.pool(mm)})
    ik = TB.identity_keys()
    hits = TB.key_hits(doc, ik) + [h for i, x in enumerate(lines + ents) for h in TB.key_hits(x, ik, f"line{i}")]
    if hits:
        stops.append(f"IDENTITY_KEYS keys {hits[:5]}")
    doc["status"], doc["stops"] = ("STOPS_RECORDED" if stops else "OK"), stops
    out = os.path.join(run, BLOCK_KEY)
    B.write_new(os.path.join(out, NEW_FILES[0]), b"".join((B.dumps(x) + "\n").encode("utf-8") for x in lines))
    B.write_new(os.path.join(out, NEW_FILES[1]), b"".join((B.dumps(e) + "\n").encode("utf-8") for e in ents))
    B.write_new(os.path.join(out, NEW_FILES[2]), B.jbytes(doc))
    oc = M.cnt(v["outcome"] for v in rows.values())
    print(f"rsi11_store build: {B.rel(mm, run)} status {doc['status']}; {len(rows)} rows: {oc}; new statements "
          f"{len(lines)} ({len(ids10)} with both blocks), entity lines {len(ents)} ({len(group)} group_lines, "
          f"D-222); listed "
          f"{M.cnt(x['match'] for x in listed)}; held by reason {held_by_reason(rows)}; drops {dsum['stmt_ids']} "
          f"stmt_ids in {dsum['calls']} calls: {dsum['new_lines']} new lines (expected {DROPS_EXPECTED}), "
          f"{len(dsum['extra'])} extra, {dsum['with_other_codes']} with another code")
    print("rsi11_store identity: " + "; ".join(f"{k} {'OK' if v['ok'] else 'DIFFERENT'} {v['lines']}"
                                                for k, v in ident.items()))
    for s in stops[:20]:
        print(f"rsi11_store STOP: {s}")
    return 3 if stops else 0


# ---------------------------------------------------------------- F2_HOLD (ruling 4, D-214; in the compose)
def is_abbreviation(m):
    """Ruling 4 (a): 2-5 characters, no whitespace, at least two capital letters."""
    return isinstance(m, str) and 2 <= len(m) <= 5 and not any(c.isspace() for c in m) and \
        sum(1 for c in m if c.isupper()) >= 2


def best_long_form(short, text):
    """Schwartz & Hearst (2003) findBestLongForm: match the short form's alnum characters right to left in text, the
    first one at a word start; the long form runs from the word holding that match to the end of text; None if a
    character has no match."""
    s, i = len(short) - 1, len(text) - 1
    while s >= 0:
        c = short[s].lower()
        if not c.isalnum():
            s -= 1
            continue
        while (i >= 0 and text[i].lower() != c) or (s == 0 and i > 0 and text[i - 1].isalnum()):
            i -= 1
        if i < 0:
            return None
        i -= 1
        s -= 1
    return text[text.rfind(" ", 0, i + 1) + 1:]


def long_forms(abbr, quote):
    """[long form or None] for each exact "(<abbr>)" in quote: best_long_form over the at most
    min(len(abbr) + 5, 2 * len(abbr)) whitespace words before it. In-process only: never written or printed."""
    pat, n, out = "(" + abbr + ")", min(len(abbr) + 5, 2 * len(abbr)), []
    i = quote.find(pat)
    while i >= 0:
        words = quote[:i].split()[-n:]
        out.append(best_long_form(abbr, " ".join(words)) if words else None)
        i = quote.find(pat, i + 1)
    return out


def words(s):
    return re.findall(r"[^\W_]+", key(s))


def contained(long_form, label):
    """D-214's (c): every content word (an alnum run of the name key with >= 3 letters) of the long form is a word of
    the label's name key; a long form with no content word is not contained."""
    cw = [w for w in words(long_form) if sum(1 for c in w if c.isalpha()) >= 3]
    lw = set(words(label))
    return bool(cw) and all(w in lw for w in cw)


def f2_ends(r, quote, mentions, ents, xkinds):
    """The abbreviation ends of one new line (ruling 4 (a)) with (b), (c) and whether each holds the line."""
    out = []
    for role, end in ENDS:
        i = (r.get(end) or {}).get("id")
        e = ents.get(i) or {}
        kinds = {"entity": e.get("kind"), "extraction": xkinds.get(end)}
        if not any(k in F2_KINDS for k in kinds.values()):
            continue
        label = e.get("label")
        for m in sorted(mentions.get(role, ())):
            if not is_abbreviation(m):
                continue
            primary = key(m) == key(label)
            lfs = long_forms(m, quote)
            found = [x for x in lfs if x is not None]
            n_in = sum(1 for x in found if contained(x, label))
            out.append({"stmt_id": r["stmt_id"], "row": r[BLOCK_KEY]["row"], "end": role, "kinds": kinds, "mention": m,
                        "id": i, "label": label, "primary": primary, "definitions": len(lfs), "long_forms": len(found),
                        "contained": n_in, "held": not primary and not (lfs and n_in == len(lfs))})
    return out


def f2_inputs(mm, ids):
    """In-process only, for the stmt_ids ids: {stmt_id: [quote]} of run1's chain10 work statements, {stmt_id: {role:
    {mention}}} of its mentions, {id: entity} of its shape4 entities, {qkey: {end: kind}} of rsi2 run1's M05 rows."""
    build = os.path.join(run_dir(mm, 1), "chain10", "build")
    quotes, mentions = collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(set))
    for part in PARTS:
        for b in B.raw_lines(os.path.join(build, part, "work", "statements.jsonl")):
            r = json.loads(b)
            q = (r.get("evidence") or {}).get("quote")
            if r.get("stmt_id") in ids and isinstance(q, str):
                quotes[r["stmt_id"]].append(q)
        for b in B.raw_lines(os.path.join(build, part, "work", "mentions.jsonl")):
            r = json.loads(b)
            if r.get("stmt_id") in ids:
                for role, m in (r.get("names") or {}).items():
                    if isinstance(m, str):
                        mentions[r["stmt_id"]][role].add(m)
    ents = {i: e for i, (_b, e) in B.entity_rows(os.path.join(run_dir(mm, 1), "chain10", SHAPE4,
                                                              "entities.jsonl")).items()}
    return quotes, mentions, ents, {s["qkey"]: s["kinds"] for s in m05_rows(mm)}


def f2_hold(mm, cand, inputs=None):
    """(ends, held stmt_ids) of F2_HOLD over the new lines cand (inputs: f2_inputs' for them, else read); a line with
    no matching quote or no mentions line is a refusal."""
    quotes, mentions, ents, xk = inputs or f2_inputs(mm, {r["stmt_id"] for r in cand})
    ends, missing = [], []
    for r in cand:
        sid, row = r["stmt_id"], r[BLOCK_KEY]["row"]
        qs = [q for q in quotes.get(sid, []) if B.sha(q.encode("utf-8")) == (r.get("evidence") or {}).get("quote_sha256")]
        if not qs or sid not in mentions or row not in xk:
            missing.append(sid)
            continue
        ends += f2_ends(r, qs[0], mentions[sid], ents, xk[row])
    if missing:
        raise Stop(f"F2_HOLD: {len(missing)} new lines without a matching quote, mentions or M05 row, first "
                   f"{missing[:3]}")
    return ends, {x["stmt_id"] for x in ends if x["held"]}


# ---------------------------------------------------------------- SUBUNIT_HOLD (D-228 (1); in the compose)
def is_subunit(m):
    """A bare Greek-letter subunit designation: the mention's name key matches SUBUNIT_RE."""
    return isinstance(m, str) and SUBUNIT_RE.match(key(m)) is not None


def subunit_ends(r, mentions, ents, xkinds):
    """The ends of one new line that SUBUNIT_HOLD holds: an end whose entity kind is one of SUBUNIT_KINDS or whose
    extraction kind is one of SUBUNIT_XKINDS, once per distinct mention of its role that is_subunit."""
    out = []
    for role, end in ENDS:
        i = (r.get(end) or {}).get("id")
        e = ents.get(i) or {}
        kinds = {"entity": e.get("kind"), "extraction": xkinds.get(end)}
        if kinds["entity"] not in SUBUNIT_KINDS and kinds["extraction"] not in SUBUNIT_XKINDS:
            continue
        out += [{"stmt_id": r["stmt_id"], "row": r[BLOCK_KEY]["row"], "end": role, "kinds": kinds, "mention": m,
                 "id": i, "label": e.get("label")} for m in sorted(mentions.get(role, ())) if is_subunit(m)]
    return out


def subunit_hold(cand, inputs):
    """(ends, held stmt_ids) of SUBUNIT_HOLD over the new lines cand, from f2_inputs' for them; a line with no
    mentions line or no M05 row is a refusal."""
    _quotes, mentions, ents, xk = inputs
    ends, missing = [], []
    for r in cand:
        sid, row = r["stmt_id"], r[BLOCK_KEY]["row"]
        if sid not in mentions or row not in xk:
            missing.append(sid)
            continue
        ends += subunit_ends(r, mentions[sid], ents, xk[row])
    if missing:
        raise Stop(f"SUBUNIT_HOLD: {len(missing)} new lines without mentions or M05 row, first {missing[:3]}")
    return ends, {x["stmt_id"] for x in ends}


# ---------------------------------------------------------------- TARGET_SHAPE_HOLD (D-232 (1); in the compose)
def object_entity(i):
    """The entity an object id names: the id itself, or for a var: id the text between var: and its first |."""
    return i[len(VAR):].split("|", 1)[0] if isinstance(i, str) and i.startswith(VAR) else i


def entity_kinds(mm, ents):
    """{id: kind} of the entities the compose uses: store/rsi2's entity lines, then the new entity lines ents for the
    ids store/rsi2 lacks (not the build's shape4 map, whose cx: GROUP lines are D-222's null placeholders)."""
    kinds = {i: e.get("kind") for i, (_b, e) in B.entity_rows(path(mm, "base", STORE_FILES[1])).items()}
    for e in ents:
        kinds.setdefault(e["id"], e.get("kind"))
    return kinds


def target_shape(r, kinds):
    """None, or the record of one new line TARGET_SHAPE_HOLD holds: TS-1 when its object's entity is not of a kind in
    TARGET_KINDS (no line, no kind), TS-2 when its relation is in TS2_RELATIONS and its object is a var: id."""
    i = (r.get("object") or {}).get("id")
    ent = object_entity(i)
    is_var = isinstance(i, str) and i.startswith(VAR)
    subs = [s for s, c in (("TS-1", kinds.get(ent) not in TARGET_KINDS),
                           ("TS-2", r.get("relation") in TS2_RELATIONS and is_var)) if c]
    if not subs:
        return None
    return {"stmt_id": r["stmt_id"], "row": r[BLOCK_KEY]["row"], "relation": r.get("relation"), "id": i,
            "entity": ent, "object_kind": kinds.get(i), "entity_kind": kinds.get(ent), "sub_rules": subs}


def target_shape_hold(cand, kinds):
    """(held line records, held stmt_ids) of TARGET_SHAPE_HOLD over the new lines cand."""
    out = [x for x in (target_shape(r, kinds) for r in cand) if x]
    return out, {x["stmt_id"] for x in out}


# ---------------------------------------------------------------- compose and --check (no chain import)
def load_build(mm, k):
    p = os.path.join(run_dir(mm, k), BLOCK_KEY, NEW_FILES[2])
    if not os.path.isfile(p):
        raise Stop(f"{B.rel(mm, p)} absent")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    if d.get("status") != "OK" or d.get("stops"):
        raise Stop(f"run{k}: status {d.get('status')} ({len(d.get('stops') or [])} stops)")
    return d


def compose_docs(mm=MM):
    """store/rsi11's three files in memory: run1 and run2 OK with the same files and sha256, inputs and tools
    unchanged, store/rsi2 verified; statements and entities are store/rsi2's LF bytes, then run1's new lines that
    F2_HOLD, SUBUNIT_HOLD and TARGET_SHAPE_HOLD admit and the new entity lines they use."""
    b1, _b2 = load_build(mm, 1), load_build(mm, 2)
    f1, f2 = B.run_files(run_dir(mm, 1)), B.run_files(run_dir(mm, 2))
    if f1 != f2:
        diff = sorted((set(f1) ^ set(f2)) | {p for p in set(f1) & set(f2) if f1[p] != f2[p]})
        raise Stop(f"run1 != run2: {len(diff)} files, first {diff[:5]}")
    if inputs_sha256(mm) != b1["inputs_sha256"]:
        raise Stop("an input changed since the builds")
    if tools_sha256() != b1["tools_sha256"]:
        raise Stop("a tool changed since the builds")
    errs = base_verified(mm) + rule_errors(mm)
    if errs:
        raise Stop(f"base: {errs}")
    out1 = os.path.join(run_dir(mm, 1), BLOCK_KEY)
    raw = B.raw_lines(os.path.join(out1, NEW_FILES[0]))
    cand = [json.loads(x) for x in raw]
    if [r["stmt_id"] for r in cand] != b1["new_stmt_ids"] or \
            any(r.get(BLOCK_KEY) != {"label": LABEL, "quant_status": QUANT_STATUS, "rule": RULE,
                                     "row": (r.get(BLOCK_KEY) or {}).get("row")} or
                r[BLOCK_KEY]["row"] not in b1["rows"] for r in cand):
        raise Stop("run1's new lines are not build.json's new_stmt_ids, each with its rsi11 block and row")
    if [r["stmt_id"] for r in cand if BLOCK10 in r] != b1["both_blocks"]["stmt_ids"] or \
            any(rsi10_refused(r[BLOCK10], b1["both_blocks"]["rsi10_rules_versions"]) for r in cand if BLOCK10 in r):
        raise Stop("run1's new lines with an rsi10 block are not build.json's both_blocks (D-220)")
    eraw = B.raw_lines(os.path.join(out1, NEW_FILES[1]))
    ents = [json.loads(x) for x in eraw]
    if [e["id"] for e in ents] != b1["new_entity_ids"]:
        raise Stop("run1's new entity lines are not build.json's new_entity_ids")
    eid = {e["id"]: e for e in ents}
    if any(g["id"] not in eid or {k: eid[g["id"]].get(k) for k in ("id", "kind", "label")} != g
           for g in b1["group_lines"]):
        raise Stop("run1's new entity lines are not build.json's group_lines (D-222)")
    inp = f2_inputs(mm, {r["stmt_id"] for r in cand})
    ends, f2_held = f2_hold(mm, cand, inp)
    sends, sub_held = subunit_hold(cand, inp)
    tlines, ts_held = target_shape_hold(cand, entity_kinds(mm, ents))
    held = f2_held | sub_held | ts_held
    keep = [(x, r) for x, r in zip(raw, cand) if r["stmt_id"] not in held]
    used = set().union(*[set(b1["ids_used"][r["stmt_id"]]) for _x, r in keep]) if keep else set()
    ekeep = [x for x, e in zip(eraw, ents) if e["id"] in used]
    base_st, base_en = lf_bytes(path(mm, "base", STORE_FILES[0])), lf_bytes(path(mm, "base", STORE_FILES[1]))
    defined = set(B.entity_rows(path(mm, "base", STORE_FILES[1]))) | {e["id"] for e in ents if e["id"] in used}
    dangling = sorted(used - defined)
    if dangling:
        raise Stop(f"{len(dangling)} ids an admitted line uses have no entity line, first {dangling[:3]}")
    files = {STORE_FILES[0]: base_st + b"".join(x for x, _r in keep), STORE_FILES[1]: base_en + b"".join(ekeep)}
    rows = json.loads(json.dumps(b1["rows"]))
    for k, v in rows.items():
        v["f2_held"] = [i for i in v["added"] if i in f2_held]
        v["subunit_held"] = [i for i in v["added"] if i in sub_held]
        v["target_shape_held"] = [i for i in v["added"] if i in ts_held]
        v["added"] = [i for i in v["added"] if i not in held]
        if v["outcome"] == "ADMITTED" and not v["added"]:
            by = {F2_HOLD: len(v["f2_held"]), SUBUNIT_HOLD: len(v["subunit_held"]),
                  TARGET_SHAPE_HOLD: len(v["target_shape_held"])}
            v["outcome"], v["held"], v["held_before_f2"] = "HELD", {r: n for r, n in by.items() if n}, v["held"]
    hr = held_by_reason(rows)
    f2_rows = sorted(k for k, v in rows.items() if v["outcome"] == "HELD" and F2_HOLD in v["held"])
    sub_rows = sorted(k for k, v in rows.items() if v["outcome"] == "HELD" and SUBUNIT_HOLD in v["held"])
    ts_rows = sorted(k for k, v in rows.items() if v["outcome"] == "HELD" and TARGET_SHAPE_HOLD in v["held"])
    man = {"schema": SCHEMA, "version": VERSION, "base": "store/rsi2", "brief": BRIEF, "design": DESIGN,
           "variant": VARIANT, "label": LABEL, "block_key": BLOCK_KEY, "quant_status": QUANT_STATUS, "rule": b1["rule"],
           "inert": INERT, "p4_closed": b1["p4_closed"], "pool": b1["pool"],
           "counts": {"rsi11": B.counts_of(files[STORE_FILES[0]], files[STORE_FILES[1]]),
                      "baseline": B.counts_of(base_st, base_en), "candidates": len(cand),
                      "new_statements": len(keep), "new_entity_lines": len(ekeep), "f2_held_lines": len(f2_held),
                      "subunit_held_lines": len(sub_held), "target_shape_held_lines": len(ts_held),
                      "held_lines": len(held),
                      "both_blocks": {"candidates": len(b1["both_blocks"]["stmt_ids"]),
                                      "new_statements": sum(1 for _x, r in keep if BLOCK10 in r),
                                      "f2_held_lines": sum(1 for r in cand if BLOCK10 in r and r["stmt_id"] in f2_held),
                                      "subunit_held_lines": sum(1 for r in cand
                                                                if BLOCK10 in r and r["stmt_id"] in sub_held),
                                      "target_shape_held_lines": sum(1 for r in cand
                                                                     if BLOCK10 in r and r["stmt_id"] in ts_held)},
                      "group_lines": {"candidates": len(b1["group_lines"]),
                                      "new_entity_lines": sum(1 for g in b1["group_lines"] if g["id"] in used)},
                      "rows_in_scope": len(rows), "rows_by_outcome": M.cnt(v["outcome"] for v in rows.values()),
                      "rows_admitted": sum(1 for v in rows.values() if v["outcome"] == "ADMITTED"),
                      "rows_held": {"n": sum(hr.values()), "by_reason": hr},
                      "listed": M.cnt(x["match"] for x in b1["listed"])},
           "identity": b1["identity"], "inputs_sha256": b1["inputs_sha256"], "tools_sha256": b1["tools_sha256"],
           "p4": {"rule": "run1 == run2 for every file (sha256 of the raw bytes)", "files": len(f1), "sha256": f1},
           "files": [{"file": n, "lines": sum(1 for x in files[n].split(b"\n") if x.strip()), "bytes": len(files[n]),
                      "sha256": B.sha(files[n])} for n in sorted(files)],
           "quarantine": b1["quarantine"], "rows": rows, "listed": b1["listed"], "content_shared": b1["content_shared"],
           "absent_from_shape4": b1["absent_from_shape4"], "drops": b1["drops"], "both_blocks": b1["both_blocks"],
           "group_lines": b1["group_lines"],
           "f2_hold": {"rule": "ruling 4 (a)-(c) with D-214's (c); CHOICES 6-8", "abbreviation_ends": len(ends),
                       "ends": ends, "lines_held": sorted(f2_held), "rows_held": f2_rows},
           "subunit_hold": {"rule": "D-228 (1); SUBUNIT_RE on the name key; CHOICES 12", "pattern": SUBUNIT_RE.pattern,
                            "ends": sends, "lines_held": sorted(sub_held), "rows_held": sub_rows},
           "target_shape_hold": {"rule": "D-232 (1); SPEC App. B lines 1112-1122; CHOICES 14",
                                 "target_kinds": list(TARGET_KINDS), "ts2_relations": list(TS2_RELATIONS),
                                 "lines": tlines, "lines_held": sorted(ts_held), "rows_held": ts_rows,
                                 "by_sub_rule": M.cnt("+".join(x["sub_rules"]) for x in tlines)},
           "checks": dict(b1["checks"], dangling_entity_ids=0), "pins": b1["pins"], "ruling": RULING,
           "choices": CHOICES}
    hits = TB.key_hits(man, TB.identity_keys())
    if hits:
        raise Stop(f"IDENTITY_KEYS keys in the manifest {hits[:5]}")
    files["manifest.json"] = B.jbytes(man)
    return files


def head_bytes(rel):
    """The bytes of rel (a /-path from the repo root) at HEAD (git show HEAD:<rel>, local git, no network), or None
    when git gives none."""
    try:
        p = subprocess.run(("git", "show", f"HEAD:{rel}"), cwd=P.ROOT, capture_output=True)
    except OSError:
        return None
    return p.stdout if p.returncode == 0 else None


def head_of(p):
    """HEAD's bytes of the file p (git show HEAD:<p from the repo root>), or None when p is not under the repo root
    or git gives none."""
    if not P.under(p, P.ROOT):
        return None
    return head_bytes(os.path.relpath(p, P.ROOT).replace(os.sep, "/"))


def head_manifest(mm):
    """HEAD's store/rsi11/manifest.json (for the repo's mm: git show HEAD:discovery/mechmap/store/rsi11/manifest.json),
    or None when the store is not under the repo root."""
    return head_of(path(mm, "store", "manifest.json"))


def replace_errors(mm):
    """D-228 (2): [] when store/rsi11 holds exactly its three files, statements-b.jsonl and entities.jsonl hash (LF)
    to the sha256 its manifest records for each, and the manifest's LF bytes equal HEAD's; else the reasons."""
    out = path(mm, "store")
    if not os.path.isdir(out):
        return [f"{B.rel(mm, out)} absent"]
    have = sorted(os.listdir(out))
    if have != sorted(STORE_FILES):
        return [f"{B.rel(mm, out)} holds {have}, not exactly {sorted(STORE_FILES)}"]
    mb, head = lf_bytes(os.path.join(out, "manifest.json")), head_manifest(mm)
    errs = [] if head is not None and head.replace(b"\r\n", b"\n") == mb else ["manifest.json is not HEAD's"]
    try:
        rec = {e["file"]: e["sha256"] for e in json.loads(mb)["files"]}
    except (ValueError, TypeError, KeyError):
        rec = {}
    return errs + [f"{n} is not its manifest's sha256" for n in STORE_FILES[:2]
                   if B.sha(lf_bytes(os.path.join(out, n))) != rec.get(n)]


def compose(mm=MM, replace=False):
    out = path(mm, "store")
    if replace:
        errs = replace_errors(mm)
        if errs:
            raise Stop(f"--replace refused: {errs}")
        old = {n: B.sha(lf_bytes(os.path.join(out, n))) for n in STORE_FILES}
    elif os.path.exists(out):
        raise Stop(f"{B.rel(mm, out)} exists (compose writes new only; --replace, D-228)")
    files = compose_docs(mm)
    if replace:
        errs = replace_errors(mm)
        if errs or {n: B.sha(lf_bytes(os.path.join(out, n))) for n in STORE_FILES} != old:
            raise Stop(f"--replace refused: store/rsi11 changed while composing {errs}")
        for n in STORE_FILES:
            os.remove(os.path.join(out, n))
        os.rmdir(out)
        print(f"rsi11_store compose --replace: removed {B.rel(mm, out)}'s three files (manifest == HEAD's; sha256 (LF) "
              + "; ".join(f"{n} {h}" for n, h in old.items()) + ")")
    os.makedirs(out)
    for n in STORE_FILES:
        B.write_new(os.path.join(out, n), files[n])
    m = json.loads(files["manifest.json"])
    c = m["counts"]
    print(f"rsi11_store compose: {B.rel(mm, out)} " + "; ".join(f"{e['file']} {e['lines']} lines sha256 {e['sha256']}"
                                                              for e in m["files"]))
    print(f"rsi11_store compose: counts {c['rsi11']} (baseline {c['baseline']}); candidates {c['candidates']}, "
          f"admitted {c['new_statements']} ({c['both_blocks']['new_statements']} with both blocks), F2_HOLD lines "
          f"{c['f2_held_lines']}, SUBUNIT_HOLD lines {c['subunit_held_lines']}, TARGET_SHAPE_HOLD lines "
          f"{c['target_shape_held_lines']} {m['target_shape_hold']['by_sub_rule']} (held lines {c['held_lines']}); "
          f"rows {c['rows_by_outcome']}, held by "
          f"reason {c['rows_held']['by_reason']}; p4 {m['p4']['files']} files run1 == run2; manifest sha256 "
          f"{B.sha(files['manifest.json'])}")
    return 0


def projection_check(lines):
    """Ruling 7: validate_v3.check(line, projection=True) over store/rsi11's lines (validate.check unwrapped): a line
    without the rsi11 block gives no code; a block line gives exactly [("M05", its relation)] and carries quant_status
    QUANTLESS. ({base_lines, new_lines, failing}, [failing stmt_ids])."""
    if getattr(V.check, "rsi11_wrapped", None) is not None or V3.v2 is not V:
        raise Stop("projection check: validate.check is wrapped or validate_v3.v2 is not validate")
    n, bad = {"base_lines": 0, "new_lines": 0}, []
    for r in lines:
        errs = [tuple(e) for e in V3.check(r, projection=True)]
        blk = r.get(BLOCK_KEY)
        if blk is None:
            n["base_lines"] += 1
            ok = errs == []
        else:
            n["new_lines"] += 1
            ok = errs == [("M05", r.get("relation"))] and isinstance(blk, dict) and \
                blk.get("quant_status") == QUANT_STATUS and blk.get("label") == LABEL
        if not ok:
            bad.append(r.get("stmt_id"))
    return dict(n, failing=len(bad)), bad


def check(k, mm=MM):
    if k < 3:
        raise Stop("--check needs --run K with K >= 3 (run1 and run2 are compose's)")
    store = path(mm, "store")
    if not all(os.path.isfile(os.path.join(store, n)) for n in STORE_FILES):
        print(f"rsi11_store --check: MISSING {B.rel(mm, store)}")
        return 1
    if build(k, mm) != 0:
        print(f"rsi11_store --check: DIFFERENT (run{k} recorded stops)")
        return 1
    fk, f1 = B.run_files(run_dir(mm, k)), B.run_files(run_dir(mm, 1))
    docs = compose_docs(mm)
    same = {n: lf_bytes(os.path.join(store, n)) == docs[n] for n in STORE_FILES}
    pc, bad = projection_check([json.loads(x) for x in B.raw_lines(os.path.join(store, STORE_FILES[0]))])
    print(f"rsi11_store --check: run{k} vs run1 {'identical' if fk == f1 else 'DIFFERENT'} ({len(fk)} files); compose "
          f"vs store/rsi11 " + "; ".join(f"{n} {'identical' if v else 'DIFFERENT'}" for n, v in same.items()))
    print(f"rsi11_store --check: projection (validate_v3.check, projection=True): {pc['base_lines']} base lines no "
          f"code; {pc['new_lines']} new lines M05 only, no other code; failing {pc['failing']}"
          + (f", first {bad[:3]}" if bad else ""))
    return 0 if fk == f1 and all(same.values()) and not bad else 1


# ---------------------------------------------------------------- metrics (brief P6, rsi-v1 dev_metrics)
def m2_share():
    """M2's chain stage (as rsi2_store.m2_share): chain() (this file's patch_chain), then rsi1_store, whose m2()[0]
    grades (subject, object, sign) against store/v3's R1 records."""
    chain()
    import rsi1_store
    loaded = A3.closed_modules_loaded()
    if loaded:
        raise Stop(f"P4-closed modules loaded: {loaded}")
    return rsi1_store.m2()[0]


def metrics_doc(mm, share):
    store = path(mm, "store")
    man = json.loads(B.read_bytes(os.path.join(store, "manifest.json")))
    for e in man["files"]:
        b = lf_bytes(os.path.join(store, e["file"]))
        if B.sha(b) != e["sha256"] or len(b) != e["bytes"]:
            raise Stop(f"store/rsi11/{e['file']} is not its manifest's")
    errs = base_verified(mm)
    if errs:
        raise Stop(f"base: {errs}")
    if "target_shape_held_lines" not in man["counts"] or "target_shape_hold" not in man:
        raise Stop("store/rsi11/manifest.json has no TARGET_SHAPE_HOLD counts (composed before D-232)")
    bst, _ = M.read_rows(path(mm, "base", STORE_FILES[0]), "stmt_id")
    bent, _ = M.read_rows(path(mm, "base", STORE_FILES[1]), "id")
    nst, _ = M.read_rows(os.path.join(store, STORE_FILES[0]), "stmt_id")
    nent, _ = M.read_rows(os.path.join(store, STORE_FILES[1]), "id")
    gained, lost, changed, _by_field = M.compare_rows(bst, nst)
    blk = sorted(i for i, (_raw, r) in nst.items() if (r.get(BLOCK_KEY) or {}).get("label") == LABEL)
    new_s, base_s = share([nst[i][1] for i in blk]), share([r for _raw, r in bst.values()])
    c, q = man["counts"], man["quarantine"]
    m05 = [sum((p["by_reason"].get(M05_REASON) or [0, 0, 0])[j] for p in q["parts"].values()) for j in (0, 1)]
    ins = {f"store/rsi11/{n}": B.sha_lf(os.path.join(store, n)) for n in STORE_FILES}
    ins.update({f"store/rsi2/{n}": B.sha_lf(path(mm, "base", n)) for n in STORE_FILES})
    return {"schema": METRICS_SCHEMA, "version": VERSION, "brief": BRIEF, "base": "store/rsi2", "store": "store/rsi11",
            "rule": "registry/rsi-v1.json dev_metrics against store/rsi2 (brief P6)", "inputs_sha256": ins,
            "M1": {"statements": B.tri(len(bst), len(nst)), "entities": B.tri(len(bent), len(nent)),
                   "drug_entities": B.tri(len(M.drug_ids(bent)), len(M.drug_ids(nent))), "quarantine": q,
                   "validation_m05": {"before": m05[0], "after": m05[1], "expected_after": 0},
                   "rows_held_by_reason": c["rows_held"]["by_reason"], "f2_held_lines": c["f2_held_lines"],
                   "subunit_held_lines": c["subunit_held_lines"],
                   "target_shape_held_lines": c["target_shape_held_lines"],
                   "target_shape_by_sub_rule": man["target_shape_hold"]["by_sub_rule"]},
            "M2": {"rule": "tools/rsi1_store.py m2(): (subject, object, sign) against store/v3 R1 records; reported, "
                           "not a gate", "new": new_s, "baseline": base_s,
                   "points": {"exact_share": B.points(new_s["exact_share"], base_s["exact_share"]),
                              "exact_or_family_share": B.points(new_s["exact_or_family_share"],
                                                                base_s["exact_or_family_share"])}},
            "M3": {"lost": len(lost), "changed": len(changed), "gained": len(gained),
                   "gained_is_block": sorted(gained) == blk, "lost_ids": sorted(lost), "changed_ids": sorted(changed)},
            "M4": {"usd": 0, "requests": 0, "model_calls": 0, "points": "the orchestrator's, from the loop ledger"},
            "rows": {"in_scope": c["rows_in_scope"], "by_outcome": c["rows_by_outcome"], "held": c["rows_held"],
                     "listed": c["listed"], "candidates": c["candidates"], "admitted_statements": c["new_statements"],
                     "f2_held_lines": c["f2_held_lines"], "subunit_held_lines": c["subunit_held_lines"],
                     "target_shape_held_lines": c["target_shape_held_lines"], "held_lines": c["held_lines"]},
            "drops": dict({k: man["drops"][k] for k in ("stmt_ids", "new_lines", "expected_new_lines",
                                                        "with_other_codes", "other_codes")},
                          extra=len(man["drops"]["extra"]))}


def report(d):
    m1, m2, m3, r = d["M1"], d["M2"], d["M3"], d["rows"]
    L = ["# RSI-11 (D-212): store/rsi11 against store/rsi2", "",
         "<!-- generated by tools/rsi11_store.py metrics from metrics.json; "
         "check: py -B discovery/mechmap/tools/rsi11_store.py metrics --check -->", "",
         "| M1 | store/rsi2 | store/rsi11 | delta |", "|---|---|---|---|"]
    for k in ("statements", "entities", "drug_entities"):
        L.append("| {} | {} | {} | {:+d} |".format(k, *m1[k]))
    for part, q in sorted(m1["quarantine"]["parts"].items()):
        L.append("| quarantined {} total | {} | {} | {:+d} |".format(part, *q["total"]))
        L += ["| quarantined {} {} | {} | {} | {:+d} |".format(part, k, *v) for k, v in q["by_reason"].items() if v[2]]
    L += ["", "| M2 | statements | EXACT | FAMILY_LEVEL | NONE | exact share | exact or family share |",
          "|---|---|---|---|---|---|---|"]
    for k in ("new", "baseline"):
        s, g = m2[k], m2[k]["by_grade"]
        L.append(f"| {k} | {s['statements']} | {g.get('EXACT', 0)} | {g.get('FAMILY_LEVEL', 0)} | {g.get('NONE', 0)} | "
                 f"{s['exact_share']} | {s['exact_or_family_share']} |")
    v = m1["validation_m05"]
    L += ["", f"M1 VALIDATION_M05 rows: {v['before']} before, {v['after']} after (expected {v['expected_after']}); "
              f"rows held by reason {m1['rows_held_by_reason']}; F2_HOLD lines {m1['f2_held_lines']}; SUBUNIT_HOLD "
              f"lines {m1['subunit_held_lines']}; TARGET_SHAPE_HOLD lines {m1['target_shape_held_lines']} (by sub-rule "
              f"{m1['target_shape_by_sub_rule']}).",
          f"M2 points (new - baseline): exact {m2['points']['exact_share']}, exact or family "
          f"{m2['points']['exact_or_family_share']}.",
          f"M3: lost {m3['lost']}, changed {m3['changed']}, gained {m3['gained']} (the block's ids: "
          f"{m3['gained_is_block']}).",
          f"Rows in scope {r['in_scope']}: {r['by_outcome']}; candidates {r['candidates']}, admitted statements "
          f"{r['admitted_statements']}; listed {r['listed']}.",
          f"M4: ${d['M4']['usd']}, {d['M4']['requests']} requests, {d['M4']['model_calls']} model calls; loop points "
          f"{d['M4']['points']}.", "", "<!-- end of the generated block -->", ""]
    return ("\n".join(L + list(PROSE)) + "\n").encode("utf-8")


def metrics_replace_errors(mm, paths):
    """D-232 (2): [] when metrics.json and REPORT.md each exist and their LF bytes equal HEAD's; else the reasons."""
    errs = []
    for p in paths.values():
        if not os.path.isfile(p):
            errs.append(f"{B.rel(mm, p)} absent")
            continue
        head = head_of(p)
        if head is None or head.replace(b"\r\n", b"\n") != lf_bytes(p):
            errs.append(f"{B.rel(mm, p)} is not HEAD's")
    return errs


def metrics(mm=MM, check=False, share=None, replace=False):
    out = path(mm, "runs")
    paths = {n: os.path.join(out, n) for n in ("metrics.json", "REPORT.md")}
    if replace:
        errs = metrics_replace_errors(mm, paths)
        if errs:
            raise Stop(f"metrics --replace refused: {errs}")
        old = {n: B.sha(lf_bytes(p)) for n, p in paths.items()}
    elif not check:
        have = [B.rel(mm, p) for p in paths.values() if os.path.exists(p)]
        if have:
            raise Stop(f"{have} exist (metrics writes new only; --replace, D-232)")
    d = metrics_doc(mm, share or m2_share())
    hits = TB.key_hits(d, TB.identity_keys())
    if hits:
        raise Stop(f"IDENTITY_KEYS keys in metrics.json {hits[:5]}")
    docs = {"metrics.json": B.jbytes(d), "REPORT.md": report(d)}
    if check:
        st = {n: ("MISSING" if not os.path.isfile(p) else "OK" if lf_bytes(p) == docs[n] else "DIFFERENT")
              for n, p in paths.items()}
        print("rsi11_store metrics --check: " + "; ".join(f"{s} {B.rel(mm, paths[n])} sha256 (LF) {B.sha(docs[n])}"
                                                         for n, s in st.items()))
        return 0 if all(s == "OK" for s in st.values()) else 1
    if replace:
        errs = metrics_replace_errors(mm, paths)
        if errs or {n: B.sha(lf_bytes(p)) for n, p in paths.items()} != old:
            raise Stop(f"metrics --replace refused: a file changed while computing {errs}")
        for p in paths.values():
            os.remove(p)
        print("rsi11_store metrics --replace: removed " + "; ".join(f"{B.rel(mm, paths[n])} sha256 (LF) {h}"
                                                                    for n, h in old.items()) + " (each == HEAD's)")
    for n, p in paths.items():
        B.write_new(p, docs[n])
    print("rsi11_store metrics: " + "; ".join(f"{B.rel(mm, p)} sha256 {B.sha(docs[n])}" for n, p in paths.items()))
    print(f"rsi11_store metrics: M1 {[d['M1'][k] for k in ('statements', 'entities', 'drug_entities')]}; "
          f"VALIDATION_M05 {d['M1']['validation_m05']}; M3 lost {d['M3']['lost']} changed {d['M3']['changed']} gained "
          f"{d['M3']['gained']}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rsi11_store.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", choices=("build", "compose", "metrics"))
    ap.add_argument("--run", type=int, metavar="K")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--replace", action="store_true",
                    help="compose over the committed store/rsi11 (D-228 (2)); metrics over HEAD's files (D-232 (2))")
    a = ap.parse_args(argv)
    form = {("build", False, True, False): lambda: build(a.run), ("compose", False, False, False): compose,
            ("compose", False, False, True): lambda: compose(replace=True),
            (None, True, True, False): lambda: check(a.run), ("metrics", False, False, False): metrics,
            ("metrics", False, False, True): lambda: metrics(replace=True),
            ("metrics", True, False, False): lambda: metrics(check=True)}.get(
        (a.command, a.check, a.run is not None, a.replace))
    if form is None:
        ap.error("give one of: build --run K | compose [--replace] | --check --run K (K >= 3) | "
                 "metrics [--replace | --check]")
    A3.install_guards(VARIANT)
    try:
        return form()
    except Stop as e:
        print(f"rsi11_store: STOP {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
