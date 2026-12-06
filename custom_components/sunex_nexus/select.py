"""Select platform for Sunex Nexus Split EVI 14 operating mode."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .const import MODE_MAP, MODE_REVERSE_MAP
from .entity import SunexEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex Nexus Split EVI 14 select entities."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities([SunexModeSelect(coordinator)])


class SunexModeSelect(SunexEntity, SelectEntity):
    """Writable operating mode selector (holding register 0)."""

    _attr_name = "Tryb pracy"
    _attr_icon = "mdi:heat-pump-outline"
    _attr_options = list(MODE_MAP.values())

    def __init__(self, coordinator: SunexCoordinator) -> None:
        super().__init__(coordinator, "mode_0")

    @property
    def current_option(self) -> str | None:
        """Return currently active mode label."""
        mode = (self.coordinator.data or {}).get("setpoints", {}).get("mode_0")
        return MODE_MAP.get(mode)

    async def async_select_option(self, option: str) -> None:
        """Write selected operating mode code to holding register 0."""
        code = MODE_REVERSE_MAP.get(option)
        if code is not None:
            await self.coordinator.async_write_holding(0, code)
