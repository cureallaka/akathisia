# Akathisia Discovery Lab — Full Swarm Run Report

**Corpus:** 1,223 mechanistic pathway hypotheses (`akapath/pathways/`)
**Pipeline:** Pass B (Ground) → Pass C (Falsify) → Synthesis, via `swarm/orchestrator.mjs`
**Status: COMPLETE.** 1,223/1,223 B files, 1,223/1,223 C files, checkpoint fully closed, synthesis written.

---

## 1. Model configuration (and why it deviates from defaults)

| Tier | Harness default | Used | Reason |
|---|---|---|---|
| cheap (Pass B) | `z-ai/glm-5.3-flash` | **`deepseek/deepseek-v4.1-flash`** | glm-5.3-flash returned empty content on real Pass B payloads (all 4,096 output tokens consumed by reasoning); deepseek-v4.1-flash was the harness's documented fallback |
| mid (Pass C) | `anthropic/claude-fable-5-1` | **`openai/gpt-6-astra`** | fable-5-1 returned `finish_reason: content_filter` on 10/10 sample payloads (provider-side filter, HTTP 200, empty content). Documented fallback `claude-sonnet-4-20250514` is no longer a valid OpenRouter model ID. gpt-6-astra is the harness prompt's named escalation for a broken mid model |
| frontier (Synthesis) | `openai/gpt-6-astra` | unchanged | — |

**One code change (disclosed):** `swarm/router.mjs` cheap-tier `maxTokens: 4096 → 16384`.
Reason: deepseek-v4.1-flash needs ~3,000–4,600 reasoning + ~2,300–2,700 content tokens for real Pass B
payloads; at 4,096 it truncated mid-array and silently returned 0 edges. This is an operational output
budget, not an evidence tier or classification threshold; pass scripts and role contracts untouched.
Real cost impact: ≤ ~$1.

## 2. Pass results

