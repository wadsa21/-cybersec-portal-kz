"""Compliance checklist. First standard: Kazakhstan Unified Requirements (ЕТ)."""
from __future__ import annotations

from django.db import models

from apps.common.models import TenantScopedQuerySet, TimeStampedModel


class Standard(models.TextChoices):
    KZ_ET = "kz_et", "РК: Единые требования по ИБ (пост. №832)"


class ComplianceRequirement(TimeStampedModel):
    """Global catalog of requirements for a standard (provider-maintained)."""

    standard = models.CharField(
        max_length=32, choices=Standard.choices, default=Standard.KZ_ET
    )
    code = models.CharField(max_length=32)  # e.g. "ЕТ-1.1"
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    ordering = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["standard", "ordering", "code"]
        constraints = [
            models.UniqueConstraint(
                fields=["standard", "code"], name="uniq_standard_code"
            )
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code} {self.title}"


class ComplianceState(models.TextChoices):
    NOT_STARTED = "not_started", "Not started"
    IN_PROGRESS = "in_progress", "In progress"
    COMPLIANT = "compliant", "Compliant"
    NOT_APPLICABLE = "not_applicable", "Not applicable"


class ComplianceStatus(TimeStampedModel):
    """Per-organization status for a single requirement."""

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="compliance_statuses",
    )
    requirement = models.ForeignKey(
        ComplianceRequirement, on_delete=models.CASCADE, related_name="statuses"
    )
    state = models.CharField(
        max_length=16,
        choices=ComplianceState.choices,
        default=ComplianceState.NOT_STARTED,
    )
    note = models.TextField(blank=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["requirement__ordering"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "requirement"],
                name="uniq_org_requirement_status",
            )
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.organization_id}:{self.requirement_id} [{self.state}]"
