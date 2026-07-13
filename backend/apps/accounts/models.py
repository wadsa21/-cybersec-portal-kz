"""Custom user. Login is username-based; email is unique for invites/notices."""
from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models
from django_otp.plugins.otp_totp.models import TOTPDevice


class User(AbstractUser):
    email = models.EmailField("email address", unique=True)

    def has_confirmed_mfa(self) -> bool:
        return TOTPDevice.objects.filter(user=self, confirmed=True).exists()

    def __str__(self) -> str:  # pragma: no cover
        return self.get_username()
