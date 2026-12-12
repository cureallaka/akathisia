"""P5q engine v8: tissue expression for the context rule (HANDOFF-2026-10-08h P2, P3; registry/engine-x-v8.json
`context_rule`). EXPLORATORY; nothing here scores or ranks.

    py -B discovery/mechmap/engine/v8/expression.py fetch    # UniProt gene names (network profile P5Q, cached), then build
    py -B discovery/mechmap/engine/v8/expression.py build    # runs/P5Q/expression.json from the cached files (offline)
    py -B discovery/mechmap/engine/v8/expression.py --check  # exit 1 unless expression.json regenerates byte for byte

- Source: the Human Protein Atlas tissue consensus (rna_tissue_consensus.tsv.zip: Gene, Gene name, Tissue, nTPM; 51
  tissues), downloaded once at T0 into MM/work/cache/hpa/ with its response headers; its licence page was read once at
  T0 into the same folder. The record keeps the file's sha256, size, Last-Modified, rows and tissues, and the licence
  sentence as read; it never keeps an nTPM value (licences-v4 duties: per-gene flags and the sha256 only).
- EXPRESSED (engine-x-v8 `expressed`): a gene's nTPM in the tissue is at least 1 and at least 1% of its highest nTPM in
  any of the file's tissues. Targets: the seven HPA brain tissues the place table names, and ANY_BRAIN (EXPRESSED in at
  least one of engine-x-v8's eight `brain_tissues`).
- Gene mapping (`gene_mapping`): a uniprot: node's symbol is its store label (store v3 then r3e entities) when HPA has
  that Gene name, else UniProt's primary gene name (rest.uniprot.org, cached under work/cache/http-p5q/) when HPA has
  it; a Gene name HPA gives to more than one gene is ambiguous. No HPA row (or ambiguous) is UNKNOWN_EXPRESSION, which
  passes. A family is EXPRESSED in a target when any member is, else UNKNOWN_EXPRESSION when any member is unknown,
  else NOT_EXPRESSED; a complex is NOT_EXPRESSED when any member is, else UNKNOWN_EXPRESSION when any member is unknown,
  else EXPRESSED; a family or complex with no members is UNKNOWN_EXPRESSION. A protein state (id with "@") is its base
  node (logged interpretation I8-2); a chebi: or var: base is not tested.
- Place table (`place_to_tissue`): a var: place (CL:, pop:, UBERON:, proj:) or a proj: node maps to the tissue whose
  names (PLACE_NAMES, the engine-x-v8 text written out one name per place) include the place's store label, or whose
  cell classes (PLACE_CL) include its CL id; every other place is ANY_BRAIN (I8-3). The key "basal ganglia" also names
  its place, as every other key does (UBERON "collection of basal ganglia", I8-4).
- ContextRule: the rule the search applies (search8). Tested nodes: protein, family or complex (a state through its
  base), which levels.py always places at L1 or L2; placed nodes: L3 and L4 (a var: with a CL:/pop: or UBERON:/proj:
  place, and proj:). Each tested node must be EXPRESSED or UNKNOWN_EXPRESSION in the tissue of the first placed node
  after it, or in ANY_BRAIN when none follows; drugs, small molecules, GO terms, var:s and constructs are exempt.
Nothing here prints a body; counts, ids and enum values only.
"""
import collections
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.parse
import zipfile

import v8path  # noqa: F401  (first: the import path)
from graph import LABEL, MM, dumps_doc, load_registry, node_kind, node_place, read_jsonl, var_parts

