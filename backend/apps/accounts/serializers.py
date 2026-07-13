from __future__ import annotations

from django.contrib.auth import authenticate, get_user_model
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=10)

    class Meta:
        model = User
        fields = ["username", "email", "password", "first_name", "last_name"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """Password + TOTP. If the user has a confirmed device, `otp_token` is required."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    otp_token = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if user is None or not user.is_active:
            raise serializers.ValidationError("Invalid credentials.")

        if user.has_confirmed_mfa():
            token = (attrs.get("otp_token") or "").strip()
            if not token:
                raise serializers.ValidationError(
                    {"otp_token": "MFA token required."}, code="mfa_required"
                )
            device = _matching_totp(user, token)
            if device is None:
                raise serializers.ValidationError({"otp_token": "Invalid MFA token."})

        attrs["user"] = user
        return attrs

    def to_representation(self, instance):
        user = instance["user"]
        refresh = RefreshToken.for_user(user)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "mfa_enabled": user.has_confirmed_mfa(),
        }


class MFASetupSerializer(serializers.Serializer):
    otp_token = serializers.CharField()


def _matching_totp(user, token: str) -> TOTPDevice | None:
    for device in TOTPDevice.objects.filter(user=user, confirmed=True):
        if device.verify_token(token):
            return device
    return None
