#!/usr/bin/env python3
"""Build data/community/ (the public, privacy-gated community dataset) from the
akathisia research program's patient-corpus aggregates.

    python tools/export-community.py [path-to-cureallaka]     (default ../cureallaka)

Standard library only. Reads aggregate files only (counts, never profile text):

    data/processed/aggregates/interventions.json         per-key four-class counts
    data/processed/aggregates/interventions_by_class.json per-family four-class counts
    data/processed/aggregates/analysis1.json             confounded split + blamed causes
    data/processed/aggregates/phenotype_strata.json      four-class per phenotype label
    data/processed/atlas/atlas_v1.json                   removal-direction case series,
                                                         symptom buckets, population totals
    data/processed/user_index.json, reddit/user_index.json  first/last activity month only

It never opens data/raw/. Maintainer ruling 2026-12-11 (recorded in cureallaka
docs/MAINTAINER-DECISION-2026-12-11-community-totals.md): totals only; no number under
10 people; rows ordered by how many people, never by share helped; no quotes.

Suppression: a cell under MIN_CELL becomes null. Within any partition that sums to
a published total, suppression continues (next smallest cell) until the hidden
cells together hold 10 or more people, so no hidden value, and no hidden sum
under 10, can be worked out by subtraction. A whole block (by_type, stopped) whose
total is under 10 becomes null.
"""

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MIN_CELL = 10
SITE_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = SITE_ROOT / "data" / "community"

# --------------------------------------------------------------------------
# Hand-reviewed maps. A key with n >= MIN_CELL that is not mapped here stops
# the export: nothing reaches the site with an unreviewed label or kind.
# --------------------------------------------------------------------------

M, S, N, O = "medicine", "supplement", "non-drug", "other"

