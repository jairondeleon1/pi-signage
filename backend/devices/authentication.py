from django.contrib.auth.models import AnonymousUser
from rest_framework import authentication, exceptions

from .models import Device


class DeviceTokenAuthentication(authentication.BaseAuthentication):
    """Authenticates a Pi using its per-device Bearer token.

    A Device isn't a Django User, so this returns (AnonymousUser(), device)
    instead — views read the authenticated device off request.auth.
    """

    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = authentication.get_authorization_header(request).decode("utf-8")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None

        token = parts[1]
        try:
            device = Device.objects.select_related("playlist", "location").get(
                token=token, is_active=True
            )
        except Device.DoesNotExist as exc:
            raise exceptions.AuthenticationFailed("Invalid or inactive device token.") from exc

        return (AnonymousUser(), device)
