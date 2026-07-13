"""Tenant root (Organization), user membership/roles, and perimeter Assets."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.common.models import TenantScopedQuerySet, TimeStampedModel


class Organization(TimeStampedModel):
    name = models.CharField(max_length=255)
    bin = models.CharField(  # KZ business identification number
        "БИН/ИИН", max_length=12, blank=True
    )
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class Role(models.TextChoices):
    ORG_ADMIN = "org_admin", "Organization admin"
    SECURITY_MANAGER = "security_manager", "Security manager"
    VIEWER = "viewer", "Viewer"


class Membership(TimeStampedModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=32, choices=Role.choices, default=Role.VIEWER)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"], name="uniq_org_user_membership"
            )
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.user_id}@{self.organization_id} ({self.role})"


class Criticality(models.IntegerChoices):
    LOW = 1, "Low"
    MEDIUM = 2, "Medium"
    HIGH = 3, "High"
    CRITICAL = 4, "Critical"


class AssetKind(models.TextChoices):
    DOMAIN = "domain", "Domain"
    IP_RANGE = "ip_range", "IP range"
    SYSTEM = "system", "Information system"


class Asset(TimeStampedModel):
    """An item in the client's perimeter (scope)."""

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="assets"
    )
    kind = models.CharField(max_length=16, choices=AssetKind.choices)
    value = models.CharField(max_length=255)  # e.g. example.kz, 10.0.0.0/24
    criticality = models.IntegerField(
        choices=Criticality.choices, default=Criticality.MEDIUM
    )
    description = models.TextField(blank=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-criticality", "value"]
        indexes = [models.Index(fields=["organization", "kind"])]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.get_kind_display()}: {self.value}"
