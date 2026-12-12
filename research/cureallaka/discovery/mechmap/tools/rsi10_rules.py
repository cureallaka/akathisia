"""RSI-10 rules (HANDOFF-2026-10-19d §6 P1 as amended by D-073; §7 T1a, split by D-073 into T1a-1 and T1a-2). No model
call; no network: importing tools/rsi6_rules.py installs tools/rsi4_guard.py with no URL, and this cycle's code runs
inside rsi6_rules.rsi5_scope() (D-035 ruling 1), exactly as rsi6_rules v1.3+ does.

    py -B discovery/mechmap/tools/rsi10_rules.py            # reproduce both audits' counts, write runs/RSI-10/t1a.json
    py -B discovery/mechmap/tools/rsi10_rules.py --check    # recompute and compare with the file byte for byte

T1a-1 (this version): each blocked audit's ADMIT count is reproduced under the audit's own rule, before any ruling is
measured against it. Both audit.py modules are loaded read-only, with their audit.py and audit.json sha256 pinned; their
main() and save() are never called (they write in the loop folder). Every input is the audits' own: tracked files by
`git show` at their commit, untracked files only after their sha256 matches the audit's manifest (the audits' load_inputs
stop otherwise). Each target is evaluated by the audit's own section_target over the audit's own rows, so a target
reproduces when n, hits, rows_est and the outcome counts equal audit.json's; `section_equal` says whether the whole
target section is equal too. The tool exits 1 when any count differs.

    blocked-1 (677f9cd): COMPLEX_FORM (C2), PLACE_CLASS:NON_ANATOMICAL (C1), REGISTERED_CLASS:MIXTURE (C6),
                         REGISTERED_CLASS:GENOTYPE_OR_STRAIN (C4)
    blocked-2 (51ae3e9): REGISTERED_CLASS:LOSS_OF_FUNCTION (C4), AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER (C7),
                         PLACE_CLASS:NON_ANATOMICAL (C1, finished from the row-level quarantine)

T1a-2 (v1.1): the ruling functions C1, C2, C4, C6, C7 (D-069 as amended by D-073 and D-076; brief §10 B5-B8) take the
audit's own signature (blocked-1 fn(m, store); blocked-2 fn(m, store, ctx=None)) and are swapped into the audit module
in-process only (mod.RULES[name]; blocked-2's PLACE through B.A1.rule_place, which eval_place and B.RULES[PLACE] both
call), restored after. Each target's section is rerun under its ruling, and every row is diffed against the audit's own
rule: ADMIT->OUT, OUT->ADMIT, ADMIT changed (the admitted entity or field differs) or same, with the ids that move. The
evidence C6 and C7 read is cached and pinned (file and sha256); nothing is fetched, and an id whose deciding record or
field is not cached stays out with its reason (D-075). The tool exits 1 when a replicated audit rule disagrees with the
audit's, when C1 moves a row (D-073: its decision is the audit's list exactly) or when a row id repeats.
"""
import collections
import contextlib
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import rsi6_rules as R6  # noqa: E402  (installs rsi4_guard with no URL; rsi5_scope for this cycle's code)

VERSION = "rsi10-rules/v1.3"  # v1.3 (S6, T1b-2): D-079 (a), C4's Q-allele alternative anchored (Hdh-prefixed or standalone, case-sensitive Q<digits>; C4_NOT_LOSS only); v1.2 (S5, T1b-1): D-077 (a), the cached primary gene name decides C7's non-member test (make_c7 only); v1.1 (S4, T1a-2): the five ruling functions, the section rerun and the row diff; v1.0 (S3, T1a-1): the audits' counts reproduced under their own rules
MM = R6.MM
OUT = os.path.join(MM, "runs", "RSI-10", "t1a.json")
AUDITS = R6.AUDITS
PINS = {"blocked-1": {"audit.py": "d99d5281de3e308266b8e793329a0119f0c785f1821d6db6d93750411c9a3b7e",
                      "audit.json": "3417143e6eea26a282115dd4ae6456c4bd6b4d2933be1f684bd48f8dec3ee080"},
        "blocked-2": {"audit.py": "828e89d053160df67c651be722c68d4a2a55aa2032cdf55e431257cd883232fe",
                      "audit.json": "c6bfc447806723be038548ac1ab367e99415e2c8a922cb9895a6e5892619371e"}}
PLACE = "PLACE_CLASS:NON_ANATOMICAL"
TARGETS = {"blocked-1": ("COMPLEX_FORM", PLACE, "REGISTERED_CLASS:MIXTURE", "REGISTERED_CLASS:GENOTYPE_OR_STRAIN"),
           "blocked-2": ("REGISTERED_CLASS:LOSS_OF_FUNCTION", "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER", PLACE)}
