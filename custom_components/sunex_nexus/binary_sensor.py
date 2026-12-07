"""Binary sensor platform for Sunex S14 EVI integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexBinaryDescription(BinarySensorEntityDescription):
    """Describes a Sunex S14 EVI binary sensor."""

    value_fn: Callable[[dict[str, Any]], bool | None]


BINARY_SENSORS: tuple[SunexBinaryDescription, ...] = (
    SunexBinaryDescription(
        key="compressor_6",
        name="Praca sprężarki",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda d: d.get("binary_states", {}).get("compressor_6"),
    ),
    SunexBinaryDescription(
        key="valve_3way_co_11",
        name="Zawór 3D: CO",
        icon="mdi:valve",
        value_fn=lambda d: d.get("binary_states", {}).get("valve_3way_co_11"),
    ),
    SunexBinaryDescription(
        key="crankcase_heater_10",
        name="Grzałka karteru",
        device_class=BinarySensorDeviceClass.HEAT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("crankcase_heater_10"),
    ),
    SunexBinaryDescription(
        key="flow_0",
        name="Przepływ wody",
        device_class=BinarySensorDeviceClass.MOVING,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("flow_0"),
    ),
    SunexBinaryDescription(
        key="ew11_connected",
        name="Połączenie EW11",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("ew11_connected"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex S14 EVI binary sensors."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexBinarySensor(coordinator, desc) for desc in BINARY_SENSORS)


class SunexBinarySensor(SunexEntity, BinarySensorEntity):
    """Representation of a Sunex S14 EVI binary sensor."""

    entity_description: SunexBinaryDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexBinaryDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is active."""
        return self.entity_description.value_fn(self.coordinator.data or {})
