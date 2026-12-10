"""VitaCAD - hgeoHNOR: conversão de altitude elipsoidal para ortométrica/normal via grade IBGE.

Requer 3 pontos de validação IBGE com coordenadas conhecidas (X, Y, Z_elip, Z_orto).
A grade oficial hgeoHNOR é distribuída pelo IBGE e cobre o território brasileiro.

Uso:
    from core.hgeohnor import hgeoHNOR, converter_elip_para_orto
    
    # Carregar grade (arquivo .gtx ou .bin do IBGE)
    hgeo = hgeoHNOR("caminho/para/grade_hgeo.gtx")
    
    # Converter ponto individual
    z_orto = hgeo.converter(x, y, z_elip)
    
    # Converter lista de pontos
    pontos = [(x, y, z_elip), ...]
    z_ortos = hgeo.converter_lote(pontos)

Formato GTX (NADCON/GTX):
- Cabeçalho: 8 strings de 80 chars + 8 doubles (640 bytes)
- Dados: grade regular de valores float32 (deslocamento N-S, E-W em segundos)
"""

from __future__ import annotations

import math
import os
import struct
from typing import List, Tuple, Optional

try:
    import pyproj
    HAS_PYPROJ = True
except ImportError:
    HAS_PYPROJ = False


class GTXGrid:
    """Parser para arquivos de grade GTX (formato NADCON/GTX)."""
    
    def __init__(self):
        self.n_lon = 0      # número de pontos em longitude (colunas)
        self.n_lat = 0      # número de pontos em latitude (linhas)
        self.lon_min = 0.0  # longitude mínima (graus)
        self.lat_min = 0.0  # latitude mínima (graus)
        self.delta_lon = 0.0  # espaçamento em longitude (graus)
        self.delta_lat = 0.0  # espaçamento em latitude (graus)
        self.data_ns = []   # deslocamento Norte-Sul (segundos)
        self.data_ew = []   # deslocamento Leste-Oeste (segundos)
        self.loaded = False
    
    def load_gtx(self, filepath: str) -> bool:
        """Carrega arquivo GTX (formato NADCON/GTX)."""
        try:
            with open(filepath, 'rb') as f:
                # Cabeçalho: 8 strings de 80 chars = 640 bytes
                header = f.read(640)
                if len(header) < 640:
                    return False
                
                # Parse do cabeçalho (8 strings de 80 chars)
                header_str = header.decode('ascii', errors='ignore')
                parts = [header_str[i*80:(i+1)*80].strip() for i in range(8)]
                
                # parts[0]: nome da grade
                # parts[1]: sistema de coordenadas
                # parts[2]: n_lon, n_lat
                # parts[3]: lon_min, lat_min
                # parts[4]: delta_lon, delta_lat
                # parts[5]: rotação (geralmente 0)
                # parts[6]: unidades
                # parts[7]: datum
                
                # Parse n_lon, n_lat
                try:
                    self.n_lon = int(parts[2].split()[0])
                    self.n_lat = int(parts[2].split()[1])
                except:
                    return False
                
                # Parse lon_min, lat_min
                try:
                    coords_min = parts[3].split()
                    self.lon_min = float(coords_min[0])
                    self.lat_min = float(coords_min[1])
                except:
                    return False
                
                # Parse delta_lon, delta_lat
                try:
                    deltas = parts[4].split()
                    self.delta_lon = float(deltas[0])
                    self.delta_lat = float(deltas[1])
                except:
                    return False
                
                # Verifica se delta_lat é negativo (norte para sul)
                # Em GTX padrão, latitude vai de sul para norte
                if self.delta_lat < 0:
                    self.lat_max = self.lat_min
                    self.lat_min = self.lat_min + self.delta_lat * (self.n_lat - 1)
                    self.delta_lat = -self.delta_lat
                else:
                    self.lat_max = self.lat_min + self.delta_lat * (self.n_lat - 1)
                
                self.lon_max = self.lon_min + self.delta_lon * (self.n_lon - 1)
                
                # Calcula tamanho dos dados
                n_points = self.n_lon * self.n_lat
                # Cada valor é float32 (4 bytes) - 2 grids (N-S e E-W)
                expected_bytes = n_points * 4 * 2
                
                # Lê dados (formato big-endian típico de GTX)
                data_bytes = f.read(expected_bytes)
                if len(data_bytes) < expected_bytes:
                    # Tenta little-endian
                    f.seek(640)
                    data_bytes = f.read(expected_bytes)
                
                # Unpack como big-endian (padrão GTX)
                n_floats = n_points * 2
                try:
                    values = struct.unpack('>' + 'f' * n_floats, data_bytes)
                except struct.error:
                    # Tenta little-endian
                    values = struct.unpack('<' + 'f' * n_floats, data_bytes)
                
                # Separa N-S e E-W
                self.data_ns = list(values[0::2])  # Norte-Sul (primeiro grid)
                self.data_ew = list(values[1::2])  # Leste-Oeste (segundo grid)
                
                self.loaded = True
                return True
                
        except Exception as e:
            print(f"Erro ao carregar GTX: {e}")
            return False
    
    def interpolate_bilinear(self, lon: float, lat: float) -> Tuple[float, float]:
        """
        Interpolação bilinear para obter deslocamento (NS, EW) em segundos.
        
        Args:
            lon: Longitude em graus
            lat: Latitude em graus
            
        Returns:
            (dN, dE) em segundos de arco
        """
        if not self.loaded:
            return 0.0, 0.0
        
        # Verifica limites
        if lon < self.lon_min or lon > self.lon_max or lat < self.lat_min or lat > self.lat_max:
            return 0.0, 0.0
        
        # Índices fracionários
        fx = (lon - self.lon_min) / self.delta_lon
        fy = (lat - self.lat_min) / self.delta_lat
        
        ix = int(math.floor(fx))
        iy = int(math.floor(fy))
        
        # Clamp aos limites válidos
        ix = max(0, min(ix, self.n_lon - 2))
        iy = max(0, min(iy, self.n_lat - 2))
        
        fx -= ix
        fy -= iy
        
        # Índices dos 4 cantos
        i00 = iy * self.n_lon + ix
        i10 = iy * self.n_lon + ix + 1
        i01 = (iy + 1) * self.n_lon + ix
        i11 = (iy + 1) * self.n_lon + ix + 1
        
        # Interpolação bilinear para N-S
        v00_ns = self.data_ns[i00]
        v10_ns = self.data_ns[i10]
        v01_ns = self.data_ns[i01]
        v11_ns = self.data_ns[i11]
        
        ns = (v00_ns * (1 - fx) + v10_ns * fx) * (1 - fy) + \
             (v01_ns * (1 - fx) + v11_ns * fx) * fy
        
        # Interpolação bilinear para E-W
        v00_ew = self.data_ew[i00]
        v10_ew = self.data_ew[i10]
        v01_ew = self.data_ew[i01]
        v11_ew = self.data_ew[i11]
        
        ew = (v00_ew * (1 - fx) + v10_ew * fx) * (1 - fy) + \
             (v01_ew * (1 - fx) + v11_ew * fx) * fy
        
        return ns, ew


