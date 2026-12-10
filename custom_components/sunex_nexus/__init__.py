"""The Sunex S14 EVI (SPRSUN Carel) integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN, PLATFORMS

_LOGGER = logging.getLogger(__name__)


class SunexCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator fetching heat pump state from sprsun-proxy HTTP API."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        host = entry.data[CONF_HOST]
        port = entry.data[CONF_PORT]
        self.base_url = f"http://{host}:{port}"
        self.session = async_get_clientsession(hass)
        scan_interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{host}",
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch JSON state from /state."""
        try:
            async with self.session.get(
                f"{self.base_url}/state",
                timeout=aiohttp.ClientTimeout(total=8),
            ) as resp:
                if resp.status != 200:
                    raise UpdateFailed(f"HTTP {resp.status} from {self.base_url}/state")
                data = await resp.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Error communicating with sprsun-proxy: {err}") from err

        if data.get("snapshots", 0) == 0 and not data.get("ew11_connected"):
            raise UpdateFailed("EW11 not connected yet and no snapshots available")
        return data

    async def _async_write(self, payload: dict[str, Any]) -> None:
        """Send a Modbus write command via POST /write and refresh state."""
        try:
            async with self.session.post(
                f"{self.base_url}/write",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=8),
            ) as resp:
                res = await resp.json()
                if resp.status != 200 or not res.get("ok"):
                    raise HomeAssistantError(
                        f"Write failed ({resp.status}): {res.get('error', 'unknown error')}"
                    )
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise HomeAssistantError(f"Error sending write command: {err}") from err

        await self.async_request_refresh()

    async def async_write_coil(self, addr: int, value: bool) -> None:
        """Write a Modbus coil via sprsun-proxy."""
        await self._async_write({"type": "coil", "addr": addr, "value": bool(value)})

    async def async_write_holding(self, addr: int, value: int) -> None:
        """Write a Modbus holding register via sprsun-proxy."""
        await self._async_write({"type": "holding", "addr": addr, "value": int(value)})

    async def async_write_holding_multi(self, addr: int, values: list[int]) -> None:
        """Write consecutive Modbus holding registers via sprsun-proxy."""
        await self._async_write(
            {"type": "holding_multi", "addr": addr, "values": [int(v) for v in values]}
        )

    async def async_write_float32(self, addr: int, value: float) -> None:
        """Write an IEEE-754 float32 pair of holding registers via sprsun-proxy."""
        await self._async_write({"type": "float32", "addr": addr, "value": float(value)})


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload integration when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Sunex S14 EVI from a config entry."""
    coordinator = SunexCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
