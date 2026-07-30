from rest_framework import viewsets

from .models import DataSourceConnection
from .serializers import DataSourceConnectionSerializer


class DataSourceConnectionViewSet(viewsets.ModelViewSet):
    queryset = DataSourceConnection.objects.all()
    serializer_class = DataSourceConnectionSerializer
