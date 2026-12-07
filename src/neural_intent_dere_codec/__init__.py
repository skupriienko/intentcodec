"""Symbolic Intent (Neural Tongue) & De Re Referential Binding Codec."""

from .engine import (
    CASE_ROLES,
    bind_entity_uri,
    decode_neural_frame,
    encode_neural_frame,
    verify_dere_binding,
)
from .license_guard import LicenseStatus, check_license
from .models import (
    BindingIssue,
    DeReVerificationResult,
    EntityBinding,
    NeuralFrame,
)

__all__ = [
    "BindingIssue",
    "CASE_ROLES",
    "DeReVerificationResult",
    "EntityBinding",
    "LicenseStatus",
    "NeuralFrame",
    "bind_entity_uri",
    "check_license",
    "decode_neural_frame",
    "encode_neural_frame",
    "verify_dere_binding",
]

__version__ = "0.1.0"
