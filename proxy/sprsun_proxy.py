"""Transparent Modbus RTU proxy, local Modbus TCP server, and HTTP JSON API for Sunex Nexus Split EVI 14 (EW11)."""

import http.server
import json
import os
import socket
import struct
import threading
import time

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
                    self.last_snapshot_ts = time.time()
                    self.snapshots += 1
                    snap_no = self.snapshots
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
                    "weather_target_co_488": round(self.s16(488) / 10, 1),
                },
                "pressures_bar": {
                    "discharge_193": round(self.s16(193) / 10, 1),
                    "suction_194": round(self.s16(194) / 10, 1),
                },
                "power_plus": {
                    "power_kw_333": round(self.u16(333) / 10, 1),
                    "voltage_v_334": self.u16(334),
                    "current_a_335": round(self.u16(335) / 10, 1),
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
                    "eev2_steps_208": self.u16(208),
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
                    "heater_delay_min_13": self.u16(13),
                    "heater_start_temp_c_14": round(self.s16(14) / 10, 1),
                    "pump_delta_t_c_15": round(self.s16(15) / 10, 1),
                    "auto_switch_temp_297": round(self.s16(297) / 10, 1),
                    "auto_switch_diff_298": round(self.s16(298) / 10, 1),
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
                    "power_40": bool(self.coils.get(40, 0)),
                    "sterilization_109": bool(self.coils.get(109, 0)),
                },
                "binary_states": {
                    "flow_0": bool(self.inputs.get(0, 0)),
                    "compressor_6": bool(self.inputs.get(6, 0)),
                    "crankcase_heater_10": bool(self.inputs.get(10, 0)),
                    "valve_3way_co_11": bool(self.inputs.get(11, 0)),
                },
                "inputs_active": sorted(k for k, v in self.inputs.items() if v),
                "coils_active": sorted(k for k, v in self.coils.items() if v),
            }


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
        """Return live state JSON summary."""
        self._send_json(200, STATE.summary())

    def do_POST(self):
        """Handle POST /write with JSON payload {"type": "coil"|"holding", "addr": int, "value": bool|int}."""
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

        self._send_json(400, {"ok": False, "error": "Invalid 'type' (expected 'coil' or 'holding')"})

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
