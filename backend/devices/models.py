import datetime

from django.db import models
from django.utils import timezone
from django.utils.crypto import get_random_string


class Location(models.Model):
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


def generate_device_token():
    return get_random_string(48)


class Device(models.Model):
    """A single Raspberry Pi / screen."""

    name = models.CharField(max_length=200)
    location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, null=True, blank=True, related_name="devices"
    )
    # Unique, individually-revocable credential the Pi sends as a Bearer token.
    token = models.CharField(max_length=64, unique=True, default=generate_device_token, editable=False)
    playlist = models.ForeignKey(
        "content.Playlist", on_delete=models.SET_NULL, null=True, blank=True, related_name="devices"
    )
    is_active = models.BooleanField(default=True)
    last_seen_at = models.DateTimeField(null=True, blank=True)
    last_synced_manifest_version = models.PositiveIntegerField(null=True, blank=True)
    app_version = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def is_online(self):
        if not self.last_seen_at:
            return False
        return timezone.now() - self.last_seen_at < datetime.timedelta(minutes=5)