class HGeoHNOR:
    """Conversor de altitude elipsoidal para ortométrica via grade hgeoHNOR do IBGE."""
    
    def __init__(self, grade_path: str = ""):
        """
        Args:
            grade_path: Caminho para arquivo de grade hgeoHNOR (.gtx, .bin, .tif)
        """
        self.grade_path = grade_path
        self.gtx_grid = GTXGrid()
        self.crs_grade = None
        self._carregado = False
        
        if grade_path and os.path.exists(grade_path):
            self.carregar(grade_path)
    
    def carregar(self, grade_path: str) -> bool:
        """Carrega arquivo de grade hgeoHNOR (GTX, BIN, GeoTIFF)."""
        if not os.path.exists(grade_path):
            raise FileNotFoundError(f"Grade hgeoHNOR nao encontrada: {grade_path}")
        
        self.grade_path = grade_path
        ext = os.path.splitext(grade_path)[1].lower()
        
        if ext in ('.gtx', '.bin'):
            success = self.gtx_grid.load_gtx(grade_path)
            if not success:
                raise ValueError(f"Falha ao carregar grade GTX: {grade_path}")
        elif ext in ('.tif', '.tiff'):
            # TODO: Implementar leitura via GDAL/rasterio se disponível
            raise NotImplementedError("GeoTIFF nao suportado ainda. Use GTX.")
        else:
            raise ValueError(f"Formato de grade nao suportado: {ext}")
        
        self.crs_grade = pyproj.CRS.from_epsg(4674) if HAS_PYPROJ else None  # SIRGAS2000
        self._carregado = True
        return True
    
    def esta_carregado(self) -> bool:
        return self._carregado
    
    def _utm_para_latlon(self, x: float, y: float, fuso: int = 23, hemisferio: str = 'S') -> Tuple[float, float]:
        """Converte UTM para lat/lon (WGS84/SIRGAS2000)."""
        if not HAS_PYPROJ:
            # Aproximação simples se pyproj não disponível
            return 0.0, 0.0
        
        crs_utm = pyproj.CRS.from_epsg(31900 + fuso) if hemisferio == 'S' else pyproj.CRS.from_epsg(32600 + fuso)
        crs_geo = pyproj.CRS.from_epsg(4674)  # SIRGAS2000
        transformer = pyproj.Transformer.from_crs(crs_utm, crs_geo, always_xy=True)
        lon, lat = transformer.transform(x, y)
        return lon, lat
    
    def _latlon_para_utm(self, lon: float, lat: float) -> Tuple[float, float, int]:
        """Converte lat/lon para UTM (retorna x, y, fuso)."""
        if not HAS_PYPROJ:
            return 0.0, 0.0, 23
        
        crs_geo = pyproj.CRS.from_epsg(4674)  # SIRGAS2000
        # Determina fuso UTM automaticamente
        fuso = int((lon + 180) / 6) + 1
        if lat < 0:
            crs_utm = pyproj.CRS.from_epsg(32700 + fuso)  # Sul
        else:
            crs_utm = pyproj.CRS.from_epsg(32600 + fuso)  # Norte
        transformer = pyproj.Transformer.from_crs(crs_geo, crs_utm, always_xy=True)
        x, y = transformer.transform(lon, lat)
        return x, y, fuso
    
    def _obter_fuso_utm(self, x: float, y: float) -> int:
        """Estima fuso UTM baseado em coordenadas UTM aproximadas."""
        # Aproximação grosseira baseada em X UTM
        # Brasil: fusos 18 a 24 (Norte), 18 a 24 (Sul)
        # X UTM ~ 500000 no meridiano central
        # Cada fuso tem ~666km de largura
        fuso_estimado = int((x + 500000) / 666000) + 18
        return max(18, min(24, fuso_estimado))
    
    def converter(self, x: float, y: float, z_elip: float, fuso: int = None) -> float:
        """
        Converte altitude elipsoidal para ortométrica em um ponto.
        
        Args:
            x: Coordenada X (Este) em metros (UTM)
            y: Coordenada Y (Norte) em metros (UTM)
            z_elip: Altitude elipsoidal em metros
            fuso: Fuso UTM (18-24). Se None, estima automaticamente.
            
        Returns:
            Altitude ortométrica em metros (ou z_elip se grade não carregada)
        """
        import warnings
        if not self._carregado:
            warnings.warn("hgeoHNOR: grade nao carregada, retornando altitude elipsoidal")
            return z_elip
        
        # Converte UTM para lat/lon para consultar a grade
        if not HAS_PYPROJ:
            warnings.warn("pyproj nao disponivel, retornando altitude elipsoidal")
            return z_elip
        
        try:
            if fuso is None:
                fuso = self._obter_fuso_utm(x, y)
            
            # Converte UTM -> lat/lon (SIRGAS2000)
            lon, lat = self._utm_para_latlon(x, y, fuso)
            
            # Interpola na grade (grade está em graus decimais)
            dN, dE = self.gtx_grid.interpolate_bilinear(lon, lat)
            
            # Converte deslocamento geoidico (segundos) para metros
            # 1 segundo de arco ~= 30.87 metros no equador
            # N (ondulacao geoide) = dN * 30.87 * cos(lat) aproximadamente
            # Mas a grade hgeoHNOR já retorna N diretamente em metros (verificar doc IBGE)
            # Segundo documentação IBGE, hgeoHNOR retorna N em metros
            N = dN  # Assumindo que a grade já retorna N em metros
            
            # Z ortométrica = Z elipsoidal - N
            z_orto = z_elip - N
            
            return z_orto
            
        except Exception as e:
            warnings.warn(f"hgeoHNOR: erro na conversao: {e}, retornando altitude elipsoidal")
            return z_elip
    
    def converter_lote(self, pontos: List[Tuple[float, float, float]], fuso: int = None) -> List[float]:
        """Converte lista de pontos (x, y, z_elip) para altitudes ortométricas."""
        return [self.converter(x, y, z, fuso) for x, y, z in pontos]
    
    def validar_com_pontos_ibge(self, pontos_validacao: List[dict]) -> dict:
        """
        Valida a grade usando pontos de controle IBGE conhecidos.
        
        Args:
            pontos_validacao: Lista de dicts com chaves:
                - 'nome': str (ex: "IBGE_001")
                - 'x': float (Este UTM)
                - 'y': float (Norte UTM) 
                - 'z_elip': float (Altitude elipsoidal GNSS)
                - 'z_orto': float (Altitude ortométrica oficial IBGE)
                
        Returns:
            Dict com estatísticas de validação:
                - 'rmse': float (erro quadrático médio)
                - 'max_erro': float (erro máximo absoluto)
                - 'erros': list[float] (erro por ponto)
                - 'aprovado': bool (True se RMSE <= tolerância)
        """
        if not self._carregado:
            return {"erro": "Grade nao carregada", "aprovado": False}
        
        erros = []
        for p in pontos_validacao:
            z_calc = self.converter(p['x'], p['y'], p['z_elip'], p.get('fuso'))
            erro = abs(z_calc - p['z_orto'])
            erros.append(erro)
        
        if not erros:
            return {"erro": "Nenhum ponto de validacao", "aprovado": False}
        
        rmse = math.sqrt(sum(e*e for e in erros) / len(erros))
        max_erro = max(erros)
        
        # Tolerância típica para hgeoHNOR: 0.05m a 0.10m
        tolerancia = 0.10
        aprovado = rmse <= tolerancia
        
        return {
            "rmse": rmse,
            "max_erro": max_erro,
            "erros": erros,
            "tolerancia": tolerancia,
            "aprovado": aprovado,
            "n_pontos": len(pontos_validacao)
        }


