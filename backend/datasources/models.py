from django.db import models


class DataSourceConnection(models.Model):
    """A configured connection to a menu/recipe data source.

    provider_key selects the implementation from
    datasources.providers.PROVIDER_REGISTRY; config holds whatever that
    provider needs (URL, credentials, field mapping, or pasted JSON for
    manual testing). Adding a new vendor later means adding one provider
    class -- nothing here or downstream (templates, playlists) changes.
    """

    PROVIDER_CHOICES = [
        ("manual_json", "Manual JSON (paste data for testing)"),
        ("generic_rest_json", "Generic REST JSON API"),
    ]

    name = models.CharField(max_length=200)
    provider_key = models.CharField(max_length=50, choices=PROVIDER_CHOICES, default="manual_json")
    # NOTE: plain JSON for Phase 2. Before storing real vendor credentials
    # here, move secrets to an encrypted field / secrets manager (Phase 3).
    config = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def fetch_menu_data(self):
        from .providers import get_provider

        provider = get_provider(self.provider_key)
        return provider.fetch_menu_data(self.config)
