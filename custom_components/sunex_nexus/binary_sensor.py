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
from .alarms import extract_active_alarms
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexBinaryDescription(BinarySensorEntityDescription):
    """Describes a Sunex S14 EVI binary sensor."""

    value_fn: Callable[[dict[str, Any]], bool | None]
    extra_state_attributes_fn: Callable[[dict[str, Any]], dict[str, Any] | None] | None = None


def _get_compressor_state(data: dict[str, Any]) -> bool | None:
    bs = data.get("binary_states", {})
    if "compressor_179" in bs:
        return bs.get("compressor_179")
    if data.get("snapshots", 0) > 0 and isinstance(data.get("inputs_active"), list):
        return 179 in data["inputs_active"]
    return None


def _get_flow_state(data: dict[str, Any]) -> bool | None:
    bs = data.get("binary_states", {})
    if "flow_1" in bs:
        return bs.get("flow_1")
    if data.get("snapshots", 0) > 0 and isinstance(data.get("inputs_active"), list):
        return 1 not in data["inputs_active"]
    return None


def _get_alarm_state(data: dict[str, Any]) -> bool | None:
    if not data:
        return None
    addrs, _ = extract_active_alarms(data)
    return bool(addrs)


def _get_alarm_attrs(data: dict[str, Any]) -> dict[str, Any]:
    addrs, labels = extract_active_alarms(data)
    return {"count": len(addrs), "di_addrs": addrs, "alarms": labels}


BINARY_SENSORS: tuple[SunexBinaryDescription, ...] = (
    SunexBinaryDescription(
        key="compressor_6",
        name="Praca sprężarki",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=_get_compressor_state,
    ),
    SunexBinaryDescription(
        key="pump_178",
        name="Pompa obiegowa",
        device_class=BinarySensorDeviceClass.RUNNING,
        icon="mdi:pump",
        value_fn=lambda d: d.get("binary_states", {}).get("pump_178"),
    ),
    SunexBinaryDescription(
        key="fan_180",
        name="Wentylator",
        device_class=BinarySensorDeviceClass.RUNNING,
        icon="mdi:fan",
        value_fn=lambda d: d.get("binary_states", {}).get("fan_180"),
    ),
    SunexBinaryDescription(
        key="defrost_237",
        name="Odszranianie",
        icon="mdi:snowflake-melt",
        value_fn=lambda d: d.get("binary_states", {}).get("defrost_237"),
    ),
    SunexBinaryDescription(
        key="valve_3way_co_11",
        name="Zawór 3D: CO",
        icon="mdi:valve",
        value_fn=lambda d: d.get("binary_states", {}).get("valve_3way_co_11"),
    ),
    SunexBinaryDescription(
        key="electric_heater_12",
        name="Grzałka elektryczna",
        device_class=BinarySensorDeviceClass.HEAT,
        value_fn=lambda d: d.get("binary_states", {}).get("electric_heater_12"),
    ),
    SunexBinaryDescription(
        key="chassis_heater_9",
        name="Grzałka obudowy",
        device_class=BinarySensorDeviceClass.HEAT,
        value_fn=lambda d: d.get("binary_states", {}).get("chassis_heater_9"),
    ),
    SunexBinaryDescription(
        key="alarm_active",
        name="Alarm",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=_get_alarm_state,
        extra_state_attributes_fn=_get_alarm_attrs,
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
        value_fn=_get_flow_state,
    ),
    SunexBinaryDescription(
        key="unit_on_0",
        name="Jednostka WŁ/WYŁ",
        device_class=BinarySensorDeviceClass.RUNNING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("unit_on_0"),
    ),
    SunexBinaryDescription(
        key="valve_4way_7",
        name="Zawór 4D",
        icon="mdi:valve",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("valve_4way_7"),
    ),
    SunexBinaryDescription(
        key="sg_signal_4",
        name="Wejście SG-Ready",
        icon="mdi:transmission-tower",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("sg_signal_4"),
    ),
    SunexBinaryDescription(
        key="evu_signal_187",
        name="Wejście EVU",
        icon="mdi:transmission-tower-off",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("evu_signal_187"),
    ),
    SunexBinaryDescription(
        key="terminal_pump_183",
        name="Terminal pompy (DO8)",
        device_class=BinarySensorDeviceClass.RUNNING,
        icon="mdi:pump",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("terminal_pump_183"),
    ),
    SunexBinaryDescription(
        key="limit_delta_t_184",
        name="Ograniczenie: ΔT",
        icon="mdi:speedometer-slow",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("limit_delta_t_184"),
    ),
    SunexBinaryDescription(
        key="limit_low_outlet_185",
        name="Ograniczenie: niska temp. zasilania",
        icon="mdi:thermometer-chevron-down",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("limit_low_outlet_185"),
    ),
    SunexBinaryDescription(
        key="limit_high_outlet_186",
        name="Ograniczenie: wysoka temp. zasilania",
        icon="mdi:thermometer-chevron-up",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("binary_states", {}).get("limit_high_outlet_186"),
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

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional extra state attributes from coordinator data."""
        if self.entity_description.extra_state_attributes_fn is None:
            return None
        return self.entity_description.extra_state_attributes_fn(self.coordinator.data or {})
