"""RSI-10 write-backs to registry/targets.json, in two stages (HANDOFF-2026-10-19d §7). Offline; runs under
tools/rsi5_guard.py installed with no URL (no network).

    py -B discovery/mechmap/tools/rsi10_yields.py [--check]   # writes targets.json; --check rebuilds and compares

v1, T0 step 7 (build): each of the nine sheet-C targets gains a `ruling` record (decision D-069, its sheet item, verdict
ADMIT_NARROWED, REJECTED or DEFERRED_TO_AUDIT, and the rule in one line). Every other field and every other entry stays
unchanged. The base is targets.json as committed at b089fc5 (the file D-069 read; rsi8b_yields.py's write, read with git
show, sha256 pinned). Before writing, the stage checks that each target still carries the expected_rows and yield basis
D-069 ruled on (brief §3 and F5), so a ruling never lands on an entry that has moved.

v2, T3-a (build_t3a, D-092): on top of the T0 stage, whose text must still hash to the T0 write (T0_SHA256):
- the six entries of the five admitted rulings get their realised yield (basis CYCLE) from runs/RSI-10/metrics.json,
  new-pairs.json, pairs-t1.json and store/rsi10/manifest.json (sha256 pinned); a C4 row's target is its pairs-t1 row's
  `targets` name (B19); the AUDIT record is kept as `supersedes.AUDIT`, and expected_rows = hits (realised);
- the C1, C2 and C7 `ruling.rule` lines are rewritten to D-069's text as amended by D-073, D-076 and D-077;
- RESOLVED_NOT_ROUTED gets the c3-not-routed audit's yield (basis AUDIT, audit.json sha256 pinned; the BOUND record kept
  as `supersedes.BOUND`), expected_rows its rows_est, and `ruling.verdict` REJECTED (D-074);
- the list is re-sorted by expected_rows, descending (rsi6_yields.py T3's stable sort), ties in rank order where the
  tied entries carry a rank (fields.expected_rows); entries whose expected_rows did not change keep their T0 order.
No other field changes, no top-level block is added (D-092 (c)), and A4 needs no change (D-092 (B18)): the stage asserts
that the only keys or strings naming affinity, before and after, are two rule texts (sha256 pinned), so no count of the
registered affinity table is left.
"""
import collections
import hashlib
import itertools
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

G.install(urls=())

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
TARGETS = os.path.join(MM, "registry", "targets.json")
BASE = {"commit": "b089fc5", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "f0567b8d2c34f72d906bfe1efb438a0cc10afddc40b182079e25e293f798ec3e"}
DECISION = "D-069"
VERDICTS = ("ADMIT_NARROWED", "REJECTED", "DEFERRED_TO_AUDIT")

C1 = ("exactly the blocked-2 audit's rule: a cell line, transfected or tumour cell place -> context.system IN_VITRO_CELL_LINE "
      "and a culture -> PRIMARY_CULTURE, each with context.preparation its normalised name and region null; a subcellular place "
      "(terminals, processes, membranes, spines, cell bodies, dendrites, axons, neuropil) -> context.compartment, region null; "
      "'X cells in <region>' -> cell population plus region; anything else stays NON_ANATOMICAL")
C2 = ("a slash, 'and' or 'or' form whose two or more members each resolve to one store protein or family id is ONE entity, never "
      "split into member edges: shape COMPLEX only when the mention carries a complex word (heteromer, heterodimer, dimer, complex), "
      "otherwise GROUP; the FamPlex family id where the member set equals exactly one family's member set (RSI-6 fix e's test); "
      "cascades, processes, ratios and cell populations stay out")
C3 = ("basis BOUND and 103 > 100, so R6-10 requires a counts-only audit before a brief: it lists the 36 ChEBI ids with names and "
      "roles, classifies each against r2-admission-v1's own stated criterion and measures rows; ruled on its output, and the "
      "registered exclusion stands until then")
