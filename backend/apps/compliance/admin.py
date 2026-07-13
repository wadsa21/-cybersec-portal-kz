from django.contrib import admin

from .models import ComplianceRequirement, ComplianceStatus


@admin.register(ComplianceRequirement)
class ComplianceRequirementAdmin(admin.ModelAdmin):
    list_display = ["code", "title", "standard", "ordering"]
    list_filter = ["standard"]
    search_fields = ["code", "title"]


@admin.register(ComplianceStatus)
class ComplianceStatusAdmin(admin.ModelAdmin):
    list_display = ["organization", "requirement", "state", "updated_at"]
    list_filter = ["state", "requirement__standard"]
