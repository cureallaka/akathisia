# The Four Akathisia Phenotypes

**Status: rating rubric.** This document is not an output of the pipeline — it is an *input
contract*. Every generator agent receives it verbatim and must rate each pathway against all
four phenotypes defined here. If this document is wrong, every score in `pathways/` is wrong.
Revise it deliberately; a change here invalidates prior ratings and should be followed by a
re-generation or re-rating pass.

> **Scope note.** Everything here is mechanistic hypothesis-generation for research use.
> It is not treatment guidance, and no score in this repository should be read as a
> recommendation to start, stop, or change any medication. Akathisia is dangerous — it carries
> a well-documented association with suicidality — and drug changes in a person experiencing it
> belong with a prescriber who knows the case.

---

## Why the split matters

Akathisia is not one thing wearing four hats. The four presentations differ in **receptor
occupancy state**, **direction of plasticity**, and **reversibility** — and those differences
are not cosmetic. They invert treatment response. The clearest proof is anticholinergics:
benztropine is genuinely useful in acute drug-induced akathisia and is a classic *aggravator*
of tardive syndromes. A scoring system that collapsed the two would average that into a
meaningless zero.

So the rule this repository enforces is: **one mechanism, four ratings**. A pathway is never
dropped for being useful in only one phenotype, and never promoted for being useful in one
while damaging in another.

---

## The discriminating axes

Every pathway must be reasoned through these seven axes. They are what actually separate the
phenotypes; naming the axis a pathway acts on is worth more than naming the drug.

| # | Axis | Why it separates the phenotypes |
|---|------|--------------------------------|
| 1 | **D2 occupancy state** | Blocked (acute), supersensitive/upregulated (tardive), abruptly unblocked (withdrawal), remodelled (chronic) |
| 2 | **Direction of plasticity** | None yet (acute) vs entrenched receptor/synaptic remodelling (tardive, chronic) |
| 3 | **Anticholinergic response** | Helps acute, classically worsens tardive — the sharpest single discriminator |
| 4 | **Presynaptic DA availability** | VMAT2 depletion helps tardive, plausibly worsens acute |
| 5 | **Noradrenergic tone** | High in acute and withdrawal; less central in tardive |
| 6 | **GABAergic reserve** | Intact in acute; depleted in withdrawal (especially benzodiazepine/alcohol) |
| 7 | **Neuroimmune / metabolic entrenchment** | Minimal in acute; increasingly implicated in chronic and tardive |

---

## ACUTE akathisia

**Time course.** Onset hours to days after starting, switching, or dose-increasing a D2
antagonist (antipsychotics, metoclopramide, prochlorperazine) or a serotonergic agent
(SSRI/SNRI initiation). Dose-related. Remits on dose reduction or discontinuation.

**Core mechanism (best-supported account).**
Acute D2 blockade removes D2-mediated inhibition from indirect-pathway striatal MSNs. The
indirect pathway over-drives, GPe is inhibited, STN is disinhibited, and SNr/GPi output rises —
producing the motor-restlessness component. In parallel, blockade of **mesocortical and
mesolimbic** D2/D3 in the ventral striatum and prefrontal cortex is thought to generate the
subjective, dysphoric, "cannot tolerate being still" component, which is the part patients
report as unbearable and which does not track the motor signs. The dissociation between the
inner and outer components is itself a mechanistic clue, and any pathway claiming to help
should say which component it addresses.

**Secondary contributors.** Locus coeruleus noradrenergic hyperactivity (the reason lipophilic
beta-blockers such as propranolol act at all); 5-HT2A-mediated inhibition of dopamine release in
the striatum (the reason 5-HT2A antagonists such as mirtazapine, mianserin and cyproheptadine
work, and part of why low-D2-affinity / high-5-HT2A antipsychotics are lower-risk); low serum
iron as a permissive factor for D2 hypofunction.

**Responds to.** Dose reduction; 5-HT2A antagonism; beta-blockade (lipophilic, CNS-penetrant);
anticholinergics (moderate, better where parkinsonism coexists); benzodiazepines (symptomatic
relief, not mechanistic repair).

