"""Switch platform for Sunex S14 EVI integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexSwitchDescription(SwitchEntityDescription):
    """Describes a writable coil switch on Sunex S14 EVI."""

    coil_addr: int
    state_key: str


SWITCHES: tuple[SunexSwitchDescription, ...] = (
    SunexSwitchDescription(
        key="power_40",
        name="Pompa ciepła",
        icon="mdi:heat-pump",
        coil_addr=40,
        state_key="power_40",
    ),
    SunexSwitchDescription(
        key="sterilization_109",
        name="Sterylizacja CWU",
        icon="mdi:water-boiler-auto",
        coil_addr=109,
        state_key="sterilization_109",
    ),
    SunexSwitchDescription(
        key="schedule_onoff_38",
        name="Plan tygodniowy",
        icon="mdi:calendar-clock",
        coil_addr=38,
        state_key="schedule_onoff_38",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSwitchDescription(
        key="schedule_setpoint_39",
        name="Plan godz.-temp.",
        icon="mdi:calendar-edit",
        coil_addr=39,
        state_key="schedule_setpoint_39",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSwitchDescription(
        key="auto_switch_52",
        name="Auto przełączanie grzanie/chłodz.",
        icon="mdi:sun-snowflake-variant",
        coil_addr=52,
        state_key="auto_switch_52",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex S14 EVI switches."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexSwitch(coordinator, desc) for desc in SWITCHES)


class SunexSwitch(SunexEntity, SwitchEntity):
    """Representation of a Sunex S14 EVI coil switch."""

    entity_description: SunexSwitchDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexSwitchDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return true if coil is ON."""
        return (self.coordinator.data or {}).get("coils_key", {}).get(
            self.entity_description.state_key
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self.coordinator.async_write_coil(self.entity_description.coil_addr, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self.coordinator.async_write_coil(self.entity_description.coil_addr, False)
