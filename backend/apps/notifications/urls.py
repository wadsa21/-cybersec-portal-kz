from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import NotificationPreferenceViewSet

router = DefaultRouter()
router.register(
    "notification-preferences",
    NotificationPreferenceViewSet,
    basename="notification-preference",
)

urlpatterns = router.urls
