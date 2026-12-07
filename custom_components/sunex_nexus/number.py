"""Number platform for Sunex S14 EVI weather curves and CO max limit."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexNumberDescription(NumberEntityDescription):
    """Describes a writable temperature setpoint register."""

    reg_addr: int
    value_fn: Callable[[dict[str, Any]], float | None]
    scale: float = 10.0


def _curve_point(key: str, idx: int) -> Callable[[dict[str, Any]], float | None]:
    def _get(data: dict[str, Any]) -> float | None:
        arr = data.get("setpoints", {}).get(key)
        if isinstance(arr, list) and len(arr) > idx:
            return arr[idx]
        return None

    return _get


NUMBERS: tuple[SunexNumberDescription, ...] = (
    SunexNumberDescription(
        key="co_curve_m15",
        name="Krzywa CO: -15°C",
        reg_addr=291,
        native_min_value=25.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("co_curve_y_291_292_293_337", 0),
    ),
    SunexNumberDescription(
        key="co_curve_m5",
        name="Krzywa CO: -5°C",
        reg_addr=292,
        native_min_value=25.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("co_curve_y_291_292_293_337", 1),
    ),
    SunexNumberDescription(
        key="co_curve_p7",
        name="Krzywa CO: +7°C",
        reg_addr=293,
        native_min_value=25.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("co_curve_y_291_292_293_337", 2),
    ),
    SunexNumberDescription(
        key="co_curve_p18",
        name="Krzywa CO: +18°C",
        reg_addr=337,
        native_min_value=20.0,
        native_max_value=50.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("co_curve_y_291_292_293_337", 3),
    ),
    SunexNumberDescription(
        key="cwu_curve_0",
        name="Krzywa CWU: 0°C",
        reg_addr=294,
        native_min_value=35.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("cwu_curve_y_294_295_296_338", 0),
    ),
    SunexNumberDescription(
        key="cwu_curve_p10",
        name="Krzywa CWU: +10°C",
        reg_addr=295,
        native_min_value=35.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("cwu_curve_y_294_295_296_338", 1),
    ),
    SunexNumberDescription(
        key="cwu_curve_p20",
        name="Krzywa CWU: +20°C",
        reg_addr=296,
        native_min_value=35.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("cwu_curve_y_294_295_296_338", 2),
    ),
    SunexNumberDescription(
        key="cwu_curve_p30",
        name="Krzywa CWU: +30°C",
        reg_addr=338,
        native_min_value=35.0,
        native_max_value=55.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        value_fn=_curve_point("cwu_curve_y_294_295_296_338", 3),
    ),
    SunexNumberDescription(
        key="heating_max_c_1",
        name="Limit maks. CO",
        reg_addr=1,
        native_min_value=25.0,
        native_max_value=60.0,
        native_step=1.0,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("heating_max_c_1"),
    ),
    SunexNumberDescription(
        key="cooling_c_2",
        name="Nastawa chłodzenia",
        reg_addr=2,
        native_min_value=7.0,
        native_max_value=30.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("cooling_c_2"),
    ),
    SunexNumberDescription(
        key="co_start_diff_c_6",
        name="Histereza start CO",
        reg_addr=6,
        native_min_value=1.0,
        native_max_value=15.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("co_start_diff_c_6"),
    ),
    SunexNumberDescription(
        key="co_stop_diff_c_7",
        name="Histereza stop CO",
        reg_addr=7,
        native_min_value=0.0,
        native_max_value=10.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("co_stop_diff_c_7"),
    ),
    SunexNumberDescription(
        key="dhw_start_diff_c_4",
        name="Histereza start CWU",
        reg_addr=4,
        native_min_value=1.0,
        native_max_value=15.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("dhw_start_diff_c_4"),
    ),
    SunexNumberDescription(
        key="dhw_stop_diff_c_5",
        name="Histereza stop CWU",
        reg_addr=5,
        native_min_value=0.0,
        native_max_value=10.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("dhw_stop_diff_c_5"),
    ),
    SunexNumberDescription(
        key="pump_delta_t_c_15",
        name="Delta temp. pompy obiegowej",
        reg_addr=15,
        native_min_value=2.0,
        native_max_value=15.0,
        native_step=0.5,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("pump_delta_t_c_15"),
    ),
    SunexNumberDescription(
        key="heater_start_temp_c_14",
        name="Temp. załączenia grzałki",
        reg_addr=14,
        native_min_value=-25.0,
        native_max_value=15.0,
        native_step=1.0,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("heater_start_temp_c_14"),
    ),
    SunexNumberDescription(
        key="heater_delay_min_13",
        name="Opóźnienie załączenia grzałki",
        reg_addr=13,
        native_min_value=0,
        native_max_value=120,
        native_step=1,
        scale=1.0,
        device_class=NumberDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("setpoints", {}).get("heater_delay_min_13"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex S14 EVI config number entities."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexNumber(coordinator, desc) for desc in NUMBERS)


class SunexNumber(SunexEntity, NumberEntity):
    """Representation of a writable temperature config register."""

    entity_description: SunexNumberDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexNumberDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        """Return current setpoint in °C."""
        return self.entity_description.value_fn(self.coordinator.data or {})

    async def async_set_native_value(self, value: float) -> None:
        """Write updated scaled setpoint to Carel holding register."""
        await self.coordinator.async_write_holding(
            self.entity_description.reg_addr,
            int(round(value * self.entity_description.scale)),
        )
