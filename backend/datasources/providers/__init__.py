from .base import MenuDataProvider
from .generic_rest import GenericRestJsonProvider
from .manual_json import ManualJsonProvider

PROVIDER_REGISTRY = {
    "manual_json": ManualJsonProvider,
    "generic_rest_json": GenericRestJsonProvider,
}


def get_provider(provider_key: str) -> MenuDataProvider:
    try:
        provider_class = PROVIDER_REGISTRY[provider_key]
    except KeyError as exc:
        raise ValueError(f"Unknown menu data provider: {provider_key}") from exc
    return provider_class()
