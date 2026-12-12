"""Patent registry check: fetch Google Patents pages and extract what the patent text itself says.

Deterministic, stdlib only. Used for the 2026-10-13 patent refresh (docs/CURATION-LOG.md).
Patent numbers may come from anywhere (a PatSnap answer, an old landscape run); every field
this tool writes comes from the registry page, never from the source that suggested the number.

  python -I tools/patent-registry.py fetch  --list LIST --cache runs/_patent-cache
  python -I tools/patent-registry.py parse  --list LIST --cache runs/_patent-cache --out OUT.json

LIST is a text file, one publication number per line ('#' starts a comment).
Fetch is paced (2.5 s) and stops on the third HTTP 429. Cached pages are never re-fetched;
delete a cache file to refresh it. OUT records the sha256 of every page it parsed.
"""
import argparse, hashlib, html, json, os, re, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

UA = "Mozilla/5.0 (akasynth patent registry check; deterministic, paced)"
AKA = re.compile(r"a[ck]athis", re.I)
PERSIST = re.compile(r"withdraw|rebound|persist|tardive|chronic", re.I)  # the program's priority population
TARGETS = {
    "DBH": re.compile(r"dopamine[\s\-]*(?:beta|β|b|\.beta\.)[\s\-]*hydroxylase|\bD(?:B|β|beta)H\b", re.I),
    "ADCY5": re.compile(r"\bADCY5\b|\bAC5\b|adenyl(?:yl|ate)[\s\-]*cyclase[\s\-]*(?:type[\s\-]*)?(?:5|V)\b", re.I),
}
ISOFORM = re.compile(r"\b(?:ADCY|AC)\d+\b", re.I)


def central_hits(rx, t):
    """Matches of rx that are not items in an isoform enumeration ("ADCY1, ADCY2, ... ADCY10")."""
    n = 0
    for m in rx.finditer(t):
        window = t[max(0, m.start() - 80): m.end() + 80]
        others = {x.upper() for x in ISOFORM.findall(window)} - {m.group(0).upper()}
        if len(others) < 2:
            n += 1
    return n
DEPENDENT = re.compile(r"\b(?:of|to|in|by|with)\s+(?:any\s+(?:one\s+)?of\s+)?claims?\s+\d+|according to (?:any (?:one )?of )?claims?\s+\d+|as claimed in claims?\s+\d+", re.I)


def read_list(path):
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line and line not in out:
            out.append(line)
    return out


def fetch(pns, cache):
    os.makedirs(cache, exist_ok=True)
    throttles = 0
    for pn in pns:
        dest = os.path.join(cache, f"{pn}.html")
        if os.path.exists(dest):
            continue
        url = f"https://patents.google.com/patent/{pn}/en"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
            with open(dest, "wb") as f:
                f.write(body)
            print(f"200 {pn} {len(body)}")
        except urllib.error.HTTPError as e:
            print(f"{e.code} {pn}")
            if e.code == 404:
                open(os.path.join(cache, f"{pn}.404"), "w").close()
            if e.code == 429:
                throttles += 1
                if throttles >= 3:
                    sys.exit("three HTTP 429s: stopping")
                time.sleep(60 * throttles)
        time.sleep(2.5)


