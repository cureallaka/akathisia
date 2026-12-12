"""Open-access full-text sentences (HANDOFF-2026-10-06 P3; registry/va-v4.json `rendering.text_slot` kind 2).
No model call.

For an item whose curator sentence names neither entity pair (text-slot kind 1 fails):
- PMC id: from the item's PubMed record, PubmedData/ArticleIdList/ArticleId[@IdType="pmc"] (never an id from a
  reference list); records come from POST efetch db=pubmed, at most 200 PMIDs per request, sorted batches;
- article: POST efetch db=pmc, at most 100 PMCIDs per request, sorted batches; the open-access body is the
  article's <body>. A <body> missing (not in the open-access set) or empty: no sentence (kind 3);
- text: every <p> inside <body> without a <p> ancestor, in document order, its text joined as written, white
  space collapsed; each paragraph is split on its own;
- splitter: break after '. ', '? ' or '! ' followed by an upper-case letter, except inside parentheses (depth of
  '(' minus ')', never below 0, counted from the paragraph's start);
- selection: the first 3 sentences, in document order, that name both entities (the caller's predicate: some
  registered name passing the guard); a sentence that matches the firewall term list (mmlib.Firewall, F2) is
  never kept and is counted. None: kind 3, the abstract.
The text stays in work/ (gitignored); callers record only the kind and the sentence count.
Requests: eutils.ncbi.nlm.nih.gov through net (profile P2D), cached.
"""
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402

EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
TOOL = "akathisia-research-program"
PUBMED_BATCH = 200
PMC_BATCH = 100
KEEP = 3
WS = re.compile(r"\s+")


# ---------------------------------------------------------------- PubMed records -> PMC ids
def norm_pmcid(x):
    s = str(x or "").strip().upper()
    s = s[3:] if s.startswith("PMC") else s
    return "PMC" + s if s.isdigit() else None


def parse_pubmed_pmcids(xml_text):
    """pmid -> PMCID or None, for every PubmedArticle in an efetch db=pubmed response."""
    out = {}
    root = ET.fromstring(xml_text.encode("utf-8"))
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext("MedlineCitation/PMID")
        if not pmid:
            continue
        pmc = None
        for aid in art.findall("PubmedData/ArticleIdList/ArticleId"):
            if (aid.get("IdType") or "").lower() == "pmc":
                pmc = norm_pmcid(aid.text)
                if pmc:
                    break
        out[pmid.strip()] = pmc
    return out


def pubmed_body(pmids):
    return urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "tool": TOOL, "id": ",".join(pmids)})


def pmc_ids(pmids, stats):
    """pmid -> PMCID or None for every PMID of an answered batch; failed batches leave their PMIDs out and are
    counted in stats (rule 4)."""
    ids = sorted({str(p) for p in pmids if str(p).isdigit()}, key=int)
    out = {}
    for i in range(0, len(ids), PUBMED_BATCH):
        chunk = ids[i:i + PUBMED_BATCH]
        try:
            rec = net.post(EFETCH, pubmed_body(chunk))
        except net.CapReached:
            stats["pubmed_cap_reached"] = stats.get("pubmed_cap_reached", 0) + len(ids) - i
            break
        try:
            if rec["status"] != 200:
                raise ValueError("HTTP " + str(rec["status"]))
            got = parse_pubmed_pmcids(rec["body"])
        except (ValueError, ET.ParseError):
            stats["pubmed_failed_batches"] = stats.get("pubmed_failed_batches", 0) + 1
            continue
        for p in chunk:
            out[p] = got.get(p)  # an answered batch without the PMID: no PMC id
    return out


# ---------------------------------------------------------------- PMC bodies -> paragraphs
def pmc_body_request(pmcids):
    return urllib.parse.urlencode({"db": "pmc", "id": ",".join(p[3:] for p in pmcids), "retmode": "xml", "tool": TOOL})


def paragraphs(body_el):
    """Text of every <p> under <body> without a <p> ancestor, in document order (white space collapsed)."""
    out = []

    def walk(el):
        for ch in el:
            if not isinstance(ch.tag, str):
                continue
            if ch.tag == "p":
                t = WS.sub(" ", "".join(ch.itertext())).strip()
                if t:
                    out.append(t)
            else:
                walk(ch)

    walk(body_el)
    return out


def parse_pmc_paragraphs(xml_text):
    """PMCID -> [paragraphs] or None (no or empty <body>) for every <article> in an efetch db=pmc response."""
    out = {}
    try:
        root = ET.fromstring(xml_text.encode("utf-8"))
    except ET.ParseError:
        return out
    arts = [root] if root.tag == "article" else list(root.iter("article"))
    for a in arts:
        pid = None
        front = a.find("front")
        for aid in (front if front is not None else a).iter("article-id"):
            if aid.get("pub-id-type") in ("pmc", "pmcid"):
                pid = norm_pmcid(aid.text)
                if pid:
                    break
        if not pid:
            continue
        body = a.find("body")
        paras = paragraphs(body) if body is not None else []
        out[pid] = paras or None
    return out


def pmc_paragraphs(pmcids, stats):
    """PMCID -> [paragraphs] or None for every requested PMCID (absent from the answer: None)."""
    ids = sorted({p for p in pmcids if p}, key=lambda p: int(p[3:]))
    out = {}
    for i in range(0, len(ids), PMC_BATCH):
        chunk = ids[i:i + PMC_BATCH]
        try:
            rec = net.post(EFETCH, pmc_body_request(chunk))
        except net.CapReached:
            stats["pmc_cap_reached"] = stats.get("pmc_cap_reached", 0) + len(ids) - i
            break
        if rec["status"] != 200:
            stats["pmc_failed_batches"] = stats.get("pmc_failed_batches", 0) + 1
            continue
        got = parse_pmc_paragraphs(rec["body"])
        for p in chunk:
            out[p] = got.get(p)
    return out


# ---------------------------------------------------------------- sentences
def split_sentences(paragraph):
    """P3's splitter on one paragraph (module docstring)."""
    t = WS.sub(" ", paragraph or "").strip()
    out, start, depth = [], 0, 0
    for i, ch in enumerate(t):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch in ".?!" and depth == 0 and i + 2 < len(t) and t[i + 1] == " " and t[i + 2].isupper():
            s = t[start:i + 1].strip()
            if s:
                out.append(s)
            start = i + 2
    s = t[start:].strip()
    if s:
        out.append(s)
    return out


def select(paras, names_both, firewall_hits, keep=KEEP):
    """(the first `keep` sentences naming both entities, in document order; sentences dropped by the firewall)."""
    kept, fw = [], 0
    for para in paras or []:
        for s in split_sentences(para):
            if not names_both(s):
                continue
            if firewall_hits(s):
                fw += 1
                continue
            kept.append(s)
            if len(kept) == keep:
                return kept, fw
    return kept, fw
