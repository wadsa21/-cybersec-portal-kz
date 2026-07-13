"""Monitoring incidents/alerts on a client's assets, with SLA tracking."""
from __future__ import annotations

from django.db import models
from django.utils import timezone

from apps.common.models import Severity, TenantScopedQuerySet, TimeStampedModel


class IncidentStatus(models.TextChoices):
    NEW = "new", "New"
    ACKNOWLEDGED = "acknowledged", "Acknowledged"
    RESOLVED = "resolved", "Resolved"
    FALSE_POSITIVE = "false_positive", "False positive"


class Incident(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="incidents",
    )
    asset = models.ForeignKey(
        "organizations.Asset",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incidents",
    )
    source = models.CharField(max_length=64)  # e.g. "wazuh", "elastic-siem"
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    severity = models.IntegerField(choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(
        max_length=16, choices=IncidentStatus.choices, default=IncidentStatus.NEW
    )
    sla_due_at = models.DateTimeField(null=True, blank=True)
    external_id = models.CharField(max_length=128, blank=True)
    raw = models.JSONField(default=dict, blank=True)  # normalized source payload

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "severity"]),
        ]

    @property
    def sla_breached(self) -> bool:
        return bool(
            self.sla_due_at
            and self.status in {IncidentStatus.NEW, IncidentStatus.ACKNOWLEDGED}
            and timezone.now() > self.sla_due_at
        )

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.title} [{self.get_severity_display()}]"
