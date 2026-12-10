# VitaCAD — Bloco de Estabilização A

## Resumo executivo

Este bloco estabiliza a base do VitaCAD antes da inclusão de novos módulos. A inspeção confirmou que o repositório mistura código ativo com arquivos de aplicação de patches, backups, logs, bancos de teste e pacotes ZIP. O `.gitignore` atual cobre apenas alguns artefatos básicos [1].

A intervenção foi dividida em quatro mudanças independentes:

1. Ampliar o `.gitignore`.
2. Retirar artefatos operacionais do índice do Git, preservando o histórico.
3. Separar dependências mínimas, opcionais e de desenvolvimento.
4. Corrigir falhas objetivas em `core/rtk_ntrip.py` e adicionar testes unitários.

O patch RTK corrige referência a atributo inexistente, uso prematuro do socket, dois métodos `_send_gga`, atributos inconsistentes, extração RTCM após remoção do buffer e reconexão duplicada. Esses problemas aparecem no código atual do módulo [8].

> Importante: este documento fornece os arquivos e comandos exatos. Ele não altera diretamente o repositório remoto. A aplicação deve ocorrer em uma branch própria e ser validada antes do merge.

## 1. Branch e ponto de restauração

Execute a partir da raiz do VitaCAD:

```bash
git switch main
git pull --ff-only
git switch -c estabilizacao-a
git tag pre-estabilizacao-a
```

Se for necessário desfazer todo o bloco antes do merge:

```bash
git reset --hard pre-estabilizacao-a
```

Depois do merge, prefira reversão por commit:

```bash
git revert <hash-do-commit>
```

## 2. Política de limpeza

### 2.1 O que permanece versionado

Devem permanecer no repositório:

- Código-fonte ativo em `core/`, `model/`, `adapters/`, `ui/`, `assistant/`, `assistente/` e extensões oficiais.
- Testes automatizados reproduzíveis em `tests/`.
- Documentação atual em `README.md` e `docs/`.
- Fixtures pequenas e explicitamente necessárias aos testes.
- Scripts permanentes de desenvolvimento em `tools/`.
- Arquivos de configuração necessários ao projeto.
- Exemplos deliberadamente mantidos, armazenados em diretório próprio.

### 2.2 O que deixa de ser versionado na árvore ativa

Devem sair da raiz e do índice ativo:

- `*.bak`, `*.bak.*`, `*.orig` e `*.rej`.
- Logs produzidos por aplicadores ou testes.
- Resultados avulsos `pytest_*.txt`.
- Pacotes de entrega `*.zip`.
- Bancos locais `obra.gpkg`, `teste.gpkg` e `teste2.gpkg`, salvo se algum deles for fixture obrigatória.
- Arquivos temporários de aplicação `aplicar_*.py`.
- Scripts temporários `fix_install*.py`.
- Pacotes e modelos locais de IA.
- Saídas geradas de desenho, raster, relatório e processamento GNSS.

Os arquivos continuarão disponíveis no histórico anterior do Git. Portanto, não é necessário mantê-los em uma pasta `archive/` dentro do mesmo repositório. Isso apenas moveria a poluição de lugar e manteria o peso do clone.

### 2.3 Exceções

Se um aplicador representar uma migração reproduzível ainda necessária, ele deverá:

1. Ser revisado.
2. Receber nome descritivo.
3. Ser movido para `tools/migrations/`.
4. Ser documentado.
5. Ter teste ou instrução de validação.

Não devem ser excluídos em massa:

- `tests/**/*.dxf`
- `tests/**/*.gpkg`
- `tests/**/*.png`

Fixtures de teste devem ser preservadas por regras de exceção no `.gitignore`.

## 3. Substituição do `.gitignore`

Substituir integralmente o arquivo `.gitignore` atual, que hoje possui cobertura limitada [1], pelo conteúdo abaixo:

