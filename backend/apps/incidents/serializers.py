from __future__ import annotations

from rest_framework import serializers

from .models import Incident, IncidentStatus


class IncidentSerializer(serializers.ModelSerializer):
    severity_label = serializers.CharField(source="get_severity_display", read_only=True)
    asset_value = serializers.CharField(source="asset.value", read_only=True)
    sla_breached = serializers.BooleanField(read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "organization",
            "asset",
            "asset_value",
            "source",
            "title",
            "description",
            "severity",
            "severity_label",
            "status",
            "sla_due_at",
            "sla_breached",
            "created_at",
        ]
        # Client may acknowledge/close; source data is provider/ingest-owned.
        read_only_fields = [
            "organization",
            "asset",
            "source",
            "title",
            "description",
            "severity",
            "sla_due_at",
            "created_at",
        ]

    def validate_status(self, value):
        if value not in IncidentStatus.values:
            raise serializers.ValidationError("Invalid status.")
        return value