RULING = {"COMPLEX_FORM": "C2", PLACE: "C1", "REGISTERED_CLASS:MIXTURE": "C6", "REGISTERED_CLASS:GENOTYPE_OR_STRAIN": "C4",
          "REGISTERED_CLASS:LOSS_OF_FUNCTION": "C4", "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER": "C7"}
COMMAND = "py -B discovery/mechmap/tools/rsi10_rules.py"

# T1a-2 evidence: cached files only, pinned by path (under MM/work/cache) and content sha256; never a request (D-075)
CACHE = os.path.join(MM, "work", "cache")
GROUNDING_MAP = ("rsi3/e80ac29470df2a5c_grounding_map.csv",  # FamPlex grounding_map.csv at e19b3a9 (D-076: sha256 recorded)
                 "a4585ea83411b017c64ba3989b346724a8161b426bc1f1a7ded65534b0cf5879")
CHEMBL_FILES = {  # molecule record of each racemate id: CHEMBL26 direct; CHEMBL286080 inside a molecule list page
    "chembl:CHEMBL26": ("http/b4/b438a487424d7511ad0f4ea1c1265c842844af34b89dfc102718ef54ead07d4c.json",
                        "04e127dea7aa0df6f1617a23c4bac95487feea562bfecf65197a6a46940efb18"),
    "chembl:CHEMBL286080": ("http/cd/cd5cedb70b0397fff3ff822380e74e2934cfa8f0135d98f066f87ce71a5060dd.json",
                            "48f00105c603624c4722b3eae9e67d04aa5c829db6e9791a399bce96c9cb8cce")}
UNIPROT_FILES = {  # the C7 non-members: UniProt search pages (fields=accession,gene_primary,organism_id,...)
    "P29323": (("http/dc/dcb03b5997182097828eafec1bc45a8a0a4965abc4c871270172e15c1c33172c.json",
                "3317415782ff0e0db7001c09f85b53c49570fe61f0695856aa17b1ca8109cfc9"),
               ("http/fa/fa91c8191a48c8689255dc9cad76d3be47f4ec5cab7dbb0224f901ad377d9440.json",
                "2edb8be0b4bb4343e4e15c4ea91523609a3d7ae65a4d377b1f23f781d268f63f")),
    "Q9NYB0": (("http/8d/8db83b00edb5010bb8c59654598ec424d80f0a5c425d3d482ad377e521ebc511.json",
                "262259434395c0f571780186cba723d8417d5fa2e87042eec6809915690591be"),),
    "Q9UJ41": (("http/8d/8de5d08f33a713d35402b32a686ef411789ba48de293f532a1086a10de633129.json",
                "56387030794d2d95d271ba7bed70d8508ec75525cc03811f533ee1342c24f419"),)}
RULE_TEXT = {
    "C1": "RSI-10 C1 (D-069, D-073, D-076): the audit's place classes exactly (first match, same order). A cell line, "
          "transfected or tumour cell place -> context.system IN_VITRO_CELL_LINE, context.preparation its canonical name; "
          "a culture -> PRIMARY_CULTURE, the mention normalised; a subcellular place -> context.compartment, every "
          "compartment word singular (adjacent words merged), several joined ' + '; 'X cells in <region>' -> "
          "context.cell_population plus context.region. Region null otherwise.",
    "C2": "RSI-10 C2 (D-069, D-073): the audit's complex rule (members split on '/', ' and ', ' or ', a comma list or a "
          "hyphen between two receptor names, shared heads carried); a hyphen form without a complex word stays out; a "
          "GROUP whose member set equals exactly one FamPlex family's member set is that family id.",
    "C4": "RSI-10 C4 (D-069): one GENOTYPE entity {the gene's one store id, LOSS_OF_FUNCTION} for knockout, KO, null, "
          "-/-, deletion, deficient, deficiency, lacking, lack of, loss of, and 'inactivation' only with genetic or "
          "conditional in the same mention. Knock-in, mutant and transgenic lines, '<subunit>-lacking <receptor>', "
          "'X from <genotype>', two-gene forms and genes not in the store stay out; a cell-type qualifier is a note.",
    "C6": "RSI-10 C6 (D-069, D-073): the audit's mixture rule (the word 'combination' still excludes), except that "
          "'(+/-)-X' maps to X's store id only when that id's cached ChEMBL record is the racemate (chirality 0) or "
          "stereo-unspecified (chirality -1, no '@' in canonical_smiles).",
    "C7": "RSI-10 C7 (D-069, D-076, D-077): one fam:FPLX candidate, every other a uniprot id; the mention (one plural s "
          "may drop) is the family's own id tail or store label; each non-member's cached primary gene name (and its "
          "recommended name, where cached) differs from it, so the non-member matches only through an alias; a '<long "
          "form> (<abbr>)' mention tests the abbreviation and needs the long form to ground to the same fam:FPLX id in "
          "the cached FamPlex grounding map. A record not cached keeps the mention AMBIGUOUS (D-075)."}