REG_V8 = "engine-x-v8.json"
SCHEMA = "mechmap/p5q/expression/v1"
RUN = "P5Q"
HPA_URL = "https://www.proteinatlas.org/download/tsv/rna_tissue_consensus.tsv.zip"
LICENCE_URL = "https://www.proteinatlas.org/about/licence"
HPA_DIR = os.path.join(MM, "work", "cache", "hpa")
HPA_ZIP = os.path.join(HPA_DIR, "rna_tissue_consensus.tsv.zip")
HPA_HEADERS = os.path.join(HPA_DIR, "rna_tissue_consensus.headers.txt")
LICENCE_HTML = os.path.join(HPA_DIR, "licence.html")
UNIPROT_URL = "https://rest.uniprot.org/uniprotkb/accessions?accessions={acc}&fields=accession,gene_primary&format=tsv"
UNIPROT_BATCH = 100
MIN_NTPM = 1.0
MIN_FRACTION = 0.01
EXPRESSED, NOT_EXPRESSED, UNKNOWN = "EXPRESSED", "NOT_EXPRESSED", "UNKNOWN_EXPRESSION"
ANY_BRAIN = "ANY_BRAIN"
TISSUES = ("basal ganglia", "midbrain", "cerebral cortex", "hypothalamus", "amygdala", "hippocampal formation", "cerebellum")
TARGETS = TISSUES + (ANY_BRAIN,)
BIT = {t: 1 << i for i, t in enumerate(TARGETS)}
ALL = (1 << len(TARGETS)) - 1
ANY_BIT = BIT[ANY_BRAIN]
TESTED_KINDS = ("PROTEIN", "FAMILY", "COMPLEX")
# engine-x-v8 `place_to_tissue`, one store label per place (the registry's text names them in prose)
PLACE_NAMES = {
    "basal ganglia": ("striatum", "dorsal striatum", "caudate nucleus", "putamen", "caudate-putamen", "nucleus accumbens",
                      "core of nucleus accumbens", "shell of nucleus accumbens", "olfactory tubercle", "island of Calleja",
                      "lateral globus pallidus", "medial globus pallidus", "ventral pallidum", "subthalamic nucleus",
                      "collection of basal ganglia"),
    "midbrain": ("substantia nigra", "substantia nigra pars compacta", "substantia nigra pars reticulata",
                 "ventral tegmental area", "midbrain"),
    "cerebral cortex": ("cerebral cortex", "prefrontal cortex", "medial prefrontal cortex", "primary motor cortex",
                        "premotor cortex", "cingulate cortex"),
    "hypothalamus": ("hypothalamus", "lateral hypothalamic area"),
    "amygdala": ("amygdala", "basolateral amygdaloid nuclear complex"),
    "hippocampal formation": ("hippocampal formation", "hippocampus", "CA1 field of hippocampus", "CA2 field of hippocampus",
                              "CA3 field of hippocampus", "CA4 field of hippocampus"),
    "cerebellum": ("cerebellum",),
}
PLACE_CL = {
    "basal ganglia": ("CL:1001474", "CL:4023026", "CL:4023029", "CL:4030052"),
    "midbrain": ("CL:0000700", "CL:4072006", "CL:4072007"),
}
PLACE_PREFIXES_L3 = ("CL:", "pop:")
PLACE_PREFIXES_L4 = ("UBERON:", "proj:")


# ---------------------------------------------------------------- the EXPRESSED test
def expressed(ntpm, tissue):
    """True when nTPM in `tissue` >= MIN_NTPM and >= MIN_FRACTION of the gene's highest nTPM (`ntpm`: tissue -> nTPM)."""
    top = max(ntpm.values()) if ntpm else 0.0
    v = ntpm.get(tissue, 0.0)
    return top > 0 and v >= MIN_NTPM and v >= MIN_FRACTION * top


def gene_status(ntpm, target, brain_tissues):
    """EXPRESSED / NOT_EXPRESSED for a gene with an HPA row (ntpm), UNKNOWN_EXPRESSION without one (None)."""
    if ntpm is None:
        return UNKNOWN
    if target == ANY_BRAIN:
        return EXPRESSED if any(expressed(ntpm, t) for t in brain_tissues) else NOT_EXPRESSED
    return EXPRESSED if expressed(ntpm, target) else NOT_EXPRESSED


def family_status(statuses):
    """Any member EXPRESSED; else UNKNOWN when any member is unknown (or no members); else NOT_EXPRESSED."""
    if EXPRESSED in statuses:
        return EXPRESSED
    return UNKNOWN if (UNKNOWN in statuses or not statuses) else NOT_EXPRESSED