C4 = ("one GENOTYPE entity {gene id, LOSS_OF_FUNCTION}, distinct from the gene's own id; genetic-loss words only (knockout, KO, "
      "null, -/-, deletion, deficient, deficiency, lacking, lack of, loss of), 'inactivation' only when the same mention says "
      "genetic or conditional; knock-in, 'mutant', transgenic lines, strains with no single named gene, '<subunit>-lacking "
      "<receptor>' and two-gene forms stay out; a cell-type qualifier is kept as a note")
C5 = ("the registered exclusion stands: a tracer is the measuring instrument, not the actor ([3H]GABA, [3H]dopamine and "
      "[11C]raclopride uptake and binding-potential measures would become edges of the transmitter or the drug), and a "
      "ligand-named site hides what else the ligand labels (spiperone: D2, D3, D4, 5-HT2A); a later design may carry such a "
      "measure on the protein end as a readout, not this cycle")
C6 = ("a co-administered combination of two or more named components, each one store drug or small molecule, is ONE COMBINATION "
      "entity, never split; classes, alternatives, sequences, ratios and controls stay out; a racemate '(+/-)-X' maps to X's store "
      "id only where that id's own record is the racemate or stereo-unspecified (checked per id and listed), otherwise it stays out")
C7 = ("the FamPlex family is chosen only when the name matches the family's own name or label and every non-member candidate "
      "matches only through an alias or synonym field (ERK over EPHB2's alias, Rap1 over TERF2IP's); two FamPlex candidates "
      "('PP1') stay AMBIGUOUS; an alias never beats a primary name (D-020)")

# target -> (sheet item, verdict, rule, expected_rows at the base, yield basis at the base)
RULINGS = {
    "PLACE_CLASS:NON_ANATOMICAL": ("C1", "ADMIT_NARROWED", C1, 57, "AUDIT"),
    "COMPLEX_FORM": ("C2", "ADMIT_NARROWED", C2, 41, "AUDIT"),
    "RESOLVED_NOT_ROUTED": ("C3", "DEFERRED_TO_AUDIT", C3, 103, "BOUND"),
    "REGISTERED_CLASS:LOSS_OF_FUNCTION": ("C4", "ADMIT_NARROWED", C4, 16, "AUDIT"),
    "REGISTERED_CLASS:GENOTYPE_OR_STRAIN": ("C4", "ADMIT_NARROWED", C4, 8, "AUDIT"),
    "REGISTERED_CLASS:RADIOLIGAND": ("C5", "REJECTED", C5, 13, "AUDIT"),
    "REGISTERED_CLASS:RADIOLIGAND_SITE": ("C5", "REJECTED", C5, 3, "AUDIT"),
    "REGISTERED_CLASS:MIXTURE": ("C6", "ADMIT_NARROWED", C6, 11, "AUDIT"),
    "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER": ("C7", "ADMIT_NARROWED", C7, 10, "AUDIT"),
}

# ---- v2, T3-a (D-092) ----
T0_SHA256 = "f8802409bac7b1dcff5b2e0da7303d113565338e259a64ddb7a225d79e89e8a8"   # targets.json as T0 wrote it (4cc4da6..7ff9f0c)
INPUTS = {"runs/RSI-10/metrics.json": "c3dde163ec025577e56ca0f5bb8278c1260efa2b759a4bc5a97f3f12c91359ff",
          "runs/RSI-10/new-pairs.json": "92c5f7deb9fac7bcf40ff92eca02a6ab3072d91fec599d41267a101bd30b5b13",
          "runs/RSI-10/pairs-t1.json": "4bef9b1d2b68616539daee713b6b30140c670bbe58fbc6020aa4bd7b4cbc3fc5",
          "store/rsi10/manifest.json": "ef1155015707049625625f1c0b0fd6e8ca6daf3b791d370c9931e8eccb70c577"}
C3_AUDIT = "<work>/audits/c3-not-routed/audit.json"
C3_AUDIT_SHA256 = "b3507385bf8447c65770c1770b8cc7010bb6756dd125ff9dd52eaa81e412f9b1"
C3_TARGET = "RESOLVED_NOT_ROUTED"
DATE = "2026-10-20"
COMMAND = ("py -B discovery/mechmap/tools/rsi10_yields.py --check; py -B discovery/mechmap/tools/rsi10_metrics.py --check; "
           "py -B discovery/mechmap/tools/rsi10_store.py --check")

