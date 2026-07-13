from __future__ import annotations

from django.urls import path

from .views import CVELookupView

urlpatterns = [
    path("cve/<str:cve_id>/", CVELookupView.as_view(), name="cve-lookup"),
]