TREATMENTS = {
    # medicines (prescription or pharmacy)
    "propranolol": ("Propranolol", M), "diphenhydramine": ("Diphenhydramine", M),
    "mirtazapine": ("Mirtazapine", M), "lorazepam": ("Lorazepam", M),
    "benztropine": ("Benztropine", M), "clonazepam": ("Clonazepam", M),
    "gabapentin": ("Gabapentin", M), "hydroxyzine": ("Hydroxyzine", M),
    "diazepam": ("Diazepam", M), "clonidine": ("Clonidine", M),
    "quetiapine": ("Quetiapine", M), "alprazolam": ("Alprazolam", M),
    "pregabalin": ("Pregabalin", M), "trazodone": ("Trazodone", M),
    "olanzapine": ("Olanzapine", M), "escitalopram": ("Escitalopram", M),
    "cyproheptadine": ("Cyproheptadine", M), "lamotrigine": ("Lamotrigine", M),
    "trihexyphenidyl": ("Trihexyphenidyl", M), "sertraline": ("Sertraline", M),
    "zolpidem": ("Zolpidem", M), "ketamine": ("Ketamine", M),
    "biperiden": ("Biperiden", M), "buspirone": ("Buspirone", M),
    "ropinirole": ("Ropinirole", M), "amphetamine": ("Amphetamine", M),
    "procyclidine": ("Procyclidine", M), "fluoxetine": ("Fluoxetine", M),
    "bupropion": ("Bupropion", M), "naltrexone": ("Naltrexone", M),
    "amantadine": ("Amantadine", M), "guanfacine": ("Guanfacine", M),
    "zopiclone": ("Zopiclone", M), "pramipexole": ("Pramipexole", M),
    "lithium": ("Lithium", M), "acetaminophen": ("Acetaminophen (paracetamol)", M),
    "metoprolol": ("Metoprolol", M), "duloxetine": ("Duloxetine", M),
    "baclofen": ("Baclofen", M), "venlafaxine": ("Venlafaxine", M),
    "amitriptyline": ("Amitriptyline", M), "valbenazine": ("Valbenazine", M),
    "oxycodone": ("Oxycodone", M), "eszopiclone": ("Eszopiclone", M),
    "promethazine": ("Promethazine", M), "doxylamine": ("Doxylamine", M),
    "tizanidine": ("Tizanidine", M), "morphine": ("Morphine", M),
    "buprenorphine": ("Buprenorphine", M), "codeine": ("Codeine", M),
    "paroxetine": ("Paroxetine", M), "citalopram": ("Citalopram", M),
    "aripiprazole": ("Aripiprazole", M), "hydromorphone": ("Hydromorphone", M),
    "famotidine": ("Famotidine", M),
    "benzodiazepine_class": ("A benzodiazepine (not named)", M),
    "beta_blocker_class": ("A beta blocker (not named)", M),
    "antidepressant_class": ("An antidepressant (not named)", M),
    "antihistamine_class": ("An antihistamine (not named)", M),
    "antipsychotic_class": ("An antipsychotic (not named)", M),
    "opioid_class": ("An opioid (not named)", M),
    "ssri_class": ("An SSRI antidepressant (not named)", M),
    # supplements: vitamins, minerals, herbs, amino acids and similar
    "magnesium": ("Magnesium (form not stated)", S), "vitamin b6": ("Vitamin B6", S),
    "magnesium glycinate": ("Magnesium glycinate", S), "melatonin": ("Melatonin", S),
    "l-theanine": ("L-theanine", S), "vitamin d": ("Vitamin D", S),
    "epsom salt bath": ("Epsom salt baths (magnesium)", S), "vitamin c": ("Vitamin C", S),
    "nac": ("N-acetylcysteine (NAC)", S), "fish oil": ("Fish oil", S), "iron": ("Iron", S),
    "chamomile": ("Chamomile", S), "b_vitamin_class": ("A B vitamin (not named)", S),
    "vitamin b12": ("Vitamin B12", S), "ashwagandha": ("Ashwagandha", S),
    "magnesium threonate": ("Magnesium threonate", S), "probiotics": ("Probiotics", S),
    "probiotic": ("Probiotics", S), "niacin": ("Niacin (vitamin B3)", S), "zinc": ("Zinc", S),
    "vitamin b complex": ("Vitamin B complex", S), "taurine": ("Taurine", S),
    "omega 3": ("Omega-3", S), "omega-3": ("Omega-3", S),
    "p5p": ("P5P (active vitamin B6)", S), "gaba": ("GABA", S), "vitamin e": ("Vitamin E", S),
    "turmeric": ("Turmeric", S), "curcumin": ("Curcumin", S),
    "vitamin b1": ("Vitamin B1 (thiamine)", S), "vitamin b2": ("Vitamin B2 (riboflavin)", S),
    "lion's mane": ("Lion's mane mushroom", S), "lithium orotate": ("Lithium orotate", S),
    "multivitamin": ("Multivitamin", S), "valerian root": ("Valerian", S),
    "valerian": ("Valerian", S), "potassium": ("Potassium", S),
    "magnesium citrate": ("Magnesium citrate", S), "magnesium malate": ("Magnesium malate", S),
    "5-htp": ("5-HTP", S), "inositol": ("Inositol", S), "lemon balm": ("Lemon balm", S),
    "glutathione": ("Glutathione", S), "electrolytes": ("Electrolytes", S),
    # other: recreational or unregulated substances and remedies outside the three groups
    "cannabis": ("Cannabis", O), "cannabidiol": ("Cannabidiol (CBD)", O),
    "cannabinol": ("Cannabinol (CBN)", O), "kratom": ("Kratom", O), "alcohol": ("Alcohol", O),
    "nicotine": ("Nicotine", O), "caffeine": ("Caffeine", O), "psilocybin": ("Psilocybin", O),
    "homeopathy": ("Homeopathic remedies", O), "bpc-157": ("BPC-157 (peptide)", O),
    # non-drug
    "dietary change": ("Changing diet", N), "distraction": ("Distraction", N),
    "walking": ("Walking", N), "exercise": ("Exercise", N), "peer support": ("Peer support", N),
    "meditation": ("Meditation", N), "breathing exercises": ("Breathing exercises", N),
    "prayer": ("Prayer", N), "massage": ("Massage", N),
    "behavioral activation": ("Keeping busy (behavioural activation)", N),
    "affirmations": ("Affirmations", N), "music": ("Music", N), "acupuncture": ("Acupuncture", N),
    "grounding": ("Grounding", N), "cold shower": ("Cold showers", N),
    "cold water immersion": ("Cold water immersion", N), "psychotherapy": ("Psychotherapy", N),
    "talk therapy": ("Talk therapy", N), "therapy": ("Therapy (kind not stated)", N),
    "weighted blanket": ("Weighted blanket", N), "stretching": ("Stretching", N),
    "journaling": ("Journaling", N), "mindfulness": ("Mindfulness", N), "fasting": ("Fasting", N),
    "yoga": ("Yoga", N), "driving": ("Driving", N), "ice packs": ("Ice packs", N),
    "electroconvulsive therapy": ("Electroconvulsive therapy (ECT)", N),
    "sunlight exposure": ("Sunlight", N), "swimming": ("Swimming", N),
    "heat therapy": ("Heat therapy", N), "car rides": ("Car rides", N), "sauna": ("Sauna", N),
    "emdr": ("EMDR", N), "hot bath": ("Hot baths", N), "hot baths": ("Hot baths", N),
    "acceptance": ("Acceptance", N), "cbt": ("Cognitive behavioural therapy (CBT)", N),
    "physical therapy": ("Physical therapy", N), "brain retraining": ("Brain retraining", N),
    "chiropractic": ("Chiropractic", N), "sleep": ("Sleep", N), "tapping": ("Tapping (EFT)", N),
    "shower": ("Showers", N), "sleep hygiene": ("Sleep hygiene", N), "rest": ("Rest", N),
    "aromatherapy": ("Aromatherapy", N), "hypnosis": ("Hypnosis", N),
    "heating pad": ("Heating pad", N), "deep pressure": ("Deep pressure", N),
    "humming": ("Humming", N), "hyperbaric oxygen therapy": ("Hyperbaric oxygen", N),
    "hot shower": ("Hot showers", N), "neurofeedback": ("Neurofeedback", N),
}

