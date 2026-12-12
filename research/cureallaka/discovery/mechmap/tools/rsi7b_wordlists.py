#!/usr/bin/env python3
"""RSI-7b word lists (HANDOFF-2026-10-14c §5 W1, §6 T1b step 1): the registered closed-class word
lists that widen P5, written ONLY by this generator, validated before anything is written.

W1: every entry is {class, term, justification}; the class is one of the audit's F3 classes; the
justification is one line naming the rule it implements. No subtype names: a term that names a
cell class, an activity-defined subset, or their markers is rejected - by the validator below
(mechanically: a registered cell-population NAME form, or a Schwartz-Hearst match of a registered
cell name that no region name shares) and by authoring discipline against the tuning set (brief
correction C1: no per-statement holdout data was read; holdout.json carries statement ids only).
Cell-class acronyms of the audit's data ('TANs', 'ChIs'), marker words ('GABAergic', 'D2R', 'DA',
'enkephalin', 'dopamine', 'GABA') and subset names ('iMSNs') are therefore absent from these lists
by authoring; the statements that lose only such words stay flagged.

Authoring evidence: the tuning set's still-flagged kept-class mentions (rsi7 v1.0 flags joined
with the pinned audit's per-mention marks), per reason class. Every justification names the rule
and, where an acronym, its expansion.

Coverage semantics (implemented by tools/rsi7b_rules.py, rsi7b-rules/v2.0):
- a list term token is not a content word;
- 'and'/'or' are covered only when BOTH adjacent tokens are list terms of the same class
  ('dorsolateral and ventromedial GPe') - never across region conjuncts, where the resolution may
  have dropped a part (the audit's OTHER cases 'dorsal and ventral striatum' -> accumbens and
  'nAc and DMS' -> accumbens hinge on the bare conjunction surviving);
- subregion-class terms implement D-038 (a subregion-only loss is not flagged) on both mention
  kinds: the audit's SUBREGION-class statements lose only location qualifiers, on cell mentions
  ('DMS dSPNs', 'nucleus accumbens medial shell (NAc MSh) neurons') as on place mentions. Their
  grounding is the audit's SUBREGION class and the W4 subregion=0 target, not name matching; the
  W4 validation fails loudly if a subregion term ever unflags a named-class case.

Validation: abbreviation terms must Schwartz-Hearst-match a registered region name (r3-slice
regions and the store's UBERON entity labels). No model call, no network (rsi5_scope).

Usage: py -B tools/rsi7b_wordlists.py [--check]. Writes registry/p5-wordlists-v1.json; --check
exits 0 when a rebuild is byte-identical. The file's sha256 is printed for the rules tool to pin.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi6_rules as R6  # noqa: E402
import rsi7_rules as R7  # noqa: E402

VERSION = "rsi7b-wordlists/v1.0"
OUT = os.path.join(R6.MM, "registry", "p5-wordlists-v1.json")

# class -> [(term, justification)]; order is the file's order (kept stable).
WORDLISTS = {
    "abbreviation": [
        ("nacc", "unregistered region acronym for 'nucleus accumbens'; resolves via the registered region name"),
        ("nacb", "unregistered region acronym for 'nucleus accumbens' (NAcb spelling); resolves via the registered region name"),
        ("acc", "unregistered region acronym for 'nucleus accumbens'; resolves via the registered region name"),
        ("acb", "unregistered region acronym for 'nucleus accumbens'; resolves via the registered region name"),
        ("na", "unregistered region acronym for 'nucleus accumbens'; resolves via the registered region name"),
        ("nas", "unregistered acronym of 'nucleus accumbens (shell)' ('NAS shell'); resolves via the registered region name"),
        ("gp", "unregistered region acronym for 'globus pallidus'; resolves via the registered region name"),
        ("snpc", "unregistered region acronym for 'substantia nigra pars compacta'; resolves via the registered region name"),
        ("snpr", "unregistered region acronym for 'substantia nigra pars reticulata'; resolves via the registered region name"),
        ("pptg", "unregistered region acronym for 'pedunculopontine tegmental nucleus'; resolves via the registered region name"),
        ("ep", "unregistered region acronym for 'entopeduncular nucleus'; resolves via the registered region name"),
        ("pfc", "unregistered region acronym for 'prefrontal cortex'; resolves via the registered region name"),
        ("mpfc", "unregistered region acronym for 'medial prefrontal cortex'; resolves via the registered region name"),
        ("mpc", "unregistered region acronym for 'medial prefrontal cortex'; resolves via the registered region name"),
        ("pfcortex", "fused spelling of 'pF' + 'cortex' for 'prefrontal cortex'; resolves via the registered region name"),
        ("scn", "unregistered region acronym for 'suprachiasmatic nucleus'; resolves via the registered region name"),
        ("bg", "unregistered region acronym for 'basal ganglia'; resolves via the registered region name"),
        ("str", "unregistered region acronym for 'striatum'; resolves via the registered region name"),
        ("pvt", "unregistered region acronym for 'paraventricular nucleus of thalamus'; resolves via the registered region name"),
        ("cs", "unregistered region acronym for 'superior colliculus'; resolves via the registered region name"),
        ("dstr", "unregistered acronym of the resolved region label 'dorsal striatum'"),
        ("ca", "hippocampal-field acronym (the audit's FP case 'CA-3' resolves to the CA3 field of hippocampus)"),
        ("pr", "unregistered region acronym for 'perirhinal cortex' (the audit's FP cases 'PR neurons'/'PR')"),
    ],
    "subregion": [
        ("dms", "subregion short form of 'dorsomedial striatum'; D-038: a subregion-only loss is not flagged"),
        ("dls", "subregion short form of 'dorsolateral striatum'; D-038: a subregion-only loss is not flagged"),
        ("dlst", "subregion short form of 'dorsolateral striatum' (the mention's own '(dlST)' folds only when defined); D-038"),
        ("msh", "subregion short form of 'medial shell' (of the nucleus accumbens); D-038: a subregion-only loss is not flagged"),
        ("acbsh", "subregion short form of the registered 'nucleus accumbens shell'; D-038"),
        ("nacsh", "subregion short form of the registered 'nucleus accumbens shell'; D-038"),
        ("acs", "subregion short form of 'accumbens shell' (the audit's FP cases 'shell (AcS) region of the nucleus accumbens'); D-038"),
        ("dorsolateral", "positional qualifier of a region mention ('dorsolateral striatum' resolved to striatum); D-038: a subregion-only loss is not flagged"),
        ("ventrolateral", "positional qualifier of a region mention ('ventrolateral striatum (VLS)' resolved to striatum); D-038"),
        ("ventromedial", "positional qualifier of a region mention ('ventromedial striatum' resolved to striatum); D-038"),
        ("dorsomedial", "positional qualifier of a region mention; D-038: a subregion-only loss is not flagged"),
        ("posteromedial", "positional qualifier of a region mention ('posteromedial ventral tegmental area'); D-038"),
        ("centrolateral", "region-name word of an unresolved end ('centrolateral nucleus (CLN) of the thalamus'); D-038"),
        ("medial", "positional qualifier of a region mention; D-038: a subregion-only loss is not flagged"),
        ("lateral", "positional qualifier of a region mention; D-038: a subregion-only loss is not flagged"),
    ],
    "function or marker phrasing": [
        ("spontaneously", "closed-class phrasing word ('spontaneously active dopamine neurons'); the physiological-state phrase is not a subtype"),
        ("active", "closed-class phrasing word ('spontaneously active', 'active DA neurones'); not a subtype"),
        ("control", "closed-class phrasing word ('control striatum'); the experimental-control tag is not a subtype"),
        ("all", "closed-class quantifier ('all regions of neostriatum')"),
        ("both", "closed-class quantifier ('NA shell of both strains')"),
        ("region", "the word 'region' itself ('NAc Shell-region', 'cell body region')"),
        ("regions", "the word 'regions' itself ('all regions of neostriatum')"),
        ("intact", "closed-class phrasing word ('intact striatum'); the preparation tag is not a subtype"),
        ("containing", "closed-class phrasing word ('enkephalin-containing ...'); the partner word carries any subtype and is not listed"),
        ("mature", "maturation phrasing word; not a subtype"),
        ("classical", "typology phrasing word ('classical ...'); not a subtype"),
        ("from", "closed-class preposition ('MSNs from the NAc core')"),
        ("to", "closed-class preposition ('synaptic inputs to STN neurons')"),
        ("transient", "manipulation phrasing word ('transient inactivation of D1-MSNs'); the manipulation, not the cell type, is what the words name"),
        ("transiently", "manipulation phrasing word ('transiently inactivating D2-MSNs')"),
        ("inactivation", "manipulation phrasing word ('transient inactivation'); required by the full-set subregion=0 target (audit-SUBREGION statements whose only surviving words are manipulation words)"),
        ("inactivating", "manipulation phrasing word ('transiently inactivating D2-MSNs')"),
        ("chemogenetic", "manipulation phrasing word ('chemogenetic inhibition of iMSNs')"),
        ("inhibition", "manipulation phrasing word ('inhibition of SNr GABA neurons', 'chemogenetic inhibition')"),
        ("stimulation", "technique phrasing word ('deep brain stimulation')"),
        ("responsive", "technique phrasing word ('regions responsive to the deep brain stimulation')"),
        ("deep", "technique phrasing word (part of 'deep brain stimulation')"),
        ("and", "conjunction word, covered only when BOTH adjacent tokens are list terms of the same class ('dorsolateral and ventromedial GPe', 'soma and dendrites', 'left or right' with 'or'); never across region conjuncts, where the resolution may have dropped a part ('dorsal and ventral striatum' -> accumbens, 'nAc and DMS' -> accumbens: the audit's OTHER cases hinge on the bare conjunction)"),
        ("or", "disjunction word, covered only when BOTH adjacent tokens are list terms of the same class ('left or right nucleus accumbens')"),
    ],
    "species": [
        ("rat", "species check tag ('rat striatum', 'rat brain'); the species word is not a subtype"),
        ("mouse", "species check tag ('mouse ventral striatum')"),
        ("mice", "species check tag (irregular plural of mouse)"),
        ("mammalian", "species check tag ('mammalian striatum')"),
        ("strains", "strain tag ('NA shell of both strains'), the species class of the audit's inventory"),
    ],
    "side": [
        ("ipsilateral", "side word ('ipsilateral SNr'); laterality is not a subtype"),
        ("contralateral", "side word; laterality is not a subtype"),
        ("bilateral", "side word; laterality is not a subtype"),
        ("unilateral", "side word; laterality is not a subtype"),
        ("left", "side word ('left putamen'); laterality is not a subtype"),
        ("right", "side word ('right caudate'); laterality is not a subtype"),
    ],
    "preparation": [
        ("slices", "preparation word ('neostriatal slices', 'rat brain slices'); the preparation is not a subtype"),
    ],
    "subcellular compartment": [
        ("synapses", "subcellular-compartment word ('excitatory synapses of D1-MSNs'); the compartment is not the cell type"),
        ("synaptic", "subcellular-compartment word ('synaptic inputs to STN neurons')"),
        ("projections", "subcellular-compartment word ('D1-MSN projections')"),
        ("inputs", "subcellular-compartment word ('synaptic inputs')"),
        ("soma", "subcellular-compartment word ('soma and dendrites of the striatopallidal neuron')"),
        ("dendrites", "subcellular-compartment word ('soma and dendrites')"),
        ("excitatory", "subcellular-compartment word ('excitatory synapses')"),
        ("postsynaptic", "subcellular-compartment word ('postsynaptic nucleus accumbens neurons')"),
        ("body", "subcellular-compartment word ('cell body region of the dopamine neurons')"),
    ],
    "spelling": [
        ("intranucleus", "spelling variant: fused form of 'in + nucleus accumbens' (the audit's spelling class)"),
    ],
    "whole region or tissue, not a subtype": [
        ("brain", "whole-tissue word ('rat brain'); the resolved end's own label (UBERON brain) carries it - the audit's label-source-gap class (entities.jsonl holds UBERON:0000955 with label null, and r3-slice has no brain region)"),
        ("brains", "whole-tissue word, plural ('brains'); as 'brain'"),
        ("blood", "whole-tissue word ('blood platelets' resolved to platelet); the audit's whole-region-or-tissue class"),
    ],
}

CONJUNCTIONS = ("and", "or")
_TOKEN = re.compile(r"^[a-z0-9]+$")
PHRASING_CLASS = "function or marker phrasing"


def region_name_universe():
    """[(id, name)] of every registered region name: r3-slice regions (label + names) and the
    store's UBERON entity labels."""
    out = []
    with open(R6.SLICE, encoding="utf-8") as f:
        res = json.load(f)["resolution"]
    for r in res["regions"]:
        for n in [r["label"]] + list(r.get("names") or []):
            out.append((r["id"], n))
    for i, ns in R7.labels().items():
        if i.startswith("UBERON:"):
            for n in ns:
                out.append((i, n))
    return out


