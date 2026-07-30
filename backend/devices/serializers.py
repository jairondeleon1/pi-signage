from rest_framework import serializers

from .models import Device, Location


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "address"]


class DeviceSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source="location.name", read_only=True, default=None)
    playlist_name = serializers.CharField(source="playlist.name", read_only=True, default=None)
    is_online = serializers.BooleanField(read_only=True)

    class Meta:
        model = Device
        fields = [
            "id",
            "name",
            "location",
            "location_name",
            "token",
            "playlist",
            "playlist_name",
            "is_active",
            "last_seen_at",
            "last_synced_manifest_version",
            "app_version",
            "created_at",
            "is_online",
        ]
        read_only_fields = ["token", "last_seen_at", "last_synced_manifest_version", "app_version", "created_at"]
