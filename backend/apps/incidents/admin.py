from django.contrib import admin

from .models import Incident


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "organization",
        "asset",
        "source",
        "severity",
        "status",
        "sla_due_at",
    ]
    list_filter = ["severity", "status", "source"]
    list_editable = ["status"]
    search_fields = ["title", "organization__name", "external_id"]
