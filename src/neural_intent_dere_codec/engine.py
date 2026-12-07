"""Core Neural Tongue Fillmore case-grammar codec and De Re entity/URI verifier."""

from __future__ import annotations

import hashlib
import re
from typing import Any
from urllib.parse import urlparse

from .models import (
    BindingIssue,
    DeReVerificationResult,
    EntityBinding,
    NeuralFrame,
)

CASE_ROLES: tuple[str, ...] = (
    "AGENT",
    "ACTION",
    "PATIENT",
    "INSTRUMENT",
    "LOCATIVE",
    "GOAL",
    "CONSTRAINT",
)

_ROLE_TAG_MAP: dict[str, str] = {
    "AGENT": "AG",
    "ACTION": "AC",
    "PATIENT": "PT",
    "INSTRUMENT": "IN",
    "LOCATIVE": "LO",
    "GOAL": "GO",
    "CONSTRAINT": "CN",
}
_TAG_ROLE_MAP: dict[str, str] = {v: k for k, v in _ROLE_TAG_MAP.items()}

_ACTION_VERBS: frozenset[str] = frozenset(
    {
        "read",
        "write",
        "edit",
        "patch",
        "verify",
        "validate",
        "deploy",
        "delete",
        "query",
        "compile",
        "test",
        "audit",
        "sync",
        "build",
    }
)
_PREPOSITION_TO_ROLE: dict[str, str] = {
    "using": "INSTRUMENT",
    "via": "INSTRUMENT",
    "with": "INSTRUMENT",
    "in": "LOCATIVE",
    "at": "LOCATIVE",
    "on": "LOCATIVE",
    "to": "GOAL",
    "for": "GOAL",
    "without": "CONSTRAINT",
    "except": "CONSTRAINT",
}
_URI_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://\S+$|^urn:[a-zA-Z0-9][a-zA-Z0-9-]{0,31}:\S+$")
_DE_DICTO_HINTS: tuple[str, ...] = (
    "the latest",
    "any ",
    "some ",
    "appropriate ",
    "relevant ",
    "whichever",
    "probably",
)


def _escape_wire(val: str) -> str:
    return val.replace("|", "%7C").replace("=", "%3D").strip()


def _unescape_wire(val: str) -> str:
    return val.replace("%3D", "=").replace("%7C", "|").strip()


def encode_neural_frame(directive: str, default_agent: str = "agent") -> NeuralFrame:
    """Encode a natural-language directive into a compact Fillmore case-grammar frame."""
    cleaned = " ".join(directive.strip().split())
    if not cleaned:
        raise ValueError("directive must not be empty")

    tokens = cleaned.split()
    agent = default_agent.strip() or "agent"
    action = ""
    patient_tokens: list[str] = []
    buckets: dict[str, list[str]] = {
        "INSTRUMENT": [],
        "LOCATIVE": [],
        "GOAL": [],
        "CONSTRAINT": [],
    }

    idx = 0
    # Optional leading "<agent>:" or "<agent> must/should <verb>"
    if tokens[0].endswith(":"):
        agent = tokens[0][:-1] or agent
        idx = 1
    elif len(tokens) >= 2 and tokens[1].lower() in _ACTION_VERBS:
        agent = tokens[0]
        idx = 1

    current_role = "PATIENT"
    while idx < len(tokens):
        tok = tokens[idx]
        low = tok.lower().strip(",.;")
        if not action and low in _ACTION_VERBS:
            action = low
            idx += 1
            continue
        if low in _PREPOSITION_TO_ROLE and action:
            current_role = _PREPOSITION_TO_ROLE[low]
            idx += 1
            continue
        if current_role == "PATIENT":
            patient_tokens.append(tok)
        else:
            buckets[current_role].append(tok)
        idx += 1

    if not action:
        action = tokens[0].lower().strip(",.;")
        patient_tokens = tokens[1:]

    patient = " ".join(patient_tokens).strip() or "unspecified"
    slots: dict[str, str] = {
        "AGENT": agent,
        "ACTION": action,
        "PATIENT": patient,
        "INSTRUMENT": " ".join(buckets["INSTRUMENT"]).strip(),
        "LOCATIVE": " ".join(buckets["LOCATIVE"]).strip(),
        "GOAL": " ".join(buckets["GOAL"]).strip(),
        "CONSTRAINT": " ".join(buckets["CONSTRAINT"]).strip(),
    }

    parts = [
        f"{_ROLE_TAG_MAP[role]}={_escape_wire(val)}"
        for role, val in slots.items()
        if val
    ]
    wire = "|".join(parts)
    ratio = round(len(cleaned) / max(1, len(wire)), 4)
    digest = hashlib.sha256(wire.encode("utf-8")).hexdigest().upper()

    return NeuralFrame(
        agent=slots["AGENT"],
        action=slots["ACTION"],
        patient=slots["PATIENT"],
        instrument=slots["INSTRUMENT"],
        locative=slots["LOCATIVE"],
        goal=slots["GOAL"],
        constraint=slots["CONSTRAINT"],
        compact_wire=wire,
        compression_ratio=ratio,
        frame_digest=digest,
    )