# Rows the extraction filed under two spellings of one thing. They stay separate
# rows (one person may sit in both, and the aggregates cannot de-duplicate across
# keys); `variant_of` points at the larger row so the site can show them together.
VARIANT_OF = {
    "probiotic": "probiotics", "omega-3": "omega 3", "valerian": "valerian root",
    "hot baths": "hot bath", "talk therapy": "psychotherapy",
}

# Program family name (pipeline/aggregate/class_map.py) -> (slug, label, kind).
FAMILIES = {
    "beta blocker": ("beta_blocker", "Beta blockers", M),
    "benzodiazepine": ("benzodiazepine", "Benzodiazepines", M),
    "antidepressant": ("antidepressant", "Antidepressants (all kinds, SSRIs included)", M),
    "antihistamine": ("antihistamine", "Antihistamines", M),
    "magnesium (all forms)": ("magnesium", "Magnesium (all forms, Epsom salt baths included)", S),
    "anticholinergic (antiparkinsonian)": ("anticholinergic", "Anticholinergics (benztropine type)", M),
    "b vitamin": ("b_vitamin", "B vitamins", S),
    "antipsychotic": ("antipsychotic", "Antipsychotics", M),
    "vitamin b6 (all forms)": ("vitamin_b6", "Vitamin B6 (all forms)", S),
    "ssri": ("ssri", "SSRI antidepressants", M),
    "opioid": ("opioid", "Opioids", M),
    "antibiotic": ("antibiotic", "Antibiotics", M),
    "proton pump inhibitor": ("proton_pump_inhibitor", "Proton pump inhibitors", M),
}
# When a key belongs to two families, `family` names the narrower one.
NARROWER_FIRST = ("ssri", "vitamin b6 (all forms)")

