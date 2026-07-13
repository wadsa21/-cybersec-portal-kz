from __future__ import annotations

from rest_framework import serializers

from .models import NotificationPreference


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            "id",
            "organization",
            "channel",
            "destination",
            "min_severity",
            "notify_findings",
            "notify_incidents",
            "is_active",
        ]
