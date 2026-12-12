"""RSI-3 T1 (HANDOFF-2026-10-13c §5, P1): per-source name indexes from the cached bulk sources, counts only.

    py -B discovery/mechmap/tools/rsi3_sources.py [--check]

Each index maps a normalised name (r3_resolve.key, the existing normalisation) to every store-space id it names;
ambiguity is kept, never resolved. Indexes go to work/rsi3/index-<source>.json (gitignored); runs/RSI-3/indexes.json
holds counts only. --check rebuilds and exits 1 when indexes.json is stale.
- hgnc: symbol, alias_symbol, prev_symbol, name, alias_name, prev_name -> uniprot:<acc> through HGNC's uniprot_ids
  column (a gene without one is unmapped; a gene with two makes each of its names AMBIGUOUS). A previous symbol that
  is another gene's current symbol keys both genes, so it is AMBIGUOUS by construction (counted).
- famplex: grounding_map.csv rows grounded to FPLX, and entities.csv ids (as written and with _ as space) ->
  fam:FPLX:<id>; rows grounded elsewhere are excluded (counted by namespace).
- cl, uberon: non-obsolete CL: / UBERON: terms, name and EXACT synonyms -> CL:<n> / UBERON:<n>; RELATED, NARROW and
  BROAD synonyms are excluded (counted).
- chebi: English names.tsv rows (name with tags stripped, and ascii_name) -> chebi:<compound_id>.
- chebi_chembl: a chebi key that names exactly one compound -> that compound's CHEMBL\\d+ accessions in
  database_accession.tsv.gz, as chembl:<acc> (two accessions: AMBIGUOUS).
Overlap: the NO_REGISTERED_NAME ENTITY mentions of work/rsi1/diag/{r3e,r3f}-mentions.jsonl (rsi1_diagnose.cause_of),
looked up by rsi1_resolve.whole_forms + key (first form that hits decides). Across sources, chebi:X and chembl:Y count
as one entity when X has exactly one ChEMBL accession Y.
"""
import collections
import gzip
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_guard as G  # noqa: E402

G.install(hosts=())
import r3_resolve as rr  # noqa: E402
import rsi1_diagnose as dg  # noqa: E402
import rsi1_resolve as r4  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
CACHE = os.path.join(MM, "work", "cache", "rsi3")
WORK = os.path.join(MM, "work", "rsi3")
OUT = os.path.join(MM, "runs", "RSI-3", "indexes.json")
SOURCES_JSON = os.path.join(MM, "runs", "RSI-3", "sources.json")
SOURCE_ORDER = ("hgnc", "famplex", "cl", "uberon", "chebi", "chebi_chembl")
TAG = re.compile(r"<[^>]+>")


def cached(src, key):
    url = src[key]["url"]
    return os.path.join(CACHE, hashlib.sha256(url.encode("utf-8")).hexdigest()[:16] + "_" +
                        os.path.basename(url.rstrip("/")))


class Index:
    def __init__(self):
        self.ix, self.c = collections.defaultdict(set), collections.Counter()

    def add(self, name, eid):
        k = rr.key(name)
        if k:
            self.ix[k].add(eid)
            self.c["names"] += 1

    def counts(self):
        ids = set().union(*self.ix.values()) if self.ix else set()
        amb = [k for k, v in self.ix.items() if len(v) > 1]
        return dict(sorted(self.c.items()), keys=len(self.ix), ids=len(ids), ambiguous_keys=len(amb),
                    keys_shorter_than_3=sum(1 for k in self.ix if len(k) < rr.MIN_LEN))


def hgnc(path):
    """The hgnc index. In memory only (never counted, so indexes.json is unchanged): `via` (key, id) -> the HGNC
    columns that name it (rule R-SHORT-ALIAS, HANDOFF-2026-10-13c T3b) and `symbol` id -> its genes' approved symbols."""
    x, cur, prev = Index(), {}, collections.defaultdict(set)
    x.via, x.symbol = collections.defaultdict(set), {}
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(head, line.rstrip("\n").split("\t")))
            x.c["records"] += 1
            x.c["status:" + r.get("status", "")] += 1
            ups = [u.strip('"') for u in r.get("uniprot_ids", "").split("|") if u.strip('"')]
            if not ups:
                x.c["unmapped_no_uniprot"] += 1
                continue
            if len(ups) > 1:
                x.c["genes_with_2plus_uniprot"] += 1
            eids = {"uniprot:" + u for u in ups}
            for col in ("symbol", "alias_symbol", "prev_symbol", "name", "alias_name", "prev_name"):
                for n in (v.strip('"') for v in r.get(col, "").split("|")):
                    if n:
                        for e in eids:
                            x.add(n, e)
                            x.via[(rr.key(n), e)].add(col)
            for e in eids:
                x.symbol.setdefault(e, set()).add(r["symbol"])
            cur[rr.key(r["symbol"])] = eids
            for n in (v.strip('"') for v in r.get("prev_symbol", "").split("|")):
                if n:
                    prev[rr.key(n)] |= eids
    x.c["prev_symbol_is_another_genes_current"] = sum(1 for k, e in prev.items() if k in cur and cur[k] - e)
    return x


