from __future__ import annotations

from rest_framework import serializers

from .models import Invoice, PlanChangeRequest, Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = [
            "id",
            "organization",
            "plan",
            "status",
            "current_period_start",
            "current_period_end",
        ]
        read_only_fields = fields


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = [
            "id",
            "organization",
            "number",
            "amount",
            "currency",
            "status",
            "issued_at",
            "due_at",
        ]
        read_only_fields = fields


class PlanChangeRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanChangeRequest
        fields = ["id", "organization", "requested_plan", "status", "note", "created_at"]
        # Client sets requested_plan/note; provider owns status.
        read_only_fields = ["status", "created_at"]
