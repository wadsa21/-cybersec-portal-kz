from __future__ import annotations

from rest_framework import serializers

from apps.common.models import Comment

from .models import ClientStatus, Evidence, Finding


class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = ["id", "label", "note", "file", "created_at"]


class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "body", "author_name", "created_at"]


class FindingSerializer(serializers.ModelSerializer):
    """Client-facing view of a finding.

    - `status` is the client-safe projection of the internal lifecycle.
    - Only `client_status` is writable by the client.
    - Only non-internal evidence/comments are exposed.
    """

    status = serializers.CharField(source="client_facing_status", read_only=True)
    severity_label = serializers.CharField(source="get_severity_display", read_only=True)
    asset_value = serializers.CharField(source="asset.value", read_only=True)
    evidence = serializers.SerializerMethodField()
    comments = serializers.SerializerMethodField()

    class Meta:
        model = Finding
        fields = [
            "id",
            "organization",
            "asset",
            "asset_value",
            "title",
            "description",
            "remediation",
            "cvss_score",
            "cve_id",
            "severity",
            "severity_label",
            "status",
            "client_status",
            "due_date",
            "evidence",
            "comments",
            "created_at",
        ]
        # Everything except client_status is provider-owned / read-only here.
        read_only_fields = [
            "organization",
            "asset",
            "title",
            "description",
            "remediation",
            "cvss_score",
            "cve_id",
            "severity",
            "due_date",
            "created_at",
        ]

    def get_evidence(self, obj):
        items = obj.evidence.filter(internal=False)
        return EvidenceSerializer(items, many=True, context=self.context).data

    def get_comments(self, obj):
        items = obj.comments.filter(internal=False)
        return CommentSerializer(items, many=True, context=self.context).data

    def validate_client_status(self, value):
        if value not in ClientStatus.values:
            raise serializers.ValidationError("Invalid client status.")
        return value
