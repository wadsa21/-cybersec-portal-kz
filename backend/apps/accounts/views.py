from __future__ import annotations

from urllib.parse import quote

from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, MFASetupSerializer, RegisterSerializer


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "registered"}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)


class MFAProvisionView(APIView):
    """Create (or reuse) an unconfirmed TOTP device and return provisioning data."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        device, _ = TOTPDevice.objects.get_or_create(
            user=request.user, confirmed=False, defaults={"name": "default"}
        )
        issuer = "CyberSecPortal"
        label = quote(f"{issuer}:{request.user.get_username()}")
        secret = device.config_url  # otpauth:// URI for QR
        return Response(
            {
                "otpauth_url": secret,
                "provisioning_label": label,
                "confirmed": device.confirmed,
            }
        )


class MFAConfirmView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MFASetupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data["otp_token"].strip()
        device = TOTPDevice.objects.filter(user=request.user, confirmed=False).first()
        if device is None:
            return Response(
                {"detail": "No pending MFA device. Provision first."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not device.verify_token(token):
            return Response(
                {"otp_token": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST
            )
        device.confirmed = True
        device.save(update_fields=["confirmed"])
        return Response({"detail": "MFA enabled."})


class MFAStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"mfa_enabled": request.user.has_confirmed_mfa()})
