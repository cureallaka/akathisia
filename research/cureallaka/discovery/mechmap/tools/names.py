"""Registered names, the name guard and the v4 entity rendering (HANDOFF-2026-10-06 P2; registry/va-v4.json
`rendering.names`, `registered_names`, `name_guard`). No model call.

Registered names of an entity (va-v4 registered_names):
- PROTEIN `uniprot:<acc>` (a PROTEIN_STATE takes its protein's): the entity label; UniProt gene names (each gene's
  name and synonyms; ORF and ordered-locus names are not gene names) and protein names (recommended and alternative,
  full and short), from one batched search per 100 accessions (fields accession,gene_names,protein_name);
- FAMILY: the entity label and names (FamPlex), the SIGNOR family name when the caller passes it, and its members'
  UniProt primary gene names;
- SMALL_MOLECULE `chebi:<n>`: the entity label, and the OLS4 record's label and synonyms (tools/chebi.py);
- any other kind: the entity label and names.
Matching (va-v4 names): case-insensitive and whole word, the program's matcher (items_v2.named: the name bounded by
non-alphanumerics); the name as written is the text's own spelling at that place.
Guard (va-v4 name_guard): a name is used only when it has at least 3 characters and is not the primary gene name of
a different reviewed human UniProt entry. "Different" means not the entity itself: for a protein, another
accession; for a family, an accession that is not a member; for anything else, any entry. The check is
gene_exact:"<name>" AND organism_id:9606 AND reviewed:true (fields accession,gene_primary), batched: up to 40 names
and 1,200 characters of names per request, OR-ed, sorted; a response of 500 results (one page, possibly truncated) is split and asked again. Every
answer is kept per name in work/p2d/guard-names.json (lower-cased name -> accessions whose primary gene name it
is), so a later build asks only for names it has not seen and an offline build reads that file first; parsed
UniProt names persist the same way per accession (work/p2d/uniprot-names.json).
Rendering (P2): `<shown label> ("<name as written>")` when a found name survives the guard, else the shown label
(items.show: a family as `<label> (protein family)`). The shown name: among the surviving names found, those that
differ from the label (case-insensitively) first, then the earliest in the text, then the longest.
Requests: rest.uniprot.org (names, guard) and www.ebi.ac.uk (OLS4) through net, under profile P2D.
"""
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_P2D = os.path.join(MM, "work", "p2d")
GUARD_FILE = os.path.join(WORK_P2D, "guard-names.json")
UNIPROT_FILE = os.path.join(WORK_P2D, "uniprot-names.json")
MIN_LEN = 3
UNIPROT_SEARCH = "https://rest.uniprot.org/uniprotkb/search?query="
GUARD_BATCH = 40
GUARD_CHARS = 1200


# ---------------------------------------------------------------- matching
def _rx(name):
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9])", re.IGNORECASE)


def occurrences(name, text):
    """[(start, as written)] of every whole-word, case-insensitive occurrence (items_v2.named's boundaries)."""
    if not name:
        return []
    return [(m.start(), m.group(0)) for m in _rx(name).finditer(text or "")]


def base_acc(eid):
    """`uniprot:<acc>` (or a state `uniprot:<acc>@<site>:p`, or an isoform) -> the base accession, else None."""
    if not eid or not eid.startswith("uniprot:"):
        return None
    return eid.split(":", 1)[1].split("@")[0].split("-")[0]


def base_id(eid):
    acc = base_acc(eid)
    return "uniprot:" + acc if acc else eid


def own_accessions(eid, ents):
    """The accessions a name of this entity may belong to without being another gene's (module docstring)."""
    acc = base_acc(eid)
    if acc:
        return {acc}
    e = ents.get(eid) or {}
    return {base_acc(m) for m in e.get("members") or [] if base_acc(m)}


def quote_name(name):
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def guard_url(names):
    q = "(" + " OR ".join("gene_exact:" + quote_name(n) for n in names) + ") AND organism_id:9606 AND reviewed:true"
    return (UNIPROT_SEARCH + urllib.parse.quote(q, safe="-_.!~*'()") + "&fields=accession,gene_primary&size=500&format=json")