**Does not respond to / risks.** VMAT2 inhibition is mechanistically the wrong direction — it
further reduces presynaptic dopamine on top of postsynaptic blockade. Dopamine agonists risk
psychiatric destabilisation in the population most likely to be on D2 antagonists.

**Rating guidance.** Score `+4`/`+5` only for pathways addressing D2-blockade-driven signalling,
or for the noradrenergic / 5-HT2A modulators that have human evidence. Score negative for
anything that further depletes presynaptic dopamine.

---

## TARDIVE akathisia

**Time course.** Emerges after months to years of exposure, or on dose *reduction* of a
long-standing agent. Persists after the drug is stopped — frequently for years, sometimes
permanently. Paradoxically masked by dose increases, which is the trap that drives escalation.

**Core mechanism.**
Chronic D2 blockade drives **postsynaptic D2 receptor upregulation and supersensitivity** in the
striatum. When occupancy falls — a missed dose, a taper, a switch — the supersensitive receptor
population meets normal dopamine and responds excessively. Beyond simple receptor counting, the
better-supported modern account adds **maladaptive corticostriatal synaptic plasticity**, loss or
dysfunction of **striatal GABAergic interneurons**, and cumulative **oxidative and mitochondrial
injury** from chronic catecholamine turnover and neuroleptic-associated free-radical load. The
plasticity component is why the syndrome outlives the drug: the receptor state is reversible in
principle, the remodelling much less so.

**Responds to.** VMAT2 inhibition (valbenazine, deutetrabenazine, tetrabenazine) — the only
approach with regulatory-grade evidence in tardive syndromes, working by reducing presynaptic
dopamine available to supersensitive receptors. Amantadine and Ginkgo biloba have supporting but
weaker evidence. Antioxidant and mitochondrial strategies are mechanistically coherent and
under-tested.

**Worsened by.** Anticholinergics — a well-established aggravator, and the single most important
asymmetry against acute akathisia. Also worsened, in the long run, by the dose escalation that
transiently suppresses it.

**Rating guidance.** Score `+4`/`+5` for VMAT2-directed and plasticity / oxidative-repair
pathways. Score `-2`/`-3` for anticholinergic mechanisms. A pathway that only reduces symptoms
by re-occupying D2 should be scored low here, with its masking effect stated explicitly in
`risks`.

---

## WITHDRAWAL akathisia

**Time course.** Days to weeks after discontinuation, taper, or dose reduction. Not limited to
antipsychotics — the same picture follows SSRI/SNRI, benzodiazepine, gabapentinoid and opioid
withdrawal. Usually self-limiting over weeks to months, but a meaningful fraction fails to
resolve and converts into the chronic phenotype. That conversion is the clinically important
event, and pathways should be rated partly on whether they plausibly prevent it.

**Core mechanism.**
Abrupt removal of a chronic ligand unmasks the adaptations built to oppose it. For D2
antagonists this is the same supersensitivity as tardive, revealed rather than developed — which
is why withdrawal and tardive akathisia share so much of their pathway profile, and why
withdrawal akathisia that fails to remit is often reclassified as tardive. Withdrawal adds
mechanisms tardive does not have: **glutamatergic rebound** (NMDA/AMPA upregulation during
chronic suppression, unopposed on removal), a **noradrenergic surge** shared with the classic
withdrawal syndromes, and — decisively for benzodiazepine and alcohol cases — **GABA-A receptor
downregulation and subunit reconfiguration**, leaving a genuine inhibitory deficit that no
dopaminergic intervention addresses.

**Responds to.** Reinstatement and slow hyperbolic taper (the mechanistically obvious answer,
and the one most often skipped); alpha-2 agonists and beta-blockade for the noradrenergic
component; glutamatergic dampening; GABAergic support where the withdrawal is from a GABAergic
drug.

**Rating guidance.** This is the phenotype where **causal drug class matters most**. A pathway
that repairs GABA-A deficit deserves a high withdrawal score with an explicit note that it
applies to GABAergic withdrawal specifically. Use the `phenotype_ratings[].caveat` field rather
than averaging the distinction away.

---

