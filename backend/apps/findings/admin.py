from django.contrib import admin

from apps.common.models import Comment

from .models import Evidence, Finding


class EvidenceInline(admin.TabularInline):
    model = Evidence
    extra = 0


class CommentInline(admin.TabularInline):
    model = Comment
    fk_name = "finding"
    extra = 0
    fields = ["author", "body", "internal", "created_at"]
    readonly_fields = ["created_at"]


@admin.register(Finding)
class FindingAdmin(admin.ModelAdmin):
    """Provider entry point for findings (MVP internal console)."""

    list_display = [
        "title",
        "organization",
        "asset",
        "severity",
        "status",
        "client_status",
        "due_date",
    ]
    list_filter = ["severity", "status", "client_status"]
    list_editable = ["status"]
    search_fields = ["title", "organization__name", "cve_id"]
    inlines = [EvidenceInline, CommentInline]
