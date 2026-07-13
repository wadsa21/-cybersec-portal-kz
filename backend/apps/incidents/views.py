from __future__ import annotations

from django.db.models import Count
from django.db.models.functions import TruncDate
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.audit import AuditAction, record_audit
from apps.common.permissions import IsOrganizationMember, RoleRequired

from .models import Incident
from .serializers import IncidentSerializer


class IncidentViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Client-facing monitoring feed. Incidents arrive via ingest/admin; the
    client can acknowledge/close and view an SLA-aware trend."""

    serializer_class = IncidentSerializer
    permission_classes = [IsOrganizationMember, RoleRequired]
    filterset_fields = ["severity", "status", "asset", "source", "organization"]

    def get_queryset(self):
        return Incident.objects.for_user(self.request.user).select_related("asset")

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        record_audit(
            organization=instance.organization,
            actor=request.user,
            action=AuditAction.VIEW,
            obj=instance,
        )
        return Response(self.get_serializer(instance).data)

    def perform_update(self, serializer):
        before = serializer.instance.status
        incident = serializer.save()
        if before != incident.status:
            record_audit(
                organization=incident.organization,
                actor=self.request.user,
                action=AuditAction.STATUS_CHANGE,
                obj=incident,
                detail={"from": before, "to": incident.status},
            )

    @action(detail=False, methods=["get"])
    def trend(self, request):
        """Count of incidents per day per severity (simple trend viz)."""
        rows = (
            self.get_queryset()
            .annotate(day=TruncDate("created_at"))
            .values("day", "severity")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        return Response(list(rows))