C1_T3 = ("D-069 as amended by D-073, D-076 (b) and D-077 (c): exactly the blocked-2 audit's rule: a cell line, transfected or "
         "tumour cell place -> context.system IN_VITRO_CELL_LINE and a culture -> PRIMARY_CULTURE, each with context.preparation "
         "its normalised name and region null; a subcellular place -> context.compartment, region null, the compartment list "
         "being the audit's code list exactly (blocked-1 PLACE_CLASSES :195), 'postsynaptic' included; compartments read the "
         "list words ('nerve terminal' -> terminal, 'postsynaptic densities' -> postsynaptic), and a mention naming several "
         "compartments keeps them all, joined ' + '; 'X cells in <region>' -> cell population plus region; anything else stays "
         "NON_ANATOMICAL")
C2_T3 = ("D-069 as amended by D-073 and D-077 (b): members split on '/', ' and ', ' or ', a comma list, or a hyphen between two "
         "receptor names, with shared heads carried (blocked-1 rule_complex :162-173); a form whose two or more members each "
         "resolve to one store protein or family id is ONE entity, never split into member edges: shape COMPLEX only when the "
         "mention carries a word of the audit's COMPLEX_WORD list (:152: heteromer, heterodimer, dimer, complex, homomer, "
         "oligomer, heterotrimer, holoenzyme, tetramer), otherwise GROUP; a hyphen form ('A2A-D2') is admitted only as COMPLEX, "
         "with a complex word in the mention, otherwise it stays out; the FamPlex family id applies to a GROUP only, where the "
         "member set equals exactly one family's member set (RSI-6 fix e's test), and a COMPLEX keeps its members; cascades, "
         "processes, ratios and cell populations stay out")
C7_T3 = ("D-069 as amended by D-076 (a) and D-077 (a): the FamPlex family is chosen only when the name matches the family's own "
         "name or label and every non-member candidate is alias-only, its cached primary gene name differing from the "
         "normalised mention (EPHB2, TERF2IP, RABGEF1 vs 'ERK', 'Rap1'; no fetch); a '<long form> (<abbr>)' mention is admitted "
         "when the abbreviation passes this test and the long form maps to the same fam:FPLX id in the cached FamPlex grounding "
         "map (discovery/mechmap/work/cache/rsi3/e80ac29470df2a5c_grounding_map.csv), otherwise it stays AMBIGUOUS; two FamPlex "
         "candidates ('PP1') stay AMBIGUOUS; an alias never beats a primary name (D-020)")
RULES_T3 = {"C1": C1_T3, "C2": C2_T3, "C7": C7_T3}
UNIT = ("quarantined rows (one statement each; two rows may share one): hits are the ruling's new RSI10_CANDIDATE statements "
        "in store/rsi10 behind this target's admitted rows")
HITS_BASIS = ("store/rsi10/manifest.json admitted_rows (row#slot -> stmt ids) joined to runs/RSI-10/pairs-t1.json rows' "
              "`targets` (audit prefix stripped); distinct stmt ids per target, summing per ruling to metrics.json "
              "M1.by_ruling; expected_rows = hits (realised)")
CYCLE_NOTE = ("realised by RSI-10 (inert store, unwired), adopted by the orchestrator (D-091) after its blind check; verdicts are "
              "S10's hand check (runs/RSI-10/new-pairs.json); given rulings D-085 (G1-G3), D-086 and D-089 (B16 c, B16 d)")
C3_NOTE = ("D-074: REJECTED; the r2-admission-v1 list is not extended: the list's own kind yields at most 4 rows (listed_class "
           "rows_est), under the 20-row floor")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(path, want):
    with open(path, "rb") as f:
        raw = f.read()
    if sha256(raw) != want:
        sys.exit(f"rsi10_yields: {path} does not match its pinned sha256")
    return json.loads(raw.decode("utf-8"))


