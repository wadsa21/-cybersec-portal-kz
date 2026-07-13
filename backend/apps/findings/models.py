"""Findings (vulnerabilities) with a provider-vs-client status split.

`status`        -> authoritative provider lifecycle (some values internal-only)
`client_status` -> what the client self-services on their side

The client sees a *client-safe projection* of `status` plus their own
`client_status`; internal analyst data (internal comments, internal evidence)
is never serialized to clients.
"""
from __future__ import annotations

from django.db import models

from apps.common.fields import EncryptedTextField
from apps.common.models import Severity, TenantScopedQuerySet, TimeStampedModel


class FindingStatus(models.TextChoices):
    NEW = "new", "New"
    TRIAGED = "triaged", "Triaged"
    CONFIRMED = "confirmed", "Confirmed"
    REPORTED = "reported", "Reported to client"
    REMEDIATION_REQUESTED = "remediation_requested", "Remediation requested"
    RETEST = "retest", "Retest in progress"
    RESOLVED = "resolved", "Resolved"
    FALSE_POSITIVE = "false_positive", "False positive"


# What the client is allowed to see, as a projection of the provider status.
# Internal-only statuses collapse to "under_review".
CLIENT_STATUS_PROJECTION = {
    FindingStatus.NEW: "under_review",
    FindingStatus.TRIAGED: "under_review",
    FindingStatus.CONFIRMED: "open",
    FindingStatus.REPORTED: "open",
    FindingStatus.REMEDIATION_REQUESTED: "action_required",
    FindingStatus.RETEST: "retesting",
    FindingStatus.RESOLVED: "resolved",
    FindingStatus.FALSE_POSITIVE: "closed",
}


class ClientStatus(models.TextChoices):
    OPEN = "open", "Open"
    IN_PROGRESS = "in_progress", "In progress"
    REMEDIATED_PENDING_RETEST = "remediated_pending_retest", "Remediated, awaiting retest"
    RISK_ACCEPTED = "risk_accepted", "Risk accepted"


class Finding(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="findings",
    )
    asset = models.ForeignKey(
        "organizations.Asset",
        on_delete=models.CASCADE,
        related_name="findings",
    )
    service_order = models.ForeignKey(
        "catalog.ServiceOrder",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="findings",
    )
    title = models.CharField(max_length=255)
    description = EncryptedTextField(blank=True, default="")
    remediation = EncryptedTextField(blank=True, default="")
    cvss_score = models.DecimalField(
        max_digits=3, decimal_places=1, null=True, blank=True
    )
    cve_id = models.CharField(max_length=32, blank=True)
    severity = models.IntegerField(choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(
        max_length=32, choices=FindingStatus.choices, default=FindingStatus.NEW
    )
    client_status = models.CharField(
        max_length=32, choices=ClientStatus.choices, default=ClientStatus.OPEN
    )
    due_date = models.DateField(null=True, blank=True)
    external_id = models.CharField(max_length=128, blank=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-severity", "-created_at"]
        indexes = [models.Index(fields=["organization", "status"])]

    @property
    def client_facing_status(self) -> str:
        return CLIENT_STATUS_PROJECTION.get(FindingStatus(self.status), "under_review")

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.title} ({self.get_severity_display()})"


class Evidence(TimeStampedModel):
    """Attachment/evidence for a finding. `internal=True` is provider-only."""

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="evidence",
    )
    finding = models.ForeignKey(
        Finding, on_delete=models.CASCADE, related_name="evidence"
    )
    label = models.CharField(max_length=255)
    note = EncryptedTextField(blank=True, default="")
    file = models.FileField(upload_to="evidence/", null=True, blank=True)
    internal = models.BooleanField(default=False)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return self.label
