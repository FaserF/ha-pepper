"""Group, smart-filter, and dynamic search deal sensors for Pepper."""

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry

from ..const import (
    CONF_FILTER_KEYWORDS,
    CONF_FILTER_MAX_PRICE,
    CONF_FILTER_MERCHANTS,
    CONF_FILTER_MIN_TEMP,
    DEFAULT_FILTER_MIN_TEMP,
)
from ..coordinator import PepperDataUpdateCoordinator
from ..entity import PepperEntity
from .deals import MAX_DEALS_IN_ATTRS, _slim_deals


class PepperGroupTopDealsSensor(PepperEntity, SensorEntity):
    """Sensor showing the top deal for a specific category/group."""

    _attr_icon = "mdi:tag-outline"
    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: PepperDataUpdateCoordinator,
        entry: ConfigEntry,
        group: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry.entry_id, coordinator.api.platform)
        self._group = group
        self._attr_unique_id = (
            f"{entry.entry_id}_group_{group.lower().replace(' ', '_')}_top_deal"
        )
        self._attr_name = f"Top Deal - {group}"

    def _get_group_deals(self) -> list[dict[str, Any]]:
        deals = self.coordinator.data.get("deals", []) if self.coordinator.data else []
        group_lower = self._group.lower()
        return [
            d
            for d in deals
            if any(g.lower() == group_lower for g in d.get("groups", []))
        ]

    @property
    def native_value(self) -> str | None:
        """Return the title of the top deal in this group."""
        deals = self._get_group_deals()
        if deals:
            return deals[0].get("title")
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return dynamic group deal attributes."""
        deals = self._get_group_deals()
        return {
            "group": self._group,
            "deals_count": len(deals),
            "deals": _slim_deals(deals),
        }


class PepperGroupDealCountSensor(PepperEntity, SensorEntity):
    """Sensor showing the count of deals in a specific category/group."""

    _attr_icon = "mdi:numeric"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: PepperDataUpdateCoordinator,
        entry: ConfigEntry,
        group: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry.entry_id, coordinator.api.platform)
        self._group = group
        self._attr_unique_id = (
            f"{entry.entry_id}_group_{group.lower().replace(' ', '_')}_deal_count"
        )
        self._attr_name = f"Deal Count - {group}"

    def _get_group_deals(self) -> list[dict[str, Any]]:
        deals = self.coordinator.data.get("deals", []) if self.coordinator.data else []
        group_lower = self._group.lower()
        return [
            d
            for d in deals
            if any(g.lower() == group_lower for g in d.get("groups", []))
        ]

    @property
    def native_value(self) -> int:
        """Return the count of deals in this group."""
        return len(self._get_group_deals())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return dynamic group deal attributes."""
        return {
            "group": self._group,
        }


class PepperSmartFilterDealsSensor(PepperEntity, SensorEntity):
    """Sensor showing count of deals matching the custom smart filter rules."""

    _attr_icon = "mdi:filter-check"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: PepperDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry.entry_id, coordinator.api.platform)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_smart_filter_deals"
        self._attr_name = "Smart Filter Deals"

    def _get_matching_deals(self) -> list[dict[str, Any]]:
        if not self.coordinator.data:
            return []
        deals = self.coordinator.data.get("deals", [])

        min_temp = self._entry.options.get(
            CONF_FILTER_MIN_TEMP,
            self._entry.data.get(CONF_FILTER_MIN_TEMP, DEFAULT_FILTER_MIN_TEMP),
        )
        max_price = self._entry.options.get(
            CONF_FILTER_MAX_PRICE,
            self._entry.data.get(CONF_FILTER_MAX_PRICE, 0.0),
        )
        raw_merchants = self._entry.options.get(
            CONF_FILTER_MERCHANTS,
            self._entry.data.get(CONF_FILTER_MERCHANTS, ""),
        )
        raw_keywords = self._entry.options.get(
            CONF_FILTER_KEYWORDS,
            self._entry.data.get(CONF_FILTER_KEYWORDS, ""),
        )

        merchants = [m.strip().lower() for m in raw_merchants.split(",") if m.strip()]
        keywords = [k.strip().lower() for k in raw_keywords.split(",") if k.strip()]

        matching = []
        for d in deals:
            temp = d.get("temperature")
            if temp is None or not isinstance(temp, (int, float)) or temp < min_temp:
                continue

            price = d.get("price")
            if max_price > 0.0:
                if (
                    price is None
                    or not isinstance(price, (int, float))
                    or price > max_price
                ):
                    continue

            if merchants:
                merchant = d.get("merchant")
                if not merchant or merchant.lower() not in merchants:
                    continue

            if keywords:
                title = (d.get("title") or "").lower()
                description = (d.get("description") or "").lower()
                if not any(k in title or k in description for k in keywords):
                    continue

            matching.append(d)
        return matching

    @property
    def native_value(self) -> int:
        """Return the count of matching deals."""
        return len(self._get_matching_deals())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return matching deals."""
        matching = self._get_matching_deals()
        return {
            "matches_count": len(matching),
            "deals": _slim_deals(matching),
        }


class PepperDynamicSearchSensor(PepperEntity, SensorEntity):
    """Sensor showing the current dynamic search query."""

    _attr_icon = "mdi:magnify"
    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: PepperDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry.entry_id, coordinator.api.platform)
        self._attr_unique_id = f"{entry.entry_id}_dynamic_search"
        self._attr_name = "Dynamic Search"

    @property
    def native_value(self) -> str | None:
        """Return the active query string."""
        return self.coordinator.dynamic_search_query

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return search results."""
        return {
            "query": self.coordinator.dynamic_search_query,
            "results_count": len(self.coordinator.dynamic_search_results),
            "deals": self.coordinator.dynamic_search_results[:MAX_DEALS_IN_ATTRS],
        }
