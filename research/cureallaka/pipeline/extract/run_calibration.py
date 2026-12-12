#!/usr/bin/env python3
"""Calibration runner - the locked batch arm over the hand-trimmed calibration set.

    python pipeline/extract/run_calibration.py            # real run
    python pipeline/extract/run_calibration.py --dry-run  # no network, no key

Reads ``data/processed/calibration_set.json`` (the human-trimmed output of
``select_calibration.py``), sends each user's step 0 document through the
extraction prompt on the locked batch configuration, and produces the material
the CALIBRATION.md hand-check needs:

    data/processed/review_packets/<hash>.<model>.md   <- what the reviewer reads
    data/processed/profiles_calibration/<hash>.<model>.json
    data/processed/profiles_calibration/_failed/<hash>.<model>.txt
    data/processed/calibration_privacy_flags.json
    data/processed/calibration_diff.md                (only if a frontier arm is run)
    pipeline/extract/runs/<date>_calibration.json     (committed, content-free)

The review packet is the primary artifact as of the run-4+ protocol: one per
user, carrying the extracted profile, the source document with the profile's
``corpus_refs`` resolved and marked, and both privacy pre-scans' flags for that
profile. Marked items are the precision surface; the unmarked remainder is the
recall surface.

Inter-model agreement is retired as a gate (CALIBRATION.md, 2026-08-22, after
three iterations): the reference is the source document, not another model. The
differ stays in as a diagnostic for material prompt changes and runs only when a
frontier arm is asked for explicitly. It gates nothing.

It does not grade extraction quality. That is the maintainer's checklist pass in
CALIBRATION.md, against the source documents.

Constraint 6 - the prompt is a versioned, locked-in-the-making artifact:
``profile_prompt.md`` is loaded verbatim from the file, everything after the
``## SYSTEM PROMPT`` line, and its sha256 goes in the run log. The runner may
strip markdown fences off a response mechanically (and records that it did); it
may not touch the prompt. If output breaks in any way a fence strip does not
fix, that is a finding to report, not a prompt to edit.

Privacy: the default and only destination for raw corpus text is the Anthropic
Messages API, the destination scoped in docs/EXTRACTION.md §11. One exception
exists, owner-authorized 2026-08-22 and mechanically fenced: the ``openrouter``
provider (the ``stealth/ox-alpha`` experiment arm) may receive REDDIT documents
only - Reddit posts are fully public and pseudonymized at step 0, while the
Facebook corpus comes from a semi-closed group and never leaves the Anthropic
boundary. The runner hard-refuses to start if an openrouter-provider model is
requested and any loaded document's platform is not ``reddit``. API keys
(``ANTHROPIC_API_KEY``, ``OPENROUTER_API_KEY``) come from the environment and
are never written to any output.

REQUEST SHAPE IS NOT UNIFORM ACROSS MODELS, and temperature reaches the models
that still take it the long way round. The locked configuration specifies
temperature 0; two things get in the way.

1. Sampling parameters were removed from the Opus 5 generation - ``temperature``
   on ``claude-opus-5`` is rejected with a 400. It is not sent there.
2. ``anthropic`` 1.x dropped ``temperature`` from ``messages.create`` altogether,
   for every model. Haiku 4.5 still accepts it on the wire, so the batch arm
   sends it through ``extra_body``. If a future API version drops sampling for
   4.5-era models too, that call returns a 400 and the runner reports it on the
   first request rather than quietly running the batch arm at the default
   temperature - which would cost the calibration its reproducibility.

What was actually sent per model is recorded in ``request_policy`` in the run
log rather than left implicit. See MODELS below.
"""

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
import random
import re
import sys
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.step0_identity import git_head_sha  # noqa: E402

PROMPT_PATH = Path(__file__).resolve().parent / "profile_prompt.md"
SYSTEM_PROMPT_MARKER = "## SYSTEM PROMPT"

# Per-model request policy. `sampling` records whether this model's generation
# still accepts temperature; the runner sends temperature=0 only where it does,
# and only via extra_body (the SDK no longer types the parameter).
# Prices are USD per million tokens, for the run log's cost line only.
# `prefill` records whether the model accepts an assistant-turn `{` prefill, the
# v0.4.0 runner contract's fix for fence-wrapping. Measured 2026-08-22: both
# Sonnet generations reject it - "This model does not support assistant message
# prefill. The conversation must end with a user message." (400). Only Haiku 4.5
# still takes one, and Haiku is retired from the batch arm. Where prefill is
# unavailable the runner falls back to the sanctioned mechanical fence strip and
# says so in the run log.
MODELS = {
    "claude-haiku-4-5-20251001": {
        "role": "batch",  # retired from the batch arm after run 2 (CALIBRATION.md)
        "sampling": True,  # Haiku 4.5 accepts temperature
        "prefill": True,
        "thinking": None,
        "max_tokens": 16000,
        "price_in": 1.00,
        "price_out": 5.00,
    },
    "claude-sonnet-4-6": {
        # RETIRED from the batch role 2026-08-25 (maintainer adjudication,
        # CALIBRATION.md): third consecutive prompt version violating
        # explicitly-stated rules (question-as-symptom with the rule's own
        # example present; causative kept against an explicit denial;
        # period-merge) - the same grounds Haiku was retired on after run 2.
        # Kept in the registry for diffs against historical profiles.
        "role": "batch",
        "sampling": True,  # measured: temperature accepted
        "prefill": False,  # measured: 400
        # Sent explicitly, never left implicit. Omitting `thinking` happens to
        # mean disabled on this generation, but the locked batch configuration
        # (CALIBRATION.md; profile_prompt.md runner contract) requires the
        # disabled state to be stated on the wire and recorded in the run log,
        # so a future generation change cannot flip the arm's reasoning mode
        # silently - which is exactly what happened to Sonnet 5 in run 3.
        "thinking": {"type": "disabled"},
        "max_tokens": 16000,
        "price_in": 3.00,
        "price_out": 15.00,
    },
    "claude-sonnet-5": {
        "role": "batch",
        "sampling": False,  # measured: "`temperature` is deprecated for this model"
        "prefill": False,  # measured: 400
        # Omitting `thinking` means opposite things on the two Sonnet
        # generations - measured 2026-08-22 on an identical prompt: 4.6 omitted
        # == disabled (5 output tokens both ways), 5 omitted == adaptive (13 vs
        # 3). Left implicit, run 3 truncated 14 of 21 Sonnet 5 calls at 16000
        # and compared a reasoning model against a non-reasoning one. Disabled
        # explicitly so the two batch candidates differ only by model.
        "thinking": {"type": "disabled"},
        "max_tokens": 16000,
        "price_in": 3.00,
        "price_out": 15.00,
    },
    "claude-opus-5": {
        # THE PINNED VERIFICATION-LANE MODEL as of 2026-08-25 (maintainer
        # adjudication, CALIBRATION.md): clean sweep on the run-6 finding
        # users where sonnet-4-6 failed. Note for the record: this generation
        # rejects sampling parameters, so runs are not bit-reproducible; the
        # pinned id + logged prompt sha is the reproducibility anchor.
        "role": "batch",  # was frontier_reference; no frontier arm remains
        "sampling": False,  # temperature/top_p/top_k removed on this generation
        "prefill": False,  # thinking models cannot be prefilled
        "thinking": {"type": "adaptive"},  # on by default; stated for the log
        # Thinking tokens count against max_tokens. At 16000 the 2026-08-22 run
        # truncated mid-JSON on the four largest documents (stop_reason
        # max_tokens) while every Haiku call finished comfortably. This ceiling
        # is not a generation setting - raising it does not change how the model
        # extracts, so profiles produced at 16000 and at 64000 stay comparable.
        "max_tokens": 64000,
        "price_in": 5.00,
        "price_out": 25.00,
    },
    "stealth/ox-alpha": {
        # Experiment arm, owner-authorized 2026-08-22: the anonymous OpenRouter
        # stealth model (community fingerprinting points at Zhipu GLM-5.3).
        # REDDIT DOCUMENTS ONLY - the provider is anonymous and retains prompts,
        # so it may never see the semi-closed-group Facebook corpus; the runner
        # enforces this before the first request. Free during the preview
        # window (verified via /models: $0/$0). A reasoning model whose
        # reasoning cannot be disabled and bills against max_tokens; ~7 min/call
        # measured on a small synthetic doc, so runs are slow, sequential, and
        # well inside any published rate limit.
        "role": "batch",
        "provider": "openrouter",
        "sampling": True,  # openai-style temperature accepted (measured)
        "prefill": False,  # no assistant prefill on the chat completions path
        "thinking": None,  # always-on reasoning; no control surface exposed
        # Raised 30000 -> 60000 -> 100000 for the full Reddit pass (2026-08-23):
        # reasoning bills against the cap; at 60000 two ~350k-token giants
        # truncated mid-JSON (~54k reasoning + ~6k emitted). Listing's output
        # ceiling is 131,072. Not a generation setting (see the opus comment
        # above); free tier.
        "max_tokens": 100000,
        "price_in": 0.0,
        "price_out": 0.0,
    },
    "z-ai/glm-5.3-flash": {
        # THE POST-WINDOW EXTRACTOR (2026-08-26). Ox Alpha's free preview
        # closed with the v0.6.0 re-extraction at 94% FB / 58% RD; Z.AI then
        # confirmed Ox Alpha as GLM-5.3-series, so this listing is the same
        # lab's small/fast sibling - not the same weights as ox-alpha, and NOT
        # assumed equivalent to it. A model swap mid-working-set is a
        # constraint-6 pipeline-parameter change: validated on the same
        # comparability core the v0.6.0 anchor gate used, diffed against the
        # ox arm, recorded, before it touches the residual.
        # Platform allowlist: same maintainer decision as ox-alpha (2026-08-23,
        # CALIBRATION.md) - Reddit by default, Facebook only when passed
        # explicitly. Z.AI is a named lab rather than an anonymous stealth
        # endpoint, which narrows the retention unknown but does not remove it.
        "role": "batch",
        "provider": "openrouter",
        "sampling": True,  # openai-style temperature (supported_parameters)
        "prefill": False,  # no assistant prefill on the chat completions path
        "thinking": None,  # see `reasoning` - controllable here, unlike ox
        # Ox's reasoning was always-on with no control surface. This listing
        # exposes one, so the state is stated on the wire rather than left to
        # a provider default that could flip under us (the Sonnet 5 run-3
        # lesson). Enabled, because the 82% of working set v2 this run has to
        # sit beside was extracted by a reasoning arm.
        "reasoning": {"enabled": True},
        # Free on ox, so nobody could ask for a seed. This one takes one, and
        # temperature is already 0: as close to a reproducible extraction as
        # any hosted arm in this project has offered. Logged with the prompt
        # sha as the constraint-6 reproducibility anchor. Meaningless without
        # the provider pin below - see it.
        "seed": 0,
        # PINNED TO Z.AI, no fallbacks. Measured 2026-08-26 via GET
        # /models/z-ai/glm-5.3-flash/endpoints: six providers serve this
        # listing and OpenRouter picked a decentralized compute network for
        # the first smoke call. Unpinned routing would have broken four
        # things at once:
        #   privacy   - corpus text scattered across six third-party hosts
        #               instead of the one lab the maintainer decision names;
        #   context   - Io Net serves 262k, and the largest FB document is
        #               ~545k tokens; that user fails silently on some routes
        #               and succeeds on others;
        #   price     - three of the six charge 2x ($0.15/$0.50);
        #   repro     - different serving stacks and quantizations, so the
        #               seed above means nothing across a fallback.
        # Z.AI is the model's own lab, the cheap tier, 1.048M context, and a
        # dated snapshot (z-ai/glm-5.3-flash-20260826) rather than a moving
        # alias. `data_collection` is left unset deliberately: setting "deny"
        # would silently re-route to whoever qualifies, which is the failure
        # mode this pin exists to prevent.
        "provider_routing": {"only": ["Z.AI"], "allow_fallbacks": False},
        # Reasoning bills against the cap here as it did on ox; the listing's
        # ceiling is 131,072 and the ox pass settled at 100000 after two
        # ~350k-token giants truncated at 60000. Same ceiling, same reason.
        # Not a generation setting: profiles produced at different caps stay
        # comparable (see the opus comment above).
        "max_tokens": 100000,
        # Verified via GET /api/v1/models, 2026-08-26: $0.075/M in,
        # $0.25/M out, $0.015/M cached in. 1.31M context. Re-verified
        # 2026-09-30 (V0.7-PLAN.md §4 step 3): the launch discount has ended -
        # Z.AI now $0.15/M in, $0.50/M out, same dated snapshot
        # z-ai/glm-5.3-flash-20260826. Cost line only; not a wire setting.
        "price_in": 0.15,
        "price_out": 0.50,
    },
}