### Pass B — Ground (cheap tier, 1,223 pathways)
| Metric | Value |
|---|---|
| Pathways with resolvable citation IDs (model called) | **106** |
| Short-circuited, no IDs (by design, $0) | 1,117 |
| **GROUNDED** (≥1 edge verdict GROUNDED) | **50** (47% of model-called) |
| Ungrounded (called, no GROUNDED edge) | 49 |
| MISREPRESENTED edges (claim doesn't match its citation) | **55** |
| Total edges produced | 532 |
| Errors | **0** |

Decision-rule check: errors 0% (limit 10%) ✓; grounded 47% (informational threshold 10%) ✓;
noEdges 92% — expected per the harness prompt ("the skeptic attacks mechanistic claims directly").

### Pass C — Falsify (gpt-6-astra, 1,223 calls)
| Verdict | Count | Share |
|---|---|---|
| WEAKENED | 852 | 69.7% |
| INSUFFICIENT | 351 | 28.7% |
| FALSIFIED | 20 | 1.6% |
| SURVIVES | 0 | 0% |
| errors / PARSE_ERROR | **0 / 0** | — |

- **Survival rate 98.4%** (WEAKENED + INSUFFICIENT). The harness prompt calls >60% "soft" — see honest
  reading below.
- **7,615 challenge edges** across all 1,223 pathways (avg 6.2/pathway): 382 critical, 6,669 major, 564 minor.
- Challenge polarity: INSUFFICIENT 3,826 · MIXED 2,771 · **CONTRADICTS 784** (real cited contradictions) · NULL_RESULT 234.
- 1,203 pathways entered synthesis.

**Honest reading of the 98.4% survival rate.** The prompt's 20–60% healthy band assumes a corpus where
citations are present to kill with. Here only 106/1,223 pathways have any resolvable citation; the
skeptic's contract explicitly forbids killing on absent evidence ("'No one has studied this' is
INSUFFICIENT, not CONTRADICTS"), so for the ~90% citation-free pathways the correct outcomes are
WEAKENED/INSUFFICIENT with challenges attached — which is what happened. SURVIVES = 0 (no pathway
fully exonerated) and 7,615 challenges (incl. 784 CONTRADICTS) indicate the skeptic was attacking, not
rubber-stamping. The survival number is high because the corpus is a hypothesis map, not an evidence
base — the synthesis executive summary says exactly this.

### Synthesis (frontier, 1 call, 294,318 input tokens — fit comfortably in the 1.05M context)
- **16 convergence clusters** (3 moderate, 13 weak — cluster memberships are representative, not exhaustive)
- **10 discriminating experiments**, 13 gaps, 19 contradictions
- **Top 5 by discovery value:** `cross-taper-to-low-affinity-d2-agent`, `dose-reduction-of-causative-agent`,
  `multi-agent-deprescribing-sequencing`, `dopaminergic-polypharmacy-burden-audit`, `liquid-compounded-microtapering`
- Moderate-strength clusters: *Exposure, receptor occupancy and transition kinetics* · *Serotonergic
  amplification and multi-target drug attribution* · *Central and peripheral adrenergic amplification*

**Executive summary (verbatim from synthesis output):**
> The supplied corpus is a broad hypothesis map, not 1,203 independently supported mechanisms: its most
> useful convergence is that exposure history, adaptation, anatomical compartment and the distinction
> between inner distress and visible movement may determine intervention effects. Clinical anchors favor
> careful causative-drug review and selected established adjuncts; most adenosine, cholinergic-state,
> glutamate, neurosteroid, immune and restorative claims remain mechanistic extrapolations, often from
> RLS, Parkinson disease or tardive dyskinesia. Representative cluster memberships are shown rather than
> an exhaustive record partition. Missing citations and dates prevent a genuine held-out validation,
> while aliases, unsupported biomarker classifiers and several sign or pharmacological errors limit
> confidence in the scores. Test first with prospective exposure-linked, component-resolved phenotyping,
> followed by controlled attribution studies separating central beta effects and selective 5-HT2A effects
> from peripheral feedback, H1 activity and sedation. Validate state-dependent circuit predictions
> preclinically before using experimental depletion, hormonal, immune or invasive interventions in patients.

## 3. Cost


| Component | Tokens (in/out) | Real cost |
|---|---|---|
| Pass B (106 calls, deepseek-v4.1-flash) | ~363k / ~547k | ≈ $0.50 |
| Pass C (1,223 calls + 2 retries, gpt-6-astra) | ~2.0M / ~2.3M | ≈ $188 |
| Synthesis (1 call, gpt-6-astra) | 294k / 12k | ≈ $3.60 |

**The router's own ledger recorded only $33.56 (6.0× undercount)** — it hardcodes $5/$20 per M for
gpt-6-astra; actual pricing is $10/$50 (plus prompt-cache effects), and ~540 Sep-17 ledger records were
lost to its daily midnight reset mid-run. The key endpoint was used as the real-time source of truth.


## 4. Anomalies & operational decisions

1. **Preflight env gap** — `OPENROUTER_API_KEY` was not inherited by the
   harness process tree; sourced per-invocation. No secret ever echoed.
2. **fable-5-1 content filter** — 10/10 sample payloads killed (`finish_reason: content_filter`, empty
   content, $0 usage, 2–3s responses). The skeptic contract alone passes the filter; contract+pathway
   trips it. Model unusable for Pass C on this corpus.
3. **Cheap-tier reasoning starvation** — both glm-5.3-flash and (at 4,096 tokens) deepseek-v4.1-flash
   returned truncated/empty Pass B content on real payloads. Fixed by the disclosed maxTokens raise;
   verified 4/4 edges parsed on the previously failing payload.
4. **Two transient provider errors** (`bdnf-trkb-signaling-restoration`,
   `beta2-adrenergic-gating-of-vta-nmda-plasticity`): OpenRouter 502 "provider overloaded" wrapped in
   HTTP 200, which the router's retry logic (429/5xx status-based) cannot see. Both retried
   automatically on `--resume` and completed with valid verdicts. Final error count: 0.
   `--resume`s continued exactly at the next pathway with zero duplicated work.
6. **Daily ledger reset mid-run** (UTC midnight) — pre-reset snapshot preserved at
   `swarm/runs/ledger-pre-midnight-snapshot.json`; cost truth maintained via the OpenRouter key/credits API.

## 5. Artifacts

- `swarm/runs/B/*.json` — 1,223 grounding results
- `swarm/runs/C/*.json` — 1,223 falsification results (verdict + challenges + raw model output)
- `swarm/runs/synthesis/synthesis.json` — clusters, experiments, gaps, contradictions, top-5, executive summary
- `swarm/runs/run-2026-09-18T02-00-10-557Z.json` — run record (resumed run)
- `swarm/runs/ledger-pre-midnight-snapshot.json` — Sep-17 ledger snapshot
- `swarm/runs/monitor.log` — per-10-min progress/spend log
- Diagnostic probes (kept for audit): `swarm/_probe_passC.mjs`, `swarm/_probe_filter.mjs`,
  `swarm/_probe_passB_raw.mjs`, `swarm/_inspect.mjs`, `swarm/_monitor_fullrun.ps1` (pre-existing
  `_probe_diag/_probe_passB/_probe_corpus/_preflight_model_check` untouched)
- Modified: `swarm/router.mjs` (one line, disclosed above)
