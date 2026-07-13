from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import Asset, Membership, Organization, Role

User = get_user_model()


class OrganizationSerializer(serializers.ModelSerializer):
    my_role = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = ["id", "name", "bin", "is_active", "my_role", "created_at"]
        read_only_fields = ["is_active", "created_at"]

    def get_my_role(self, obj) -> str | None:
        user = self.context["request"].user
        membership = obj.memberships.filter(user=user).first()
        return membership.role if membership else None

    def create(self, validated_data):
        user = self.context["request"].user
        with transaction.atomic():
            org = Organization.objects.create(**validated_data)
            # Creator becomes org admin.
            Membership.objects.create(organization=org, user=user, role=Role.ORG_ADMIN)
        return org


class MembershipSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(write_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "organization", "role", "email", "username", "user_email"]
        read_only_fields = ["organization"]

    def create(self, validated_data):
        email = validated_data.pop("email")
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError(
                {"email": "No user with this email. Invite flow is a later step."}
            ) from exc
        organization = validated_data["organization"]
        if Membership.objects.filter(organization=organization, user=user).exists():
            raise serializers.ValidationError({"email": "Already a member."})
        return Membership.objects.create(user=user, **validated_data)


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = [
            "id",
            "organization",
            "kind",
            "value",
            "criticality",
            "description",
            "created_at",
        ]
        read_only_fields = ["created_at"]
