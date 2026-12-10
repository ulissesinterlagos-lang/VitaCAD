import base64
import re
from unittest.mock import patch

from core.rtk_ntrip import NtripClient, parse_gga, parse_rtcm3


def make_client(**overrides):
    params = {
        "host": "caster.example.org",
        "port": 2101,
        "mountpoint": "BASE01",
        "user": "usuario",
        "password": "segredo",
    }
    params.update(overrides)
    return NtripClient(**params)


def make_rtcm_frame(msg_type: int, body: bytes = b"") -> bytes:
    payload = bytes([
        (msg_type >> 4) & 0xFF,
        (msg_type & 0x0F) << 4,
    ]) + body
    length = len(payload)
    header = bytes([
        0xD3,
        (length >> 8) & 0x03,
        length & 0xFF,
    ])
    # O parser desta etapa enquadra a mensagem. A validação CRC-24Q
    # deverá ser acrescentada em um bloco posterior.
    return header + payload + b"\x00\x00\x00"


def nmea_checksum(sentence: str) -> int:
    body = sentence[1:sentence.index("*")]
    checksum = 0
    for char in body:
        checksum ^= ord(char)
    return checksum


def test_request_uses_basic_authentication():
    client = make_client()
    request = client._make_request().decode("ascii")
    expected = base64.b64encode(b"usuario:segredo").decode("ascii")

    assert "GET /BASE01 HTTP/1.1\r\n" in request
    assert f"Authorization: Basic {expected}\r\n" in request
    assert "Connection: keep-alive\r\n" in request


def test_parse_gga_has_valid_checksum():
    sentence = parse_gga(-23.55052, -46.633308, 760.2)

    match = re.fullmatch(r"\$(.+)\*([0-9A-F]{2})", sentence)
    assert match is not None
    assert int(match.group(2), 16) == nmea_checksum(sentence)
    assert ",S," in sentence
    assert ",W," in sentence


def test_parse_rtcm3_reads_message_type_above_255():
    frame = make_rtcm_frame(1077, b"\x01\x02")

    messages = parse_rtcm3(frame)

    assert len(messages) == 1
    assert messages[0][0] == 1077
    assert messages[0][1](https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/core/rtk_ntrip.py)[:2] == bytes([0x43, 0x50])


def test_buffer_parser_preserves_incomplete_frame():
    client = make_client()
    frame = make_rtcm_frame(1077, b"\x01\x02\x03")

    client._buffer.extend(frame[:5])
    assert client._parse_rtcm_buffer() == []
    assert bytes(client._buffer) == frame[:5]

    client._buffer.extend(frame[5:])
    messages = client._parse_rtcm_buffer()

    assert len(messages) == 1
    assert messages[0][0] == 1077
    assert client._buffer == bytearray()


def test_buffer_parser_discards_noise_before_preamble():
    client = make_client()
    frame = make_rtcm_frame(1005, b"\xAA")

    client._buffer.extend(b"noise" + frame)
    messages = client._parse_rtcm_buffer()

    assert [item[0] for item in messages] == [1005]
    assert client._buffer == bytearray()


def test_send_gga_uses_connected_socket():
    class FakeSocket:
        def __init__(self):
            self.data = []

        def sendall(self, data):
            self.data.append(data)

    client = make_client()
    fake_socket = FakeSocket()
    client._sock = fake_socket
    client.set_position(-23.55052, -46.633308, 760.2)

    client._send_gga()

    assert len(fake_socket.data) == 1
    assert fake_socket.data[0].startswith(b"$GPGGA,")
    assert fake_socket.data[0].endswith(b"\r\n")
    assert client._last_gga > 0


def test_connect_reads_header_and_preserves_initial_rtcm():
    frame = make_rtcm_frame(1005, b"\xAA")

    class FakeSocket:
        def __init__(self):
            self.responses = [
                b"ICY 200 OK\r\nServer: test\r\n\r\n" + frame,
            ]
            self.sent = []
            self.closed = False

        def settimeout(self, value):
            self.timeout = value

        def sendall(self, data):
            self.sent.append(data)

        def recv(self, size):
            return self.responses.pop(0) if self.responses else b""

        def shutdown(self, how):
            pass

        def close(self):
            self.closed = True

    fake_socket = FakeSocket()
    client = make_client()

    with patch("core.rtk_ntrip.socket.create_connection", return_value=fake_socket):
        assert client.connect() is True

    assert client._sock is fake_socket
    assert bytes(client._buffer) == frame
    assert fake_socket.sent
