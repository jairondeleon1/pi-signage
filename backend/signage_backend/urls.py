from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from content.views import MediaItemViewSet, PlaylistItemViewSet, PlaylistViewSet
from datasources.views import DataSourceConnectionViewSet
from devices.views import DeviceViewSet, LocationViewSet
from templates_app.views import RenderedSlideViewSet, TemplateBindingViewSet, TemplateViewSet

portal_router = DefaultRouter()
portal_router.register("locations", LocationViewSet)
portal_router.register("devices", DeviceViewSet)
portal_router.register("media-items", MediaItemViewSet)
portal_router.register("playlists", PlaylistViewSet)
portal_router.register("playlist-items", PlaylistItemViewSet)
portal_router.register("data-sources", DataSourceConnectionViewSet)
portal_router.register("templates", TemplateViewSet)
portal_router.register("template-bindings", TemplateBindingViewSet)
portal_router.register("rendered-slides", RenderedSlideViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/devices/', include('devices.urls')),
    path('api/portal/auth/login/', obtain_auth_token, name='portal-login'),
    path('api/portal/', include(portal_router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