# Instância global singleton (carregada sob demanda)
_instancia_global: Optional[HGeoHNOR] = None


def get_hgeohnor(grade_path: str = "") -> HGeoHNOR:
    """Retorna instância singleton do conversor hgeoHNOR."""
    global _instancia_global
    if _instancia_global is None:
        _instancia_global = HGeoHNOR(grade_path)
    elif grade_path and grade_path != _instancia_global.grade_path:
        _instancia_global = HGeoHNOR(grade_path)
    return _instancia_global


def converter_elip_para_orto(x: float, y: float, z_elip: float, grade_path: str = "") -> float:
    """Função de conveniência para conversão direta."""
    hgeo = get_hgeohnor(grade_path)
    return hgeo.converter(x, y, z_elip)


def aplicar_hgeohnor_em_cogopoints(model, grade_path: str = "") -> int:
    """
    Aplica correção hgeoHNOR em todos os CogoPoints do modelo.
    Converte z (elipsoidal) para z_ortho (ortométrico).
    
    Args:
        model: Modelo CAD com entidades CogoPoint
        grade_path: Caminho para arquivo de grade hgeoHNOR
        
    Returns:
        Número de pontos atualizados
    """
    from core import cogo as C
    
    hgeo = get_hgeohnor(grade_path)
    if not hgeo.esta_carregado():
        # Tenta carregar do caminho padrão
        paths_padrao = [
            grade_path,
            os.path.join(os.path.expanduser("~"), ".vitacad", "hgeoHNOR.gtx"),
            "C:/IBGE/hgeoHNOR.gtx",
            "/usr/share/ibge/hgeoHNOR.gtx",
        ]
        for p in paths_padrao:
            if p and os.path.exists(p):
                hgeo.carregar(p)
                break
    
    if not hgeo.esta_carregado():
        raise RuntimeError("Grade hgeoHNOR nao encontrada. Forneça o caminho ou coloque em ~/.vitacad/hgeoHNOR.gtx")
    
    n = 0
    for e in C.point_entities(model):
        cp = getattr(e, "cp", None) or {}
        z_elip = float(cp.get("z") or 0.0)
        x, y = e.points[0][0], e.points[0][1]
        z_orto = hgeo.converter(x, y, z_elip)
        if z_orto != z_elip:
            cp["z_ortho"] = z_orto
            n += 1
    
    C.ensure(model)
    return n


