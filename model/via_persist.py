"""VitaCAD - via_persist (Bloco IV-G): persistência de vias parametrizadas no DXF/GPKG.
Módulo puro (sem Qt): serialização/desserialização com UID, proveniência, sidecar.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime

from model import via_param as V
from model import via_sinal as S


# ============================================================
# 1. ESTRUTURAS DE DADOS PARA PERSISTÊNCIA
# ============================================================

@dataclass
class ViaPersistida:
    """Representação persistente de uma via (independente de entidade gráfica)."""
    uid: str
    nome: str
    secao: str
    eixo: List[Tuple[float, float]]  # [(x, y), ...]
    raio: float = 0.0
    passo: float = 10.0
    lbo: float = 0.15
    hatch: bool = False
    alcas: bool = True
    tipo: str = "urbana"
    placa_larg: float = 0.50
    afast: Optional[float] = None
    sinal: Optional[Dict[str, Any]] = None  # config de VIA SINAL
    eixo_id: Optional[str] = None  # UID da entidade eixo no DXF (se houver)
    comprimento: float = 0.0
    alcas_lista: List[Dict[str, Any]] = field(default_factory=list)
    data_criacao: str = field(default_factory=lambda: datetime.now().isoformat())
    data_modificacao: str = field(default_factory=lambda: datetime.now().isoformat())
    versao: int = 1
    metadados: Dict[str, Any] = field(default_factory=dict)


def _gerar_uid() -> str:
    """Gera UUID v4 estável."""
    return str(uuid.uuid4())


def via_para_persistida(nome: str, defn: Dict[str, Any]) -> ViaPersistida:
    """Converte definição de via em memória para ViaPersistida."""
    uid = defn.get("uid", _gerar_uid())
    return ViaPersistida(
        uid=uid,
        nome=nome,
        secao=defn.get("secao", "LOCAL2F"),
        eixo=[tuple(p) for p in defn.get("eixo", [])],
        raio=defn.get("raio", 0.0),
        passo=defn.get("passo", 10.0),
        lbo=defn.get("lbo", 0.15),
        hatch=defn.get("hatch", False),
        alcas=defn.get("alcas", True),
        tipo=defn.get("tipo", "urbana"),
        placa_larg=defn.get("placa_larg", 0.50),
        afast=defn.get("afast"),
        sinal=defn.get("sinal"),
        eixo_id=defn.get("eixo_id"),
        comprimento=defn.get("comprimento", 0.0),
        alcas_lista=defn.get("alcas_lista", []),
        data_criacao=defn.get("data_criacao", datetime.now().isoformat()),
        data_modificacao=datetime.now().isoformat(),
        metadados=defn.get("metadados", {}),
    )


def persistida_para_via(vp: ViaPersistida) -> Dict[str, Any]:
    """Converte ViaPersistida de volta para definição em memória."""
    return {
        "uid": vp.uid,
        "nome": vp.nome,
        "secao": vp.secao,
        "eixo": [list(p) for p in vp.eixo],
        "raio": vp.raio,
        "passo": vp.passo,
        "lbo": vp.lbo,
        "hatch": vp.hatch,
        "alcas": vp.alcas,
        "tipo": vp.tipo,
        "placa_larg": vp.placa_larg,
        "afast": vp.afast,
        "sinal": vp.sinal,
        "eixo_id": vp.eixo_id,
        "comprimento": vp.comprimento,
        "alcas_lista": vp.alcas_lista,
        "data_criacao": vp.data_criacao,
        "data_modificacao": vp.data_modificacao,
        "metadados": vp.metadados,
    }


# ============================================================
# 2. SERIALIZAÇÃO PARA SIDECAR JSON (GPKG/arquivo auxiliar)
# ============================================================

@dataclass
class SidecarVias:
    """Container para múltiplas vias em sidecar (JSON ou GPKG)."""
    versao: int = 1
    data_exportacao: str = field(default_factory=lambda: datetime.now().isoformat())
    vias: Dict[str, ViaPersistida] = field(default_factory=dict)
    secoes: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def to_json(self, pretty: bool = True) -> str:
        """Serializa para JSON."""
        dados = {
            "versao": self.versao,
            "data_exportacao": self.data_exportacao,
            "vias": {nome: self._vp_para_dict(vp) for nome, vp in self.vias.items()},
            "secoes": {nome: V.secao_para_dict(sec) for nome, sec in self.secoes.items()},
        }
        return json.dumps(dados, ensure_ascii=False, indent=1 if pretty else None)

    @staticmethod
    def _vp_para_dict(vp: ViaPersistida) -> Dict[str, Any]:
        d = vp.__dict__.copy()
        d["eixo"] = [list(p) for p in vp.eixo]
        return d

    @classmethod
    def from_json(cls, json_str: str) -> "SidecarVias":
        """Desserializa de JSON."""
        d = json.loads(json_str)
        sc = cls(
            versao=d.get("versao", 1),
            data_exportacao=d.get("data_exportacao", datetime.now().isoformat()),
        )
        for nome, vp_dict in d.get("vias", {}).items():
            vp_dict["eixo"] = [tuple(p) for p in vp_dict.get("eixo", [])]
            sc.vias[nome] = ViaPersistida(**vp_dict)
        for nome, sec_dict in d.get("secoes", {}).items():
            sc.secoes[nome] = V.secao_de_dict(sec_dict)
        return sc


# ============================================================
# 3. PERSISTÊNCIA NO DXF (XDATA no R12, tabelas no R2000+)
# ============================================================

APPID_VIA = "VITACAD_VIA"


def escrever_via_dxf_r12(vp: ViaPersistida, handle: str = None) -> List[str]:
    """Gera linhas DXF R12 para XDATA da via (APPID VITACAD_VIA).
    
    Formato: 
      0 APPID
      2 VITACAD_VIA
      70 0
      0 XDATA
      1001 VITACAD_VIA
      1000 <json_da_via>
    """
    linhas = []
    vp_dict = persistida_para_via(vp)
    vp_json = json.dumps(vp_dict, ensure_ascii=False, separators=(",", ":"))
    
    # APPID (se ainda não escrito)
    linhas.extend([
        "0",
        "APPID",
        "2",
        APPID_VIA,
        "70",
        "0",
    ])
    
    # Entidade dummy (XDATA precisa estar anexada a algo)
    # Usamos uma entidade LIGHTWEIGHT_POLYLINE vazia ou similar
    # Na prática, o XDATA vai na entidade do eixo ou em um objeto dedicado
    return linhas


def escrever_via_dxf_2000(vp: ViaPersistida) -> List[str]:
    """Gera linhas DXF 2000+ para persistência de via (Extension Dictionary).
    
    Usa extension dictionary na entidade do eixo ou objeto dedicado.
    """
    vp_dict = persistida_para_via(vp)
    vp_json = json.dumps(vp_dict, ensure_ascii=False, separators=(",", ":"))
    
    # Extension Dictionary + XRECORD
    linhas = [
        "0",
        "XRECORD",
        "1001",
        APPID_VIA,
        "1000",
        vp_json,
    ]
    return linhas


def ler_via_dxf_xdata(xdata_pairs: List[Tuple[int, str]]) -> Optional[ViaPersistida]:
    """Lê XDATA da via (código 1001 + 1000)."""
    for i, (code, value) in enumerate(xdata_pairs):
        if code == 1001 and value == APPID_VIA:
            # Próximo par deve ser 1000 com JSON
            if i + 1 < len(xdata_pairs) and xdata_pairs[i + 1][0] == 1000:
                try:
                    vp_dict = json.loads(xdata_pairs[i + 1][1])
                    vp_dict["eixo"] = [tuple(p) for p in vp_dict.get("eixo", [])]
                    return ViaPersistida(**vp_dict)
                except Exception:
                    return None
    return None


# ============================================================
# 4. PERSISTÊNCIA NO GEOPACKAGE
# ============================================================

GPKG_VIAS_TABLE = "vc_vias"
GPKG_VIAS_SECOES_TABLE = "vc_vias_secoes"

GPKG_VIAS_SCHEMA = """
CREATE TABLE IF NOT EXISTS {table} (
    uid TEXT PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE,
    secao TEXT NOT NULL,
    eixo_wkb BLOB NOT NULL,        -- LINESTRING WKB
    raio REAL DEFAULT 0,
    passo REAL DEFAULT 10,
    lbo REAL DEFAULT 0.15,
    hatch INTEGER DEFAULT 0,
    alcas INTEGER DEFAULT 1,
    tipo TEXT DEFAULT 'urbana',
    placa_larg REAL DEFAULT 0.5,
    afast REAL,
    sinal_json TEXT,               -- config VIA SINAL como JSON
    eixo_uid TEXT,                 -- UID da entidade eixo (se houver)
    comprimento REAL DEFAULT 0,
    alcas_lista_json TEXT,         -- lista de alças como JSON
    data_criacao TEXT NOT NULL,
    data_modificacao TEXT NOT NULL,
    metadados_json TEXT DEFAULT '{{}}',
    versao INTEGER DEFAULT 1
);
"""

GPKG_VIAS_SECOES_SCHEMA = """
CREATE TABLE IF NOT EXISTS {table} (
    nome TEXT PRIMARY KEY,
    secao_json TEXT NOT NULL       -- Secao serializada como JSON
);
"""


def criar_tabelas_vias_gpkg(conn) -> None:
    """Cria tabelas de vias no GeoPackage."""
    conn.execute(GPKG_VIAS_SCHEMA.format(table=GPKG_VIAS_TABLE))
    conn.execute(GPKG_VIAS_SECOES_SCHEMA.format(table=GPKG_VIAS_SECOES_TABLE))
    conn.commit()


def salvar_via_gpkg(conn, vp: ViaPersistida) -> None:
    """Salva/atualiza via no GeoPackage."""
    from shapely.geometry import LineString
    from shapely.wkb import dumps
    
    eixo_geom = LineString(vp.eixo) if len(vp.eixo) >= 2 else LineString([(0, 0), (1, 1)])
    eixo_wkb = dumps(eixo_geom, output_dimension=2)
    
    sinal_json = json.dumps(vp.sinal, ensure_ascii=False) if vp.sinal else None
    alcas_json = json.dumps(vp.alcas_lista, ensure_ascii=False)
    metadados_json = json.dumps(vp.metadados, ensure_ascii=False)
    
    conn.execute(f"""
        INSERT OR REPLACE INTO {GPKG_VIAS_TABLE} (
            uid, nome, secao, eixo_wkb, raio, passo, lbo, hatch, alcas, tipo,
            placa_larg, afast, sinal_json, eixo_uid, comprimento, alcas_lista_json,
            data_criacao, data_modificacao, metadados_json, versao
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        vp.uid, vp.nome, vp.secao, eixo_wkb, vp.raio, vp.passo, vp.lbo,
        1 if vp.hatch else 0, 1 if vp.alcas else 0, vp.tipo,
        vp.placa_larg, vp.afast, sinal_json, vp.eixo_id, vp.comprimento,
        alcas_json, vp.data_criacao, vp.data_modificacao, metadados_json, vp.versao
    ))
    conn.commit()


