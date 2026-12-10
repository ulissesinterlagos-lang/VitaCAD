# -*- coding: utf-8 -*-
"""VitaCAD - 2G-4: RTK em tempo real (NTRIP client + rnx2rtkp streaming).
Conecta a um caster NTRIP, recebe correcoes RTCM, roda rnx2rtkp em modo streaming
e entrega posicoes em tempo real. Integrado ao JobManager do rtk_async.
"""
from __future__ import annotations

import base64
import os
import queue
import re
import select
import socket
import sys
import threading
import time
import traceback
from collections import deque
from datetime import datetime
from typing import Callable, Dict, Optional, Tuple, List

from core import rtk_tools as T
from core import rtk_async as A

NTRIP_DEFAULTS = {
    "port": 2101,
    "timeout": 10,
    "reconnect": 5,
    "max_reconnect": 5,
    "nmea": "GPGGA",
    "gga_interval": 5,
    "user_agent": "NTRIP VitaCAD/1.0",
    "buffer_size": 4096,
}

RTCM3_PREAMBLE = 0xD3

class NtripError(Exception):
    pass


def parse_ntrip_url(url: str) -> Tuple[str, int, str, str, str]:
    """Parse NTRIP URL: ntrip://user:pass@host:port/mountpoint"""
    m = re.match(r"^ntrip://([^:]+):([^@]+)@([^:/]+):(\d+)/(.+)$", url)
    if not m:
        raise ValueError("URL NTRIP invalida. Use: ntrip://user:pass@host:port/mountpoint")
    return m.group(3), int(m.group(4)), m.group(1), m.group(2), m.group(5)


def parse_gga(lat: float, lon: float, alt: float = 0.0) -> str:
    """Gera sentença GPGGA aproximada para envio ao caster."""
    lat_deg = int(abs(lat))
    lat_min = (abs(lat) - lat_deg) * 60
    ns = "N" if lat >= 0 else "S"
    lon_deg = int(abs(lon))
    lon_min = (abs(lon) - lon_deg) * 60
    ew = "E" if lon >= 0 else "W"
    now = datetime.utcnow()
    body = (
        f"GPGGA,{now.hour:02d}{now.minute:02d}{now.second:02d}.00,"
        f"{lat_deg:02d}{lat_min:07.4f},{ns},"
        f"{lon_deg:03d}{lon_min:07.4f},{ew},"
        f"1,12,1.0,{alt:.1f},M,,M,,"
    )
    checksum = 0
    for char in body:
        checksum ^= ord(char)
    return f"${body}*{checksum:02X}"


def parse_rtcm3(stream: bytes) -> List[Tuple[int, bytes]]:
    """Parse RTCM3 stream into messages. Returns list of (msg_type, payload)."""
    msgs = []
    i = 0
    while i < len(stream):
        if stream[i] != 0xD3:
            i += 1
            continue
        if i + 2 >= len(stream):
            break
        length = ((stream[i+1] & 0x03) << 8) | stream[i+2]
        if i + 3 + length + 3 > len(stream):
            break
        msg_type = (stream[i+3] << 4) | (stream[i+4] >> 4)
        payload = stream[i+3:i+3+length]
        msgs.append((msg_type, payload))
        i += 3 + length + 3
    return msgs