def guard_batches(names, max_n=GUARD_BATCH, max_chars=GUARD_CHARS):
    """Consecutive chunks of the sorted names: at most max_n names and max_chars characters of names each."""
    out, cur, size = [], [], 0
    for n in names:
        if cur and (len(cur) == max_n or size + len(n) > max_chars):
            out.append(cur)
            cur, size = [], 0
        cur.append(n)
        size += len(n)
    if cur:
        out.append(cur)
    return out


def uniprot_names_url(accs):
    q = " OR ".join(f"accession:{a}" for a in accs)
    return (UNIPROT_SEARCH + urllib.parse.quote(q, safe="-_.!~*'()")
            + "&fields=accession,gene_names,protein_name&size=500&format=json")


def parse_uniprot_names(entry):
    """(primary gene names, every registered name) of one UniProt search result."""
    primary, out = [], []
    for g in entry.get("genes") or []:
        v = (g.get("geneName") or {}).get("value")
        if v:
            primary.append(v)
            out.append(v)
        out.extend(s.get("value") for s in g.get("synonyms") or [] if s.get("value"))
    pd = entry.get("proteinDescription") or {}

    def block(b):
        if not b:
            return
        v = (b.get("fullName") or {}).get("value")
        if v:
            out.append(v)
        out.extend(s.get("value") for s in b.get("shortNames") or [] if s.get("value"))

    block(pd.get("recommendedName"))
    for a in pd.get("alternativeNames") or []:
        block(a)
    return primary, list(dict.fromkeys(out))


def owners_from(results, names):
    """lower-cased name -> sorted accessions of the results whose primary gene name is that name."""
    want = {n.lower() for n in names}
    out = {n: set() for n in want}
    for r in results:
        for g in r.get("genes") or []:
            v = ((g.get("geneName") or {}).get("value") or "").lower()
            if v in want:
                out[v].add(r.get("primaryAccession"))
    return {k: sorted(x for x in v if x) for k, v in out.items()}


def guard_reason(name, owners, own):
    """None when the name may be used, else SHORT or OTHER_GENE:<accession> (the first other owner, sorted)."""
    if len(name) < MIN_LEN:
        return "SHORT"
    others = sorted(a for a in owners.get(name.lower(), []) if a not in own)
    return "OTHER_GENE:" + others[0] if others else None


def choose_shown(found, label):
    """The shown name (as written) among surviving found names [(start, as written)] (module docstring)."""
    if not found:
        return None
    lab = (label or "").lower()
    best = sorted(found, key=lambda f: (f[1].lower() == lab, f[0], -len(f[1]), f[1]))
    return best[0][1]


def show_entity(eid, ents, shown):
    """items.show of the entity (its protein for a state), followed by ` ("<shown>")` when a name is shown."""
    s = it.show(base_id(eid) if base_acc(eid) else eid, ents)
    return s + (f' ("{shown}")' if shown else "")


