"""Per-organization ingest tokens for external SIEM/scanner webhooks."""
from __future__ import annotations

import secrets

from django.db import models

from apps.common.models import TimeStampedModel


def _generate_token() -> str:
    return secrets.token_urlsafe(32)


class IngestToken(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="ingest_tokens",
    )
    name = models.CharField(max_length=128, default="default")
    token = models.CharField(max_length=64, unique=True, default=_generate_token)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.organization_id}:{self.name}"