```gitignore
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

# Backups e conflitos
*.bak
*.bak.*
*.orig
*.rej
*.tmp
*.temp

# Pacotes e arquivos de entrega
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

# Preservar recursos oficiais da aplicação
!ui/resources/**/*.png
!ui/resources/**/*.jpg
!ui/resources/**/*.jpeg
!ui/resources/**/*.webp
!docs/assets/**/*.png
!docs/assets/**/*.jpg
!docs/assets/**/*.jpeg
```

### Observação sobre recursos gráficos

Antes de aplicar `git rm` em imagens, confirmar onde estão os ícones e recursos visuais oficiais. O `.gitignore` acima preserva `ui/resources/` e `docs/assets/`, mas o projeto pode usar outro diretório.

Arquivos já versionados não são removidos automaticamente pelo `.gitignore`.

## 4. Limpeza controlada do índice

### 4.1 Gerar inventário antes da remoção

No Linux, macOS ou Git Bash:

```bash
git ls-files > inventario_antes_estabilizacao_a.txt

git ls-files \
  | grep -E '(^|/)(aplicar_.*\.py|fix_install[0-9]*\.py)$|\.bak(\..*)?$|\.log$|\.zip$|^pytest_.*\.txt$|^(obra|teste|teste2)\.gpkg$' \
  > candidatos_remocao_estabilizacao_a.txt
```

Revisar:

```bash
cat candidatos_remocao_estabilizacao_a.txt
```

No PowerShell:

```powershell
git ls-files | Set-Content inventario_antes_estabilizacao_a.txt

git ls-files |
  Select-String '(^|/)(aplicar_.*\.py|fix_install[0-9]*\.py)$|\.bak(\..*)?$|\.log$|\.zip$|^pytest_.*\.txt$|^(obra|teste|teste2)\.gpkg$' |
  ForEach-Object { $_.Line } |
  Set-Content candidatos_remocao_estabilizacao_a.txt

Get-Content candidatos_remocao_estabilizacao_a.txt
```

Os dois arquivos de inventário são temporários e não devem entrar no commit.

### 4.2 Remover somente após revisão

Linux, macOS ou Git Bash:

```bash
while IFS= read -r arquivo; do
    git rm --cached -- "$arquivo"
done < candidatos_remocao_estabilizacao_a.txt
```

PowerShell:

```powershell
Get-Content candidatos_remocao_estabilizacao_a.txt | ForEach-Object {
    git rm --cached -- $_
}
```

`--cached` retira os arquivos da versão futura do repositório, mas preserva as cópias locais no computador.

### 4.3 Validar o resultado

```bash
git status --short
git check-ignore -v main.py.bak
git check-ignore -v VitaCAD_2G4_RTK_TempoReal_FINAL_v2.zip
git check-ignore -v pytest_result.txt
```

Não executar `git rm -r --cached .` indiscriminadamente. A remoção seletiva reduz o risco de retirar fixtures, recursos gráficos ou arquivos necessários.

## 5. Organização das dependências

O projeto mínimo declara somente `PySide6>=6.6` [6]. Os opcionais atuais incluem `pyserial`, `Pillow` e `numpy` [4], enquanto o assistente local declara `llama-cpp-python` [7].

Nesta fase, a reorganização evita acrescentar bibliotecas sem confirmação por importação real.

### 5.1 `requirements.txt`

Manter:

```text
PySide6>=6.6
```

Esse arquivo representa o ambiente mínimo para iniciar o núcleo gráfico.

### 5.2 `requirements-optional.txt`

Substituir por:

```text
# Porta serial/USB para estação total e receptores GNSS.
pyserial>=3.5

# Imagens de fundo, raster e processamento matricial.
Pillow>=10.0
numpy>=1.24
```

### 5.3 `requirements-assistant.txt`

Manter normalizado:

```text
# Inferência local com modelos GGUF.
# Sem esta dependência, o assistente deve continuar usando o motor de regras.
llama-cpp-python>=0.2.70
```

