from datetime import datetime, timezone

import requests

from .base import MenuDataProvider

DEFAULT_FIELD_MAP = {"name": "name", "price": "price", "description": "description", "category": "category"}


class GenericRestJsonProvider(MenuDataProvider):
    """A configurable REST endpoint returning JSON, with a field-name
    mapping so simple vendor APIs can be onboarded through config alone,
    without writing a new provider class.

    config:
        url: the endpoint to GET
        api_key / api_key_header: optional auth header
        items_path: dotted path to the list of items in the response,
            e.g. "data.items" (omit if the response IS the list)
        field_map: normalized_field -> source_field, e.g. {"name": "item_name"}
    """

    def fetch_menu_data(self, config: dict) -> dict:
        headers = {}
        api_key = config.get("api_key")
        if api_key:
            headers[config.get("api_key_header", "Authorization")] = api_key

        resp = requests.get(config["url"], headers=headers, timeout=config.get("timeout_seconds", 15))
        resp.raise_for_status()
        payload = resp.json()

        items_path = config.get("items_path")
        raw_items = _dig(payload, items_path) if items_path else payload
        field_map = config.get("field_map", DEFAULT_FIELD_MAP)

        items = [
            {normalized_field: raw_item.get(source_field) for normalized_field, source_field in field_map.items()}
            for raw_item in raw_items
        ]

        return {"items": items, "fetched_at": datetime.now(timezone.utc).isoformat()}


def _dig(payload, dotted_path):
    value = payload
    for part in dotted_path.split("."):
        value = value[part]
    return value
