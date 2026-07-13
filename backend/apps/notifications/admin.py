from django.contrib import admin

from .models import NotificationPreference


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = [
        "organization",
        "channel",
        "destination",
        "min_severity",
        "is_active",
    ]
    list_filter = ["channel", "is_active"]
