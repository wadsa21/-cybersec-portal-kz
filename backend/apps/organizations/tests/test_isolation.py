"""Tenant-isolation tests. These come BEFORE features: org A must never be able
to read or write org B's data, at both the model and the API layer."""
from __future__ import annotations

import pytest

from apps.organizations.models import Asset, AssetKind

pytestmark = pytest.mark.django_db


# --- Model layer ------------------------------------------------------------

def test_for_user_returns_only_own_org_assets(make_user, make_org, make_asset):
    alice = make_user()
    bob = make_user()
    org_a = make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)
    a_asset = make_asset(org_a, value="a.kz")
    make_asset(org_b, value="b.kz")

    visible = set(Asset.objects.for_user(alice).values_list("id", flat=True))
    assert visible == {a_asset.id}


# --- API layer --------------------------------------------------------------

def test_asset_list_scoped_to_membership(api, make_user, make_org, make_asset):
    alice = make_user()
    bob = make_user()
    org_a = make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)
    make_asset(org_a, value="a.kz")
    make_asset(org_b, value="b.kz")

    api.force_authenticate(alice)
    resp = api.get("/api/assets/")
    assert resp.status_code == 200
    values = {row["value"] for row in resp.json()["results"]} if isinstance(
        resp.json(), dict
    ) else {row["value"] for row in resp.json()}
    assert values == {"a.kz"}


def test_cannot_retrieve_other_orgs_asset(api, make_user, make_org, make_asset):
    alice = make_user()
    bob = make_user()
    make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)
    b_asset = make_asset(org_b, value="b.kz")

    api.force_authenticate(alice)
    resp = api.get(f"/api/assets/{b_asset.id}/")
    assert resp.status_code == 404  # not 403 — existence itself is hidden


def test_cannot_create_asset_under_foreign_org(api, make_user, make_org):
    alice = make_user()
    bob = make_user()
    make_org(name="A", admin=alice)
    org_b = make_org(name="B", admin=bob)

    api.force_authenticate(alice)
    resp = api.post(
        "/api/assets/",
        {"organization": org_b.id, "kind": AssetKind.DOMAIN, "value": "evil.kz"},
        format="json",
    )
    assert resp.status_code == 403
    assert not Asset.objects.filter(value="evil.kz").exists()


def test_organization_list_scoped(api, make_user, make_org):
    alice = make_user()
    bob = make_user()
    make_org(name="A", admin=alice)
    make_org(name="B", admin=bob)

    api.force_authenticate(alice)
    resp = api.get("/api/organizations/")
    assert resp.status_code == 200
    payload = resp.json()
    rows = payload["results"] if isinstance(payload, dict) else payload
    assert {row["name"] for row in rows} == {"A"}


def test_membership_list_scoped(api, make_user, make_org):
    alice = make_user()
    bob = make_user()
    make_org(name="A", admin=alice)
    make_org(name="B", admin=bob)

    api.force_authenticate(alice)
    resp = api.get("/api/memberships/")
    assert resp.status_code == 200
    payload = resp.json()
    rows = payload["results"] if isinstance(payload, dict) else payload
    # Alice sees only her own org's memberships.
    assert all(m["user_email"] == alice.email for m in rows)
