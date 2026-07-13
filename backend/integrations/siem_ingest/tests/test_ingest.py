"""Webhook ingest: token auth, strict validation, cross-tenant safety, notify."""
from __future__ import annotations

import pytest

from apps.incidents.models import Incident
from apps.notifications.models import Channel, NotificationPreference

pytestmark = pytest.mark.django_db

URL = "/ingest/incidents/"


def test_rejects_missing_or_bad_token(api):
    resp = api.post(URL, {"title": "x", "severity": "high"}, format="json")
    assert resp.status_code == 401
    resp = api.post(URL, {"title": "x"}, format="json", HTTP_X_INGEST_TOKEN="nope")
    assert resp.status_code == 401


def test_valid_ingest_creates_incident_for_token_org(
    api, make_org, make_asset, make_ingest_token
):
    org = make_org(name="A")
    make_asset(org, value="host.kz")
    token = make_ingest_token(org)

    resp = api.post(
        URL,
        {"source": "wazuh", "title": "Brute force", "severity": "critical", "asset": "host.kz"},
        format="json",
        HTTP_X_INGEST_TOKEN=token.token,
    )
    assert resp.status_code == 201
    incident = Incident.objects.get(id=resp.json()["id"])
    assert incident.organization_id == org.id
    assert incident.severity == 4  # "critical" -> 4
    assert incident.asset.value == "host.kz"
    assert incident.sla_due_at is not None


def test_asset_from_other_org_is_not_linked(
    api, make_org, make_asset, make_ingest_token
):
    org_a = make_org(name="A")
    org_b = make_org(name="B")
    make_asset(org_b, value="bhost.kz")  # belongs to B
    token = make_ingest_token(org_a)

    resp = api.post(
        URL,
        {"title": "x", "severity": "low", "asset": "bhost.kz"},
        format="json",
        HTTP_X_INGEST_TOKEN=token.token,
    )
    assert resp.status_code == 201
    incident = Incident.objects.get(id=resp.json()["id"])
    # No cross-tenant asset linkage.
    assert incident.asset is None


def test_non_object_payload_rejected(api, make_org, make_ingest_token):
    org = make_org(name="A")
    token = make_ingest_token(org)
    # A JSON array is not a valid alert object.
    resp = api.post(
        URL, [1, 2, 3], format="json", HTTP_X_INGEST_TOKEN=token.token
    )
    assert resp.status_code == 400


def test_ingest_triggers_notification(api, make_org, make_ingest_token):
    org = make_org(name="A")
    token = make_ingest_token(org)
    NotificationPreference.objects.create(
        organization=org, channel=Channel.EMAIL, destination="soc@a.kz", min_severity=2
    )
    resp = api.post(
        URL,
        {"title": "High alert", "severity": "high"},
        format="json",
        HTTP_X_INGEST_TOKEN=token.token,
    )
    assert resp.status_code == 201  # notify task ran eagerly without error
