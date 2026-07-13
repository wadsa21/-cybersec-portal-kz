from __future__ import annotations

from django.urls import path

from .views import IncidentIngestView

urlpatterns = [
    path("incidents/", IncidentIngestView.as_view(), name="ingest-incident"),
]
