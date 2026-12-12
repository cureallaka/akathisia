"""RSI-7 rules (HANDOFF-2026-10-14b §6 P1, P5, P6; §7 T1): R-SUBTYPE-DROP-v2, the refined precision test, its validation
against the store-precision audit's per-case marks, and the T1 removal list. No model call; no network: importing
tools/rsi6_rules.py installs rsi4_guard with no URL, and every RSI-7 step runs inside rsi6_rules.rsi5_scope() (the
evaluation layer and the P4 files refused, §0 rules 7-8).

R-SUBTYPE-PAREN is rsi6_rules.subtype_paren, unchanged (SUBTYPE_PAREN_VERSION v1.2). R-SUBTYPE-DROP-v2 wraps
rsi6_rules.subtype_drops (v1.4, read-only): every mention RSI-6's token test refuses is re-judged with four foldings, and
a mention stays refused only while a content word survives them. Each folding only removes words, so v2 refuses a subset
of what RSI-6 refused. Each is a general rule; no subtype name and no word table is written here (the self-test greps).
 1. Abbreviation: a short form the mention itself defines, 'long form (SF)' or 'SF (long form)', where SF's letters
    match the long form in order and its first letter starts a word (Schwartz and Hearst 2003), is folded: its long form
    stands in the mention and is judged word by word. A registered name of the id counts, as in RSI-6.
 2. Morphology: two tokens share a stem when they share their first STEM_MIN letters or more and each leaves at most
    STEM_REST letters after the shared part ('striatal' ~ 'striatum', 'neurones' ~ 'neurons'). Letters only.
 3. Label source: an id missing from r3-slice-v1 takes its own label from store/rsi6/entities.jsonl.
 4. Region words never count (D-038): a token of any region name (r3-slice-v1 regions, label and registered names; the
    store's UBERON entity labels), or sharing a stem with one, is not a content word. A subregion-only loss is not flagged.
Cell names are never region words: a token of another cell population's name still counts.

Inputs: store/rsi6/statements-b.jsonl and entities.jsonl; the end names as the store-precision audit joined them
(work/rsi4/build, then work/rsi1/build, mentions.jsonl; sha256 pinned as the audit's manifest records them);
registry/r3-slice-v1.json; the audit's audit.json (sha256 pinned, as tools/rsi7_yields.py pins it), read for its marks
only. Nothing is imported from outside the repo.

Usage: py -B tools/rsi7_rules.py [--check]. Writes runs/RSI-7/validation.json; writes runs/RSI-7/removals-t1.json only
when the P5 target is met (at most 10% false positives among the flagged statements, every named-class case caught).
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402  (installs rsi4_guard with no URL; rsi5_scope below)

VERSION = "rsi7-rules/v1.0"
MM = R6.MM
RUNS = os.path.join(MM, "runs", "RSI-7")
STORE = os.path.join(MM, "store", "rsi6")
VALIDATION = os.path.join(RUNS, "validation.json")
REMOVALS = os.path.join(RUNS, "removals-t1.json")
AUDIT = "<work>/audits/store-precision/audit.json"
AUDIT_SHA256 = "89846a8bc28ff93645e36f2862b4570db74cad93b211061bc7ede1ecb5a8c3ca"
MENTIONS = {  # the audit's manifest.json: the untracked end-name inputs, sha256 taken before any read
    "work/rsi4/build/r3e/work/mentions.jsonl": "9fc41c2e4887d692c920ca9cb7d610e9ec871158fe822c6737c01898ad2fbf86",
    "work/rsi4/build/r3f/work/mentions.jsonl": "14f4c3cb6f72419f767d3687d9d8c1571c04405cf833e53b4c9b5f56b913e6a4",
    "work/rsi1/build/r3e/work/mentions.jsonl": "3435654297f779640b2c0f46153101178454fd94aba13f9533f734719c3af079",
    "work/rsi1/build/r3f/work/mentions.jsonl": "e06430c5cc5ef6a1a73efc16b0157e259aa849265c8a8fc6d602ed2dcc97e08a"}
STEM_MIN, STEM_REST = 4, 4
FP_MAX = 0.10
ROLES = R6.ROLES
ORIGINS = ("BASE", "RSI1_CANDIDATE", "RSI3_CANDIDATE", "RSI4_CANDIDATE")
REAL, OTHER, FP = "REAL_SUBTYPE_LOST", "OTHER_RESOLUTION_ERROR", "FALSE_POSITIVE"
RANK = {REAL: 0, OTHER: 1, FP: 2}
NAMED, SUBSET, SUBREGION = "NAMED_CLASS", "SUBSET_ONLY", "SUBREGION_ONLY"  # the audit's labels: validation.json class_labels
FLAG_CLASSES = (NAMED, SUBSET, OTHER)       # a lost cell subtype, a lost subset, another rightly refused case (§5)
KEEP_CLASSES = (SUBREGION, FP)               # D-038: subregion-only is not flagged; the audit's false positives
_LETTERS = re.compile(r"^[a-z]+$")
_DEF = re.compile(r"([^()]*?)\s*\(([^()]*)\)")


# ---------------------------------------------------------------- the four foldings
def share_stem(a, b):
    """True when two letter-only tokens share their first STEM_MIN or more letters and each leaves at most STEM_REST."""
    if a == b:
        return True
    if not (_LETTERS.match(a) and _LETTERS.match(b)):
        return False
    n = len(os.path.commonprefix((a, b)))
    return n >= STEM_MIN and len(a) - n <= STEM_REST and len(b) - n <= STEM_REST


def covered(t, words):
    """t is no content word: in words, a single plural 's' folded (RSI-6), or sharing a stem with one of them."""
    return t in words or (t.endswith("s") and t[:-1] in words) or any(share_stem(t, w) for w in words)


def _sh(short, long_form):
    """Schwartz and Hearst (2003): short's letters and digits occur in long_form in order, right to left; the first
    one starts a word of long_form."""
    s, lf = short.lower(), long_form.lower()
    si, li = len(s) - 1, len(lf) - 1
    while si >= 0:
        c = s[si]
        if not c.isalnum():
            si -= 1
            continue
        while li >= 0 and (lf[li] != c or (si == 0 and li > 0 and lf[li - 1].isalnum())):
            li -= 1
        if li < 0:
            return False
        si, li = si - 1, li - 1
    return True


def _short_form(x):
    x = x.strip()
    return x if 2 <= len(x) <= 10 and " " not in x and any(c.isalpha() for c in x) else None


def defined_abbrevs(mention):
    """The tokens of every short form the mention itself defines: 'dorsomedial striatum (DMS)' or 'DMS (dorsomedial
    striatum)'. The long form is the last words before the bracket (at most min(|SF| + 5, 2|SF|), as Schwartz and
    Hearst bound it), or the bracket's whole content."""
    out = set()
    for pre, inner in _DEF.findall(str(mention or "")):
        words = pre.split()
        sf = _short_form(inner)
        if sf and words:
            k = min(len(sf) + 5, 2 * len(sf))
            if _sh(sf, " ".join(words[-k:])) and len(" ".join(words[-k:])) > len(sf):
                out.update(R6.tokens(sf))
                continue
        sf = _short_form(words[-1]) if words else None
        if sf and _sh(sf, inner) and len(inner.strip()) > len(sf):
            out.update(R6.tokens(sf))
    return out