# Full-pass resilience (openrouter path only): transient failures retry with
# backoff inside the call; a run-level abort trips after this many CONSECUTIVE
# quota 429s so a daily-cap exhaustion ends the run cleanly instead of
# burning through the remaining queue - --resume continues it next day.
OPENROUTER_RETRIES = 3
OPENROUTER_BACKOFF_S = 30
QUOTA_ABORT_AFTER = 8

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_TIMEOUT_S = 900  # measured 416s on a small doc; reasoning is slow


def provider(model):
    return MODELS[model].get("provider", "anthropic")

def thinks(model):
    """Whether this arm actually reasons - `{"type": "disabled"}` is not thinking."""
    cfg = MODELS[model]["thinking"]
    return bool(cfg) and cfg.get("type") != "disabled"


# Above this ceiling the SDK wants a streamed request so a long generation
# cannot trip the HTTP timeout. Streaming does not change the response.
STREAM_ABOVE = 16000

# The arms run by default. ONE arm: the locked configuration in
# CALIBRATION.md - claude-opus-5 as of 2026-08-25 (sonnet-4-6 retired, see
# its registry entry). The reference is the source document, not another
# model; diffs are diagnostics that gate nothing.
DEFAULT_MODELS = ("claude-opus-5",)

# Privacy pre-scan, second pass (CALIBRATION.md checklist 3, added after run 2's
# name leak): any contiguous run of this many words from the user's own source
# document appearing in a free-text field of their profile. v0.4.0 makes free
# text paraphrase-only; `name_raw` is the sole sanctioned verbatim field and is
# exempt.
VERBATIM_NGRAM = 5
VERBATIM_EXEMPT_FIELDS = ("name_raw",)

# Diff report - the arrays matched across models, and the fields the pass bar
# is computed over. Schema v0.3 split `dechallenge_events.agent` into
# name_raw/name_normalized, so every entry type now keys the same way.
MATCH_ARRAYS = {
    "interventions_tried": ("name_normalized", "name_raw"),
    "exposure_reports": ("name_normalized", "name_raw"),
    "causative_agents": ("name_normalized", "name_raw"),
    "dechallenge_events": ("name_normalized", "name_raw"),
}
LOAD_BEARING = {
    "interventions_tried": (
        "outcome_class",
        "causative_agent_status_at_time",
        "confounded_by_dechallenge",
    ),
    "exposure_reports": ("akathisia_response",),
    "dechallenge_events": ("direction",),
    "causative_agents": (),
}
PASS_BAR = 0.10  # CALIBRATION.md: <10% cheap-vs-frontier disagreement on a field

# CALIBRATION.md, added after run 1: a field rate is computed over matched pairs
# only, so it describes nothing useful when few entries match at all. The entity
# match rate is the share of the union of normalized keys that both models
# produced, and it is barred on the two entry types below.
MATCH_RATE_BAR = 0.75
MATCH_RATE_BARRED = ("interventions_tried", "dechallenge_events")


# --- prompt loading (verbatim; constraint 6) -----------------------------------


def load_system_prompt(path=PROMPT_PATH):
    """Everything after the `## SYSTEM PROMPT` line, byte for byte."""
    raw = path.read_text(encoding="utf-8")
    offset = 0
    system = None
    for line in raw.splitlines(keepends=True):
        offset += len(line)
        if line.startswith(SYSTEM_PROMPT_MARKER):
            system = raw[offset:]
            break
    if system is None:
        raise SystemExit("no '{}' line in {}".format(SYSTEM_PROMPT_MARKER, path))
    if not system.strip():
        raise SystemExit("system prompt section of {} is empty".format(path))
    match = re.search(r"^version:\s*(\S+)\s*$", raw, re.MULTILINE)
    version = match.group(1) if match else None
    status = "LOCKED" if re.search(r"^status:\s*LOCKED", raw, re.MULTILINE) else "DRAFT"
    digest = hashlib.sha256(system.encode("utf-8")).hexdigest()
    return system, version, status, digest


# --- response handling ---------------------------------------------------------

FENCE_RE = re.compile(r"^\s*```[a-zA-Z0-9_-]*\s*\n(.*?)\n\s*```\s*$", re.DOTALL)


def strip_fences(text):
    """Mechanically remove a markdown fence wrapper. Returns (text, stripped)."""
    match = FENCE_RE.match(text)
    if match:
        return match.group(1), True
    return text, False


def response_text(message):
    """Concatenate the text blocks. Thinking blocks are not output."""
    return "".join(b.text for b in message.content if getattr(b, "type", None) == "text")


def strip_trailing_commas(text):
    """Remove commas sitting immediately before a closing } or ].

    THE SECOND SANCTIONED MECHANICAL REPAIR, added 2026-08-26 alongside the
    fence strip and on the same grounds: it fixes a syntax artifact of the
    emission, never content, and the runner records that it did. Measured on
    z-ai/glm-5.3-flash's first full Reddit pass - 2 of 1,469 responses (0.14%)
    closed a structurally complete profile with a comma after the final
    `notes` value. Python names the defect itself: "Illegal trailing comma
    before end of object".
    Discarding an otherwise perfect extraction over one comma loses real
    users; repairing it silently would be worse, so every repair is counted
    per call and in the run totals.

    String-literal aware - a comma inside `notes` prose is never touched, and
    neither is one followed by anything but whitespace and a closer. Applied
    ONLY after a plain parse has already failed, so a well-formed response is
    never rewritten. Returns (text, commas_removed).
    """
    out = []
    i = 0
    n = len(text)
    removed = 0
    while i < n:
        char = text[i]
        if char == '"':
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    break
                j += 1
            out.append(text[i:j + 1])
            i = j + 1
            continue
        if char == ",":
            k = i + 1
            while k < n and text[k] in " \t\r\n":
                k += 1
            if k < n and text[k] in "}]":
                removed += 1
                i += 1
                continue
        out.append(char)
        i += 1
    return "".join(out), removed


