import logging

try:
    import probatio as vol
except ImportError:
    import voluptuous as vol  # type: ignore[no-redef]
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL, Platform
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
)

from .const import (
    CONF_LIMIT,
    CONF_PASSWORD,
    CONF_PLATFORM,
    CONF_SORT_MODE,
    CONF_USERNAME,
    DEFAULT_LIMIT,
    DEFAULT_PLATFORM,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_SORT_MODE,
    DOMAIN,
)
from .coordinator import PepperDataUpdateCoordinator
from .frontend import async_setup_frontend
from .pepper_api import PepperAPI
from .pii_migration import async_sanitize_entry_and_registry

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.UPDATE]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Pepper from a config entry."""
    await async_sanitize_entry_and_registry(hass, entry, "Pepper")
    platform = entry.data.get(CONF_PLATFORM, DEFAULT_PLATFORM)
    sort_mode = entry.options.get(
        CONF_SORT_MODE, entry.data.get(CONF_SORT_MODE, DEFAULT_SORT_MODE)
    )
    scan_interval = entry.options.get(
        CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    )

    username = entry.data.get(CONF_USERNAME)
    password = entry.data.get(CONF_PASSWORD)

    cookies = entry.data.get("cookies")
    xsrf_token = entry.data.get("xsrf_token")
    headers = entry.data.get("headers")

    _LOGGER.debug(
        "Setting up entry %s. Has Username: %s. Cookies: %s. Has Token: %s. Has Headers: %s",
        entry.entry_id,
        bool(username),
        len(cookies) if cookies else None,
        xsrf_token is not None,
        headers is not None,
    )

    api = PepperAPI(
        platform=platform,
        username=username,
        password=password,
        cookies=cookies,
        xsrf_token=xsrf_token,
        headers=headers,
    )

    limit = entry.options.get(CONF_LIMIT, entry.data.get(CONF_LIMIT, DEFAULT_LIMIT))

    coordinator = PepperDataUpdateCoordinator(
        hass,
        api=api,
        sort_mode=sort_mode,
        update_interval_min=scan_interval,
        limit=limit,
        entry_id=entry.entry_id,
    )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _async_register_services(hass)

    entry.async_create_background_task(
        hass,
        coordinator.async_refresh(),
        f"{DOMAIN}_first_refresh_{entry.entry_id}",
    )

    # Register listener for options updates
    entry.async_on_unload(entry.add_update_listener(async_update_listener))

    show_sidebar = bool(entry.options.get("show_in_sidebar", False))
    entry.async_on_unload(
        await async_setup_frontend(hass, show_in_sidebar=show_sidebar)
    )
    return True


def _async_register_services(hass: HomeAssistant) -> None:
    """Register Pepper services if not already registered."""
    if hass.services.has_service(DOMAIN, "search"):
        return

    # Register the search service/action
    async def async_search_deals_service(call: ServiceCall) -> ServiceResponse:
        """Search deals service."""
        query = call.data["query"]
        coordinators = list(hass.data.get(DOMAIN, {}).values())
        if not coordinators:
            return {"deals": []}
        deals = await hass.async_add_executor_job(
            coordinators[0].api.search_deals, query
        )
        from typing import cast

        return cast(ServiceResponse, {"deals": deals})

    hass.services.async_register(
        DOMAIN,
        "search",
        async_search_deals_service,
        schema=vol.Schema(
            {
                vol.Required("query"): str,
            }
        ),
        supports_response=SupportsResponse.ONLY,
    )

    # Register the refresh service/action
    async def async_refresh_service(call: ServiceCall) -> None:
        """Refresh data coordinator."""
        coordinators = list(hass.data.get(DOMAIN, {}).values())
        for coordinator in coordinators:
            await coordinator.async_request_refresh()

    hass.services.async_register(
        DOMAIN,
        "refresh",
        async_refresh_service,
    )

    # Register the set_search_query service/action
    async def async_set_search_query_service(call: ServiceCall) -> None:
        """Set dynamic search query."""
        query = call.data.get("query")
        coordinators = list(hass.data.get(DOMAIN, {}).values())
        for coordinator in coordinators:
            coordinator.dynamic_search_query = query if query else None
            await coordinator.async_request_refresh()

    hass.services.async_register(
        DOMAIN,
        "set_search_query",
        async_set_search_query_service,
        schema=vol.Schema(
            {
                vol.Optional("query", default=""): str,
            }
        ),
    )


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
        if not hass.data.get(DOMAIN):
            hass.services.async_remove(DOMAIN, "search")
            hass.services.async_remove(DOMAIN, "refresh")
            hass.services.async_remove(DOMAIN, "set_search_query")

    return unload_ok


async def async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options updates."""
    await hass.config_entries.async_reload(entry.entry_id)
