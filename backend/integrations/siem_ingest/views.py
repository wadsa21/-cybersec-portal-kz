from __future__ import annotations

import logging

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.notifications.tasks import notify_incident

logger = logging.getLogger(__name__)

from .adapters import get_adapter
from .models import IngestToken
from .serializers import IncidentIngestSerializer


class IncidentIngestView(APIView):
    """Untrusted external webhook. Authenticated by a per-org ingest token in the
    `X-Ingest-Token` header; rate-limited; payload strictly validated."""

    authentication_classes: list = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "siem_ingest"

    def post(self, request):
        raw_token = request.headers.get("X-Ingest-Token", "")
        token = IngestToken.objects.filter(
            token=raw_token, is_active=True
        ).select_related("organization").first()
        if token is None:
            return Response(
                {"detail": "Invalid ingest token."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not isinstance(request.data, dict):
            return Response(
                {"detail": "Payload must be a JSON object."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        normalized = get_adapter(request.data.get("source")).normalize(request.data)
        serializer = IncidentIngestSerializer(
            data=normalized, context={"organization": token.organization}
        )
        serializer.is_valid(raise_exception=True)
        incident = serializer.save()

        # The incident is already persisted; a broker outage must not fail the
        # webhook. Enqueue notification best-effort.
        try:
            notify_incident.delay(incident.id)
        except Exception:  # pragma: no cover - broker connectivity
            logger.exception("Failed to enqueue notification for incident %s", incident.id)

        return Response({"id": incident.id}, status=status.HTTP_201_CREATED)
