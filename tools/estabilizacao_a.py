#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VitaCAD - Automatizador do Bloco de Estabilização A.

Uso recomendado:

    python tools/estabilizacao_a.py --apply --clean-index --full-tests

Simulação sem alterações:

    python tools/estabilizacao_a.py

Aplicação sem remover artefatos do índice:

    python tools/estabilizacao_a.py --apply --full-tests

O script:
- não executa push;
- não executa merge;
- não apaga arquivos locais durante a limpeza do índice;
- cria backup dos arquivos modificados;
- interrompe a correção RTK se o arquivo não corresponder à versão esperada.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence


BRANCH_NAME = "estabilizacao-a"
TAG_NAME = "pre-estabilizacao-a"
REPORT_NAME = "relatorio_estabilizacao_a.md"

EXPECTED_FILES = (
    "main.py",
    "core/rtk_ntrip.py",
    "requirements.txt",
)

ARTIFACT_PATTERNS = (
    re.compile(r"(^|/)aplicar_.*\.py$", re.IGNORECASE),
    re.compile(r"(^|/)fix_install\d*\.py$", re.IGNORECASE),
    re.compile(r"\.bak(?:\..*)?$", re.IGNORECASE),
    re.compile(r"\.orig$", re.IGNORECASE),
    re.compile(r"\.rej$", re.IGNORECASE),
    re.compile(r"\.log$", re.IGNORECASE),
    re.compile(r"\.zip$", re.IGNORECASE),
    re.compile(r"(^|/)pytest_.*\.txt$", re.IGNORECASE),
    re.compile(r"^(obra|teste|teste2)\.gpkg$", re.IGNORECASE),
)

PROTECTED_PREFIXES = (
    "tests/fixtures/",
    "ui/resources/",
    "docs/assets/",
)


GITIGNORE_CONTENT = r"""
# Python
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
.coverage.*
htmlcov/
coverage.xml
.pytype/
.hypothesis/

# Ambientes virtuais
.venv/
venv/
env/
ENV/

# Empacotamento
build/
dist/
site/
*.egg-info/
.eggs/
*.egg
pip-wheel-metadata/

# IDE e sistema operacional
.vscode/
.idea/
*.code-workspace
.DS_Store
Thumbs.db
desktop.ini
*.swp
*.swo
*~

# Segredos e configurações locais
.env
.env.*
!.env.example
*.pem
*.key
*.p12
*.pfx

# Logs e resultados locais
*.log
pytest_*.txt
test-results/
reports/generated/
logs/
.stabilization_backups/
relatorio_estabilizacao_a.md
inventario_antes_estabilizacao_a.txt
candidatos_remocao_estabilizacao_a.txt

# Backups e conflitos
*.bak
*.bak.*
*.orig
*.rej
*.tmp
*.temp

# Pacotes e entregas
*.zip
*.7z
*.rar
*.tar
*.tar.gz

# Modelos locais de IA
*.gguf
*.ggml
models/local/

# Saídas CAD/GIS geradas
*.dxf
*.dwg
*.gpkg
*.shp
*.shx
*.dbf
*.prj
*.qmd
*.qgz
*.qgs
*.tif
*.tiff
*.geotiff
*.las
*.laz

# Imagens e relatórios gerados
*.png
*.jpg
*.jpeg
*.webp
*.pdf

# GNSS/RTK gerado ou baixado
*.obs
*.nav
*.rnx
*.rtcm
*.pos
*.ubx

# Binários externos e temporários
bin/local/
vendor/local/
tmp/
temp/

# Dados locais conhecidos
obra.gpkg
teste.gpkg
teste2.gpkg
rel.csv

# Preservar fixtures versionadas
!tests/fixtures/**/*.dxf
!tests/fixtures/**/*.gpkg
!tests/fixtures/**/*.shp
!tests/fixtures/**/*.shx
!tests/fixtures/**/*.dbf
!tests/fixtures/**/*.prj
!tests/fixtures/**/*.png
!tests/fixtures/**/*.jpg
!tests/fixtures/**/*.pdf
!tests/fixtures/**/*.pos
!tests/fixtures/**/*.rtcm

# Preservar recursos oficiais
!ui/resources/**/*.png
!ui/resources/**/*.jpg
!ui/resources/**/*.jpeg
!ui/resources/**/*.webp
!docs/assets/**/*.png
!docs/assets/**/*.jpg
!docs/assets/**/*.jpeg
""".lstrip()


