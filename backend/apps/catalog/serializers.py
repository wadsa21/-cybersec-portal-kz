from __future__ import annotations

from rest_framework import serializers

from apps.organizations.models import Asset

from .models import OrderStatus, ServiceCatalogItem, ServiceOrder


class ServiceCatalogItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCatalogItem
        fields = ["id", "kind", "level", "name", "description", "is_active"]


class ServiceOrderSerializer(serializers.ModelSerializer):
    catalog_item_name = serializers.CharField(
        source="catalog_item.name", read_only=True
    )

    class Meta:
        model = ServiceOrder
        fields = [
            "id",
            "organization",
            "catalog_item",
            "catalog_item_name",
            "scope",
            "status",
            "requested_window_start",
            "requested_window_end",
            "note",
            "created_at",
        ]
        # Clients never set status directly; it's provider-controlled.
        read_only_fields = ["status", "created_at"]

    def validate(self, attrs):
        organization = attrs.get("organization") or getattr(
            self.instance, "organization", None
        )
        scope = attrs.get("scope")
        if scope:
            foreign = [a for a in scope if a.organization_id != organization.id]
            if foreign:
                raise serializers.ValidationError(
                    {"scope": "All assets must belong to the same organization."}
                )
        return attrs
