"""Self-service notification preferences (who gets alerted, and above what severity)."""
from __future__ import annotations

from django.db import models

from apps.common.models import Severity, TenantScopedQuerySet, TimeStampedModel


class Channel(models.TextChoices):
    EMAIL = "email", "Email"
    TELEGRAM = "telegram", "Telegram"


class NotificationPreference(TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )
    channel = models.CharField(max_length=16, choices=Channel.choices)
    destination = models.CharField(max_length=255)  # email address or chat id
    min_severity = models.IntegerField(
        choices=Severity.choices, default=Severity.HIGH
    )
    notify_findings = models.BooleanField(default=True)
    notify_incidents = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    objects = TenantScopedQuerySet.as_manager()

    class Meta:
        ordering = ["channel", "destination"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.channel}:{self.destination} (>= {self.get_min_severity_display()})"
