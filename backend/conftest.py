from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.organizations.models import Asset, AssetKind, Membership, Organization, Role

User = get_user_model()


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def make_user(db):
    counter = {"n": 0}

    def _make(**kwargs):
        counter["n"] += 1
        n = counter["n"]
        defaults = dict(
            username=f"user{n}",
            email=f"user{n}@example.kz",
            password="StrongPassw0rd!",
        )
        defaults.update(kwargs)
        password = defaults.pop("password")
        user = User(**defaults)
        user.set_password(password)
        user.save()
        return user

    return _make


@pytest.fixture
def make_org(db):
    def _make(name="Org", admin=None):
        org = Organization.objects.create(name=name)
        if admin is not None:
            Membership.objects.create(
                organization=org, user=admin, role=Role.ORG_ADMIN
            )
        return org

    return _make


@pytest.fixture
def make_asset(db):
    def _make(org, value="example.kz", kind=AssetKind.DOMAIN):
        return Asset.objects.create(organization=org, kind=kind, value=value)

    return _make


from cryptography.fernet import Fernet

_TEST_ENCRYPTION_KEY = Fernet.generate_key().decode()


@pytest.fixture(autouse=True)
def _test_runtime(settings):
    # Run background tasks synchronously in tests (no broker needed).
    settings.CELERY_TASK_ALWAYS_EAGER = True
    settings.CELERY_TASK_EAGER_PROPAGATES = True
    # pytest-django forces DEBUG=False, so provide an explicit encryption key.
    settings.FIELD_ENCRYPTION_KEY = _TEST_ENCRYPTION_KEY
    from apps.common import fields as common_fields

    common_fields._fernet.cache_clear()


@pytest.fixture
def make_finding(db):
    from apps.findings.models import Finding

    def _make(org, asset, **kwargs):
        defaults = dict(title="Finding", severity=3)
        defaults.update(kwargs)
        return Finding.objects.create(organization=org, asset=asset, **defaults)

    return _make


@pytest.fixture
def make_ingest_token(db):
    from integrations.siem_ingest.models import IngestToken

    def _make(org):
        return IngestToken.objects.create(organization=org)

    return _make
