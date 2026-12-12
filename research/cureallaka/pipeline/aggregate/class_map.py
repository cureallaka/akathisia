"""Pharmacological family map for the class-rollup view (analysis-time only).

This is an AGGREGATION view, not extraction vocabulary: extraction keys stay
exactly as the prompt's canonical-key spec produced them; this map defines
which of those keys roll into a family line. Membership is limited to
uncontroversial pharmacology; judgment calls are documented inline and
excluded when arguable. Versioned like everything that touches a reported
number (constraint 6).

Each family implicitly includes its own `<name>_class` reserved key where one
exists in the extraction vocabulary. A user contributes ONE count per family
(collapse across member entries; conflicting -> indeterminate).
"""

FAMILIES = {
    "benzodiazepine": {
        "benzodiazepine_class",
        "lorazepam", "clonazepam", "diazepam", "alprazolam", "temazepam",
        "oxazepam", "chlordiazepoxide", "midazolam", "nitrazepam",
        "bromazepam", "clobazam", "flurazepam", "triazolam", "clorazepate",
        "lormetazepam",
        # excluded: etizolam (thienodiazepine; community lumps it with benzos
        # but chemically distinct - kept as its own key), zopiclone/zolpidem
        # (z-drugs, not benzodiazepines).
    },
    "beta blocker": {
        "beta_blocker_class",
        "propranolol", "metoprolol", "atenolol", "bisoprolol", "carvedilol",
        "nadolol", "nebivolol", "labetalol", "timolol", "pindolol",
    },
    "antihistamine": {
        "antihistamine_class",
        "diphenhydramine", "hydroxyzine", "promethazine", "cyproheptadine",
        "doxylamine", "chlorpheniramine", "meclizine", "cetirizine",
        "loratadine", "fexofenadine", "dimenhydrinate",
    },
    "ssri": {
        "ssri_class",
        "fluoxetine", "sertraline", "paroxetine", "citalopram",
        "escitalopram", "fluvoxamine",
    },
    "antidepressant": {
        # superset family: includes every ssri member plus the rest; a user
        # can count in both `ssri` and `antidepressant` - families are views,
        # not partitions, and each row states its own denominator.
        "antidepressant_class", "ssri_class",
        "fluoxetine", "sertraline", "paroxetine", "citalopram",
        "escitalopram", "fluvoxamine",
        "mirtazapine", "venlafaxine", "desvenlafaxine", "duloxetine",
        "bupropion", "trazodone", "vortioxetine", "vilazodone",
        "amitriptyline", "nortriptyline", "doxepin", "imipramine",
        "clomipramine", "moclobemide", "agomelatine", "tianeptine",
    },
    "antipsychotic": {
        "antipsychotic_class",
        "quetiapine", "olanzapine", "risperidone", "aripiprazole",
        "haloperidol", "ziprasidone", "lurasidone", "clozapine",
        "paliperidone", "chlorpromazine", "perphenazine", "fluphenazine",
        "amisulpride", "brexpiprazole", "cariprazine", "asenapine",
        "pimavanserin", "loxapine", "thioridazine", "trifluoperazine",
    },
    "opioid": {
        "opioid_class",
        "morphine", "oxycodone", "hydrocodone", "codeine", "tramadol",
        "buprenorphine", "methadone", "fentanyl", "hydromorphone",
        "tapentadol", "dihydrocodeine",
        # excluded: kratom (opioid-receptor botanical; community treats it as
        # its own thing and so does the extraction vocabulary).
    },
    "anticholinergic (antiparkinsonian)": {
        # Family defined here because benztropine-type agents are first-line
        # EPS/akathisia treatments and the members are unambiguous.
        # `anticholinergic_class` added 2026-08-27: the original comment said
        # no reserved _class key existed, and the corpus disagrees - it has
        # produced one 7 times, and this was the only DRUG-CLASS family of the
        # 13 not claiming its own _class key (magnesium and vitamin b6 are
        # substance families, where none is expected). A generic-class mention
        # counting for beta blocker and antihistamine but not here was an
        # asymmetry in the loader, not a decision anyone made.
        # NOT added, deliberately: antiparkinson_class, antiparkinsonian_class
        # and parkinsons_medication_class (1 each). "Antiparkinsonian" covers
        # levodopa, dopamine agonists and amantadine, so folding them in would
        # be a semantic merge - the one kind of merge this layer forbids.
        "anticholinergic_class",
        "benztropine", "trihexyphenidyl", "biperiden", "procyclidine",
    },
    "antibiotic": {
        "antibiotic_class",
        "ciprofloxacin", "levofloxacin", "moxifloxacin", "amoxicillin",
        "azithromycin", "doxycycline", "cephalexin", "metronidazole",
        "clarithromycin", "nitrofurantoin", "trimethoprim",
    },
    "proton pump inhibitor": {
        "proton_pump_inhibitor_class",
        "omeprazole", "esomeprazole", "pantoprazole", "lansoprazole",
        "rabeprazole",
    },
    "b vitamin": {
        "b_vitamin_class",
        "vitamin b1", "vitamin b2", "vitamin b3", "vitamin b5", "vitamin b6",
        "vitamin b12", "methylcobalamin", "methylfolate", "folate",
        "folic acid", "p5p", "biotin",
    },
    "vitamin b6 (all forms)": {
        # focused sub-family: b6 has actual trial evidence in akathisia, and
        # the community distinguishes p5p (active form) - roll both up.
        "vitamin b6", "p5p", "pyridoxine",
    },
    "magnesium (all forms)": {
        "magnesium", "magnesium glycinate", "magnesium threonate",
        "magnesium citrate", "magnesium oxide", "magnesium malate",
        "magnesium taurate", "magnesium chloride", "magnesium sulfate",
        "epsom salt bath",  # transdermal-magnesium practice; arguable but the
        # community uses it as a magnesium intervention - documented judgment
        # call, flagged in the row note.
    },
    # deliberately NOT rolled up: psychotropic_class (too broad to mean
    # anything as a family), unspecified_medication / unspecified_polydrug
    # (reserved keys, not families).
}

FAMILY_NOTES = {
    "magnesium (all forms)": "includes epsom salt bath (transdermal use) - "
                             "documented judgment call",
    "antidepressant": "superset of ssri; users may appear in both rows",
    "anticholinergic (antiparkinsonian)": "family defined at analysis time; "
                                          "no reserved _class key exists",
}