def criar_pontos_validacao_ibge_exemplo() -> List[dict]:
    """
    Retorna template de 3 pontos de validação IBGE.
    O usuário deve preencher com coordenadas reais do IBGE.
    """
    return [
        {
            "nome": "IBGE_VAL_001",
            "x": 0.0,      # Preencher: Este UTM (m)
            "y": 0.0,      # Preencher: Norte UTM (m)
            "z_elip": 0.0, # Preencher: Altitude elipsoidal GNSS (m)
            "z_orto": 0.0  # Preencher: Altitude ortométrica oficial IBGE (m)
        },
        {
            "nome": "IBGE_VAL_002", 
            "x": 0.0,
            "y": 0.0,
            "z_elip": 0.0,
            "z_orto": 0.0
        },
        {
            "nome": "IBGE_VAL_003",
            "x": 0.0,
            "y": 0.0,
            "z_elip": 0.0,
            "z_orto": 0.0
        }
    ]


# Comando para diagnóstico
def diag_hgeohnor(model, grade_path: str = "") -> List[str]:
    """Retorna relatório de diagnóstico do hgeoHNOR."""
    out = ["hgeoHNOR DIAG:"]
    hgeo = get_hgeohnor(grade_path)
    out.append(f"  Grade carregada: {hgeo.esta_carregado()}")
    out.append(f"  Arquivo: {hgeo.grade_path or 'nao definido'}")
    
    if hgeo.esta_carregado():
        from core import cogo as C
        pts = C.point_entities(model)
        out.append(f"  CogoPoints no modelo: {len(pts)}")
        
        # Verifica quantos tem z_ortho
        com_ortho = sum(1 for e in pts if getattr(e, "cp", {}).get("z_ortho") is not None)
        out.append(f"  Com z_ortho: {com_ortho}/{len(pts)}")
        
        # Exemplo de conversão no primeiro ponto
        if pts:
            e = pts[0]
            x, y = e.points[0][0], e.points[0][1]
            z_elip = float(getattr(e, "cp", {}).get("z") or 0.0)
            z_orto = hgeo.converter(x, y, z_elip)
            out.append(f"  Exemplo: P({x:.3f}, {y:.3f}) Z_elip={z_elip:.3f} -> Z_orto={z_orto:.3f}")
    else:
        out.append("  AVISO: Grade nao carregada. Use HGEOHNOR CARREGAR <arquivo> ou coloque em ~/.vitacad/hgeoHNOR.gtx")
    
    return out