REQUIREMENTS_MINIMAL = """\
PySide6>=6.6
"""


REQUIREMENTS_OPTIONAL = """\
# Porta serial/USB para estação total e receptores GNSS.
pyserial>=3.5

# Imagens de fundo, raster e processamento matricial.
Pillow>=10.0
numpy>=1.24
"""


REQUIREMENTS_ASSISTANT = """\
# Inferência local com modelos GGUF.
# Sem esta dependência, o assistente deve continuar usando o motor de regras.
llama-cpp-python>=0.2.70
"""


REQUIREMENTS_DEV = """\
-r requirements.txt
-r requirements-optional.txt

pytest>=8.0
pytest-cov>=5.0
pytest-timeout>=2.3
ruff>=0.8
"""


REQUIREMENTS_ALL = """\
-r requirements.txt
-r requirements-optional.txt
-r requirements-assistant.txt
"""


NTRIP_TESTS = r'''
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
'''.lstrip()


@dataclass
class StepResult:
    name: str
    status: str
    details: str = ""


@dataclass
class Context:
    root: Path
    apply: bool
    clean_index: bool
    full_tests: bool
    run_ruff: bool
    create_commits: bool
    allow_dirty: bool
    backup_dir: Path | None = None
    results: list[StepResult] = field(default_factory=list)
    candidates: list[str] = field(default_factory=list)

    def record(self, name: str, status: str, details: str = "") -> None:
        self.results.append(StepResult(name, status, details))
        marker = {
            "OK": "[OK]",
            "SIMULAÇÃO": "[SIMULAÇÃO]",
            "IGNORADO": "[IGNORADO]",
            "AVISO": "[AVISO]",
            "ERRO": "[ERRO]",
        }.get(status, f"[{status}]")
        print(f"{marker} {name}")
        if details:
            print(textwrap.indent(details.strip(), "    "))


def run(
    args: Sequence[str],
    *,
    cwd: Path,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    command = [str(arg) for arg in args]
    result = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=capture,
        check=False,
    )
    if check and result.returncode != 0:
        output = "\n".join(
            value.strip()
            for value in (result.stdout, result.stderr)
            if value and value.strip()
        )
        raise RuntimeError(
            f"Comando falhou ({result.returncode}): {' '.join(command)}"
            + (f"\n{output}" if output else "")
        )
    return result


