#!/usr/bin/env python3
"""aggregate.py — akagen stage 3: merge strict-extraction claims across runs
and extractors into a consensus table. Deterministic; no LLM in this stage.

  python pipeline/aggregate.py --run runs/<ts>_pilot

Outputs (into the run dir):
  consensus.json  { meta, clusters[], symptoms[], summary }
Rules honored here: run-agreement is a MODEL-CONSISTENCY axis only (AGENTS.md
rule 5); singleton claims stay visible; direction conflicts are flagged, never
averaged away; citations stay exactly as the extractor reported them.
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

WING = Path(__file__).resolve().parents[1]
STOP = set("the a an of in and or to with via for on by through under over into from at as is are be that this it its their per than then when while".split())

DESCRIPTORS = [
    ("inner_restlessness", "inner restlessness/agitation"),
    ("sleep", "sleep disruption"),
    ("appetite_gi", "appetite/GI disturbances"),
    ("terror_panic", "terror/fear/panic"),
    ("muscle_tension_pain", "muscle tension/pain"),
    ("burning_electric", "burning/electric/vibration sensations"),
    ("pacing_motor", "pacing/motor movement"),
    ("suicidality", "suicidality"),
    ("depression_anhedonia", "depression/anhedonia"),
    ("cognitive", "cognitive impairment"),
]
CORE = "core syndrome"


def norm_label(s):
    s = (s or "").strip().lower()
    s = re.sub(r"[_/]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s


def match_descriptors(text):
    t = norm_label(text)
    hits = []
    for did, label in DESCRIPTORS:
        words = [w for w in norm_label(label).split() if len(w) > 3]
        if any(w in t for w in words):
            hits.append(did)
    if "core" in t or "syndrome" in t or ("akathisia" in t and len(t) < 40):
        hits.append("core")
    return hits


def tokens(name):
    out = set()
    for w in re.findall(r"[a-z0-9]+", name.lower()):
        if w in STOP or len(w) <= 2:
            continue
        if len(w) > 4 and w.endswith("s"):
            w = w[:-1]
        out.add(w)
    return out


def jac(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def load_claims(run_dir, exclude_salvaged=True):
    """Load claims/*.json. With exclude_salvaged (default), a claim FILE with
    recorded evidence of a bad extraction terminal state (finish_reason present
    and != "stop", or salvaged_from_reasoning true) is excluded from consensus
    and reported (handoff T1, 2026-09-23). A file with NO finish_reason field
    at all (legacy pilot-era files predate it) is NOT treated as bad on no
    evidence: it is kept and counted in meta.salvaged_exclusion.
    unknown_termination — excluding it would rewrite the pilot beyond the
    salvaged-run sensitivity this rule measures. The global variant counter
    still advances over excluded files, so the normalized.json alignment (by
    global variant index over sorted files) is unaffected by exclusions."""
    claims = []
    excluded = []
    unknown_termination = []
    per_source = collections.Counter()
    gord = 0
    for p in sorted((run_dir / "claims").glob("*.json")):
        payload = json.loads(p.read_text(encoding="utf-8-sig"))
        label = payload["label"]
        has_fr = "finish_reason" in payload
        fr = payload.get("finish_reason")
        salv = bool(payload.get("salvaged_from_reasoning"))
        n_file = len(payload.get("claims") or [])
        bad = (fr is not None and fr != "stop") or salv
        if exclude_salvaged and bad:
            reasons = []
            if fr is not None and fr != "stop":
                reasons.append("finish_reason=%s" % fr)
            if salv:
                reasons.append("salvaged_from_reasoning=true")
            excluded.append({
                "label": label,
                "file": p.name,
                "finish_reason": fr,
                "salvaged_from_reasoning": salv,
                "n_claims_excluded": n_file,
                "reason": "; ".join(reasons),
            })
            gord += n_file  # keep alignment with normalize.mjs enumeration
            per_source[label] += n_file
            continue
        if not has_fr and not salv:
            unknown_termination.append(label)
        run_id, extractor = label.rsplit("_", 1)
        for c in payload["claims"]:
            c["_run"] = run_id
            c["_extractor"] = extractor
            c["_source"] = label
            c["_ord"] = per_source[label]
            c["_gord"] = gord
            per_source[label] += 1
            gord += 1
            claims.append(c)
    # canonical names from the stage-2.5 normalizer, if present: same mechanism
    # phrased differently across runs collapses to one name before clustering.
    # Alignment is by GLOBAL variant index (sorted files, claim order), which is
    # exactly the order normalize.mjs enumerated.
    norm_path = run_dir / "normalized.json"
    if norm_path.exists():
        ndoc = json.loads(norm_path.read_text(encoding="utf-8-sig"))
        amap = {}
        for a in ndoc["assignments"]:
            try:
                amap[int(a["i"])] = (a.get("canonical") or "").strip()
            except (TypeError, ValueError):
                continue
        for c in claims:
            canon = amap.get(c["_gord"], "")  # 0-based both sides (off-by-one fixed 2026-09-21, U34)
            if canon:
                c["_variant_name"] = c.get("name")
                c["name"] = canon
    # stage-2.5b consolidation: merge only the clearly-duplicate canonical
    # entries the consolidator flagged (guardrails in prompts/consolidate_v1.md)
    cons_path = run_dir / "consolidated.json"
    if cons_path.exists():
        cdoc = json.loads(cons_path.read_text(encoding="utf-8-sig"))
        names = {c.get("name") for c in claims}
        merge = {}
        for m in cdoc.get("merges", []):
            if m.get("id") in names and m.get("merge_into") in names and m["id"] != m["merge_into"]:
                merge[m["id"]] = m["merge_into"]
        for c in claims:
            n, seen = c.get("name"), 0
            while n in merge and seen < 5:
                n = merge[n]
                seen += 1
            if n != c.get("name"):
                c["_pre_consolidation_name"] = c.get("name")
                c["name"] = n
    return claims, excluded, unknown_termination


def cluster(claims):
    """Greedy union-find over token-set Jaccard of mechanism names."""
    items = []
    for i, c in enumerate(claims):
        name = (c.get("name") or "").strip()
        toks = tokens(name)
        items.append((i, name, toks))
    parent = list(range(len(claims)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for i in range(len(items)):
        _, _, t1 = items[i]
        for j in range(i + 1, len(items)):
            _, _, t2 = items[j]
            if jac(t1, t2) >= 0.6:
                union(i, j)
    groups = collections.defaultdict(list)
    for i, name, toks in items:
        groups[find(i)].append(i)
    return list(groups.values())


def surface_name(members, claims):
    """Most frequent name variant, tie-broken by shortest."""
    counts = collections.Counter((claims[i].get("name") or "").strip() for i in members)
    names = [n for n, _ in counts.most_common()]
    names.sort(key=lambda n: (-counts[n], len(n)))
    return names[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--include-salvaged", action="store_true",
                    help="legacy behaviour: keep claim files with finish_reason != 'stop' "
                         "or salvaged_from_reasoning=true (default: exclude them, list in meta.excluded)")
    args = ap.parse_args()
    run_dir = WING / args.run
    if not (run_dir / "claims").exists():
        sys.exit("no claims dir in " + str(run_dir))

    claims, excluded, unknown_termination = load_claims(run_dir, exclude_salvaged=not args.include_salvaged)
    if not claims:
        sys.exit("no claims extracted")
    runs_seen = sorted({c["_run"] for c in claims})
    extractors = sorted({c["_extractor"] for c in claims})
    n_runs = len(runs_seen)

    groups = cluster(claims)
    clusters = []
    for members in groups:
        cs = [claims[i] for i in members]
        name = surface_name(members, claims)
        slug = slugify(name)
        runs = sorted({c["_run"] for c in cs})
        extractors_hit = sorted({c["_extractor"] for c in cs})
        both_extractor_runs = sorted({c["_run"] for c in cs
                                      if len({x["_extractor"] for x in cs if x["_run"] == c["_run"]}) >= 2})
        # direction per run: modal direction among that run's claim variants
        dir_by_run = {}
        for r in runs:
            dirs = [c["direction"] for c in cs if c["_run"] == r]
            top, n = collections.Counter(dirs).most_common(1)[0]
            if n > len(dirs) / 2:
                dir_by_run[r] = top
        distinct_dirs = sorted(set(dir_by_run.values()))
        direction = dir_by_run and collections.Counter(dir_by_run.values()).most_common(1)[0][0]
        direction_conflict = len(distinct_dirs) > 1
        # system per run (modal), same logic
        sys_by_run = {}
        for r in runs:
            sysd = [c["system"] for c in cs if c["_run"] == r]
            top, n = collections.Counter(sysd).most_common(1)[0]
            if n > len(sysd) / 2:
                sys_by_run[r] = top
        system = sys_by_run and collections.Counter(sys_by_run.values()).most_common(1)[0][0] or "other"
        explains = set()
        for c in cs:
            for e in c.get("explains") or []:
                for did in match_descriptors(e):
                    explains.add(did)
        whys = []
        for src in sorted({c["_source"] for c in cs}):
            w = next((c["why_verbatim"] for c in cs
                      if c["_source"] == src and c.get("why_verbatim")), None)
            if w:
                whys.append({"source": src, "text": w})
        cits = []
        seen = set()
        for c in cs:
            for k in c.get("key_evidence") or []:
                key = norm_label(k)[:80]
                if key and key not in seen:
                    seen.add(key)
                    cits.append({"text": k, "sources": [c["_source"]]})
        anchored = any(re.search(r"\d{4}", x["text"]) and "inference" not in norm_label(x["text"]) for x in cits)
        target = next((c.get("target") for c in cs if c.get("target")), None)
        test = next((c.get("test") for c in cs if c.get("test")), None)
        n = len(runs)
        tier = ("UNANIMOUS" if n == n_runs else "STRONG" if n >= n_runs - 1
                else "MAJORITY" if n >= 3 else "SPLIT" if n == 2 else "SINGLETON")
        clusters.append({
            "id": slug, "name": name, "slug": slug,
            "system": system or "other",
            "target": target,
            "runs": runs, "n_runs": n, "tier": tier,
            "n_claim_variants": len(cs),
            "extractors": extractors_hit,
            "extractor_confirmed_runs": both_extractor_runs,
            "directions": dir_by_run, "direction": direction,
            "direction_conflict": direction_conflict,
            "intervention_directions": sorted({c["intervention_direction"] for c in cs}),
            "explains": sorted(explains),
            "why_quotes": whys[:6],
            "citations": cits[:10],
            "literature_anchored": anchored,
            "test": test,
        })
    clusters.sort(key=lambda c: (-c["n_runs"], c["name"]))

    symptoms = []
    for did, label in DESCRIPTORS + [("core", CORE)]:
        hits = [c for c in clusters if did in c["explains"]]
        symptoms.append({
            "id": did, "label": label,
            "mechanisms": [{"id": c["id"], "name": c["name"], "tier": c["tier"],
                            "n_runs": c["n_runs"], "system": c["system"],
                            "direction": c["direction"],
                            "direction_conflict": c["direction_conflict"]} for c in hits],
        })

    summary = {
        "runs": runs_seen, "n_runs": n_runs, "extractors": extractors,
        "claim_variants": len(claims),
        "clusters": len(clusters),
        "tiers": dict(collections.Counter(c["tier"] for c in clusters)),
        "direction_conflicts": sum(1 for c in clusters if c["direction_conflict"]),
        "literature_anchored": sum(1 for c in clusters if c["literature_anchored"]),
        "extractor_confirmed": sum(1 for c in clusters if c["extractor_confirmed_runs"]),
    }
    out = {
        "meta": {
            "wing": "akagen", "artifact": "consensus/1.0.0",
            "generated_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "lane": "HYPOTHESIS WING - model-consensus map, not evidence, not treatment guidance. Run agreement = model consistency axis only (AGENTS.md 5).",
            "consensus_definition": "tier counts DISTINCT RUNS mentioning a mechanism cluster (extractor-merged). UNANIMOUS=all runs, STRONG=all but one, MAJORITY>=3, SPLIT=2, SINGLETON=1.",
            "salvaged_exclusion": {
                "policy": "claim files with a recorded non-'stop' finish_reason or salvaged_from_reasoning=true are excluded by default; files with no finish_reason field (legacy, predates the field) are kept and counted as unknown_termination; --include-salvaged restores the legacy merge; global variant numbering still advances over excluded files so normalized.json alignment is unchanged",
                "include_salvaged": bool(args.include_salvaged),
                "excluded": excluded,
                "unknown_termination": unknown_termination,
            },
        },
        "summary": summary,
        "clusters": clusters,
        "symptoms": symptoms,
    }
    (run_dir / "consensus.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("wrote", run_dir / "consensus.json")


if __name__ == "__main__":
    main()