def cycle(entry_rows):
    """target -> RSI-10's realised yield (basis CYCLE), from the adopted build's run files and store manifest."""
    m, np_, pt, man = (pinned(os.path.join(MM, p), s) for p, s in INPUTS.items())
    where = {}   # "<row>#<slot>" -> (pair, ruling, target)
    for p in pt["pairs"]:
        for r in p["rows"]:
            names = {x.split(" ", 1)[1] for x in r["targets"]}
            k = f"{r['row']}#{r['slot']}"
            if len(names) != 1 or k in where:
                sys.exit(f"rsi10_yields: pairs-t1 row {k} is not in exactly one target ({sorted(names)})")
            where[k] = (p["pair"], p["ruling"], names.pop())
    for _, ru, t in where.values():
        if RULINGS.get(t, ("", "", "", 0, ""))[:2] != (ru, "ADMIT_NARROWED"):
            sys.exit(f"rsi10_yields: pairs-t1 target {t} is not an admitted target of ruling {ru}")
    listed = collections.Counter(t for _, _, t in where.values())
    rows, stmts, pairs = collections.Counter(), collections.defaultdict(set), collections.defaultdict(set)
    held, p4, seen = collections.defaultdict(collections.Counter), collections.Counter(), set()

    def place(k, pair, ruling=None):
        if k not in where or where[k][0] != pair or (ruling and where[k][1] != ruling) or k in seen:
            sys.exit(f"rsi10_yields: manifest row {k} ({pair}) is not one unseen pairs-t1 row of that pair")
        seen.add(k)
        return where[k][2]

    for ru, by_pair in man["admitted_rows"].items():
        for pair, by_row in by_pair.items():
            for k, ids in by_row.items():
                t = place(k, pair, ru)
                rows[t] += 1
                stmts[t].update(ids)
                pairs[t].add(pair)
    for rule, by_pair in man["held_by_rule"].items():
        for pair, ks in by_pair.items():
            for k in ks:
                held[place(k, pair)][rule] += 1
    for pair, by_row in man["p4_listed"].items():
        for k in by_row:
            p4[place(k, pair)] += 1
    c = man["counts"]
    if (seen != set(where) or sum(rows.values()) != c["admitted_rows"] or sum(p4.values()) != c["p4_listed_rows"]
            or sum(sum(h.values()) for h in held.values()) != c["held_rows"] or len(where) != c["table_rows"]):
        sys.exit("rsi10_yields: manifest admitted + held + p4_listed rows do not partition pairs-t1's rows")
    owner = collections.Counter(s for v in stmts.values() for s in v)
    if any(n > 1 for n in owner.values()):
        sys.exit("rsi10_yields: a statement sits behind rows of two targets")
    m1 = m["M1"]
    for ru, want in m1["by_ruling"].items():
        ts = [t for t in stmts if RULINGS[t][0] == ru]
        if (sum(len(stmts[t]) for t in ts) != want or sum(rows[t] for t in ts) != m1["by_ruling_manifest"][ru]["rows"]
                or set().union(*(pairs[t] for t in ts)) != set(m1["by_ruling_manifest"][ru]["pairs"])):
            sys.exit(f"rsi10_yields: ruling {ru}'s per-target split does not sum to metrics.json M1")
    if len(owner) != m1["new_statements"] or np_["summary"]["statements"] != m1["new_statements"]:
        sys.exit("rsi10_yields: new statements differ between the manifest, metrics.json and new-pairs.json")
    verdicts, unsure = collections.defaultdict(collections.Counter), collections.defaultdict(list)
    pair_target = {pair: t for pair, _, t in where.values()}
    if len(set(where.values())) != len(pair_target):
        sys.exit("rsi10_yields: a pair's rows sit in two targets")
    reasons = {u["pair"]: u["reason"] for u in np_["summary"]["unsure"]}
    for p in np_["pairs"]:
        t = pair_target[p["pair"]]
        verdicts[t][p["verdict"]] += 1
        if p["verdict"] != "OK":
            unsure[t].append({"pair": p["pair"], "verdict": p["verdict"], "reason": reasons[p["pair"]]})
    if any(sum(verdicts[t].values()) != len(pairs[t]) for t in set(verdicts) | set(pairs)):
        sys.exit("rsi10_yields: new-pairs.json judges a different pair set from the manifest's admitted pairs")
    expected = {}
    for a in pt["counts"]["against_t1a"]:
        t = a["target"].split(" ", 1)[1]
        if a["rows_new_listed"] is not None:
            if t in expected and expected[t] != a["rows_new_listed"]:
                sys.exit(f"rsi10_yields: two pair-list estimates for {t}")
            expected[t] = a["rows_new_listed"]
    inputs16 = {p: s[:16] for p, s in INPUTS.items()}
    out = {}
    for t in listed:
        h = len(stmts[t])
        if rows[t] + sum(held[t].values()) + p4[t] != listed[t]:
            sys.exit(f"rsi10_yields: {t}'s admitted, held and p4-listed rows do not add up to its pair-list rows")
        v = {"basis": "CYCLE", "cycle": "RSI-10", "item": RULINGS[t][0], "n": entry_rows[t], "hits": h, "rows_est": h,
             "rows_admitted": rows[t],
             "unit": UNIT, "hits_basis": HITS_BASIS, "pairs_admitted": len(pairs[t]), "pair_list_rows": listed[t],
             "rows_new_expected": expected[t],
             "verdicts_on_admitted": dict(sorted(verdicts[t].items())),
             "held_by_rule": dict(sorted(held[t].items())), "p4_listed_rows": p4[t],
             "command": COMMAND, "sha": "af6ad33",
             "sha_basis": "metrics.json and new-pairs.json at af6ad33 (T2-2), store/rsi10 at d5449a0 (T2-1), pairs-t1.json "
                          "at 03f3618 (T1b-2)",
             "date": DATE, "inputs_sha256_16": inputs16, "note": CYCLE_NOTE}
        if unsure[t]:
            v["flagged"] = unsure[t]
        out[t] = v
    return out