def salvar_secao_gpkg(conn, nome: str, sec: V.Secao) -> None:
    """Salva seção no GeoPackage."""
    sec_json = json.dumps(V.secao_para_dict(sec), ensure_ascii=False)
    conn.execute(f"""
        INSERT OR REPLACE INTO {GPKG_VIAS_SECOES_TABLE} (nome, secao_json)
        VALUES (?, ?)
    """, (nome, sec_json))
    conn.commit()


def carregar_vias_gpkg(conn) -> Tuple[Dict[str, ViaPersistida], Dict[str, V.Secao]]:
    """Carrega vias e seções do GeoPackage."""
    from shapely.wkb import loads
    
    vias = {}
    cur = conn.execute(f"SELECT * FROM {GPKG_VIAS_TABLE}")
    for row in cur:
        uid, nome, secao, eixo_wkb, raio, passo, lbo, hatch, alcas, tipo, \
        placa_larg, afast, sinal_json, eixo_uid, comprimento, alcas_lista_json, \
        data_criacao, data_modificacao, metadados_json, versao = row
        
        eixo_geom = loads(eixo_wkb)
        eixo = list(eixo_geom.coords)
        
        vp = ViaPersistida(
            uid=uid, nome=nome, secao=secao, eixo=eixo, raio=raio, passo=passo,
            lbo=lbo, hatch=bool(hatch), alcas=bool(alcas), tipo=tipo,
            placa_larg=placa_larg, afast=afast,
            sinal=json.loads(sinal_json) if sinal_json else None,
            eixo_uid=eixo_uid, comprimento=comprimento,
            alcas_lista=json.loads(alcas_lista_json) if alcas_lista_json else [],
            data_criacao=data_criacao, data_modificacao=data_modificacao,
            metadados=json.loads(metadados_json) if metadados_json else {},
            versao=versao,
        )
        vias[nome] = vp
    
    secoes = {}
    cur = conn.execute(f"SELECT nome, secao_json FROM {GPKG_VIAS_SECOES_TABLE}")
    for row in cur:
        nome, sec_json = row
        secoes[nome] = V.secao_de_dict(json.loads(sec_json))
    
    return vias, secoes


