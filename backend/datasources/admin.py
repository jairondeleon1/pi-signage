from django.contrib import admin

from .models import DataSourceConnection


@admin.register(DataSourceConnection)
class DataSourceConnectionAdmin(admin.ModelAdmin):
    list_display = ("name", "provider_key", "is_active", "updated_at")
    list_filter = ("provider_key", "is_active")
    search_fields = ("name",)
