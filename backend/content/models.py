import hashlib

from django.db import models


class MediaItem(models.Model):
    """A single uploaded static image."""

    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to="media_items/")
    # sha256 of the file contents, so a Pi can tell whether an asset it
    # already has cached on disk still matches what the backend has.
    checksum = models.CharField(max_length=64, blank=True, editable=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.image and hasattr(self.image, "file"):
            self.image.seek(0)
            self.checksum = hashlib.sha256(self.image.read()).hexdigest()
            self.image.seek(0)
        super().save(*args, **kwargs)


class Playlist(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Bumped whenever the playlist or its items change, so a Pi can tell from
    # one integer whether it needs to re-fetch the manifest at all.
    version = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def bump_version(self):
        Playlist.objects.filter(pk=self.pk).update(version=models.F("version") + 1)
        self.refresh_from_db(fields=["version"])


class PlaylistItem(models.Model):
    ITEM_TYPE_CHOICES = [
        ("static_image", "Static image"),
        ("templated_slide", "Templated slide"),
    ]

    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE, related_name="items")
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES, default="static_image")
    media_item = models.ForeignKey(
        MediaItem, on_delete=models.CASCADE, null=True, blank=True, related_name="playlist_items"
    )
    # Only set when item_type == "templated_slide". resolved_image_url below
    # is the seam both types resolve through, so the Pi player never needs
    # to know which one it is -- it just gets a plain image URL either way.
    template_binding = models.ForeignKey(
        "templates_app.TemplateBinding",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="playlist_items",
    )
    order = models.PositiveIntegerField(default=0)
    duration_seconds = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["playlist", "order"]

    def __str__(self):
        return f"{self.playlist.name} #{self.order} ({self.item_type})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.playlist.bump_version()

    def delete(self, *args, **kwargs):
        playlist = self.playlist
        super().delete(*args, **kwargs)
        playlist.bump_version()

    @property
    def resolved_image_url(self):
        if self.item_type == "static_image" and self.media_item:
            return self.media_item.image.url
        if self.item_type == "templated_slide" and self.template_binding:
            latest = self.template_binding.latest_successful_render
            if latest and latest.image:
                return latest.image.url
        return None

    @property
    def resolved_checksum(self):
        if self.item_type == "static_image" and self.media_item:
            return self.media_item.checksum
        if self.item_type == "templated_slide" and self.template_binding:
            latest = self.template_binding.latest_successful_render
            if latest:
                return latest.checksum
        return None
