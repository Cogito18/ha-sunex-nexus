"""Sensor platform for Sunex S14 EVI integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .alarms import extract_active_alarms
from .const import (
    ACTIVE_MODE_MAP,
    EEV_PROTECTION_MAP,
    EEV_STATUS_MAP,
    SG_MODE_MAP,
    UNIT_STATUS_MAP,
    WEEKDAY_MAP,
)
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexSensorDescription(SensorEntityDescription):
    """Describes a Sunex S14 EVI sensor."""

    value_fn: Callable[[dict[str, Any]], Any]
    extra_state_attributes_fn: Callable[[dict[str, Any]], dict[str, Any] | None] | None = None
    device_role: str = "main"


def _active_alarms_state(data: dict[str, Any]) -> str | None:
    if not data:
        return None
    _, labels = extract_active_alarms(data)
    if not labels:
        return "Brak"
    joined = ", ".join(labels)
    return joined if len(joined) <= 255 else f"{joined[:252]}..."


def _active_alarms_attrs(data: dict[str, Any]) -> dict[str, Any]:
    addrs, labels = extract_active_alarms(data)
    return {"count": len(addrs), "di_addrs": addrs, "alarms": labels}


def _clock_state(data: dict[str, Any]) -> str | None:
    c = data.get("schedules", {}).get("clock_182_187")
    if not isinstance(c, dict):
        return None
    year, month, day = c.get("year"), c.get("month"), c.get("day")
    hour, minute = c.get("hour"), c.get("minute")
    if (
        isinstance(year, int)
        and isinstance(month, int)
        and isinstance(day, int)
        and isinstance(hour, int)
        and isinstance(minute, int)
        and 1 <= month <= 12
        and 1 <= day <= 31
        and 0 <= hour <= 23
        and 0 <= minute <= 59
    ):
        return f"20{year:02d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}"
    return None


def _clock_attrs(data: dict[str, Any]) -> dict[str, Any] | None:
    c = data.get("schedules", {}).get("clock_182_187")
    if not isinstance(c, dict):
        return None
    weekday = c.get("weekday")
    return {
        "weekday": WEEKDAY_MAP.get(weekday),
        "raw_weekday": weekday,
    }


SENSORS: tuple[SunexSensorDescription, ...] = (
    SunexSensorDescription(
        key="unit_status_217",
        name="Status jednostki",
        device_class=SensorDeviceClass.ENUM,
        options=list(UNIT_STATUS_MAP.values()),
        icon="mdi:state-machine",
        value_fn=lambda d: UNIT_STATUS_MAP.get(d.get("status", {}).get("unit_status_217")),
    ),
    SunexSensorDescription(
        key="active_mode_215",
        name="Aktualny tryb",
        device_class=SensorDeviceClass.ENUM,
        options=list(ACTIVE_MODE_MAP.values()),
        icon="mdi:heat-pump",
        value_fn=lambda d: ACTIVE_MODE_MAP.get(d.get("status", {}).get("active_mode_215")),
    ),
    SunexSensorDescription(
        key="active_alarms",
        name="Aktywne alarmy",
        icon="mdi:alert-circle-outline",
        value_fn=_active_alarms_state,
        extra_state_attributes_fn=_active_alarms_attrs,
    ),
    SunexSensorDescription(
        key="return_188",
        name="Powrót CO",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("return_188"),
    ),
    SunexSensorDescription(
        key="supply_189",
        name="Zasilanie CO",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("supply_189"),
    ),
    SunexSensorDescription(
        key="delta_t_co",
        name="ΔT CO",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("delta_t_co"),
    ),
    SunexSensorDescription(
        key="outdoor_190",
        name="Temperatura zewnętrzna",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("outdoor_190"),
    ),
    SunexSensorDescription(
        key="dhw_195",
        name="CWU",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("dhw_195"),
    ),
    SunexSensorDescription(
        key="discharge_191",
        name="Tłoczenie sprężarki",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("discharge_191"),
    ),
    SunexSensorDescription(
        key="suction_192",
        name="Ssanie",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("suction_192"),
    ),
    SunexSensorDescription(
        key="evaporator_196",
        name="Parownik",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("evaporator_196"),
    ),
    SunexSensorDescription(
        key="evap_sat_206",
        name="Temp. nasycenia parowania",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("evap_sat_206"),
    ),
    SunexSensorDescription(
        key="discharge_superheat_208",
        name="Przegrzanie na sprężaniu",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("discharge_superheat_208"),
    ),
    SunexSensorDescription(
        key="suction_superheat_211",
        name="Przegrzanie na ssaniu",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("temps_c", {}).get("suction_superheat_211"),
    ),
    SunexSensorDescription(
        key="weather_target_co_488",
        name="Zadana pogodowa CO",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("temps_c", {}).get("weather_target_co_488"),
    ),
    SunexSensorDescription(
        key="pressure_discharge_193",
        name="Ciśnienie tłoczenia",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("pressures_bar", {}).get("discharge_193"),
    ),
    SunexSensorDescription(
        key="pressure_suction_194",
        name="Ciśnienie ssania",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("pressures_bar", {}).get("suction_194"),
    ),
    SunexSensorDescription(
        key="power_kw_333",
        name="Moc sprężarki",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("power_plus", {}).get("power_kw_333"),
    ),
    SunexSensorDescription(
        key="voltage_v_334",
        name="Napięcie silnika",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("voltage_v_334"),
    ),
    SunexSensorDescription(
        key="current_a_335",
        name="Prąd sprężarki",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("current_a_335"),
    ),
    SunexSensorDescription(
        key="comp_req_cap_pct_203",
        name="Żądana wydajność sprężarki",
        icon="mdi:gauge",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("comp_req_cap_pct_203"),
    ),
    SunexSensorDescription(
        key="comp_cap_pct_204",
        name="Wydajność sprężarki",
        icon="mdi:gauge",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("comp_cap_pct_204"),
    ),
    SunexSensorDescription(
        key="comp_speed_hz_205",
        name="Prędkość sprężarki",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("power_plus", {}).get("comp_speed_hz_205"),
    ),
    SunexSensorDescription(
        key="fan_pwm_pct_197",
        name="Wentylator PWM",
        icon="mdi:fan",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("fan_pwm_pct_197"),
    ),
    SunexSensorDescription(
        key="fan1_target_rpm_199",
        name="Wentylator 1 (zadane)",
        icon="mdi:fan",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("fan1_target_rpm_199"),
    ),
    SunexSensorDescription(
        key="fan1_rpm_200",
        name="Wentylator 1",
        icon="mdi:fan",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("fan1_rpm_200"),
    ),
    SunexSensorDescription(
        key="fan2_target_rpm_201",
        name="Wentylator 2 (zadane)",
        icon="mdi:fan",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("fan2_target_rpm_201"),
    ),
    SunexSensorDescription(
        key="fan2_rpm_202",
        name="Wentylator 2",
        icon="mdi:fan",
        native_unit_of_measurement="rpm",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("fan2_rpm_202"),
    ),
    SunexSensorDescription(
        key="pump_pwm_pct_198",
        name="Pompa obiegowa PWM",
        icon="mdi:pump",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("power_plus", {}).get("pump_pwm_pct_198"),
    ),
    SunexSensorDescription(
        key="eev1_steps_207",
        name="Zawór EEV 1",
        icon="mdi:valve",
        native_unit_of_measurement="kroki",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("eev1_steps_207"),
    ),
    SunexSensorDescription(
        key="eev2_steps_309",
        name="Zawór EEV 2",
        icon="mdi:valve",
        native_unit_of_measurement="kroki",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("eev2_steps_309"),
    ),
    SunexSensorDescription(
        key="dc_bus_voltage_390",
        name="Napięcie szyny DC",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("power_plus", {}).get("dc_bus_voltage_390"),
    ),
    SunexSensorDescription(
        key="sg_mode_355",
        name="Tryb Smart Grid",
        device_class=SensorDeviceClass.ENUM,
        options=list(SG_MODE_MAP.values()),
        icon="mdi:transmission-tower",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: SG_MODE_MAP.get(d.get("status", {}).get("sg_mode_355")),
    ),
    SunexSensorDescription(
        key="eev_status_209",
        name="Status EEV",
        device_class=SensorDeviceClass.ENUM,
        options=list(EEV_STATUS_MAP.values()),
        icon="mdi:valve",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: EEV_STATUS_MAP.get(d.get("status", {}).get("eev_status_209")),
    ),
    SunexSensorDescription(
        key="eev_protection_210",
        name="Zabezpieczenie EEV",
        device_class=SensorDeviceClass.ENUM,
        options=list(dict.fromkeys(EEV_PROTECTION_MAP.values())),
        icon="mdi:shield-alert-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: EEV_PROTECTION_MAP.get(d.get("status", {}).get("eev_protection_210")),
    ),
    SunexSensorDescription(
        key="age_seconds",
        name="Wiek danych",
        icon="mdi:clock-outline",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("age_seconds"),
    ),
    SunexSensorDescription(
        key="snapshots",
        name="Odebrane ramki",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda d: d.get("snapshots"),
    ),
    SunexSensorDescription(
        key="clock_182_187",
        name="Zegar sterownika",
        icon="mdi:clock-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_role="schedule",
        value_fn=lambda d: _clock_state(d),
        extra_state_attributes_fn=lambda d: _clock_attrs(d),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex S14 EVI sensors."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexSensor(coordinator, desc) for desc in SENSORS)


class SunexSensor(SunexEntity, SensorEntity):
    """Representation of a Sunex S14 EVI sensor."""

    entity_description: SunexSensorDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexSensorDescription
    ) -> None:
        super().__init__(
            coordinator, description.key, device_role=description.device_role
        )
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Return the sensor value from coordinator data."""
        return self.entity_description.value_fn(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional extra state attributes from coordinator data."""
        if self.entity_description.extra_state_attributes_fn is None:
            return None
        return self.entity_description.extra_state_attributes_fn(self.coordinator.data or {})
