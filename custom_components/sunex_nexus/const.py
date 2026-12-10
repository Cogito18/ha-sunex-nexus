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
    Platform.BUTTON,
    Platform.TIME,
]

MODE_MAP: dict[int, str] = {
    0: "Chłodzenie",
    1: "Grzanie",
    2: "CWU",
    3: "CWU + Chłodzenie",
    4: "CWU + Grzanie",
}
MODE_REVERSE_MAP: dict[str, int] = {v: k for k, v in MODE_MAP.items()}

ACTIVE_MODE_MAP: dict[int, str] = {
    0: "Chłodzenie",
    1: "Grzanie",
    2: "CWU",
}

UNIT_STATUS_MAP: dict[int, str] = {
    0: "Przygotowanie",
    1: "Włączona",
    2: "Alarm (WYŁ.)",
    3: "Harmonogram (WYŁ.)",
    4: "Monitor (WYŁ.)",
    5: "Zabezpieczenie (WYŁ.)",
    6: "Klawiatura (WYŁ.)",
    7: "Tryb ręczny",
    8: "Ochrona przed zamarzaniem",
    9: "Blokada A/C (WYŁ.)",
    10: "Przełączanie (WYŁ.)",
    11: "Sterylizacja",
    12: "Test fabryczny",
}

EEV_STATUS_MAP: dict[int, str] = {
    0: "OK",
    1: "Sterowany",
    2: "Ograniczony",
}

EEV_PROTECTION_MAP: dict[int, str] = {
    0: "Brak",
    1: "Brak",
    2: "LowSH",
    3: "LOP",
    4: "MOP",
    5: "HiTcond",
}

PUMP_MODE_MAP: dict[int, str] = {
    0: "Zawsze",
    1: "Na żądanie",
    2: "Interwał",
}
PUMP_MODE_REVERSE_MAP: dict[str, int] = {v: k for k, v in PUMP_MODE_MAP.items()}

FAN_MODE_MAP: dict[int, str] = {
    0: "Turbo",
    1: "Cichy",
    2: "EKO",
    3: "HI-COP",
}
FAN_MODE_REVERSE_MAP: dict[str, int] = {v: k for k, v in FAN_MODE_MAP.items()}

AUX_HEAT_MODE_MAP: dict[int, str] = {
    0: "Wyłączona",
    1: "CWU",
    2: "Grzanie",
    3: "CWU + Grzanie",
    4: "Osobno",
}
AUX_HEAT_MODE_REVERSE_MAP: dict[str, int] = {v: k for k, v in AUX_HEAT_MODE_MAP.items()}

WEEKDAY_MAP: dict[int, str] = {
    1: "Poniedziałek",
    2: "Wtorek",
    3: "Środa",
    4: "Czwartek",
    5: "Piątek",
    6: "Sobota",
    7: "Niedziela",
}
WEEKDAY_REVERSE_MAP: dict[str, int] = {v: k for k, v in WEEKDAY_MAP.items()}

SG_MODE_MAP: dict[int, str] = {
    0: "Normal",
    1: "SG-",
    2: "SG+",
    3: "SG++",
}