_LABELS, _REGION_WORDS = {}, set()


def labels():
    """{id: its names}: r3-slice-v1's label and registered names (rsi6_rules.slice_names), else its own label in
    store/rsi6/entities.jsonl (folding 3)."""
    if not _LABELS:
        with open(os.path.join(STORE, "entities.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    if e.get("label"):
                        _LABELS[e["id"]] = [e["label"]]
        _LABELS.update(R6.slice_names())
    return _LABELS


def names_of(i):
    lab = labels()
    return lab.get(i) or lab.get(str(i).split("@")[0]) or []


def region_words():
    """Every token of a region name: r3-slice-v1's regions (label and registered names) and the store's UBERON entity
    labels (folding 4). Cell population names are not region names."""
    if not _REGION_WORDS:
        with open(R6.SLICE, encoding="utf-8") as f:
            res = json.load(f)["resolution"]
        for r in res["regions"]:
            for n in [r["label"]] + list(r.get("names") or []):
                _REGION_WORDS.update(R6.tokens(n))
        for i, ns in labels().items():
            if i.startswith("UBERON:"):
                for n in ns:
                    _REGION_WORDS.update(R6.tokens(n))
    return _REGION_WORDS


def content_words_v2(mention, ids, region=None, qualifier=None):
    """The mention's content words under v2: RSI-6's token test with the four foldings."""
    words = set(R6.NON_CONTENT) | set(R6.tokens(qualifier))
    for i in [x for x in list(ids) + [region] if x]:
        for n in names_of(i):
            words.update(R6.tokens(n))
    abbr, reg = defined_abbrevs(mention), region_words()
    return [t for t in R6.tokens(mention) if t not in abbr and not covered(t, words) and not covered(t, reg)]


def subtype_drops_v2(s, r, fixes=()):
    """R-SUBTYPE-DROP-v2 over one row: RSI-6's refused mentions (rsi6_rules.subtype_drops, unchanged) whose content words
    survive the four foldings. RSI-6's words are kept beside v2's."""
    out = []
    for d in R6.subtype_drops(s, r, list(fixes)):
        w = content_words_v2(d["as_written"], d["ids"], d["region"],
                             " ".join(f.get("qualifier_dropped") or "" for f in fixes))
        if w:
            out.append(dict(d, content_words_v1=d["content_words"], content_words=w))
    return out


# ---------------------------------------------------------------- inputs
def sha_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def end_names():
    """{stmt_id: names}, joined as the audit joined them: the rsi4 build's mentions, then the rsi1 build's."""
    out = {}
    for rel, pin in MENTIONS.items():
        p = os.path.join(MM, *rel.split("/"))
        if sha_file(p) != pin:
            sys.exit(f"rsi7_rules: {rel} sha256 is not the audit's pinned {pin}")
    for b in ("rsi4", "rsi1"):
        got = {}
        for part in ("r3e", "r3f"):
            for m in read_jsonl(os.path.join(MM, "work", b, "build", part, "work", "mentions.jsonl")):
                got.setdefault(m["stmt_id"], m.get("names") or {})
        for k, v in got.items():
            out.setdefault(k, v)
    return out


def origin(r):
    for k, lab in (("rsi1", "RSI1_CANDIDATE"), ("rsi3", "RSI3_CANDIDATE"), ("rsi4", "RSI4_CANDIDATE")):
        if isinstance(r.get(k), dict) and r[k].get("label") == lab:
            return lab
    return "RSI6_ADMISSION" if isinstance(r.get("rsi6"), dict) else "BASE"


def audit_marks():
    """stmt_id -> (verdict, class), recounted from the audit's per-mention cases (the count tools/rsi7_yields.py makes);
    exits when the recount differs from the audit's totals."""
    if sha_file(AUDIT) != AUDIT_SHA256:
        sys.exit("rsi7_rules: the audit's sha256 is not the pinned " + AUDIT_SHA256)
    with open(AUDIT, encoding="utf-8") as f:
        a = json.load(f)
    d = a["R-SUBTYPE-DROP"]
    worst, reasons, cases = {}, collections.defaultdict(set), collections.defaultdict(list)
    for x in d["cases"]:
        s = x["stmt_id"]
        if s not in worst or RANK[x["verdict"]] < RANK[worst[s]]:
            worst[s] = x["verdict"]
        if x["verdict"] == REAL:
            reasons[s].update(x["reasons"])
        cases[s].append(x)
    out = {}
    for s, v in worst.items():
        cls = v
        if v == REAL:
            r = reasons[s]
            cls = NAMED if r - {"subregion", "activity- or function-defined subset"} else \
                SUBSET if "activity- or function-defined subset" in r else SUBREGION
        out[s] = cls
    n = collections.Counter(out.values())
    if n[NAMED] != 91 or n[SUBREGION] != 56 or n[SUBSET] != 11 or n[OTHER] != 17 or n[FP] != 482:
        sys.exit(f"rsi7_rules: audit recount {dict(n)} is not T0's 91/56/11, 17, 482")
    paren = sorted({x["stmt_id"] for x in a["R-SUBTYPE-PAREN"]["cases"]})
    keys = {v: k for k, v in d["real_statements_by_class"].items()}  # 91, 56 and 11 are distinct
    labels_ = {NAMED: keys[91], SUBREGION: keys[56], SUBSET: keys[11], OTHER: OTHER, FP: FP}
    return out, cases, paren, labels_


# ---------------------------------------------------------------- the run
def run():
    rows = read_jsonl(os.path.join(STORE, "statements-b.jsonl"))
    names = end_names()
    paren, drop, unjoined = [], [], collections.Counter()
    for r in rows:
        n = names.get(r["stmt_id"])
        if n is None:
            unjoined[origin(r)] += 1
            continue
        for role in ROLES:
            eid = (r.get(role.lower()) or {}).get("id")
            if R6.subtype_paren(n.get(role), eid):
                ent = R6.end_entity(eid)
                paren.append({"stmt_id": r["stmt_id"], "rule": "R-SUBTYPE-PAREN", "origin": origin(r), "role": role,
                              "mention_kind": "end", "mention": n[role], "id": eid,
                              "label": (names_of(ent) or [""])[0], "content_words": [], "pmid": r["evidence"]["pmid"]})
        s = {"subject": {"name": n.get("SUBJECT"), "place": n.get("SUBJECT_PLACE")},
             "object": {"name": n.get("OBJECT"), "place": n.get("OBJECT_PLACE")}}
        for d in subtype_drops_v2(s, r):
            drop.append({"stmt_id": r["stmt_id"], "rule": "R-SUBTYPE-DROP-v2", "origin": origin(r), "role": d["role"],
                         "mention_kind": d["mention"], "mention": d["as_written"],
                         "resolved": [{"id": i, "label": (names_of(i) or [""])[0]} for i in d["ids"]],
                         "region": d["region"], "content_words": d["content_words"],
                         "content_words_v1": d["content_words_v1"], "pmid": r["evidence"]["pmid"]})
    return rows, paren, drop, unjoined


def validate(rows, paren, drop, unjoined):
    marks, cases, audit_paren, class_labels = audit_marks()
    flagged = {x["stmt_id"] for x in drop}
    stray = sorted(flagged - set(marks))  # v2 refuses a subset of RSI-6's refusals; anything else is a defect
    per = {}
    for c in FLAG_CLASSES + KEEP_CLASSES:
        ids = [s for s, k in marks.items() if k == c]
        hit = sum(1 for s in ids if s in flagged)
        per[c] = ({"n": len(ids), "true_positives": hit, "false_negatives": len(ids) - hit} if c in FLAG_CLASSES else
                  {"n": len(ids), "false_positives": hit, "true_negatives": len(ids) - hit})
    tp = sum(per[c]["true_positives"] for c in FLAG_CLASSES)
    fp_audit, fp_sub = per[FP]["false_positives"], per[SUBREGION]["false_positives"]
    fp = fp_audit + fp_sub
    share = round(fp / (tp + fp), 4) if tp + fp else 0.0
    # the false-positive classes that remain: the audit's reasons on each still-flagged mention of a kept statement
    by_case = {(x["stmt_id"], x["role"], x["mention_kind"], x["mention"]): x for s in cases for x in cases[s]}
    left, left_words, left_st = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    for x in drop:
        if marks.get(x["stmt_id"]) in KEEP_CLASSES:
            a = by_case.get((x["stmt_id"], x["role"], x["mention_kind"], x["mention"])) or {}
            left[" + ".join(a.get("reasons") or ["?"])] += 1
            left_words.update(x["content_words"])
            left_st[x["stmt_id"]].update(r for y in (a.get("reasons") or ["?"]) for r in y.split(" + "))
    left_by_reason = collections.Counter(r for rs in left_st.values() for r in rs)
    named_missed = sorted(s for s, k in marks.items() if k == NAMED and s not in flagged)
    missed_detail = [{"stmt_id": x["stmt_id"], "role": x["role"], "mention_kind": x["mention_kind"],
                      "mention_name": x["mention"], "resolved": [y["id"] for y in x["resolved"]],
                      "content_words_v1": x["content_words"], "audit_reasons": x["reasons"],
                      "content_words_v2": content_words_v2(x["mention"], [y["id"] for y in x["resolved"]], x["region"])}
                     for s in named_missed for x in cases[s] if x["verdict"] == REAL]
    met = per[NAMED]["false_negatives"] == 0 and share <= FP_MAX and not stray
    return {
        "schema": "mechmap/rsi7-validation/v1", "rules_version": VERSION, "rsi6_rules_version": R6.VERSION,
        "subtype_paren_version": R6.SUBTYPE_PAREN_VERSION, "audit": AUDIT, "audit_sha256": AUDIT_SHA256,
        "command": "py -B tools/rsi7_rules.py", "store": "store/rsi6/statements-b.jsonl", "store_rows": len(rows),
        "rows_without_end_names": dict(unjoined),
        "foldings": {"stem_min": STEM_MIN, "stem_rest": STEM_REST, "region_words": len(region_words()),
                     "ids_with_a_label": len(labels())},
        "target": {"rule": "P5: false positives / flagged <= 0.10 (false positives = audit FALSE_POSITIVE plus "
                           "subregion-only statements flagged, D-038) and every named-class case caught",
                   "flagged_statements": len(flagged), "true_positives": tp, "false_positives": fp,
                   "false_positives_audit": fp_audit, "false_positives_subregion_only": fp_sub,
                   "false_positive_share": share, "named_caught": per[NAMED]["true_positives"],
                   "named_missed": named_missed, "flagged_outside_rsi6_refusals": stray, "met": met},
        "confusion": {"true_positives": tp, "false_positives": fp,
                      "false_negatives": sum(per[c]["false_negatives"] for c in FLAG_CLASSES),
                      "true_negatives": sum(per[c]["true_negatives"] for c in KEEP_CLASSES)},
        "statements_by_class": per,
        "class_labels": class_labels,
        "named_missed_detail": missed_detail,
        "remaining_false_positive_statements_by_audit_reason": {
            "note": "kept-class statements (audit FALSE_POSITIVE or subregion only) v2 still flags, counted once under "
                    "each audit reason any of their still-flagged mentions carries; a statement can count under several",
            "statements": len(left_st), "by_reason": dict(sorted(left_by_reason.items(), key=lambda kv: (-kv[1], kv[0])))},
        "remaining_false_positive_mentions_by_audit_reason": dict(left.most_common()),
        "remaining_false_positive_words": dict(left_words.most_common(40)),
        "R-SUBTYPE-PAREN": {"statements": sorted({x["stmt_id"] for x in paren}), "audit": audit_paren,
                            "same": sorted({x["stmt_id"] for x in paren}) == audit_paren},
    }, met


def removals(paren, drop):
    """P6: one entry per statement to remove; its ends, names and lost words. No sentence text, no verdict."""
    by = collections.OrderedDict()
    for x in sorted(paren + drop, key=lambda x: (x["stmt_id"], x["rule"], x["role"], x["mention_kind"])):
        e = by.setdefault(x["stmt_id"], {"stmt_id": x["stmt_id"], "origin": x["origin"], "pmid": x["pmid"],
                                         "rules": [], "ends": []})
        if x["rule"] not in e["rules"]:
            e["rules"].append(x["rule"])
        end = {"rule": x["rule"], "role": x["role"], "mention_kind": x["mention_kind"], "mention_name": x["mention"],
               "content_words_lost": x["content_words"]}
        if x["rule"] == "R-SUBTYPE-PAREN":
            end["resolved"] = [{"id": x["id"], "label": x["label"]}]
        else:
            end["resolved"], end["region"] = x["resolved"], x["region"]
        e["ends"].append(end)
    out = list(by.values())
    return {"schema": "mechmap/rsi7-removals/v1", "rules_version": VERSION, "store": "store/rsi6/statements-b.jsonl",
            "note": "names only, never sentence text; no verdict. The orchestrator checks this list blind before T2.",
            "statements": len(out), "by_rule": dict(collections.Counter(r for e in out for r in e["rules"])),
            "by_origin": dict(collections.Counter(e["origin"] for e in out)), "removals": out}


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        rows, paren, drop, unjoined = run()
        val, met = validate(rows, paren, drop, unjoined)
        outs = {VALIDATION: dump(val)}
        if met:
            outs[REMOVALS] = dump(removals(paren, drop))
        if check:
            bad = [p for p, t in outs.items() if not os.path.exists(p) or open(p, encoding="utf-8").read() != t]
            print("rsi7_rules --check:", "DIFFERENT " + str([os.path.relpath(p, MM) for p in bad]) if bad else "identical")
            return 1 if bad else 0
        os.makedirs(RUNS, exist_ok=True)
        for p, t in outs.items():
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        print(json.dumps(val["target"], indent=1))
        print(json.dumps(val["statements_by_class"]))
        return 0 if met else 2


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
