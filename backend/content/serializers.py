from rest_framework import serializers

from .models import MediaItem, Playlist, PlaylistItem


class MediaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaItem
        fields = ["id", "name", "image", "checksum", "uploaded_at"]
        read_only_fields = ["checksum", "uploaded_at"]


class PlaylistItemSerializer(serializers.ModelSerializer):
    media_item_name = serializers.CharField(source="media_item.name", read_only=True, default=None)
    template_binding_name = serializers.CharField(source="template_binding.name", read_only=True, default=None)
    resolved_image_url = serializers.CharField(read_only=True)

    class Meta:
        model = PlaylistItem
        fields = [
            "id",
            "playlist",
            "item_type",
            "media_item",
            "media_item_name",
            "template_binding",
            "template_binding_name",
            "order",
            "duration_seconds",
            "resolved_image_url",
        ]


class PlaylistSerializer(serializers.ModelSerializer):
    items = PlaylistItemSerializer(many=True, read_only=True)

    class Meta:
        model = Playlist
        fields = ["id", "name", "version", "created_at", "updated_at", "items"]
        read_only_fields = ["version", "created_at", "updated_at"]
