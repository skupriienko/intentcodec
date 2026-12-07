"""Data models for Neural Tongue case-grammar frames and De Re entity binding."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class NeuralFrame:
    """Compact Fillmore case-grammar semantic frame."""

    agent: str
    action: str
    patient: str
    instrument: str = ""
    locative: str = ""
    goal: str = ""
    constraint: str = ""
    compact_wire: str = ""
    compression_ratio: float = 1.0
    frame_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class EntityBinding:
    """Ground-truth de re entity-to-URI binding."""

    symbol: str
    uri: str
    entity_type: str = "resource"
    sha256_pin: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class BindingIssue:
    """Referential binding violation (de dicto leakage or hallucinated URI)."""

    code: str
    slot: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DeReVerificationResult:
    """Result of verifying tool-call arguments against de re ground-truth bindings."""

    valid: bool
    mode: str  # DE_RE | DE_DICTO_REJECTED
    verified_slots: dict[str, str]
    issues: tuple[BindingIssue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "mode": self.mode,
            "verified_slots": self.verified_slots,
            "issues": [i.to_dict() for i in self.issues],
        }
