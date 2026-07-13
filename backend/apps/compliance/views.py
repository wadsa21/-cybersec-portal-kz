from __future__ import annotations

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.common.viewsets import TenantScopedViewSet
from apps.organizations.models import Organization

from .models import (
    ComplianceRequirement,
    ComplianceState,
    ComplianceStatus,
    Standard,
)
from .serializers import ComplianceRequirementSerializer, ComplianceStatusSerializer


class ComplianceRequirementViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = ComplianceRequirement.objects.all()
    serializer_class = ComplianceRequirementSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["standard"]


class ComplianceStatusViewSet(TenantScopedViewSet):
    """Client's per-requirement status. Rows are normally created by `bootstrap`;
    the client then updates state/note. Export produces a regulator-ready package."""

    queryset = ComplianceStatus.objects.all()
    serializer_class = ComplianceStatusSerializer
    filterset_fields = ["organization", "state", "requirement__standard"]

    def get_queryset(self):
        return (
            ComplianceStatus.objects.for_user(self.request.user)
            .select_related("requirement")
        )

    def _require_own_org(self, org_id):
        organization = get_object_or_404(Organization, pk=org_id)
        if (
            not self.request.user.is_superuser
            and organization.id not in self._user_org_ids()
        ):
            raise PermissionDenied("Not a member of that organization.")
        return organization

    @action(detail=False, methods=["post"])
    def bootstrap(self, request):
        """Create missing ComplianceStatus rows for an org + standard."""
        org_id = request.data.get("organization")
        standard = request.data.get("standard", Standard.KZ_ET)
        if not org_id:
            raise ValidationError({"organization": "Required."})
        organization = self._require_own_org(org_id)

        requirements = ComplianceRequirement.objects.filter(standard=standard)
        existing = set(
            ComplianceStatus.objects.filter(
                organization=organization, requirement__standard=standard
            ).values_list("requirement_id", flat=True)
        )
        created = ComplianceStatus.objects.bulk_create(
            [
                ComplianceStatus(organization=organization, requirement=req)
                for req in requirements
                if req.id not in existing
            ]
        )
        return Response({"created": len(created), "total": requirements.count()})

    @action(detail=False, methods=["get"])
    def export(self, request):
        """Export the compliance package (status per requirement + summary)."""
        org_id = request.query_params.get("organization")
        if not org_id:
            raise ValidationError({"organization": "Required."})
        organization = self._require_own_org(org_id)

        statuses = (
            ComplianceStatus.objects.filter(organization=organization)
            .select_related("requirement")
            .order_by("requirement__ordering")
        )
        summary = {choice.value: 0 for choice in ComplianceState}
        items = []
        for st in statuses:
            summary[st.state] += 1
            items.append(
                {
                    "code": st.requirement.code,
                    "title": st.requirement.title,
                    "state": st.state,
                    "note": st.note,
                }
            )
        return Response(
            {
                "organization": organization.name,
                "generated_at": timezone.now().isoformat(),
                "summary": summary,
                "items": items,
            }
        )
