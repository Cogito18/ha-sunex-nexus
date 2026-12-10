"""Button platform for Sunex Nexus Split EVI 14 integration."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexButtonDescription(ButtonEntityDescription):
    """Describes a momentary Carel button action."""

    coil_addr: int | None = None
    press_fn: Callable[[SunexCoordinator], Awaitable[None]] | None = None
    device_role: str = "main"


async def _async_sync_clock(coordinator: SunexCoordinator) -> None:
    """Write Home Assistant local date/time to Carel H[182..187] and trigger Coil 43."""
    now = dt_util.now()
    await coordinator.async_write_holding_multi(
        182,
        [now.year % 100, now.month, now.day, now.hour, now.minute, now.isoweekday()],
    )
    await asyncio.sleep(0.3)
    await coordinator.async_write_coil(43, True)


BUTTONS: tuple[SunexButtonDescription, ...] = (
    SunexButtonDescription(
        key="alarm_reset_41",
        name="Reset alarmu",
        icon="mdi:alarm-off",
        coil_addr=41,
        entity_category=EntityCategory.CONFIG,
    ),
    SunexButtonDescription(
        key="manual_defrost_105",
        name="Odszranianie ręczne",
        icon="mdi:snowflake-melt",
        coil_addr=105,
        entity_category=EntityCategory.CONFIG,
        entity_registry_enabled_default=False,
        device_role="service",
    ),
    SunexButtonDescription(
        key="clock_sync_182",
        name="Synchronizuj zegar z HA",
        icon="mdi:clock-check-outline",
        entity_category=EntityCategory.CONFIG,
        device_role="schedule",
        press_fn=_async_sync_clock,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunex Nexus Split EVI 14 button entities."""
    coordinator: SunexCoordinator = entry.runtime_data
    async_add_entities(SunexButton(coordinator, desc) for desc in BUTTONS)


class SunexButton(SunexEntity, ButtonEntity):
    """Representation of a momentary Carel button."""

    entity_description: SunexButtonDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexButtonDescription
    ) -> None:
        super().__init__(
            coordinator, description.key, device_role=description.device_role
        )
        self.entity_description = description

    async def async_press(self) -> None:
        """Trigger the Carel action."""
        if self.entity_description.press_fn is not None:
            await self.entity_description.press_fn(self.coordinator)
            return
        if self.entity_description.coil_addr is not None:
            await self.coordinator.async_write_coil(self.entity_description.coil_addr, True)