def cell_forms():
    """The registered cell-population NAME forms (r3-slice cell_populations' names arrays) - the
    short forms a subtype-naming term would take ('MSN', 'dSPN'), not the descriptive label words."""
    out = []
    with open(R6.SLICE, encoding="utf-8") as f:
        res = json.load(f)["resolution"]
    for r in res["cell_populations"]:
        out.extend((r["id"], n) for n in (r.get("names") or []))
    return out


def cell_names():
    """[(id, name)] of every registered cell-population name: the r3-slice cell names plus the
    store's CL: entity labels."""
    out = list(cell_forms())
    for i, ns in R7.labels().items():
        if i.startswith("CL:"):
            out.extend((i, n) for n in ns)
    return out


def validate_entries():
    fails = []
    seen = {}
    terms = [(cls, t) for cls, es in WORDLISTS.items() for t, _j in es]
    for cls, term in terms:
        if not _TOKEN.match(term):
            fails.append(f"{term}: not a lowercase token")
        if len(term) < 2:
            fails.append(f"{term}: shorter than two characters")
        if term in R6.NON_CONTENT:
            fails.append(f"{term}: a NON_CONTENT token needs no list")
        if term in seen:
            fails.append(f"{term}: duplicated (also under {seen[term]})")
        seen[term] = cls
    regions = region_name_universe()
    cells = cell_names()
    for cls, term in terms:
        # (a) a registered cell-population NAME form (or a token of one, beyond 3 letters) is a
        # subtype name, whatever its class
        for _i, n in cells:
            if term in R6.tokens(n.lower()) and len(term) > 3:
                fails.append(f"{term}: a token of the registered cell name {n!r}")
                break
        # (b) an acronym of a registered cell name that no region name shares
        if cls != PHRASING_CLASS:
            cell_hit = any(R7._sh(term, n) and len(n) > len(term) for _i, n in cells)
            region_hit = any(R7._sh(term, n) and len(n) > len(term) for _i, n in regions)
            if cell_hit and not region_hit:
                fails.append(f"{term}: Schwartz-Hearst matches a registered cell name and no region name")
        if cls == "abbreviation":
            if not any(R7._sh(term, n) and len(n) > len(term) for _i, n in regions):
                fails.append(f"{term}: no Schwartz-Hearst match in the registered region names")
    return fails, seen