def c3_yield(t):
    full = pinned(C3_AUDIT, C3_AUDIT_SHA256)
    a = full["yield"]
    tot, cls = a["total"], {r["class"]: r for r in a["table"]}
    if tot["rows"] != t["rows"] or a["rows_in_two_classes"] != 0:
        sys.exit(f"rsi10_yields: the C3 audit's rows {tot['rows']} are not {C3_TARGET}'s rows {t['rows']}")
    lc = cls["LISTED_CLASS"]
    keys = ("ids", "rows", "rows_est", "rows_est_strict")
    return {"basis": "AUDIT", "n": tot["rows"], "hits": tot["rows_est"], "rows_est": tot["rows_est"],
            "rows_est_strict": tot["rows_est_strict"],
            "rows_est_without_wrong_sense_ids": tot["rows_est_without_wrong_sense_ids"],
            "rows_unknown_other_end": tot["rows_unknown_other_end"], "rows_by_other_end": tot["rows_by_other_end"],
            "ids": tot["ids"], "unit": a["unit"],
            "hits_basis": "the audit's yield.total: n = rows joined to a RESOLVED_NOT_ROUTED id (rows); hits = rows_est, rows "
                          "whose other end is RESOLVED (an upper bound: places and readouts not replayed); expected_rows = "
                          "rows_est (the audit's own estimate)",
            "listed_class": {k: lc[k] for k in keys + ("id_list",)},
            "by_class": {c: {k: r[k] for k in keys} for c, r in cls.items()},
            "command": "py -B -I audit.py  (cwd <work>/audits/c3-not-routed)",
            "sha": full["rev"][:7], "date": "2026-10-19", "audit": C3_AUDIT, "audit_sha256": C3_AUDIT_SHA256,
            "ruled_by": "D-074", "note": C3_NOTE, "supersedes": {"BOUND": t["yield"]}}


def affinity_paths(o, path=()):
    """every (target, key path) whose key or string value names affinity; the full path for anything outside targets."""
    if isinstance(o, dict):
        for k, v in o.items():
            p = path + (k,)
            if "affinity" in k.lower():
                yield p
            yield from affinity_paths(v, p)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            p = path + ((v.get("target", i) if isinstance(v, dict) and path == ("targets",) else i),)
            yield from affinity_paths(v, p)
    elif isinstance(o, str) and "affinity" in o.lower():
        yield path


