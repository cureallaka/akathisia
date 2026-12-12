"""Final resolved claim validation v1. No approval is carried by statement ID.

Historical registrations remain unchanged. New consumers require independent
judgements bound to the exact final encoding, label meanings, evidence and prompt.
Missing labels/evidence, stale or conflicting receipts and abstentions fail closed.
This verifies the review contract; it does not itself judge biological entailment.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re

VERSION = "final-resolved-claim/v1"
HEX = re.compile(r"^[0-9a-f]{64}$")
FIELDS = ("stmt_id", "subject", "object", "relation", "sign", "mechanism",
          "context", "system_state", "timescale", "quant", "polarity", "labels",
          "side", "derivation", "flags", "extraction")
PROMPT = """Check the FINAL RESOLVED CLAIM against the published SOURCE TEXT only.
For an explicitly labelled synthetic_contract_control, instead treat its fictional
source passage as stipulated observations and check literal entailment only.
Synthetic controls are excluded from all scientific outputs.
The canonical IDs and their registered labels define its meaning. Original mention
aliases must not replace those meanings. In particular, a finding about a named
cell subtype, activity-defined subset, preparation, region or state does not
support a broader final entity unless that restriction is retained in the final
claim's context. Do not generalize a subtype to all members of a parent class.
Check both entities, direction, sign, site, measure, species, location, drug state,
regimen, timescale, polarity and all declared interpretation steps. A null result
is not positive evidence. Distinguish source findings from proposed explanations.
SUPPORTED requires entailment of the final claim as encoded. Otherwise use
NOT_SUPPORTED or CANNOT_DETERMINE. Return one JSON object:
{"verdict":"SUPPORTED|NOT_SUPPORTED|CANNOT_DETERMINE",
 "problem":"short explanation", "quote":"exact supporting or contradicting source fragment"}
