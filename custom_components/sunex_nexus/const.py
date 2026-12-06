"""Constants for the Sunex Nexus Split EVI 14 integration."""

from homeassistant.const import Platform

DOMAIN = "sunex_nexus"
DEFAULT_NAME = "Sunex Nexus Split EVI 14"
DEFAULT_PORT = 8186
DEFAULT_SCAN_INTERVAL = 10
CONF_SCAN_INTERVAL = "scan_interval"

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.CLIMATE,
    Platform.NUMBER,
]

MODE_MAP: dict[int, str] = {
    4: "CWU + Grzanie",
}
