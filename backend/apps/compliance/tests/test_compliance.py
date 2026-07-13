"""Compliance: bootstrap creates rows, export summarizes, tenant-scoped."""
from __future__ import annotations

import pytest

from apps.compliance.models import (
    ComplianceRequirement,
    ComplianceState,
    ComplianceStatus,
    Standard,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def requirements(db):
    for i in range(3):
        ComplianceRequirement.objects.create(
            standard=Standard.KZ_ET, code=f"ЕТ-{i}", title=f"Req {i}", ordering=i
        )


def test_bootstrap_creates_status_rows(api, make_user, make_org, requirements):
    alice = make_user()
    org = make_org(name="A", admin=alice)

    api.force_authenticate(alice)
    resp = api.post(
        "/api/compliance/status/bootstrap/",
        {"organization": org.id, "standard": Standard.KZ_ET},
        format="json",
    )
    assert resp.status_code == 200
    assert resp.json()["created"] == 3
    assert ComplianceStatus.objects.filter(organization=org).count() == 3


def test_bootstrap_rejects_foreign_org(api, make_user, make_org, requirements):
    alice, bob = make_user(), make_user()
    make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)

    api.force_authenticate(alice)
    resp = api.post(
        "/api/compliance/status/bootstrap/",
        {"organization": org_b.id},
        format="json",
    )
    assert resp.status_code == 403


def test_export_summarizes_states(api, make_user, make_org, requirements):
    alice = make_user()
    org = make_org(name="A", admin=alice)
    api.force_authenticate(alice)
    api.post(
        "/api/compliance/status/bootstrap/",
        {"organization": org.id},
        format="json",
    )
    st = ComplianceStatus.objects.filter(organization=org).first()
    api.patch(
        f"/api/compliance/status/{st.id}/",
        {"state": ComplianceState.COMPLIANT, "note": "done"},
        format="json",
    )

    resp = api.get(f"/api/compliance/status/export/?organization={org.id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["summary"]["compliant"] == 1
    assert body["summary"]["not_started"] == 2
    assert len(body["items"]) == 3
