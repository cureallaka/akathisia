"""Site equivalents (HANDOFF-2026-10-05c P3; registry/va-v3.json `site_equivalents`). No model call.

A site statement's peptide:
- SIGNOR_SEQUENCE: the SEQUENCE field of the statement's SIGNOR row, upper-cased, when it has exactly one
  lower-case residue (the modified one: its centre) and that residue is the site's type;
- CANONICAL: otherwise the 15 residues centred on the site in the protein's canonical human sequence (fewer at a
  terminus; the centre is the site), when the canonical residue at that position is the site's type. When it is
  not, there is no peptide (reason CANONICAL_RESIDUE_MISMATCH): the statement is SITE_UNVERIFIED.
Search (`search`): every human isoform of the protein (one UniProt search, canonical plus isoforms) and the
reviewed mouse and rat entries for its gene (one search each, by the entity's gene symbol). A position is a
window where the peptide occurs exactly, or with at most 2 mismatches and the same centre residue; it is
reported as the centre's 1-based position. A peptide found nowhere: SITE_UNVERIFIED (never drawn; counted).
Render (`render`): `<r><n> (also <r><m> in <isoform or species> <accession>, ...)`, every position found except
the canonical human sequence at the statement's own position; the caller writes `site ` (or `phosphorylated
at `) before it. Labels: `canonical <acc>`, `isoform <acc>-<k>`, `mouse <acc>`, `rat <acc>`.
SITE corruption (`corrupt_site`, va-v3 calibration): another residue of the same type in the canonical human
sequence whose position is neither in the site's equivalents (every position number listed, and the site's
own) nor written in the text; its equivalents are recomputed (CANONICAL peptide), and every position they list
must also avoid both sets, so the rendered corruption names no position the original or the text holds.
Uniform choice over the sorted candidates with random.Random("<seed>:<stmt_id>:SITE"); None when none exists.
Requests: rest.uniprot.org through net (profile P2C), cached; offline replays read the cache only. A search that
does not answer 200 (after net's retries) is a tool failure, recorded and moved past (COMMON RULES rule 4): a
failed human search leaves no sequence (SITE_UNVERIFIED, reason LOOKUP_FAILED; NO_SEQUENCE when it answers with
none), a failed mouse or rat search leaves that species out (counted in `failed`).
"""
import os
import random
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402

BASE = "https://rest.uniprot.org/uniprotkb/search?"
SPECIES = (("MOUSE", "10090"), ("RAT", "10116"))
HALF = 7  # 15 residues: the centre and 7 on each side


def human_url(acc):
    return BASE + "query=accession:" + acc + "&includeIsoform=true&format=fasta&size=500"


def species_url(symbol, taxon):
    return (BASE + "query=gene_exact:" + urllib.parse.quote(symbol, safe="-_.") + "+AND+organism_id:" + taxon
            + "+AND+reviewed:true&format=fasta&size=500")


def parse_fasta(text):
    """[(accession, sequence)] in file order; the accession is the header's second |-field."""
    out, acc, buf = [], None, []
    for line in (text or "").splitlines():
        if line.startswith(">"):
            if acc:
                out.append((acc, "".join(buf)))
            parts = line[1:].split("|")
            acc, buf = (parts[1] if len(parts) > 2 else parts[0].split()[0]), []
        elif acc:
            buf.append(line.strip())
    if acc:
        out.append((acc, "".join(buf)))
    return out


def peptide_from_signor(sequence, site):
    """(peptide, centre index) from a SIGNOR SEQUENCE field, or None (see the module docstring)."""
    s = (sequence or "").strip()
    low = [i for i, ch in enumerate(s) if ch.islower()]
    if not site or len(low) != 1 or s[low[0]].upper() != site[0] or not s.isalpha():
        return None
    return s.upper(), low[0]


def peptide_from_canonical(seq, site):
    """(peptide, centre index) of the 15 residues centred on the site in seq, or None on a residue mismatch."""
    p = int(site[1:])
    if not seq or p < 1 or p > len(seq) or seq[p - 1] != site[0]:
        return None
    start = max(0, p - 1 - HALF)
    return seq[start:min(len(seq), p + HALF)], p - 1 - start


