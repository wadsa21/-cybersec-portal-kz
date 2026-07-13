from django.contrib import admin

from .models import Invoice, PlanChangeRequest, Subscription


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["organization", "plan", "status", "current_period_end"]
    list_filter = ["plan", "status"]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ["number", "organization", "amount", "currency", "status", "issued_at"]
    list_filter = ["status", "currency"]
    search_fields = ["number", "organization__name"]


@admin.register(PlanChangeRequest)
class PlanChangeRequestAdmin(admin.ModelAdmin):
    list_display = ["organization", "requested_plan", "status", "created_at"]
    list_filter = ["status", "requested_plan"]
    list_editable = ["status"]
