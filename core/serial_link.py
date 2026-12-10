"""VitaCAD FASE 3 - transporte de descarregamento.

Requer pyserial (opcional) para porta fisica. Sem pyserial, opera em modo
arquivo/simulador, permitindo testar todo o pipeline offline.
"""
from __future__ import annotations

import time

PROFILES = {
    "LEICA_GSI": {"baud": 19200, "bytesize": 8, "parity": "N", "stopbits": 1,
                  "request": "%R1,0,0:11" + chr(13) + chr(10), "fmt": "GSI"},
    "SOKKIA_SDR": {"baud": 9600, "bytesize": 8, "parity": "N", "stopbits": 1,
                   "request": chr(5), "fmt": "SDR33"},
    "TOPCON_GTS": {"baud": 9600, "bytesize": 7, "parity": "E", "stopbits": 1,
                   "request": "C" + chr(13), "fmt": "GTS7"},
    "NIKON_RAW": {"baud": 9600, "bytesize": 8, "parity": "N", "stopbits": 1,
                  "request": chr(17), "fmt": "NIKON"},
    "GENERIC": {"baud": 9600, "bytesize": 8, "parity": "N", "stopbits": 1,
                "request": "", "fmt": "CSV"},
}


def available():
    try:
        import serial  # noqa: F401
        return True
    except Exception:
        return False


def list_ports():
    try:
        from serial.tools import list_ports as lp
        return [{"device": p.device, "desc": p.description} for p in lp.comports()]
    except Exception:
        return []


class LoopbackLink:
    """Simulador deterministico para testes do pipeline (sem hardware)."""

    def __init__(self, payload=""):
        self.payload = payload
        self.sent = []
        self.opened = False

    def open(self):
        self.opened = True
        return True

    def close(self):
        self.opened = False

    def write(self, data):
        self.sent.append(data)
        return len(data)

    def read_dump(self, idle=0.0):
        return self.payload


class SerialLink:
    def __init__(self, port, profile="GENERIC", baud=None, timeout=2.0):
        self.port = port
        self.profile = PROFILES.get(profile, PROFILES["GENERIC"])
        self.baud = int(baud or self.profile["baud"])
        self.timeout = float(timeout)
        self._ser = None

    def open(self):
        import serial
        par = {"N": serial.PARITY_NONE, "E": serial.PARITY_EVEN,
               "O": serial.PARITY_ODD}[self.profile["parity"]]
        self._ser = serial.Serial(port=self.port, baudrate=self.baud,
                                  bytesize=self.profile["bytesize"], parity=par,
                                  stopbits=self.profile["stopbits"],
                                  timeout=self.timeout)
        return True

    def close(self):
        if self._ser is not None:
            self._ser.close()
            self._ser = None

    def write(self, data):
        if self._ser is None:
            raise RuntimeError("porta fechada")
        if isinstance(data, str):
            data = data.encode("ascii", "replace")
        return self._ser.write(data)

    def request(self):
        req = self.profile["request"]
        if req:
            self.write(req)
        return req

    def read_dump(self, idle=1.5, max_seconds=60.0):
        if self._ser is None:
            raise RuntimeError("porta fechada")
        buf = bytearray()
        t0 = time.monotonic()
        last = t0
        while time.monotonic() - t0 < max_seconds:
            chunk = self._ser.read(4096)
            if chunk:
                buf.extend(chunk)
                last = time.monotonic()
            elif buf and time.monotonic() - last > idle:
                break
        return buf.decode("latin-1", "replace")


def download(port, profile="GENERIC", baud=None, timeout=2.0, link=None):
    """Retorna (texto, formato). `link` permite injecao de simulador em teste."""
    from core import fieldbook
    lnk = link if link is not None else SerialLink(port, profile, baud, timeout)
    prof = PROFILES.get(profile, PROFILES["GENERIC"])
    lnk.open()
    try:
        if hasattr(lnk, "request"):
            lnk.request()
        elif prof["request"]:
            lnk.write(prof["request"])
        text = lnk.read_dump()
    finally:
        lnk.close()
    return text, prof["fmt"]
