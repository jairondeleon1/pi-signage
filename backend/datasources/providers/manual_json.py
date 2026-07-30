import json
from datetime import datetime, timezone

from .base import MenuDataProvider


class ManualJsonProvider(MenuDataProvider):
    """Reads menu items pasted directly into the DataSourceConnection's
    config (config["json_data"]). Lets template binding and rendering be
    built and tested before a real vendor API is available.
    """

    def fetch_menu_data(self, config: dict) -> dict:
        raw = config.get("json_data", "[]")
        items = json.loads(raw) if isinstance(raw, str) else raw
        return {
            "items": items,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
