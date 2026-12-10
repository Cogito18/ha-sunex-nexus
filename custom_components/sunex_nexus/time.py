"""Time platform for Sunex Nexus Split EVI 14 Carel schedules."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import time
from typing import Any

from homeassistant.components.time import TimeEntity, TimeEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexTimeDescription(TimeEntityDescription):
    """Describes a writable (hour, minute) Carel schedule register pair."""

    hour_addr: int
    value_fn: Callable[[dict[str, Any]], list[int] | None]
    device_role: str = "schedule"


def _sched_time(section: str, key: str) -> Callable[[dict[str, Any]], list[int] | None]:
    def _get(data: dict[str, Any]) -> list[int] | None:
        return data.get("schedules", {}).get(section, {}).get(key)

    return _get


def _zone_time(zone: str) -> Callable[[dict[str, Any]], list[int] | None]:
    def _get(data: dict[str, Any]) -> list[int] | None:
        return data.get("schedules", {}).get("zones", {}).get(zone, {}).get("time")

    return _get


_WEEKLY_DAYS: tuple[tuple[str, str], ...] = (
    ("mon", "Poniedziałek"),
    ("tue", "Wtorek"),
    ("wed", "Środa"),
    ("thu", "Czwartek"),
    ("fri", "Piątek"),
    ("sat", "Sobota"),
    ("sun", "Niedziela"),
)


def _build_weekly_times(
    plan_num: int,
    section: str,
    on_start_addr: int,
    off_start_addr: int,
) -> list[SunexTimeDescription]:
    items: list[SunexTimeDescription] = []
    for idx, (day_code, day_pl) in enumerate(_WEEKLY_DAYS):
        items.append(
            SunexTimeDescription(
                key=f"sched{plan_num}_{day_code}_on",
                name=f"Plan {plan_num}: {day_pl} WŁ.",
                icon="mdi:clock-start",
                hour_addr=on_start_addr + 2 * idx,
                entity_category=EntityCategory.CONFIG,
                entity_registry_enabled_default=False,
                value_fn=_sched_time(section, f"{day_code}_on"),
            )
        )
    for idx, (day_code, day_pl) in enumerate(_WEEKLY_DAYS):
        items.append(
            SunexTimeDescription(
                key=f"sched{plan_num}_{day_code}_off",
                name=f"Plan {plan_num}: {day_pl} WYŁ.",
                icon="mdi:clock-end",
                hour_addr=off_start_addr + 2 * idx,
                entity_category=EntityCategory.CONFIG,
                entity_registry_enabled_default=False,
                value_fn=_sched_time(section, f"{day_code}_off"),
            )
        )
    return items


_ZONE_TIME_ADDRS: tuple[tuple[str, int], ...] = (
    ("1", 246),
    ("2", 250),
    ("3", 254),
    ("4", 258),
    ("5", 551),
    ("6", 556),
)

TIMES: tuple[SunexTimeDescription, ...] = tuple(
    _build_weekly_times(1, "weekly_1", 218, 232)
    + _build_weekly_times(2, "weekly_2", 432, 446)
    + [
        SunexTimeDescription(
            key=f"zone{zone}_time",
            name=f"Strefa {zone}: czas startu",
            icon="mdi:clock-outline",
            hour_addr=addr,
            entity_category=EntityCategory.CONFIG,
            entity_registry_enabled_default=False,
            value_fn=_zone_time(zone),
        )
        for zone, addr in _ZONE_TIME_ADDRS
    ]
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex Nexus Split EVI 14 schedule time entities."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexTime(coordinator, desc) for desc in TIMES)


class SunexTime(SunexEntity, TimeEntity):
    """Representation of a Carel (hour, minute) schedule time setting."""

    entity_description: SunexTimeDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexTimeDescription
    ) -> None:
        super().__init__(
            coordinator, description.key, device_role=description.device_role
        )
        self.entity_description = description

    @property
    def native_value(self) -> time | None:
        """Return configured time from Carel holding register pair."""
        pair = self.entity_description.value_fn(self.coordinator.data or {})
        if (
            isinstance(pair, list)
            and len(pair) == 2
            and isinstance(pair[0], int)
            and isinstance(pair[1], int)
            and 0 <= pair[0] <= 23
            and 0 <= pair[1] <= 59
        ):
            return time(pair[0], pair[1])
        return None

    async def async_set_value(self, value: time) -> None:
        """Write updated hour and minute to consecutive Carel registers."""
        await self.coordinator.async_write_holding_multi(
            self.entity_description.hour_addr, [value.hour, value.minute]
        )