CAUSES = {
    "aripiprazole": "Aripiprazole", "lurasidone": "Lurasidone", "quetiapine": "Quetiapine",
    "benzodiazepine_class": "A benzodiazepine (not named)", "metoclopramide": "Metoclopramide",
    "sertraline": "Sertraline", "antipsychotic_class": "An antipsychotic (not named)",
    "escitalopram": "Escitalopram", "prochlorperazine": "Prochlorperazine",
    "olanzapine": "Olanzapine", "clonazepam": "Clonazepam", "droperidol": "Droperidol",
    "mirtazapine": "Mirtazapine", "risperidone": "Risperidone", "venlafaxine": "Venlafaxine",
    "fluoxetine": "Fluoxetine", "lorazepam": "Lorazepam", "haloperidol": "Haloperidol",
    "cariprazine": "Cariprazine", "gabapentin": "Gabapentin", "duloxetine": "Duloxetine",
    "ssri_class": "An SSRI antidepressant (not named)", "paliperidone": "Paliperidone",
    "diazepam": "Diazepam", "citalopram": "Citalopram", "alprazolam": "Alprazolam",
    "antidepressant_class": "An antidepressant (not named)", "paroxetine": "Paroxetine",
    "ziprasidone": "Ziprasidone", "pregabalin": "Pregabalin", "ciprofloxacin": "Ciprofloxacin",
    "lamotrigine": "Lamotrigine", "trazodone": "Trazodone", "promethazine": "Promethazine",
    "bupropion": "Bupropion", "amitriptyline": "Amitriptyline", "buspirone": "Buspirone",
}
# Cause classes: the program's families, plus one class this exporter adds because
# docs/VERNACULAR.md section 4 names it as a leading reported cause in this corpus.
CAUSE_EXTRA_CLASS = {"metoclopramide": "antiemetic", "prochlorperazine": "antiemetic",
                     "droperidol": "antiemetic"}

# Symptom buckets (atlas descriptors). Three buckets are left out because their
# keyword patterns match unrelated words inside the AI-written symptom phrases
# (substring match, no word boundaries), so their counts do not mean what the
# bucket's name says.
DESCRIPTORS = {
    "inner restlessness/agitation": "Inner restlessness or agitation",
    "sleep disruption": "Sleep problems",
    "terror/fear/panic": "Terror, fear or panic",
    "burning/electric/vibration": "Burning, electric or buzzing feelings",
    "muscle tension/pain": "Pain, muscle tension or cramps",
    "suicidality": "Suicidal thoughts",
    "cognitive impairment": "Trouble thinking or concentrating",
    "depression/anhedonia": "Low mood or loss of joy",
    "crying/emotional lability": "Crying, anger or irritability",
    "cardiac sensations": "Heart or chest sensations",
    "depersonalization/derealization": "Feeling unreal or detached",
}
DESCRIPTORS_EXCLUDED = {
    "appetite/GI": "pattern 'eat' also matches sweating, heat, heartbeat, treat",
    "sensory sensitivity": "pattern 'light' also matches lightheaded and slightly",
    "pacing/motor movement": "pattern 'pace' also matches spaced (as in spaced out)",
}

STRATA = (("acute", "ACUTE"), ("chronic", "CHRONIC"), ("withdrawal", "WITHDRAWAL"),
          ("tardive", "TARDIVE"))

DEFINITIONS = {
    "n": "Distinct named people, one count per person per row. Anonymous posters "
         "are left out: they cannot be told apart across threads.",
    "helped": "Said it helped, from taking the edge off to making the akathisia go away.",
    "worse": "Said it made their akathisia worse, or stopped it because of side "
             "effects (even if it also helped).",
    "no_change": "Said it did nothing for their akathisia.",
    "unclear": "Said they tried it but not what it did, said they could not tell, or "
               "gave different answers at different times.",
    "changed_other_things": "Were tapering, or had recently stopped, the drug that "
                            "caused their akathisia while trying this, so any change "
                            "may come from that. Counted for the 40 most-reported "
                            "treatments only.",
    "caused": "Named this drug as the cause or trigger of their akathisia.",
    "stopped": "Described stopping, tapering, lowering or switching off this drug, and "
               "what happened to their akathisia. A separate group from caused: it "
               "includes people who took the drug for other reasons (so it can be "
               "larger than caused). Restarting a drug is not counted here.",
    "null": "Not shown: fewer than 10 people, or hidden so that a smaller number "
            "cannot be worked out from the others. Never zero by default.",
    "by_type": "The same counts within four timing types (acute, chronic, withdrawal, "
               "tardive), for the roughly 1 in 8 people whose posts held enough "
               "timing detail for the program's rules to assign one.",
}

