from django.contrib import admin

from .models import MediaItem, Playlist, PlaylistItem


@admin.register(MediaItem)
class MediaItemAdmin(admin.ModelAdmin):
    list_display = ("name", "image", "uploaded_at")
    search_fields = ("name",)


class PlaylistItemInline(admin.TabularInline):
    model = PlaylistItem
    extra = 1
    fields = ("order", "item_type", "media_item", "template_binding", "duration_seconds")


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ("name", "version", "updated_at")
    readonly_fields = ("version",)
    inlines = [PlaylistItemInline]
