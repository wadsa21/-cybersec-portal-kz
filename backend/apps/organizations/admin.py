from django.contrib import admin

from .models import Asset, Membership, Organization


class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["name", "bin", "is_active", "created_at"]
    search_fields = ["name", "bin"]
    inlines = [MembershipInline]


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ["value", "kind", "criticality", "organization"]
    list_filter = ["kind", "criticality"]
    search_fields = ["value"]
