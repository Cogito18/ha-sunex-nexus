"""Climate platform for Sunex S14 EVI DHW control."""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex S14 EVI climate entity."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities([SunexDhwClimate(coordinator)])


class SunexDhwClimate(SunexEntity, ClimateEntity):
    """DHW (CWU) target temperature thermostat for Sunex S14 EVI."""

    _attr_name = "CWU"
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.HEAT]
    _attr_hvac_mode = HVACMode.HEAT
    _attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE
    _enable_turn_on_off_backwards_compatibility = False
    _attr_min_temp = 35.0
    _attr_max_temp = 55.0
    _attr_target_temperature_step = 1.0

    def __init__(self, coordinator: SunexCoordinator) -> None:
        super().__init__(coordinator, "climate_dhw")

    @property
    def current_temperature(self) -> float | None:
        """Return measured DHW tank temperature (H[195])."""
        return (self.coordinator.data or {}).get("temps_c", {}).get("dhw_195")

    @property
    def target_temperature(self) -> float | None:
        """Return DHW target temperature setpoint (H[3])."""
        return (self.coordinator.data or {}).get("setpoints", {}).get("dhw_c_3")

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Write new DHW setpoint (scaled x10) to holding register 3."""
        temp = kwargs.get(ATTR_TEMPERATURE)
        if temp is None:
            return
        await self.coordinator.async_write_holding(3, int(round(float(temp) * 10)))

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """No-op: DHW climate remains in HEAT mode."""
        return