def complex_status(statuses):
    """Any member NOT_EXPRESSED; else UNKNOWN when any member is unknown (or no members); else EXPRESSED."""
    if NOT_EXPRESSED in statuses:
        return NOT_EXPRESSED
    return UNKNOWN if (UNKNOWN in statuses or not statuses) else EXPRESSED


def mask_of(status):
    """The bitmask of targets in which a node passes (EXPRESSED or UNKNOWN_EXPRESSION)."""
    return sum(BIT[t] for t in TARGETS if status.get(t, UNKNOWN) != NOT_EXPRESSED)


# ---------------------------------------------------------------- places
def tissue_of_place(place, label):
    """(tissue, how) for a place id with its store label (module docstring)."""
    for t in TISSUES:
        if place in PLACE_CL.get(t, ()):
            return t, "CELL_CLASS"
    for t in TISSUES:
        if label is not None and label in PLACE_NAMES[t]:
            return t, "NAMED"
    return ANY_BRAIN, "ANY_BRAIN_DEFAULT"


def placed_place(node):
    """The place of a placed node (L3: a var: with a CL:/pop: place; L4: a var: with a UBERON:/proj: place, or a proj:
    node), else None."""
    kind = node_kind(node)
    if kind == "PROJ":
        return node
    if kind != "VAR":
        return None
    p = node_place(node)
    return p if p is not None and p.startswith(PLACE_PREFIXES_L3 + PLACE_PREFIXES_L4) else None


def tested_base(node):
    """The node whose expression a node is tested by (itself, or a state's base), or None when it is exempt."""
    base = node.split("@", 1)[0] if node_kind(node) == "STATE" else node
    return base if node_kind(base) in TESTED_KINDS else None


# ---------------------------------------------------------------- the rule
class ContextRule:
    """engine-x-v8 `rule` over an expression record (expression.json, or a synthetic one in the self-test)."""

    def __init__(self, doc):
        self.doc = doc
        self.masks = {n: mask_of(r["status"]) for n, r in doc["nodes"].items()}
        self.places = {p: r["tissue"] for p, r in doc["places"].items()}
        self.missing_nodes, self.missing_places = set(), set()

    def mask(self, node):
        """Bitmask of targets a tested node passes in; None when the node is exempt (a node missing from the record
        passes everywhere and is counted)."""
        base = tested_base(node)
        if base is None:
            return None
        m = self.masks.get(base)
        if m is None:
            self.missing_nodes.add(base)
            return ALL
        return m

    def tissue(self, node):
        """The target (tissue or ANY_BRAIN) of a placed node; None when the node is not placed."""
        p = placed_place(node)
        if p is None:
            return None
        t = self.places.get(p)
        if t is None:
            self.missing_places.add(p)
            return ANY_BRAIN
        return t

    def bit(self, node):
        t = self.tissue(node)
        return None if t is None else BIT[t]

    def check(self, nodes):
        """The (node, tissue) pairs a node sequence fails on, sorted; [] when the path is kept."""
        fails, pending = set(), []
        for n in nodes:
            t = self.tissue(n)
            if t is not None:
                fails |= {(p, t) for p in pending if not self.mask(p) & BIT[t]}
                pending = []
            if self.mask(n) is not None:
                pending.append(n)
        fails |= {(p, ANY_BRAIN) for p in pending if not self.mask(p) & ANY_BIT}
        return sorted(fails)

    def step(self, pend, node):
        """(next pending mask, True) after the path reaches `node` with pending mask `pend`; (None, False) when the
        step fails the rule. The search keeps the mask in its product state (search8)."""
        b = self.bit(node)
        if b is not None:
            if not pend & b:
                return None, False
            pend = ALL
        m = self.mask(node)
        if m is not None:
            pend &= m
        return pend, True

    @staticmethod
    def at_end(pend):
        """True when a path that ends with pending mask `pend` passes (ANY_BRAIN)."""
        return bool(pend & ANY_BIT)