def parse_profile(text):
    """(profile, fence_stripped, commas_stripped); profile is None if it will
    not parse even after both sanctioned mechanical repairs."""
    body, stripped = strip_fences(text)
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        repaired, removed = strip_trailing_commas(body)
        if not removed:
            return None, stripped, 0
        try:
            parsed = json.loads(repaired)
        except json.JSONDecodeError:
            return None, stripped, 0
        if not isinstance(parsed, dict):
            return None, stripped, removed
        return parsed, stripped, removed
    if not isinstance(parsed, dict):
        return None, stripped, 0
    return parsed, stripped, 0


# --- API call ------------------------------------------------------------------


def build_request(model, system, doc_text):
    cfg = MODELS[model]
    kwargs = {
        "model": model,
        "max_tokens": cfg["max_tokens"],
        "system": system,
        "messages": [{"role": "user", "content": doc_text}],
    }
    if cfg["sampling"]:
        # anthropic 1.x removed `temperature` from messages.create for every
        # model; Haiku 4.5 still honours it on the wire.
        kwargs["extra_body"] = {"temperature": 0}
    if cfg["thinking"]:
        kwargs["thinking"] = dict(cfg["thinking"])
    if cfg["prefill"]:
        # v0.4.0 runner contract: prefill `{` so output shape cannot be fenced.
        # Only models that accept an assistant turn get one; see MODELS.
        kwargs["messages"].append({"role": "assistant", "content": "{"})
    return kwargs


class _ORBlock:
    type = "text"

    def __init__(self, text):
        self.text = text


class _ORUsage:
    def __init__(self, usage):
        self.input_tokens = usage.get("prompt_tokens", 0)
        self.output_tokens = usage.get("completion_tokens", 0)


class _ORMessage:
    """Shim: an OpenRouter chat completion wearing the Anthropic message shape."""

    def __init__(self, payload):
        choice = payload["choices"][0]
        self.content = [_ORBlock(choice["message"].get("content") or "")]
        self.usage = _ORUsage(payload.get("usage") or {})
        finish = choice.get("finish_reason")
        self.stop_reason = {"stop": "end_turn", "length": "max_tokens"}.get(
            finish, finish
        )


def call_openrouter(model, system, doc_text, abort=None):
    """One extraction call via OpenRouter's chat completions endpoint.

    Stdlib only. Transient failures (429, 5xx, timeouts, connection drops)
    retry up to OPENROUTER_RETRIES times with linear backoff + jitter - polite
    persistence, not hammering; non-transient HTTP errors return immediately.
    An `abort` threading.Event (set on run-level quota exhaustion) stops
    retries early.
    """
    import http.client
    import urllib.error
    import urllib.request

    cfg = MODELS[model]
    payload = {
        "model": model,
        "max_tokens": cfg["max_tokens"],
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": doc_text},
        ],
    }
    # Optional wire fields, sent only where the listing takes them, so adding
    # a model that does cannot change the request shape of one that does not.
    # Both are recorded in the run log's request_policy, never left implicit.
    if cfg.get("reasoning") is not None:
        payload["reasoning"] = cfg["reasoning"]
    if cfg.get("seed") is not None:
        payload["seed"] = cfg["seed"]
    if cfg.get("provider_routing") is not None:
        payload["provider"] = cfg["provider_routing"]
    data = json.dumps(payload).encode("utf-8")
    error = "openrouter: no attempt made"
    for attempt in range(1, OPENROUTER_RETRIES + 1):
        if abort is not None and abort.is_set():
            return None, "aborted before attempt {} ({})".format(attempt, error)
        req = urllib.request.Request(
            OPENROUTER_URL,
            data=data,
            headers={
                "Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                "Content-Type": "application/json",
            },
        )
        transient = False
        try:
            with urllib.request.urlopen(req, timeout=OPENROUTER_TIMEOUT_S) as resp:
                body = json.load(resp)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:300]
            except Exception:  # noqa: BLE001
                pass
            error = "openrouter http {}: {}".format(exc.code, detail)
            transient = exc.code == 429 or exc.code >= 500
        except urllib.error.URLError as exc:
            error = "openrouter connection error: {}".format(exc.reason)
            transient = True
        except TimeoutError:
            error = "openrouter timeout after {}s".format(OPENROUTER_TIMEOUT_S)
            transient = True
        except (http.client.HTTPException, OSError, ValueError) as exc:
            # Dropped mid-body reads (http.client.IncompleteRead - an
            # HTTPException, not an OSError), reset connections, and
            # malformed/truncated JSON bodies (ValueError). One IncompleteRead
            # escaped this function and killed the whole concurrency-24 pass;
            # every body-read failure is transient here.
            error = "openrouter response read failed: {}: {}".format(
                type(exc).__name__, exc)
            transient = True
        else:
            if body.get("error"):
                err = body["error"]
                error = "openrouter error: {}".format(err)
                code = err.get("code") if isinstance(err, dict) else None
                transient = code in (429, 502, 503)
            elif not body.get("choices"):
                error = "openrouter returned no choices"
                transient = True
            else:
                return _ORMessage(body), None
        if not transient or attempt == OPENROUTER_RETRIES:
            return None, error
        time.sleep(OPENROUTER_BACKOFF_S * attempt + random.uniform(0, 10))
    return None, error


def call_model(client, model, system, doc_text, abort=None):
    """One extraction call. Returns (message, error_string)."""
    if provider(model) == "openrouter":
        return call_openrouter(model, system, doc_text, abort=abort)

    import anthropic

    kwargs = build_request(model, system, doc_text)
    try:
        if kwargs["max_tokens"] > STREAM_ABOVE:
            with client.messages.stream(**kwargs) as stream:
                return stream.get_final_message(), None
        return client.messages.create(**kwargs), None
    except anthropic.NotFoundError as exc:
        return None, "model not found: {}".format(exc)
    except anthropic.BadRequestError as exc:
        return None, "bad request: {}".format(exc)
    except anthropic.AuthenticationError as exc:
        return None, "authentication failed: {}".format(exc)
    except anthropic.RateLimitError as exc:
        return None, "rate limited (SDK retries exhausted): {}".format(exc)
    except anthropic.APIStatusError as exc:
        return None, "api error {}: {}".format(exc.status_code, exc.message)
    except anthropic.APIConnectionError as exc:
        return None, "connection error: {}".format(exc)


def extract_one(client, model, system, doc_text, doc, abort=None):
    """Call, parse, retry once on parse failure. Returns a per-call record."""
    record = {
        "model": model,
        "attempts": 0,
        "fence_stripped": False,
        "commas_stripped": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "stop_reason": None,
        "status": None,
        "error": None,
    }
    raw = None
    for attempt in (1, 2):
        record["attempts"] = attempt
        message, error = call_model(client, model, system, doc_text, abort=abort)
        if error:
            record["status"] = "api_error"
            record["error"] = error
            return record, None, raw
        record["input_tokens"] += message.usage.input_tokens
        record["output_tokens"] += message.usage.output_tokens
        record["stop_reason"] = message.stop_reason
        if message.stop_reason == "refusal":
            details = getattr(message, "stop_details", None)
            record["status"] = "refusal"
            record["error"] = "refused ({})".format(getattr(details, "category", None))
            return record, None, raw
        raw = response_text(message)
        if MODELS[model]["prefill"]:
            raw = "{" + raw  # put back the prefilled opening brace
        profile, stripped, commas = parse_profile(raw)
        record["fence_stripped"] = record["fence_stripped"] or stripped
        record["commas_stripped"] = record.get("commas_stripped", 0) + commas
        if profile is not None:
            record["status"] = "ok"
            if message.stop_reason == "max_tokens":
                record["error"] = "hit max_tokens ({}) - output may be truncated".format(
                    MODELS[model]["max_tokens"]
                )
            # The model's copies of these are never authoritative.
            for field in ("user_hash", "platform", "identity_scope"):
                profile[field] = doc[field]
            # Prompt v0.5.0: models cite item numbers; profiles on disk carry
            # the full refs. An integer naming no item stays visible as an
            # "item:<n>" string and surfaces as an unresolved ref downstream.
            resolved, unresolvable = resolve_int_refs(profile, doc)
            record["int_refs_resolved"] = resolved
            record["int_refs_unresolvable"] = unresolvable
            return record, profile, raw
        if message.stop_reason == "max_tokens":
            # The JSON is unparseable because it was cut off, not because the
            # model got it wrong. An identical retry truncates identically and
            # bills for the privilege - raise the ceiling and resume instead.
            record["status"] = "truncated"
            record["error"] = "output hit max_tokens ({}) and the JSON is incomplete".format(
                MODELS[model]["max_tokens"]
            )
            return record, None, raw
        record["status"] = "parse_failure"
        record["error"] = "response did not parse as one JSON object"
    return record, None, raw