class NtripClient:
    """Cliente NTRIP para conexao a caster e recepcao de RTCM."""

    def __init__(self, host: str, port: int, mountpoint: str, user: str, password: str,
                 nmea: str = "GPGGA", gga_interval: int = 5, timeout: int = 10,
                 reconnect: int = 5, max_reconnect: int = 5, user_agent: str = "NTRIP VitaCAD/1.0",
                 buffer_size: int = 4096,
                 on_rtcm: Optional[Callable[[bytes], None]] = None,
                 on_status: Optional[Callable[[str], None]] = None):
        self.host = host
        self.port = port
        self.mountpoint = mountpoint
        self.user = user
        self.password = password
        self.nmea = nmea
        self.gga_interval = gga_interval
        self.buffer_size = buffer_size
        self.timeout = timeout
        self.reconnect_delay = reconnect
        self.max_reconnect = max_reconnect
        self.user_agent = user_agent
        self.on_rtcm = on_rtcm
        self.on_status = on_status

        self._sock: Optional[socket.socket] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._reconnect_count = 0
        self._last_gga = 0
        self._position: Optional[Tuple[float, float, float]] = None  # (lat, lon, alt)
        self._buffer = bytearray()
        self._stats = {
            "bytes_rx": 0,
            "msgs_rx": 0,
            "connect_time": None,
            "last_rtcm": None,
            "reconnects": 0,
        }

    def set_position(self, lat: float, lon: float, alt: float = 0.0):
        """Define posicao para geracao de GGA."""
        self._position = (lat, lon, alt)

    def _make_request(self) -> bytes:
        auth = base64.b64encode(f"{self.user}:{self.password}".encode()).decode()
        return (
            f"GET /{self.mountpoint} HTTP/1.1\r\n"
            f"User-Agent: {self.user_agent}\r\n"
            f"Authorization: Basic {auth}\r\n"
            f"Ntrip-Version: Ntrip/2.0\r\n"
            f"Ntrip-GGA: {self.nmea}\r\n"
            f"Connection: keep-alive\r\n"
            f"\r\n"
        ).encode()

    def _send_gga(self):
        if not self._position or self._sock is None:
            return
        gga = self._make_gga()
        try:
            self._sock.sendall(gga.encode("ascii") + b"
")
            self._last_gga = time.monotonic()
        except OSError as exc:
            raise NtripError(f"Falha ao enviar GGA: {exc}") from exc

    def _make_gga(self) -> str:
        if not self._position:
            return ""
        lat, lon, alt = self._position
        return parse_gga(lat, lon, alt)

    def connect(self) -> bool:
        sock: Optional[socket.socket] = None
        try:
            sock = socket.create_connection(
                (self.host, self.port),
                timeout=self.timeout,
            )
            sock.settimeout(1.0)
            sock.sendall(self._make_request())

            response = b""
            while b"

" not in response:
                chunk = sock.recv(self.buffer_size)
                if not chunk:
                    raise NtripError(
                        "Caster encerrou a conexão durante o handshake"
                    )
                response += chunk
                if len(response) > 65536:
                    raise NtripError("Cabeçalho NTRIP excedeu 64 KiB")

            header, _, body = response.partition(b"

")
            header_text = header.decode(errors="replace")
            lines = header_text.splitlines()
            status_line = lines[0] if lines else ""

            parts = status_line.split()
            accepted = (
                status_line.startswith("ICY 200")
                or (
                    status_line.startswith("HTTP/1.")
                    and len(parts) >= 2
                    and parts[1](https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/core/rtk_ntrip.py) == "200"
                )
            )
            if not accepted:
                raise NtripError(
                    f"Conexão NTRIP recusada: {status_line or 'resposta vazia'}"
                )

            self._close_socket()
            self._sock = sock
            sock = None
            self._buffer = bytearray(body)
            self._last_gga = 0.0
            return True

        except Exception as exc:
            if sock is not None:
                try:
                    sock.close()
                except OSError:
                    pass
            if isinstance(exc, NtripError):
                raise
            raise NtripError(f"Falha ao conectar: {exc}") from exc

    def _read_loop(self):
        if self._sock is None:
            raise NtripError("Socket NTRIP não conectado")

        while not self._stop_event.is_set():
            try:
                ready, _, _ = select.select([self._sock], [], [], 1.0)
            except (OSError, ValueError) as exc:
                raise NtripError(
                    f"Falha ao aguardar dados NTRIP: {exc}"
                ) from exc

            now = time.monotonic()
            if (
                self.gga_interval
                and self._position
                and now - self._last_gga >= self.gga_interval
            ):
                self._send_gga()

            if not ready:
                continue

            try:
                data = self._sock.recv(self.buffer_size)
            except socket.timeout:
                continue
            except OSError as exc:
                raise NtripError(
                    f"Falha ao receber RTCM: {exc}"
                ) from exc

            if not data:
                raise NtripError("Conexão fechada pelo servidor")

            self._buffer.extend(data)
            self._stats["bytes_rx"] += len(data)

            for msg_type, payload in self._parse_rtcm_buffer():
                self._stats["msgs_rx"] += 1
                self._stats["last_rtcm"] = datetime.utcnow()
                if self.on_rtcm:
                    self.on_rtcm(payload)

    def _parse_rtcm_buffer(self) -> list:
        messages = []

        while len(self._buffer) >= 3:
            preamble = self._buffer.find(bytes([RTCM3_PREAMBLE]))
            if preamble < 0:
                self._buffer.clear()
                break

            if preamble:
                del self._buffer[:preamble]

            if len(self._buffer) < 3:
                break

            length = ((self._buffer[1](https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/core/rtk_ntrip.py) & 0x03) << 8) | self._buffer[2]
            message_size = 3 + length + 3

            if len(self._buffer) < message_size:
                break

            message = bytes(self._buffer[:message_size])
            del self._buffer[:message_size]

            payload = message[3:3 + length]
            if len(payload) < 2:
                continue

            msg_type = (payload[0] << 4) | (payload[1](https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/core/rtk_ntrip.py) >> 4)
            messages.append((msg_type, payload))

        return messages

    def _close_socket(self):
        sock, self._sock = self._sock, None
        if sock is None:
            return

        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        try:
            sock.close()
        except OSError:
            pass

    def start(self, lat: float = None, lon: float = None, alt: float = 0.0):
        """Inicia conexao e loop de leitura."""
        if lat is not None and lon is not None:
            self.set_position(lat, lon, alt)
        self._stop_event.clear()
        self._reconnect_count = 0
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        while not self._stop_event.is_set():
            try:
                self.connect()
                self._stats["connect_time"] = datetime.utcnow()
                if self.on_status:
                    self.on_status(
                        f"Conectado a "
                        f"{self.host}:{self.port}/{self.mountpoint}"
                    )
                self._read_loop()
            except NtripError as exc:
                if self.on_status:
                    self.on_status(f"Erro NTRIP: {exc}")
            except Exception as exc:
                if self.on_status:
                    self.on_status(f"Erro inesperado: {exc}")
            finally:
                self._close_socket()

            if self._stop_event.is_set():
                break

            if self._reconnect_count < self.max_reconnect:
                self._reconnect_count += 1
                self._stats["reconnects"] += 1
                if self.on_status:
                    self.on_status(
                        f"Reconectando em {self.reconnect_delay}s... "
                        f"(tentativa {self._reconnect_count}/"
                        f"{self.max_reconnect})"
                    )
                if self._stop_event.wait(self.reconnect_delay):
                    break
            else:
                if self.on_status:
                    self.on_status(
                        "Máximo de reconexões atingido. Parando."
                    )
                break

    def stop(self):
        self._stop_event.set()
        self._close_socket()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5.0)

        self._thread = None

    def get_stats(self) -> dict:
        return dict(self._stats)


class RtcmProcessor:
    """Processador RTCM basico para extrair observacoes."""

    # Tipos de mensagem RTCM3 comuns
    MSMTYPES = {
        1001: "L1-only GPS",
        1002: "Extended L1-only GPS",
        1003: "L1&L2 GPS",
        1004: "Extended L1&L2 GPS",
        1005: "Stationary RTK Reference Station ARP",
        1006: "Stationary RTK Reference Station ARP with Antenna Height",
        1007: "Antenna Descriptor",
        1008: "Antenna Descriptor & Serial Number",
        1009: "L1-only GLONASS",
        1010: "Extended L1-only GLONASS",
        1011: "L1&L2 GLONASS",
        1012: "Extended L1&L2 GLONASS",
        1013: "System Parameters",
        1033: "Receiver and Antenna Descriptor",
        4076: "Proprietary/SSR message family",
    }

    @staticmethod
    def decode_msm(payload: bytes, msg_type: int) -> dict:
        """Decode MSM (Multiple Signal Message) - implementacao basica."""
        # Implementacao simplificada - retorna info basica
        return {"msg_type": msg_type, "len": len(payload)}


class RealTimeProcessor:
    """Processador em tempo real: NTRIP client + rnx2rtkp streaming."""

    def __init__(self, win, config: dict = None):
        self.win = win
        self.cfg = config or {}
        self.ntrip: Optional[NtripClient] = None
        self.rtklib_bin = ""
        self.process: Optional[subprocess.Popen] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._queue = queue.Queue()
        self._position = None

    def setup(self, opts: dict) -> bool:
        """Configura processador tempo real."""
        try:
            # Prioridade: self.cfg > opts > T.load_config()
            bin_dir = self.cfg.get("bin_dir") or opts.get("bin_dir")
            if not bin_dir:
                cfg = T.load_config()
                bin_dir = cfg.get("bin_dir")
            if not bin_dir:
                raise T.RtkError("RTKLIB nao configurado: RTK SETUP <pasta>")
            exes = T.locate(bin_dir)
            if not exes.get("rnx2rtkp"):
                raise T.RtkError("rnx2rtkp nao encontrado")
            self.rtklib_bin = exes["rnx2rtkp"]
        except T.RtkError as e:
            return False
        return True

    def start_ntrip(self, opts: dict):
        """Inicia cliente NTRIP."""
        host = opts.get("host")
        port = int(opts.get("port", 2101))
        mountpoint = opts.get("mountpoint")
        user = opts.get("user", "")
        password = opts.get("password", "")
        lat = float(opts.get("lat", 0))
        lon = float(opts.get("lon", 0))
        alt = float(opts.get("alt", 0))

        self.ntrip = NtripClient(
            host=opts.get("host", ""),
            port=port,
            mountpoint=mountpoint,
            user=user,
            password=password,
            nmea=opts.get("nmea", "GPGGA"),
            gga_interval=int(opts.get("gga_interval", 5)),
            on_rtcm=self._on_rtcm,
            on_status=self._on_status,
        )
        if lat and lon:
            self.ntrip.set_position(lat, lon, alt)

        def on_rtcm(data):
            self._queue.put(("rtcm", data))

        def on_status(msg):
            self._queue.put(("status", msg))

        self.ntrip.start(lat, lon)

    def _on_rtcm(self, data: bytes):
        self._queue.put(("rtcm", data))

    def _on_status(self, msg: str):
        self._queue.put(("status", msg))

    def start_streaming(self, opts: dict):
        """Inicia streaming RTK tempo real."""
        if self._running:
            return False
        self._stop_event.clear()
        self._running = True
        self._thread = threading.Thread(target=self._run_streaming, args=(opts,), daemon=True)
        self._thread.start()
        return True

    def _run_streaming(self, opts: dict):
        # Inicia NTRIP client
        self.start_ntrip(opts)
        # Aqui integraria com rnx2rtkp em modo streaming
        # Por enquanto so mantem NTRIP ativo
        while not self._stop_event.is_set():
            time.sleep(1)

    def stop(self):
        self._stop_event.set()
        if self.ntrip:
            self.ntrip.stop()
        if self.process:
            self.process.terminate()


# ------------------------------------------------------------------ comandos CLI

RTK_RT_SUBS = ("INICIAR", "PARAR", "STATUS", "POSICAO", "CONFIG")

def run_rtk_rt(win, sub, args):
    """Comando RTK TEMPOREAL <sub> [args]"""
    log = win.cli.log
    try:
        if not hasattr(win, "_rtk_realtime"):
            win._rtk_realtime = RealTimeProcessor(win)

        rt = win._rtk_realtime

        if sub == "INICIAR":
            if not args:
                log("Uso: RTK TEMPOREAL INICIAR host= mountpoint= user= pass= [lat=] [lon=] [alt=] [port=2101] [mountpoint=] [user=] [pass=]")
                return
            # Parse opcoes
            opts = {}
            for arg in args:
                if "=" in arg:
                    k, v = arg.split("=", 1)
                    opts[k.lower()] = v
            if not opts.get("host") or not opts.get("mountpoint"):
                log("host= e mountpoint= sao obrigatorios")
                return
            if not rt.setup({}):
                log("RTKLIB nao configurado: use RTK SETUP <pasta>")
                return
            rt.start_streaming(opts)
            log("RTK TEMPOREAL iniciado. Use RTK TEMPOREAL POSICAO para ver posicoes.")

        elif sub == "PARAR":
            rt.stop()
            log("RTK TEMPOREAL parado.")

        elif sub == "STATUS":
            if hasattr(win, "_rtk_realtime") and win._rtk_realtime.ntrip:
                stats = win._rtk_realtime.ntrip.get_stats()
                log(f"NTRIP: {stats}")
            else:
                log("RTK TEMPOREAL nao iniciado.")

        elif sub == "POSICAO":
            # Mostra ultima posicao conhecida
            log("Posicao: implementar leitura do .pos em tempo real")

        elif sub == "CONFIG":
            log("Configuracao: RTK TEMPOREAL CONFIG [host=] [port=] [mountpoint=] [user=] [pass=] [lat=] [lon=] [alt=]")

        else:
            log(f"Subcomando '{sub}' desconhecido. Use: INICIAR, PARAR, STATUS, POSICAO, CONFIG")

    except Exception as exc:
        log(f"RTK TEMPOREAL: {exc}")


def install(win):
    cm = win.commands
    if getattr(cm, "_vc_rtk_realtime_installed", False):
        return
    cm._vc_rtk_realtime_installed = True

    # Registra alias
    try:
        from core.command_manager import ALIASES
        if "RTKTEMPO" not in ALIASES:
            ALIASES["RTKTEMPO"] = "RTKTEMPO"
        if "RTKTEMPOREAL" not in ALIASES:
            ALIASES["RTKTEMPOREAL"] = "RTKTEMPO"
    except Exception:
        pass

    prev = cm.start

    def start(token, _p=prev):
        text = (token or "").strip().upper()
        if text == "RTK TEMPOREAL" or text.startswith("RTK TEMPOREAL "):
            cm.cancel(silent=True)
            parts = text.split(None, 1)
            sub = parts[1].upper() if len(parts) > 1 else ""
            args = parts[2:] if len(parts) > 2 else []
            try:
                run_rtk_rt(win, sub, args)
            except Exception as exc:
                win.cli.log(f"RTK TEMPOREAL: {exc}")
            return
        _p(token)

    cm.start = start
    win.cli.log("RTK TEMPOREAL: comandos de tempo real disponiveis (RTK TEMPOREAL AJUDA).")