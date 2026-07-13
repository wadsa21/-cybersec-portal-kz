from __future__ import annotations

from apps.common.viewsets import TenantScopedViewSet

from .models import Invoice, PlanChangeRequest, Subscription
from .serializers import (
    InvoiceSerializer,
    PlanChangeRequestSerializer,
    SubscriptionSerializer,
)


class SubscriptionViewSet(TenantScopedViewSet):
    # Read-only for clients — the provider manages subscriptions.
    http_method_names = ["get", "head", "options"]
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    filterset_fields = ["organization", "status"]

    def get_queryset(self):
        return Subscription.objects.for_user(self.request.user)


class InvoiceViewSet(TenantScopedViewSet):
    http_method_names = ["get", "head", "options"]
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    filterset_fields = ["organization", "status"]

    def get_queryset(self):
        return Invoice.objects.for_user(self.request.user)


class PlanChangeRequestViewSet(TenantScopedViewSet):
    """Client self-service upgrade/downgrade request (no real payment)."""

    queryset = PlanChangeRequest.objects.all()
    serializer_class = PlanChangeRequestSerializer
    filterset_fields = ["organization", "status"]