def famplex(gmap, ents):
    x = Index()
    with open(gmap, encoding="utf-8") as f:
        import csv
        for row in csv.reader(f):
            x.c["grounding_rows"] += 1
            pairs = dict(zip(row[1::2], row[2::2]))
            if pairs.get("FPLX"):
                x.add(row[0], "fam:FPLX:" + pairs["FPLX"])
            else:
                ns = next((n for n in row[1::2] if n), "NONE")
                x.c["excluded_grounded_to:" + ns] += 1
    with open(ents, encoding="utf-8") as f:
        for line in f:
            e = line.strip()
            if e:
                x.c["entities"] += 1
                x.add(e, "fam:FPLX:" + e)
                x.add(e.replace("_", " "), "fam:FPLX:" + e)
    return x


SYN = re.compile(r'^synonym: "((?:[^"\\]|\\.)*)" (EXACT|RELATED|NARROW|BROAD)\b')


def obo(path, prefix):
    x = Index()

    def flush(t):
        if t.get("id", "").startswith(prefix + ":") and not t.get("obsolete"):
            x.c["terms"] += 1
            for n in [t.get("name")] + t["exact"]:
                if n:
                    x.add(n, t["id"])
        elif t.get("id", "").startswith(prefix + ":"):
            x.c["obsolete_terms"] += 1
    t, in_term = {"exact": []}, False
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("["):
                if in_term:
                    flush(t)
                t, in_term = {"exact": []}, line == "[Term]"
            elif not in_term:
                continue
            elif line.startswith("id: "):
                t["id"] = line[4:].strip()
            elif line.startswith("name: "):
                t["name"] = line[6:].strip()
            elif line.startswith("is_obsolete: true"):
                t["obsolete"] = True
            elif line.startswith("synonym: "):
                m = SYN.match(line)
                if not m:
                    x.c["synonym_unparsed"] += 1
                elif m.group(2) == "EXACT":
                    t["exact"].append(m.group(1).replace('\\"', '"'))
                else:
                    x.c["excluded_synonym:" + m.group(2)] += 1
    if in_term:
        flush(t)
    return x


def chebi(names, xref):
    x = Index()
    with gzip.open(names, "rt", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(head, line.rstrip("\n").split("\t")))
            x.c["records"] += 1
            if r.get("language_code") != "en":
                x.c["excluded_language:" + r.get("language_code", "")] += 1
                continue
            x.c["type:" + r.get("type", "")] += 1
            eid = "chebi:" + r["compound_id"]
            for n in {TAG.sub("", r.get("name", "")), r.get("ascii_name", "")}:
                if n:
                    x.add(n, eid)
    to_chembl = collections.defaultdict(set)
    with gzip.open(xref, "rt", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(head, line.rstrip("\n").split("\t")))
            acc = r.get("accession_number", "")
            if re.fullmatch(r"CHEMBL\d+", acc):
                to_chembl["chebi:" + r["compound_id"]].add("chembl:" + acc)
    y = Index()
    y.c["compounds_with_chembl"] = len(to_chembl)
    y.c["compounds_with_2plus_chembl"] = sum(1 for v in to_chembl.values() if len(v) > 1)
    for k, ids in x.ix.items():
        if len(ids) == 1 and to_chembl.get(next(iter(ids))):
            y.ix[k] |= to_chembl[next(iter(ids))]
            y.c["names"] += 1
        elif len(ids) > 1 and any(to_chembl.get(i) for i in ids):
            y.c["excluded_keys_naming_2plus_compounds"] += 1
    equiv = {c: next(iter(v)) for c, v in to_chembl.items() if len(v) == 1}
    return x, y, equiv


def mentions():
    rows = []
    for part in ("r3e", "r3f"):
        for m in dg.read_jsonl(os.path.join(dg.DIAG, part + "-mentions.jsonl")) if hasattr(dg, "read_jsonl") else \
                (json.loads(line) for line in open(os.path.join(dg.DIAG, part + "-mentions.jsonl"), encoding="utf-8")):
            if m["slot"] == "ENTITY" and dg.cause_of(m) == "NO_REGISTERED_NAME":
                rows.append((m["kind"], m["name"]))
    return rows