def find(peptide, centre, seq, max_mm=2):
    """[(1-based centre position, mismatches)] of every window of seq matching the peptide (module rule)."""
    out, n, c = [], len(peptide), peptide[centre]
    for i in range(0, len(seq) - n + 1):
        if seq[i + centre] != c:
            continue
        mm = 0
        for a, b in zip(peptide, seq[i:i + n]):
            if a != b:
                mm += 1
                if mm > max_mm:
                    break
        if mm <= max_mm:
            out.append((i + centre + 1, mm))
    return out


class Sites:
    """Sequences per protein (cached in memory and through net), equivalents per statement."""

    def __init__(self):
        self.human = {}    # acc -> [(acc or acc-k, seq)]: canonical first
        self.species = {}  # (symbol, taxon) -> [(acc, seq)]
        self.failed = set()  # search URLs that did not answer 200

    def _fasta(self, url):
        rec = net.get(url, timeout=120)
        if rec["status"] != 200:
            self.failed.add(url)
            return []
        return parse_fasta(rec["body"])

    def human_seqs(self, acc):
        base = acc.split("-")[0]
        if base not in self.human:
            seqs = self._fasta(human_url(base))
            canon = [x for x in seqs if x[0] == base]
            self.human[base] = canon + sorted((x for x in seqs if x[0] != base), key=lambda x: _iso_key(x[0]))
        return self.human[base]

    def species_seqs(self, symbol, taxon):
        k = (symbol, taxon)
        if k not in self.species:
            self.species[k] = sorted(self._fasta(species_url(symbol, taxon)), key=lambda x: x[0]) if symbol else []
        return self.species[k]

    def canonical(self, acc):
        base = acc.split("-")[0]
        seqs = self.human_seqs(base)
        return seqs[0][1] if seqs and seqs[0][0] == base else None

    def equivalents(self, acc, site, symbol, signor_sequence=None):
        """{protein, site, peptide_source, positions, state, reason} (no text)."""
        base = acc.split("-")[0]
        out = {"protein": base, "site": site, "peptide_source": None, "positions": [], "state": "SITE_UNVERIFIED",
               "reason": None}
        if not self.human_seqs(base):
            out["reason"] = "LOOKUP_FAILED" if human_url(base) in self.failed else "NO_SEQUENCE"
            return out
        pep = peptide_from_signor(signor_sequence, site) if signor_sequence else None
        if pep:
            out["peptide_source"] = "SIGNOR_SEQUENCE"
        else:
            pep = peptide_from_canonical(self.canonical(base), site)
            out["peptide_source"] = "CANONICAL"
            if pep is None:
                out["reason"] = "CANONICAL_RESIDUE_MISMATCH"
                return out
        out["positions"] = self.search(base, symbol, *pep)
        if out["positions"]:
            out["state"] = "VERIFIED"
        else:
            out["reason"] = "PEPTIDE_NOT_FOUND"
        return out

    def search(self, base, symbol, peptide, centre):
        found = []
        for acc, seq in self.human_seqs(base):
            for pos, mm in find(peptide, centre, seq):
                found.append({"sequence": acc, "species": "HUMAN", "residue": peptide[centre], "position": pos,
                              "mismatches": mm})
        for name, taxon in SPECIES:
            for acc, seq in self.species_seqs(symbol, taxon):
                for pos, mm in find(peptide, centre, seq):
                    found.append({"sequence": acc, "species": name, "residue": peptide[centre], "position": pos,
                                  "mismatches": mm})
        return found

    def corrupt_site(self, eq, symbol, text, seed, stmt_id):
        """(new site, its equivalents) for the va-v3 SITE corruption, or None (module docstring)."""
        canon = self.canonical(eq["protein"])
        if not canon or eq["state"] != "VERIFIED":
            return None
        r = eq["site"][0]
        taken = {int(eq["site"][1:])} | {p["position"] for p in eq["positions"]}
        written = {int(n) for n in re.findall(r"\d+", text or "")}
        avoid = taken | written
        cands = []
        for i, ch in enumerate(canon):
            p = i + 1
            if ch != r or p in avoid:
                continue
            new = r + str(p)
            neq = self.equivalents(eq["protein"], new, symbol)
            if neq["state"] != "VERIFIED" or any(x["position"] in avoid for x in neq["positions"]):
                continue
            cands.append((p, new, neq))
        if not cands:
            return None
        p, new, neq = random.Random(f"{seed}:{stmt_id}:SITE").choice(cands)
        return new, neq


