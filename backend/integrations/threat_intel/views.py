from __future__ import annotations

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import enrich_cve


class CVELookupView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, cve_id: str):
        data = enrich_cve(cve_id)
        if data is None:
            return Response({"detail": "Invalid CVE id."}, status=400)
        return Response(data)
