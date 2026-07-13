from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import InvoiceViewSet, PlanChangeRequestViewSet, SubscriptionViewSet

router = DefaultRouter()
router.register("subscriptions", SubscriptionViewSet, basename="subscription")
router.register("invoices", InvoiceViewSet, basename="invoice")
router.register(
    "plan-change-requests", PlanChangeRequestViewSet, basename="plan-change-request"
)

urlpatterns = router.urls
