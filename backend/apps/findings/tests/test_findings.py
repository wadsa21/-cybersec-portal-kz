"""Findings: client-safe projection, internal-data hiding, isolation, audit."""
from __future__ import annotations

import pytest

from apps.common.models import AuditLogEntry, Comment
from apps.findings.models import ClientStatus, Evidence, Finding, FindingStatus

pytestmark = pytest.mark.django_db


def test_status_projected_to_client_safe_value(api, make_user, make_org, make_asset, make_finding):
    alice = make_user()
    org = make_org(name="A", admin=alice)
    asset = make_asset(org)
    f = make_finding(org, asset, status=FindingStatus.TRIAGED)

    api.force_authenticate(alice)
    resp = api.get(f"/api/findings/{f.id}/")
    assert resp.status_code == 200
    # Internal "triaged" must not leak; client sees the projection.
    assert resp.json()["status"] == "under_review"


def test_internal_evidence_and_comments_hidden(api, make_user, make_org, make_asset, make_finding):
    alice = make_user()
    org = make_org(name="A", admin=alice)
    asset = make_asset(org)
    f = make_finding(org, asset)
    Evidence.objects.create(organization=org, finding=f, label="public", internal=False)
    Evidence.objects.create(organization=org, finding=f, label="secret", internal=True)
    Comment.objects.create(organization=org, finding=f, body="client note", internal=False)
    Comment.objects.create(organization=org, finding=f, body="analyst note", internal=True)

    api.force_authenticate(alice)
    data = api.get(f"/api/findings/{f.id}/").json()
    labels = {e["label"] for e in data["evidence"]}
    bodies = {c["body"] for c in data["comments"]}
    assert labels == {"public"}
    assert bodies == {"client note"}


def test_client_can_only_change_client_status(api, make_user, make_org, make_asset, make_finding):
    alice = make_user()
    org = make_org(name="A", admin=alice)
    asset = make_asset(org)
    f = make_finding(org, asset, status=FindingStatus.REPORTED, title="Orig")

    api.force_authenticate(alice)
    resp = api.patch(
        f"/api/findings/{f.id}/",
        {"client_status": ClientStatus.IN_PROGRESS, "title": "HACKED", "status": "resolved"},
        format="json",
    )
    assert resp.status_code == 200
    f.refresh_from_db()
    assert f.client_status == ClientStatus.IN_PROGRESS
    assert f.title == "Orig"  # read-only field ignored
    assert f.status == FindingStatus.REPORTED  # provider status untouched


def test_client_status_change_is_audited(api, make_user, make_org, make_asset, make_finding):
    alice = make_user()
    org = make_org(name="A", admin=alice)
    asset = make_asset(org)
    f = make_finding(org, asset)

    api.force_authenticate(alice)
    api.patch(
        f"/api/findings/{f.id}/",
        {"client_status": ClientStatus.RISK_ACCEPTED},
        format="json",
    )
    entry = AuditLogEntry.objects.filter(object_type="Finding", action="status_change").first()
    assert entry is not None
    assert entry.detail["to"] == ClientStatus.RISK_ACCEPTED


def test_findings_are_tenant_isolated(api, make_user, make_org, make_asset, make_finding):
    alice, bob = make_user(), make_user()
    org_a = make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)
    make_finding(org_a, make_asset(org_a, value="a.kz"))
    b_finding = make_finding(org_b, make_asset(org_b, value="b.kz"))

    api.force_authenticate(alice)
    assert api.get(f"/api/findings/{b_finding.id}/").status_code == 404
    listed = api.get("/api/findings/").json()
    rows = listed["results"] if isinstance(listed, dict) else listed
    assert all(r["asset_value"] == "a.kz" for r in rows)


def test_description_encrypted_at_rest(make_org, make_asset, make_finding):
    org = make_org(name="A")
    asset = make_asset(org)
    make_finding(org, asset, description="TOP SECRET SQLi")
    from django.db import connection

    with connection.cursor() as cur:
        cur.execute("SELECT description FROM findings_finding")
        raw = cur.fetchone()[0]
    assert "TOP SECRET" not in raw  # stored ciphertext, not plaintext
