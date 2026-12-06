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
    Platform.SELECT,
]

MODE_MAP: dict[int, str] = {
    0: "Chłodzenie",
    1: "Grzanie",
    2: "CWU",
    3: "CWU + Chłodzenie",
    4: "CWU + Grzanie",
}
MODE_REVERSE_MAP: dict[str, int] = {v: k for k, v in MODE_MAP.items()}