def load_rule(path=None):
    path = path or os.path.join(MM, "runs", RUN, "expression.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return ContextRule(json.load(f))


# ---------------------------------------------------------------- the HPA file and the licence page
def read_hpa(path=HPA_ZIP):
    """(gene name -> {tissue: nTPM}, gene name -> number of HPA genes with it, facts about the file)."""
    with open(path, "rb") as f:
        data = f.read()
    z = zipfile.ZipFile(io.BytesIO(data))
    names = z.namelist()
    r = csv.reader(io.TextIOWrapper(z.open(names[0]), encoding="utf-8"), delimiter="\t")
    header = next(r)
    by_gene, genes_of, tissues, rows = collections.defaultdict(dict), collections.defaultdict(set), set(), 0
    for gene, name, tissue, ntpm in r:
        rows += 1
        tissues.add(tissue)
        genes_of[name].add(gene)
        by_gene[(name, gene)][tissue] = float(ntpm)
    ntpm_of, n_genes = {}, {}
    for name, genes in genes_of.items():
        n_genes[name] = len(genes)
        if len(genes) == 1:
            ntpm_of[name] = by_gene[(name, next(iter(genes)))]
    facts = {"url": HPA_URL, "file": os.path.basename(path), "member": names[0], "columns": header,
             "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "rows": rows, "tissues": len(tissues),
             "gene_names": len(genes_of), "gene_names_ambiguous": sum(1 for v in genes_of.values() if len(v) > 1),
             "last_modified": last_modified(), "tissue_names": sorted(tissues)}
    return ntpm_of, n_genes, facts


def last_modified(path=HPA_HEADERS):
    if not os.path.exists(path):
        return None
    for line in open(path, encoding="latin-1"):
        if line.lower().startswith("last-modified:"):
            return line.split(":", 1)[1].strip()
    return None


def licence_read(path=LICENCE_HTML):
    """The licence sentence of HPA's licence page as cached at T0, with the page's sha256."""
    if not os.path.exists(path):
        return {"page": LICENCE_URL, "read": False}
    raw = open(path, "rb").read()
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))
    m = re.search(r"The Human Protein Atlas is licensed under (the )?(.+?) for all copyrightable parts of our database", text)
    return {"page": LICENCE_URL, "read": True, "page_sha256": hashlib.sha256(raw).hexdigest(), "read_at": "T0, 2026-10-09 UTC",
            "licence": m.group(2).strip() if m else None,
            "statement": (m.group(0) + ".") if m else None,
            "third_party_note": "the page lists third-party sources with their own terms (GTEx: user terms)",
            "registry_says": "CC BY-SA 3.0 (licences-v4.json); the page reads otherwise (brief correction C2)",
            "kept": "per-node EXPRESSED / NOT_EXPRESSED / UNKNOWN_EXPRESSION flags and the file's sha256; no nTPM value"}


# ---------------------------------------------------------------- the nodes the rule touches
def store_nodes(mm=MM, r3="store/r3e"):
    """(node ids, entities): every subject and object of store v3 plus r3, each var:'s entity, and each family's or
    complex's members (the entities as load_inputs2 reads them: store v3 first)."""
    ents = {}
    for p in (os.path.join(mm, "store", "v3", "entities.jsonl"), os.path.join(mm, r3, "entities.jsonl")):
        for e in read_jsonl(p):
            ents.setdefault(e["id"], e)
    nodes = set()
    for p in (os.path.join(mm, "store", "v3", "statements-b.jsonl.gz"), os.path.join(mm, r3, "statements-b.jsonl")):
        for rec in read_jsonl(p):
            for side in ("subject", "object"):
                nid = (rec.get(side) or {}).get("id")
                if isinstance(nid, str):
                    nodes.add(nid)
    for n in list(nodes):
        vp = var_parts(n)
        if vp:
            nodes.add(vp[0])
    for e in ents.values():
        if node_kind(e["id"]) in ("FAMILY", "COMPLEX"):
            nodes.add(e["id"])
            nodes.update(e.get("members") or ())
    return nodes, ents


def tested_nodes(nodes, ents):
    """(tested base nodes, uniprot ids needing a symbol): proteins, families and complexes (states by base), with every
    family's and complex's members."""
    tested = {b for b in (tested_base(n) for n in nodes) if b is not None}
    for n in list(tested):
        if node_kind(n) in ("FAMILY", "COMPLEX"):
            tested.update((ents.get(n) or {}).get("members") or ())
    proteins = sorted(n for n in tested if node_kind(n) == "PROTEIN")
    return sorted(tested), proteins


