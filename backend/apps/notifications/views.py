from __future__ import annotations

from apps.common.viewsets import TenantScopedViewSet

from .models import NotificationPreference
from .serializers import NotificationPreferenceSerializer


class NotificationPreferenceViewSet(TenantScopedViewSet):
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    filterset_fields = ["channel", "is_active", "organization"]
