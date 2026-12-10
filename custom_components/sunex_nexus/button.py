"""Button platform for Sunex Nexus Split EVI 14 integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SunexCoordinator
from .entity import SunexEntity


@dataclass(frozen=True, kw_only=True)
class SunexButtonDescription(ButtonEntityDescription):
    """Describes a momentary Carel coil action button."""

    coil_addr: int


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
    """Representation of a momentary Carel coil button."""

    entity_description: SunexButtonDescription

    def __init__(
        self, coordinator: SunexCoordinator, description: SunexButtonDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Trigger the Carel coil action."""
        await self.coordinator.async_write_coil(self.entity_description.coil_addr, True)
