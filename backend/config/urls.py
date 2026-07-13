"""Root URL configuration."""
from __future__ import annotations

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health(_request) -> JsonResponse:
    """Liveness/readiness probe for docker-compose & orchestrators."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    # API
    path("api/auth/", include("apps.accounts.urls")),
    path("api/", include("apps.organizations.urls")),
    path("api/", include("apps.catalog.urls")),
    path("api/", include("apps.findings.urls")),
    path("api/", include("apps.incidents.urls")),
    path("api/", include("apps.compliance.urls")),
    path("api/", include("apps.billing.urls")),
    path("api/", include("apps.notifications.urls")),
    path("api/threat-intel/", include("integrations.threat_intel.urls")),
    # OpenAPI schema & docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # Untrusted external ingest (rate-limited, strictly validated)
    path("ingest/", include("integrations.siem_ingest.urls")),
]
