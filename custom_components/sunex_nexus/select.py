"""Select platform for Sunex Nexus Split EVI 14 writable enum registers."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .const import (
    AUX_HEAT_MODE_MAP,
    AUX_HEAT_MODE_REVERSE_MAP,
    FAN_MODE_MAP,
    FAN_MODE_REVERSE_MAP,
    MODE_MAP,
    MODE_REVERSE_MAP,
    PUMP_MODE_MAP,
    PUMP_MODE_REVERSE_MAP,
    WEEKDAY_MAP,
    WEEKDAY_REVERSE_MAP,
)
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexSelectDescription(SelectEntityDescription):
    """Describes a writable Carel holding-register enum selector."""

    reg_addr: int
    state_key: str
    value_map: dict[int, str]
    reverse_map: dict[str, int]


SELECTS: tuple[SunexSelectDescription, ...] = (
    SunexSelectDescription(
        key="mode_0",
        name="Tryb pracy",
        icon="mdi:heat-pump-outline",
        reg_addr=0,
        state_key="mode_0",
        options=list(MODE_MAP.values()),
        value_map=MODE_MAP,
        reverse_map=MODE_REVERSE_MAP,
    ),
    SunexSelectDescription(
        key="fan_mode_12",
        name="Tryb wentylatora",
        icon="mdi:fan-auto",
        reg_addr=12,
        state_key="fan_mode_12",
        options=list(FAN_MODE_MAP.values()),
        value_map=FAN_MODE_MAP,
        reverse_map=FAN_MODE_REVERSE_MAP,
        entity_category=EntityCategory.CONFIG,
    ),
    SunexSelectDescription(
        key="pump_mode_11",
        name="Tryb pompy obiegowej",
        icon="mdi:pump",
        reg_addr=11,
        state_key="pump_mode_11",
        options=list(PUMP_MODE_MAP.values()),
        value_map=PUMP_MODE_MAP,
        reverse_map=PUMP_MODE_REVERSE_MAP,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSelectDescription(
        key="aux_heat_mode_323",
        name="Grzałka wspomagająca",
        icon="mdi:heating-coil",
        reg_addr=323,
        state_key="aux_heat_mode_323",
        options=list(AUX_HEAT_MODE_MAP.values()),
        value_map=AUX_HEAT_MODE_MAP,
        reverse_map=AUX_HEAT_MODE_REVERSE_MAP,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSelectDescription(
        key="sterilization_weekday_473",
        name="Sterylizacja: dzień tygodnia",
        icon="mdi:calendar",
        reg_addr=473,
        state_key="sterilization_weekday_473",
        options=list(WEEKDAY_MAP.values()),
        value_map=WEEKDAY_MAP,
        reverse_map=WEEKDAY_REVERSE_MAP,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex Nexus Split EVI 14 select entities."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexSelect(coordinator, desc) for desc in SELECTS)


class SunexSelect(SunexEntity, SelectEntity):
    """Writable Carel holding register enum selector."""

    entity_description: SunexSelectDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexSelectDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def current_option(self) -> str | None:
        """Return currently active option label."""
        raw = (self.coordinator.data or {}).get("setpoints", {}).get(
            self.entity_description.state_key
        )
        return self.entity_description.value_map.get(raw)

    async def async_select_option(self, option: str) -> None:
        """Write selected option code to Carel holding register."""
        code = self.entity_description.reverse_map.get(option)
        if code is not None:
            await self.coordinator.async_write_holding(
                self.entity_description.reg_addr, code
            )