"""


def normal(value):
    if isinstance(value, str):
        return value.replace("\r\n", "\n")
    if isinstance(value, dict):
        return {k: normal(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normal(v) for v in value]
    return value


def canonical(value):
    return json.dumps(normal(value), sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def text_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def display_hashes(value, hash_field=False):
    """Render declared SHA-256 fields in unambiguous eight-hex-digit groups.

    Reports must not contain accidental long numeric identity-like runs inside
    provenance digests. Raw review inputs/receipts retain standard hex hashes.
    Only explicitly declared hash fields are formatted; identifiers are not.
    """
    if isinstance(value, dict):
        return {k: display_hashes(v, hash_field or k.endswith("sha256")) for k, v in value.items()}
    if isinstance(value, list):
        return [display_hashes(v, hash_field) for v in value]
    if isinstance(value, str) and hash_field and HEX.fullmatch(value):
        return "-".join(value[i:i + 8] for i in range(0, 64, 8))
    return value


def read_display_hashes(value, hash_field=False):
    """Decode only declared report digests; never transform entity identifiers."""
    if isinstance(value, dict):
        return {k: read_display_hashes(v, hash_field or k.endswith("sha256")) for k, v in value.items()}
    if isinstance(value, list):
        return [read_display_hashes(v, hash_field) for v in value]
    if isinstance(value, str) and hash_field and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{8}){7}", value):
        return value.replace("-", "")
    return value


def describe(eid, entities, missing, ancestors=()):
    """Resolve variable/complex/state components; never invent a missing label."""
    if not isinstance(eid, str) or not eid:
        missing.add(str(eid))
        return {"id": eid, "label": None}
    if eid in ancestors:
        missing.add(eid)
        return {"id": eid, "unresolved_definition": "CYCLIC_MEMBERSHIP"}
    ancestors = (*ancestors, eid)
    if eid.startswith("var:"):
        bits = eid[4:].split("|")
        if len(bits) != 3:
            missing.add(eid)
            return {"id": eid, "label": None}
        return {"id": eid, "entity": describe(bits[0], entities, missing, ancestors),
                "place": describe(bits[1], entities, missing, ancestors), "property": bits[2]}
    if eid.startswith("cx:") and "+" in eid:
        return {"id": eid, "members": [describe(x, entities, missing, ancestors) for x in eid[3:].split("+")]}
    if "@" in eid and eid.startswith("uniprot:"):
        base, state = eid.split("@", 1)
        return {"id": eid, "entity": describe(base, entities, missing, ancestors), "state": state}
    entity = entities.get(eid) or {}
    label = entity.get("label")
    if not isinstance(label, str) or not label.strip():
        missing.add(eid)
    return {"id": eid, "label": label, "kind": entity.get("kind"),
            "definition_source": entity.get("definition_source"),
            "members": sorted(entity.get("members") or []),
            "member_meanings": [describe(m, entities, missing, ancestors) for m in sorted(entity.get("members") or [])]}


def make_item(record, entities, quote=None, regimen=None, interpretation=None):
    missing = set()
    claim = {k: copy.deepcopy(record.get(k)) for k in FIELDS}
    meanings = {side: describe((record.get(side) or {}).get("id"), entities, missing)
                for side in ("subject", "object")}
    for key in ("region", "cell_population", "compartment"):
        value = (record.get("context") or {}).get(key)
        if value:
            meanings["context." + key] = describe(value, entities, missing)
    for side in ("subject", "object"):
        effective = (interpretation or {}).get("effective_" + side)
        if effective:
            meanings["effective." + side] = describe(effective.get("id"), entities, missing)
    evidence = copy.deepcopy(record.get("evidence") or {})
    source_quote = quote if quote is not None else evidence.get("quote")
    expected = evidence.get("quote_sha256")
    blockers = []
    if not isinstance(source_quote, str) or not source_quote.strip():
        blockers.append("MISSING_SOURCE_TEXT")
        source_quote = ""
    elif expected and text_hash(source_quote) != expected:
        blockers.append("SOURCE_TEXT_HASH_MISMATCH")
    if not any(evidence.get(k) for k in ("pmid", "doi", "db_record")):
        blockers.append("MISSING_SOURCE_IDENTIFIER")
    if missing:
        blockers.append("MISSING_RESOLVED_LABEL")
    state = claim.get("system_state") or {}
    encoded_regimen = state.get("regimen")
    if isinstance(encoded_regimen, dict) and encoded_regimen.get("text_sha256"):
        # Match r3_store.projection's documented serialization, including spaces.
        encoded = json.dumps(regimen, sort_keys=True, ensure_ascii=False)
        if regimen is None or text_hash(encoded) != encoded_regimen["text_sha256"]:
            blockers.append("MISSING_OR_MISMATCHED_REGIMEN_TEXT")
        else:
            state["regimen"] = regimen
    evidence.pop("quote", None)
    # Preserve an unavailable source's original binding in the diagnostic item.
    # Missing text must never masquerade as an originally empty quote hash.
    evidence["quote_sha256"] = expected or text_hash(source_quote)
    payload = {"schema": VERSION, "claim": claim, "resolved_meanings": meanings,
               "evidence": evidence, "interpretation": interpretation or {}}
    claim_sha = digest(payload)
    review = {"instructions": PROMPT, "final_claim": payload, "source_text": source_quote}
    return {"schema": VERSION, "stmt_id": record["stmt_id"], "claim_sha256": claim_sha,
            "prompt_sha256": text_hash(PROMPT), "item_sha256": digest(review),
            "blockers": blockers, "missing_labels": sorted(missing), "review": review}


def assess(item, receipts, registrations):
    """Validate independent final-claim reviews, not a self-reported final_state.

    Registration pins every item and the exact prompt plus reviewer model/family/
    provider. Old verdict rows have no such binding and cannot be migrated by ID.
    A conflicting duplicate receipt invalidates that claim until reconciled.
    """
    if (item["review"]["final_claim"]["claim"].get("labels") or {}).get("synthetic_contract_control"):
        return "INSUFFICIENT", ["SYNTHETIC_CONTROL_EXCLUDED_FROM_SCIENTIFIC_OUTPUTS"]
    if item["blockers"]:
        return "INSUFFICIENT", list(item["blockers"])
    all_rows = [r for r in receipts if r.get("stmt_id") == item["stmt_id"]]
    if not all_rows:
        return "NEEDS_REVIEW", ["NO_FINAL_CLAIM_REVIEW"]
    # Receipt logs may retain earlier claim versions. A newer bound review can
    # replace those; two incompatible reviews of THIS exact item cannot.
    rows = [r for r in all_rows if all(r.get(k) == item[k]
            for k in ("claim_sha256", "prompt_sha256", "item_sha256"))]
    if not rows:
        return "NEEDS_REVIEW", ["STALE_OR_UNBOUND_REVIEW"]
    if len({canonical(r) for r in rows}) != 1:
        return "INSUFFICIENT", ["CONFLICTING_REVIEW_RECEIPTS"]
    row = rows[0]
    reg = registrations.get(row.get("registration_sha256"))
    if not reg or digest(reg) != row.get("registration_sha256"):
        return "INSUFFICIENT", ["UNREGISTERED_REVIEW"]
    if reg.get("schema") != "final-claim-review-registration/v1" or reg.get("status") != "REGISTERED":
        return "INSUFFICIENT", ["REVIEW_REGISTRATION_NOT_ACTIVE"]
    if reg.get("prompt_sha256") != item["prompt_sha256"] or \
            reg.get("items", {}).get(item["stmt_id"]) != item["item_sha256"]:
        return "INSUFFICIENT", ["REGISTRATION_INPUT_MISMATCH"]
    declared = reg.get("seats") or {}
    valid, families, seats = [], set(), set()
    for judge in row.get("judgements") or []:
        key = judge.get("seat")
        expected = declared.get(key)
        if key in seats or not expected or any(judge.get(k) != expected.get(k)
                for k in ("model", "family", "provider")):
            return "INSUFFICIENT", ["REVIEWER_IDENTITY_MISMATCH"]
        seats.add(key)
        if not all(expected.get(k) for k in ("model", "family", "provider")):
            return "INSUFFICIENT", ["INCOMPLETE_REVIEWER_PROVENANCE"]
        if judge.get("filtered") or judge.get("unparseable") or judge.get("quote_invalid"):
            return "INSUFFICIENT", ["REVIEW_ABSTENTION"]
        if not judge.get("request_id") or not judge.get("response_sha256") or \
                not HEX.fullmatch(str(judge["response_sha256"])):
            return "INSUFFICIENT", ["MISSING_REVIEW_RESPONSE_PROVENANCE"]
        # Verify the captured response itself, not just a receipt's assertion
        # that some model returned a supporting verdict. Raw replies stay local.
        response = judge.get("response")
        if not isinstance(response, dict) or digest(response) != judge["response_sha256"]:
            return "INSUFFICIENT", ["MISSING_OR_MISMATCHED_REVIEW_RESPONSE"]
        if any(response.get(k) != judge.get(j) for k, j in (
                ("id", "request_id"), ("model", "model"), ("provider", "provider"))):
            return "INSUFFICIENT", ["CAPTURED_RESPONSE_IDENTITY_MISMATCH"]
        try:
            choices = response["choices"]
            if len(choices) != 1 or choices[0].get("finish_reason") not in ("stop", "end_turn"):
                return "INSUFFICIENT", ["REVIEW_ABSTENTION"]
            answer = json.loads(choices[0]["message"]["content"])
            if any(answer.get(k) != judge.get(k) for k in ("verdict", "quote")):
                return "INSUFFICIENT", ["RECEIPT_DIFFERS_FROM_REVIEW_RESPONSE"]
        except (KeyError, TypeError, ValueError, AttributeError):
            return "INSUFFICIENT", ["UNPARSEABLE_REVIEW_RESPONSE"]
        verdict = judge.get("verdict")
        fragment = judge.get("quote")
        if verdict == "SUPPORTED" and (not isinstance(fragment, str) or not fragment.strip()
                or fragment not in item["review"]["source_text"]):
            return "INSUFFICIENT", ["INVALID_SUPPORTING_QUOTE"]
        valid.append(verdict)
        families.add(judge["family"])
    if families.intersection(reg.get("excluded_reviewer_families") or []):
        return "INSUFFICIENT", ["REVIEWER_SCORES_OWN_EXTRACTION"]
    if len(valid) != 2 or len(families) != 2:
        return "INSUFFICIENT", ["TWO_INDEPENDENT_FAMILIES_REQUIRED"]
    if valid == ["SUPPORTED", "SUPPORTED"]:
        return "CLEARED", []
    if valid == ["NOT_SUPPORTED", "NOT_SUPPORTED"]:
        return "REJECTED", ["FINAL_ENCODING_NOT_ENTAILED"]
    return "INSUFFICIENT", ["REVIEW_DISAGREEMENT_OR_ABSTENTION"]


def approved_records(records, entities, receipts, registrations, evidence_texts=None):
    """Only this filtered copy may be passed to a new engine run or output builder."""
    evidence_texts = evidence_texts or {}
    if len({r["stmt_id"] for r in records}) != len(records):
        raise ValueError("duplicate statement IDs in final review input")
    accepted, audit = [], []
    for rec in records:
        ev = evidence_texts.get(rec["stmt_id"]) or {}
        item = make_item(rec, entities, **ev)
        state, reasons = assess(item, receipts, registrations)
        audit.append({k: item[k] for k in ("stmt_id", "claim_sha256", "item_sha256", "prompt_sha256")}
                     | {"state": state, "reasons": reasons})
        if state == "CLEARED":
            accepted.append(copy.deepcopy(rec))
    return accepted, audit