CHOICES = [
    "C7 (D-077 (a), a given ruling): the cached primary gene name decides the non-member test. The pinned UniProt "
    "pages were fetched with fields=accession,gene_primary,organism_id,reviewed,xref_hgnc,cc_alternative_products, so "
    "no non-member's cached record carries a recommended name (a scan of the HTTP cache found none for P29323, Q9NYB0 "
    "or Q9UJ41); a non-member passes as alias-only when its primary gene name differs from the mention, and a "
    "recommended name is compared only where cached. Nothing is fetched. v1.1 required the recommended name and "
    "admitted 0 rows (brief B9).",
    "C2: the family id replaces a GROUP only; a COMPLEX keeps its members, since a heteromer is not its family. The "
    "count of COMPLEX rows this touches is reported.",
    "C4: the exclusions (subunit composition, knock-in / mutant / transgenic / Tg / Q-allele, ' from ') are tested on "
    "the name and the expanded form; the loss word and the gene on the name, then the expanded form.",
    "C7: the long form is looked up in the grounding map by exact text; its FPLX groundings must be exactly the "
    "abbreviation's family.",
    "Row diff: 'same' includes OUT rows whose OUT reason text differs (both out).",
]
LINE_CANON = {"cho": "CHO", "sf9": "Sf9", "shsy5y": "SH-SY5Y", "pc12": "PC12", "hek293": "HEK293", "hek293t": "HEK293T",
              "gbm": "GBM", "neuroblastoma": "neuroblastoma", "cancercells": "cancer cells", "cellline": "cell line",
              "celllines": "cell line", "transfected": "transfected cells"}
COMP_SING = {"terminals": "terminal", "processes": "process", "membranes": "membrane", "spines": "spine",
             "cell bodies": "cell body", "dendrites": "dendrite", "axons": "axon"}
C4_SUBUNIT = re.compile(r"-lacking\s+\S+\s+receptors?\b", re.I)
C4_NOT_LOSS = re.compile(r"(?i:\b(?:knock-?ins?|mutants?|transgenic|Tg)\b)|(?:\bHdh|\b)Q\d+(?:/\d+)?")  # Q-allele anchored, case-sensitive (D-079 (a))
C4_FROM = re.compile(r"\s+from\s+", re.I)
C4_LOSS = re.compile(r"\b(?:knock-?outs?|ko|null|deletions?|deficient|deficiency|lacking|lack of|loss of)\b|[-−]/[-−]",
                     re.I)
C4_INACT = re.compile(r"\binactivation\b", re.I)
C4_GENETIC = re.compile(r"\b(?:genetic(?:ally)?|conditional(?:ly)?)\b", re.I)
C4_STRIP = re.compile(r"\b(?:knock-?outs?|ko|null|deletions?|deficient|deficiency|lacking|lack of|loss of|"
                      r"genetic(?:ally)?|conditional(?:ly)?|inactivation|selective|additional)\b|[-−]/[-−]", re.I)
LONG_ABBR = re.compile(r"\s*(.*?\S)\s*\(([^()]+)\)\s*")


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


def plain(x):
    """A section as audit.json holds it (tuples become lists)."""
    return json.loads(json.dumps(x, ensure_ascii=False))


