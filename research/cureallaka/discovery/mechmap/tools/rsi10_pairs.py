"""RSI-10 T1b-2: the precision pair list (HANDOFF-2026-10-19d §6 P7, §7 T1b; T1b split by D-075). No model call; no
network: importing tools/rsi10_rules.py imports tools/rsi6_rules.py, which installs tools/rsi4_guard.py with no URL, and
the build runs inside rsi6_rules.scoped, as rsi10_rules does.

    py -B discovery/mechmap/tools/rsi10_pairs.py            # write runs/RSI-10/pairs-t1.json
    py -B discovery/mechmap/tools/rsi10_pairs.py --check    # recompute and compare with the file byte for byte

Every distinct new mention -> id pair this cycle admits (rsi10_rules' C1, C2, C4, C6 and C7 over the seven targets),
one pair per (ruling, mention as written, entity signature). A GROUP, COMPLEX, FAMILY, COMBINATION or GENOTYPE entity
is one pair whose hops list every member (D-075). Hops: the mention, the ruling, the entity shape (no entity id: P2's
id grammar is T2's), one hop per member / id / mode / context field (value, label, as_written, matched_by), and the
rows. Member ids are read by calling the ruling function again with a store proxy that records each lookup (Rec), and
every rebuilt label string is checked equal to the ruling's verdict text. Each row gives its statement, whether the
audit counts it as a new statement, and the other end's id and label from the audit's own store name map (blocked-2's
Store: squashed text, one id; a miss is listed with id null and why, never guessed: the RSI-6 precedent,
rsi6_rules.py:36-40). Flags F1, F2, F3 as P7 defines them (flags_rule in the file). No verdict field: T2 adds OK /
WRONG / UNSURE with a reason (P7).

Exit 2: a hop, a hop's id or a row's end has a value and an empty label. Exit 3: a per-target count differs from
t1a.json (rows listed vs counts_ruling hits; new-statement rows vs rows_est). Exit 4: a replica check failed or a JSON
key is a privacy-gate IDENTITY_KEY (§0 rule 10). Exit 1: --check found the file different.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import rsi10_rules as R  # noqa: E402  (imports rsi6_rules: rsi4_guard with no URL)

R6 = R.R6
VERSION = "rsi10-pairs/v1.0"  # v1.0 (S7, T1b-2): s6.md §2's design, S6's choices accepted by D-080
MM = R.MM
OUT = os.path.join(MM, "runs", "RSI-10", "pairs-t1.json")
RSI9 = os.path.join(MM, "store", "rsi9", "entities.jsonl")
COMMAND = "py -B discovery/mechmap/tools/rsi10_pairs.py"
BRIEF = "HANDOFF-2026-10-19d §6 P7, §7 T1b (D-075)"
IDENTITY_KEYS = {"author", "author_flair_text", "author_name", "authorname", "avatar", "display_name", "name",
                 "permalink", "profile", "user", "username"}  # HANDOFF §0 rule 10 (D-059)
F1_SHARE, F1_ROWS = 0.10, 5  # tools/rsi4_pairs.py:51
F2_MAX_LEN = 5  # tools/rsi4_pairs.py:52 (P7's F2 is the length and the non-primary field; no capital count)
ROLE_HEADS = {"agent", "agents", "agonist", "agonists", "antagonist", "antagonists", "inhibitor", "inhibitors", "drug",
              "drugs", "blocker", "blockers", "modulator", "modulators", "antipsychotic", "antipsychotics",
              "antidepressant", "antidepressants", "neuroleptic", "neuroleptics", "anaesthetic", "anesthetic",
              "neurotoxin", "toxin", "metabolite", "ligand", "ligands", "stimulant", "stimulants", "psychotropic"}
# ROLE_HEADS: tools/rsi4_pairs.py:53-56, verbatim
FLAGS_RULE = {
    "F1": f"one pair behind >= {F1_ROWS} rows counted as new statements, or >= {F1_SHARE} of the list's new-statement "
          "rows; computed on the low count and, for C1, again with the rows that count if their UNKNOWN other end "
          "resolves (set if either holds; both reported)",
    "F2": f"a member or id hop whose as_written text has <= {F2_MAX_LEN} characters and that matched through the "
          "synonym map (a non-primary field); a C7 family matched through its own id tail or store label is primary",
    "F3": "lexical proxy (ChEBI's ontology is not cached; tools/rsi4_pairs.py:15-17): on a chemical id only (C6 "
          "members and racemates), the last word of the as_written text or of the id's label is a ROLE_HEADS word "
          "(tools/rsi4_pairs.py:53-56), or the text matched only by dropping a plural s; unset with a reason otherwise"}
CHOICES = [
    "F1 is counted on rows the audit counts as new statements (the low count), with C1's UNKNOWN-other-end bound as a "
    "second test (S6, accepted by D-080).",
    "A fam:FPLX id with no store/rsi9 or audit-store entity is labelled by its FamPlex name (the id tail), marked "
    "label_from 'FamPlex id; T2 adds the entity line' (S6, accepted by D-080).",
    "Entity ids are T2's (P2's id grammar): a pair gives the entity's shape and its member ids only (S6, accepted by "
    "D-080).",
    "The other end's id: blocked-2's Store (store/rsi4 + SYN2, a superset of blocked-1's) by the end's statement kind "
    "(PROTEIN, PROTEIN_FAMILY_OR_COMPLEX -> PROT; SMALL_MOLECULE, DRUG -> CHEM; CELL_POPULATION -> CELL, blocked-2 "
    "KIND_GROUP); any other kind, or a miss, is id null with why ('T2's build resolves it'), never guessed (RSI-6 "
    "precedent, rsi6_rules.py:36-40).",
    "Labels: store/rsi9/entities.jsonl first, then the audit store's label (store/rsi4); a C7 non-member's label is "
    "its cached UniProt primary gene name (the field the C7 test reads).",
    "C1 'X cells in <region>': the population through blocked-2's Store (CELL group); the region is the one UBERON "
    "entity of store/rsi9 whose label equals it (case-folded, single spaces), else id null.",
    "new_statement is the audit's own count of the row's target: blocked-1, the diagnosis gave the other end RESOLVED; "
    "blocked-2, est (other end resolved, places pass, quote not in store/rsi4). A C1 row is in both audits' PLACE "
    "targets (the same 83 rows): blocked-2's count decides, since blocked-1's rows_est is null (its validation failed).",
    "Blocked-1 rows are joined to their statement through blocked-2's diagnosis mentions on (orig_run or run, pmid, "
    "index, suffix, role, slot, mention), then blocked-2's quarantine index (B.rkey).",
]
CLASS_TEXT = {"CELL_LINE": "a cell line, transfected or tumour cell place", "CULTURE": "a culture",
              "COMPARTMENT": "a subcellular place", "CELL_IN_REGION": "'X cells in <region>'"}
SYSTEM_TEXT = {"IN_VITRO_CELL_LINE": "in-vitro cell line", "PRIMARY_CULTURE": "primary culture"}
FIELD_TEXT = {"preparation": "context.preparation: the preparation's normalised name",
              "compartment": "context.compartment: the subcellular compartment word(s), singular, joined ' + '",
              "cell_population": "context.cell_population: the cells named before ' in '",
              "region": "context.region: the region named after ' in '"}


def sha_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def rsi9():
    lab, region = {}, collections.defaultdict(list)
    with open(RSI9, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                e = json.loads(line)
                lab[e["id"]] = e.get("label") or ""
                if e["id"].startswith("UBERON:") and e.get("label"):
                    region[" ".join(e["label"].lower().split())].append(e["id"])
    return lab, region


class Rec:
    """A store proxy: find() delegates and records (group, text, id, matched_by); everything else delegates."""

    def __init__(self, store, syn, b1, squash):
        self._s, self._syn, self._b1, self._sq, self.log = store, syn, b1, squash, []

    def __getattr__(self, a):
        return getattr(self._s, a)

    def find(self, group, text):
        i, why = self._s.find(group, text)
        e = {"group": group, "text": text, "id": i, "why": why}
        if i:
            e["matched_by"] = self.via(group, text, i)
            if e["matched_by"] is None:
                raise AssertionError(f"Rec: no lookup path explains {group} '{text}' -> {i}")
        self.log.append(e)
        return i, why

    def via(self, group, text, i):
        """The field the find matched through, read in the find's own order (blocked-1 :115-129, blocked-2 :158-171)."""
        syn, idx, k = self._syn[group], self._s.idx[group], self._sq(text)
        if self._b1:
            via = "store label"
            if k in syn:
                via, k = f"synonym map '{k}' -> '{syn[k]}'", syn[k]
            if i in idx.get(k, ()):
                return via
            return via + " (plural s dropped)" if k.endswith("s") and i in idx.get(k[:-1], ()) else None
        for kk, drop in ([(k, ""), (k[:-1], " (plural s dropped)")] if k.endswith("s") and len(k) > 2 else [(k, "")]):
            via = "store label"
            if kk in syn:
                if syn[kk] is None:
                    return None
                via, kk = f"synonym map '{kk}' -> '{syn[kk]}'", syn[kk]
            if idx.get(kk):
                return via + drop if i in idx[kk] else None
        return None

    def hits(self, group):
        return [e for e in self.log if e["group"] == group and e["id"]]


