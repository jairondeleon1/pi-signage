from django.contrib import admin

from .models import Device, Location


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    search_fields = ("name", "address")


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "playlist", "is_online", "last_seen_at", "is_active", "token")
    list_filter = ("location", "is_active")
    readonly_fields = ("token", "last_seen_at", "last_synced_manifest_version", "app_version", "created_at")
    search_fields = ("name",)

    @admin.display(boolean=True, description="Online")
    def is_online(self, obj):
        return obj.is_online
