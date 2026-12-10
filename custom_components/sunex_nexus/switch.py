"""Switch platform for Sunex S14 EVI integration."""

from __future__ import annotations

from collections.abc import Callable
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
    device_role: str = "main"
    value_fn: Callable[[dict[str, Any]], bool | None] | None = None


_BASE_SWITCHES: tuple[SunexSwitchDescription, ...] = (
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
        device_role="schedule",
    ),
    SunexSwitchDescription(
        key="schedule_setpoint_39",
        name="Plan godz.-temp.",
        icon="mdi:calendar-edit",
        coil_addr=39,
        state_key="schedule_setpoint_39",
        entity_category=EntityCategory.CONFIG,
        device_role="schedule",
    ),
    SunexSwitchDescription(
        key="pump_auto_47",
        name="Pompa obiegowa: automatyczna",
        icon="mdi:pump",
        coil_addr=47,
        state_key="pump_auto_47",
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
    SunexSwitchDescription(
        key="crank_chassis_heater_en_1",
        name="Zezwolenie: grzałka karteru/obudowy",
        icon="mdi:radiator",
        coil_addr=1,
        state_key="crank_chassis_heater_en_1",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSwitchDescription(
        key="auto_start_2",
        name="Auto Start po zaniku zasilania",
        icon="mdi:restart",
        coil_addr=2,
        state_key="auto_start_2",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
    ),
    SunexSwitchDescription(
        key="antifreeze_1_53",
        name="Ochrona przed zamarzaniem: 1. stopień",
        icon="mdi:snowflake-alert",
        coil_addr=53,
        state_key="antifreeze_1_53",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        device_role="service",
    ),
    SunexSwitchDescription(
        key="antifreeze_2_54",
        name="Ochrona przed zamarzaniem: 2. stopień",
        icon="mdi:snowflake-alert",
        coil_addr=54,
        state_key="antifreeze_2_54",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        device_role="service",
    ),
)

_ZONE_DAYS: tuple[tuple[str, str, int], ...] = (
    ("mon", "Poniedziałek", 78),
    ("tue", "Wtorek", 79),
    ("wed", "Środa", 80),
    ("thu", "Czwartek", 81),
    ("fri", "Piątek", 82),
    ("sat", "Sobota", 83),
    ("sun", "Niedziela", 84),
)


def _zone_day_value(day_key: str) -> Callable[[dict[str, Any]], bool | None]:
    def _get(data: dict[str, Any]) -> bool | None:
        return data.get("schedules", {}).get("zone_days_78_84", {}).get(day_key)

    return _get


SWITCHES: tuple[SunexSwitchDescription, ...] = _BASE_SWITCHES + tuple(
    SunexSwitchDescription(
        key=f"zone_day_{day_key}_{coil}",
        name=f"Plan godz.-temp.: {day_pl}",
        icon="mdi:calendar-check-outline",
        coil_addr=coil,
        state_key=f"zone_day_{day_key}_{coil}",
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        device_role="schedule",
        value_fn=_zone_day_value(day_key),
    )
    for day_key, day_pl, coil in _ZONE_DAYS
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
        super().__init__(
            coordinator, description.key, device_role=description.device_role
        )
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return true if coil is ON."""
        data = self.coordinator.data or {}
        if self.entity_description.value_fn is not None:
            return self.entity_description.value_fn(data)
        return data.get("coils_key", {}).get(self.entity_description.state_key)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self.coordinator.async_write_coil(self.entity_description.coil_addr, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self.coordinator.async_write_coil(self.entity_description.coil_addr, False)