def lookup(ix, name):
    for form in r4.whole_forms(name):
        ids = ix.get(rr.key(form))
        if ids:
            return ids
    return None


def overlap(indexes, equiv):
    rows = mentions()
    names = collections.Counter(rows)
    by_kind = collections.Counter(k for k, _ in rows)
    out = {"rows": len(rows), "distinct_kind_name": len(names), "distinct_names": len({n for _, n in rows}),
           "rows_by_kind": dict(sorted(by_kind.items())), "by_kind": {}}
    for kind in sorted(by_kind):
        ks = {n: c for (k, n), c in names.items() if k == kind}
        d = {"names": len(ks), "rows": sum(ks.values()), "by_source": {}}
        union = {}
        for s in SOURCE_ORDER:
            u = a = ur = 0
            for n, c in ks.items():
                ids = lookup(indexes[s].ix, n)
                if ids:
                    union.setdefault(n, set()).update(equiv.get(i, i) for i in ids)
                    if len(ids) == 1:
                        u, ur = u + 1, ur + c
                    else:
                        a += 1
            d["by_source"][s] = {"unique": u, "unique_rows": ur, "ambiguous": a, "no_hit": len(ks) - u - a}
        uu = [n for n, v in union.items() if len(v) == 1]
        d["any_source"] = {"unique": len(uu), "unique_rows": sum(ks[n] for n in uu),
                           "ambiguous": len(union) - len(uu), "no_hit": len(ks) - len(union)}
        out["by_kind"][kind] = d
    return out


def build():
    with open(SOURCES_JSON, encoding="utf-8") as f:
        src = {r["key"]: r for r in json.load(f)["sources"]}
    ch, chm, equiv = chebi(cached(src, "chebi_names"), cached(src, "chebi_xref"))
    indexes = {"hgnc": hgnc(cached(src, "hgnc")),
               "famplex": famplex(cached(src, "famplex_grounding_map"), cached(src, "famplex_entities")),
               "cl": obo(cached(src, "cl"), "CL"), "uberon": obo(cached(src, "uberon"), "UBERON"),
               "chebi": ch, "chebi_chembl": chm}
    inputs = {"hgnc": ["hgnc"], "famplex": ["famplex_grounding_map", "famplex_entities"], "cl": ["cl"],
              "uberon": ["uberon"], "chebi": ["chebi_names"], "chebi_chembl": ["chebi_names", "chebi_xref"]}
    doc = {"schema": "mechmap/rsi3-indexes/v1", "brief": "HANDOFF-2026-10-13c.md T1", "tool": "tools/rsi3_sources.py",
           "normalisation": "r3_resolve.key (NFKC, Greek letters spelled, casefold, hyphens to spaces, spaces "
                            "collapsed); lookup forms rsi1_resolve.whole_forms",
           "indexes_written_to": "work/rsi3/index-<source>.json (gitignored)",
           "chebi_compounds_merged_with_one_chembl": len(equiv), "sources": {}}
    for s in SOURCE_ORDER:
        doc["sources"][s] = dict(indexes[s].counts(), inputs_sha256={k: src[k]["sha256"] for k in inputs[s]})
    doc["overlap_no_registered_name"] = overlap(indexes, equiv)
    return doc, indexes


def main():
    doc, indexes = build()
    text = json.dumps(doc, indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        with open(OUT, encoding="utf-8") as f:
            same = f.read() == text
        print("rsi3_sources --check:", "identical" if same else "STALE")
        sys.exit(0 if same else 1)
    os.makedirs(WORK, exist_ok=True)
    for s, x in indexes.items():
        with open(os.path.join(WORK, "index-%s.json" % s), "w", encoding="utf-8", newline="\n") as f:
            json.dump({k: sorted(v) for k, v in sorted(x.ix.items())}, f, ensure_ascii=False)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for s in SOURCE_ORDER:
        c = doc["sources"][s]
        print(s, "names", c.get("names", 0), "keys", c["keys"], "ids", c["ids"], "ambiguous", c["ambiguous_keys"])
    o = doc["overlap_no_registered_name"]
    print("overlap rows", o["rows"], "distinct_kind_name", o["distinct_kind_name"], "distinct_names",
          o["distinct_names"])
    for k, d in o["by_kind"].items():
        print(k, d["names"], "any_source", d["any_source"])


if __name__ == "__main__":
    main()
