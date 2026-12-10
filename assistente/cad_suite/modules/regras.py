"""Catálogo executável de regras (subconjunto implementado do R-001…R-100)."""
from .modelos import Status, Verificacao


def _v(regra, criterio, ok, detalhe):
    return Verificacao(regra, criterio, Status.APROVADO if ok else Status.REPROVADO, detalhe)


def r001_iluminacao(area_piso: float, area_janela: float) -> Verificacao:
    """Somente ambientes habitáveis (sala, dormitórios, cozinha)."""
    req = area_piso / 6.0
    return _v("R-001", "área de janela >= área do piso / 6",
              area_janela >= req, f"janela {area_janela:.2f} m² vs mínimo {req:.2f} m²")


def r002_ventilacao(area_piso: float, area_abertura: float) -> Verificacao:
    req = area_piso / 12.0
    return _v("R-002", "ventilação permanente >= área / 12",
              area_abertura >= req, f"abertura {area_abertura:.2f} vs mínimo {req:.2f} m²")


def r_banheiro_ventilacao(area_abertura: float, exaustao_mecanica: bool = False) -> Verificacao:
    """Regra específica de banheiro (NÃO usa o 1/6 geral):
    abertura >= 0,36 m² (típico municipal) OU exaustão mecânica declarada."""
    if exaustao_mecanica:
        return Verificacao("R-002", "banheiro: exaustão mecânica declarada",
                           Status.ALERTA, "admitida em alguns códigos municipais — confirmar")
    return _v("R-002", "banheiro: abertura de ventilação >= 0,36 m²",
              area_abertura >= 0.36,
              f"abertura {area_abertura:.2f} m² vs mínimo 0,36 m²")


def r003_dormitorio(area: float, menor_dim: float) -> Verificacao:
    ok = area >= 8.0 and menor_dim >= 2.50
    return _v("R-003", "dormitório >= 8 m² e menor dim >= 2,50 m",
              ok, f"área {area:.2f} m², menor dim {menor_dim:.2f} m")


def r004_banheiro(area: float) -> Verificacao:
    return _v("R-004", "banheiro >= 1,5 m²", area >= 1.5, f"área {area:.2f} m²")


def r005_corredor(largura: float) -> Verificacao:
    return _v("R-005", "corredor >= 0,90 m", largura >= 0.90, f"largura {largura:.2f} m")


def r015_escada(piso: float, espelho: float) -> Verificacao:
    blondel = piso + 2 * espelho
    ok = (0.28 <= piso <= 0.32) and (0.16 <= espelho <= 0.18) and (0.63 <= blondel <= 0.65)
    return _v("R-015", "piso 0,28-0,32; espelho 0,16-0,18; Blondel 0,63-0,65",
              ok, f"piso {piso:.2f}, espelho {espelho:.2f}, Blondel {blondel:.2f}")


def r022_porta_pcd(vao_livre: float) -> Verificacao:
    return _v("R-022", "vão livre de porta acessível >= 0,80 m",
              vao_livre >= 0.80, f"vão {vao_livre:.2f} m")


def r031_laje(lx_m: float, h_cm: float) -> Verificacao:
    h_min = (lx_m * 100) / 30.0
    return _v("R-031", "h laje >= lx/30", h_cm >= h_min, f"h {h_cm:.1f} cm vs mín {h_min:.1f} cm")


def r038_pilar(menor_dim_cm: float) -> Verificacao:
    return _v("R-038", "pilar menor dim >= 14 cm", menor_dim_cm >= 14, f"{menor_dim_cm:.0f} cm")


def r046_iluminacao_eletrica(area_m2: float) -> float:
    """Potência mínima de iluminação (VA) conforme NBR 5410."""
    import math
    va = 100.0
    resto = area_m2 - 6.0
    if resto > 0:
        va += 60.0 * math.ceil(resto / 4.0)
    return va


def r047_tug_por_perimetro(perimetro_m: float) -> int:
    """Número mínimo de TUGs: 1 por 5 m ou fração de perímetro."""
    import math
    return math.ceil(perimetro_m / 5.0)


def r060_pressao_max(kpa: float) -> Verificacao:
    return _v("R-060", "pressão <= 400 kPa", kpa <= 400, f"{kpa:.0f} kPa")


def r060_pressao_min(kpa: float) -> Verificacao:
    return _v("R-060", "pressão dinâmica >= 5 kPa", kpa >= 5, f"{kpa:.0f} kPa")


def r063_declividade_esgoto(dn_mm: float, decl_pct: float) -> Verificacao:
    min_pct = 3.0 if dn_mm <= 50 else (2.0 if dn_mm <= 75 else 1.0)
    return _v("R-063", f"declividade mínima para DN {dn_mm:.0f}",
              decl_pct >= min_pct, f"{decl_pct:.1f}% vs mín {min_pct:.1f}%")


def r078_fossa_septica(n: int, c: float, tfp: float, k: float, lfx: float) -> float:
    """Volume útil da fossa (L) — NBR 7229: V = N·C·Tfp + K·Lfx."""
    return n * c * tfp + k * lfx


def r094_raio_minimo(v_kmh: float, raio_m: float, e: float = 0.08, f: float = 0.15) -> Verificacao:
    rmin = v_kmh ** 2 / (127 * (e + f))
    return _v("R-094", "raio >= raio mínimo", raio_m >= rmin,
              f"R {raio_m:.0f} m vs Rmín {rmin:.0f} m")
