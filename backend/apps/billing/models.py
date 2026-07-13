"""Billing: subscription view, invoices, and self-service plan-change requests.

No real payment gateway in the MVP — the interface and data model are shaped so
a KZ payment provider can be plugged in as a separate step.
"""
from __future__ import annotations

from django.db import models

from apps.common.models import TenantScopedQuerySet, TimeStampedModel


class Plan(models.TextChoices):
    NONE = "none", "Нет подписки"
    SOC_BASIC = "soc_basic", "SOC базовый"
    SOC_EXTENDED = "soc_extended", "SOC расширенный"


class SubscriptionStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    CANCELLED = "cancelled", "Cancelled"


class Subscription(TimeStampedModel):
    organization = models.OneToOneField(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="subscription",
    )
    plan = models.CharField(max_length=16, choices=Plan.choices, default=Plan.NONE)
    status = models.CharField(
        max_length=16,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE,
    )
    current_period_start = models.DateField(null=True, blank=True)
    current_period_end = models.DateField(null=True, blank=True)

    objects = TenantScopedQuerySet.as_manager()

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.organization_id}: {self.plan} [{self.status}]"


class InvoiceStatus(models.TextChoices):
    ISSUED = "issued", "Issued"
    PAID = "paid", "Paid"
    VOID = "void", "Void"


class Invoice(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="invoices",
    )
    number = models.CharField(max_length=32, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="KZT")
    status = models.CharField(
        max_length=16, choices=InvoiceStatus.choices, default=InvoiceStatus.ISSUED
    )
    issued_at = models.DateField()
    due_at = models.DateField(null=True, blank=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.number} ({self.amount} {self.currency})"


class PlanChangeStatus(models.TextChoices):
    REQUESTED = "requested", "Requested"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"


class PlanChangeRequest(TimeStampedModel):
    """Client's self-service request to upgrade/downgrade the plan."""

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="plan_change_requests",
    )
    requested_plan = models.CharField(max_length=16, choices=Plan.choices)
    status = models.CharField(
        max_length=16,
        choices=PlanChangeStatus.choices,
        default=PlanChangeStatus.REQUESTED,
    )
    note = models.TextField(blank=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.organization_id} -> {self.requested_plan} [{self.status}]"
