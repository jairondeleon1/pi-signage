from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .authentication import DeviceTokenAuthentication
from .models import Device, Location
from .serializers import DeviceSerializer, LocationSerializer

# Devices are expected to poll roughly this often. Kept here (not hardcoded
# on the Pi) so we can retune it from the backend without a device update.
POLL_INTERVAL_SECONDS = 90


@api_view(["GET"])
@authentication_classes([DeviceTokenAuthentication])
@permission_classes([AllowAny])
def manifest(request):
    device = request.auth
    if device is None:
        return Response({"detail": "Authentication required."}, status=401)

    playlist = device.playlist
    items_payload = []
    playlist_version = None

    if playlist is not None:
        playlist_version = playlist.version
        for item in playlist.items.select_related("media_item").order_by("order"):
            url = item.resolved_image_url
            if url is None:
                # e.g. a templated_slide with no successful render yet.
                continue
            items_payload.append(
                {
                    "id": item.id,
                    "order": item.order,
                    "type": item.item_type,
                    "url": request.build_absolute_uri(url),
                    "checksum": item.resolved_checksum,
                    "duration_seconds": item.duration_seconds,
                }
            )

    return Response(
        {
            "device_name": device.name,
            "playlist_version": playlist_version,
            "poll_interval_seconds": POLL_INTERVAL_SECONDS,
            "items": items_payload,
        }
    )


@api_view(["POST"])
@authentication_classes([DeviceTokenAuthentication])
@permission_classes([AllowAny])
def heartbeat(request):
    device = request.auth
    if device is None:
        return Response({"detail": "Authentication required."}, status=401)

    device.last_seen_at = timezone.now()

    app_version = request.data.get("app_version")
    if app_version:
        device.app_version = app_version

    playlist_version_applied = request.data.get("playlist_version_applied")
    if playlist_version_applied is not None:
        device.last_synced_manifest_version = playlist_version_applied

    device.save(update_fields=["last_seen_at", "app_version", "last_synced_manifest_version"])

    return Response({"ok": True})


# --- Portal-facing management API (auth required -- see settings.REST_FRAMEWORK
# for the default TokenAuthentication + IsAuthenticated policy these inherit) ---


class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.select_related("location", "playlist").all()
    serializer_class = DeviceSerializer
