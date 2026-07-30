import hashlib

from django.db import models

from .services.scan_placeholders import scan_placeholders


class Template(models.Model):
    """An uploaded .pptx with [[TOKEN]] placeholders typed directly into
    the slides. detected_tokens is (re)computed on every save so the
    portal's field-mapping UI always reflects what's actually in the file.
    """

    name = models.CharField(max_length=200)
    pptx_file = models.FileField(upload_to="templates/")
    detected_tokens = models.JSONField(default=list, blank=True, editable=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.pptx_file:
            return
        self.pptx_file.open("rb")
        tokens = scan_placeholders(self.pptx_file)
        self.pptx_file.close()
        if tokens != self.detected_tokens:
            Template.objects.filter(pk=self.pk).update(detected_tokens=tokens)
            self.detected_tokens = tokens


class TemplateBinding(models.Model):
    """Connects a Template to a DataSourceConnection and maps each
    placeholder token to a field in the normalized menu data, e.g.
    {"[[ITEM_1_NAME]]": "items.0.name"}. One binding is the unit that gets
    rendered on a schedule and produces RenderedSlides.
    """

    name = models.CharField(max_length=200)
    template = models.ForeignKey(Template, on_delete=models.CASCADE, related_name="bindings")
    data_source = models.ForeignKey(
        "datasources.DataSourceConnection", on_delete=models.PROTECT, related_name="bindings"
    )
    field_mapping = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    render_interval_minutes = models.PositiveIntegerField(default=15)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def latest_successful_render(self):
        return self.rendered_slides.filter(status="success").order_by("-version").first()

    @property
    def next_version(self):
        latest = self.rendered_slides.order_by("-version").first()
        return (latest.version if latest else 0) + 1


class RenderedSlide(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
    ]

    binding = models.ForeignKey(TemplateBinding, on_delete=models.CASCADE, related_name="rendered_slides")
    version = models.PositiveIntegerField()
    image = models.ImageField(upload_to="rendered_slides/", null=True, blank=True)
    checksum = models.CharField(max_length=64, blank=True, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    error_message = models.TextField(blank=True)
    rendered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(fields=["binding", "version"], name="unique_binding_version"),
        ]

    def __str__(self):
        return f"{self.binding.name} v{self.version} ({self.status})"

    def save(self, *args, **kwargs):
        if self.image and hasattr(self.image, "file"):
            self.image.seek(0)
            self.checksum = hashlib.sha256(self.image.read()).hexdigest()
            self.image.seek(0)
        super().save(*args, **kwargs)
