from django.contrib import admin

from .models import IngestToken


@admin.register(IngestToken)
class IngestTokenAdmin(admin.ModelAdmin):
    list_display = ["organization", "name", "is_active", "created_at"]
    list_filter = ["is_active"]
    readonly_fields = ["token"]
    search_fields = ["organization__name"]