# A4 (D-092 (B18)): the only keys or strings that name affinity are these two rule texts (sha256, first 16), neither a
# count of the registered affinity table; any other one stops the build
A4_RULE_TEXTS = {("targets", "R1_COVERAGE_DRUGS", "yield", "hits_basis"): "7ff5a20a7735b918",
                 ("targets", "R1_COMPLEX_GROUP_TARGETS", "yield", "quarantined_meaning", "NO_QUANT"): "680b2c465a7725ab"}


def at(o, path):
    for k in path:
        o = next(t for t in o if t["target"] == k) if isinstance(o, list) else o[k]
    return o


def resort(targets):
    """expected_rows descending, stable (rsi6_yields.py T3); within a tie, the entries that carry a rank take the slots they
    hold in rank order (fields.expected_rows: 'ties keep rank order'); entries without a yield follow in their order."""
    measured = sorted((t for t in targets if t.get("expected_rows") is not None), key=lambda t: -t["expected_rows"])
    for _, grp in itertools.groupby(range(len(measured)), key=lambda i: measured[i]["expected_rows"]):
        slots = [i for i in grp if measured[i].get("rank") is not None]
        for i, t in zip(slots, sorted((measured[i] for i in slots), key=lambda t: t["rank"])):
            measured[i] = t
    return measured + [t for t in targets if t.get("expected_rows") is None]


def build_t3a():
    text0, _ = build()
    if sha256(text0.encode("utf-8")) != T0_SHA256:
        sys.exit("rsi10_yields: the T0 stage no longer rebuilds the T0 write")
    d0 = json.loads(text0)
    cy = cycle({t["target"]: t["rows"] for t in d0["targets"]})
    targets = []
    for t in d0["targets"]:
        n = t["target"]
        if n in cy:
            t = dict(t, **{"yield": dict(cy[n], supersedes={"AUDIT": t["yield"]}),
                           "expected_rows": cy[n]["hits"]})
            if t["ruling"]["item"] in RULES_T3:
                t["ruling"] = dict(t["ruling"], rule=RULES_T3[t["ruling"]["item"]])
        elif n == C3_TARGET:
            v = c3_yield(t)
            t = dict(t, **{"yield": v, "expected_rows": v["rows_est"], "ruling": dict(t["ruling"], verdict="REJECTED")})
        targets.append(t)
    out = dict(d0, targets=resort(targets))
    # structural guard: only the named fields of the named entries differ from the T0 stage, and entries whose
    # expected_rows did not change keep their T0 order
    kept = [t["target"] for t in d0["targets"] if t["target"] not in cy and t["target"] != C3_TARGET]
    if [t["target"] for t in out["targets"] if t["target"] in set(kept)] != kept:
        sys.exit("rsi10_yields: the re-sort moved an entry whose expected_rows did not change")
    if list(out) != list(d0) or any(out[k] != d0[k] for k in d0 if k != "targets"):
        sys.exit("rsi10_yields: a top-level field changed")
    before = {t["target"]: t for t in d0["targets"]}
    if len(out["targets"]) != len(before) or {t["target"] for t in out["targets"]} != set(before):
        sys.exit("rsi10_yields: the entry list changed")
    if set(cy) != {n for n, r in RULINGS.items() if r[1] == "ADMIT_NARROWED"}:
        sys.exit(f"rsi10_yields: realised yields for {sorted(cy)}, not the six admitted entries")
    for b in out["targets"]:
        a, n = before[b["target"]], b["target"]
        changed = {k for k in a if a[k] != b.get(k)}
        allowed = {"yield", "expected_rows", "ruling"} if n in cy or n == C3_TARGET else set()
        if list(b) != list(a) or not changed <= allowed:
            sys.exit(f"rsi10_yields: {n} changed beyond its T3-a fields ({sorted(changed)})")
        if "ruling" in changed:
            rc = {k for k in a["ruling"] if a["ruling"][k] != b["ruling"][k]}
            want = {"verdict"} if n == C3_TARGET else {"rule"} if a["ruling"]["item"] in RULES_T3 else set()
            if list(b["ruling"]) != list(a["ruling"]) or rc != want:
                sys.exit(f"rsi10_yields: {n}'s ruling changed in {sorted(rc)}")
    for doc in (d0, out):
        hits = set(affinity_paths(doc))
        if hits != set(A4_RULE_TEXTS) or any(sha256(at(doc, p).encode("utf-8"))[:16] != s for p, s in A4_RULE_TEXTS.items()):
            sys.exit(f"rsi10_yields: A4 check failed: affinity keys or strings at {sorted(hits)}")
    return dump(out), out, cy


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=True) + "\n"