### 5.4 Novo `requirements-dev.txt`

Criar:

```text
-r requirements.txt
-r requirements-optional.txt

pytest>=8.0
pytest-cov>=5.0
pytest-timeout>=2.3
ruff>=0.8
```

O ambiente de desenvolvimento não inclui `llama-cpp-python` por padrão, pois sua instalação pode exigir compilação nativa e aumentar bastante o tempo de preparação.

Para testar o assistente local:

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -r requirements-assistant.txt
```

### 5.5 Novo `requirements-all.txt`

Criar:

```text
-r requirements.txt
-r requirements-optional.txt
-r requirements-assistant.txt
```

### 5.6 Dependências GIS

Não adicionar `shapely`, `pyproj`, `ezdxf`, `reportlab`, `python-docx` ou `laspy` sem primeiro confirmar que são importadas pelo código ativo.

Executar:

```bash
git grep -nE '^(from|import) (shapely|pyproj|ezdxf|reportlab|docx|laspy)\b'
```

Se houver importações ativas, criar posteriormente `requirements-gis.txt` com as versões compatíveis verificadas. A inclusão sem auditoria pode mascarar código morto ou introduzir dependências desnecessárias.

## 6. Correção de `core/rtk_ntrip.py`

### 6.1 Falhas confirmadas

No arquivo atual [8]:

- `_make_request()` calcula `auth`, mas tenta usar `self.auth`.
- `connect()` cria `sock`, porém lê de `self._sock` antes de atribuí-lo.
- O cabeçalho é acumulado em `self._buffer` sem uma inicialização específica da conexão.
- Há duas implementações de `_send_gga`; a segunda, vazia, substitui a primeira.
- `_read_loop()` usa `_gga_interval`, que não é inicializado.
- `_read_loop()` usa `buffer_size`, que não é inicializado.
- `_parse_rtcm_buffer()` apaga a mensagem antes de extrair tipo e payload.
- `_parse_rtcm_buffer()` mistura lista, generator e variável `msgs` não utilizada.
- `_read_loop()` tenta chamar `_reconnect()`, que não está definido.
- A reconexão ocorre tanto em `_read_loop()` quanto em `_run()`.
- O socket não é fechado de modo determinístico entre tentativas.
- `MSMTYPES` contém chaves duplicadas e descrições associadas a números incorretos.

### 6.2 Patch unificado

Salvar o conteúdo abaixo como `estabilizacao-a-rtk.patch` na raiz e executar:

```bash
git apply --check estabilizacao-a-rtk.patch
git apply estabilizacao-a-rtk.patch
```

```diff
diff --git a/core/rtk_ntrip.py b/core/rtk_ntrip.py
--- a/core/rtk_ntrip.py
+++ b/core/rtk_ntrip.py
@@
 def parse_gga(lat: float, lon: float, alt: float = 0.0) -> str:
-    """Gera sentença GPGGA aproximada para envio ao caster."""
+    """Gera sentença GPGGA aproximada para envio ao caster."""
     lat_deg = int(abs(lat))
     lat_min = (abs(lat) - lat_deg) * 60
     ns = "N" if lat >= 0 else "S"
     lon_deg = int(abs(lon))
     lon_min = (abs(lon) - lon_deg) * 60
     ew = "E" if lon >= 0 else "W"
     now = datetime.utcnow()
-    hh = now.hour
-    mi = now.minute
-    ss = now.second
-    return f"$GPGGA,{hh:02d}{mi:02d}{ss:02d}.00,{lat_deg:02d}{lat_min:07.4f},{ns},{lon_deg:03d}{lon_min:07.4f},{ew},1,12,1.0,{alt:.1f},M,,M,,*00"
+    body = (
+        f"GPGGA,{now.hour:02d}{now.minute:02d}{now.second:02d}.00,"
+        f"{lat_deg:02d}{lat_min:07.4f},{ns},"
+        f"{lon_deg:03d}{lon_min:07.4f},{ew},"
+        f"1,12,1.0,{alt:.1f},M,,M,,"
+    )
+    checksum = 0
+    for char in body:
+        checksum ^= ord(char)
+    return f"${body}*{checksum:02X}"
@@
-        msg_type = ((stream[i+3] << 4) & 0xF0) | (stream[i+4] >> 4)
+        msg_type = (stream[i+3] << 4) | (stream[i+4] >> 4)
@@
                  reconnect: int = 5, max_reconnect: int = 5, user_agent: str = "NTRIP VitaCAD/1.0",