# ============================================================
# 5. FUNÇÕES DE ALTO NÍVEL PARA INTEGRAÇÃO
# ============================================================

def exportar_vias_para_sidecar(model, caminho: str) -> Tuple[int, int]:
    """Exporta todas as vias do modelo para sidecar JSON."""
    vias, secs = model.vias, model.vias_secoes
    sc = SidecarVias(
        secoes={n: V.secao_para_dict(s) for n, s in secs.items()},
    )
    for nome, defn in vias.items():
        sc.vias[nome] = via_para_persistida(nome, defn)
    
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(sc.to_json())
    
    return len(vias), len(secs)


def importar_vias_de_sidecar(model, caminho: str) -> Tuple[int, int]:
    """Importa vias de sidecar JSON para o modelo."""
    with open(caminho, encoding="utf-8") as f:
        sc = SidecarVias.from_json(f.read())
    
    if not hasattr(model, "vias"):
        model.vias = {}
    if not hasattr(model, "vias_secoes"):
        model.vias_secoes = {}
    
    for nome, vp in sc.vias.items():
        model.vias[nome] = persistida_para_via(vp)
    for nome, sec_dict in sc.secoes.items():
        model.vias_secoes[nome] = V.secao_de_dict(sec_dict)
    
    return len(sc.vias), len(sc.secoes)


