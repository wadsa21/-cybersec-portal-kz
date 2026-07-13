from __future__ import annotations

from rest_framework import serializers

from .models import ComplianceRequirement, ComplianceStatus


class ComplianceRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceRequirement
        fields = ["id", "standard", "code", "title", "description", "ordering"]


class ComplianceStatusSerializer(serializers.ModelSerializer):
    code = serializers.CharField(source="requirement.code", read_only=True)
    title = serializers.CharField(source="requirement.title", read_only=True)
    description = serializers.CharField(
        source="requirement.description", read_only=True
    )

    class Meta:
        model = ComplianceStatus
        fields = [
            "id",
            "organization",
            "requirement",
            "code",
            "title",
            "description",
            "state",
            "note",
            "updated_at",
        ]
        read_only_fields = ["updated_at"]
