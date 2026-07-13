from django.contrib import admin

from .models import ServiceCatalogItem, ServiceOrder


@admin.register(ServiceCatalogItem)
class ServiceCatalogItemAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "level", "is_active"]
    list_filter = ["kind", "level", "is_active"]


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    """Provider's lightweight order queue (MVP internal console)."""

    list_display = ["id", "organization", "catalog_item", "status", "created_at"]
    list_filter = ["status", "catalog_item__kind"]
    list_editable = ["status"]
    search_fields = ["organization__name"]
    filter_horizontal = ["scope"]