def resolve_int_refs(profile, doc):
    """Map integer item numbers in corpus_refs arrays to full corpus_ref strings.

    Prompt v0.5.0 has models cite `n` instead of transcribing base64 refs (15 of
    390 transcribed refs in run 4 were corrupted). Applied in place. Integers
    with no matching item become "item:<n>" strings - present, visibly wrong,
    and counted as unresolved by the packet renderer. Legacy string refs pass
    through untouched. Returns (resolved, unresolvable) counts.
    """
    n_to_ref = {
        item.get("n"): item.get("corpus_ref")
        for item in (doc.get("items") or [])
        if item.get("n") is not None
    }
    resolved = unresolvable = 0

    def walk(node):
        nonlocal resolved, unresolvable
        if isinstance(node, dict):
            refs = node.get("corpus_refs")
            if isinstance(refs, list):
                out = []
                for ref in refs:
                    if isinstance(ref, bool) or not isinstance(ref, (int, str)):
                        out.append(ref)
                        continue
                    if isinstance(ref, str):
                        out.append(ref)
                        continue
                    target = n_to_ref.get(ref)
                    if target is None:
                        out.append("item:{}".format(ref))
                        unresolvable += 1
                    else:
                        out.append(target)
                        resolved += 1
                node["corpus_refs"] = out
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(profile)
    return resolved, unresolvable


# --- privacy pre-scan ----------------------------------------------------------