def sincronizar_uids_dxf(model, entidades_uids: Dict[str, str]) -> int:
    """Sincroniza UIDs das vias com as entidades do eixo no DXF.
    
    entidades_uids: {eid: uid} mapeamento de entidade -> UID lido do DXF.
    Retorna número de vias sincronizadas.
    """
    count = 0
    for nome, defn in model.vias.items():
        eixo_id = defn.get("eixo_id")
        if eixo_id and eixo_id in entidades_uids:
            defn["uid"] = entidades_uids[eixo_id]
            count += 1
    return count


# ============================================================
# 6. REAPLICAÇÃO AUTOMÁTICA DE VIA SINAL (pós-import)
# ============================================================

def reaplicar_sinalizacao(model, adapter, vias_secoes) -> List[str]:
    """Reaplica VIA SINAL para todas as vias que têm config 'sinal'.
    
    Deve ser chamado após importação DXF/GPKG.
    Retorna lista de mensagens de log.
    """
    out = []
    vias = getattr(model, "vias", {})
    
    for nome, defn in vias.items():
        cfg = defn.get("sinal")
        if not cfg:
            continue
        sec_dict = vias_secoes.get(defn.get("secao"))
        if sec_dict is None:
            out.append(f"AVISO: Via {nome}: secao '{defn.get('secao')}' nao encontrada; sinalizacao nao reaplicada.")
            continue
        
        # Converter dict para objeto Secao se necessário
        if isinstance(sec_dict, V.Secao):
            sec = sec_dict
        else:
            sec = V.secao_de_dict(sec_dict)
        
        # Verificar se já existem marcas desenhadas (evita duplicação)
        existentes = model.via_sinal_ids.get(nome, []) if hasattr(model, "via_sinal_ids") else []
        existentes_vivas = [i for i in existentes if i in getattr(model, "entities", {})]
        if existentes_vivas:
            continue
        
        # Garantir que cfg tem todas as chaves esperadas por S.marcas (defaults do configurar)
        cfg_completo = {
            "eixo": cfg.get("eixo", "LFO-1"),
            "lms": cfg.get("lms", "LMS-2"),
            "lbo": cfg.get("lbo", True),
            "lfo4": cfg.get("lfo4", False),
            "lco": cfg.get("lco", False),
            "mfr": cfg.get("mfr", False),
            "mfr_tipo": cfg.get("mfr_tipo", "URBANA"),
            "mfe": cfg.get("mfe", False),
            "mfe_tipo": cfg.get("mfe_tipo", "FLUXO"),
            "mfp": cfg.get("mfp", False),
            "mci": cfg.get("mci", False),
            "lre": cfg.get("lre", False),
            "ldp": cfg.get("ldp", False),
            "ftp": cfg.get("ftp", "OFF"),
            "lrv": cfg.get("lrv", False),
            "mcc": cfg.get("mcc", False),
            "mac": cfg.get("mac", False),
            "mae": cfg.get("mae", False),
            "mcf": cfg.get("mcf", False),
            "lca": cfg.get("lca", False),
            "zpa": cfg.get("zpa", False),
            "lpp": cfg.get("lpp", False),
            "mve": cfg.get("mve", False),
            "mer": cfg.get("mer", False),
            "setas": cfg.get("setas", "OFF"),
            "setas_tipo": cfg.get("setas_tipo", "URBANA"),
            "cad": cfg.get("cad"),
            "livre": cfg.get("livre", False),
            "ajustar": cfg.get("ajustar", False),
        }
        
        # Regerar geometria da via
        res = V.gerar(defn["eixo"], sec, defn.get("raio", 0.0), defn.get("passo", 10.0),
                      defn.get("lbo", 0.15), defn.get("alcas", True), defn.get("placas", True),
                      defn.get("tipo", "urbana"), defn.get("placa_larg", 0.50), 1000.0, defn.get("afast"))
        
        # Reaplicar marcas
        ms = S.marcas(res, sec, cfg_completo, defn.get("lbo", 0.15))
        
        # Desenhar (usa lógica similar a via_sinal_cmd.desenhar)
        from core import via_cmd as C
        old_layer = model.current_layer
        ids = []
        try:
            for m in ms:
                if m.get("pendente") or m.get("zebrado"):
                    continue
                model.current_layer = C._camada(model, S.CAMADA[m["tipo"]], S.COR[m["tipo"]])
                for poly in m["poligonos"]:
                    ids.append(model.hatch(poly, "SOLID", 45.0, 5.0))
                if m.get("zebrado"):
                    model.current_layer = C._camada(model, S.CAMADA["ZPA"], S.COR["ZPA"])
                    for poly in m["poligonos"]:
                        ids.append(model.hatch(poly, "LINES", m.get("angulo", 45.0), m.get("espacamento", 0.50)))
        finally:
            model.current_layer = old_layer
        
        # Atualizar IDs de sinalização
        if not hasattr(model, "via_sinal_ids"):
            model.via_sinal_ids = {}
        model.via_sinal_ids[nome] = ids
        
        # Sincronizar adaptador
        if adapter and hasattr(adapter, "add"):
            for i in ids:
                adapter.add(i)
        
        out.append(f"VIA SINAL {nome}: {len(ids)} marcas reaplicadas automaticamente.")
    
    return out


if __name__ == "__main__":
    # Teste rápido
    vp = ViaPersistida(
        uid=_gerar_uid(),
        nome="AV1",
        secao="LOCAL2F",
        eixo=[(0, 0), (100, 0)],
        raio=0, passo=10, lbo=0.15, hatch=True,
    )
    print("ViaPersistida:", json.dumps(persistida_para_via(vp), ensure_ascii=False, indent=1))
    
    # Sidecar
    sc = SidecarVias(vias={"AV1": vp})
    print("\nSidecar JSON:", sc.to_json())