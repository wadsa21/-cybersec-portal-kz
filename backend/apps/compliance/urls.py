from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import ComplianceRequirementViewSet, ComplianceStatusViewSet

router = DefaultRouter()
router.register(
    "compliance/requirements",
    ComplianceRequirementViewSet,
    basename="compliance-requirement",
)
router.register(
    "compliance/status", ComplianceStatusViewSet, basename="compliance-status"
)

urlpatterns = router.urls