class Build:
    def __init__(self):
        self.A, self.aj1 = R.audit("blocked-1")
        self.B, self.aj2 = R.audit("blocked-2")
        self.f1, self.f2 = R.frame_b1(self.A), R.frame_b2(self.B)
        self.fns, self.fams = R.ruling_fns(self.A, self.B)
        self.lab9, self.region = rsi9()
        self.bad = {"label": [], "replica": []}
        self.kinds = collections.Counter()
        self.join = collections.defaultdict(list)
        for b, m in self.f2["inp"]["mentions"]:
            self.join[self.jkey(m)].append(b)

    # ------------------------------------------------------------ helpers
    @staticmethod
    def jkey(m):
        return (m.get("orig_run") or m.get("run"), m.get("pmid"), m.get("index"), m.get("suffix"), m.get("role"),
                m.get("slot"), m.get("name"))

    def rec(self, b):
        if b == "blocked-1":
            return Rec(self.f1["store"], self.A.SYNONYMS, True, self.A.squash)
        st = self.f2["store"]
        return Rec(st, st.syn, False, self.A.squash)

    def store(self, b):
        return self.f1["store"] if b == "blocked-1" else self.f2["store"]

    def label(self, i, b="blocked-2"):
        if self.lab9.get(i):
            return self.lab9[i], "store/rsi9"
        if self.store(b).label.get(i):
            return self.store(b).label[i], "store/rsi4 (the audit's store)"
        if str(i).startswith("fam:FPLX:"):
            return i.split(":")[-1], "FamPlex id; T2 adds the entity line"
        return "", None

    def id_hop(self, name, i, b, e, **extra):
        lab, src = self.label(i, b)
        return R6.hop(name, i, lab, e["text"], matched_by=e["matched_by"], label_from=src, **extra)

    def replica(self, ok, want, got, what):
        if not ok or want != got:
            self.bad["replica"].append(f"{what}: verdict {want!r} != rebuilt {got!r}")

    # ------------------------------------------------------------ the entity hops of one admitted mention
    def entity(self, ru, b, m, fn, verdict):
        """(signature, entity hop, member hops) for one admitted mention; member ids from a recording re-call."""
        rec, A, B = self.rec(b), self.A, self.B
        st = self.store(b)
        if ru == "C1":
            cls, f = R.c1_fields(A, m["name"])
            got = f"ADMIT {cls} -> " + ", ".join(f"context.{k} {json.dumps(v, ensure_ascii=False)}" for k, v in f.items())
            self.replica(True, verdict, got, f"C1 {m['name']}")
            hops = []
            for k, v in f.items():
                if k == "system":
                    hops.append(R6.hop("context.system", v, "context.system: " + SYSTEM_TEXT[v], m["name"]))
                    continue
                if v is None:
                    hops.append(R6.hop("context." + k, None, f"context.{k}: null (C1 sets no {k} for {cls})"))
                    continue
                extra = {}
                if k == "cell_population":
                    r2 = self.rec("blocked-2")
                    i, why = r2.find("CELL", v)
                    extra = ({"id": i, "id_label": self.label(i)[0], "id_matched_by": r2.log[-1]["matched_by"]} if i
                             else {"id": None, "why_no_id": f"{why} (blocked-2's Store, CELL group; T2's build resolves it)"})
                elif k == "region":
                    ids = self.region.get(" ".join(v.lower().split()), [])
                    extra = ({"id": ids[0], "id_label": self.label(ids[0])[0],
                              "id_matched_by": "the store/rsi9 label of one UBERON entity"} if len(ids) == 1
                             else {"id": None, "why_no_id": f"{len(ids)} store/rsi9 UBERON labels equal it "
                                                            "(T2's build resolves it)"})
                hops.append(R6.hop("context." + k, v, FIELD_TEXT[k], m["name"], **extra))
            ent = R6.hop("context", cls, f"{cls}{{" + ", ".join(f"context.{k} {v}" for k, v in f.items()) + "}",
                         matched_by=f"the audit's place class {cls} ({CLASS_TEXT[cls]}; blocked-1 PLACE_CLASSES, "
                                    "first match)")
            return ["CONTEXT", f], ent, hops
        if ru == "C2":
            ok, why, mem = R.c2_audit(A, m, rec)
            fam = verdict.split()[2] if verdict.startswith("ADMIT FAMILY ") else None
            shape = "FAMILY" if fam else why[len("ADMIT "):].split("{")[0]
            inner = ",".join(A.short(st, i) for i in mem)
            self.replica(ok, verdict, f"ADMIT FAMILY {fam} {{{inner}}}" if fam else f"ADMIT {shape}{{{inner}}}",
                         f"C2 {m['name']}")
            first = {}
            for e in rec.hits("PROT"):
                first.setdefault(e["id"], e)
            hops = [self.id_hop("member", i, b, first[i]) for i in mem]
            labs = ", ".join(self.label(i, b)[0] for i in mem)
            if fam:
                fl, fsrc = self.label(fam, b)
                hops.append(R6.hop("family", fam, fl, label_from=fsrc,
                                   matched_by="the member set equals exactly this FamPlex family's member set "
                                              "(rsi6_rules.family_for, RSI-6 fix e)"))
                ent = R6.hop("entity", "FAMILY", f"FAMILY {fl} {{{labs}}}")
            else:
                ent = R6.hop("entity", shape, f"{shape}{{{labs}}}")
            return [shape, mem, fam], ent, hops
        if ru == "C4":
            ok, why = fn(m, rec)
            gene = rec.hits("PROT")[-1]
            note = re.search(r" \(cell-type note: (.*)\)$", why)
            note = note.group(1) if note else None
            i = gene["id"]
            self.replica(ok and (ok, why) == (True, verdict), verdict,
                         f"ADMIT GENOTYPE{{{st.label.get(i) or i} loss of function}}"
                         + (f" (cell-type note: {note})" if note else ""), f"C4 {m['name']}")
            texts = [t for t in (m["name"], m.get("expanded")) if t]
            word = next((h.group(0) for t in texts for h in [R.C4_LOSS.search(t) or
                                                             (R.C4_GENETIC.search(t) and R.C4_INACT.search(t))] if h),
                        None)
            hops = [self.id_hop("gene", i, b, gene),
                    R6.hop("mode", "LOSS_OF_FUNCTION", "mode: loss of function (the genetic-loss word as written)",
                           word)]
            if note:
                hops.append(R6.hop("note", note, "cell-type note on the entity line (not an id)", note))
            ent = R6.hop("entity", "GENOTYPE", f"GENOTYPE{{{self.label(i, b)[0]} loss of function}}")
            return ["GENOTYPE", i, note], ent, hops
        if ru == "C6":
            ok, why = fn(m, rec)
            self.replica(ok and why == verdict, verdict, why, f"C6 {m['name']}")
            if verdict.startswith("ADMIT RACEMATE -> "):
                i, field, no = R.c6_racemate(A, m, st)
                e = next(e for e in rec.hits("CHEM") if e["id"] == i)
                self.replica(no is None, verdict, "ADMIT RACEMATE -> " + A.short(st, i), f"C6 racemate {m['name']}")
                hops = [self.id_hop("racemate", i, b, e, racemate_field=field)]
                return ["RACEMATE", i], R6.hop("entity", "RACEMATE", f"RACEMATE -> {self.label(i, b)[0]}"), hops
            inner = verdict[len("ADMIT COMBINATION{"):-1]
            first = {}
            for e in rec.hits("CHEM"):
                if A.short(st, e["id"]) in inner:
                    first.setdefault(e["id"], e)
            mem = sorted(first)
            self.replica(True, verdict, "ADMIT COMBINATION{" + ",".join(A.short(st, i) for i in mem) + "}",
                         f"C6 combination {m['name']}")
            hops = [self.id_hop("member", i, b, first[i]) for i in mem]
            ent = R6.hop("entity", "COMBINATION", "COMBINATION{" + ", ".join(self.label(i, b)[0] for i in mem) + "}")
            return ["COMBINATION", mem], ent, hops
        if ru == "C7":
            cands = m.get("cands") or []
            fam = [c for c in cands if c.startswith("fam:FPLX:")][0]
            others = [c for c in cands if not c.startswith("fam:FPLX:")]
            self.replica(True, verdict, f"ADMIT FAMILY {fam} over {', '.join(others)}"
                         + ("" if fam in st.ids else " (family not yet in store/rsi4 entities)"), f"C7 {m['name']}")
            lf = R.LONG_ABBR.fullmatch(m["name"])
            test, long = (lf.group(2).strip(), lf.group(1)) if lf else (m["name"], None)
            tail = fam.split(":")[-1]
            via = (f"the family's own id tail '{tail}'" if R.squash_eq(B, test, tail)
                   else f"the family's store label '{st.label.get(fam)}'")
            fl, fsrc = self.label(fam)
            hops = [R6.hop("family", fam, fl, test, matched_by=via + " (primary)", label_from=fsrc)]
            for o in others:
                u = R.uniprot_record(R6.acc(o))
                hops.append(R6.hop("non_member", o, u["gene"], test,
                                   matched_by=f"alias only: its cached primary gene name {u['gene']} differs from "
                                              f"'{test}' (D-077)",
                                   label_from="cached UniProt primary gene name (" + ", ".join(u["files"]) + ")"))
            if long is not None:
                hops.append(R6.hop("long_form", long, f"grounds to {fam} in the cached FamPlex grounding map "
                                                      "(D-076)", long))
            return ["FAMILY", fam], R6.hop("entity", "FAMILY", f"FAMILY {fl}"), hops
        raise AssertionError(ru)

    # ------------------------------------------------------------ one row's statement and ends
    def end(self, e, role, state, **extra):
        kind = e.get("kind")
        self.kinds[str(kind)] += 1
        out = {"role": role, "as_written": e.get("name"), "kind": kind}
        g = self.B.KIND_GROUP.get(kind)
        if g is None:
            out.update(id=None, label=None, why_no_id=f"kind {kind}: no store group (T2's build resolves it)")
        else:
            r2 = self.rec("blocked-2")
            i, why = r2.find(g, e.get("name") or "")
            if i:
                lab, src = self.label(i)
                out.update(id=i, label=lab, label_from=src, matched_by=f"{r2.log[-1]['matched_by']} ({g})")
            else:
                out.update(id=None, label=None,
                           why_no_id=f"{why} in blocked-2's Store ({g}; T2's build resolves it)")
        out["state"] = state
        out.update(extra)
        return out

    def statement(self, m):
        """blocked-2's quarantine row of a blocked-1 mention, joined through blocked-2's diagnosis mentions."""
        bs = self.join.get(self.jkey(m)) or []
        if len(bs) != 1:
            self.bad["replica"].append(f"join: {len(bs)} blocked-2 mentions match a blocked-1 row ({m['name']})")
            return None
        return self.f2["inp"]["qi"].get(self.B.rkey(bs[0], m))

    # ------------------------------------------------------------ the admitted rows of every target
    def rows(self):
        """[(ruling, target, row id, mention, verdict, x or None, fn, audit b, quarantine row)] per admitted row."""
        B = self.B
        out = []
        for b, names in R.TARGETS.items():
            for name in names:
                ru, fn = R.RULING[name], self.fns[(b, name)]
                if b == "blocked-1":
                    ms = self.f1["cls"][name]
                    vs = [fn(m, self.f1["store"]) for m in ms]
                    xs = [None] * len(ms)
                    qs = [None] * len(ms)
                else:
                    trip = B.members(self.f2["inp"], name)
                    ms, qs = [m for _, m, _ in trip], [q for _, _, q in trip]
                    with R.ruled(b, B, name, fn, R.RULE_TEXT[ru]):
                        xs = R.rows_b2(B, self.f2, name)
                    vs = [(x["hit"], x["why"]) for x in xs]
                ids, unique = R.row_ids(ms)
                if not unique:
                    self.bad["replica"].append(f"{b} {name}: row ids repeat")
                for rid, m, (ok, why), x, q in zip(ids, ms, vs, xs, qs):
                    if ok:
                        out.append((ru, f"{b} {name}", rid, m, why, x, fn, b,
                                    self.statement(m) if b == "blocked-1" else q))
        return out

    def build(self):
        t1a = json.load(open(R.OUT, encoding="utf-8"))
        aj = {"blocked-1": self.aj1, "blocked-2": self.aj2}
        pairs, rowmap = {}, {}
        for ru, tgt, rid, m, why, x, fn, b, q in self.rows():
            b_aud, name = tgt.split(" ", 1)
            # the audit's own count of this row for this target
            if b_aud == "blocked-1":
                est = (m.get("other_end") == "RESOLVED") if aj[b_aud]["validation"][name]["status"] == "OK" else None
                unk = False
            elif name == R.PLACE:
                est = bool(x["est"])
                unk = bool(x["hit"] and x.get("other_end") == "UNKNOWN" and x.get("place_ok") and not x.get("in_rsi4"))
            else:
                est, unk = bool(x["est"]), False
            key = (ru, rid)
            if key in rowmap:  # the same row in a second target (C1: blocked-1 and blocked-2 PLACE)
                r = rowmap[key]
                if r["_mention"] != m["name"] or r["_why"] != why:
                    self.bad["replica"].append(f"{rid}: two targets disagree on the mention or the verdict")
                if q is not None and r["_q"] is not None and q != r["_q"]:
                    self.bad["replica"].append(f"{rid}: the two audits join different quarantine rows")
                r["targets"].append(tgt)
                r["_est"][tgt], r["_unk"][tgt] = est, unk
                r["_q"] = r["_q"] or q
                if x is not None:
                    r["_x"] = x
                continue
            sig, ent, hops = self.entity(ru, b, m, fn, why)
            pk = (ru, m["name"], json.dumps(sig, ensure_ascii=False, sort_keys=True))
            p = pairs.setdefault(pk, {"ent": ent, "hops": hops, "forms": set(), "expanded": set(), "rows": [],
                                      "variants": []})
            if hops != p["hops"] and hops not in p["variants"]:
                p["variants"].append(hops)
            p["forms"].add(f"{m.get('role')} {m.get('slot')} {m.get('kind')}")
            if m.get("expanded") and m["expanded"] != m["name"]:
                p["expanded"].add(m["expanded"])
            r = {"row": rid, "targets": [tgt], "_mention": m["name"], "_why": why, "_m": m, "_q": q, "_x": x,
                 "_est": {tgt: est}, "_unk": {tgt: unk}}
            rowmap[key] = r
            p["rows"].append(r)
        return self.finish(pairs, t1a)

    def row_out(self, ru, r):
        m, q, x = r["_m"], r["_q"], r["_x"]
        ests = [v for v in r["_est"].values() if v is not None]
        new = ests[0] if ests else None
        if len(set(ests)) > 1:
            self.bad["replica"].append(f"{r['row']}: targets count the row differently")
        out = {"row": r["row"], "targets": sorted(r["targets"]), "role": m.get("role"), "slot": m.get("slot")}
        if q is None:
            self.bad["replica"].append(f"{r['row']}: no quarantine row joined")
            out.update(statement=None, new_statement=new)
            return out, new, False
        s = q["statement"]
        out["statement"] = R6.stmt_label(s)
        out["new_statement"] = new
        unk = any(r["_unk"].values())
        if ru == "C1":
            out["new_statement_if_unknown_end_resolves"] = bool(new) or unk
            placed = "object" if q["reason"] in self.B.OBJ_PL else "subject"
            if placed.upper() != m.get("role"):
                self.bad["replica"].append(f"{r['row']}: the placed end is not the mention's role")
            other = "subject" if placed == "object" else "object"
            out["placed_end"] = self.end(s[placed], placed.upper(), f"RESOLVED (quarantine reason {q['reason']}: its "
                                                                    "entity passed, its place is this mention)")
            out["other_end"] = self.end(s[other], other.upper(), x.get("other_end"), state_source=x.get("oe_source"))
            out.update(place_ok=x.get("place_ok"), place_why=x.get("place_why"), quote_in_rsi4=x.get("in_rsi4"))
        else:
            other = "object" if m.get("role") == "SUBJECT" else "subject"
            state = m.get("other_end") if x is None else x.get("other_end")
            out["other_end"] = self.end(s[other], other.upper(), state)
            if x is not None:
                out.update(place_ok=x.get("place_ok"), place_why=x.get("place_why"), quote_in_rsi4=x.get("in_rsi4"))
        return out, new, unk and not new

    def finish(self, pairs, t1a):
        by_ru = collections.defaultdict(list)
        for pk in sorted(pairs, key=lambda k: (k[0], k[1].casefold(), k[1], k[2])):
            by_ru[pk[0]].append(pk)
        built, per_tgt = [], collections.defaultdict(lambda: {"rows": 0, "new": 0, "unk": 0})
        tot_low = tot_unk = 0
        staged = []
        for ru in sorted(by_ru):
            for n, pk in enumerate(by_ru[ru], 1):
                p = pairs[pk]
                rows, k_new, k_unk = [], 0, 0
                for r in sorted(p["rows"], key=lambda r: r["row"]):
                    o, new, unk = self.row_out(ru, r)
                    rows.append(o)
                    k_new += bool(new)
                    k_unk += bool(unk)
                    for t in r["targets"]:
                        c = per_tgt[t]
                        c["rows"] += 1
                        if r["_est"][t] is None:
                            c["new"] = None
                        elif c["new"] is not None:
                            c["new"] += bool(r["_est"][t])
                        c["unk"] += bool(r["_unk"][t] and not r["_est"][t])
                tot_low += k_new
                tot_unk += k_unk
                staged.append((ru, n, pk, p, rows, k_new, k_unk))
        for ru, n, pk, p, rows, k_new, k_unk in staged:
            mention = pk[1]
            rows_label = f"{len(rows)} rows, {k_new} counted as new statements" + (
                f", {k_unk} more if their UNKNOWN other end resolves" if ru == "C1" else "")
            hops = ([R6.hop("mention", mention, "; ".join(sorted(p["forms"])), mention,
                            expanded_forms=sorted(p["expanded"])),
                     R6.hop("ruling", ru, R.RULE_TEXT[ru]), p["ent"]] + p["hops"]
                    + [R6.hop("rows", len(rows), rows_label)])
            built.append({"pair": f"{ru}-{n:03d}", "ruling": ru, "mention": mention, "hops": hops,
                          **({"hop_variants": p["variants"]} if p["variants"] else {}),
                          "rows": rows, "flags": self.flags(ru, p["hops"], k_new, k_unk, tot_low, tot_unk)})
        counts = self.counts(built, per_tgt, t1a, tot_low, tot_unk)
        return built, counts

    # ------------------------------------------------------------ flags and counts
    @staticmethod
    def flags(ru, hops, k_new, k_unk, tot_low, tot_unk):
        low = k_new >= F1_ROWS or (tot_low > 0 and k_new / tot_low >= F1_SHARE)
        f1 = {"set": low, "rows_new": k_new, "share": round(k_new / tot_low, 4) if tot_low else None}
        if ru == "C1":
            hi_n, hi_tot = k_new + k_unk, tot_low + tot_unk
            high = hi_n >= F1_ROWS or (hi_tot > 0 and hi_n / hi_tot >= F1_SHARE)
            f1.update(set=low or high, set_on_low=low, set_with_unknown_bound=high, rows_new_high=hi_n,
                      share_high=round(hi_n / hi_tot, 4) if hi_tot else None)
        idh = [h for h in hops if "matched_by" in h and h.get("as_written") is not None and h["hop"] != "non_member"]
        f2h = [{"value": h["value"], "as_written": h["as_written"], "matched_by": h["matched_by"]} for h in idh
               if len(h["as_written"]) <= F2_MAX_LEN and h["matched_by"].startswith("synonym map")]
        f2 = {"set": bool(f2h), "hops": f2h} if f2h else {
            "set": False, "reason": ("the family matched through its own id tail or store label (primary)" if ru == "C7"
                                     else "no member or id hop of <= 5 characters matched through the synonym map"
                                     if idh else "no member or id hop matched by text")}
        chem = [h for h in hops if h["hop"] in ("member", "racemate") and ru == "C6"]
        if not chem:
            f3 = {"set": False, "reason": "no chemical id in the pair"}
        else:
            heads = sorted({w for h in chem for t in (h["as_written"], h["label"])
                            for w in [(re.findall(r"[A-Za-z]+", t or "") or [""])[-1].lower()] if w in ROLE_HEADS})
            plural = sorted(h["value"] for h in chem if "plural s dropped" in h["matched_by"])
            f3 = {"set": bool(heads or plural), "role_head_words": heads, "plural_only_ids": plural}
        return {"F1": f1, "F2": f2, "F3": f3}

    @staticmethod
    def counts(built, per_tgt, t1a, tot_low, tot_unk):
        by = {}
        for ru in sorted({p["ruling"] for p in built}):
            ps = [p for p in built if p["ruling"] == ru]
            rows = [r for p in ps for r in p["rows"]]
            low = sum(1 for r in rows if r["new_statement"])
            rec = {"pairs": len(ps), "rows": len(rows), "rows_new": low}
            if ru == "C1":
                rec["rows_new"] = {"low": low, "high": sum(1 for r in rows if r["new_statement_if_unknown_end_resolves"])}
            by[ru] = rec
        against, equal_all = [], True
        for b, ts in t1a["rulings"]["targets"].items():
            for name, t in ts.items():
                c = per_tgt[f"{b} {name}"]
                want = t["counts_ruling"]
                got_new = (None if c["new"] is None else
                           {"low": c["new"], "high": c["new"] + c["unk"]} if isinstance(want["rows_est"], dict)
                           else c["new"])
                eq = c["rows"] == want["hits"] and got_new == want["rows_est"]
                equal_all &= eq
                against.append({"target": f"{b} {name}", "ruling": t["ruling"], "t1a_hits": want["hits"],
                                "rows_listed": c["rows"], "t1a_rows_est": want["rows_est"], "rows_new_listed": got_new,
                                "equal": eq})
        stm = collections.Counter(tuple(r["row"].split("/")[:3]) for p in built for r in p["rows"] if r["new_statement"])
        return {"by_ruling": by, "pairs": len(built), "rows": sum(len(p["rows"]) for p in built),
                "rows_new": {"low": tot_low, "high": tot_low + tot_unk},
                "new_statements_with_two_listed_rows": sum(1 for v in stm.values() if v > 1),
                "flags_set": {f: sum(1 for p in built if p["flags"][f]["set"]) for f in ("F1", "F2", "F3")},
                "against_t1a": against, "against_t1a_equal": equal_all}