def _iso_key(acc):
    m = re.match(r"^(.*)-(\d+)$", acc)
    return (m.group(1), int(m.group(2))) if m else (acc, 0)


def label(pos):
    acc, sp = pos["sequence"], pos["species"]
    if sp == "HUMAN":
        return ("isoform " if "-" in acc else "canonical ") + acc
    return sp.lower() + " " + acc


def render(site, eq):
    """`<r><n> (also <r><m> in <label>, ...)` for a VERIFIED equivalents record."""
    own = int(site[1:])
    others = [p for p in eq["positions"]
              if not (p["species"] == "HUMAN" and p["sequence"] == eq["protein"] and p["position"] == own)]
    if not others:
        return site
    return site + " (also " + ", ".join(f"{p['residue']}{p['position']} in {label(p)}" for p in others) + ")"


# ---------------------------------------------------------------- runs/P2C/site-equivalents.jsonl (T3)
def equivalents_rows(cal_rows, va_rows, recs, ents, rows_by_id):
    """One row per drawn site statement (role STATEMENT) and per SITE corruption's new site (role
    CORRUPTED_SITE): ids, protein, site, peptide source, positions; no text."""
    import items_v3 as iv3
    book = iv3.SiteBook(ents, rows_by_id)
    out = []
    for frame, items in (("CALIBRATION", cal_rows), ("R1-SIGNOR", va_rows)):
        for x in items:
            r = recs[x["stmt_id"]]
            eq = book.of(r)
            if eq is None:
                continue
            base = {"item_id": x["item_id"], "stmt_id": x["stmt_id"], "frame": frame}
            out.append(dict(base, role="STATEMENT", **_fields(eq)))
            new = (x.get("corrupted") or {}).get("site")
            if new:
                neq = book.sx.equivalents(eq["protein"], new, iv3.symbol_of(eq["protein"], ents))
                out.append(dict(base, role="CORRUPTED_SITE", **_fields(neq)))
    out.sort(key=lambda r: (r["frame"], r["item_id"], r["role"]))
    return out


def _fields(eq):
    return {k: eq[k] for k in ("protein", "site", "peptide_source", "positions", "state", "reason")}


def main():
    import items as it
    import items_v3 as iv3
    import net_p2c
    import store_v3
    args = sys.argv[1:]
    if args[:1] not in (["build"], ["--check"], ["--fetch"]):
        sys.exit("usage: sites.py build | --fetch | --check")
    net_p2c.install()
    net.set_offline(args[:1] != ["--fetch"])
    rows, _ = store_v3.full_rows()
    recs, _idx, ents, _t, _a = iv3.load_store()
    out = equivalents_rows(it.read_jsonl(iv3.CAL_OUT), it.read_jsonl(iv3.VA_OUT), recs, ents,
                           {r["SIGNOR_ID"]: r for r in rows})
    path = os.path.join(iv3.RUNS, "site-equivalents.jsonl")
    pairs = [(path, it.file_text(out))]
    counts = {"rows": len(out), "by_role_state": {}}
    for r in out:
        k = r["role"] + ":" + r["state"]
        counts["by_role_state"][k] = counts["by_role_state"].get(k, 0) + 1
    if args[:1] == ["--check"]:
        ok = iv3.check_files(pairs)
        print("site equivalents --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if args[:1] == ["--fetch"]:
        print("fetch pass done:", counts, "requests", net_p2c.counts())
        return
    iv3.write_files(pairs)
    print(counts)


if __name__ == "__main__":
    main()
