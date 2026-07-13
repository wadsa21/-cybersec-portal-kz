"""Generic normalization of external SIEM/scanner payloads to Incident fields.

Concrete vendor adapters (Wazuh, Elastic SIEM, ...) subclass GenericAdapter and
override `normalize`. The MVP ships the generic adapter only; real connectors
are a later track. No source is trusted — everything is validated downstream.
"""
from __future__ import annotations

from apps.common.models import Severity

_SEVERITY_WORDS = {
    "info": Severity.INFO,
    "informational": Severity.INFO,
    "low": Severity.LOW,
    "medium": Severity.MEDIUM,
    "moderate": Severity.MEDIUM,
    "high": Severity.HIGH,
    "critical": Severity.CRITICAL,
}


def coerce_severity(value) -> int:
    """Map a string label or numeric level to the internal Severity scale."""
    if isinstance(value, (int, float)):
        return max(Severity.INFO, min(Severity.CRITICAL, int(value)))
    if isinstance(value, str):
        return int(_SEVERITY_WORDS.get(value.strip().lower(), Severity.MEDIUM))
    return int(Severity.MEDIUM)


class GenericAdapter:
    source_name = "generic"

    def normalize(self, payload: dict) -> dict:
        """Return a dict of Incident fields from a raw payload."""
        return {
            "source": (payload.get("source") or self.source_name)[:64],
            "title": (payload.get("title") or "Untitled alert")[:255],
            "description": payload.get("description", "") or "",
            "severity": coerce_severity(payload.get("severity")),
            "external_id": str(payload.get("id", ""))[:128],
            "asset_value": payload.get("asset"),  # matched to an Asset downstream
            "raw": payload,
        }


ADAPTERS = {GenericAdapter.source_name: GenericAdapter()}


def get_adapter(source: str | None) -> GenericAdapter:
    return ADAPTERS.get((source or "").lower(), ADAPTERS["generic"])
