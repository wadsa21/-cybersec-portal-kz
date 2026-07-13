"""Field-level encryption for sensitive data (e.g. finding details, evidence).

Values are encrypted at rest in the DB with Fernet (AES-128-CBC + HMAC) using
FIELD_ENCRYPTION_KEY. In DEBUG with no key configured, a deterministic dev key
is derived so local runs work; production MUST set FIELD_ENCRYPTION_KEY.
"""
from __future__ import annotations

import base64
import hashlib
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import models


@lru_cache(maxsize=1)
def _fernet() -> Fernet:
    key = settings.FIELD_ENCRYPTION_KEY
    if not key:
        if not settings.DEBUG:
            raise ImproperlyConfigured(
                "FIELD_ENCRYPTION_KEY must be set outside DEBUG."
            )
        # Deterministic dev-only key so local encrypt/decrypt round-trips.
        digest = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
        key = base64.urlsafe_b64encode(digest).decode()
    return Fernet(key if isinstance(key, bytes) else key.encode())


class EncryptedTextField(models.TextField):
    """TextField whose value is transparently encrypted in the database."""

    def get_prep_value(self, value):
        if value is None:
            return value
        token = _fernet().encrypt(str(value).encode())
        return token.decode()

    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        try:
            return _fernet().decrypt(value.encode()).decode()
        except (InvalidToken, ValueError):
            # Value predates encryption / wrong key — return raw rather than 500.
            return value
