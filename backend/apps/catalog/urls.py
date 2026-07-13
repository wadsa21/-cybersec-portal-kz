from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import ServiceCatalogItemViewSet, ServiceOrderViewSet

router = DefaultRouter()
router.register("catalog", ServiceCatalogItemViewSet, basename="catalog-item")
router.register("orders", ServiceOrderViewSet, basename="service-order")

urlpatterns = router.urls