# ---------------------------------------------------------------- the audits, read-only
def audit(b):
    """(module, audit.json) for one blocked audit, after both files' sha256 match the pins."""
    d = AUDITS + b + "/"
    for f, want in PINS[b].items():
        got = R6.sha_file(d + f)
        if got != want:
            sys.exit(f"rsi10_rules: {d}{f} sha256 {got} is not the pinned {want}")
    spec = importlib.util.spec_from_file_location("rsi10_" + b.replace("-", "_"), d + "audit.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with open(d + "audit.json", encoding="utf-8") as f:
        return mod, json.load(f)


def frame_b1(A):
    inp = A.load_inputs()
    return {"inp": inp, "store": A.Store(inp["ents"]), "cls": A.by_class(inp)}


def frame_b2(B):
    inp = B.load_inputs()
    store = B.Store(inp["ents"])
    ob, _ = B.build_obs(inp)
    inp["idx4"], inp["hash_check"] = B.rsi4_index(inp)
    inp["nonanat_names"] = {m["name"] for b, m in inp["mentions"] if inp["cause_of"](m) == B.PLACE}
    return {"inp": inp, "store": store, "ob": ob}


def rows_b2(B, fr, name):
    inp, store, ob = fr["inp"], fr["store"], fr["ob"]
    return [B.eval_place(inp, store, ob, b, m, x) if name == B.PLACE else B.eval_entity(inp, store, ob, name, b, m, x)
            for b, m, x in B.members(inp, name)]


def section(b, mod, fr, aj, name):
    """The audit's own target section, computed by its own section_target (main()'s call, without save())."""
    val = aj["validation"][name]
    if b == "blocked-1":
        return plain(mod.section_target(fr["inp"], fr["cls"], fr["store"], name, val))
    return plain(mod.section_target(fr["inp"], fr["store"], name, rows_b2(mod, fr, name), val))


def counts(sec):
    y = sec["yield"]
    return {"n": y["n"], "hits": y["hits"], "rows_est": y.get("rows_est"), "outcomes": sec["outcomes"]}


# ---------------------------------------------------------------- T1a-1: reproduction
def reproduce(loaded):
    out, bad = {}, []
    for b, names in TARGETS.items():
        mod, aj, fr = loaded[b]
        out[b] = {}
        for name in names:
            got, want = section(b, mod, fr, aj, name), aj["targets"][name]
            c, w = counts(got), counts(want)
            rec = {"ruling": RULING[name], "counts": c, "counts_equal": c == w, "section_equal": got == want}
            if c != w:
                rec["audit_json_counts"] = w
                bad.append(f"{b} {name}")
            out[b][name] = rec
    return out, bad


# ---------------------------------------------------------------- T1a-2: cached evidence (pinned, read once)
_PINNED = {}


def pinned(rel, want):
    if rel not in _PINNED:
        with open(os.path.join(CACHE, rel), "rb") as f:
            raw = f.read()
        got = hashlib.sha256(raw).hexdigest()
        if got != want:
            sys.exit(f"rsi10_rules: work/cache/{rel} sha256 {got} is not the pinned {want}")
        _PINNED[rel] = raw
    return _PINNED[rel]


def cached_body(rel, want):
    return json.loads(json.loads(pinned(rel, want).decode("utf-8"))["body"])


def chembl_record(i):
    """(the molecule record of a chembl id in its pinned file, or None; the file)."""
    if i not in CHEMBL_FILES:
        return None, None
    rel, want = CHEMBL_FILES[i]
    body = cached_body(rel, want)
    recs = [r for r in (body["molecules"] if "molecules" in body else [body])
            if r.get("molecule_chembl_id") == i.split(":", 1)[1]]
    return (recs[0] if len(recs) == 1 else None), rel


def racemate_field(i):
    """(the field that shows a store id is the racemate or stereo-unspecified, None) or (None, why not)."""
    if not str(i).startswith("chembl:"):
        return None, f"{i} is not a ChEMBL id"
    rec, rel = chembl_record(i)
    if rec is None:
        return None, f"no cached ChEMBL record of {i} (not fetched, D-075)"
    ch = rec.get("chirality")
    smi = (rec.get("molecule_structures") or {}).get("canonical_smiles") or ""
    if ch == 0:
        return f"chirality 0 (racemic mixture) in work/cache/{rel}", None
    if ch == -1 and "@" not in smi:
        return f"chirality -1 (unspecified) and no '@' in canonical_smiles {smi} in work/cache/{rel}", None
    return None, f"{i}'s cached record has chirality {ch}" + (" and stereo centres in its SMILES" if "@" in smi else "")


def uniprot_record(a):
    """{gene, recommended (None when the cached record lacks the field), files} for one accession, or None."""
    if a not in UNIPROT_FILES:
        return None
    seen = set()
    for rel, want in UNIPROT_FILES[a]:
        for r in cached_body(rel, want).get("results") or []:
            if r.get("primaryAccession") == a:
                g = (((r.get("genes") or [{}])[0]).get("geneName") or {}).get("value")
                fn = (((r.get("proteinDescription") or {}).get("recommendedName") or {}).get("fullName") or {}).get("value")
                seen.add((g, fn))
    if len(seen) != 1:
        return None
    g, fn = seen.pop()
    return {"gene": g, "recommended": fn, "files": ["work/cache/" + rel for rel, _ in UNIPROT_FILES[a]]}


_GM = {}


def grounding(text):
    """The FPLX ids the cached FamPlex grounding map gives one exact text (every row with that text)."""
    if not _GM:
        for row in csv.reader(pinned(*GROUNDING_MAP).decode("utf-8").splitlines()):
            if row:
                _GM.setdefault(row[0], set()).update(
                    "fam:FPLX:" + row[k + 1] for k in range(1, len(row) - 1, 2) if row[k] == "FPLX" and row[k + 1])
    return _GM.get(text, set())


# ---------------------------------------------------------------- T1a-2: the ruling functions
def c1_fields(A, text):
    """(class, fields) of one place mention: the audit's class (its PLACE_CLASSES, first match) and the ruling's fields."""
    for cls, rx in A.PLACE_CLASSES:
        hit = rx.search(text)
        if hit:
            break
    else:
        return None, None
    if cls == "CELL_LINE":
        return cls, {"system": "IN_VITRO_CELL_LINE", "preparation": LINE_CANON[A.squash(hit.group(1))], "region": None}
    if cls == "CULTURE":
        return cls, {"system": "PRIMARY_CULTURE", "preparation": " ".join(text.lower().split()), "region": None}
    if cls == "CELL_IN_REGION":
        cut = list(re.finditer(r"\s+in\s+(?:the\s+)?", text, re.I))[-1]
        return cls, {"cell_population": text[:cut.start()].strip(), "region": text[cut.end():].strip()}
    parts, last = [], None
    for h in dict(A.PLACE_CLASSES)["COMPARTMENT"].finditer(text):
        w = COMP_SING.get(h.group(1).lower(), h.group(1).lower())
        if last is not None and not text[last:h.start()].strip():
            parts[-1] += " " + w
        else:
            parts.append(w)
        last = h.end()
    return cls, {"compartment": " + ".join(dict.fromkeys(parts)), "region": None}


def make_c1(A):
    def c1(m, store, ctx=None):
        cls, f = c1_fields(A, m["name"])
        if cls is None:
            return False, "OUT no in-vitro, compartment or cell-in-region form"
        return True, f"ADMIT {cls} -> " + ", ".join(f"context.{k} {json.dumps(v, ensure_ascii=False)}" for k, v in f.items())
    return c1


def c2_parts(name, hyphen=True):
    """blocked-1 rule_complex :168-173, verbatim, with the receptor-hyphen alternative optional."""
    s = re.sub(r"\s\((?:[^()]|\([^()]*\))*\)", "", name)
    s = re.sub(r"\(([^()]*)\)", r"\1", s)
    s = s.replace("α", "a").replace("β", "b").replace("γ", "g")
    s = re.sub(r"(?<![\w-])((?:\d+-)?[A-Za-z]+-?)(\d+[A-Za-z]?)/(\d+[A-Za-z]?)(?!\w)",
               lambda x: x.group(1) + x.group(2) + "/" + x.group(1) + x.group(3), s)
    rx = r"\s*/\s*|\s+and\s+|\s+or\s+|,\s+" + (r"|(?<=[A-Za-z]{2})-(?=(?:dopamine\s|adenosine\s)?[A-Z]+\d)" if hyphen else "")
    return re.split(rx, s)


def c2_audit(A, m, store):
    """blocked-1 rule_complex :162-192 replicated, returning the member ids too (checked equal to the audit's on every row)."""
    name = m["name"]
    if m["kind"] not in A.COMPLEX_KINDS:
        return False, f"OUT kind {m['kind']}: not a molecular complex", []
    if A.COMPLEX_PROCESS.search(name):
        return False, "OUT names a cascade or process, not a complex", []
    members, bad = [], []
    for p in c2_parts(name):
        p = re.sub(r"-protein\b", "", p)
        toks = [t for t in re.split(r"[\s]+", p) if t and t.lower() not in A.COMPLEX_FILLER]
        if not toks:
            continue
        txt = " ".join(toks)
        i, why = store.find("PROT", txt)
        if i is None:
            j, _ = store.find("CHEM", txt)
            bad.append(f"{txt}: " + ("a small molecule, not a protein" if j else why))
        else:
            members.append(i)
    if len(members) + len(bad) < 2:
        return False, "OUT fewer than two named members", []
    if bad:
        return False, "OUT member unresolved (" + "; ".join(bad) + ")", []
    shape = "COMPLEX" if A.COMPLEX_WORD.search(name) else "GROUP"
    return True, f"ADMIT {shape}{{" + ",".join(A.short(store, i) for i in sorted(set(members))) + "}", sorted(set(members))


def make_c2(A, fams):
    def c2(m, store):
        ok, why, mem = c2_audit(A, m, store)
        if not ok:
            return ok, why
        if not A.COMPLEX_WORD.search(m["name"]) and len(c2_parts(m["name"], False)) < len(c2_parts(m["name"])):
            return False, "OUT a hyphen form with no complex word (B6)"
        fam = R6.family_for({R6.acc(i) for i in mem}, fams)
        if fam and why.startswith("ADMIT GROUP"):
            return True, f"ADMIT FAMILY {fam} {{" + ",".join(A.short(store, i) for i in mem) + "}"
        return ok, why
    return c2


def make_c4(filler):
    def c4(m, store, ctx=None):
        texts = [t for t in (m["name"], m.get("expanded")) if t]
        if any(C4_SUBUNIT.search(t) for t in texts):
            return False, "OUT a receptor's subunit composition ('X-lacking receptor'), not a loss of function"
        if any(C4_NOT_LOSS.search(t) for t in texts):
            return False, "OUT a knock-in, mutant or transgenic line, not a genetic loss"
        if any(C4_FROM.search(t) for t in texts):
            return False, "OUT a cell population of a genotype ('X from <genotype>'), not in C4"
        inact, miss = False, None
        for text in texts:
            if not C4_LOSS.search(text):
                inact = inact or bool(C4_INACT.search(text))
                if not (C4_INACT.search(text) and C4_GENETIC.search(text)):
                    continue
            toks = [w for w in re.split(r"[\s\-]+", C4_STRIP.sub(" ", text)) if w and w.lower() not in filler]
            if not toks:
                continue
            if any("/" in w for w in toks):
                return False, "OUT two genes named (" + " ".join(toks) + ")"
            tries = [(" ".join(toks), "")]
            if len(toks) > 1 and re.search(r"[A-Za-z]", toks[-1]) and len(toks[-1]) > 1:
                tries.append((toks[-1], " ".join(toks[:-1])))
            for cand, qual in tries:
                i, _ = store.find("PROT", cand)
                if i:
                    return True, (f"ADMIT GENOTYPE{{{store.label.get(i) or i} loss of function}}"
                                  + (f" (cell-type note: {qual})" if qual else ""))
            miss = miss or f"OUT no store/rsi4 gene or protein named ({' '.join(toks)})"
        if miss:
            return False, miss
        if inact:
            return False, "OUT 'inactivation' with no genetic or conditional in the same mention"
        return False, "OUT no genetic-loss word, or no gene named"
    return c4


def c6_racemate(A, m, store):
    """(store id, field, why not) for a '(+/-)-X' mention the audit's mixture rule reaches; None for any other."""
    text = m.get("expanded") or m["name"]
    if A.MIX_OUT_RX.search(text):
        return None
    t = A.DOSE_RX.sub("", text).strip()
    rac = A.RACEMATE_RX.match(t)
    if not rac:
        return None
    i, _ = store.find("CHEM", t[rac.end():])
    if not i:
        return None
    field, bad = racemate_field(i)
    return i, field, bad


def make_c6(A):
    def c6(m, store):
        ok, why = A.rule_mixture(m, store)
        rc = c6_racemate(A, m, store)
        if ok and rc and rc[2]:
            return False, f"OUT racemate of {A.short(store, rc[0])}: {rc[2]}"
        return ok, why
    return c6


def squash_eq(B, text, target):
    a, b = B.squash(text), B.squash(target)
    return bool(b) and (a == b or (a.endswith("s") and a[:-1] == b))


def c7_test(B, m, store, need_recommended=True):
    ok, why = B.rule_fam(m, store)
    if not ok:
        return ok, why
    cands = m.get("cands") or []
    fam = [c for c in cands if c.startswith("fam:FPLX:")][0]
    others = [c for c in cands if not c.startswith("fam:FPLX:")]
    lf = LONG_ABBR.fullmatch(m["name"])
    test, long = (lf.group(2).strip(), lf.group(1)) if lf else (m["name"], None)
    if not any(squash_eq(B, test, n) for n in (fam.split(":")[-1], store.label.get(fam)) if n):
        return False, f"OUT '{test}' is not {fam}'s own id or store label"
    for o in others:
        rec = uniprot_record(R6.acc(o))
        if rec is None:
            return False, f"OUT non-member {o}: no cached UniProt record (not fetched, D-075)"
        if need_recommended and not rec["recommended"]:
            return False, (f"OUT non-member {o}: its cached UniProt record ({', '.join(rec['files'])}) has no "
                           f"recommended name, so an alias-only match cannot be shown (not fetched, D-075)")
        for fld, v in (("primary gene name", rec["gene"]), ("recommended name", rec["recommended"])):
            if v and squash_eq(B, test, v):
                return False, f"OUT non-member {o} matches '{test}' through its {fld} ({v})"
    if long is not None and grounding(long) != {fam}:
        return False, (f"OUT long form '{long}' grounds to {sorted(grounding(long)) or 'nothing'} in the FamPlex "
                       f"grounding map, not {fam}")
    return ok, why


def make_c7(B):
    # D-077 (a): the cached primary gene name decides the non-member test; a recommended name is compared where cached
    return lambda m, store, ctx=None: c7_test(B, m, store, need_recommended=False)


# ---------------------------------------------------------------- T1a-2: swap, rerun, diff
@contextlib.contextmanager
def ruled(b, mod, name, fn, text):
    """The audit module with one target's rule swapped for the ruling (in-process only; restored after)."""
    old = mod.RULES[name]
    place2 = b == "blocked-2" and name == PLACE
    if place2:
        old_place = mod.A1.rule_place
        mod.A1.rule_place = fn
        mod.RULES[name] = (lambda m, store, ctx=None: fn(m, store), text)
    else:
        mod.RULES[name] = (fn, text)
    try:
        yield
    finally:
        mod.RULES[name] = old
        if place2:
            mod.A1.rule_place = old_place


def row_ids(ms):
    """'<orig_run or run>/<pmid>/<index><suffix>/<role>' per mention, '/<slot>' added when that does not separate them."""
    base = [f"{m.get('orig_run') or m.get('run')}/{m.get('pmid')}/{m.get('index')}{m.get('suffix') or ''}/{m.get('role')}"
            for m in ms]
    if len(set(base)) == len(base):
        return base, True
    slot = [f"{x}/{m.get('slot')}" for x, m in zip(base, ms)]
    return slot, len(set(slot)) == len(slot)


def diff(ids, ms, before, after):
    moves = {"ADMIT->OUT": [], "OUT->ADMIT": [], "ADMIT changed": []}
    same = 0
    for i, m, (oka, wa), (okr, wr) in zip(ids, ms, before, after):
        k = ("ADMIT->OUT" if oka and not okr else "OUT->ADMIT" if okr and not oka else
             "ADMIT changed" if oka and wa != wr else None)
        if k is None:
            same += 1
        else:
            moves[k].append({"id": i, "mention": m["name"], "audit": wa, "ruling": wr})
    return moves, same


def lean(c):
    return {"n": c["n"], "hits": c["hits"], "rows_est": c["rows_est"]}


def ruling_fns(A, B):
    fams = R6.fplx_member_sets(R6.entities()[1])
    c4 = make_c4(A.GENO_FILLER | B.LOF_FILLER)
    return {("blocked-1", "COMPLEX_FORM"): make_c2(A, fams), ("blocked-1", PLACE): make_c1(A),
            ("blocked-1", "REGISTERED_CLASS:MIXTURE"): make_c6(A), ("blocked-1", "REGISTERED_CLASS:GENOTYPE_OR_STRAIN"): c4,
            ("blocked-2", "REGISTERED_CLASS:LOSS_OF_FUNCTION"): c4,
            ("blocked-2", "AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER"): make_c7(B), ("blocked-2", PLACE): make_c1(B.A1)}, fams


def measure(loaded):
    A, aj1, f1 = loaded["blocked-1"]
    B, aj2, f2 = loaded["blocked-2"]
    fns, fams = ruling_fns(A, B)
    out, bad = {}, []
    for b, names in TARGETS.items():
        mod, aj, fr = loaded[b]
        out[b] = {}
        for name in names:
            ru = RULING[name]
            fn = fns[(b, name)]
            if b == "blocked-1":
                ms = fr["cls"][name]
                before = [mod.RULES[name][0](m, fr["store"]) for m in ms]
                after = [fn(m, fr["store"]) for m in ms]
            else:
                ms = [m for _, m, _ in mod.members(fr["inp"], name)]
                before = [(x["hit"], x["why"]) for x in rows_b2(mod, fr, name)]
            with ruled(b, mod, name, fn, RULE_TEXT[ru]):
                if b == "blocked-2":
                    after = [(x["hit"], x["why"]) for x in rows_b2(mod, fr, name)]
                sec = section(b, mod, fr, aj, name)
            ids, unique = row_ids(ms)
            if not unique:
                bad.append(f"{b} {name}: row ids repeat")
            moves, same = diff(ids, ms, before, after)
            rec = {"ruling": ru, "rule": RULE_TEXT[ru], "counts_audit": lean(counts(aj["targets"][name])),
                   "counts_ruling": lean(counts(sec)), "rows": len(ms), "same": same,
                   "moved": {k: len(v) for k, v in moves.items()}}
            if ru == "C1":
                if moves["ADMIT->OUT"] or moves["OUT->ADMIT"]:
                    bad.append(f"{b} {name}: C1 moved a row in or out")
                fm = {}
                for m in ms:
                    cls, f = c1_fields(A, m["name"])
                    fm.setdefault(m["name"], {"class": cls, "fields": f, "rows": 0})["rows"] += 1
                rec["fields_by_mention"] = dict(sorted(fm.items()))
                moves = {k: v for k, v in moves.items() if k != "ADMIT changed"}
            rec["moves"] = moves
            if ru == "C2":
                rep = [c2_audit(A, m, fr["store"])[:2] for m in ms]
                if rep != before:
                    bad.append(f"{b} {name}: the replicated complex rule differs from the audit's")
                rec["replica_equal_audit"] = rep == before
                cx = [i for i, m, (ok, w) in zip(ids, ms, before) if ok and w.startswith("ADMIT COMPLEX")
                      and R6.family_for({R6.acc(x) for x in c2_audit(A, m, fr["store"])[2]}, fams)]
                rec["complex_rows_whose_members_equal_one_family"] = cx
            if ru == "C6":
                rac = {}
                for i, m, (ok, w) in zip(ids, ms, after):
                    rc = c6_racemate(A, m, fr["store"])
                    if rc and ok:
                        e = rac.setdefault(rc[0], {"label": A.short(fr["store"], rc[0]), "field": rc[1], "rows": []})
                        e["rows"].append(i)
                rec["racemate_ids"] = rac
                no_comb = re.compile(A.MIX_OUT_RX.pattern.replace("|combination", ""), re.I)
                assert no_comb.pattern != A.MIX_OUT_RX.pattern
                held = []
                for i, m, (ok, w) in zip(ids, ms, after):
                    if re.search(r"\bcombination\b", m.get("expanded") or m["name"], re.I):
                        saved, A.MIX_OUT_RX = A.MIX_OUT_RX, no_comb
                        try:
                            ok2, w2 = fn(m, fr["store"])
                        finally:
                            A.MIX_OUT_RX = saved
                        held.append({"id": i, "mention": m["name"], "ruling": w, "word_ignored": w2})
                rec["held_by_the_word_combination"] = held
            if ru == "C7":
                alt = [c7_test(mod, m, fr["store"], need_recommended=False) for m in ms]
                adm = sorted(i for i, (ok, _) in zip(ids, alt) if ok)
                rec["if_the_primary_gene_name_alone_decided"] = {
                    "hits": len(adm), "same_ids_as_the_audit_admits": adm == sorted(i for i, (ok, _) in zip(ids, before) if ok),
                    "admitted_long_form_rows": sum(1 for m, (ok, _) in zip(ms, alt) if ok and LONG_ABBR.fullmatch(m["name"])),
                    "note": "the ruling since v1.2 (D-077, CHOICES[0]); kept as a cross-check against the audit's ids"}
            out[b][name] = rec
    ev = {"famplex_grounding_map": {"file": "work/cache/" + GROUNDING_MAP[0], "sha256": GROUNDING_MAP[1],
                                    "long_forms": {t: sorted(grounding(t)) for t in ("extracellular signal-regulated kinase",)}},
          "chembl": {i: {"file": "work/cache/" + f, "sha256": s} for i, (f, s) in CHEMBL_FILES.items()},
          "uniprot": {a: dict(uniprot_record(a) or {}, sha256=[s for _, s in fs]) for a, fs in UNIPROT_FILES.items()}}
    return {"evidence": ev, "choices": CHOICES, "targets": out}, bad


@R6.scoped
def build():
    loaded = {}
    for b, frame in (("blocked-1", frame_b1), ("blocked-2", frame_b2)):
        mod, aj = audit(b)
        loaded[b] = (mod, aj, frame(mod))
    rep, bad = reproduce(loaded)
    rul, bad2 = measure(loaded)
    doc = {"schema": "rsi10-t1a/v1", "version": VERSION, "command": COMMAND,
           "inputs_sha256": {f"{b}/{f}": v for b, fs in PINS.items() for f, v in fs.items()},
           "audit_commits": {b: loaded[b][0].SHA for b in PINS},
           "reproduction": rep, "rulings": rul}
    return doc, bad + bad2


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    doc, bad = build()
    for b, ts in doc["reproduction"].items():
        for name, r in ts.items():
            c = r["counts"]
            print(f"{b} {name} ({r['ruling']}): n {c['n']} hits {c['hits']} rows_est {json.dumps(c['rows_est'])} "
                  f"counts_equal {r['counts_equal']} section_equal {r['section_equal']}")
    for b, ts in doc["rulings"]["targets"].items():
        for name, r in ts.items():
            a, c = r["counts_audit"], r["counts_ruling"]
            print(f"ruling {r['ruling']} {b} {name}: hits {a['hits']} -> {c['hits']}, rows_est {json.dumps(a['rows_est'])} -> "
                  f"{json.dumps(c['rows_est'])}; rows {r['rows']}, same {r['same']}, moved {json.dumps(r['moved'])}")
    for x in bad:
        print("rsi10_rules: FAIL " + x)
    text = dump(doc)
    if "--check" in sys.argv[1:]:
        with open(OUT, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi10_rules --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok and not bad else 1)
    if bad:
        sys.exit("rsi10_rules: not reproduced or a self-check failed: " + "; ".join(bad))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi10_rules: wrote discovery/mechmap/runs/RSI-10/t1a.json")


if __name__ == "__main__":
    main()
