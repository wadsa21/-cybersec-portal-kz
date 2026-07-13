"""Helper to record append-only audit entries for sensitive access."""
from __future__ import annotations

from .models import AuditAction, AuditLogEntry


def record_audit(*, organization, actor, action: str, obj, detail: dict | None = None) -> None:
    AuditLogEntry.objects.create(
        organization=organization,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action,
        object_type=obj.__class__.__name__,
        object_id=str(obj.pk),
        detail=detail or {},
    )


__all__ = ["record_audit", "AuditAction"]