+                 buffer_size: int = 4096,
                  on_rtcm: Optional[Callable[[bytes], None]] = None,
                  on_status: Optional[Callable[[str], None]] = None):
@@
         self.nmea = nmea
         self.gga_interval = gga_interval
+        self.buffer_size = buffer_size
         self.timeout = timeout
@@
     def _make_request(self) -> bytes:
         auth = base64.b64encode(f"{self.user}:{self.password}".encode()).decode()
         return (
             f"GET /{self.mountpoint} HTTP/1.1\r\n"
             f"User-Agent: {self.user_agent}\r\n"
-            f"Authorization: Basic {self.auth}\r\n"
+            f"Authorization: Basic {auth}\r\n"
             f"Ntrip-Version: Ntrip/2.0\r\n"
             f"Ntrip-GGA: {self.nmea}\r\n"
-            f"Connection: close\r\n"
+            f"Connection: keep-alive\r\n"
             f"\r\n"
         ).encode()
 
-    def _send_gga(self, sock: socket.socket):
+    def _send_gga(self):
         if not self._position:
             return
-        lat, lon, alt = self._position
+        if self._sock is None:
+            return
         gga = self._make_gga()
         try:
-            sock.sendall(gga.encode() + b"\r\n")
-        except Exception:
-            pass
+            self._sock.sendall(gga.encode("ascii") + b"\r\n")
+            self._last_gga = time.monotonic()
+        except OSError as exc:
+            raise NtripError(f"Falha ao enviar GGA: {exc}") from exc
 
     def _make_gga(self) -> str:
         if not self._position:
             return ""
         lat, lon, alt = self._position
-        lat_deg = int(abs(self._position[0]))
-        lat_min = (abs(self._position[0]) - lat_deg) * 60
-        ns = "N" if self._position[0] >= 0 else "S"
-        lon_deg = int(abs(self._position[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore)))
-        lon_min = (abs(self._position[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore)) - lon_deg) * 60
-        ew = "E" if self._position[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore) >= 0 else "W"
-        now = datetime.utcnow()
-        alt = self._position[2](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/core/rtk_ntrip.py) if len(self._position) > 2 else 0.0
-        return f"$GPGGA,{now.hour:02d}{now.minute:02d}{now.second:02d}.00," \
-               f"{lat_deg:02d}{lat_min:07.4f},{ns},{lon_deg:03d}{lon_min:07.4f},{ew},1,12,1.0,{alt:.1f},M,,M,,*00"
+        return parse_gga(lat, lon, alt)
 
     def connect(self) -> bool:
+        sock: Optional[socket.socket] = None
         try:
             sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
             sock.settimeout(1.0)
             sock.sendall(self._make_request())
-            # Le resposta HTTP
+
+            # Lê o cabeçalho sem perder bytes RTCM que tenham chegado junto.
             resp = b""
-            while b"\r\n\r\n" not in self._buffer:
-                chunk = self._sock.recv(4096)
+            while b"\r\n\r\n" not in resp:
+                chunk = sock.recv(self.buffer_size)
                 if not chunk:
-                    return False
-                self._buffer += chunk
-            header, _, body = self._buffer.partition(b"\r\n\r\n")
+                    raise NtripError("Caster encerrou a conexão durante o handshake")
+                resp += chunk
+                if len(resp) > 65536:
+                    raise NtripError("Cabeçalho NTRIP excedeu 64 KiB")
+
+            header, _, body = resp.partition(b"\r\n\r\n")
             self._buffer = bytearray(body)
             header_str = header.decode(errors="replace")
