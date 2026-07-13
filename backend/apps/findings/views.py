from __future__ import annotations

from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.audit import AuditAction, record_audit
from apps.common.models import Comment
from apps.common.permissions import IsOrganizationMember, RoleRequired

from .models import Finding
from .serializers import CommentSerializer, FindingSerializer


class FindingViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Client-facing findings. Clients read findings and self-service only
    `client_status`; findings are created by the provider (admin / ingest)."""

    serializer_class = FindingSerializer
    permission_classes = [IsOrganizationMember, RoleRequired]
    filterset_fields = ["severity", "status", "client_status", "asset", "organization"]

    def get_queryset(self):
        return (
            Finding.objects.for_user(self.request.user)
            .select_related("asset")
            .prefetch_related("evidence", "comments")
        )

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
        before = serializer.instance.client_status
        finding = serializer.save()
        if before != finding.client_status:
            record_audit(
                organization=finding.organization,
                actor=self.request.user,
                action=AuditAction.STATUS_CHANGE,
                obj=finding,
                detail={"from": before, "to": finding.client_status},
            )

    @action(detail=True, methods=["post"])
    def comments(self, request, pk=None):
        """Client adds a (non-internal) comment to the finding thread."""
        finding = self.get_object()
        body = (request.data.get("body") or "").strip()
        if not body:
            return Response(
                {"body": "This field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        comment = Comment.objects.create(
            organization=finding.organization,
            author=request.user,
            finding=finding,
            body=body,
            internal=False,
        )
        return Response(
            CommentSerializer(comment).data, status=status.HTTP_201_CREATED
        )
