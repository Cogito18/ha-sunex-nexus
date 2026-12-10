"""Transparent Modbus RTU proxy, local Modbus TCP server, and HTTP JSON API for Sunex Nexus Split EVI 14 (EW11)."""

import http.server
import json
import math
import os
import socket
import struct
import threading
import time
import urllib.parse

UPSTREAM_HOST = os.getenv("UPSTREAM_HOST", "m2m.sprsun.com")
UPSTREAM_PORT = int(os.getenv("UPSTREAM_PORT", "1886"))
PROXY_PORT = int(os.getenv("PROXY_PORT", "1886"))
MODBUS_PORT = int(os.getenv("MODBUS_PORT", "5020"))
HTTP_PORT = int(os.getenv("HTTP_PORT", "8186"))
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "30"))

SNAPSHOT_HDR = bytes.fromhex("00 01 01 00 00 00 6e bd e6")
POLL_FRAME = bytes.fromhex("01 03 00 00 00 00 45 ca")


def crc16(data: bytes) -> int:
    """Compute Modbus RTU CRC-16."""
    c = 0xFFFF
    for b in data:
        c ^= b
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if (c & 1) else (c >> 1)
    return c


def with_crc(pdu: bytes) -> bytes:
    """Append little-endian Modbus RTU CRC-16 to a PDU."""
    return pdu + struct.pack("<H", crc16(pdu))


