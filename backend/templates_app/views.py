from rest_framework import viewsets

from .models import RenderedSlide, Template, TemplateBinding
from .serializers import RenderedSlideSerializer, TemplateBindingSerializer, TemplateSerializer


class TemplateViewSet(viewsets.ModelViewSet):
    queryset = Template.objects.all()
    serializer_class = TemplateSerializer


class TemplateBindingViewSet(viewsets.ModelViewSet):
    queryset = TemplateBinding.objects.select_related("template", "data_source")
    serializer_class = TemplateBindingSerializer


class RenderedSlideViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RenderedSlide.objects.select_related("binding")
    serializer_class = RenderedSlideSerializer