def base_targets():
    raw = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi10_yields: base targets.json does not match its pinned sha256")
    d = json.loads(raw.decode("utf-8"))
    if dump(d) != raw.decode("utf-8"):
        sys.exit("rsi10_yields: the base does not round-trip through this tool's format")
    return d


def build():
    d0 = base_targets()
    targets, seen = [], set()
    for t in d0["targets"]:
        # three non-C entries (STORE_SUBTYPE_PAREN, STORE_SUBTYPE_DROP, GRANULARITY_SUBREGION) carry an earlier string ruling:
        # kept as they are; a C target must carry none yet
        if t["target"] in RULINGS:
            if "ruling" in t:
                sys.exit(f"rsi10_yields: {t['target']} already carries a ruling at the base")
            item, verdict, rule, rows, basis = RULINGS[t["target"]]
            if verdict not in VERDICTS or t["expected_rows"] != rows or t["yield"]["basis"] != basis:
                sys.exit(f"rsi10_yields: {t['target']} is not the entry {DECISION} ruled on "
                         f"(expected_rows {t['expected_rows']}, basis {t['yield']['basis']})")
            t = dict(t, ruling={"decision": DECISION, "item": item, "verdict": verdict, "rule": rule})
            seen.add(t["target"])
        targets.append(t)
    if seen != set(RULINGS):
        sys.exit(f"rsi10_yields: targets not in targets.json: {sorted(set(RULINGS) - seen)}")
    out = dict(d0, targets=targets)
    if list(out) != list(d0) or any(out[k] != d0[k] for k in d0 if k != "targets"):
        sys.exit("rsi10_yields: a top-level field changed")
    if len(targets) != len(d0["targets"]):
        sys.exit("rsi10_yields: the entry list changed")
    for a, b in zip(d0["targets"], targets):
        if (b != a and a["target"] not in RULINGS) or (a["target"] in RULINGS and (
                {k: x for k, x in b.items() if k != "ruling"} != a or list(b)[:len(a)] != list(a) or "ruling" not in b)):
            sys.exit(f"rsi10_yields: {a['target']} changed beyond its ruling")
    return dump(out), [t for t in targets if t["target"] in RULINGS]


def main():
    text, out, cy = build_t3a()
    print(f"rsi10_yields: T0 stage rebuilds the T0 write (sha256 {T0_SHA256[:16]}); inputs match their pins")
    for t in out["targets"]:
        if t["target"] in RULINGS:
            r, y = t["ruling"], t["yield"]
            print(f"{t['target']}: {r['decision']} {r['item']} {r['verdict']} expected_rows {t['expected_rows']} "
                  f"basis {y['basis']}" + (f" hits {y['hits']} rows_admitted {y['rows_admitted']} "
                                           f"verdicts {y['verdicts_on_admitted']}" if t["target"] in cy else ""))
    print("rsi10_yields: A4: 'affinity' only in " + ", ".join(".".join(p[1:]) for p in sorted(A4_RULE_TEXTS))
          + " (rule texts, sha256 pinned); no affinity count left")
    if "--check" in sys.argv[1:]:
        with open(TARGETS, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi10_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi10_yields: wrote discovery/mechmap/registry/targets.json")


if __name__ == "__main__":
    main()