def walk_strings(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from walk_strings(value, "{}.{}".format(path, key) if path else key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk_strings(value, "{}[{}]".format(path, i))
    elif isinstance(node, str):
        yield path, node


WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)


def words(text):
    """Lowercase word tokens, punctuation discarded.

    Punctuation-insensitive on purpose: a quote that survived with a comma moved
    is still a verbatim lift, and this pass is meant to over-flag.
    """
    return WORD_RE.findall(text.lower())


def verbatim_overlap(profile, doc_text, n=VERBATIM_NGRAM):
    """Free-text fields of one profile that reproduce >=n consecutive source words.

    Catches the run 2 failure by mechanism rather than by name: the leak arrived
    inside a verbatim quote, and a name-matching pass only finds names it already
    knows.
    """
    source = words(doc_text)
    if len(source) < n:
        return []
    grams = {tuple(source[i:i + n]) for i in range(len(source) - n + 1)}
    hits = []
    for path, value in walk_strings(profile):
        if path.rsplit(".", 1)[-1] in VERBATIM_EXEMPT_FIELDS:
            continue
        toks = words(value)
        i = 0
        while i <= len(toks) - n:
            if tuple(toks[i:i + n]) not in grams:
                i += 1
                continue
            # Extend the match as far as it stays a source n-gram.
            end = i + n
            while end < len(toks) and tuple(toks[end - n + 1:end + 1]) in grams:
                end += 1
            hits.append({
                "field": path,
                "words": end - i,
                "span": " ".join(toks[i:end]),
            })
            i = end
    return hits


def privacy_prescan(profiles, pseudonym_map_path):
    """Flag display names that survived into an emitted profile.

    Automated pre-scan, not a verdict: it finds literal name overlap only, and a
    paraphrase that still re-identifies someone will not trip it. Every hit needs
    a human to look at it, and so does every profile that produced none.
    """
    if not pseudonym_map_path.exists():
        return None, "pseudonym map not found at {}".format(pseudonym_map_path)
    mapping = json.loads(pseudonym_map_path.read_text(encoding="utf-8"))
    names = sorted({
        str(entry.get("display_name") or "").strip()
        for entry in mapping.values()
        if " " in str(entry.get("display_name") or "").strip()
    })
    # Match on word boundaries, not bare substrings. Short two-token display
    # names hide inside ordinary prose: one in FB run 3, and on the
    # 2026-08-26 glm pass "Al Ru" fired four times inside "feel like" and
    # "Ty Green" once inside "scattered white-matter injury". Five flags,
    # five false positives - and a scan that cries wolf is worse than a
    # quiet one, because the next real leak gets waved through as "probably
    # another substring". The lookarounds reject an adjacent word character
    # on either side, so "Al Ru's" and "(Al Ru)" still flag while "feel
    # like" does not.
    #
    # Nothing is discarded: a substring hit that fails the boundary test is
    # reported under `substring_only`, so tightening the scan cannot hide a
    # match it used to make. Adjudicate those by eye; never assume.
    lowered = [(name, name.lower(),
                re.compile(r"(?<!\w)" + re.escape(name.lower())
                           + r"(?!\w)"))
               for name in names]
    flags = []
    substring_only = []
    for key, profile in sorted(profiles.items()):
        fields = list(walk_strings(profile))
        blob = "\n".join(value for _, value in fields).lower()
        if not blob:
            continue
        for name, name_low, pattern in lowered:
            if name_low not in blob:
                continue
            for path, value in fields:
                low = value.lower()
                if name_low not in low:
                    continue
                hit = {
                    "profile": key,
                    "field": path,
                    "display_name": name,
                    "looks_anonymous_placeholder": name.startswith("Anonymous"),
                }
                (flags if pattern.search(low) else substring_only).append(hit)
    return {
        "names_scanned": len(names),
        "profiles_scanned": len(profiles),
        "flags": flags,
        "substring_only": substring_only,
        "substring_only_note": "the display name appears inside a longer "
                               "word (e.g. 'Al Ru' within 'feel like'); "
                               "retained for audit, not counted as a flag",
    }, None


def scan_surface(doc):
    """All source prose one profile could have quoted from: the subject's items
    AND their context blocks (doc format v2) - a lifted span from a parent post
    is a quote of someone ELSE's disclosure and must flag like any other."""
    parts = []
    for item in doc.get("items") or []:
        parts.append(item.get("text") or "")
        for ctx_key in ("in_reply_to", "thread_root"):
            ctx = item.get(ctx_key)
            if isinstance(ctx, dict) and ctx.get("text"):
                parts.append(ctx["text"])
    return " ".join(parts)


def verbatim_prescan(profiles, docs):
    """Second privacy pass over every emitted profile (CALIBRATION.md checklist 3)."""
    rows = []
    for key, profile in sorted(profiles.items()):
        user_hash = key.split(".", 1)[0]
        entry = docs.get(user_hash)
        if entry is None:
            continue
        doc_text = scan_surface(entry[1])
        hits = verbatim_overlap(profile, doc_text)
        if hits:
            rows.append({
                "profile": key,
                "spans": sorted(hits, key=lambda h: -h["words"]),
                "longest_span_words": max(h["words"] for h in hits),
            })
    return {
        "ngram": VERBATIM_NGRAM,
        "exempt_fields": list(VERBATIM_EXEMPT_FIELDS),
        "profiles_scanned": len(profiles),
        "profiles_with_overlap": len(rows),
        "flags": rows,
    }


# --- diff report ---------------------------------------------------------------


def entry_key(entry, key_fields):
    for field in key_fields:
        value = entry.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip().lower()
    return "<unkeyed>"


def group_by_key(entries, key_fields):
    grouped = {}
    for entry in entries or []:
        if isinstance(entry, dict):
            grouped.setdefault(entry_key(entry, key_fields), []).append(entry)
    return grouped


def diff_user(batch, frontier):
    """Per-array comparison of one user's two profiles."""
    result = {"_cross_field": cross_field_placements(batch, frontier)}
    for array, key_fields in MATCH_ARRAYS.items():
        left = group_by_key(batch.get(array), key_fields)
        right = group_by_key(frontier.get(array), key_fields)
        matched = 0
        field_stats = {f: [0, 0] for f in LOAD_BEARING[array]}  # [pairs, disagreements]
        disagreements = []
        for key in sorted(set(left) | set(right)):
            lefts, rights = left.get(key, []), right.get(key, [])
            for a, b in zip(lefts, rights):
                matched += 1
                for field in LOAD_BEARING[array]:
                    field_stats[field][0] += 1
                    if a.get(field) != b.get(field):
                        field_stats[field][1] += 1
                        disagreements.append({
                            "entry": key,
                            "field": field,
                            "batch": a.get(field),
                            "frontier": b.get(field),
                        })
            # A key on one side only is already reported as unmatched; only a
            # differing count on a key both models produced is news here.
            if lefts and rights and len(lefts) != len(rights):
                disagreements.append({
                    "entry": key,
                    "field": "<entry count>",
                    "batch": len(lefts),
                    "frontier": len(rights),
                })

        def unmatched(grouped, keys):
            # Carry name_raw alongside the key: an entry unmatched only because
            # one model normalized the name and the other did not is a
            # normalization finding, not a missing entry, and the reviewer
            # cannot tell them apart from the key alone.
            out = []
            for key in sorted(keys):
                raws = sorted({str(e.get("name_raw") or "") for e in grouped[key]})
                out.append({"key": key, "name_raw": [r for r in raws if r]})
            return out

        result[array] = {
            "matched": matched,
            "only_batch": unmatched(left, set(left) - set(right)),
            "only_frontier": unmatched(right, set(right) - set(left)),
            # Key-level counts, for the entity match rate. `matched` above counts
            # pairs and can exceed the shared-key count when one model splits an
            # agent into several entries; the rate is defined on keys.
            "keys": {
                "both": len(set(left) & set(right)),
                "batch_only": len(set(left) - set(right)),
                "frontier_only": len(set(right) - set(left)),
            },
            "field_stats": field_stats,
            "disagreements": disagreements,
        }
    return result


def cross_field_placements(batch, frontier):
    """Keys the two models filed under different entry types.

    A role disagreement (a drug the batch arm calls causative and the reference
    arm calls an exposure) shows up as an unmatched entry in BOTH arrays, so it
    depresses two match rates while looking like two independent misses. Counted
    here in its own right.
    """
    def placement(profile):
        out = {}
        for array, key_fields in MATCH_ARRAYS.items():
            for entry in profile.get(array) or []:
                if isinstance(entry, dict):
                    out.setdefault(entry_key(entry, key_fields), set()).add(array)
        return out

    left, right = placement(batch), placement(frontier)
    rows = []
    for key in sorted(set(left) & set(right)):
        if left[key] != right[key]:
            rows.append({
                "entry": key,
                "batch": sorted(left[key]),
                "frontier": sorted(right[key]),
            })
    return rows


def entity_match_rates(per_user):
    """Per entry type: shared keys / union of keys, across all users."""
    acc = {a: [0, 0, 0] for a in MATCH_ARRAYS}
    for arrays in per_user.values():
        for array, data in arrays.items():
            if array not in MATCH_ARRAYS:
                continue
            keys = data["keys"]
            acc[array][0] += keys["both"]
            acc[array][1] += keys["batch_only"]
            acc[array][2] += keys["frontier_only"]
    out = {}
    for array, (both, bonly, fonly) in acc.items():
        union = both + bonly + fonly
        out[array] = {
            "both": both,
            "batch_only": bonly,
            "frontier_only": fonly,
            "union": union,
            "rate": (both / union) if union else None,
            "barred": array in MATCH_RATE_BARRED,
        }
    return out


def render_diff(per_user, batch_model, frontier_model):
    totals = {}
    for arrays in per_user.values():
        for array, data in arrays.items():
            if array not in MATCH_ARRAYS:
                continue
            for field, (pairs, bad) in data["field_stats"].items():
                acc = totals.setdefault("{}.{}".format(array, field), [0, 0])
                acc[0] += pairs
                acc[1] += bad
    rates = entity_match_rates(per_user)

    lines = [
        "# Calibration diff - batch model vs. frontier reference",
        "",
        "- batch model: `{}`".format(batch_model),
        "- frontier reference: `{}`".format(frontier_model),
        "- users with both profiles: {}".format(len(per_user)),
        "",
        "Entries are matched across the two profiles by `name_normalized`, falling back to",
        "`name_raw` — every entry type keys the same way as of schema v0.3. Unmatched",
        "entries appear on one side only and are listed per user below.",
        "",
        "One entry can be unmatched for two quite different reasons: one model extracted",
        "something the other missed, or both extracted it and only one normalized the name.",
        "The `name_raw` shown beside each unmatched key separates those cases - identical",
        "raw names on both sides is a normalization disagreement (checklist 8), not a miss.",
        "",
        "## Entity match rate (headline)",
        "",
        "Share of the union of normalized keys that BOTH models produced. CALIBRATION.md",
        "bar: **>={:.0%}** on `interventions_tried` and `dechallenge_events`. Read this".format(
            MATCH_RATE_BAR),
        "table first — the field rates below are computed over matched pairs only, so a",
        "field-rate pass sitting on a low match rate certifies nothing.",
        "",
        "| entry type | both | batch only | frontier only | union | match rate | bar |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for array in MATCH_ARRAYS:
        r = rates[array]
        if r["rate"] is None:
            verdict, shown = "n/a", "n/a"
        else:
            shown = "{:.1%}".format(r["rate"])
            if not r["barred"]:
                verdict = "not barred"
            else:
                verdict = "PASS" if r["rate"] >= MATCH_RATE_BAR else "**UNDER**"
        lines.append("| `{}` | {} | {} | {} | {} | {} | {} |".format(
            array, r["both"], r["batch_only"], r["frontier_only"], r["union"], shown, verdict))

    lines += [
        "",
        "## Load-bearing disagreement rates",
        "",
        "CALIBRATION.md pass bar: **<{:.0%}** of matched entries per field.".format(PASS_BAR),
        "",
        "| field | matched pairs | disagreements | rate | pass bar |",
        "|---|---:|---:|---:|---|",
    ]
    for field in sorted(totals):
        pairs, bad = totals[field]
        rate = (bad / pairs) if pairs else 0.0
        verdict = "n/a" if not pairs else ("PASS" if rate < PASS_BAR else "**OVER**")
        lines.append(
            "| `{}` | {} | {} | {:.1%} | {} |".format(field, pairs, bad, rate, verdict)
        )

    cross = [(u, r) for u, a in sorted(per_user.items()) for r in a["_cross_field"]]
    lines += [
        "",
        "## Cross-field placements",
        "",
        "The same normalized key filed under different entry types by the two models -",
        "a role disagreement, not a missed extraction. Each one shows up as an unmatched",
        "entry in BOTH arrays above, so it depresses two match rates while looking like",
        "two independent misses. **{} across {} user(s).**".format(
            len(cross), len({u for u, _ in cross})),
        "",
    ]
    if cross:
        lines += ["| user | entry | batch | frontier |", "|---|---|---|---|"]
        for user_hash, row in cross:
            lines.append("| `{}` | `{}` | {} | {} |".format(
                user_hash, row["entry"],
                ", ".join("`{}`".format(a) for a in row["batch"]),
                ", ".join("`{}`".format(a) for a in row["frontier"])))
    else:
        lines.append("None.")

    lines += ["", "## Per user", ""]
    for user_hash in sorted(per_user):
        arrays = per_user[user_hash]
        lines.append("### `{}`".format(user_hash))
        lines.append("")
        for array in MATCH_ARRAYS:
            data = arrays[array]
            lines.append(
                "- **{}** - matched {}, only-batch {}, only-frontier {}".format(
                    array, data["matched"], len(data["only_batch"]), len(data["only_frontier"])
                )
            )
            for side in ("batch", "frontier"):
                for item in data["only_{}".format(side)]:
                    raws = ", ".join("`{}`".format(r) for r in item["name_raw"])
                    lines.append(
                        "  - only in {}: `{}`{}".format(
                            side, item["key"], " (name_raw {})".format(raws) if raws else ""
                        )
                    )
            for item in data["disagreements"]:
                lines.append(
                    "  - `{}` / `{}`: batch `{}` vs frontier `{}`".format(
                        item["entry"], item["field"], item["batch"], item["frontier"]
                    )
                )
        lines.append("")
    return "\n".join(lines) + "\n"

# --- review packets -------------------------------------------------------------
# CALIBRATION.md (run 4+): the gate is direct human review of each profile against
# its source document, so the runner's primary artifact is one packet per user -
# the profile, the source doc with the profile's corpus_refs resolved and marked,
# and both privacy pre-scans' flags for that profile attached. The unmarked
# remainder of the source doc is the recall surface (checklist item 2): what the
# profile ignored is only visible if the cited items are distinguishable from the
# uncited ones.

# Elements are labelled by the first of these fields they carry, so a citation
# reads as "propranolol" rather than as a bare JSON path.
LABEL_FIELDS = ("name_raw", "name_normalized", "symptom", "mention", "state")


def element_label(element):
    """A short human label for one profile element that carries corpus_refs."""
    if not isinstance(element, dict):
        return None
    for field in LABEL_FIELDS:
        value = element.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    month = element.get("month")
    if month is not None:
        return "month {}".format(month)
    return None


def collect_citations(profile):
    """Every corpus_ref in a profile -> the elements citing it.

    Returns (by_ref, total_refs) where by_ref maps a corpus_ref string to a list
    of {"path", "label"} - the containing element's JSON path and its label.
    """
    by_ref = {}
    total = 0

    def walk(node, path=""):
        nonlocal total
        if isinstance(node, dict):
            refs = node.get("corpus_refs")
            if isinstance(refs, list):
                label = element_label(node)
                for ref in refs:
                    if not isinstance(ref, str):
                        continue
                    total += 1
                    by_ref.setdefault(ref, []).append({
                        "path": path or "(root)",
                        "label": label,
                    })
            for key, value in node.items():
                if key == "corpus_refs":
                    continue
                walk(value, "{}.{}".format(path, key) if path else key)
        elif isinstance(node, list):
            for i, value in enumerate(node):
                walk(value, "{}[{}]".format(path, i))

    walk(profile)
    return by_ref, total


def render_packet(user_hash, model, profile, doc, prompt_meta, name_flags, verbatim_flags):
    """One reviewer-facing markdown packet. Contains patient text - never committed."""
    items = doc.get("items") or []
    by_ref, total_refs = collect_citations(profile)
    item_refs = {item.get("corpus_ref") for item in items}
    unresolved = sorted(ref for ref in by_ref if ref not in item_refs)
    cited_items = sum(1 for item in items if item.get("corpus_ref") in by_ref)

    out = []
    add = out.append
    add("# Review packet - {} ({})".format(user_hash, model))
    add("")
    add("Reviewer checklist: pipeline/extract/CALIBRATION.md, "
        "section \"Human review (the gate)\".")
    add("Contains raw patient text. Gitignored; never commit, never paste elsewhere.")
    add("")
    add("| | |")
    add("|---|---|")
    add("| user_hash | `{}` |".format(user_hash))
    add("| platform | {} |".format(doc.get("platform")))
    add("| identity_scope | {} |".format(doc.get("identity_scope")))
    add("| source items | {} ({} cited, {} unmarked) |".format(
        len(items), cited_items, len(items) - cited_items))
    add("| profile corpus_refs | {} ({} distinct) |".format(total_refs, len(by_ref)))
    add("| unresolved refs | {} |".format(len(unresolved)))
    add("| model | `{}` |".format(model))
    add("| prompt | v{} ({}), sha256 `{}` |".format(
        prompt_meta["version"], prompt_meta["status"], prompt_meta["sha"][:12]))
    add("")

    # 1. Privacy - checklist item 4. Both scans, always stated, including the
    #    clean case: "no flags" is something the reviewer must be told, not
    #    something they infer from an absent section.
    add("## 1. Privacy pre-scans (checklist 4)")
    add("")
    add("Automated flags, not verdicts. An identifying flag is a violation; an")
    add("innocuous lifted phrase is a defect note. A clean scan is not a clearance -")
    add("neither pass can tell whether a paraphrase still re-identifies someone.")
    add("")
    add("**Display-name scan** (names from the pseudonym map in any profile field):")
    add("")
    if name_flags is None:
        add("- SCAN DID NOT RUN - adjudicate by hand.")
    elif not name_flags:
        add("- no flags.")
    else:
        for flag in name_flags:
            add("- **{}** in field `{}`{}".format(
                flag["display_name"], flag["field"],
                " (anonymous placeholder)" if flag["looks_anonymous_placeholder"] else ""))
    add("")
    add("**Verbatim-overlap scan** ({} or more consecutive source words in a "
        "free-text field; `name_raw` exempt):".format(VERBATIM_NGRAM))
    add("")
    if not verbatim_flags:
        add("- no flags.")
    else:
        for span in verbatim_flags:
            add("- `{}` - {} words: {}".format(
                span["field"], span["words"], json.dumps(span["span"], ensure_ascii=False)))
    add("")

    # 2. The profile as emitted, after the runner's identity overwrite.
    add("## 2. Extracted profile")
    add("")
    add("```json")
    add(json.dumps(profile, indent=2, ensure_ascii=False))
    add("```")
    add("")

    # 3. Refs that cite nothing in this user's document. A ref the source does
    #    not contain is a fabricated or mangled citation - checklist item 7's
    #    failure mode, and one a spot-check of three refs can easily miss.
    add("## 3. Unresolved corpus_refs")
    add("")
    if not unresolved:
        add("None - every `corpus_ref` in the profile names an item in this document.")
    else:
        add("**These refs name no item in this user's document.** Each is a fabricated")
        add("or mangled citation, not a reading-comprehension question:")
        add("")
        for ref in unresolved:
            citing = by_ref[ref]
            add("- `{}` - cited by {}".format(ref, ", ".join(
                "`{}`{}".format(c["path"], " ({})".format(c["label"]) if c["label"] else "")
                for c in citing)))
    add("")

    # 4. The source document, chronological, with citations resolved onto it.
    #    CITED items check precision (does the item say what was extracted from
    #    it); the unmarked remainder checks recall.
    add("## 4. Source document, refs resolved")
    add("")
    add("`CITED` = at least one profile element points at this item. Unmarked items")
    add("are the recall surface: read them for stated outcomes, dechallenge events and")
    add("causative attributions the profile left out (checklist 2).")
    add("")
    for item in items:
        ref = item.get("corpus_ref")
        citing = by_ref.get(ref) or []
        n = item.get("n")
        add("### item {}. {} - {} {}".format(
            n if n is not None else "?",
            "CITED" if citing else "unmarked",
            item.get("kind") or "?",
            "(depth {})".format(item.get("depth")) if item.get("depth") is not None else "",
        ))
        add("")
        add("- `corpus_ref`: `{}`".format(ref))
        add("- thread: `{}`{}".format(
            item.get("thread_ref"),
            ", reply to `{}`".format(item["parent_ref"]) if item.get("parent_ref") else ""))
        add("- posted: {} | reactions: {}".format(
            item.get("created_at"), item.get("reactions")))
        if citing:
            add("- cited by:")
            for c in citing:
                add("  - `{}`{}".format(
                    c["path"], " - {}".format(c["label"]) if c["label"] else ""))
        add("")
        # Doc format v2: show the reviewer exactly the context the model saw.
        for ctx_key, ctx_label in (("in_reply_to", "in reply to"),
                                   ("thread_root", "thread root")):
            ctx = item.get(ctx_key)
            if not isinstance(ctx, dict):
                continue
            if ctx.get("by_subject"):
                add("*{}: the subject's own item {}.*".format(
                    ctx_label, ctx.get("item_n")))
                add("")
                continue
            ctx_text = (ctx.get("text") or "").strip()
            add("*{} ({}, {}, context - not extractable):*".format(
                ctx_label, ctx.get("kind") or "?", ctx.get("created_at")))
            add("")
            add(">> " + "\n>> ".join(ctx_text.splitlines())
                if ctx_text else ">> *(no text)*")
            add("")
        text = (item.get("text") or "").strip()
        add("> " + "\n> ".join(text.splitlines()) if text else "> *(no text)*")
        add("")
    return "\n".join(out) + "\n"


def write_packets(out_dir, user_hashes, models, profiles, docs,
                  prompt_meta, privacy, verbatim):
    """One packet per emitted profile. Returns the list of paths written."""
    name_by_profile = {}
    if privacy is not None:
        for flag in privacy["flags"]:
            name_by_profile.setdefault(flag["profile"], []).append(flag)
    verbatim_by_profile = {}
    if verbatim is not None:
        for row in verbatim["flags"]:
            verbatim_by_profile[row["profile"]] = row["spans"]

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for user_hash in user_hashes:
        entry = docs.get(user_hash)
        if entry is None:
            continue
        for model in models:
            key = "{}.{}".format(user_hash, model)
            profile = profiles.get(key)
            if profile is None:
                continue
            path = out_dir / "{}.md".format(file_key(key))
            path.write_text(
                render_packet(
                    user_hash, model, profile, entry[1], prompt_meta,
                    None if privacy is None else name_by_profile.get(key, []),
                    verbatim_by_profile.get(key, []),
                ),
                encoding="utf-8",
            )
            written.append(path)
    return written

# --- main ----------------------------------------------------------------------


def file_key(key):
    """A user.model key as a filename: provider-prefixed model ids carry a
    '/' (stealth/ox-alpha), which write_text would treat as a directory."""
    return key.replace("/", "_")


def load_calibration_set(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("candidates", payload) if isinstance(payload, dict) else payload
    hashes = []
    for row in rows:
        user_hash = row["user_hash"] if isinstance(row, dict) else row
        if user_hash not in hashes:
            hashes.append(user_hash)
    return hashes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--processed", default=str(REPO_ROOT / "data" / "processed"))
    ap.add_argument("--raw", default=str(REPO_ROOT / "data" / "raw"))
    ap.add_argument("--set", dest="set_path", default=None,
                    help="default: <processed>/calibration_set.json")
    ap.add_argument("--models", nargs="+", default=list(DEFAULT_MODELS),
                    help="default: {}".format(", ".join(DEFAULT_MODELS)))
    ap.add_argument("--dry-run", action="store_true",
                    help="resolve inputs and print the plan; no network, no key needed")
    ap.add_argument("--resume", action="store_true",
                    help="skip user/model pairs already written; rebuild the reports over all of them")
    ap.add_argument("--pseudonym-map", default="pseudonym_map.json",
                    help="display-name map filename under --raw "
                         "(reddit runs: pseudonym_map_reddit.json)")
    ap.add_argument("--openrouter-platforms", default="reddit",
                    help="platforms an openrouter-provider arm may receive "
                         "(comma list; default reddit; facebook added by "
                         "owner decision 2026-08-23, see CALIBRATION.md)")
    ap.add_argument("--max-tokens", type=int, default=None,
                    help="raise this run's output ceiling above the model "
                         "registry's value, for documents whose extraction "
                         "truncates at the default. Not a generation setting "
                         "- raising it does not change how the model extracts "
                         "(see the MODELS comments), so profiles produced at "
                         "different ceilings stay comparable. Recorded in the "
                         "run log as an explicit override, never silent.")
    ap.add_argument("--concurrency", type=int, default=1,
                    help="parallel in-flight calls; >1 allowed only for "
                         "openrouter-only runs (default 1)")
    args = ap.parse_args()

    if args.concurrency < 1:
        raise SystemExit("--concurrency must be >= 1")
    if args.concurrency > 1 and any(provider(m) == "anthropic" for m in args.models):
        raise SystemExit(
            "--concurrency > 1 is only supported for openrouter-only runs; "
            "the Anthropic arm's request policy is calibrated sequential."
        )

    processed = Path(args.processed)
    raw_dir = Path(args.raw)
    set_path = Path(args.set_path) if args.set_path else processed / "calibration_set.json"
    docs_dir = processed / "user_docs"
    out_dir = processed / "profiles_calibration"
    failed_dir = out_dir / "_failed"

    if not set_path.exists():
        raise SystemExit(
            "missing {}\nRun select_calibration.py, then hand-trim the candidates "
            "to ~20 and save them as that file.".format(set_path)
        )
    unknown = [m for m in args.models if m not in MODELS]
    if unknown:
        raise SystemExit("unknown model(s): {}".format(", ".join(unknown)))

    # A ceiling override applies to this process only; the registry value is
    # the locked parameter and stays the default. Both numbers reach the run
    # log, so a profile produced under an override is never mistaken for one
    # produced under the standard configuration.
    max_tokens_default = {m: MODELS[m]["max_tokens"] for m in args.models}
    if args.max_tokens is not None:
        if args.max_tokens < 1:
            raise SystemExit("--max-tokens must be >= 1")
        for model in args.models:
            MODELS[model] = dict(MODELS[model], max_tokens=args.max_tokens)
        print("max_tokens : OVERRIDE {} (registry default: {})".format(
            args.max_tokens,
            ", ".join("{}={}".format(m, v)
                      for m, v in max_tokens_default.items())))

    system, prompt_version, prompt_status, prompt_sha = load_system_prompt()
    user_hashes = load_calibration_set(set_path)
    docs = {}
    for user_hash in user_hashes:
        path = docs_dir / "{}.json".format(user_hash)
        if not path.exists():
            raise SystemExit("no step 0 document for {} at {}".format(user_hash, path))
        # The user message is the file's own bytes, verbatim; the parse is only
        # so the runner can overwrite the identity fields afterwards.
        text = path.read_text(encoding="utf-8")
        docs[user_hash] = (text, json.loads(text))

    # The openrouter provider is fenced to an explicit platform allowlist.
    # History: authorized for Reddit only 2026-08-22; Facebook added by maintainer
    # decision 2026-08-23 (multi-agent
    # review of the tradeoff preceded the call - recorded in CALIBRATION.md).
    # The default stays "reddit" so sending Facebook remains a deliberate,
    # flagged act, never a side effect of a set file.
    allowed_platforms = {
        p.strip() for p in args.openrouter_platforms.split(",") if p.strip()
    }
    if any(provider(m) == "openrouter" for m in args.models):
        allowed = allowed_platforms
        outside = sorted(
            h for h, (_, doc) in docs.items() if doc.get("platform") not in allowed
        )
        if outside:
            raise SystemExit(
                "REFUSED: --models includes an openrouter-provider arm but {} "
                "loaded document(s) are outside the authorized platform "
                "allowlist {} (e.g. {}). Pass --openrouter-platforms "
                "explicitly only per a recorded maintainer decision.".format(
                    len(outside), sorted(allowed), outside[0])
            )

    started = datetime.datetime.now(datetime.timezone.utc)
    print("prompt     : {} v{} ({}), sha256 {}".format(
        PROMPT_PATH.name, prompt_version, prompt_status, prompt_sha[:12]))
    print("users      : {} from {}".format(len(user_hashes), set_path.name))
    print("models     : {}".format(", ".join(args.models)))
    print("calls      : {}".format(len(user_hashes) * len(args.models)))
    total_chars = sum(len(text) for text, _ in docs.values())
    rough_in = total_chars / 4  # ~4 chars/token, for the estimate line only
    # Measured run-2 output per call: ~12.6k on the thinking arm, ~5.4k without.
    # The old flat 2000 undershot the Opus arm by 4x.
    est = sum(
        (rough_in * MODELS[m]["price_in"]
         + (12000 if thinks(m) else 5000)
         * len(user_hashes) * MODELS[m]["price_out"]) / 1e6
        for m in args.models
    )
    print("est. cost  : ~${:.2f} ({} input chars)".format(est, total_chars))
    for model in args.models:
        cfg = MODELS[model]
        via = ("request body" if provider(model) == "openrouter"
               else "extra_body")
        reasoning = cfg.get("reasoning")
        print("  {:<28} temperature={} thinking={}{}{}".format(
            model, "0 (via {})".format(via) if cfg["sampling"]
            else "omitted (rejected on this model)",
            cfg["thinking"] or ("provider default" if reasoning is None
                                and provider(model) == "openrouter" else "off"),
            " reasoning={}".format(reasoning) if reasoning is not None else "",
            " seed={}".format(cfg["seed"]) if cfg.get("seed") is not None else ""))

    if args.dry_run:
        print("\ndry run - no requests made.")
        return

    needs_anthropic = any(provider(m) == "anthropic" for m in args.models)
    needs_openrouter = any(provider(m) == "openrouter" for m in args.models)
    if needs_anthropic and not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set in the environment.")
    if needs_openrouter and not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("OPENROUTER_API_KEY is not set in the environment.")
    client = None
    if needs_anthropic:
        try:
            import anthropic
        except ImportError:
            raise SystemExit("pip install anthropic")
        client = anthropic.Anthropic()
    out_dir.mkdir(parents=True, exist_ok=True)
    profiles = {}
    call_records = []
    reused = []
    if args.resume:
        # Everything already on disk for this set counts toward the reports,
        # whether or not this pass produced it.
        for user_hash in user_hashes:
            for model in args.models:
                key = "{}.{}".format(user_hash, model)
                path = out_dir / "{}.json".format(file_key(key))
                if path.exists():
                    profiles[key] = json.loads(path.read_text(encoding="utf-8"))
                    reused.append(key)
        print("resume     : {} profile(s) already on disk, {} call(s) to make".format(
            len(reused), len(user_hashes) * len(args.models) - len(reused)))
    # Work queue: one task per missing (user, model) pair, in set order.
    # Sequential when --concurrency 1 (the pool degenerates to one worker);
    # shared state below is lock-guarded either way. A run-level abort trips
    # after QUOTA_ABORT_AFTER consecutive 429s - the daily free-tier cap -
    # so the run ends cleanly and --resume continues it after the reset.
    work = [
        (user_hash, model)
        for user_hash in user_hashes
        for model in args.models
        if "{}.{}".format(user_hash, model) not in profiles
    ]
    lock = threading.Lock()
    abort = threading.Event()
    quota_aborted = False
    consecutive_429 = 0

    def run_one(task):
        nonlocal quota_aborted, consecutive_429
        user_hash, model = task
        if abort.is_set():
            return
        doc_text, doc = docs[user_hash]
        try:
            record, profile, raw = extract_one(
                client, model, system, doc_text, doc, abort=abort)
        except Exception as exc:  # noqa: BLE001 - one bad call must never
            # kill a multi-hour pass; it becomes an api_error record and the
            # user re-queues on the next --resume.
            record = {
                "model": model, "attempts": 1, "fence_stripped": False,
                "commas_stripped": 0,
                "input_tokens": 0, "output_tokens": 0, "stop_reason": None,
                "status": "api_error",
                "error": "worker exception: {}: {}".format(
                    type(exc).__name__, exc),
            }
            profile, raw = None, None
        record["user_hash"] = user_hash
        key = "{}.{}".format(user_hash, model)
        with lock:
            if abort.is_set() and record["status"] == "api_error":
                return  # quota already declared; don't log the pile-up
            call_records.append(record)
            if profile is not None:
                (out_dir / "{}.json".format(file_key(key))).write_text(
                    json.dumps(profile, indent=2) + "\n", encoding="utf-8"
                )
                profiles[key] = profile
            else:
                failed_dir.mkdir(parents=True, exist_ok=True)
                (failed_dir / "{}.txt".format(file_key(key))).write_text(
                    raw if raw is not None
                    else "<no response: {}>".format(record["error"]),
                    encoding="utf-8",
                )
            is_429 = (record["status"] == "api_error"
                      and "429" in (record["error"] or ""))
            consecutive_429 = consecutive_429 + 1 if is_429 else 0
            if consecutive_429 >= QUOTA_ABORT_AFTER and not abort.is_set():
                quota_aborted = True
                abort.set()
                print("  !! {} consecutive 429s - daily quota exhausted; "
                      "stopping cleanly (--resume continues after reset)".format(
                          consecutive_429))
            print("  {} {:<28} {} {}".format(
                user_hash, model, record["status"],
                (record["error"] or "")[:120]), flush=True)

    if args.concurrency == 1:
        for task in work:
            if abort.is_set():
                break
            run_one(task)
    else:
        with concurrent.futures.ThreadPoolExecutor(
                max_workers=args.concurrency) as pool:
            futures = []
            for i, task in enumerate(work):
                futures.append(pool.submit(run_one, task))
                if i < args.concurrency:
                    # Stagger the initial burst: the first minutes of the full
                    # pass drew upstream shared-pool 429s at a 2s stagger.
                    time.sleep(5)
            for future in concurrent.futures.as_completed(futures):
                future.result()  # surface worker exceptions

    # The reports are derived and can be regenerated from the profiles on disk
    # with --resume; the call/token/cost record cannot be regenerated at all
    # once the process exits. A bug in report generation must therefore never
    # take the run log with it - run 3 lost the accounting for 63 paid calls to
    # exactly that. Everything below is best-effort; the log is written either way.
    privacy = verbatim = frontier = None
    privacy_error = report_error = None
    diffs = {}
    packets = []
    try:
        # 1. privacy pre-scan - two passes. The display-name pass catches short
        #    name quotes the verbatim pass is too coarse for; the verbatim pass
        #    catches lifted spans containing names the map has never seen.
        #    Neither subsumes the other (checked against the run 2 leak: 4
        #    tokens, under the n-gram).
        privacy, privacy_error = privacy_prescan(profiles, raw_dir / args.pseudonym_map)
        verbatim = verbatim_prescan(profiles, docs)
        privacy_path = processed / "calibration_privacy_flags.json"
        privacy_path.write_text(
            json.dumps({
                "display_name_scan": privacy,
                "display_name_scan_error": privacy_error,
                "verbatim_overlap_scan": verbatim,
            }, indent=2) + "\n",
            encoding="utf-8",
        )

        # 2. review packets - the run-4+ protocol's primary artifact. Written
        #    after the scans so each packet can carry its own profile's flags,
        #    and before the diff so a diff bug cannot cost the reviewer the
        #    material they actually gate on.
        packets = write_packets(
            processed / "review_packets", user_hashes, args.models, profiles,
            docs, {"version": prompt_version, "status": prompt_status,
                   "sha": prompt_sha},
            privacy, verbatim,
        )

        # 3. one diff per batch arm, each against the frontier reference. Run 4+
        #    is single-arm, so this is normally skipped: no frontier, no diff.
        batches = [m for m in args.models if MODELS[m]["role"] == "batch"]
        frontier = next(
            (m for m in args.models if MODELS[m]["role"] == "frontier_reference"), None
        )
        for batch in batches if frontier else []:
            per_user = {}
            for user_hash in user_hashes:
                left = profiles.get("{}.{}".format(user_hash, batch))
                right = profiles.get("{}.{}".format(user_hash, frontier))
                if left and right:
                    per_user[user_hash] = diff_user(left, right)
            if not per_user:
                continue
            # One batch arm keeps the canonical filename; several get one each.
            name = ("calibration_diff.md" if len(batches) == 1
                    else "calibration_diff.{}.md".format(batch.replace("/", "_")))
            path = processed / name
            path.write_text(render_diff(per_user, batch, frontier), encoding="utf-8")
            diffs[batch] = (path, per_user)
    except Exception as exc:  # noqa: BLE001 - the log matters more than the traceback
        report_error = "{}: {}".format(type(exc).__name__, exc)
        print("REPORTS FAILED: {} (run log still written)".format(report_error))

    # 4. run log - committed, so no patient content and no hash-to-text pairings
    finished = datetime.datetime.now(datetime.timezone.utc)
    run = {
        "step": "step1_calibration",
        "run_at_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "finished_at_utc": finished.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git_head_sha(REPO_ROOT),
        "prompt": {
            "path": "pipeline/extract/profile_prompt.md",
            "version": prompt_version,
            "status": prompt_status,
            "system_prompt_sha256": prompt_sha,
            "loaded_verbatim_after": SYSTEM_PROMPT_MARKER,
        },
        # Repo-relative, or bare filename for a path outside the repo: this file
        # is committed and should not carry local filesystem layout.
        "calibration_set": {
            "path": set_path.relative_to(REPO_ROOT).as_posix()
            if set_path.is_relative_to(REPO_ROOT)
            else set_path.name,
            "n_users": len(user_hashes),
        },
        "request_policy": {
            model: {
                "role": MODELS[model]["role"],
                "provider": provider(model),
                "destination_note": (
                    "OpenRouter chat completions; third-party provider may "
                    "retain prompts; platform allowlist enforced pre-flight "
                    "(maintainer decisions 2026-08-22 Reddit, 2026-08-23 Facebook "
                    "- see CALIBRATION.md). Allowlist this run: {}".format(
                        ", ".join(sorted(allowed_platforms)))
                ) if provider(model) == "openrouter" else None,
                "temperature": 0 if MODELS[model]["sampling"] else None,
                "temperature_sent_via": (
                    "request body (openai-style)"
                    if provider(model) == "openrouter"
                    else "extra_body (anthropic 1.x does not type the parameter)"
                ) if MODELS[model]["sampling"] else None,
                "temperature_omitted_because": None if MODELS[model]["sampling"]
                else "sampling parameters are rejected on this model generation",
                "thinking": MODELS[model]["thinking"],
                "prefill": MODELS[model]["prefill"],
                "prefill_unavailable_because": None if MODELS[model]["prefill"]
                else ("thinking models cannot be prefilled"
                      if thinks(model) else
                      "measured 400: this model does not support assistant message "
                      "prefill; falling back to mechanical fence-stripping"),
                "reasoning": MODELS[model].get("reasoning"),
                "seed": MODELS[model].get("seed"),
                "provider_routing": MODELS[model].get("provider_routing"),
                "max_tokens": MODELS[model]["max_tokens"],
                "max_tokens_registry_default": max_tokens_default[model],
                "max_tokens_overridden": args.max_tokens is not None,
                "streamed": MODELS[model]["max_tokens"] > STREAM_ABOVE,
            }
            for model in args.models
        },
        "concurrency": args.concurrency,
        "quota_aborted": quota_aborted,
        "resumed": {
            "enabled": args.resume,
            "reused_profiles": len(reused),
            "note": "profiles carried over from an earlier run at a different max_tokens; "
                    "see that run's log for their request policy" if reused else None,
        },
        "calls": call_records,
        "totals": {
            "calls": len(call_records),
            "ok": sum(1 for r in call_records if r["status"] == "ok"),
            "parse_failures": sum(1 for r in call_records if r["status"] == "parse_failure"),
            "truncated": sum(1 for r in call_records if r["status"] == "truncated"),
            "api_errors": sum(1 for r in call_records if r["status"] == "api_error"),
            "refusals": sum(1 for r in call_records if r["status"] == "refusal"),
            "fence_stripped": sum(1 for r in call_records if r["fence_stripped"]),
            "comma_repaired": sum(1 for r in call_records if r.get("commas_stripped")),
            "int_refs_resolved": sum(r.get("int_refs_resolved", 0) for r in call_records),
            "int_refs_unresolvable": sum(
                r.get("int_refs_unresolvable", 0) for r in call_records),
            "input_tokens": sum(r["input_tokens"] for r in call_records),
            "output_tokens": sum(r["output_tokens"] for r in call_records),
        },
        "cost_usd": round(sum(
            (r["input_tokens"] * MODELS[r["model"]]["price_in"]
             + r["output_tokens"] * MODELS[r["model"]]["price_out"]) / 1e6
            for r in call_records
        ), 4),
        "artifacts": {
            "profiles_dir": "data/processed/profiles_calibration/ (gitignored)",
            "review_packets_dir": "data/processed/review_packets/ (gitignored)",
            "review_packets_written": len(packets),
            "privacy_flags": "data/processed/calibration_privacy_flags.json (gitignored)",
            "privacy_flag_count": len(privacy["flags"]) if privacy else None,
            "privacy_scan_error": privacy_error,
            "verbatim_overlap_profiles": verbatim["profiles_with_overlap"] if verbatim else None,
            "verbatim_overlap_ngram": VERBATIM_NGRAM,
            "report_error": report_error,
            "diffs": {b: {"path": "data/processed/{} (gitignored)".format(p.name),
                          "users": len(pu)} for b, (p, pu) in diffs.items()},
            "frontier_reference": frontier,
        },
    }
    runs_dir = Path(__file__).resolve().parent / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    # A config change means a new log, never an overwrite of the run it followed
    # (constraint 6: nothing that affects a reported signal moves silently).
    stem = "{}_calibration".format(started.strftime("%Y-%m-%d"))
    run_path = runs_dir / "{}.json".format(stem)
    seq = 2
    while run_path.exists():
        run_path = runs_dir / "{}.{}.json".format(stem, seq)
        seq += 1
    run_path.write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")

    print("\ncalls      : {ok} ok, {parse_failures} parse failures, {truncated} truncated, "
          "{api_errors} api errors, {refusals} refusals".format(**run["totals"]))
    print("fences     : stripped on {} response(s)".format(run["totals"]["fence_stripped"]))
    print("commas     : trailing comma repaired on {} response(s)".format(
        run["totals"]["comma_repaired"]))
    print("item refs  : {} integer ref(s) resolved, {} unresolvable".format(
        run["totals"]["int_refs_resolved"], run["totals"]["int_refs_unresolvable"]))
    print("tokens     : {input_tokens} in / {output_tokens} out".format(**run["totals"]))
    print("cost       : ${:.4f}".format(run["cost_usd"]))
    if privacy_error or privacy is None:
        print("privacy    : SCAN DID NOT RUN - {}".format(privacy_error or report_error))
    else:
        print("privacy    : {} display-name flag(s) -> {}".format(
            len(privacy["flags"]), processed / "calibration_privacy_flags.json"))
        sub = len((privacy or {}).get("substring_only") or [])
        if sub:
            print("           + {} substring-only near-miss(es) retained for "
                  "audit (name inside a longer word)".format(sub))
    if verbatim:
        print("verbatim   : {}/{} profile(s) reproduce >={} consecutive source words".format(
            verbatim["profiles_with_overlap"], verbatim["profiles_scanned"], VERBATIM_NGRAM))
    print("packets    : {} review packet(s) -> {}".format(
        len(packets), processed / "review_packets"))
    for batch, (path, per_user) in diffs.items():
        print("diff       : {} vs {} - {} user(s) -> {}".format(
            batch, frontier, len(per_user), path.name))
    print("run log    : {}".format(run_path))
    print("\nNext: the CALIBRATION.md checklist review, by hand, against the source docs.")


if __name__ == "__main__":
    main()