# ---------------------------------------------------------------- checks
def bad_keys(o, path="$"):
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if str(k).lower() in IDENTITY_KEYS:
                out.append(f"{path}.{k}")
            out += bad_keys(v, f"{path}.{k}")
    elif isinstance(o, list):
        for n, v in enumerate(o):
            out += bad_keys(v, f"{path}[{n}]")
    return out


def has(v):
    return v not in (None, "", [], {})


def empty_labels(pairs):
    out = []
    for p in pairs:
        for h in p["hops"] + [h for hs in p.get("hop_variants", []) for h in hs]:
            if has(h["value"]) and not h["label"]:
                out.append(f"{p['pair']} hop {h['hop']} {h['value']!r}")
            if has(h.get("id")) and not h.get("id_label"):
                out.append(f"{p['pair']} hop {h['hop']} id {h['id']!r}")
        for r in p["rows"]:
            for k in ("other_end", "placed_end"):
                e = r.get(k)
                if e and has(e.get("id")) and not e.get("label"):
                    out.append(f"{p['pair']} row {r['row']} {k} id {e['id']!r}")
    return out


@R6.scoped
def build():
    bl = Build()
    pairs, counts = bl.build()
    counts["end_kinds_other_and_placed"] = dict(sorted(bl.kinds.items()))
    ins = {"runs/RSI-10/t1a.json": sha_file(R.OUT), "store/rsi9/entities.jsonl": sha_file(RSI9)}
    ins.update({f"audits/{b}/{f}": v for b, fs in R.PINS.items() for f, v in fs.items()})
    doc = {"schema": "rsi10-pairs-t1/v1", "version": VERSION, "rules_version": R.VERSION, "command": COMMAND,
           "brief": BRIEF, "inputs_sha256": ins, "choices": CHOICES, "flags_rule": FLAGS_RULE, "counts": counts,
           "t2_contract": {"added_in_t2": "OK / WRONG / UNSURE per pair, with a reason of at most 12 words, added in T2 "
                                      "(P7); none here",
                           "wrong": "a WRONG pair stops adoption; it is fixed by a general rule only (P7)",
                           "blind_check": "the orchestrator checks this list blind before T2 (the maintainer's condition)"},
           "pairs": pairs}
    return doc, bl.bad


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    doc, bad = build()
    c = doc["counts"]
    for ru, x in c["by_ruling"].items():
        print(f"{ru}: pairs {x['pairs']} rows {x['rows']} rows_new {json.dumps(x['rows_new'])}")
    for t in c["against_t1a"]:
        print(f"  {t['target']} ({t['ruling']}): hits {t['t1a_hits']} listed {t['rows_listed']}; rows_est "
              f"{json.dumps(t['t1a_rows_est'])} listed {json.dumps(t['rows_new_listed'])}; equal {t['equal']}")
    print(f"pairs {c['pairs']} rows {c['rows']} rows_new {json.dumps(c['rows_new'])} flags_set "
          f"{json.dumps(c['flags_set'])} end kinds {json.dumps(c['end_kinds_other_and_placed'])} new statements with two "
          f"listed rows {c['new_statements_with_two_listed_rows']}")
    labels, keys = empty_labels(doc["pairs"]), bad_keys(doc)
    for x in labels:
        print("rsi10_pairs: EMPTY LABEL " + x)
    for x in bad["replica"]:
        print("rsi10_pairs: REPLICA " + x)
    for x in keys:
        print("rsi10_pairs: IDENTITY KEY " + x)
    text = R.dump(doc)
    if "--check" in sys.argv[1:]:
        with open(OUT, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi10_pairs --check: " + ("identical" if ok else "DIFFERENT"))
    code = 2 if labels else 3 if not c["against_t1a_equal"] else 4 if (bad["replica"] or keys) else 0
    if code:
        sys.exit(code)
    if "--check" in sys.argv[1:]:
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi10_pairs: wrote discovery/mechmap/runs/RSI-10/pairs-t1.json")


if __name__ == "__main__":
    main()
