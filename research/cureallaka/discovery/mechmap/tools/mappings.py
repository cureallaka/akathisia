"""registry/mappings-v1.json from the P7-P10 rules and the values R1 actually returned
(HANDOFF-2026-10-05 T3; committed alone before any statement is built).

    py -B discovery/mechmap/tools/mappings.py [--offline] [--out <path>]

Every ChEMBL action type and every SIGNOR (EFFECT, MECHANISM) pair seen in the R1 cache gets a row,
mapped or UNMAPPED; the INDRA type map, the reader and database source_api lists and the P10
descriptor lists are written as the brief states them.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import r1_chembl  # noqa: E402
import r1_signor  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "registry", "mappings-v1.json")

CHEMBL_RULES = {
    "ANTAGONIST": "ANTAGONIZES", "AGONIST": "AGONIZES", "PARTIAL AGONIST": "PARTIAL_AGONIZES",
    "INVERSE AGONIST": "INVERSE_AGONIZES", "POSITIVE ALLOSTERIC MODULATOR": "MODULATES_POSITIVELY",
    "NEGATIVE ALLOSTERIC MODULATOR": "MODULATES_NEGATIVELY", "INHIBITOR": "INHIBITS", "BLOCKER": "INHIBITS",
}
INDRA_TYPES = {
    "Activation": "ACTIVATES", "Inhibition": "INHIBITS", "Phosphorylation": "PHOSPHORYLATES",
    "Dephosphorylation": "DEPHOSPHORYLATES", "IncreaseAmount": "INCREASES_AMOUNT", "DecreaseAmount": "DECREASES_AMOUNT",
    "Complex": "FORMS_COMPLEX", "Translocation": "TRANSLOCATES",
}
READERS = ["reach", "sparser", "trips", "rlimsp", "isi", "medscan", "eidos", "mti", "semrep", "gnbr", "tees", "geneways"]
DATABASES_NAMED = ["ctd", "signor", "biopax", "bel", "hprd", "phosphoelm", "drugbank", "biogrid", "trrust"]
DATABASES_LIKE = ["acsn", "bel_lc", "cbn", "conib", "creeds", "crog", "dgi", "lincs_drug", "minerva", "omnipath",
                  "pe", "tas", "ubibrowser", "virhostnet", "wormbase"]
P10 = {
    "species": {
        "HUMAN": ["Humans"], "RAT": ["Rats"], "MOUSE": ["Mice"],
        "NONHUMAN_PRIMATE": ["Macaca", "Macaca mulatta", "Primates", "Callithrix", "Saimiri", "Chlorocebus aethiops"],
        "OTHER_MAMMAL": ["Cattle", "Swine", "Dogs", "Cats", "Rabbits", "Guinea Pigs", "Cricetinae", "Sheep", "Gerbillinae"],
        "NONMAMMAL": ["Xenopus", "Drosophila", "Zebrafish", "Caenorhabditis elegans", "Saccharomyces cerevisiae"],
    },
    "cell_line_descriptors": ["Cell Line", "Cell Line, Tumor", "HEK293 Cells", "CHO Cells", "PC12 Cells", "HeLa Cells", "COS Cells"],
    "species_rule": "with a cell-line descriptor: CELL_LINE_HUMAN when Humans is present, else CELL_LINE_NONHUMAN; exactly one class -> that class; more than one -> NOT_STATED; none -> NOT_STATED",
    "system": {
        "cell_line": "IN_VITRO_CELL_LINE", "primary_culture_descriptors": ["Cells, Cultured"],
        "slice_descriptors": ["In Vitro Techniques", "Organ Culture Techniques"], "in_vivo_descriptor": "Animals",
        "clinical_pubtypes": ["Clinical Trial", "Randomized Controlled Trial", "Observational Study", "Case Reports"],
        "rule": "a cell-line descriptor -> IN_VITRO_CELL_LINE; Cells, Cultured -> PRIMARY_CULTURE; In Vitro Techniques or Organ Culture Techniques with no cell-line descriptor -> SLICE; Animals and none of these -> IN_VIVO; Humans with a clinical publication type -> HUMAN; otherwise NOT_STATED",
    },
    "scope": {
        "out_terms": ["Neoplasm", "Carcinoma", "Tumor", "Cancer", "Leukemia", "Lymphoma", "Melanoma", "Glioma", "Sarcoma",
                      "Heart", "Myocardi", "Cardiac", "Macrophage", "Lymphocyte", "Leukocyte", "Neutrophil", "Monocyte",
                      "Mast Cell", "Immun", "Liver", "Hepatocyte", "Kidney"],
        "keep_terms": ["Brain", "Neuron", "Nervous", "Striat", "Accumbens", "Basal Ganglia", "Synap", "Dopamin",
                       "Cerebral Cortex", "Hippocamp", "Neuroglia", "Astrocyte", "Spinal Cord", "Neurotransmitter"],
        "rule": "OUT_OF_SCOPE when a descriptor contains an out term and none contains a keep term (substring, case as written); otherwise IN_SCOPE; database records NOT_ASSESSED",
    },
    "published": "PubDate as YYYY-MM-DD, a missing month or day as 01 (MedlineDate: its first year and month)",
}


def build(seeds):
    ats = r1_chembl.action_types_seen(seeds)
    chembl = []
    for at in ats:
        rel = CHEMBL_RULES.get(at, "UNMAPPED")
        row = {"action_type": at, "relation": rel}
        if at == "INHIBITOR":
            row["relation_if_target_gene_starts_SLC"] = "INHIBITS_TRANSPORT"
        chembl.append(row)
    pairs = r1_signor.pairs_seen(seeds)
    signor = []
    for e, m in pairs:
        rel, reason = r1_signor.map_pair(e, m, True)
        rel0, reason0 = r1_signor.map_pair(e, m, False)
        row = {"effect": e, "mechanism": m, "relation": rel or "UNMAPPED"}
        if rel and reason0 == "NO_SITE":
            row["requires_site"] = True
        signor.append(row)
    return {
        "schema": "mechmap/mappings/v1",
        "brief": "HANDOFF-2026-10-05 P7-P10 (T3); rows for every value seen in the R1 cache",
        "chembl_action_types": chembl,
        "chembl_rules": "P7: listed action types as mapped; INHIBITOR -> INHIBITS_TRANSPORT when the target's gene symbol starts with SLC, else INHIBITS; BLOCKER -> INHIBITS; any other type -> UNMAPPED",
        "signor_pairs": signor,
        "signor_rules": "P8: phosphorylation / dephosphorylation with a RESIDUE -> PHOSPHORYLATES / DEPHOSPHORYLATES (site), whatever the EFFECT, without -> NO_SITE; up-/down-regulates activity with binding, catalytic activity, guanine nucleotide exchange factor, GTPase-activating protein or empty -> ACTIVATES / INHIBITS; up-/down-regulates quantity by expression and transcriptional regulation -> EXPRESSION_UP / EXPRESSION_DOWN; up-/down-regulates quantity otherwise -> INCREASES_AMOUNT / DECREASES_AMOUNT; form complex -> FORMS_COMPLEX; anything else -> UNMAPPED; DIRECT f -> INDIRECT_EFFECT",
        "indra": {
            "types": INDRA_TYPES,
            "type_rules": "P9: Phosphorylation / Dephosphorylation need residue and position (else NO_SITE); Complex with two members -> FORMS_COMPLEX (subject = the smaller id), more -> NARY_COMPLEX; every other type, including one first seen after T3 -> UNMAPPED",
            "reader_source_apis": READERS,
            "database_source_apis": DATABASES_NAMED + DATABASES_LIKE,
            "database_note": "named in P9, plus INDRA DB's other curated-database sources ('and the like'); a source_api on neither list is UNKNOWN_SOURCE",
            "locus": {"ABSTRACT": ["pubmed", "xdd-pubmed", "cord19_abstract"], "OA_FULLTEXT": ["pmc_oa", "manuscripts", "cord19_pmc_xml"], "V4": "anything else (elsevier, cord19_pdf, none)"},
        },
        "p10": P10,
    }


def main():
    a = sys.argv[1:]
    if "--offline" in a:
        net.set_offline(True)
    out = a[a.index("--out") + 1] if "--out" in a else OUT
    with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
        seeds = json.load(f)
    doc = build(seeds)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    print("chembl action types", len(doc["chembl_action_types"]), "unmapped", sum(1 for r in doc["chembl_action_types"] if r["relation"] == "UNMAPPED"))
    print("signor pairs", len(doc["signor_pairs"]), "unmapped", sum(1 for r in doc["signor_pairs"] if r["relation"] == "UNMAPPED"))
    print("requests", net.counts())


if __name__ == "__main__":
    main()