def git(ctx: Context, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run(("git", *args), cwd=ctx.root, check=check)


def has_expected_files(path: Path) -> bool:
    return all((path / relative).is_file() for relative in EXPECTED_FILES)


def detect_repo_root(start: Path) -> Path:
    start = start.resolve()

    candidates = [start]
    candidates.extend(start.parents)

    for candidate in candidates:
        if has_expected_files(candidate):
            return candidate

    result = subprocess.run(
        ("git", "rev-parse", "--show-toplevel"),
        cwd=start,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(stderr or "git rev-parse falhou")

    raw = result.stdout.strip()
    decoded = raw.decode("utf-8", errors="replace")
    root = Path(decoded).resolve()

    if not root.exists():
        fallback = raw.decode("mbcs", errors="replace")
        fallback_root = Path(fallback).resolve()
        if fallback_root.exists():
            root = fallback_root

    return root


def ensure_expected_repository(ctx: Context) -> None:
    missing = [
        relative
        for relative in EXPECTED_FILES
        if not (ctx.root / relative).is_file()
    ]
    if missing:
        raise RuntimeError(
            "A pasta não parece ser a raiz do VitaCAD. "
            f"Arquivos ausentes: {', '.join(missing)}"
        )
    ctx.record("Validar raiz do VitaCAD", "OK", str(ctx.root))


def ensure_git_available(ctx: Context) -> None:
    result = run(("git", "--version"), cwd=ctx.root)
    ctx.record("Validar instalação do Git", "OK", result.stdout.strip())


def current_branch(ctx: Context) -> str:
    result = git(ctx, "branch", "--show-current")
    return result.stdout.strip()


def working_tree_changes(ctx: Context) -> list[str]:
    result = git(ctx, "status", "--porcelain")
    return [line for line in result.stdout.splitlines() if line.strip()]


def ensure_working_tree_policy(ctx: Context) -> None:
    changes = working_tree_changes(ctx)
    if not changes:
        ctx.record("Validar árvore de trabalho", "OK", "Nenhuma alteração pendente.")
        return

    preview = "\n".join(changes[:20])
    if len(changes) > 20:
        preview += f"\n... e mais {len(changes) - 20} alteração(ões)."

    if not ctx.allow_dirty:
        raise RuntimeError(
            "A árvore de trabalho contém alterações. Faça commit ou stash antes "
            "de executar, ou use --allow-dirty assumindo o risco.\n" + preview
        )

    ctx.record(
        "Validar árvore de trabalho",
        "AVISO",
        "Execução autorizada com alterações preexistentes:\n" + preview,
    )


def ensure_branch_and_tag(ctx: Context) -> None:
    branch = current_branch(ctx)

    if not ctx.apply:
        ctx.record(
            "Preparar branch e tag",
            "SIMULAÇÃO",
            f"Branch atual: {branch or '(detached)'}\n"
            f"Seriam preparados: {BRANCH_NAME} e {TAG_NAME}.",
        )
        return

    branches = git(ctx, "branch", "--format=%(refname:short)").stdout.splitlines()

    if branch != BRANCH_NAME:
        if BRANCH_NAME in branches:
            git(ctx, "switch", BRANCH_NAME)
        else:
            git(ctx, "switch", "-c", BRANCH_NAME)

    tag_exists = (
        git(ctx, "rev-parse", "-q", "--verify", f"refs/tags/{TAG_NAME}", check=False)
        .returncode
        == 0
    )
    if not tag_exists:
        git(ctx, "tag", TAG_NAME)

    ctx.record(
        "Preparar branch e tag",
        "OK",
        f"Branch: {BRANCH_NAME}\nTag local: {TAG_NAME}",
    )


def create_backup(ctx: Context) -> None:
    timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = ctx.root / ".stabilization_backups" / timestamp
    ctx.backup_dir = backup_dir

    files = (
        ".gitignore",
        "requirements.txt",
        "requirements-optional.txt",
        "requirements-assistant.txt",
        "requirements-dev.txt",
        "requirements-all.txt",
        "core/rtk_ntrip.py",
        "tests/test_rtk_ntrip_stabilization.py",
    )

    if not ctx.apply:
        ctx.record(
            "Criar backup",
            "SIMULAÇÃO",
            f"O backup seria criado em {backup_dir.relative_to(ctx.root)}.",
        )
        return

    backup_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, str] = {}

    for relative in files:
        source = ctx.root / relative
        if not source.exists():
            manifest[relative] = "ausente antes da estabilização"
            continue

        destination = backup_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        manifest[relative] = str(destination.relative_to(ctx.root))

    (backup_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    ctx.record(
        "Criar backup",
        "OK",
        str(backup_dir.relative_to(ctx.root)),
    )


def write_if_changed(ctx: Context, relative: str, content: str) -> bool:
    path = ctx.root / relative
    existing = path.read_text(encoding="utf-8") if path.exists() else None

    normalized = content.replace("\r\n", "\n")
    if existing is not None and existing.replace("\r\n", "\n") == normalized:
        return False

    if ctx.apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(normalized, encoding="utf-8", newline="\n")

    return True


def update_configuration_files(ctx: Context) -> None:
    files = {
        ".gitignore": GITIGNORE_CONTENT,
        "requirements.txt": REQUIREMENTS_MINIMAL,
        "requirements-optional.txt": REQUIREMENTS_OPTIONAL,
        "requirements-assistant.txt": REQUIREMENTS_ASSISTANT,
        "requirements-dev.txt": REQUIREMENTS_DEV,
        "requirements-all.txt": REQUIREMENTS_ALL,
    }

    changed = [
        relative
        for relative, content in files.items()
        if write_if_changed(ctx, relative, content)
    ]

    status = "OK" if ctx.apply else "SIMULAÇÃO"
    details = (
        "Arquivos alterados/criados:\n" + "\n".join(f"- {item}" for item in changed)
        if changed
        else "Os arquivos já possuem o conteúdo esperado."
    )
    ctx.record("Atualizar configuração e dependências", status, details)


def tracked_files(ctx: Context) -> list[str]:
    result = git(ctx, "ls-files", "-z")
    return [item for item in result.stdout.split("\0") if item]


def is_cleanup_candidate(relative: str) -> bool:
    normalized = relative.replace("\\", "/")
    if normalized.startswith(PROTECTED_PREFIXES):
        return False
    return any(pattern.search(normalized) for pattern in ARTIFACT_PATTERNS)


def inventory_artifacts(ctx: Context) -> None:
    inventory = tracked_files(ctx)
    candidates = sorted(
        relative for relative in inventory if is_cleanup_candidate(relative)
    )
    ctx.candidates = candidates

    inventory_file = ctx.root / "inventario_antes_estabilizacao_a.txt"
    candidates_file = ctx.root / "candidatos_remocao_estabilizacao_a.txt"

    if ctx.apply:
        inventory_file.write_text(
            "\n".join(inventory) + ("\n" if inventory else ""),
            encoding="utf-8",
        )
        candidates_file.write_text(
            "\n".join(candidates) + ("\n" if candidates else ""),
            encoding="utf-8",
        )

    details = f"{len(inventory)} arquivo(s) rastreado(s).\n"
    details += f"{len(candidates)} candidato(s) à remoção do índice."

    if candidates:
        details += "\n\nCandidatos:\n"
        details += "\n".join(f"- {item}" for item in candidates[:100])
        if len(candidates) > 100:
            details += f"\n- ... e mais {len(candidates) - 100}"

    ctx.record(
        "Inventariar artefatos operacionais",
        "OK" if ctx.apply else "SIMULAÇÃO",
        details,
    )


def clean_git_index(ctx: Context) -> None:
    if not ctx.clean_index:
        ctx.record(
            "Remover artefatos do índice",
            "IGNORADO",
            "Use --clean-index para autorizar git rm --cached.",
        )
        return

    if not ctx.candidates:
        ctx.record(
            "Remover artefatos do índice",
            "OK",
            "Nenhum candidato encontrado.",
        )
        return

    if not ctx.apply:
        ctx.record(
            "Remover artefatos do índice",
            "SIMULAÇÃO",
            f"{len(ctx.candidates)} arquivo(s) seriam removidos somente do índice.",
        )
        return

    failures: list[str] = []
    for relative in ctx.candidates:
        result = git(
            ctx,
            "rm",
            "--cached",
            "--ignore-unmatch",
            "--",
            relative,
            check=False,
        )
        if result.returncode != 0:
            failures.append(
                f"{relative}: {(result.stderr or result.stdout).strip()}"
            )

    if failures:
        raise RuntimeError(
            "Falha ao remover alguns artefatos do índice:\n"
            + "\n".join(failures)
        )

    ctx.record(
        "Remover artefatos do índice",
        "OK",
        f"{len(ctx.candidates)} arquivo(s) retirados do índice. "
        "As cópias locais foram preservadas.",
    )


def replace_exact(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(
            f"Correção RTK interrompida em '{label}': "
            f"esperada 1 ocorrência, encontradas {count}."
        )
    return text.replace(old, new, 1)


def replace_regex(
    text: str,
    pattern: str,
    replacement: str,
    label: str,
    *,
    flags: int = 0,
) -> str:
    updated, count = re.subn(pattern, replacement, text, count=1, flags=flags)
    if count != 1:
        raise RuntimeError(
            f"Correção RTK interrompida em '{label}': "
            f"esperada 1 correspondência, encontradas {count}."
        )
    return updated


def stabilize_ntrip_source(source: str) -> str:
    if (
        "Authorization: Basic {auth}" in source
        and "def _close_socket(self):" in source
        and "self.buffer_size = buffer_size" in source
    ):
        return source

    source = replace_regex(
        source,
        r'''def parse_gga\(lat: float, lon: float, alt: float = 0\.0\) -> str:\n.*?(?=\ndef parse_rtcm3)''',
        '''def parse_gga(lat: float, lon: float, alt: float = 0.0) -> str:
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

''',
        "parse_gga",
        flags=re.DOTALL,
    )

    source = replace_exact(
        source,
        'msg_type = ((stream[i+3] << 4) & 0xF0) | (stream[i+4] >> 4)',
        'msg_type = (stream[i+3] << 4) | (stream[i+4] >> 4)',
        "tipo RTCM em parse_rtcm3",
    )

    source = replace_exact(
        source,
        'reconnect: int = 5, max_reconnect: int = 5, user_agent: str = "NTRIP VitaCAD/1.0",\n'
        '                 on_rtcm: Optional[Callable[[bytes], None]] = None,',
        'reconnect: int = 5, max_reconnect: int = 5, user_agent: str = "NTRIP VitaCAD/1.0",\n'
        '                 buffer_size: int = 4096,\n'
        '                 on_rtcm: Optional[Callable[[bytes], None]] = None,',
        "parâmetro buffer_size",
    )

    source = replace_exact(
        source,
        "        self.gga_interval = gga_interval\n"
        "        self.timeout = timeout",
        "        self.gga_interval = gga_interval\n"
        "        self.buffer_size = buffer_size\n"
        "        self.timeout = timeout",
        "atributo buffer_size",
    )

    source = replace_exact(
        source,
        'f"Authorization: Basic {self.auth}\\r\\n"',
        'f"Authorization: Basic {auth}\\r\\n"',
        "autenticação Basic",
    )

    source = replace_exact(
        source,
        'f"Connection: close\\r\\n"',
        'f"Connection: keep-alive\\r\\n"',
        "cabeçalho keep-alive",
    )

    source = replace_regex(
        source,
        r'''    def _send_gga\(self, sock: socket\.socket\):.*?(?=    def start\()''',
        '''    def _send_gga(self):
        if not self._position or self._sock is None:
            return
        gga = self._make_gga()
        try:
            self._sock.sendall(gga.encode("ascii") + b"\\r\\n")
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
            while b"\\r\\n\\r\\n" not in response:
                chunk = sock.recv(self.buffer_size)
                if not chunk:
                    raise NtripError(
                        "Caster encerrou a conexão durante o handshake"
                    )
                response += chunk
                if len(response) > 65536:
                    raise NtripError("Cabeçalho NTRIP excedeu 64 KiB")

            header, _, body = response.partition(b"\\r\\n\\r\\n")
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

''',
        "métodos NTRIP de conexão e parsing",
        flags=re.DOTALL,
    )

    source = replace_regex(
        source,
        r'''    def _run\(self\):.*?(?=    def get_stats\()''',
        '''    def _run(self):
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

''',
        "reconexão e encerramento NTRIP",
        flags=re.DOTALL,
    )

    old_mapping = '''        1007: "Antenna Descriptor",
        1008: "Antenna Descriptor & Serial Number",
        1009: "L1-only GLONASS",
        1007: "Extended L1-only GLONASS",
        1009: "L1&L2 GLONASS",
        1010: "Extended L1&L2 GLONASS",
        1011: "L1-only SBAS",
        1012: "Extended L1-only SBAS",
        1013: "System Parameters",
        1033: "Receiver and Antenna Descriptor",
        4076_0: "Reference Station Parameters (Trimble)",'''

    new_mapping = '''        1007: "Antenna Descriptor",
        1008: "Antenna Descriptor & Serial Number",
        1009: "L1-only GLONASS",
        1010: "Extended L1-only GLONASS",
        1011: "L1&L2 GLONASS",
        1012: "Extended L1&L2 GLONASS",
        1013: "System Parameters",
        1033: "Receiver and Antenna Descriptor",
        4076: "Proprietary/SSR message family",'''

    source = replace_exact(
        source,
        old_mapping,
        new_mapping,
        "mapeamento de tipos RTCM",
    )

    forbidden = (
        "self.auth",
        "self._gga_interval",
        "self._reconnect()",
        "def _send_gga(self, sock:",
    )
    remaining = [item for item in forbidden if item in source]
    if remaining:
        raise RuntimeError(
            "A correção RTK terminou com referências antigas: "
            + ", ".join(remaining)
        )

    if source.count("    def _send_gga(") != 1:
        raise RuntimeError(
            "A correção RTK não resultou em exatamente um método _send_gga."
        )

    return source


def update_ntrip(ctx: Context) -> None:
    path = ctx.root / "core" / "rtk_ntrip.py"
    original = path.read_text(encoding="utf-8")
    updated = stabilize_ntrip_source(original)

    if updated == original:
        ctx.record(
            "Corrigir cliente NTRIP",
            "OK",
            "O arquivo já contém a estabilização esperada.",
        )
        return

    if ctx.apply:
        path.write_text(updated, encoding="utf-8", newline="\n")

    ctx.record(
        "Corrigir cliente NTRIP",
        "OK" if ctx.apply else "SIMULAÇÃO",
        "Correções de autenticação, socket, GGA, RTCM e reconexão.",
    )


def create_tests(ctx: Context) -> None:
    changed = write_if_changed(
        ctx,
        "tests/test_rtk_ntrip_stabilization.py",
        NTRIP_TESTS,
    )
    ctx.record(
        "Criar testes de estabilização NTRIP",
        "OK" if ctx.apply else "SIMULAÇÃO",
        (
            "Arquivo criado/atualizado."
            if changed
            else "O arquivo já possui o conteúdo esperado."
        ),
    )


def validate_python_syntax(ctx: Context) -> None:
    if not ctx.apply:
        ctx.record(
            "Validar sintaxe Python",
            "IGNORADO",
            "A validação ocorre depois da aplicação.",
        )
        return

    targets = [
        target
        for target in ("core", "model", "adapters", "ui", "tests")
        if (ctx.root / target).exists()
    ]
    result = run(
        (sys.executable, "-m", "compileall", "-q", *targets),
        cwd=ctx.root,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "Falha na validação de sintaxe:\n"
            + (result.stdout or "")
            + (result.stderr or "")
        )

    ctx.record("Validar sintaxe Python", "OK")


def module_available(module_name: str) -> bool:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import importlib.util, sys; "
                f"sys.exit(0 if importlib.util.find_spec({module_name!r}) else 1)"
            ),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def run_specific_tests(ctx: Context) -> None:
    if not ctx.apply:
        ctx.record(
            "Executar testes NTRIP",
            "IGNORADO",
            "Os testes ocorrem depois da aplicação.",
        )
        return

    if not module_available("pytest"):
        ctx.record(
            "Executar testes NTRIP",
            "AVISO",
            "pytest não está instalado. Execute: "
            "python -m pip install -r requirements-dev.txt",
        )
        return

    result = run(
        (
            sys.executable,
            "-m",
            "pytest",
            "tests/test_rtk_ntrip_stabilization.py",
            "-q",
        ),
        cwd=ctx.root,
        check=False,
    )

    output = ((result.stdout or "") + (result.stderr or "")).strip()
    if result.returncode != 0:
        raise RuntimeError("Os testes NTRIP falharam:\n" + output)

    ctx.record("Executar testes NTRIP", "OK", output)


def run_full_test_suite(ctx: Context) -> None:
    if not ctx.full_tests:
        ctx.record(
            "Executar suíte completa",
            "IGNORADO",
            "Use --full-tests para executar toda a suíte.",
        )
        return

    if not ctx.apply:
        ctx.record(
            "Executar suíte completa",
            "IGNORADO",
            "A suíte ocorre depois da aplicação.",
        )
        return

    if not module_available("pytest"):
        ctx.record(
            "Executar suíte completa",
            "AVISO",
            "pytest não está instalado.",
        )
        return

    result = run(
        (sys.executable, "-m", "pytest", "-q"),
        cwd=ctx.root,
        check=False,
    )
    output = ((result.stdout or "") + (result.stderr or "")).strip()

    if result.returncode != 0:
        raise RuntimeError("A suíte completa apresentou falha:\n" + output)

    ctx.record("Executar suíte completa", "OK", output)


def run_ruff_check(ctx: Context) -> None:
    if not ctx.run_ruff:
        ctx.record(
            "Executar Ruff",
            "IGNORADO",
            "Use --ruff para executar a análise estática.",
        )
        return

    if not ctx.apply:
        ctx.record(
            "Executar Ruff",
            "IGNORADO",
            "A análise ocorre depois da aplicação.",
        )
        return

    if not module_available("ruff"):
        ctx.record(
            "Executar Ruff",
            "AVISO",
            "ruff não está instalado.",
        )
        return

    result = run(
        (
            sys.executable,
            "-m",
            "ruff",
            "check",
            "core/rtk_ntrip.py",
            "tests/test_rtk_ntrip_stabilization.py",
        ),
        cwd=ctx.root,
        check=False,
    )
    output = ((result.stdout or "") + (result.stderr or "")).strip()

    if result.returncode != 0:
        ctx.record(
            "Executar Ruff",
            "AVISO",
            output or "Ruff encontrou ocorrências.",
        )
        return

    ctx.record("Executar Ruff", "OK", output)


def create_commits(ctx: Context) -> None:
    if not ctx.create_commits:
        ctx.record(
            "Criar commits",
            "IGNORADO",
            "Use --commit para criar commits locais automaticamente.",
        )
        return

    if not ctx.apply:
        ctx.record(
            "Criar commits",
            "IGNORADO",
            "Commits não são criados em modo de simulação.",
        )
        return

    groups = [
        (
            "chore: amplia regras para artefatos locais",
            [".gitignore"],
        ),
        (
            "build: organiza dependencias por ambiente",
            [
                "requirements.txt",
                "requirements-optional.txt",
                "requirements-assistant.txt",
                "requirements-dev.txt",
                "requirements-all.txt",
            ],
        ),
        (
            "fix: estabiliza cliente NTRIP e parser RTCM",
            [
                "core/rtk_ntrip.py",
                "tests/test_rtk_ntrip_stabilization.py",
            ],
        ),
    ]

    created: list[str] = []

    for message, paths in groups:
        existing = [path for path in paths if (ctx.root / path).exists()]
        if not existing:
            continue

        git(ctx, "add", "--", *existing)
        staged = git(ctx, "diff", "--cached", "--quiet", check=False)
        if staged.returncode == 0:
            continue

        git(ctx, "commit", "-m", message)
        created.append(message)

    if ctx.clean_index:
        remaining = git(ctx, "status", "--porcelain").stdout.splitlines()
        deleted = [
            line[3:]
            for line in remaining
            if len(line) > 3 and line[:2].strip() == "D"
        ]
        if deleted:
            git(ctx, "add", "-u")
            staged = git(ctx, "diff", "--cached", "--quiet", check=False)
            if staged.returncode != 0:
                message = "chore: remove artefatos operacionais do indice"
                git(ctx, "commit", "-m", message)
                created.append(message)

    ctx.record(
        "Criar commits",
        "OK",
        (
            "\n".join(f"- {message}" for message in created)
            if created
            else "Nenhum commit novo foi necessário."
        ),
    )


def build_report(ctx: Context, error: str | None = None) -> str:
    now = dt.datetime.now().astimezone()
    lines = [
        "# Relatório do Bloco de Estabilização A",
        "",
        f"- Data: {now.isoformat(timespec='seconds')}",
        f"- Repositório: `{ctx.root}`",
        f"- Modo: `{'aplicação' if ctx.apply else 'simulação'}`",
        f"- Branch planejada: `{BRANCH_NAME}`",
        f"- Limpeza do índice: `{'sim' if ctx.clean_index else 'não'}`",
        f"- Suíte completa: `{'sim' if ctx.full_tests else 'não'}`",
        "",
        "## Etapas",
        "",
        "| Etapa | Estado | Detalhes |",
        "|---|---|---|",
    ]

    for result in ctx.results:
        details = result.details.replace("\n", "<br>").replace("|", "\\|")
        lines.append(
            f"| {result.name} | {result.status} | {details or '-'} |"
        )

    lines.extend(
        [
            "",
            "## Artefatos encontrados",
            "",
            f"Total: **{len(ctx.candidates)}**",
            "",
        ]
    )

    if ctx.candidates:
        lines.extend(f"- `{item}`" for item in ctx.candidates)
    else:
        lines.append("- Nenhum.")

    if ctx.backup_dir:
        lines.extend(
            [
                "",
                "## Backup",
                "",
                f"`{ctx.backup_dir}`",
            ]
        )

    if error:
        lines.extend(
            [
                "",
                "## Falha",
                "",
                "```text",
                error,
                "```",
            ]
        )

    lines.extend(
        [
            "",
            "## Próximas ações manuais",
            "",
            "1. Revisar `git status` e `git diff`.",
            "2. Executar `python main.py` para o smoke test gráfico.",
            "3. Validar o NTRIP com um caster real e credenciais temporárias.",
            "4. Fazer push da branch somente depois da revisão.",
        ]
    )

    return "\n".join(lines) + "\n"


def write_report(ctx: Context, error: str | None = None) -> None:
    report = build_report(ctx, error)

    if ctx.apply:
        path = ctx.root / REPORT_NAME
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report, encoding="utf-8", newline="\n")
        print(f"\nRelatório: {path}")
    else:
        print("\n" + report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automatiza o Bloco de Estabilização A do VitaCAD."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Aplica as mudanças. Sem esta opção, executa apenas simulação.",
    )
    parser.add_argument(
        "--clean-index",
        action="store_true",
        help=(
            "Retira artefatos selecionados do índice com git rm --cached. "
            "Os arquivos locais são preservados."
        ),
    )
    parser.add_argument(
        "--full-tests",
        action="store_true",
        help="Executa toda a suíte pytest após os testes NTRIP.",
    )
    parser.add_argument(
        "--ruff",
        action="store_true",
        help="Executa Ruff nos arquivos RTK modificados.",
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Cria commits locais. Não executa push.",
    )
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="Permite execução com alterações preexistentes no Git.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Caminho do repositório. O padrão é o diretório atual.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        root = detect_repo_root(args.root.resolve())
    except Exception as exc:
        print(f"[ERRO] Não foi possível localizar o repositório: {exc}")
        return 2

    ctx = Context(
        root=root,
        apply=args.apply,
        clean_index=args.clean_index,
        full_tests=args.full_tests,
        run_ruff=args.ruff,
        create_commits=args.commit,
        allow_dirty=args.allow_dirty,
    )

    try:
        ensure_expected_repository(ctx)
        ensure_git_available(ctx)
        ensure_working_tree_policy(ctx)
        ensure_branch_and_tag(ctx)
        create_backup(ctx)
        update_configuration_files(ctx)
        inventory_artifacts(ctx)
        clean_git_index(ctx)
        update_ntrip(ctx)
        create_tests(ctx)
        validate_python_syntax(ctx)
        run_specific_tests(ctx)
        run_full_test_suite(ctx)
        run_ruff_check(ctx)
        create_commits(ctx)
        write_report(ctx)

        if args.apply:
            print("\nBloco de Estabilização A concluído.")
            print("Revise agora:")
            print("  git status")
            print("  git diff")
            print("  python main.py")
        else:
            print("\nSimulação concluída. Nenhum arquivo foi alterado.")
            print("Para aplicar:")
            print(
                "  python tools/estabilizacao_a.py "
                "--apply --clean-index --full-tests --ruff"
            )

        return 0

    except KeyboardInterrupt:
        message = "Execução interrompida pelo usuário."
        ctx.record("Execução", "ERRO", message)
        write_report(ctx, message)
        return 130

    except Exception as exc:
        message = str(exc)
        ctx.record("Execução", "ERRO", message)
        write_report(ctx, message)

        if ctx.apply:
            print("\nA estabilização foi interrompida.")
            print("Revise o backup e o estado do Git antes de continuar:")
            print("  git status")
            print(f"  git diff {TAG_NAME}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())