CAVEATS = [
    "These are people's own reports in online groups, not a clinical trial.",
    "People post more when things are bad, and many who recover stop posting.",
    "Many people changed several things at once, so no change can be pinned on one treatment.",
    "AI models turned the posts into counts. No person has checked them yet.",
    "Nearly every treatment helped about half of the people who reported it.",
    "That includes a drug group that clinical guidance does not expect to treat akathisia.",
    "So the share who said it helped is not a measure of how well something works.",
    "Common prescriptions get more reports, whatever their effect.",
    "Rows are sorted by how many people reported, never by how many it helped.",
    "Some reports come from family members writing about someone they care for.",
    "One person may be counted once on each platform.",
    "Numbers under 10 are hidden, and a second number may be hidden to protect the first.",
    "Timing types use rules known to label too few acute and withdrawal cases.",
    "These groups may not represent everyone who has had akathisia.",
]

JUNK = re.compile(r"^(<unnormalized>|unspecified_.*|.*_polydrug|.*_medication)$")


# --------------------------------------------------------------------------

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True,
                                   timeout=60).strip()


def suppress(total, cells):
    """Cells of one partition summing to `total` -> dict with hidden cells as None.

    Primary: every cell under MIN_CELL. Secondary: while exactly one cell is
    hidden, or the hidden cells together hold fewer than MIN_CELL people (a sum
    anyone can work out as total minus the shown cells), hide the next smallest
    shown cell."""
    assert sum(cells.values()) == total, (total, cells)
    out = {k: (v if v >= MIN_CELL else None) for k, v in cells.items()}

    def hidden():
        return [k for k, v in out.items() if v is None]

    def leak():
        h = hidden()
        if not h:
            return False
        return len(h) == 1 or sum(cells[k] for k in h) < MIN_CELL

    while leak():
        shown = sorted((v, k) for k, v in out.items() if v is not None)
        if not shown:
            break
        out[shown[0][1]] = None
    return out


def block(total, cells):
    """A whole partition block: null below MIN_CELL, else n + suppressed cells."""
    if total < MIN_CELL:
        return None
    return {"n": total, **suppress(total, cells)}


def complement_safe(part, total):
    """A count shown against a total: hidden if it, or total minus it, is under 10."""
    if part is None:
        return None
    if part < MIN_CELL or (total - part) < MIN_CELL:
        return None
    return part


def four(row, pos="positive", neg="negative", neu="neutral", ind="indeterminate"):
    return {"helped": row.get(pos, 0), "worse": row.get(neg, 0),
            "no_change": row.get(neu, 0), "unclear": row.get(ind, 0)}


