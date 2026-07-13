from __future__ import annotations

from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.common.models import Severity
from apps.incidents.models import Incident
from apps.organizations.models import Asset

# SLA windows (hours to first reaction) per severity — defensive defaults.
_SLA_HOURS = {
    Severity.CRITICAL: 1,
    Severity.HIGH: 4,
    Severity.MEDIUM: 24,
    Severity.LOW: 72,
    Severity.INFO: 168,
}


class IncidentIngestSerializer(serializers.Serializer):
    """Strict validation of an untrusted, already-normalized payload."""

    source = serializers.CharField(max_length=64)
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(
        allow_blank=True, required=False, default="", max_length=10000
    )
    severity = serializers.IntegerField(
        min_value=int(Severity.INFO), max_value=int(Severity.CRITICAL)
    )
    external_id = serializers.CharField(
        max_length=128, required=False, allow_blank=True, default=""
    )
    asset_value = serializers.CharField(
        max_length=255, required=False, allow_blank=True, allow_null=True
    )
    raw = serializers.DictField(required=False, default=dict)

    def create(self, validated_data):
        organization = self.context["organization"]
        asset_value = validated_data.pop("asset_value", None)
        asset = None
        if asset_value:
            # Only match assets within the token's organization (no cross-tenant).
            asset = Asset.objects.filter(
                organization=organization, value=asset_value
            ).first()

        severity = validated_data["severity"]
        sla_due_at = timezone.now() + timedelta(hours=_SLA_HOURS.get(severity, 24))
        return Incident.objects.create(
            organization=organization,
            asset=asset,
            sla_due_at=sla_due_at,
            **validated_data,
        )