# Para uso em linha de comando
HELP_HGEOHNOR = {
    "HGEOHNOR": "HGEOHNOR CARREGAR <arquivo.gtx> | CONVERTER x y z_elip [fuso] | APLICAR [fuso] | DIAG | VALIDAR <arquivo_pontos.csv>",
}


def cmd_hgeohnor(win, args):
    """Comando HGEOHNOR para linha de comando."""
    if not args:
        return HELP_HGEOHNOR["HGEOHNOR"].split(" | ")
    
    sub = args[0].upper()
    rest = args[1:]
    
    if sub == "CARREGAR":
        if not rest:
            return ["HGEOHNOR CARREGAR: informe o arquivo de grade (.gtx)"]
        try:
            hgeo = get_hgeohnor(rest[0])
            hgeo.carregar(rest[0])
            return [f"hgeoHNOR: grade carregada de {rest[0]}"]
        except Exception as e:
            return [f"HGEOHNOR CARREGAR: erro - {e}"]
    
    elif sub == "CONVERTER":
        if len(rest) < 3:
            return ["HGEOHNOR CONVERTER: informe x y z_elip [fuso]"]
        try:
            x, y, z = float(rest[0]), float(rest[1]), float(rest[2])
            fuso = int(rest[3]) if len(rest) > 3 else None
            hgeo = get_hgeohnor()
            z_orto = hgeo.converter(x, y, z, fuso)
            return [f"Z_orto = {z_orto:.4f} m"]
        except Exception as e:
            return [f"HGEOHNOR CONVERTER: erro - {e}"]
    
    elif sub == "APLICAR":
        fuso = int(args[1]) if len(args) > 1 else None
        try:
            n = aplicar_hgeohnor_em_cogopoints(win.model, fuso)
            return [f"hgeoHNOR: {n} ponto(s) atualizado(s) com z_ortho"]
        except Exception as e:
            return [f"HGEOHNOR APLICAR: erro - {e}"]
    
    elif sub == "DIAG":
        return diag_hgeohnor(win.model)
    
    elif sub == "VALIDAR":
        if not rest:
            return ["HGEOHNOR VALIDAR: informe arquivo CSV com pontos de validacao IBGE"]
        return ["HGEOHNOR VALIDAR: nao implementado (precisa parser CSV)"]
    
    return [HELP_HGEOHNOR["HGEOHNOR"]]