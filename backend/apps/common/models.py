"""Base models for tenant isolation and the append-only audit log."""
from __future__ import annotations

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Severity(models.IntegerChoices):
    """Shared severity scale for findings and incidents."""

    INFO = 0, "Info"
    LOW = 1, "Low"
    MEDIUM = 2, "Medium"
    HIGH = 3, "High"
    CRITICAL = 4, "Critical"


class TenantScopedQuerySet(models.QuerySet):
    def for_organization(self, organization) -> "TenantScopedQuerySet":
        return self.filter(organization=organization)

    def for_user(self, user) -> "TenantScopedQuerySet":
        """Rows across every organization the user is a member of."""
        if user.is_superuser:
            return self
        org_ids = user.memberships.values_list("organization_id", flat=True)
        return self.filter(organization_id__in=list(org_ids))


class OrganizationScopedModel(TimeStampedModel):
    """Base for every tenant-owned row. Carries the owning organization.

    Cross-tenant isolation is enforced centrally by TenantScopedQuerySet and the
    TenantScopedViewSet mixin — views never filter by organization by hand.
    """

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
    )

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        abstract = True


class AuditAction(models.TextChoices):
    VIEW = "view", "Viewed"
    CREATE = "create", "Created"
    UPDATE = "update", "Updated"
    STATUS_CHANGE = "status_change", "Status changed"
    DOWNLOAD = "download", "Downloaded"


class AuditLogEntry(models.Model):
    """Append-only record of access to sensitive objects (findings, incidents).

    Immutable by contract: save() forbids updates and delete() is blocked.
    Required for this domain (who viewed/changed a client's vulnerabilities).
    """

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="audit_entries",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="audit_entries",
    )
    action = models.CharField(max_length=32, choices=AuditAction.choices)
    object_type = models.CharField(max_length=64)
    object_id = models.CharField(max_length=64)
    detail = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "object_type", "object_id"]),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.action} {self.object_type}#{self.object_id} by {self.actor_id}"

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionDenied("Audit log entries are immutable (append-only).")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionDenied("Audit log entries cannot be deleted (append-only).")


class Comment(TimeStampedModel):
    """Discussion thread attached to a finding or an incident.

    `internal=True` comments are provider-only and never serialized to clients.
    Tenant-scoped via `organization`.
    """

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="comments",
    )
    finding = models.ForeignKey(
        "findings.Finding",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )
    incident = models.ForeignKey(
        "incidents.Incident",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )
    body = models.TextField()
    internal = models.BooleanField(default=False)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:  # pragma: no cover
        target = self.finding_id or self.incident_id
        return f"Comment#{self.pk} on {target}"
