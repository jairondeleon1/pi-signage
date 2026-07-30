from django.contrib import admin

from .models import RenderedSlide, Template, TemplateBinding


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "uploaded_at", "updated_at")
    readonly_fields = ("detected_tokens",)


class RenderedSlideInline(admin.TabularInline):
    model = RenderedSlide
    extra = 0
    fields = ("version", "image", "status", "error_message", "rendered_at")
    readonly_fields = ("version", "image", "status", "error_message", "rendered_at")
    can_delete = False
    ordering = ("-version",)


@admin.register(TemplateBinding)
class TemplateBindingAdmin(admin.ModelAdmin):
    list_display = ("name", "template", "data_source", "is_active", "render_interval_minutes")
    list_filter = ("is_active", "template", "data_source")
    inlines = [RenderedSlideInline]