def places_of(nodes, ents=None):
    """Every place a placed node can have: var: places and proj: nodes, bare CL:/pop:/UBERON:/proj: ends (the graph reads
    them as the place's activity, var:<place>|<place>|activity), and the store's regions and cell populations."""
    out = {p for p in (placed_place(n) for n in nodes) if p is not None}
    out |= {n for n in nodes if n.startswith(PLACE_PREFIXES_L3 + PLACE_PREFIXES_L4)}
    out |= {e for e, r in (ents or {}).items() if r.get("kind") in ("REGION", "CELL_POPULATION")}
    return sorted(out)


# ---------------------------------------------------------------- UniProt gene names (network profile P5Q)
def _net():
    for p in (os.path.join(MM, "tools"), os.path.join(MM, "tools", "panel")):
        if p not in sys.path:
            sys.path.append(p)
    import net  # noqa: E402
    import net_p5q  # noqa: E402
    net_p5q.install()
    return net


def uniprot_urls(accessions):
    accs = sorted(a.split(":", 1)[1] for a in accessions)
    return [UNIPROT_URL.format(acc=urllib.parse.quote(",".join(accs[i:i + UNIPROT_BATCH]), safe=","))
            for i in range(0, len(accs), UNIPROT_BATCH)]


def parse_uniprot_tsv(body):
    """accession -> primary gene name (first name when UniProt lists several)."""
    out = {}
    lines = body.splitlines()
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0]:
            g = parts[1].split(";")[0].strip()
            out["uniprot:" + parts[0]] = g or None
    return out


def uniprot_names(accessions, offline=True):
    """(uniprot id -> gene name or None, facts): one cached batch request per UNIPROT_BATCH accessions."""
    net = _net()
    if offline:
        net.set_offline(True)
    names, facts = {}, collections.Counter()
    for url in uniprot_urls(accessions):
        try:
            rec = net.get(url)
        except net.CacheMiss:
            facts["batches_missing"] += 1
            continue
        if rec.get("status") != 200:
            facts["batches_failed"] += 1
            continue
        facts["batches_ok"] += 1
        names.update(parse_uniprot_tsv(rec["body"]))
    for a in accessions:
        names.setdefault(a, None)
    return names, dict(sorted(facts.items()))


def need_uniprot(proteins, ents, hpa_names):
    """uniprot ids whose store label is missing or is not an HPA Gene name."""
    return sorted(p for p in proteins if (ents.get(p) or {}).get("label") not in hpa_names)


