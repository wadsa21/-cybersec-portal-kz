from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import AssetViewSet, MembershipViewSet, OrganizationViewSet

router = DefaultRouter()
router.register("organizations", OrganizationViewSet, basename="organization")
router.register("memberships", MembershipViewSet, basename="membership")
router.register("assets", AssetViewSet, basename="asset")

urlpatterns = router.urls