ALARM_LABELS: dict[int, str] = {
    13: "AL001 Pamięć alarmu zapełniona",
    14: "AL002 Błąd zapisu pamięci",
    15: "AL003 Czujnik Temp. Powrotu",
    16: "AL004 Czujnik Temp. Zasilania",
    17: "AL005 Czujnik Temp. Zewnętrznej",
    18: "AL006 Temperatura skraplacza",
    19: "AL007 Czujnik Przepływu wody",
    20: "AL008 Alarm czujnika faz",
    21: "AL009 Ostrzeżenie Godziny Pracy",
    22: "AL010 Ostrzeżenie Godziny Pracy Pompy Obiegowej",
    23: "AL011 Ostrzeżenie Godziny Pracy Sprężarki",
    24: "AL012 Ostrzeżenie Godziny Pracy Wentylatora",
    25: "AL013 Niskie przegrz. - Zawór.A",
    26: "AL014 Niskie przegrz. - Zawór.B",
    27: "AL015 LOP - Vlv.A",
    28: "AL016 LOP - Vlv.B",
    29: "AL017 MOP - Vlv.A",
    30: "AL018 MOP - Vlv.B",
    31: "AL019 Błąd napęd. Zawór.A",
    32: "AL020 Błąd napęd. Zawór.B",
    33: "AL021 Niska temp. ssan. Zawór.A",
    34: "AL022 Niska temp.ssan. Zawór.B",
    35: "AL023 Wys.Temp Skrapl",
    36: "AL024 Błąd sondy S1",
    37: "AL025 Błąd sondy S2",
    38: "AL026 Błąd sondy S3",
    39: "AL027 Błąd sondy S4",
    40: "AL028 Rozładowanie Akumulatora",
    41: "AL029 EEPROM Alarm",
    42: "AL030 Niepełne zamknięcie EVD",
    43: "AL031 Awaryjne zamknięcie EVD",
    44: "AL032 FW niekompatybilne EVD",
    45: "AL033 Błąd konfiguracji EVD",
    46: "AL034 EVD Napęd offline",
    47: "AL035 BLDC-alarm:Za wys. Rozn.Cisn.",
    48: "AL036 BLDC-alarm:Wył sprężarka",
    49: "AL037 BLCD Alarm: Błąd transmisji",
    50: "AL038 BLCD Alarm: Nieudane uruchomienie",
    51: "AL039 BLCD Alarm: Błąd uruchamiania",
    52: "AL040 BLCD Alarm: Niska różnica ciśnień",
    53: "AL041 BLCD Alarm: Za wysoka temp czynnika",
    54: "AL042 Ramka: Za wysoka wydajność Sprężarki",
    55: "AL043 Ramka: Za wysokie ciśnienie sprężania",
    56: "AL044 Ramka: Za wysoki prąd",
    57: "AL045 Ramka: Za wysokie ciśnienie ssania",
    58: "AL046 Ramka: Za niska wydajność Sprężarki",
    59: "AL047 Ramka: Za niska Różnica ciśnień",
    60: "AL048 Ramka: Za niskie ciśnienie sprężania",
    61: "AL049 Ramka: Za niskie ciśnienie ssania",
    62: "AL050 Ramka: Za wysoka temperatura sprężania",
    63: "AL051 Zasilanie+ Alarm: 01-Za duży prąd",
    64: "AL052 Zasilanie+ Alarm: 02-przeciążenie silnika",
    65: "AL053 Zasilanie+ Alarm: 03: DCbus za wysokie napięcie",
    66: "AL054 Zasilanie+ Alarm: 04: DCbus za niskie napięcie",
    67: "AL055 Zasilanie+ Alarm: 05: Za wysoka temp. napędu",
    68: "AL056 Zasilanie+ Alarm: 06: Za niska temp. napędu",
    69: "AL057 Zasilanie+ Alarm: 07: Za duży prąd HW",
    70: "AL058 Zasilanie+ Alarm: 08: Za wysoka temp. silnika",
    71: "AL059 Zasilanie+ Alarm: 09: Błąd modulu IGBT",
    72: "AL060 Zasilanie+ Alarm: 10: Błąd płyty głównej",
    73: "AL061 Zasilanie+ Alarm: 11: domyślne parametry",
    74: "AL062 Zasilanie+ Alarm: 12: DCbus zakłócenia",
    75: "AL063 Zasilanie+ Alarm: 13: Brak komunikacji",
    76: "AL064 Zasilanie+ Alarm: 14: Błąd termistora",
    77: "AL065 Zasilanie+ Alarm: 15: Błąd autoregulacji",
    78: "AL066 Zasilanie+ Alarm: 16:  Brak napędu",
    79: "AL067 Zasilanie+ Alarm: 17: Błąd fazy silnika",
    80: "AL068 Zasilanie+ Alarm: 18: Błąd wentylatora",
    81: "AL069 Zasilanie+ Alarm: 19: Błąd Prędkości",
    82: "AL070 Zasilanie+ Alarm: 20: Błąd modulu PFC",
    83: "AL071 Zasilanie+ Alarm: 21: Za wysokie napięcie PFC",
    84: "AL072 Zasilanie+ Alarm: 22: Za niskie napięcie PFC",
    85: "AL073 Zasilanie+ Alarm: 23: Błąd STO",
    86: "AL074 Zasilanie+ Alarm: 24: Błąd STO",
    87: "AL075 Zasilanie+ Alarm: 25: Brak uziemienia",
    88: "AL076 Zasilanie+ Alarm: 26: Błąd wewnetrzny 1",
    89: "AL077 Zasilanie+ Alarm: 27:  Błąd wewnetrzny 2",
    90: "AL078 Zasilanie+ Alarm: 28: przeciążenie napędu",
    91: "AL079 Zasilanie+ Alarm: 29: Błąd bezpieczeństwa uC",
    92: "AL080 Zasilanie+ Alarm: 98: Nieoczekiwany restart",
    93: "AL081 Zasilanie+ Alarm: 99:  Nieoczekiwane zatrzymanie",
    94: "AL082 Zasilanie+ alarm bezpiecz.:01 Pomiar prądu",
    95: "AL083 Zasilanie+ alarm bezpiecz.:02 prąd niezrówn.",
    96: "AL084 Zasilanie+ alarm bezpiecz.:03 przeciążenie",
    97: "AL085 Zasilanie+ alarm bezpiecz.:04 Alarm STO",
    98: "AL086 Zasilanie+ alarm bezpiecz.:05 Alarm płyty STO",
    99: "AL087 Zasilanie+ alarm bezpiecz.:06 Brak zasilania",
    100: "AL088 Zasilanie+ alarm bezpiecz.:07 Błąd buf polec HV",
    101: "AL089 Zasilanie+ alarm bezpiecz.:08 Błąd grzalki HV",
    102: "AL090 Zasilanie+ alarm bezpiecz.:09 Błąd komunikacji",
    103: "AL091 Zasilanie+ alarm bezpiecz.:10 Zatrzym sprez.",
    104: "AL092 Zasilanie+ alarm bezpiecz.:11 DCbus przeciaz.",
    105: "AL093 Zasilanie+ alarm bezpiecz.:12 prąd HWF DCBus",
    106: "AL094 Zasilanie+ alarm bezpiecz.:13 napięcie DCbus",
    107: "AL095 Zasilanie+ alarm bezpiecz.:14 Nap. HWF DCbus",
    108: "AL096 Zasilanie+ alarm bezpiecz.:15 napięcie wejściowe",
    109: "AL097 Zasilanie+ alarm bezpiecz.:16 Nap. Wej. HWF",
    110: "AL098 Zasilanie+ alarm bezpiecz.:17 DCbus zasilania",
    111: "AL099 Zasilanie+ alarm bezpiecz.:18 HWF zasilanie",
    112: "AL100 Zasilanie+ alarm bezpiecz.:19 NTC przekr.temp.",
    113: "AL100 Zasilanie+ alarm bezpiecz.:20 NTC za nis.temp.",
    114: "AL101 Zasilanie+ alarm bezpiecz.:21 Błąd NTC",
    115: "AL103 Zasilanie+ alarm bezpiecz.:22 Synchr HWF",
    116: "AL104 Zasilanie+ alarm bezpiecz.:23 Brak parametru",
    117: "AL105 Zasilanie+ alarm bezpiecz.:24 Błąd FW",
    118: "AL106 Zasilanie+ alarm bezpiecz.:25 Błąd HW",
    119: "AL107 Zasilanie+ alarm bezpiecz.:26 zarezerwowany",
    120: "AL108 Zasilanie+ alarm bezpiecz.:27 zarezerwowany",
    121: "AL109 Zasilanie+ alarm bezpiecz.:28 zarezerwowany",
    122: "AL110 Zasilanie+ alarm bezpiecz.:29 zarezerwowany",
    123: "AL111 Zasilanie+ alarm bezpiecz.:30 zarezerwowany",
    124: "AL112 Zasilanie+ alarm bezpiecz.:31 zarezerwowany",
    125: "AL113 Zasilanie+ alarm bezpiecz.:32 zarezerwowany",
    126: "AL114 Zasilanie+ alarm: Zasilanie+ niepodłączony",
    127: "AL115 EEV alarm: Niskie przegrzanie",
    128: "AL116 EEV alarm: LOP",
    129: "AL117 EEV alarm: MOP",
    130: "AL118 EEV alarm: Wysoka temp. skraplacza",
    131: "AL119 EEV alarm: Niska temp. skraplacza",
    132: "AL120 EEV alarm: Błąd silnika",
    133: "AL121 EEV alarm: Samoregulacja",
    134: "AL122 EEV alarm: Wyłaczenie bezpieczeństwa",
    135: "AL123 EEV alarm: Różnica temperatur",
    136: "AL124 EEV alarm: Różnica ciśnień",
    137: "AL125 EEV alarm: Zakres parametrów",
    138: "AL126 EEV alarm: Pozycja serwisowa",
    139: "AL127 EEV alarm: Błąd ID Zawóru",
    140: "AL128 Niskie ciśnienie",
    141: "AL129 Wysokie ciśnienie",
    142: "AL130 Błąd czujnik temp. sprężania",
    143: "AL131 Błąd czujnik temp. ssania",
    144: "AL132 Błąd czujnik ciśnienia sprężania",
    145: "AL133 Błąd czujnika ciśnienia ssania",
    146: "AL134 Błąd czujnika temperatury zbiornika cwu",
    147: "AL135 Błąd czujnika temp. ssania EVI",
    148: "AL136 Błąd czujnika ciśnienia EVI",
    149: "AL137 Alarm czujnika Przepływu",
    150: "AL138 Alarm wysoka temperatura",
    151: "AL139 Alarm niska temperatura",
    152: "AL140 Alarm Różnica temperatur",
    153: "AL141 EVI alarm: Zakres parametru",
    154: "AL142 EVI alarm: Niskie przegrzanie",
    155: "AL143 EVI alarm: LOP",
    156: "AL144 EVI alarm: MOP",
    157: "AL145 EVI alarm: Wysoka temp. skraplacza",
    158: "AL146 EVI alarm: Niskie cisn. ssania",
    159: "AL147 EVI alarm: Błąd silnika",
    160: "AL148 EVI alarm: Samoregulacja",
    161: "AL149 EVI alarm: Wyłaczenie bezpieczeństwa",
    162: "AL150 EVI alarm: Błąd pozycji serwisowej",
    163: "AL151 EVI alarm: Błąd ID Zawóru",
    164: "AL152 Błąd zasilania",
    165: "AL153 Błąd Wentylatora 1",
    166: "AL154 Błąd Wentylatora 2",
    167: "AL155 Rozłączenie wentylatorów",
    168: "AL165 Rozłączenie Slave1",
    169: "AL166 Rozłączenie Master",
    170: "AL167 Rozłączenie Slave2",
    171: "AL168 Rozłączenie Slave3",
    172: "AL169 Rozłączenie Slave4",
    173: "AL170 Rozłączenie Slave5",
    174: "AL171 Rozłączenie Slave6",
    175: "AL172 Rozłączenie Slave7",
    176: "AL173 Rozłączenie Slave8",
    177: "AL174 Rozłączenie Slave9",
    188: "Al_Offline_ElectricMeter.Active",
    190: "Al_HeaterOverheat.Active",
    196: "Al_AuxController_Retain.Active",
    197: "Al_AuxController_RetainWriteError.Active",
    198: "Al_AuxController_Prb_WaterTankPumpTemp.Active",
    199: "Al_AuxController_Prb_FloorHeatPumpTemp.Active",
    200: "Al_AuxController_Prb_WaterTankTemp.Active",
    201: "Al_AuxController_Prb_SolarPumpTemp.Active",
    202: "Al_Offline_AuxController.Active",
    212: "Al_LowEvapTemp.Active",
    239: "Al_LowAmbTemp.Active",
}


