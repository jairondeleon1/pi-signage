from django.urls import path

from . import views

urlpatterns = [
    path("manifest/", views.manifest, name="device-manifest"),
    path("heartbeat/", views.heartbeat, name="device-heartbeat"),
]
