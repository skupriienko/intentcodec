"""OSS Apache-2.0 license status helper for neural-intent-dere-codec."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class LicenseStatus:
    """License status for OSS Apache-2.0 distribution."""

    enforced: bool
    authorized: bool
    tier: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def check_license(token: str | None = None) -> LicenseStatus:
    """Return permissive Apache-2.0 OSS license status."""
    _ = token
    return LicenseStatus(
        enforced=False,
        authorized=True,
        tier="oss-apache-2.0",
        reason="Open-source Apache-2.0 license active",
    )
