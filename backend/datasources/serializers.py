from rest_framework import serializers

from .models import DataSourceConnection


class DataSourceConnectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSourceConnection
        fields = ["id", "name", "provider_key", "config", "is_active", "created_at", "updated_at"]
