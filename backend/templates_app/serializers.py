from rest_framework import serializers

from .models import RenderedSlide, Template, TemplateBinding


class TemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Template
        fields = ["id", "name", "pptx_file", "detected_tokens", "uploaded_at", "updated_at"]
        read_only_fields = ["detected_tokens", "uploaded_at", "updated_at"]


class RenderedSlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = RenderedSlide
        fields = ["id", "binding", "version", "image", "checksum", "status", "error_message", "rendered_at"]
        read_only_fields = fields


class TemplateBindingSerializer(serializers.ModelSerializer):
    template_name = serializers.CharField(source="template.name", read_only=True)
    data_source_name = serializers.CharField(source="data_source.name", read_only=True)
    latest_render = RenderedSlideSerializer(source="latest_successful_render", read_only=True)

    class Meta:
        model = TemplateBinding
        fields = [
            "id",
            "name",
            "template",
            "template_name",
            "data_source",
            "data_source_name",
            "field_mapping",
            "is_active",
            "render_interval_minutes",
            "created_at",
            "updated_at",
            "latest_render",
        ]