# ---------------------------------------------------------------- the record
def build_doc(ntpm_of, n_genes, facts, nodes, ents, uni_names, uni_facts, licence, brain_tissues):
    tested, proteins = tested_nodes(nodes, ents)
    gene = {}  # uniprot id -> (symbol, via, ntpm or None)
    for p in proteins:
        label = (ents.get(p) or {}).get("label")
        u = uni_names.get(p)
        if label in ntpm_of:
            gene[p] = (label, "STORE_LABEL", ntpm_of[label])
        elif u in ntpm_of:
            gene[p] = (u, "UNIPROT", ntpm_of[u])
        elif label in n_genes or u in n_genes:
            gene[p] = (label if label in n_genes else u, "HPA_AMBIGUOUS", None)
        else:
            gene[p] = (label or u, "NO_HPA_ROW", None)
    status = {}
    for p in proteins:
        status[p] = {t: gene_status(gene[p][2], t, brain_tissues) for t in TARGETS}
    out = {}
    for n in tested:
        kind = node_kind(n)
        if kind == "PROTEIN":
            sym, via, _ = gene[n]
            out[n] = {"kind": kind, "symbol": sym, "via": via, "status": status[n]}
            continue
        members = sorted(set((ents.get(n) or {}).get("members") or ()))
        agg = family_status if kind == "FAMILY" else complex_status
        out[n] = {"kind": kind, "members": len(members), "symbol": None, "via": "MEMBERS",
                  "status": {t: agg([status[m][t] for m in members if m in status]) for t in TARGETS}}
    places = {}
    for p in places_of(nodes, ents):
        label = (ents.get(p) or {}).get("label")
        t, how = tissue_of_place(p, label)
        places[p] = {"label": label, "tissue": t, "how": how}
    by_status = collections.defaultdict(collections.Counter)
    for r in out.values():
        for t, s in r["status"].items():
            by_status[t][s] += 1
    return {
        "label": LABEL, "schema": SCHEMA, "registry": REG_V8,
        "rule": "registry/engine-x-v8.json context_rule.expressed: a gene is EXPRESSED in a tissue when its nTPM there is at least "
                "MIN_NTPM and at least MIN_FRACTION of its highest nTPM in any tissue (no nTPM value is kept here)",
        "thresholds": {"min_ntpm": MIN_NTPM, "min_fraction_of_highest": MIN_FRACTION},
        "targets": list(TARGETS), "brain_tissues": list(brain_tissues),
        "source": {k: v for k, v in facts.items() if k != "tissue_names"}, "source_tissues": facts["tissue_names"],
        "licence": licence,
        "gene_mapping": {"proteins": len(proteins),
                         "by_via": dict(sorted(collections.Counter(g[1] for g in gene.values()).items())),
                         "uniprot_queried": len(uni_names), "uniprot_batches": uni_facts},
        "counts": {"tested_nodes": len(out), "by_kind": dict(sorted(collections.Counter(r["kind"] for r in out.values()).items())),
                   "by_target_status": {t: dict(sorted(by_status[t].items())) for t in TARGETS},
                   "places": len(places), "places_by_tissue": dict(sorted(collections.Counter(r["tissue"] for r in places.values()).items())),
                   "places_by_how": dict(sorted(collections.Counter(r["how"] for r in places.values()).items()))},
        "places": places, "nodes": out,
    }


def build(offline=True, mm=MM):
    ntpm_of, n_genes, facts = read_hpa()
    nodes, ents = store_nodes(mm)
    _tested, proteins = tested_nodes(nodes, ents)
    need = need_uniprot(proteins, ents, n_genes)
    uni_names, uni_facts = uniprot_names(need, offline=offline)
    brain = tuple(load_registry(REG_V8)["context_rule"]["brain_tissues"])
    return dumps_doc(build_doc(ntpm_of, n_genes, facts, nodes, ents, uni_names, uni_facts, licence_read(), brain))


def out_path(mm=MM):
    return os.path.join(mm, "runs", RUN, "expression.json")


def main(argv):
    cmd = argv[0] if argv else ""
    if cmd not in ("fetch", "build", "--check"):
        print(__doc__)
        return 2
    if not os.path.exists(HPA_ZIP):
        print("BLOCKED: the HPA file is not in MM/work/cache/hpa/")
        return 3
    text = build(offline=(cmd != "fetch"))
    path = out_path()
    if cmd == "--check":
        cur = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        print("expression --check: " + ("identical" if cur == text else "STALE"))
        return 0 if cur == text else 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    doc = json.loads(text)
    print("expression.json", len(text.encode("utf-8")), "bytes; sha256", hashlib.sha256(text.encode("utf-8")).hexdigest()[:16])
    print("source", json.dumps({k: doc["source"][k] for k in ("sha256", "bytes", "rows", "tissues", "last_modified")}, sort_keys=True))
    print("licence", doc["licence"].get("licence"))
    print("gene mapping", json.dumps(doc["gene_mapping"], sort_keys=True))
    print("counts", json.dumps({k: v for k, v in doc["counts"].items()}, sort_keys=True))
    return 0


__all__ = ["ALL", "ANY_BIT", "ANY_BRAIN", "BIT", "ContextRule", "EXPRESSED", "NOT_EXPRESSED", "TARGETS", "TISSUES",
           "UNKNOWN", "complex_status", "expressed", "family_status", "gene_status", "load_rule", "mask_of", "placed_place",
           "tested_base", "tissue_of_place"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