## CHRONIC / PERSISTENT akathisia

**Time course.** Defined here as continuing beyond **six months**, usually arriving via
unresolved withdrawal or tardive akathisia, and frequently persisting with the offending agent
long gone. The least-studied phenotype and the one with the least evidence per unit of
suffering — which makes it the highest-value target in this repository.

**Core mechanism (most uncertain — state uncertainty explicitly).**
The best current account is entrenchment rather than a distinct lesion: the tardive plasticity
substrate plus **sustained neuroinflammatory / microglial activation**, **HPA-axis
dysregulation**, **disrupted sleep architecture** (which independently lowers the threshold for
restlessness), and a **sensitised interoceptive-salience network** — insula and anterior
cingulate — that may sustain the subjective torment after the striatal driver has faded. That
last component predicts something useful: in chronic akathisia the inner and outer symptoms can
fully decouple, so interventions aimed only at motor output may do nothing for the part that is
actually intolerable.

**Responds to.** Nothing reliably, which is the honest answer and should be reflected in
conservative confidence values. Mechanistically coherent and under-tested candidates:
neuroinflammatory modulation, mitochondrial and redox support, sleep-architecture repair,
neurosteroid restoration, and network-level approaches. Speculative pathways are welcome here —
that is the point of the repository — but must be labelled with low `evidence_tier` and honest
`confidence`, not dressed up.

**Rating guidance.** Reward pathways that are **restorative rather than suppressive**: those
that plausibly return the system toward baseline rather than adding a second blockade on top of
the first. A pathway that is flat-positive across all four phenotypes and restorative here is
exactly the profile the composite score is built to surface.

---

## The asymmetries, in one table

These rows are what the ratings must reproduce. If a generator agent produces a pathway whose
ratings contradict a row here, the reviewer should challenge it.

| Mechanism | Acute | Tardive | Withdrawal | Chronic |
|---|---|---|---|---|
| D2 antagonist dose increase | worsens (cause) | masks, worsens long-run | resolves acutely, entrenches | masks |
| Anticholinergic | helps | **worsens** | mixed | mixed / unclear |
| VMAT2 inhibition | **wrong direction** | **helps (best evidence)** | helps | plausible |
| 5-HT2A antagonism | helps | plausible | plausible | plausible |
| Beta-blockade (lipophilic) | helps | weak | helps | weak |
| Benzodiazepine | symptomatic | symptomatic | helps, but adds dependence | symptomatic, risky |
| GABA-A restoration | neutral | neutral | **helps (GABAergic withdrawal)** | plausible |
| Glutamatergic dampening | plausible | plausible | **helps (rebound)** | plausible |
| Antioxidant / mitochondrial | weak | **plausible-to-helps** | plausible | **plausible** |
| Neuroinflammatory modulation | weak | plausible | plausible | **plausible** |
| Iron repletion (if deficient) | helps | plausible | plausible | plausible |
| Sleep-architecture repair | mild | mild | helps | **helps** |

---

## How to rate (mechanics)

For each phenotype emit an integer `effect` and a `confidence` in `[0,1]`:

| `effect` | Meaning |
|---|---|
| `+5` | Strongly ameliorates; addresses a core driver of this phenotype |
| `+4` | Clearly ameliorates |
| `+3` | Ameliorates |
| `+2` | Modestly ameliorates — the threshold that counts toward **breadth** |
| `+1` | Marginal or symptomatic-only relief |
| `0` | Neutral / no plausible effect |
| `-1` | Theoretical risk of worsening |
| `-2` | Worsens |
| `-3` | Markedly worsens; contraindicated in this phenotype |

Two rules that are easy to get wrong:

1. **`0` means neutral, not unknown.** If you do not know, use `0` with a low `confidence` and
   say so in `rationale`. Unknown is not the same as no effect, and the scorer treats them
   differently.
2. **Symptomatic masking is not amelioration.** A pathway that suppresses the outward signs
   while leaving the driver untouched caps at `+1` and must say so.

See [SCORING.md](SCORING.md) for how these four numbers become a composite — in particular why
breadth is rewarded and why a single `-3` outweighs several `+3`s.