# ---------------------------------------------------------------- names and the guard
class Names:
    """Registered names (cached per entity), the guard table and per-text findings."""

    def __init__(self, ents, guard_file=GUARD_FILE, uniprot_file=UNIPROT_FILE):
        self.ents = ents
        self.uni = {}           # acc -> (primary gene names, registered names)
        self.chebi = None
        self.chebi_names = {}   # chebi id -> [label, synonyms...]
        self.guard_file, self.uniprot_file = guard_file, uniprot_file
        self.owners = {}
        if guard_file and os.path.exists(guard_file):
            with open(guard_file, encoding="utf-8") as f:
                self.owners = json.load(f)
        if uniprot_file and os.path.exists(uniprot_file):
            with open(uniprot_file, encoding="utf-8") as f:
                self.uni = {k: (v[0], v[1]) for k, v in json.load(f).items()}
        self.failed = []

    # -- UniProt
    def prefetch_uniprot(self, accs, batch=100):
        todo = sorted({a.split("-")[0] for a in accs if a} - set(self.uni))
        for i in range(0, len(todo), batch):
            chunk = todo[i:i + batch]
            try:
                j = net.get_json(uniprot_names_url(chunk))
            except net.ToolFailure as e:
                self.failed.append(("UNIPROT_NAMES", str(e)[:80]))
                continue
            for r in j.get("results", []):
                self.uni[r.get("primaryAccession")] = parse_uniprot_names(r)
            for a in chunk:
                self.uni.setdefault(a, ([], []))

    def protein_names(self, acc):
        if acc not in self.uni:
            self.prefetch_uniprot([acc])
        return self.uni.get(acc, ([], []))

    # -- ChEBI
    def small_molecule_names(self, eid):
        if eid not in self.chebi_names:
            if self.chebi is None:
                import chebi
                self.chebi = chebi.Chebi()
            try:
                rec = self.chebi.record(eid)
            except (net.ToolFailure, KeyError, ValueError) as e:
                self.failed.append(("OLS4", str(e)[:80]))
                rec = None
            self.chebi_names[eid] = [n for n in ([rec.get("label")] + list(rec.get("synonyms") or [])) if n] if rec else []
        return self.chebi_names[eid]

    # -- registered names
    def registered(self, eid, signor_name=None):
        """Every registered name of the entity (module docstring), label first, de-duplicated."""
        e = self.ents.get(base_id(eid)) or {}
        kind = e.get("kind")
        out = [e.get("label") or ""]
        acc = base_acc(eid)
        if acc:
            out.extend(self.protein_names(acc)[1])
        elif kind == "FAMILY":
            out.extend(e.get("names") or [])
            if signor_name:
                out.append(signor_name)
            accs = [base_acc(m) for m in e.get("members") or [] if base_acc(m)]
            self.prefetch_uniprot(accs)
            for a in accs:
                out.extend(self.uni.get(a, ([], []))[0])
        elif kind == "SMALL_MOLECULE":
            out.extend(self.small_molecule_names(eid))
        else:
            out.extend(e.get("names") or [])
        return [n for n in dict.fromkeys(x.strip() for x in out if x) if n]

    # -- the guard
    def prefetch_guard(self, names):
        """Ask the guard question for every name of >= 3 characters not yet in the table (batched, sorted)."""
        todo = sorted({n.lower() for n in names if n and len(n) >= MIN_LEN} - set(self.owners))
        for chunk in guard_batches(todo):
            self._guard_batch(chunk)

    def _guard_batch(self, chunk):
        try:
            j = net.get_json(guard_url(chunk))
        except net.ToolFailure as e:
            self.failed.append(("GUARD", str(e)[:80]))
            return
        res = j.get("results", [])
        if len(res) >= 500 and len(chunk) > 1:
            h = len(chunk) // 2
            self._guard_batch(chunk[:h])
            self._guard_batch(chunk[h:])
            return
        self.owners.update(owners_from(res, chunk))

    def save(self):
        """Persist the guard table and the UniProt name table (work/p2d/, gitignored)."""
        for path, obj in ((self.guard_file, self.owners), (self.uniprot_file, {k: list(v) for k, v in self.uni.items()})):
            if not path:
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(obj, f, indent=0, sort_keys=True, ensure_ascii=False)
            os.replace(tmp, path)

    def reason(self, eid, name):
        """guard_reason, with the table filled for this name first (one request when it is new)."""
        if len(name) >= MIN_LEN and name.lower() not in self.owners:
            self.prefetch_guard([name])
        if len(name) >= MIN_LEN and name.lower() not in self.owners:
            return "GUARD_UNANSWERED"
        return guard_reason(name, self.owners, own_accessions(base_id(eid), self.ents))

    # -- findings
    def find(self, eid, text, signor_name=None):
        """{found: [names as written, first occurrence each], dropped: [{name, reason}], shown, surviving}: every
        registered name occurring in the text, the guard applied."""
        found, dropped, keep = [], [], []
        for n in self.registered(eid, signor_name):
            occ = occurrences(n, text)
            if not occ:
                continue
            found.append(occ[0][1])
            why = self.reason(eid, n)
            if why:
                dropped.append({"name": n, "reason": why})
            else:
                keep.extend(occ[:1])
        label = (self.ents.get(base_id(eid)) or {}).get("label")
        return {"found": list(dict.fromkeys(found)), "dropped": dropped, "shown": choose_shown(keep, label),
                "surviving": len(keep)}

    def names_in(self, eid, text, signor_name=None):
        """True when some registered name passing the guard occurs in the text."""
        for n in self.registered(eid, signor_name):
            if occurrences(n, text) and not self.reason(eid, n):
                return True
        return False

    def names_in_text_unguarded(self, eid, texts, signor_name=None):
        """Registered names occurring in any of the texts (no guard; used to batch the guard questions)."""
        out = set()
        for n in self.registered(eid, signor_name):
            if len(n) >= MIN_LEN and any(occurrences(n, t) for t in texts):
                out.add(n)
        return out
