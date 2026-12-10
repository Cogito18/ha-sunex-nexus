"""Base entity class for Sunex Nexus Split EVI 14 integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SunexCoordinator
from .const import DOMAIN


class SunexEntity(CoordinatorEntity[SunexCoordinator]):
    """Common base entity linked to the Sunex S14 EVI device."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SunexCoordinator,
        key: str,
        *,
        device_role: str = "main",
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{key}"
        self._device_role = device_role

    @property
    def device_info(self) -> DeviceInfo:
        """Return device metadata shown in the HA device card."""
        data = self.coordinator.data or {}
        entry = self.coordinator.entry
        if self._device_role == "service":
            return DeviceInfo(
                identifiers={(DOMAIN, f"{entry.entry_id}_service")},
                via_device=(DOMAIN, entry.entry_id),
                name=f"{entry.title} (Serwis)",
                manufacturer="Sunex / SPRSUN",
                model="Nexus Split EVI 14 — Serwis (CGK050V2LS)",
                sw_version=data.get("firmware"),
            )
        if self._device_role == "schedule":
            return DeviceInfo(
                identifiers={(DOMAIN, f"{entry.entry_id}_schedule")},
                via_device=(DOMAIN, entry.entry_id),
                name=f"{entry.title} (Harmonogramy)",
                manufacturer="Sunex / SPRSUN",
                model="Nexus Split EVI 14 — Harmonogramy (CGK050V2LS)",
                sw_version=data.get("firmware"),
            )
        return DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Sunex / SPRSUN",
            model="Nexus Split EVI 14 (CGK050V2LS)",
            sw_version=data.get("firmware"),
        )
