"""Service catalog and self-service client orders."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.common.models import TenantScopedQuerySet, TimeStampedModel


class ServiceKind(models.TextChoices):
    AUDIT = "audit", "One-off audit"
    PENTEST = "pentest", "Penetration test"
    SOC = "soc", "SOC monitoring subscription"


class ServiceLevel(models.TextChoices):
    NONE = "none", "—"
    BASIC = "basic", "Basic"
    EXTENDED = "extended", "Extended"


class ServiceCatalogItem(TimeStampedModel):
    """Provider-managed catalog (global, not tenant-scoped)."""

    kind = models.CharField(max_length=16, choices=ServiceKind.choices)
    level = models.CharField(
        max_length=16, choices=ServiceLevel.choices, default=ServiceLevel.NONE
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["kind", "level"]

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class OrderStatus(models.TextChoices):
    SUBMITTED = "submitted", "Submitted"
    APPROVED = "approved", "Approved"
    IN_PROGRESS = "in_progress", "In progress"
    REPORT_READY = "report_ready", "Report ready"
    REJECTED = "rejected", "Rejected"


class ServiceOrder(TimeStampedModel):
    """A client's self-service request for a catalog service on chosen scope.

    Status is provider-controlled (visible to the client); the client creates
    the order and picks the perimeter.
    """

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="service_orders",
    )
    catalog_item = models.ForeignKey(
        ServiceCatalogItem, on_delete=models.PROTECT, related_name="orders"
    )
    scope = models.ManyToManyField(
        "organizations.Asset", blank=True, related_name="service_orders"
    )
    status = models.CharField(
        max_length=16, choices=OrderStatus.choices, default=OrderStatus.SUBMITTED
    )
    requested_window_start = models.DateField(null=True, blank=True)
    requested_window_end = models.DateField(null=True, blank=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="service_orders",
    )

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return f"Order#{self.pk} {self.catalog_item_id} [{self.status}]"