def decode_neural_frame(wire: str) -> NeuralFrame:
    """Decode a compact Neural Tongue wire string back into a typed NeuralFrame."""
    stripped = wire.strip()
    if not stripped:
        raise ValueError("wire string must not be empty")

    parsed: dict[str, str] = {}
    for segment in stripped.split("|"):
        if "=" not in segment:
            raise ValueError(f"Malformed wire segment {segment!r}; expected TAG=VALUE")
        tag, val = segment.split("=", 1)
        role = _TAG_ROLE_MAP.get(tag.strip().upper())
        if role is None:
            raise ValueError(f"Unknown Neural Tongue tag {tag!r}")
        parsed[role] = _unescape_wire(val)

    if not parsed.get("AGENT") or not parsed.get("ACTION") or not parsed.get("PATIENT"):
        raise ValueError("NeuralFrame requires AG (AGENT), AC (ACTION), and PT (PATIENT)")

    digest = hashlib.sha256(stripped.encode("utf-8")).hexdigest().upper()
    return NeuralFrame(
        agent=parsed["AGENT"],
        action=parsed["ACTION"],
        patient=parsed["PATIENT"],
        instrument=parsed.get("INSTRUMENT", ""),
        locative=parsed.get("LOCATIVE", ""),
        goal=parsed.get("GOAL", ""),
        constraint=parsed.get("CONSTRAINT", ""),
        compact_wire=stripped,
        compression_ratio=1.0,
        frame_digest=digest,
    )


def bind_entity_uri(
    symbol: str,
    uri: str,
    entity_type: str = "resource",
    sha256_pin: str = "",
) -> EntityBinding:
    """Create a validated ground-truth de re EntityBinding."""
    sym = symbol.strip()
    cleaned_uri = uri.strip()
    if not sym:
        raise ValueError("symbol must not be empty")
    if not _URI_RE.match(cleaned_uri):
        raise ValueError(f"Invalid rigid URI/URN {cleaned_uri!r}")
    parsed = urlparse(cleaned_uri)
    if parsed.scheme in ("http", "https") and not parsed.netloc:
        raise ValueError(f"HTTP/HTTPS URI missing host: {cleaned_uri!r}")
    return EntityBinding(
        symbol=sym,
        uri=cleaned_uri,
        entity_type=entity_type.strip() or "resource",
        sha256_pin=sha256_pin.strip().upper(),
    )


def verify_dere_binding(
    tool_args: dict[str, Any],
    registry: dict[str, EntityBinding],
    required_slots: list[str] | None = None,
) -> DeReVerificationResult:
    """Verify tool-call arguments use rigid de re URIs present in the ground-truth registry."""
    issues: list[BindingIssue] = []
    verified: dict[str, str] = {}
    slots_to_check = required_slots if required_slots is not None else list(tool_args.keys())

    uri_to_binding = {b.uri: b for b in registry.values()}

    for slot in slots_to_check:
        if slot not in tool_args:
            issues.append(
                BindingIssue(
                    code="MISSING_REQUIRED_SLOT",
                    slot=slot,
                    message=f"Required de re slot {slot!r} is missing",
                )
            )
            continue

        val = str(tool_args[slot]).strip()
        if not val:
            issues.append(
                BindingIssue(
                    code="EMPTY_SLOT_VALUE",
                    slot=slot,
                    message=f"Slot {slot!r} cannot be empty",
                )
            )
            continue

        low_val = val.lower()
        if any(hint in low_val for hint in _DE_DICTO_HINTS):
            issues.append(
                BindingIssue(
                    code="DE_DICTO_DESCRIPTION",
                    slot=slot,
                    message=f"Slot {slot!r} uses non-rigid de dicto description {val!r}",
                )
            )
            continue

        if val in registry:
            verified[slot] = registry[val].uri
        elif val in uri_to_binding:
            verified[slot] = val
        elif _URI_RE.match(val):
            issues.append(
                BindingIssue(
                    code="UNREGISTERED_URI",
                    slot=slot,
                    message=f"URI {val!r} in slot {slot!r} is not in ground-truth registry",
                )
            )
        else:
            issues.append(
                BindingIssue(
                    code="UNBOUND_SYMBOL",
                    slot=slot,
                    message=f"Identifier {val!r} in slot {slot!r} has no de re binding",
                )
            )

    ok = len(issues) == 0
    return DeReVerificationResult(
        valid=ok,
        mode="DE_RE" if ok else "DE_DICTO_REJECTED",
        verified_slots=verified,
        issues=tuple(issues),
    )
