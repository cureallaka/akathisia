"""US drug labels from openFDA (box H1, ticked by the maintainer's instruction of 2026-10-05; HANDOFF-2026-10-04 P11.3).

    py -B discovery/mechmap/tools/panel/labels.py sources          # registry/label-sources-v1.jsonl (engagement drugs)
    py -B discovery/mechmap/tools/panel/labels.py build-incidence  # label items for the MIXED new drugs (amendment file)

Host: api.fda.gov (drug/label endpoint) only, >= 1.1 s between requests and at most 300 requests per run day
(COMMON RULES rule 4); every response cached under work/cache/http/ by sha256(URL), the shape pubmed.py uses.
Label choice, fixed before any label was fetched: search openfda.generic_name for the drug's label; keep labels whose
openfda.generic_name list has exactly one name, equal to the drug's label or to it plus one salt word
(e.g. "hydrochloride"; esters and long-acting forms such as decanoate, pamoate or lauroxil are different generics); prefer product_type HUMAN
PRESCRIPTION DRUG, then the latest effective_time, then the smallest set_id. A drug with no such label has no
US label line. Label text is kept only in the gitignored work/ (items and cache); tracked lines carry ids and hashes.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402

FDA = "https://api.fda.gov/drug/label.json?"
SOURCES = os.path.join(pm.REG, "label-sources-v1.jsonl")
DRUGS = os.path.join(pm.RUNS, "engagement", "drugs.json")
SALT_WORDS = {"hydrochloride", "hcl", "dihydrochloride", "hydrobromide", "sulfate", "sulphate", "mesylate", "maleate", "fumarate",
              "tartrate", "citrate", "succinate", "acetate", "phosphate", "sodium", "potassium", "calcium", "besylate", "tosylate",
              "lactate", "oxalate", "bromide", "chloride", "dimesylate", "napsylate", "monohydrate",
              "hemifumarate", "bitartrate", "magnesium"}
STATS = {"live": 0, "cached": 0}
_last = [0.0]


def get(url):
    if not url.startswith(FDA):
        raise ValueError("labels.py calls api.fda.gov/drug/label.json only")
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    path = os.path.join(pm.CACHE, key[:2], key + ".json")
    if os.path.exists(path):
        STATS["cached"] += 1
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    if STATS["live"] >= 300:
        raise pm.ToolFailure("openFDA daily request budget (300) reached")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rec = None
    for i in range(4):
        wait = _last[0] + 1.1 - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        STATS["live"] += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "akathisia-research-program/0.1", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                rec = {"url": url, "status": r.status, "body": r.read().decode("utf-8")}
        except urllib.error.HTTPError as e:
            rec = {"url": url, "status": e.code, "body": e.read().decode("utf-8", "replace")}
        except Exception as e:  # network
            rec = {"url": url, "status": 0, "body": str(e)}
        if rec["status"] and rec["status"] < 500 and rec["status"] != 429:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(rec, f)
            return rec
        time.sleep(min(8, 1.5 * 2 ** i))
    raise pm.ToolFailure(f"openFDA HTTP {rec['status']} after 4 tries")


def search(name):
    """All label records whose openfda.generic_name matches the name (openFDA 404 = no match)."""
    q = 'openfda.generic_name:"' + name.replace('"', "") + '"'
    rec = get(FDA + urllib.parse.urlencode({"search": q, "limit": "100"}))
    if rec["status"] == 404:
        return []
    if rec["status"] != 200:
        raise pm.ToolFailure(f"openFDA HTTP {rec['status']} for {name}")
    return json.loads(rec["body"]).get("results", [])


def norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def matches(generic, label):
    g, l = norm(generic), norm(label)
    if g == l:
        return True
    rest = g[len(l):].strip() if g.startswith(l + " ") else None
    return rest is not None and len(rest.split()) == 1 and rest in SALT_WORDS


def choose(label, results):
    cands = []
    for r in results:
        gn = (r.get("openfda") or {}).get("generic_name") or []
        if len(gn) == 1 and matches(gn[0], label):
            cands.append(r)
    if not cands:
        return None, 0
    rx = lambda r: "HUMAN PRESCRIPTION DRUG" in ((r.get("openfda") or {}).get("product_type") or [])
    best = sorted(cands, key=lambda r: (0 if rx(r) else 1, -int(r.get("effective_time") or 0), r.get("set_id") or ""))[0]
    return best, len(cands)


def text_of(rec, field):
    v = rec.get(field) or []
    return "\n".join(v) if isinstance(v, list) else str(v)


def label_for(label):
    res = search(label)
    best, n = choose(label, res)
    return best, n, len(res)


def sources():
    ds = json.load(open(DRUGS, encoding="utf-8"))["drugs"]
    lines, none = [], []
    for d in ds:
        if not d.get("chembl"):
            continue
        best, n, hits = label_for(d["label"])
        if not best:
            none.append(d["chembl"])
            continue
        dosage = text_of(best, "dosage_and_administration")
        lines.append({"chembl": d["chembl"], "label": d["label"], "set_id": best.get("set_id"), "effective_time": best.get("effective_time"),
                      "generic_name": (best.get("openfda") or {}).get("generic_name", [None])[0],
                      "product_type": ((best.get("openfda") or {}).get("product_type") or [None])[0],
                      "dosage_text_sha256": pm.sha256_text(dosage) if dosage.strip() else None, "candidate_labels": n})
    lines.sort(key=lambda x: int(x["chembl"].replace("CHEMBL", "")))
    pm.write_jsonl(SOURCES, lines)
    print(json.dumps({"drugs": len(ds), "with_us_label": len(lines), "without": len(none), "with_dosage_text": sum(1 for x in lines if x["dosage_text_sha256"]),
                      "openfda_live": STATS["live"], "openfda_cached": STATS["cached"]}))


def build_incidence():
    amend = json.load(open(os.path.join(pm.REG, "newdrugs-label-a1.json"), encoding="utf-8"))
    nd = {r["chembl"]: r for r in pm.read_jsonl(os.path.join(pm.REG, "newdrugs-v1.jsonl"))}
    targets = [c for c, r in sorted(nd.items()) if r["verdict"] in amend["applies_to_verdicts"]]
    items, rec = [], {}
    for c in targets:
        best, n, hits = label_for(nd[c]["label"])
        if not best:
            rec[c] = {"label": nd[c]["label"], "us_label": False}
            continue
        ar = text_of(best, "adverse_reactions")
        brand = ((best.get("openfda") or {}).get("brand_name") or [""])[0]
        rec[c] = {"label": nd[c]["label"], "us_label": True, "set_id": best.get("set_id"), "effective_time": best.get("effective_time"),
                  "candidate_labels": n, "adverse_reactions_chars": len(ar), "adverse_reactions_sha256": pm.sha256_text(ar) if ar.strip() else None}
        if not ar.strip():
            continue
        items.append({"item_id": pm.item_id("LI", c, best.get("set_id")), "task": "incidence-check", "group": c, "order": 1, "pmid": None,
                      "set_id": best.get("set_id"), "effective_time": best.get("effective_time"),
                      "title": f"{brand} ({nd[c]['label']}) US prescribing information, adverse reactions section", "abstract": ar,
                      "slots": {"DRUG": nd[c]["label"]}})
    pm.write_jsonl(os.path.join(pm.ITEMS, "label-incidence.jsonl"), items)
    pm.write_json(os.path.join(pm.RUNS, "label-incidence", "retrieval.json"), {
        "schema": "mechmap/p0-label-retrieval/v1", "amendment": "registry/newdrugs-label-a1.json", "rule": __doc__.split("Label choice, ")[1].split(" Label text")[0],
        "drugs": rec})
    print(json.dumps({"targets": len(targets), "with_us_label": sum(1 for r in rec.values() if r["us_label"]), "items": len(items),
                      "openfda_live": STATS["live"], "openfda_cached": STATS["cached"]}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["sources"]:
        sources()
    elif a == ["build-incidence"]:
        build_incidence()
    else:
        sys.exit(__doc__)