-            if not header_str.startswith("HTTP/1.") or "200" not in header_str.split("\n")[0]:
-                raise NtripError(f"NTRIP connection failed: {header_str.splitlines()[0]}")
+            status_line = header_str.splitlines()[0] if header_str.splitlines() else ""
+            accepted = (
+                status_line.startswith("ICY 200")
+                or (
+                    status_line.startswith("HTTP/1.")
+                    and len(status_line.split()) >= 2
+                    and status_line.split()[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore) == "200"
+                )
+            )
+            if not accepted:
+                raise NtripError(f"Conexão NTRIP recusada: {status_line or 'resposta vazia'}")
+
+            self._close_socket()
+            self._sock = sock
+            sock = None
+            self._last_gga = 0.0
             return True
         except Exception as e:
+            if sock is not None:
+                try:
+                    sock.close()
+                except OSError:
+                    pass
+            if isinstance(e, NtripError):
+                raise
             raise NtripError(f"Falha ao conectar: {e}")
 
     def _read_loop(self):
-        try:
-            while not self._stop_event.is_set():
-                ready, _, _ = select.select([self._sock], [], [], 1.0)
-                if not ready:
-                    # Envia GGA periodico
-                    if self._gga_interval and self._position and time.time() - self._last_gga >= self._gga_interval:
-                        self._send_gga()
-                    continue
-
-                data = self._sock.recv(self.buffer_size)
-                if not data:
-                    raise NtripError("Conexao fechada pelo servidor")
-                self._buffer += data
-                self._stats["bytes_rx"] += len(data)
-
-                # Processa RTCM
-                while True:
-                    msgs = self._parse_rtcm_buffer()
-                    if not msgs:
-                        break
-                    for msg_type, payload in msgs:
-                        self._stats["msgs_rx"] += 1
-                        self._stats["last_rtcm"] = datetime.utcnow()
-                        if self.on_rtcm:
-                            self.on_rtcm(payload)
-
-        except Exception as e:
-            if self.on_status:
-                self.on_status(f"Erro na leitura: {e}")
-            if self._reconnect_count < self.max_reconnect:
-                self._reconnect_count += 1
-                time.sleep(self.reconnect_delay)
-                self._reconnect()
-            else:
-                if self.on_status:
-                    self.on_status(f"Maximo de reconexoes atingido: {e}")
+        if self._sock is None:
+            raise NtripError("Socket NTRIP não conectado")
+
+        while not self._stop_event.is_set():
+            try:
+                ready, _, _ = select.select([self._sock], [], [], 1.0)
+            except (OSError, ValueError) as exc:
+                raise NtripError(f"Falha ao aguardar dados NTRIP: {exc}") from exc
+
+            now = time.monotonic()
+            if (
+                self.gga_interval
+                and self._position
+                and now - self._last_gga >= self.gga_interval
+            ):
+                self._send_gga()
+
+            if not ready:
+                continue
+
+            try:
+                data = self._sock.recv(self.buffer_size)
+            except socket.timeout:
+                continue
+            except OSError as exc:
+                raise NtripError(f"Falha ao receber RTCM: {exc}") from exc
+
+            if not data:
+                raise NtripError("Conexão fechada pelo servidor")
+
+            self._buffer.extend(data)
+            self._stats["bytes_rx"] += len(data)
+
+            for msg_type, payload in self._parse_rtcm_buffer():
+                self._stats["msgs_rx"] += 1
+                self._stats["last_rtcm"] = datetime.utcnow()
+                if self.on_rtcm:
+                    self.on_rtcm(payload)
 
     def _parse_rtcm_buffer(self) -> list:
         msgs = []
         while len(self._buffer) >= 3:
-            if self._buffer[0] != 0xD3:
-                self._buffer.pop(0)
+            preamble = self._buffer.find(bytes([RTCM3_PREAMBLE]))
+            if preamble < 0:
+                self._buffer.clear()
+                break
+            if preamble:
+                del self._buffer[:preamble]
+            if len(self._buffer) < 3:
                 continue
-            if len(self._buffer) < 3:
-                break
+
             length = ((self._buffer[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore) & 0x03) << 8) | self._buffer[2](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/core/rtk_ntrip.py)
-            if len(self._buffer) < 3 + length + 3:
+            message_size = 3 + length + 3
+            if len(self._buffer) < message_size:
                 break
-            # Extrai mensagem completa
-            msg = bytes(self._buffer[:3 + length + 3])
-            # Remove do buffer
-            del self._buffer[:3 + length + 3]
-            # Extrai tipo
-            msg_type = ((self._buffer[3](https://github.com/ulissesinterlagos-lang/VitaCAD) << 4) & 0xF0) | (self._buffer[4](https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/requirements-optional.txt) >> 4)
-            payload = bytes(self._buffer[3:3+length])
-            yield msg_type, payload
 
-    def _send_gga(self):
-        if not self._position:
-            return
-        # Envia GGA para o caster
-        pass
+            message = bytes(self._buffer[:message_size])
+            del self._buffer[:message_size]
+            payload = message[3:3 + length]
+            if len(payload) < 2:
+                continue
+            msg_type = (payload[0] << 4) | (payload[1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore) >> 4)
+            msgs.append((msg_type, payload))
+
+        return msgs
+
+    def _close_socket(self):
+        sock, self._sock = self._sock, None
+        if sock is None:
+            return
+        try:
+            sock.shutdown(socket.SHUT_RDWR)
+        except OSError:
+            pass
+        try:
+            sock.close()
+        except OSError:
+            pass
@@
     def _run(self):
         while not self._stop_event.is_set():
             try:
                 self.connect()
                 self._stats["connect_time"] = datetime.utcnow()
-                self._reconnect_count = 0
                 if self.on_status:
                     self.on_status(f"Conectado a {self.host}:{self.port}/{self.mountpoint}")
                 self._read_loop()
             except NtripError as e:
                 if self.on_status:
                     self.on_status(f"Erro NTRIP: {e}")
             except Exception as e:
                 if self.on_status:
                     self.on_status(f"Erro inesperado: {e}")
+            finally:
+                self._close_socket()
+
             if self._stop_event.is_set():
                 break
             if self._reconnect_count < self.max_reconnect:
                 self._reconnect_count += 1
+                self._stats["reconnects"] += 1
                 if self.on_status:
                     self.on_status(f"Reconectando em {self.reconnect_delay}s... (tentativa {self._reconnect_count}/{self.max_reconnect})")
-                time.sleep(self.reconnect_delay)
+                if self._stop_event.wait(self.reconnect_delay):
+                    break
             else:
                 if self.on_status:
                     self.on_status("Maximo de reconexoes atingido. Parando.")
                 break
 
     def stop(self):
         self._stop_event.set()
+        self._close_socket()
         if self._thread and self._thread.is_alive():
             self._thread.join(timeout=5.0)
-        if self._sock:
-            try:
-                self._sock.close()
-            except Exception:
-                pass
-        self._sock = None
+        self._thread = None
@@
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
-        1007: "Extended L1-only GLONASS",
-        1009: "L1&L2 GLONASS",
-        1010: "Extended L1&L2 GLONASS",
-        1011: "L1-only SBAS",
-        1012: "Extended L1-only SBAS",
+        1010: "Extended L1-only GLONASS",
+        1011: "L1&L2 GLONASS",
+        1012: "Extended L1&L2 GLONASS",
         1013: "System Parameters",
         1033: "Receiver and Antenna Descriptor",
-        4076_0: "Reference Station Parameters (Trimble)",
+        4076: "Proprietary/SSR message family",
     }
```

### 6.3 Compatibilidade preservada

A chamada de callback continua sendo:

```python
self.on_rtcm(payload)
```

Ou seja, o patch não muda o contrato atual para entregar o payload RTCM sem cabeçalho e CRC. Se o consumidor real precisar do frame RTCM completo, isso deverá ser tratado em uma alteração separada, pois seria mudança de API.

### 6.4 Escopo deliberadamente não incluído

Este patch ainda não valida o CRC-24Q dos frames RTCM. Ele corrige o enquadramento e a extração, mas a validação criptográfica do frame deverá entrar em um bloco posterior com testes próprios.

## 7. Testes do NTRIP

Criar `tests/test_rtk_ntrip_stabilization.py`:

```python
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
    # O parser atual apenas enquadra a mensagem; CRC-24Q será validado
    # em uma etapa posterior.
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
    assert messages[0][1](https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore)[:2] == bytes([0x43, 0x50])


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
```

## 8. Sequência de validação

### 8.1 Preparar ambiente limpo

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Linux, macOS ou Git Bash:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

### 8.2 Validar sintaxe

```bash
python -m compileall core model adapters ui tests
```

### 8.3 Executar testes novos

```bash
python -m pytest tests/test_rtk_ntrip_stabilization.py -q
```

Resultado esperado:

```text
7 passed
```

### 8.4 Executar suíte completa

```bash
python -m pytest -q
```

Critério de aceitação:

- Nenhuma regressão em teste anteriormente aprovado.
- Os testes novos passam.
- Os dois testes anteriormente pulados podem continuar pulados se dependerem de hardware ou ambiente externo.
- Nenhum teste real deve ser removido para obter resultado verde.

### 8.5 Verificação estática restrita

Primeiro, aplicar somente ao arquivo modificado:

```bash
python -m ruff check core/rtk_ntrip.py tests/test_rtk_ntrip_stabilization.py
```

Não executar correção automática na base inteira nesta fase. Isso produziria um diff grande e misturaria formatação com estabilização funcional.

### 8.6 Smoke test da aplicação

```bash
python main.py
```

Verificar manualmente:

1. A janela principal abre.
2. O viewport é exibido.
3. A linha de comando responde.
4. Um desenho simples pode ser criado.
5. Salvar e reabrir um projeto não gera erro.
6. O módulo RTK pode ser aberto sem conectar automaticamente.
7. Interromper uma tentativa de conexão RTK não congela a interface.

## 9. Validação RTK em ambiente real

Os testes unitários não substituem um caster real. A validação de campo deve usar credenciais temporárias e nunca gravá-las no repositório.

Cenários mínimos:

| Cenário | Resultado esperado |
|---|---|
| Credenciais válidas | Resposta `HTTP 200` ou `ICY 200` e início do fluxo |
| Credenciais inválidas | Mensagem clara, sem travamento |
| Mountpoint inválido | Recusa informada ao usuário |
| Queda de rede | Tentativas limitadas conforme `max_reconnect` |
| Botão/parada durante espera | Encerramento sem aguardar todo o intervalo |
| GGA configurado | Envio periódico com checksum válido |
| Fluxo fragmentado | Mensagem incompleta permanece no buffer |
| Várias mensagens juntas | Todas são extraídas na ordem |
| Ruído antes de `0xD3` | Ruído descartado e frame recuperado |
| Caster NTRIP v1 | Aceitação de resposta `ICY 200` |
| Caster NTRIP v2 | Aceitação de resposta HTTP 200 |

Credenciais devem vir de configuração local, variáveis de ambiente ou cofre de segredos. Não devem aparecer em URL persistida, log, fixture ou commit.

## 10. Estratégia de commits

Não concentrar tudo em um único commit. Usar a seguinte sequência:

```bash
git add .gitignore
git commit -m "chore: amplia regras para artefatos locais"

git add requirements.txt requirements-optional.txt requirements-assistant.txt
git add requirements-dev.txt requirements-all.txt
git commit -m "build: organiza dependencias por ambiente"

git add -u
git commit -m "chore: remove artefatos operacionais do indice"

git add core/rtk_ntrip.py tests/test_rtk_ntrip_stabilization.py
git commit -m "fix: estabiliza cliente NTRIP e parser RTCM"
```

Antes do envio:

```bash
git status
git diff main...HEAD --stat
git log --oneline main..HEAD
python -m pytest -q
```

Depois:

```bash
git push -u origin estabilizacao-a
```

## 11. Critérios de aceite

O Bloco de Estabilização A estará concluído quando:

- [ ] A branch `estabilizacao-a` existir.
- [ ] O ponto de restauração estiver registrado.
- [ ] O `.gitignore` ampliado estiver aplicado.
- [ ] Backups, logs, ZIPs e aplicadores temporários não estiverem mais na árvore ativa.
- [ ] Fixtures e recursos oficiais continuarem versionados.
- [ ] `requirements-dev.txt` e `requirements-all.txt` existirem.
- [ ] A instalação mínima continuar usando apenas `requirements.txt`.
- [ ] O módulo NTRIP não referenciar `self.auth`, `_gga_interval` ou `_reconnect`.
- [ ] Houver apenas uma implementação de `_send_gga`.
- [ ] O socket usado no handshake for o socket recém-criado.
- [ ] Frames RTCM forem extraídos antes da remoção do buffer.
- [ ] A suíte anterior não apresentar regressões.
- [ ] Os sete testes novos passarem.
- [ ] O VitaCAD abrir e executar o smoke test.
- [ ] A conexão com um caster real for validada separadamente.

## 12. Riscos e decisões

| Risco | Controle |
|---|---|
| Remover recurso gráfico necessário | Revisar candidatos antes de `git rm --cached` |
| Ignorar fixture legítima | Manter fixtures em `tests/fixtures/` com exceções explícitas |
| Mudança de comportamento do callback RTCM | Preservar entrega de `payload` |
| Caster retornar `ICY 200` | Aceitar NTRIP v1 e HTTP 200 |
| Reconexão continuar após comando de parada | Usar `Event.wait()` em vez de `sleep()` |
| Socket ficar aberto entre tentativas | Fechar no bloco `finally` |
| Credenciais vazarem no Git | Usar configuração local e ignorar `.env` |
| Patch não aplicar por mudança posterior | Rodar `git apply --check` antes da aplicação |
| Limpeza aumentar o tamanho do diff | Dividir em quatro commits |
| Clone continuar grande | Tratar reescrita de histórico somente em fase posterior |

## 13. Próximos passos

1. Criar a branch `estabilizacao-a`.
2. Aplicar primeiro o `.gitignore`.
3. Gerar e revisar a lista de candidatos à remoção.
4. Criar os arquivos de dependências.
5. Aplicar o patch RTK com `git apply --check`.
6. Adicionar os sete testes unitários.
7. Rodar sintaxe, testes novos, suíte completa e smoke test.
8. Validar NTRIP com caster real e credenciais temporárias.
9. Enviar a branch e revisar o diff antes do merge.
10. Após o merge, iniciar o Bloco de Estabilização B: diagnóstico de módulos, logging estruturado e comando `DIAG SISTEMA`.

## Fontes consultadas

[1] `.gitignore` atual do VitaCAD: https://github.com/ulissesinterlagos-lang/VitaCAD/blob/main/.gitignore  
[4] Dependências opcionais atuais: https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/requirements-optional.txt  
[6] Dependência mínima atual: https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/requirements.txt  
[7] Dependência atual do assistente local: https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/requirements-assistant.txt  
[8] Implementação atual do cliente NTRIP: https://raw.githubusercontent.com/ulissesinterlagos-lang/VitaCAD/main/core/rtk_ntrip.py