class Claims(HTMLParser):
    """Collect claims from <section itemprop="claims">: one record per element carrying num=."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.claims, self.cur = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "num" in a and (tag == "claim" or "claim" in (a.get("class") or "")):
            self.cur = {"num": int(re.sub(r"\D", "", a["num"]) or 0), "text": "", "ref": False}
            self.claims.append(self.cur)
        elif tag == "claim-ref" and self.cur is not None:
            self.cur["ref"] = True

    def handle_data(self, data):
        if self.cur is not None:
            self.cur["text"] += data


def section(doc, name):
    m = re.search(r'<section itemprop="%s"[^>]*>(.*?)</section>' % name, doc, re.S)
    return m.group(1) if m else ""


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def snippets(t, rx, n=3, w=140, near=None):
    out = []
    for m in rx.finditer(t):
        s = t[max(0, m.start() - w): m.end() + w]
        if near and not near.search(s):
            continue
        if not any(s[:60] in o for o in out):
            out.append(("…" if m.start() > w else "") + s + "…")
        if len(out) >= n:
            break
    return out


def parse_one(pn, raw):
    doc = raw.decode("utf-8", "replace")
    meta = lambda name, scheme=None: [html.unescape(v).strip() for v in re.findall(
        r'<meta name="%s" content="([^"]*)"%s' % (re.escape(name), (r' scheme="%s"' % scheme) if scheme else ""), doc)]
    md = section(doc, "metadata")
    span = lambda k, src=md: (re.search(r'itemprop="%s"[^>]*>([^<]*)<' % k, src) or [None, None])[1]
    fam = re.search(r'<section itemprop="family".*', doc, re.S)
    fam = fam.group(0) if fam else ""
    fam_id = (re.search(r"<h2>ID=(\d+)</h2>", fam) or [None, None])[1]
    fam_core = fam.split("<h2>Cited By")[0]
    also = doc.split("<h2>Also Published As</h2>", 1)[1].split("</section>", 1)[0] if "<h2>Also Published As</h2>" in doc else ""
    members = sorted(set(re.findall(r'itemprop="representativePublication">([^<]+)<', fam_core))
                     | set(re.findall(r'itemprop="publicationNumber">([^<]+)<', also)) | {pn})
    p = Claims()
    p.feed(section(doc, "claims"))
    claims = []
    for c in p.claims:
        t = re.sub(r"\s+", " ", c["text"]).strip()
        claims.append({"num": c["num"], "dependent": bool(c["ref"] or DEPENDENT.search(t[:300])), "text": t})
    abstract = text(section(doc, "abstract"))
    desc = text(section(doc, "description"))
    title = (meta("DC.title") or [""])[0]
    aka_claims = [{"num": c["num"], "dependent": c["dependent"], "text": c["text"][:700]} for c in claims if AKA.search(c["text"])]
    targets = {}
    for k, rx in TARGETS.items():
        targets[k] = {
            "title": central_hits(rx, title) > 0,
            "abstract": central_hits(rx, abstract) > 0,
            "independent_claims": [c["num"] for c in claims if not c["dependent"] and central_hits(rx, c["text"])],
            "enumerated_only_claims": [c["num"] for c in claims if rx.search(c["text"]) and not central_hits(rx, c["text"])],
            "any_claims": sum(1 for c in claims if rx.search(c["text"])),
            "description_hits": len(rx.findall(desc)),
        }
    def lang(sec):
        s = section(doc, sec)
        tr = re.search(r'itemprop="translatedLanguage">([^<]+)<', s)
        lg = re.search(r'\blang="([A-Za-z\-]+)"', s)
        return {"lang": lg.group(1) if lg else None, "translated_from": tr.group(1) if tr else None}
    exp = re.search(r'itemprop="ifiExpiration">([^<]+)<', fam_core)
    return {
        "pn": pn,
        "url": f"https://patents.google.com/patent/{pn}/en",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "title": re.sub(r"\s+", " ", title).strip(),
        "assignees": meta("DC.contributor", "assignee"),
        "inventors": meta("DC.contributor", "inventor"),
        "priority_date": span("priorityDate"),
        "filing_date": span("filingDate"),
        "ifi_status": span("ifiStatus"),
        "anticipated_expiration": exp.group(1) if exp else None,
        "family_id": fam_id,
        "family_members": members,
        "text_available": {"abstract": bool(abstract), "description": bool(desc), "claims": len(claims)},
        "claims_text": lang("claims"),
        "description_text": lang("description"),
        "claim1": claims[0]["text"][:500] if claims else None,
        "akathisia": {
            "claims": aka_claims,
            "independent_claim": any(not c["dependent"] for c in aka_claims),
            "abstract_hits": len(AKA.findall(abstract)),
            "description_hits": len(AKA.findall(desc)),
            "description_snippets": snippets(desc, AKA),
            "persistence_snippets": snippets(desc, AKA, near=PERSIST),
        },
        "targets": targets,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "parse"])
    ap.add_argument("--list", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    pns = read_list(a.list)
    if a.cmd == "fetch":
        fetch(pns, a.cache)
        return
    recs, missing = [], []
    for pn in pns:
        f = os.path.join(a.cache, f"{pn}.html")
        if not os.path.exists(f):
            missing.append(pn)
            continue
        recs.append(parse_one(pn, open(f, "rb").read()))
    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": "tools/patent-registry.py",
        "source": "patents.google.com (one page per publication number; sha256 of each page recorded)",
        "note": "Registry-derived only. Nothing here comes from the tool or answer that suggested the number.",
        "missing": missing,
        "records": recs,
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"parsed {len(recs)}, missing {len(missing)} -> {a.out}")


if __name__ == "__main__":
    main()
