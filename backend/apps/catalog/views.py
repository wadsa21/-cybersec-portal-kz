from __future__ import annotations

from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.viewsets import TenantScopedViewSet

from .models import ServiceCatalogItem, ServiceOrder
from .serializers import ServiceCatalogItemSerializer, ServiceOrderSerializer


class ServiceCatalogItemViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Read-only catalog visible to any authenticated user."""

    queryset = ServiceCatalogItem.objects.filter(is_active=True)
    serializer_class = ServiceCatalogItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["kind", "level"]


class ServiceOrderViewSet(TenantScopedViewSet):
    queryset = ServiceOrder.objects.all()
    serializer_class = ServiceOrderSerializer
    filterset_fields = ["status", "organization", "catalog_item"]

    def perform_create(self, serializer):
        # Reuse tenant guard, then stamp the creator.
        organization = serializer.validated_data.get("organization")
        if (
            not self.request.user.is_superuser
            and organization is not None
            and organization.id not in self._user_org_ids()
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You are not a member of that organization.")
        serializer.save(created_by=self.request.user)