def build():
    fails, seen = validate_entries()
    if fails:
        sys.exit("rsi7b_wordlists: the validator rejected the lists:\n  " + "\n  ".join(fails))
    entries = [{"class": cls, "term": term, "justification": j}
               for cls, es in WORDLISTS.items() for term, j in es]
    by_class = dict(sorted(collections.Counter(e["class"] for e in entries).items()))
    conj = sorted(t for t in CONJUNCTIONS if t in seen)
    return {
        "schema": "mechmap/p5-wordlists/v1",
        "generator": VERSION,
        "brief": "HANDOFF-2026-10-14c §5 W1, §6 T1b; the ruling of §1 option (a)",
        "entries": entries,
        "counts_by_class": by_class,
        "total_terms": len(entries),
        "conjunction_terms": conj,
        "conjunction_rule": ("'and'/'or' are covered only when both adjacent tokens are list terms "
                             "of the same class; implemented by rsi7b_rules.py"),
        "validation": {
            "no_subtype_terms": True,
            "note": ("every term passed: token form, uniqueness, not a NON_CONTENT token, not a "
                     "registered cell-name form or token, no Schwartz-Hearst match of a registered "
                     "cell name that no region name shares (the phrasing class exempt: its terms "
                     "are closed-class/relational words by construction), and - for the acronym "
                     "class - a Schwartz-Hearst match in the registered region names"),
        },
        "authoring": {
            "evidence": ("the tuning set's still-flagged kept-class mentions (rsi7 v1.0 flags joined "
                         "with the pinned audit's per-mention marks); brief correction C1 holds: no "
                         "per-statement holdout data was read (holdout.json carries statement ids "
                         "only)"),
            "holdout_sha256": R7.sha_file(os.path.join(R6.MM, "runs", "RSI-7b", "holdout.json")),
        },
        "note": ("written only by tools/rsi7b_wordlists.py; deterministic rebuild; no wall-clock "
                 "timestamp. The sha256 of this file is pinned by tools/rsi7b_rules.py"),
    }


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


def main(check=False):
    with R6.rsi5_scope():
        text = dump(build())
        if check:
            same = os.path.exists(OUT) and open(OUT, encoding="utf-8", newline="").read() == text
            print("rsi7b_wordlists --check:", "identical" if same else "DIFFERENT or missing")
            return 0 if same else 1
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(OUT, R6.MM)}: {len(WORDLISTS)} classes, "
              f"{sum(len(v) for v in WORDLISTS.values())} terms")
        print("sha256 " + R7.sha_file(OUT))
        return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
