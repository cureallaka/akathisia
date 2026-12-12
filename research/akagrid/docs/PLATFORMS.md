# Platform decision — where outsourced compute should run

Written 2026-09-18, before any account exists; revised the same day after a
verification pass (the first draft carried prices no vendor had published —
see "Corrections"). Prices marked **verified** were read from the vendor's
pricing page on 2026-09-18; everything else is as published elsewhere and
must be re-read at activation. The question is narrow: **which platform can
an agent drive headlessly, with credits, safely, today?**

## The matrix

| Platform | Agent-drivable (headless API/CLI) | Prices | Data control | Verdict |
|---|---|---|---|---|
| **Modal** | **Yes — best in class.** Jobs are plain Python; `modal run` from this machine; token once via `modal setup` (OAuth) or env vars. | **Verified.** Per-second: T4 $0.59/h · L4 $0.80/h · A10 $1.10/h · L40S $1.95/h · A100-40GB $2.10/h · A100-80GB $2.50/h · RTX PRO 6000 $3.03/h · H100 $3.95/h · H200 $4.54/h · B200 $6.25/h · B300 $7.10/h. CPU $0.047/core-h, memory $0.008/GiB-h. Starter plan: **$30/month free compute**, 10 concurrent GPUs, 100 containers, **1 TiB volume storage free**. | Jobs run in containers we define; volumes persist weights and packs; open-weight serving means no third-party *model* API — Modal itself is still a third-party infrastructure provider (see `docs/DATA_EGRESS.md`). | **PRIMARY.** Purpose-built for exactly this: the agent writes a script, runs it, reads logs, iterates. The free tier covers every job currently queued. |
| **Verda** (ex-DataCrunch, rebranded 2025-11-17) | **Yes, verified.** CLI has an `--agent` flag with `-o json`, env-var auth (`VERDA_CLIENT_ID` / `VERDA_CLIENT_SECRET`), MCP server and agent skills. | **Verified.** On-demand / spot: A100-80GB $1.74 / $0.87 · A100-40GB $1.26 / $0.63 · L40S $1.45 / $0.73 · RTX 6000 Ada $1.10 / $0.55 · RTX A6000 $0.60 / $0.30 · H100 $3.35 / $1.67 · H200 $4.37 / $2.19 · B200 $6.49 / $3.24. Spot is exactly 50% of on-demand. | Our own VMs and volumes; Finland/Iceland regions. | **RESERVE for sustained campaigns.** Spot is ~2–3× under Modal on the same silicon, on-demand only ~1.2–1.4×. It is instance-shaped — you pay while idle, you manage the VM, spot can be reclaimed — so it earns its ops cost only when a campaign runs for days at a time. Nothing queued today does. |
| RunPod | Good (REST/GraphQL, pods + serverless) | Not verified this pass. | Our containers, SSH-able pods | Reserve, same niche as Verda. Compare at activation, not before. |
| Kaggle | Adequate (headless `kaggle kernels push`; ~30 GPU-h/week free, as published) | Free | Kernels run Google-side with data attached; session caps | Free lane for throwaway experiments on **open data only**. Never for corpus passes. |
| HF Jobs | Good (`hf jobs uv run`, pay-per-minute) | Not verified this pass. | Private dataset repos | Alternate when a job is HF-ecosystem-shaped. |
| **Colab (consumer)** | **No.** No public headless API; browser-first, session-capped, ToS-hostile to automation | Free / Pro | Google-side notebook session we can't drive via API | **REJECT for agent use.** Anything an agent could do in Colab it does better on Modal. |
| Colab Enterprise | Yes (Vertex AI) | GCP pricing | Full GCP project + IAM + billing | Only if GCP credits materialize. Heavyweight duplicate of the Modal path. |
| **DeepNote** | **No.** Notebook/app-management API, no batch orchestration story | ~$31+/user/mo | Notebook sessions | **REJECT.** Wrong shape: a collaborative notebook product, not a job runner. |
| Vast.ai / Lambda | Yes (API) | Often cheapest interruptible | Self-managed instances | Tertiary. More ops per job than Modal; reserve for very long cheap campaigns. |

## The decision rule

1. **Default everything to Modal.** If a job runs as a Python function, it
   runs there, for seconds or hours, at per-second cost, from the free tier
   until it is exhausted.
2. **Sustained campaigns (days of GPU time) go to Verda spot** — and only
   then, because that is where the 2–3× shows up and where someone will be
   watching instances anyway. RunPod/Vast stay in reserve if Verda capacity or
   regions disappoint.
3. **Kaggle for free experiments on open data** that fit its caps.
4. **Colab and DeepNote: do not connect.** Both lack the agent-facing control
   plane; forcing it (browser automation, unofficial hacks) buys fragility and
   ToS risk for zero capability gain.
5. **Re-evaluate at $500 total spend** or at the first sustained campaign,
   whichever comes first.

## Modal specifics the jobs rely on

- GPU strings accepted by `gpu=`: `T4`, `L4`, `A10`, `L40S`, `A100`,
  `A100-40GB`, `A100-80GB`, `RTX-PRO-6000`, `H100`, `H200`, `B200`, `B300`;
  `:n` for multi-GPU. `lib/runrec.MODAL_USD_PER_SEC` carries the prices.
- **Billing is container lifetime**, not call time: model download and load
  count. Every job caches weights on the `akagrid-hf-cache` volume so that
  cost is paid once.
- The entrypoint file is imported inside the container too. Module-level code
  in a job must be container-safe; local-only imports (`lib`, cureallaka)
  happen inside the local entrypoint.

## Credit mechanics (how "spend my credits" actually works)

- The user creates the account(s) and either approves a spend limit or tops up
  credits; the agent receives only a token/key with no billing privileges.
- Keys live in `~/.modal.toml` or machine env vars, never in any git repo.
  `.gitignore` blocks `.env`/`*.token`/`*.key` defensively.
- Every run record carries its estimated and measured cost (`runs/README.md`),
  so spend is auditable line by line.

## Corrections (2026-09-18 verification pass)

The first draft listed Verda at "A100 ≈ $0.25/h, H100 ≈ $0.80/h, 3–10× under
Modal". The vendor's page says $1.74/h and $3.35/h on demand (half that on
spot). The "bulk lane" promotion rested on those numbers and is withdrawn;
Verda is a reserve with a real but modest spot advantage. Modal's prices in the
first draft were correct. The draft also dated itself in the future
(2026-09-25/30); dates now match the commit.
