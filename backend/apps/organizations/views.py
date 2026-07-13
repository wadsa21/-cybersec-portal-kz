from __future__ import annotations

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import IsOrganizationMember, RoleRequired
from apps.common.viewsets import TenantScopedViewSet

from .models import Asset, Membership, Organization, Role
from .serializers import AssetSerializer, MembershipSerializer, OrganizationSerializer


class OrganizationViewSet(viewsets.ModelViewSet):
    """Tenant root. Users only see organizations they belong to; creating one
    makes the creator its admin."""

    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Organization.objects.all()
        org_ids = user.memberships.values_list("organization_id", flat=True)
        return Organization.objects.filter(id__in=list(org_ids))


class MembershipViewSet(TenantScopedViewSet):
    serializer_class = MembershipSerializer
    queryset = Membership.objects.all()
    # Only org admins manage memberships.
    write_roles = (Role.ORG_ADMIN,)

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Membership.objects.all()
        org_ids = user.memberships.values_list("organization_id", flat=True)
        return Membership.objects.filter(organization_id__in=list(org_ids))

    def perform_create(self, serializer):
        organization = serializer.validated_data["organization"]
        if (
            not self.request.user.is_superuser
            and organization.id not in self._user_org_ids()
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Not a member of that organization.")
        serializer.save()


class AssetViewSet(TenantScopedViewSet):
    serializer_class = AssetSerializer
    queryset = Asset.objects.all()
    filterset_fields = ["kind", "criticality", "organization"]
    permission_classes = [IsOrganizationMember, RoleRequired]