class State:
    """Thread-safe shared state holding parsed Modbus registers and EW11 connection."""

    def __init__(self):
        self.lock = threading.Lock()
        self.ew11_write_lock = threading.Lock()
        self.ew11_sock = None
        self.ew11_connected_at = 0.0
        self.last_snapshot_ts = 0.0
        self.last_cloud_rx_ts = 0.0
        self.last_poll_ts = 0.0
        self.snapshots = 0
        self.coils = {}
        self.inputs = {}
        self.holding = {}
        self.snapshot_blocks = []
        self.float32_word_order = None
        self.probe_lock = threading.Lock()
        self.probe_expect = None
        self.probe_event = threading.Event()
        self.probe_resp = None

    def send_to_ew11(self, data: bytes) -> bool:
        """Send raw bytes to the connected EW11 client."""
        with self.ew11_write_lock:
            sock = self.ew11_sock
            if not sock:
                return False
            try:
                sock.sendall(data)
                return True
            except OSError:
                return False

    def write_coil(self, addr: int, value: bool) -> bool:
        """Send Modbus FC 05 write-single-coil frame to EW11 and update cache."""
        if not (0 <= addr <= 65535):
            raise ValueError(f"Invalid coil address: {addr}")
        raw_val = 0xFF00 if value else 0x0000
        frame = with_crc(struct.pack(">BBHH", 1, 5, addr, raw_val))
        if not self.send_to_ew11(frame):
            return False
        with self.lock:
            self.coils[addr] = 1 if value else 0
        schedule_refresh(2.0)
        return True

    def write_holding(self, addr: int, value: int) -> bool:
        """Send Modbus FC 06 write-single-register frame to EW11 and update cache."""
        if not (0 <= addr <= 65535):
            raise ValueError(f"Invalid register address: {addr}")
        raw_val = int(value) & 0xFFFF
        frame = with_crc(struct.pack(">BBHH", 1, 6, addr, raw_val))
        if not self.send_to_ew11(frame):
            return False
        with self.lock:
            self.holding[addr] = raw_val
        schedule_refresh(2.0)
        return True

    def write_holding_multi(self, addr: int, values: list[int]) -> bool:
        """Send Modbus FC 16 write-multiple-registers frame to EW11 and update cache."""
        if not (0 <= addr <= 65535):
            raise ValueError(f"Invalid register address: {addr}")
        if not (1 <= len(values) <= 32) or addr + len(values) > 65536:
            raise ValueError(f"Invalid register count {len(values)} at addr {addr}")
        if len(values) == 1:
            return self.write_holding(addr, values[0])
        raw_vals = [int(v) & 0xFFFF for v in values]
        payload = b"".join(struct.pack(">H", v) for v in raw_vals)
        frame = with_crc(
            struct.pack(">BBHHB", 1, 16, addr, len(raw_vals), len(raw_vals) * 2) + payload
        )
        if not self.send_to_ew11(frame):
            return False
        with self.lock:
            for k, v in enumerate(raw_vals):
                self.holding[addr + k] = v
        schedule_refresh(2.0)
        return True

    def _f32_auto_unlocked(
        self, reg: int, valid_min: float = 10.0, valid_max: float = 90.0
    ) -> tuple[str | None, float | None]:
        """Decode IEEE-754 float32 across reg..reg+1, auto-detecting CDAB vs ABCD."""
        if reg not in self.holding or (reg + 1) not in self.holding:
            return None, None
        w0 = self.u16(reg)
        w1 = self.u16(reg + 1)
        cdab = struct.unpack(">f", struct.pack(">HH", w1, w0))[0]
        abcd = struct.unpack(">f", struct.pack(">HH", w0, w1))[0]

        cdab_ok = math.isfinite(cdab) and (valid_min <= cdab <= valid_max)
        abcd_ok = math.isfinite(abcd) and (valid_min <= abcd <= valid_max)

        order = self.float32_word_order
        if order == "cdab" and cdab_ok:
            return "cdab", cdab
        if order == "abcd" and abcd_ok:
            return "abcd", abcd

        if cdab_ok and not abcd_ok:
            self.float32_word_order = "cdab"
            return "cdab", cdab
        if abcd_ok and not cdab_ok:
            self.float32_word_order = "abcd"
            return "abcd", abcd
        if cdab_ok:
            self.float32_word_order = "cdab"
            return "cdab", cdab
        if abcd_ok:
            self.float32_word_order = "abcd"
            return "abcd", abcd
        return None, None

    def f32_auto(
        self, reg: int, valid_min: float = 10.0, valid_max: float = 90.0
    ) -> tuple[str | None, float | None]:
        """Thread-safe wrapper for _f32_auto_unlocked."""
        with self.lock:
            return self._f32_auto_unlocked(reg, valid_min, valid_max)

    def write_float32(self, addr: int, value: float) -> tuple[bool, str | None]:
        """Send Modbus FC 16 write-multiple-registers (2 words) for an IEEE-754 float32."""
        if not (0 <= addr <= 65534):
            raise ValueError(f"Invalid float32 register address: {addr}")
        with self.lock:
            order = self.float32_word_order
            if order is None:
                order, _ = self._f32_auto_unlocked(471)
        if order is None:
            return False, "Float32 word order not yet detected from EW11 snapshot"

        hi, lo = struct.unpack(">HH", struct.pack(">f", float(value)))
        w0, w1 = (lo, hi) if order == "cdab" else (hi, lo)
        frame = with_crc(struct.pack(">BBHHBHH", 1, 16, addr, 2, 4, w0, w1))
        if not self.send_to_ew11(frame):
            return False, "EW11 disconnected"
        with self.lock:
            self.holding[addr] = w0
            self.holding[addr + 1] = w1
        schedule_refresh(2.0)
        return True, None

    def parse_stream(self, buf: bytearray):
        """Parse complete 9-block Modbus RTU snapshots from an incoming stream buffer."""
        while True:
            start = buf.find(SNAPSHOT_HDR)
            if start < 0:
                if len(buf) > 4096:
                    del buf[:-64]
                return
            if start > 0:
                del buf[:start]
            if len(buf) < 1276:
                return

            pos = 0
            new_coils, new_inputs, new_holding = {}, {}, {}
            new_blocks = []
            blocks_ok = 0
            complete = False
            bad_frame = False

            while pos + 12 <= len(buf):
                idx = buf[pos]
                req = bytes(buf[pos + 1 : pos + 9])
                if crc16(req[:6]) != struct.unpack("<H", req[6:8])[0]:
                    del buf[:1]
                    bad_frame = True
                    break
                slave, fc, addr, cnt = struct.unpack(">BBHH", req[:6])
                r_slave, r_fc, r_len = buf[pos + 9], buf[pos + 10], buf[pos + 11]
                end = pos + 12 + r_len + 2
                if r_slave != slave or r_fc != fc:
                    del buf[:1]
                    bad_frame = True
                    break
                if end > len(buf):
                    return
                resp = bytes(buf[pos + 9 : end])
                if crc16(resp[:-2]) != struct.unpack("<H", resp[-2:])[0]:
                    del buf[:1]
                    bad_frame = True
                    break
                payload = resp[3:-2]
                if fc == 1:
                    for k in range(cnt):
                        new_coils[addr + k] = (payload[k // 8] >> (k % 8)) & 1
                elif fc == 2:
                    for k in range(cnt):
                        new_inputs[addr + k] = (payload[k // 8] >> (k % 8)) & 1
                elif fc == 3:
                    for k in range(cnt):
                        new_holding[addr + k] = struct.unpack(">H", payload[2 * k : 2 * k + 2])[0]
                new_blocks.append({"idx": idx, "fc": fc, "start": addr, "count": cnt, "end": addr + cnt - 1})
                blocks_ok += 1
                pos = end
                if idx == 8:
                    complete = True
                    break

            if complete and blocks_ok == 9:
                with self.lock:
                    old_in = dict(self.inputs)
                    old_coils = dict(self.coils)
                    self.coils.update(new_coils)
                    self.inputs.update(new_inputs)
                    self.holding.update(new_holding)
                    self.snapshot_blocks = new_blocks
                    self.last_snapshot_ts = time.time()
                    self.snapshots += 1
                    snap_no = self.snapshots
                if snap_no == 1:
                    blocks_desc = ", ".join(
                        f"#{b['idx']}:FC{b['fc']}[{b['start']}..{b['end']}]" for b in new_blocks
                    )
                    print(f"[SNAPSHOT BLOCKS] {blocks_desc}", flush=True)
                if old_in:
                    in_diff = {k: (old_in.get(k), v) for k, v in new_inputs.items() if old_in.get(k) != v}
                    if in_diff:
                        print(f"[IO DIFF] inputs={in_diff}", flush=True)
                if old_coils:
                    coil_diff = {k: (old_coils.get(k), v) for k, v in new_coils.items() if old_coils.get(k) != v}
                    if coil_diff:
                        print(f"[COIL DIFF] coils={coil_diff}", flush=True)
                del buf[:pos]
                if snap_no == 1 or snap_no % 20 == 0:
                    print(
                        f"[SNAP #{snap_no}] powrot={self.s16(188)/10:.1f}C "
                        f"zasilanie={self.s16(189)/10:.1f}C zewn={self.s16(190)/10:.1f}C "
                        f"cwu={self.s16(195)/10:.1f}C",
                        flush=True,
                    )
            elif bad_frame:
                continue
            else:
                if not complete and pos + 12 > len(buf):
                    return
                del buf[:1]

    def s16(self, reg: int) -> int:
        """Read holding register as signed 16-bit integer."""
        v = self.holding.get(reg, 0)
        return v - 65536 if v >= 32768 else v

    def u16(self, reg: int) -> int:
        """Read holding register as unsigned 16-bit integer."""
        return self.holding.get(reg, 0) & 0xFFFF

    def summary(self) -> dict:
        """Build a JSON-serializable summary of the current heat pump state."""
        with self.lock:
            now = time.time()
            firmware = (
                f"{self.u16(325)}.{self.u16(326)}.{self.u16(327)} "
                f"({self.u16(328)}_{self.u16(329):02d})"
                if 328 in self.holding
                else None
            )
            order, ster_val = self._f32_auto_unlocked(471)
            active_alarm_dis = sorted(a for a in ALARM_LABELS if self.inputs.get(a, 0))
            return {
                "ew11_connected": self.ew11_sock is not None,
                "snapshots": self.snapshots,
                "age_seconds": round(now - self.last_snapshot_ts, 1) if self.last_snapshot_ts else None,
                "firmware": firmware,
                "temps_c": {
                    "return_188": round(self.s16(188) / 10, 1),
                    "supply_189": round(self.s16(189) / 10, 1),
                    "delta_t_co": round((self.s16(189) - self.s16(188)) / 10, 1),
                    "outdoor_190": round(self.s16(190) / 10, 1),
                    "discharge_191": round(self.s16(191) / 10, 1),
                    "suction_192": round(self.s16(192) / 10, 1),
                    "dhw_195": round(self.s16(195) / 10, 1),
                    "evaporator_196": round(self.s16(196) / 10, 1),
                    "evap_sat_206": round(self.s16(206) / 10, 1),
                    "discharge_superheat_208": round(self.s16(208) / 10, 1),
                    "suction_superheat_211": round(self.s16(211) / 10, 1),
                    "weather_target_co_488": round(self.s16(488) / 10, 1),
                },
                "pressures_bar": {
                    "discharge_193": round(self.s16(193) / 10, 1),
                    "suction_194": round(self.s16(194) / 10, 1),
                },
                "power_plus": {
                    "power_kw_333": round(self.s16(333) / 10, 1),
                    "voltage_v_334": self.u16(334),
                    "current_a_335": round(self.s16(335) / 10, 1),
                    "comp_req_cap_pct_203": round(self.u16(203) / 10, 1),
                    "comp_cap_pct_204": round(self.u16(204) / 10, 1),
                    "comp_speed_hz_205": round(self.u16(205) / 10, 1),
                    "fan_pwm_pct_197": round(self.u16(197) / 10, 1),
                    "fan1_target_rpm_199": self.u16(199),
                    "fan1_rpm_200": self.u16(200),
                    "fan2_target_rpm_201": self.u16(201),
                    "fan2_rpm_202": self.u16(202),
                    "pump_pwm_pct_198": round(self.u16(198) / 10, 1),
                    "eev1_steps_207": self.u16(207),
                    "eev2_steps_309": self.u16(309),
                    "dc_bus_voltage_390": self.u16(390),
                },
                "status": {
                    "unit_status_217": self.u16(217),
                    "active_mode_215": self.u16(215),
                    "eev_status_209": self.u16(209),
                    "eev_protection_210": self.u16(210),
                    "sg_mode_355": self.s16(355),
                },
                "setpoints": {
                    "mode_0": self.u16(0),
                    "heating_max_c_1": round(self.s16(1) / 10, 1),
                    "cooling_c_2": round(self.s16(2) / 10, 1),
                    "dhw_c_3": round(self.s16(3) / 10, 1),
                    "dhw_start_diff_c_4": round(self.s16(4) / 10, 1),
                    "dhw_stop_diff_c_5": round(self.s16(5) / 10, 1),
                    "co_start_diff_c_6": round(self.s16(6) / 10, 1),
                    "co_stop_diff_c_7": round(self.s16(7) / 10, 1),
                    "pid_kp_8": round(self.s16(8) / 10, 1),
                    "pid_ti_9": self.u16(9),
                    "pid_td_10": self.u16(10),
                    "pump_mode_11": self.u16(11),
                    "fan_mode_12": self.u16(12),
                    "heater_delay_min_13": self.u16(13),
                    "heater_start_temp_c_14": round(self.s16(14) / 10, 1),
                    "pump_delta_t_c_15": round(self.s16(15) / 10, 1),
                    "auto_switch_temp_297": round(self.s16(297) / 10, 1),
                    "auto_switch_diff_298": round(self.s16(298) / 10, 1),
                    "aux_heat_mode_323": self.u16(323),
                    "sterilization_end_temp_471": round(ster_val, 1) if ster_val is not None else None,
                    "sterilization_weekday_473": self.u16(473),
                    "sterilization_start_hour_474": self.u16(474),
                    "sterilization_start_min_475": self.u16(475),
                    "sterilization_end_hour_476": self.u16(476),
                    "sterilization_end_min_477": self.u16(477),
                    "float32_word_order": order,
                    "pump_start_speed_33": round(self.s16(33) / 10, 1),
                    "pump_max_speed_35": round(self.s16(35) / 10, 1),
                    "pump_min_speed_36": round(self.s16(36) / 10, 1),
                    "pump_start_interval_299": self.u16(299),
                    "night_comp_max_hz_263": round(self.s16(263) / 10, 1),
                    "night_fan_max_rpm_264": round(self.s16(264) / 10, 1),
                    "defrost_comp_hz_81": round(self.s16(81) / 10, 1),
                    "defrost_pump_pct_82": round(self.s16(82) / 10, 1),
                    "defrost_start_temp_83": round(self.s16(83) / 10, 1),
                    "defrost_end_temp_84": round(self.s16(84) / 10, 1),
                    "defrost_amb_temp_85": round(self.s16(85) / 10, 1),
                    "defrost_delta_t_86": round(self.s16(86) / 10, 1),
                    "defrost_delay_min_87": self.u16(87),
                    "defrost_min_time_88": self.u16(88),
                    "defrost_max_time_89": self.u16(89),
                    "defrost_interval_min_90": self.u16(90),
                    "defrost_auto_every_min_91": self.u16(91),
                    "defrost_start_sec_92": self.u16(92),
                    "defrost_stop_sec_93": self.u16(93),
                    "defrost_dripping_sec_94": self.u16(94),
                    "limit_delta_t_28": round(self.s16(28) / 10, 1),
                    "limit_outlet_low_29": round(self.s16(29) / 10, 1),
                    "limit_outlet_high_30": round(self.s16(30) / 10, 1),
                    "cool_min_temp_72": round(self.s16(72) / 10, 1),
                    "heat_max_temp_73": round(self.s16(73) / 10, 1),
                    "return_temp_corr_300": round(self.s16(300) / 10, 1),
                    "supply_temp_corr_301": round(self.s16(301) / 10, 1),
                    "dhw_temp_corr_307": round(self.s16(307) / 10, 1),
                    "co_max_hz_gt9_270": round(self.s16(270) / 10, 1),
                    "co_max_hz_4_9_265": round(self.s16(265) / 10, 1),
                    "co_max_hz_m3_4_266": round(self.s16(266) / 10, 1),
                    "co_max_hz_m9_m3_267": round(self.s16(267) / 10, 1),
                    "co_max_hz_m15_m9_268": round(self.s16(268) / 10, 1),
                    "co_max_hz_le_m15_269": round(self.s16(269) / 10, 1),
                    "cwu_max_hz_gt9_465": round(self.s16(465) / 10, 1),
                    "cwu_max_hz_4_9_460": round(self.s16(460) / 10, 1),
                    "cwu_max_hz_m3_4_461": round(self.s16(461) / 10, 1),
                    "cwu_max_hz_m9_m3_462": round(self.s16(462) / 10, 1),
                    "cwu_max_hz_m15_m9_463": round(self.s16(463) / 10, 1),
                    "cwu_max_hz_le_m15_464": round(self.s16(464) / 10, 1),
                    "cool_max_hz_le26_275": round(self.s16(275) / 10, 1),
                    "cool_max_hz_26_30_274": round(self.s16(274) / 10, 1),
                    "cool_max_hz_30_33_273": round(self.s16(273) / 10, 1),
                    "cool_max_hz_33_38_272": round(self.s16(272) / 10, 1),
                    "cool_max_hz_gt38_271": round(self.s16(271) / 10, 1),
                    "co_curve_x_280_281_282_283": [
                        round(self.s16(280) / 10, 1),
                        round(self.s16(281) / 10, 1),
                        round(self.s16(282) / 10, 1),
                        round(self.s16(283) / 10, 1),
                    ],
                    "co_curve_y_291_292_293_337": [
                        round(self.s16(291) / 10, 1),
                        round(self.s16(292) / 10, 1),
                        round(self.s16(293) / 10, 1),
                        round(self.s16(337) / 10, 1),
                    ],
                    "cwu_curve_x_284_285_286_287": [
                        round(self.s16(284) / 10, 1),
                        round(self.s16(285) / 10, 1),
                        round(self.s16(286) / 10, 1),
                        round(self.s16(287) / 10, 1),
                    ],
                    "cwu_curve_y_294_295_296_338": [
                        round(self.s16(294) / 10, 1),
                        round(self.s16(295) / 10, 1),
                        round(self.s16(296) / 10, 1),
                        round(self.s16(338) / 10, 1),
                    ],
                    "cool_curve_x_276_277_278_279": [
                        round(self.s16(276) / 10, 1),
                        round(self.s16(277) / 10, 1),
                        round(self.s16(278) / 10, 1),
                        round(self.s16(279) / 10, 1),
                    ],
                    "cool_curve_y_336_288_289_290": [
                        round(self.s16(336) / 10, 1),
                        round(self.s16(288) / 10, 1),
                        round(self.s16(289) / 10, 1),
                        round(self.s16(290) / 10, 1),
                    ],
                },
                "coils_key": {
                    "crank_chassis_heater_en_1": bool(self.coils.get(1, 0)),
                    "auto_start_2": bool(self.coils.get(2, 0)),
                    "schedule_onoff_38": bool(self.coils.get(38, 0)),
                    "schedule_setpoint_39": bool(self.coils.get(39, 0)),
                    "power_40": bool(self.coils.get(40, 0)),
                    "alarm_reset_41": bool(self.coils.get(41, 0)),
                    "pump_auto_47": bool(self.coils.get(47, 0)),
                    "auto_switch_52": bool(self.coils.get(52, 0)),
                    "antifreeze_1_53": bool(self.coils.get(53, 0)),
                    "antifreeze_2_54": bool(self.coils.get(54, 0)),
                    "manual_defrost_105": bool(self.coils.get(105, 0)),
                    "sterilization_109": bool(self.coils.get(109, 0)),
                },
                "schedules": {
                    "clock_182_187": {
                        "year": self.u16(182),
                        "month": self.u16(183),
                        "day": self.u16(184),
                        "hour": self.u16(185),
                        "minute": self.u16(186),
                        "weekday": self.u16(187),
                    },
                    "weekly_1": {
                        "mon_on": [self.u16(218), self.u16(219)],
                        "tue_on": [self.u16(220), self.u16(221)],
                        "wed_on": [self.u16(222), self.u16(223)],
                        "thu_on": [self.u16(224), self.u16(225)],
                        "fri_on": [self.u16(226), self.u16(227)],
                        "sat_on": [self.u16(228), self.u16(229)],
                        "sun_on": [self.u16(230), self.u16(231)],
                        "mon_off": [self.u16(232), self.u16(233)],
                        "tue_off": [self.u16(234), self.u16(235)],
                        "wed_off": [self.u16(236), self.u16(237)],
                        "thu_off": [self.u16(238), self.u16(239)],
                        "fri_off": [self.u16(240), self.u16(241)],
                        "sat_off": [self.u16(242), self.u16(243)],
                        "sun_off": [self.u16(244), self.u16(245)],
                    },
                    "weekly_2": {
                        "mon_on": [self.u16(432), self.u16(433)],
                        "tue_on": [self.u16(434), self.u16(435)],
                        "wed_on": [self.u16(436), self.u16(437)],
                        "thu_on": [self.u16(438), self.u16(439)],
                        "fri_on": [self.u16(440), self.u16(441)],
                        "sat_on": [self.u16(442), self.u16(443)],
                        "sun_on": [self.u16(444), self.u16(445)],
                        "mon_off": [self.u16(446), self.u16(447)],
                        "tue_off": [self.u16(448), self.u16(449)],
                        "wed_off": [self.u16(450), self.u16(451)],
                        "thu_off": [self.u16(452), self.u16(453)],
                        "fri_off": [self.u16(454), self.u16(455)],
                        "sat_off": [self.u16(456), self.u16(457)],
                        "sun_off": [self.u16(458), self.u16(459)],
                    },
                    "zone_days_78_84": {
                        "mon": bool(self.coils.get(78, 0)),
                        "tue": bool(self.coils.get(79, 0)),
                        "wed": bool(self.coils.get(80, 0)),
                        "thu": bool(self.coils.get(81, 0)),
                        "fri": bool(self.coils.get(82, 0)),
                        "sat": bool(self.coils.get(83, 0)),
                        "sun": bool(self.coils.get(84, 0)),
                    },
                    "zones": {
                        "1": {
                            "time": [self.u16(246), self.u16(247)],
                            "cool_c": round(self.s16(248) / 10, 1),
                            "heat_c": round(self.s16(249) / 10, 1),
                            "dhw_c": round(self.s16(547) / 10, 1),
                            "max_speed_pct": round(self.s16(561) / 10, 1),
                        },
                        "2": {
                            "time": [self.u16(250), self.u16(251)],
                            "cool_c": round(self.s16(252) / 10, 1),
                            "heat_c": round(self.s16(253) / 10, 1),
                            "dhw_c": round(self.s16(548) / 10, 1),
                            "max_speed_pct": round(self.s16(562) / 10, 1),
                        },
                        "3": {
                            "time": [self.u16(254), self.u16(255)],
                            "cool_c": round(self.s16(256) / 10, 1),
                            "heat_c": round(self.s16(257) / 10, 1),
                            "dhw_c": round(self.s16(549) / 10, 1),
                            "max_speed_pct": round(self.s16(563) / 10, 1),
                        },
                        "4": {
                            "time": [self.u16(258), self.u16(259)],
                            "cool_c": round(self.s16(260) / 10, 1),
                            "heat_c": round(self.s16(261) / 10, 1),
                            "dhw_c": round(self.s16(550) / 10, 1),
                            "max_speed_pct": round(self.s16(564) / 10, 1),
                        },
                        "5": {
                            "time": [self.u16(551), self.u16(552)],
                            "cool_c": round(self.s16(553) / 10, 1),
                            "heat_c": round(self.s16(554) / 10, 1),
                            "dhw_c": round(self.s16(555) / 10, 1),
                            "max_speed_pct": round(self.s16(565) / 10, 1),
                        },
                        "6": {
                            "time": [self.u16(556), self.u16(557)],
                            "cool_c": round(self.s16(558) / 10, 1),
                            "heat_c": round(self.s16(559) / 10, 1),
                            "dhw_c": round(self.s16(560) / 10, 1),
                            "max_speed_pct": round(self.s16(566) / 10, 1),
                        },
                    },
                },
                "binary_states": {
                    "unit_on_0": bool(self.inputs.get(0, 0)),
                    "flow_1": (not bool(self.inputs[1])) if 1 in self.inputs else None,
                    "sg_signal_4": (not bool(self.inputs[4])) if 4 in self.inputs else None,
                    "valve_4way_7": bool(self.inputs.get(7, 0)),
                    "pump_relay_8": bool(self.inputs.get(8, 0)),
                    "chassis_heater_9": bool(self.inputs.get(9, 0)),
                    "crankcase_heater_10": bool(self.inputs.get(10, 0)),
                    "valve_3way_co_11": bool(self.inputs.get(11, 0)),
                    "electric_heater_12": bool(self.inputs.get(12, 0)),
                    "pump_178": bool(self.inputs.get(178, 0)),
                    "compressor_179": bool(self.inputs.get(179, 0)),
                    "fan_180": bool(self.inputs.get(180, 0)),
                    "terminal_pump_183": bool(self.inputs.get(183, 0)),
                    "limit_delta_t_184": bool(self.inputs.get(184, 0)),
                    "limit_low_outlet_185": bool(self.inputs.get(185, 0)),
                    "limit_high_outlet_186": bool(self.inputs.get(186, 0)),
                    "evu_signal_187": (not bool(self.inputs[187])) if 187 in self.inputs else None,
                    "defrost_237": bool(self.inputs.get(237, 0)),
                },
                "alarms": {
                    "active": bool(active_alarm_dis),
                    "count": len(active_alarm_dis),
                    "di_addrs": active_alarm_dis,
                    "active_labels": [ALARM_LABELS[a] for a in active_alarm_dis],
                },
                "inputs_active": sorted(k for k, v in self.inputs.items() if v),
                "coils_active": sorted(k for k, v in self.coils.items() if v),
            }

    def debug_info(self) -> dict:
        """Return snapshot block ranges and raw diagnostic registers."""
        with self.lock:
            return {
                "ew11_connected": self.ew11_sock is not None,
                "snapshots": self.snapshots,
                "snapshot_blocks": list(self.snapshot_blocks),
                "counts": {
                    "coils": len(self.coils),
                    "inputs": len(self.inputs),
                    "holding": len(self.holding),
                },
                "holding_364_371": {str(a): self.holding.get(a) for a in range(364, 372)},
                "holding_471_472": {
                    "471": self.holding.get(471),
                    "472": self.holding.get(472),
                    "float32_word_order": self.float32_word_order,
                },
            }

    def try_capture_probe(self, data: bytes) -> bool:
        """Capture an active /probe Modbus RTU response before forwarding upstream."""
        with self.lock:
            expect = self.probe_expect
        if expect is None or data.startswith(SNAPSHOT_HDR):
            return False
        exp_fc, exp_byte_len = expect
        matched = False
        if (
            len(data) == 5 + exp_byte_len
            and data[0] == 1
            and data[1] == exp_fc
            and data[2] == exp_byte_len
            and crc16(data[:-2]) == struct.unpack("<H", data[-2:])[0]
        ):
            matched = True
        elif (
            len(data) == 5
            and data[0] == 1
            and data[1] == (exp_fc | 0x80)
            and crc16(data[:-2]) == struct.unpack("<H", data[-2:])[0]
        ):
            matched = True
        if not matched:
            return False
        with self.lock:
            if self.probe_expect is None:
                return False
            self.probe_resp = data
            self.probe_expect = None
            self.probe_event.set()
        return True

    def probe_read(self, fc: int, addr: int, cnt: int, timeout: float = 3.0) -> dict:
        """Send a read-only Modbus RTU request via EW11 and decode the Carel reply."""
        if fc not in (1, 2, 3, 4):
            raise ValueError("fc must be 1, 2, 3, or 4")
        if not (0 <= addr <= 65535):
            raise ValueError("addr must be 0..65535")
        if not (1 <= cnt <= 32):
            raise ValueError("cnt must be 1..32")

        expected_byte_len = (cnt + 7) // 8 if fc in (1, 2) else cnt * 2
        req = with_crc(struct.pack(">BBHH", 1, fc, addr, cnt))

        with self.probe_lock:
            with self.lock:
                self.probe_resp = None
                self.probe_event.clear()
                self.probe_expect = (fc, expected_byte_len)
            try:
                if not self.send_to_ew11(req):
                    return {"ok": False, "error": "EW11 disconnected"}
                if not self.probe_event.wait(timeout):
                    return {
                        "ok": False,
                        "req_hex": req.hex(" "),
                        "error": "Timeout waiting for Carel response (EW11 may not forward raw reads or register is unsupported)",
                    }
                with self.lock:
                    resp = self.probe_resp
            finally:
                with self.lock:
                    self.probe_expect = None

        if not resp:
            return {"ok": False, "req_hex": req.hex(" "), "error": "Empty response"}
        if resp[1] == (fc | 0x80):
            return {
                "ok": False,
                "req_hex": req.hex(" "),
                "modbus_exception": resp[2],
                "raw_hex": resp.hex(" "),
            }

        payload = resp[3:-2]
        out: dict = {
            "ok": True,
            "fc": fc,
            "addr": addr,
            "cnt": cnt,
            "req_hex": req.hex(" "),
            "raw_hex": resp.hex(" "),
        }
        if fc in (1, 2):
            out["bits"] = {str(addr + k): (payload[k // 8] >> (k % 8)) & 1 for k in range(cnt)}
        else:
            u16_vals = [struct.unpack(">H", payload[2 * k : 2 * k + 2])[0] for k in range(cnt)]
            s16_vals = [v - 65536 if v >= 32768 else v for v in u16_vals]
            out["u16"] = {str(addr + k): v for k, v in enumerate(u16_vals)}
            out["s16"] = {str(addr + k): v for k, v in enumerate(s16_vals)}
            if cnt >= 2 and cnt % 2 == 0:
                out["u32_cdab"] = {
                    str(addr + k): struct.unpack(">I", struct.pack(">HH", u16_vals[k + 1], u16_vals[k]))[0]
                    for k in range(0, cnt, 2)
                }
                out["u32_abcd"] = {
                    str(addr + k): struct.unpack(">I", struct.pack(">HH", u16_vals[k], u16_vals[k + 1]))[0]
                    for k in range(0, cnt, 2)
                }
        return out


STATE = State()


def handle_ew11(client: socket.socket, addr):
    """Bridge one EW11 TCP client to upstream SPRSUN cloud in <=512 B chunks."""
    print(f"[EW11] Polaczono {addr} -> {UPSTREAM_HOST}:{UPSTREAM_PORT}", flush=True)
    try:
        upstream = socket.create_connection((UPSTREAM_HOST, UPSTREAM_PORT), timeout=10)
        upstream.settimeout(None)
        for s in (client, upstream):
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    except Exception as e:
        print(f"[EW11] Blad polaczenia z chmura: {e}", flush=True)
        client.close()
        return

    with STATE.lock:
        STATE.ew11_sock = client
        STATE.ew11_connected_at = time.time()

    buf = bytearray()

    def ew11_to_cloud():
        try:
            while True:
                data = client.recv(512)
                if not data:
                    break
                if STATE.try_capture_probe(data):
                    continue
                upstream.sendall(data)
                buf.extend(data)
                STATE.parse_stream(buf)
        except OSError:
            pass
        finally:
            for s in (client, upstream):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def cloud_to_ew11():
        try:
            while True:
                data = upstream.recv(512)
                if not data:
                    break
                STATE.last_cloud_rx_ts = time.time()
                if len(data) == 8 and data[0] == 1 and data[1] in (5, 6):
                    a, v = struct.unpack(">HH", data[2:6])
                    print(f"[CLOUD WRITE] FC={data[1]} addr={a} val={v} hex={data.hex(' ')}", flush=True)
                if not STATE.send_to_ew11(data):
                    break
        except OSError:
            pass
        finally:
            for s in (client, upstream):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    t1 = threading.Thread(target=ew11_to_cloud, daemon=True)
    t2 = threading.Thread(target=cloud_to_ew11, daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    with STATE.lock:
        if STATE.ew11_sock is client:
            STATE.ew11_sock = None
    client.close()
    upstream.close()
    print(f"[EW11] Rozlaczono {addr}", flush=True)


def poller_loop():
    """Periodically trigger an EW11 snapshot when cloud app is idle."""
    while True:
        time.sleep(5)
        if POLL_INTERVAL <= 0:
            continue
        now = time.time()
        with STATE.lock:
            connected = STATE.ew11_sock is not None
            ready = connected and (now - STATE.ew11_connected_at > 20)
            stale = (now - STATE.last_snapshot_ts) >= POLL_INTERVAL
            quiet = (now - STATE.last_cloud_rx_ts) >= 5
            cooldown = (now - STATE.last_poll_ts) >= POLL_INTERVAL
        if ready and stale and quiet and cooldown:
            STATE.last_poll_ts = now
            STATE.send_to_ew11(POLL_FRAME)


def schedule_refresh(delay: float = 2.0):
    """Trigger a delayed snapshot poll after a local Modbus write."""
    def _go():
        time.sleep(delay)
        STATE.send_to_ew11(POLL_FRAME)

    threading.Thread(target=_go, daemon=True).start()


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """Receive exactly n bytes from a TCP socket or return empty bytes on EOF."""
    out = bytearray()
    while len(out) < n:
        chunk = sock.recv(n - len(out))
        if not chunk:
            return b""
        out.extend(chunk)
    return bytes(out)


def handle_modbus(conn: socket.socket, addr):
    """Serve Modbus TCP requests from RAM cache and forward writes to EW11."""
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    try:
        while True:
            hdr = recv_exact(conn, 7)
            if not hdr:
                break
            tx_id, proto_id, length, unit_id = struct.unpack(">HHHB", hdr)
            pdu = recv_exact(conn, max(0, length - 1))
            if not pdu:
                break
            fc = pdu[0]
            resp_pdu = None

            with STATE.lock:
                has_data = STATE.snapshots > 0

            if not has_data:
                resp_pdu = bytes([fc | 0x80, 0x0B])
            elif fc in (1, 2):
                start, cnt = struct.unpack(">HH", pdu[1:5])
                src = STATE.coils if fc == 1 else STATE.inputs
                nbytes = (cnt + 7) // 8
                arr = bytearray(nbytes)
                with STATE.lock:
                    for k in range(cnt):
                        if src.get(start + k, 0):
                            arr[k // 8] |= 1 << (k % 8)
                resp_pdu = bytes([fc, nbytes]) + bytes(arr)
            elif fc in (3, 4):
                start, cnt = struct.unpack(">HH", pdu[1:5])
                out = bytearray()
                with STATE.lock:
                    for k in range(cnt):
                        out.extend(struct.pack(">H", STATE.holding.get(start + k, 0) & 0xFFFF))
                resp_pdu = bytes([fc, len(out)]) + bytes(out)
            elif fc == 5:
                a, v = struct.unpack(">HH", pdu[1:5])
                val_bool = v == 0xFF00
                print(f"[HA WRITE] FC=5 coil={a} val={hex(v)}", flush=True)
                resp_pdu = pdu[:5] if STATE.write_coil(a, val_bool) else bytes([fc | 0x80, 0x0B])
            elif fc == 6:
                a, v = struct.unpack(">HH", pdu[1:5])
                print(f"[HA WRITE] FC=6 reg={a} val={v}", flush=True)
                resp_pdu = pdu[:5] if STATE.write_holding(a, v) else bytes([fc | 0x80, 0x0B])
            elif fc == 16:
                a, cnt, nbytes = struct.unpack(">HHB", pdu[1:6])
                vals = pdu[6 : 6 + nbytes]
                if cnt == 1 and nbytes == 2:
                    v = struct.unpack(">H", vals)[0]
                    print(f"[HA WRITE] FC=16->6 reg={a} val={v}", flush=True)
                    resp_pdu = pdu[:5] if STATE.write_holding(a, v) else bytes([fc | 0x80, 0x0B])
                else:
                    frame = with_crc(bytes([1]) + pdu)
                    print(f"[HA WRITE] FC=16 reg={a} cnt={cnt} hex={frame.hex(' ')}", flush=True)
                    if STATE.send_to_ew11(frame):
                        with STATE.lock:
                            for k in range(cnt):
                                STATE.holding[a + k] = struct.unpack(">H", vals[2 * k : 2 * k + 2])[0]
                        schedule_refresh(2.0)
                        resp_pdu = pdu[:5]
                    else:
                        resp_pdu = bytes([fc | 0x80, 0x0B])
            else:
                resp_pdu = bytes([fc | 0x80, 0x01])

            mbap = struct.pack(">HHHB", tx_id, proto_id, len(resp_pdu) + 1, unit_id)
            conn.sendall(mbap + resp_pdu)
    except OSError:
        pass
    finally:
        conn.close()


class StatusHandler(http.server.BaseHTTPRequestHandler):
    """Serve live heat pump JSON summary and accept HTTP Modbus write requests."""

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Return live state JSON summary, /debug snapshot block info, or /probe live Modbus read."""
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        if path == "/debug":
            self._send_json(200, STATE.debug_info())
            return
        if path == "/probe":
            qs = urllib.parse.parse_qs(parsed.query)
            try:
                fc = int(qs.get("fc", ["3"])[0])
                if "addr" not in qs:
                    raise ValueError("Missing required query parameter 'addr'")
                addr = int(qs["addr"][0])
                cnt = int(qs.get("cnt", ["1"])[0])
                timeout = max(0.5, min(8.0, float(qs.get("timeout", ["3.0"])[0])))
                if fc not in (1, 2, 3, 4) or not (0 <= addr <= 65535) or not (1 <= cnt <= 32):
                    raise ValueError("Expected fc in {1,2,3,4}, addr in 0..65535, cnt in 1..32")
            except ValueError as e:
                self._send_json(400, {"ok": False, "error": str(e)})
                return
            res = STATE.probe_read(fc, addr, cnt, timeout=timeout)
            code = 200 if res.get("ok") or "modbus_exception" in res else 503
            self._send_json(code, res)
            return
        self._send_json(200, STATE.summary())

    def do_POST(self):
        """Handle POST /write with JSON payload {"type": "coil"|"holding"|"holding_multi"|"float32", "addr": int, ...}."""
        if self.path.split("?")[0] != "/write":
            self._send_json(400, {"ok": False, "error": "Unsupported path, expected /write"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            req = json.loads(raw.decode("utf-8"))
            if not isinstance(req, dict):
                raise ValueError("JSON body must be an object")
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as e:
            self._send_json(400, {"ok": False, "error": f"Invalid JSON: {e}"})
            return

        wtype = req.get("type")
        addr = req.get("addr")
        value = req.get("value")

        if not isinstance(addr, int) or isinstance(addr, bool) or not (0 <= addr <= 65535):
            self._send_json(400, {"ok": False, "error": "Invalid 'addr' (expected int 0..65535)"})
            return

        if wtype == "coil":
            if not isinstance(value, (bool, int)):
                self._send_json(400, {"ok": False, "error": "Invalid 'value' for coil (expected bool)"})
                return
            val_bool = bool(value)
            print(f"[HTTP WRITE] type=coil addr={addr} val={val_bool}", flush=True)
            if not STATE.write_coil(addr, val_bool):
                self._send_json(503, {"ok": False, "error": "EW11 disconnected"})
                return
            self._send_json(200, {"ok": True, "type": "coil", "addr": addr, "value": val_bool})
            return

        if wtype == "holding":
            if not isinstance(value, int) or isinstance(value, bool):
                self._send_json(400, {"ok": False, "error": "Invalid 'value' for holding (expected int)"})
                return
            print(f"[HTTP WRITE] type=holding addr={addr} val={value}", flush=True)
            if not STATE.write_holding(addr, value):
                self._send_json(503, {"ok": False, "error": "EW11 disconnected"})
                return
            self._send_json(200, {"ok": True, "type": "holding", "addr": addr, "value": value})
            return

        if wtype == "holding_multi":
            values = req.get("values")
            if (
                not isinstance(values, list)
                or not (1 <= len(values) <= 32)
                or addr + len(values) > 65536
                or any(not isinstance(v, int) or isinstance(v, bool) for v in values)
            ):
                self._send_json(
                    400,
                    {"ok": False, "error": "Invalid 'values' for holding_multi (expected list of 1..32 ints)"},
                )
                return
            print(f"[HTTP WRITE] type=holding_multi addr={addr} values={values}", flush=True)
            if not STATE.write_holding_multi(addr, values):
                self._send_json(503, {"ok": False, "error": "EW11 disconnected"})
                return
            self._send_json(
                200, {"ok": True, "type": "holding_multi", "addr": addr, "values": values}
            )
            return

        if wtype == "float32":
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                self._send_json(400, {"ok": False, "error": "Invalid 'value' for float32 (expected number)"})
                return
            val_float = float(value)
            print(f"[HTTP WRITE] type=float32 addr={addr} val={val_float}", flush=True)
            ok, err = STATE.write_float32(addr, val_float)
            if not ok:
                self._send_json(503, {"ok": False, "error": err or "EW11 disconnected"})
                return
            self._send_json(200, {"ok": True, "type": "float32", "addr": addr, "value": val_float})
            return

        self._send_json(
            400,
            {"ok": False, "error": "Invalid 'type' (expected 'coil', 'holding', 'holding_multi', or 'float32')"},
        )

    def log_message(self, fmt, *args):
        return


def serve_tcp(port: int, handler, name: str):
    """Accept incoming TCP connections in daemon threads."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port))
    srv.listen(16)
    print(f"[{name}] Nasluch na :{port}", flush=True)
    while True:
        c, a = srv.accept()
        threading.Thread(target=handler, args=(c, a), daemon=True).start()


if __name__ == "__main__":
    threading.Thread(target=serve_tcp, args=(PROXY_PORT, handle_ew11, "EW11-PROXY"), daemon=True).start()
    threading.Thread(target=serve_tcp, args=(MODBUS_PORT, handle_modbus, "MODBUS-TCP"), daemon=True).start()
    threading.Thread(target=poller_loop, daemon=True).start()
    print(f"[HTTP] Podglad JSON na :{HTTP_PORT}/state", flush=True)
    http.server.ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), StatusHandler).serve_forever()
