from abc import ABC, abstractmethod


class MenuDataProvider(ABC):
    """Interface every menu/recipe data source implements.

    A vendor integration (CBORD, ChefTec, MarketMan, ...) only needs to
    implement fetch_menu_data() -- the merge pipeline, portal, and playlist
    model all work off the normalized shape this returns, regardless of
    which vendor produced it.
    """

    @abstractmethod
    def fetch_menu_data(self, config: dict) -> dict:
        """Return normalized menu data:

        {
            "items": [
                {"name": str, "price": str, "description": str, "category": str},
                ...
            ],
            "fetched_at": "<ISO 8601 timestamp>",
        }
        """
        raise NotImplementedError
