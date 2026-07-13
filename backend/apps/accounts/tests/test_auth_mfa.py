"""Auth + mandatory MFA flow."""
from __future__ import annotations

import pytest
from django_otp.oath import TOTP
from django_otp.plugins.otp_totp.models import TOTPDevice

pytestmark = pytest.mark.django_db


def _current_token(device: TOTPDevice) -> str:
    totp = TOTP(device.bin_key, device.step, device.t0, device.digits)
    return str(totp.token()).zfill(device.digits)


def test_register_and_login_without_mfa(api):
    resp = api.post(
        "/api/auth/register/",
        {"username": "neo", "email": "neo@example.kz", "password": "Trinity123!"},
        format="json",
    )
    assert resp.status_code == 201

    resp = api.post(
        "/api/auth/login/",
        {"username": "neo", "password": "Trinity123!"},
        format="json",
    )
    assert resp.status_code == 200
    assert "access" in resp.json()
    assert resp.json()["mfa_enabled"] is False


def test_login_requires_token_once_mfa_confirmed(api, make_user):
    user = make_user(username="morpheus")
    device = TOTPDevice.objects.create(user=user, name="d", confirmed=True)

    # Missing token -> rejected.
    resp = api.post(
        "/api/auth/login/",
        {"username": "morpheus", "password": "StrongPassw0rd!"},
        format="json",
    )
    assert resp.status_code == 400
    assert "otp_token" in resp.json()

    # Correct token -> succeeds.
    resp = api.post(
        "/api/auth/login/",
        {
            "username": "morpheus",
            "password": "StrongPassw0rd!",
            "otp_token": _current_token(device),
        },
        format="json",
    )
    assert resp.status_code == 200
    assert resp.json()["mfa_enabled"] is True


def test_mfa_provision_and_confirm(api, make_user):
    user = make_user(username="tank")
    api.force_authenticate(user)

    resp = api.post("/api/auth/mfa/provision/", {}, format="json")
    assert resp.status_code == 200
    assert resp.json()["otpauth_url"].startswith("otpauth://")

    device = TOTPDevice.objects.get(user=user, confirmed=False)
    resp = api.post(
        "/api/auth/mfa/confirm/", {"otp_token": _current_token(device)}, format="json"
    )
    assert resp.status_code == 200
    device.refresh_from_db()
    assert device.confirmed is True
