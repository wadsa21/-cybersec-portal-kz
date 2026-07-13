"""Base viewset that enforces tenant isolation for every tenant-owned model.

A view that inherits TenantScopedViewSet CANNOT leak cross-tenant data: the
queryset is always filtered to the requesting user's organizations, and creates
are pinned to an organization the user actually belongs to.
"""
from __future__ import annotations

from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from .permissions import IsOrganizationMember, RoleRequired


class TenantScopedViewSet(viewsets.ModelViewSet):
    permission_classes = [IsOrganizationMember, RoleRequired]

    def get_queryset(self):
        return super().get_queryset().for_user(self.request.user)

    def _user_org_ids(self):
        return set(
            self.request.user.memberships.values_list("organization_id", flat=True)
        )

    def perform_create(self, serializer):
        organization = serializer.validated_data.get("organization")
        if organization is None:
            raise PermissionDenied("organization is required.")
        if (
            not self.request.user.is_superuser
            and organization.id not in self._user_org_ids()
        ):
            # Never let a user create a row under an org they don't belong to.
            raise PermissionDenied("You are not a member of that organization.")
        serializer.save()