def by_type(strata_row):
    out = {}
    for slug, label in STRATA:
        cell = (strata_row or {}).get(label)
        if not cell:
            out[slug] = None
            continue
        cells = four(cell)
        assert sum(cells.values()) == cell["named_users"], (label, cell)
        out[slug] = block(cell["named_users"], cells)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cureallaka", nargs="?", default=str(SITE_ROOT.parent / "cureallaka"))
    args = ap.parse_args()
    root = Path(args.cureallaka).resolve()
    agg = root / "data" / "processed" / "aggregates"

    iv = load(agg / "interventions.json")
    bc = load(agg / "interventions_by_class.json")
    a1 = load(agg / "analysis1.json")
    ps = load(agg / "phenotype_strata.json")
    atlas = load(root / "data" / "processed" / "atlas" / "atlas_v1.json")

    source_commit = git(root, "rev-parse", "HEAD")
    gen_sha = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    try:
        gen_commit = git(SITE_ROOT, "log", "-1", "--format=%H", "--", "tools/export-community.py") or None
    except subprocess.SubprocessError:
        gen_commit = None

    # ---- treatments ---------------------------------------------------------
    key_to_fams = {}
    family_members = {}
    for fr in bc["rows"]:
        family_members[fr["family"]] = sorted(fr["members"], key=lambda k: (-fr["members"][k], k))
        for k in fr["members"]:
            key_to_fams.setdefault(k, []).append(fr["family"])
    conf_top = a1["key_confounding_top"]

    rows = []
    unmapped = []
    for r in iv["rows"]:
        key, n = r["key"], r["named_users"]
        if n < MIN_CELL or JUNK.match(key):
            continue
        if key not in TREATMENTS:
            unmapped.append(key)
            continue
        label, kind = TREATMENTS[key]
        cells = four(r)
        assert sum(cells.values()) == n, key  # invariant before suppression
        fams = key_to_fams.get(key, [])
        primary = next((f for f in NARROWER_FIRST if f in fams), fams[0] if fams else None)
        conf = conf_top.get(key)
        if conf is not None:
            assert conf["n"] == n, key
            changed = complement_safe(sum(conf["confounded"].values()), n)
            changed_status = "shown" if changed is not None else "hidden"
        else:
            changed, changed_status = None, "not_counted"
        rows.append({
            "key": key, "label": label,
            "family": FAMILIES[primary][0] if primary else None,
            "families": sorted(FAMILIES[f][0] for f in fams),
            "kind": kind, "n": n,
            **suppress(n, cells),
            "changed_other_things": changed,
            "changed_other_things_status": changed_status,
            "by_type": by_type(ps["rows"].get(key)),
            "variant_of": VARIANT_OF.get(key),
        })
    if unmapped:
        sys.exit("unreviewed treatment keys with n >= {}: {}".format(MIN_CELL, unmapped))
    rows.sort(key=lambda x: (-x["n"], x["key"]))
    shown_keys = {x["key"] for x in rows}
    for k, target in VARIANT_OF.items():
        if k in shown_keys and target not in shown_keys:
            sys.exit("variant_of target missing: {} -> {}".format(k, target))

    families = []
    for fr in bc["rows"]:
        fam, n = fr["family"], fr["named_users"]
        if n < MIN_CELL:
            continue
        slug, label, kind = FAMILIES[fam]
        cells = four(fr)
        conf = a1["family_confounding"][fam]
        assert sum(conf["clean"].values()) + sum(conf["confounded"].values()) == n, fam
        families.append({
            "key": slug, "label": label, "kind": kind,
            "members": [k for k in family_members[fam] if k in shown_keys],
            "members_without_row": len([k for k in family_members[fam] if k not in shown_keys]),
            "n": n, **suppress(n, cells),
            "changed_other_things": complement_safe(sum(conf["confounded"].values()), n),
            "by_type": by_type(ps["rows"].get(fam)),
            "source_family": fam,
        })
    families.sort(key=lambda x: (-x["n"], x["key"]))

    # Differencing check: family total minus its shown members must not expose a
    # hidden member count under 10 exactly (it can only when members never overlap).
    diff_notes = []
    for fr in bc["rows"]:
        if fr["named_users"] < MIN_CELL:
            continue
        hidden = {k: v for k, v in fr["members"].items() if k not in shown_keys}
        hidden_total = sum(hidden.values())
        shown_total = sum(v for k, v in fr["members"].items() if k in shown_keys)
        residual = fr["named_users"] - shown_total
        exact = (shown_total + hidden_total == fr["named_users"])
        if 0 < hidden_total < MIN_CELL and exact and residual == hidden_total:
            diff_notes.append(fr["family"])
    if diff_notes:
        sys.exit("family differencing would expose hidden members: {}".format(diff_notes))

    # ---- causes -------------------------------------------------------------
    case = {a["key"]: a for a in atlas["case_series"]["agents"]}
    causes = []
    for key, v in a1["causative_top"].items():
        if JUNK.match(key) or v["users"] < MIN_CELL:
            continue
        if key not in CAUSES:
            sys.exit("unreviewed cause key: {}".format(key))
        fams = key_to_fams.get(key, [])
        primary = next((f for f in NARROWER_FIRST if f in fams), fams[0] if fams else None)
        cls = FAMILIES[primary][0] if primary else CAUSE_EXTRA_CLASS.get(key)
        stopped = None
        a = case.get(key)
        if a:
            rd = a["removal_direction"]
            cells = {"better": rd.get("improved", 0), "worse": rd.get("worsened", 0),
                     "unchanged": rd.get("unchanged", 0),
                     "mixed_or_unclear": rd.get("mixed", 0) + rd.get("not_stated", 0)}
            stopped = block(sum(cells.values()), cells)
        causes.append({"key": key, "label": CAUSES[key], "class": cls, "n": v["users"],
                       "stopped": stopped,
                       "stopped_population": "everyone_who_changed_it",
                       "stopped_status": ("shown" if stopped else
                                          "hidden" if a else "not_counted")})
    causes.sort(key=lambda x: (-x["n"], x["key"]))

    # ---- descriptors --------------------------------------------------------
    sym = atlas["descriptors"]["symptoms"]
    for b in sym["named_users_per_bucket"]:
        if b not in DESCRIPTORS and b not in DESCRIPTORS_EXCLUDED:
            sys.exit("unreviewed symptom bucket: {}".format(b))
    drows = [{"label": DESCRIPTORS[b], "n": c}
             for b, c in sym["named_users_per_bucket"].items()
             if b in DESCRIPTORS and c >= MIN_CELL]
    drows.sort(key=lambda x: (-x["n"], x["label"]))
    descriptors = {"universe_n": sym["universe_named"], "rows": drows,
                   "excluded": sorted(DESCRIPTORS_EXCLUDED)}

    # ---- meta ---------------------------------------------------------------
    pop = atlas["coverage"]["population"]
    comp = atlas["coverage"]["completeness"]
    named_fb = pop["platform_x_scope"]["facebook/durable"]
    named_rd = pop["platform_x_scope"]["reddit/durable"]
    assert named_fb + named_rd == pop["durable"]
    empty_named = (comp["empty_by_platform_scope"]["facebook/durable"]
                   + comp["empty_by_platform_scope"]["reddit/durable"])
    months = {}
    for plat, rel in (("facebook", "data/processed/user_index.json"),
                      ("reddit", "data/processed/reddit/user_index.json")):
        idx = load(root / rel)
        months[plat] = {"from": min(str(x["first_activity"])[:7] for x in idx if x.get("first_activity")),
                        "to": max(str(x["last_activity"])[:7] for x in idx if x.get("last_activity"))}
    extractors = atlas["coverage"]["population"]["extractor"]

    meta = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_commit": source_commit,
        "profiles": pop["profiles"],
        "people_counted": pop["durable"],
        "people_with_any_detail": pop["durable"] - empty_named,
        "people_reporting_treatments": atlas["itemsets"]["universe_named_users_with_trials"],
        "anonymous_identities_left_out": pop["thread_scoped"],
        "platforms": {"facebook": named_fb, "reddit": named_rd},
        "sources": {"facebook": "a large Facebook akathisia support group",
                    "reddit": "Reddit's r/Akathisia"},
        "date_range": {"from": min(m["from"] for m in months.values()),
                       "to": max(m["to"] for m in months.values())},
        "date_range_by_platform": months,
        "min_cell": MIN_CELL,
        "extraction": (
            "An AI model read each person's posts and comments together and wrote one "
            "structured summary per person (an early GLM-series model from Z.AI for {:,} of "
            "the {:,} summaries, GLM-5.3-flash for the other {:,}), and we counted those "
            "summaries; in a 50-person cross-check by two other AI models the outcome "
            "reading matched in all 24 comparable cases, and no human has checked them yet."
        ).format(extractors.get("stealth_ox-alpha", 0), pop["profiles"],
                 extractors.get("z-ai_glm-5.3-flash", 0)),
        "definitions": DEFINITIONS,
        "caveats": CAVEATS,
        "ordering": "Every list is sorted by n (people), largest first. Nothing is ranked by outcome.",
        "lineage": {
            "cureallaka_commit": source_commit,
            "aggregates_generated_at_commit": iv["meta"]["git_commit"],
            "atlas_generated_at_commit": atlas["meta"]["git_commit"],
            "generator": "tools/export-community.py",
            "generator_commit": gen_commit,
            "generator_sha256": gen_sha,
            "owner_ruling": "2026-12-11, docs/MAINTAINER-DECISION-2026-12-11-community-totals.md in cureallaka",
        },
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    def write(name, obj):
        (OUT_DIR / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n",
                                    encoding="utf-8", newline="\n")

    write("meta.json", meta)
    write("treatments.json", {"rows": rows, "families": families})
    write("causes.json", {"rows": causes})
    write("descriptors.json", descriptors)
    print("treatments {} rows, {} families; causes {} rows; descriptors {} rows -> {}".format(
        len(rows), len(families), len(causes), len(drows), OUT_DIR))


if __name__ == "__main__":
    main()
