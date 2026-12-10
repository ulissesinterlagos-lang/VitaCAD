"""VitaCAD - trafego_cmd (Bloco IV-F): comando TRAFEGO.
Subcomandos: DVU, DVP, LRV, LOS, SWEPT, SEMAFORO, INTERSECAO_VALIDAR, VEICULOS_LISTA, CAPACIDADE, DIAG.
"""
import sys
import traceback
import json
import math

from model import trafego as T


HELP = [
    "TRAFEGO DVU <velocidade_kmh> <visibilidade_disponivel_m>              -- verifica proibição de ultrapassagem (MBST Vol. IV)",
    "TRAFEGO DVP <velocidade_kmh> [t_reacao=2.5] [atrito=auto] [gradiente=0] -- calcula DVP analítico (DNIT/ABNT)",
    "TRAFEGO LRV <velocidade_kmh>                                           -- largura e cadência da LRV (MBST Vol. IV)",
    "TRAFEGO LOS PISTA_SIMPLES <fluxo_total> <fluxo_dir_principal> [n_faixas=1] [largura=3.5] [vel_livre=80] [pesados=0.1] [terreno=plano] [dist_dir=0.6]",
    "TRAFEGO LOS MULTIPLAS_FAIXAS <fluxo_sentido> <n_faixas> [largura=3.5] [vel_livre=100] [pesados=0.1] [terreno=plano]",
    "TRAFEGO LOS AUTOESTRADA <fluxo> <n_faixas> [largura=3.6] [vel_livre=110] [pesados=0.12]",
    "TRAFEGO LOS SEMAFORO <fluxos_json> <saturacoes_json> [ciclo=120] [perdido=4] [min_verde=7]",
    "TRAFEGO LOS NAO_SEMAFORO <fluxo> <capacidade>",
    "TRAFEGO SWEPT <veiculo_codigo> <caminho_json> [velocidade=20]          -- veiculo_codigo: VP, CO, O, SR, RE, O-14, O-18, C-30, BITREM, RODOTREM, ONIBUS_URBANO",
    "TRAFEGO SEMAFORO <fluxos_json> <saturacoes_json> [ciclo=120] [perdido=4] [min_verde=7] -- calcula ciclo semafórico (Webster)",
    "TRAFEGO INTERSECAO_VALIDAR <intersecao_json>                           -- valida geometria básica (DNIT IPR 718)",
    "TRAFEGO VEICULOS_LISTA                                                 -- lista veículos de projeto disponíveis",
    "TRAFEGO CAPACIDADE <n_faixas> [largura=3.5] [vel_livre=80] [terreno=plano] [pesados=0.1] [exclusiva=false]",
    "TRAFEGO DIAG                                                           -- diagnóstico interno",
    "TRAFEGO REFRESH                                                        -- reconstrói itens da cena (se houver)",
]


def _parse_float(s: str, default: float) -> float:
    try:
        return float(s.replace(",", "."))
    except Exception:
        return default


def _parse_int(s: str, default: int) -> int:
    try:
        return int(s)
    except Exception:
        return default


def _parse_bool(s: str, default: bool) -> bool:
    sl = s.lower()
    if sl in ("true", "1", "sim", "on", "yes", "y"):
        return True
    if sl in ("false", "0", "nao", "não", "off", "no", "n"):
        return False
    return default


def executar_dvu(win, args):
    if len(args) < 2:
        return ["TRAFEGO DVU: informe velocidade_kmh e visibilidade_disponivel_m"]
    v = _parse_int(args[0], 0)
    vis = _parse_float(args[1], 0.0)
    if v <= 0:
        return ["Velocidade deve ser > 0"]
    try:
        proibida, msg = T.verificar_proibicao_ultrapassagem(v, vis)
        win.commands.push_undo()
        return [msg, f"Resultado: {'PROIBIR' if proibida else 'PERMITIR'} ultrapassagem"]
    except ValueError as e:
        return [f"Erro: {e}"]


def executar_dvp(win, args):
    if len(args) < 1:
        return ["TRAFEGO DVP: informe velocidade_kmh [t_reacao=2.5] [atrito=auto] [gradiente=0]"]
    v = _parse_float(args[0], 0.0)
    t_r = _parse_float(args[1], 2.5) if len(args) > 1 else 2.5
    atrito_str = args[2] if len(args) > 2 else "auto"
    grad = _parse_float(args[3], 0.0) if len(args) > 3 else 0.0
    
    if v <= 0:
        return ["Velocidade deve ser > 0"]
    
    coef_atrito = None if atrito_str.lower() == "auto" else _parse_float(atrito_str, 0.35)
    usar_tabela = (atrito_str.lower() == "auto")
    
    try:
        res = T.calcular_dvp_analitico(v, t_r, coef_atrito, grad, usar_tabela)
        win.commands.push_undo()
        return [
            f"DVP Total: {res.dvp_total:.2f} m",
            f"  Distância de reação: {res.d_reacao:.2f} m (t_r={res.tempo_reacao_s}s)",
            f"  Distância de frenagem: {res.d_frenagem:.2f} m (f={res.coef_atrito:.3f}, G={res.gradiente:.3f})",
            f"  Método: {res.metodo}",
            f"  Fonte: {res.fonte}",
        ]
    except Exception as e:
        return [f"Erro no cálculo DVP: {e}"]


def executar_lrv(win, args):
    if len(args) < 1:
        return ["TRAFEGO LRV: informe velocidade_kmh"]
    v = _parse_float(args[0], 0.0)
    if v <= 0:
        return ["Velocidade deve ser > 0"]
    
    w = T.largura_lrv(v)
    t, e = T.cadencia_lrv(v)
    faixa = T.rotulo_faixa_velocidade(v)
    validas = T.cadencias_validas(v)
    
    return [
        f"LRV para {v:.0f} km/h ({faixa}):",
        f"  Largura: {w:.2f} m",
        f"  Cadência padrão: traço {t:.1f} m / espaço {e:.1f} m",
        f"  Cadências válidas MBST: {', '.join(f'{a:.1f}/{b:.1f}' for a,b in validas)}",
    ]


def executar_los_pista_simples(win, args):
    if len(args) < 2:
        return ["TRAFEGO LOS PISTA_SIMPLES: fluxo_total fluxo_dir_principal [n_faixas=1] [largura=3.5] [vel_livre=80] [pesados=0.1] [terreno=plano] [dist_dir=0.6]"]
    fluxo_tot = _parse_float(args[0], 0.0)
    fluxo_dir = _parse_float(args[1], 0.0)
    n_faixas = _parse_int(args[2], 1) if len(args) > 2 else 1
    larg = _parse_float(args[3], 3.5) if len(args) > 3 else 3.5
    v_livre = _parse_float(args[4], 80.0) if len(args) > 4 else 80.0
    pesados = _parse_float(args[5], 0.1) if len(args) > 5 else 0.1
    terreno = args[6] if len(args) > 6 else "plano"
    dist_dir = _parse_float(args[7], 0.6) if len(args) > 7 else 0.6
    
    try:
        res = T.calcular_los_rodovia_pista_simples(
            fluxo_tot, fluxo_dir, n_faixas, larg, larg, v_livre, pesados, terreno, dist_dir
        )
        win.commands.push_undo()
        return [
            f"LOS Rodovia Pista Simples: {res.los.value}",
            f"  Indicador: {res.indicador_principal} = {res.valor_indicador:.1f}",
            f"  V/C: {res.v_c_ratio:.3f}" if res.v_c_ratio is not None else "  V/C: N/A",
            f"  Velocidade média: {res.velocidade_media_kmh:.1f} km/h" if res.velocidade_media_kmh else "  Velocidade média: N/A",
            f"  Fluxo: {res.fluxo_veic_h:.0f} veic/h" if res.fluxo_veic_h else "  Fluxo: N/A",
            f"  Capacidade: {res.capacidade_veic_h:.0f} veic/h" if res.capacidade_veic_h else "  Capacidade: N/A",
            f"  Procedimento: {res.procedimento}",
            f"  {res.descricao}",
        ]
    except Exception as e:
        return [f"Erro no cálculo LOS: {e}"]


def executar_los_multiplas_faixas(win, args):
    if len(args) < 2:
        return ["TRAFEGO LOS MULTIPLAS_FAIXAS: fluxo_sentido n_faixas [largura=3.5] [vel_livre=100] [pesados=0.1] [terreno=plano]"]
    fluxo = _parse_float(args[0], 0.0)
    n_faixas = _parse_int(args[1], 0)
    larg = _parse_float(args[2], 3.5) if len(args) > 2 else 3.5
    v_livre = _parse_float(args[3], 100.0) if len(args) > 3 else 100.0
    pesados = _parse_float(args[4], 0.1) if len(args) > 4 else 0.1
    terreno = args[5] if len(args) > 5 else "plano"
    
    if n_faixas <= 0:
        return ["Número de faixas deve ser > 0"]
    
    try:
        res = T.calcular_los_rodovia_multiplas_faixas(
            fluxo, n_faixas, larg, 2.5, 1.0, v_livre, pesados, terreno
        )
        win.commands.push_undo()
        return [
            f"LOS Rodovia Múltiplas Faixas: {res.los.value}",
            f"  Indicador: {res.indicador_principal} = {res.valor_indicador:.2f}",
            f"  V/C: {res.v_c_ratio:.3f}" if res.v_c_ratio is not None else "  V/C: N/A",
            f"  Velocidade média: {res.velocidade_media_kmh:.1f} km/h" if res.velocidade_media_kmh else "  Velocidade média: N/A",
            f"  Densidade: {res.densidade_veic_km_faixa:.2f} veic/km/faixa" if res.densidade_veic_km_faixa else "  Densidade: N/A",
            f"  Fluxo: {res.fluxo_veic_h:.0f} veic/h" if res.fluxo_veic_h else "  Fluxo: N/A",
            f"  Capacidade: {res.capacidade_veic_h:.0f} veic/h" if res.capacidade_veic_h else "  Capacidade: N/A",
            f"  Procedimento: {res.procedimento}",
            f"  {res.descricao}",
        ]
    except Exception as e:
        return [f"Erro no cálculo LOS: {e}"]


def executar_los_autoestrada(win, args):
    if len(args) < 2:
        return ["TRAFEGO LOS AUTOESTRADA: fluxo n_faixas [largura=3.6] [vel_livre=110] [pesados=0.12]"]
    fluxo = _parse_float(args[0], 0.0)
    n_faixas = _parse_int(args[1], 0)
    larg = _parse_float(args[2], 3.6) if len(args) > 2 else 3.6
    v_livre = _parse_float(args[3], 110.0) if len(args) > 3 else 110.0
    pesados = _parse_float(args[4], 0.12) if len(args) > 4 else 0.12
    
    if n_faixas <= 0:
        return ["Número de faixas deve ser > 0"]
    
    try:
        res = T.calcular_los_autoestrada(fluxo, n_faixas, larg, v_livre, pesados)
        win.commands.push_undo()
        return [
            f"LOS Autoestrada: {res.los.value}",
            f"  Indicador: {res.indicador_principal} = {res.valor_indicador:.2f}",
            f"  V/C: {res.v_c_ratio:.3f}" if res.v_c_ratio is not None else "  V/C: N/A",
            f"  Velocidade média: {res.velocidade_media_kmh:.1f} km/h" if res.velocidade_media_kmh else "  Velocidade média: N/A",
            f"  Densidade: {res.densidade_veic_km_faixa:.2f} veic/km/faixa" if res.densidade_veic_km_faixa else "  Densidade: N/A",
            f"  Fluxo: {res.fluxo_veic_h:.0f} veic/h" if res.fluxo_veic_h else "  Fluxo: N/A",
            f"  Capacidade: {res.capacidade_veic_h:.0f} veic/h" if res.capacidade_veic_h else "  Capacidade: N/A",
            f"  Procedimento: {res.procedimento}",
            f"  {res.descricao}",
        ]
    except Exception as e:
        return [f"Erro no cálculo LOS: {e}"]


def executar_los_semaforo(win, args):
    if len(args) < 2:
        return ["TRAFEGO LOS SEMAFORO: fluxos_json saturacoes_json [ciclo=120] [perdido=4] [min_verde=7]"]
    try:
        fluxos = json.loads(args[0])
        saturacoes = json.loads(args[1])
    except json.JSONDecodeError as e:
        return [f"JSON inválido: {e}"]
    
    ciclo = _parse_float(args[2], 120.0) if len(args) > 2 else 120.0
    perdido = _parse_float(args[3], 4.0) if len(args) > 3 else 4.0
    min_verde = _parse_float(args[4], 7.0) if len(args) > 4 else 7.0
    
    try:
        resultados, info = T.calcular_los_intersecao_semaforizada(
            fluxos, saturacoes, perdido, ciclo, min_verde
        )
        win.commands.push_undo()
        out = [f"LOS Interseção Semaforizada: Ciclo = {info['tempo_ciclo_s']:.0f}s ({info['n_fases']} fases)"]
        for mov, res in resultados.items():
            out.append(f"  {mov}: LOS {res.los.value} | Atraso = {res.atraso_medio_s_veic:.1f}s | V/C = {res.v_c_ratio:.3f} | Verde = {res.parametros.get('verde_s', 0):.0f}s")
        out.append(f"  Procedimento: {list(resultados.values())[0].procedimento if resultados else 'N/A'}")
        return out
    except Exception as e:
        return [f"Erro no cálculo LOS semafórico: {e}"]


def executar_los_nao_semaforo(win, args):
    if len(args) < 2:
        return ["TRAFEGO LOS NAO_SEMAFORO: fluxo capacidade"]
    fluxo = _parse_float(args[0], 0.0)
    cap = _parse_float(args[1], 0.0)
    
    try:
        res = T.calcular_los_intersecao_nao_semaforizada(fluxo, cap)
        win.commands.push_undo()
        return [
            f"LOS Interseção Não Semaforizada: {res.los.value}",
            f"  Indicador: {res.indicador_principal} = {res.valor_indicador:.1f}s" if res.valor_indicador != float('inf') else "  Indicador: atraso infinito (saturado)",
            f"  V/C: {res.v_c_ratio:.3f}" if res.v_c_ratio != float('inf') else "  V/C: > 1.0 (saturado)",
            f"  Fluxo: {res.fluxo_veic_h:.0f} veic/h" if res.fluxo_veic_h else "  Fluxo: N/A",
            f"  Capacidade: {res.capacidade_veic_h:.0f} veic/h" if res.capacidade_veic_h else "  Capacidade: N/A",
            f"  Procedimento: {res.procedimento}",
            f"  {res.descricao}",
        ]
    except Exception as e:
        return [f"Erro no cálculo LOS: {e}"]


def executar_swept(win, args):
    if len(args) < 2:
        return ["TRAFEGO SWEPT: veiculo_codigo caminho_json [velocidade=20]"]
    
    veic_codigo = args[0].upper()
    try:
        caminho = json.loads(args[1])
    except json.JSONDecodeError as e:
        return [f"JSON do caminho inválido: {e}"]
    
    vel = _parse_float(args[2], 20.0) if len(args) > 2 else 20.0
    
    # Seleciona veículo
    veiculo = None
    if veic_codigo in ("VP", "CO", "O", "SR", "RE"):
        try:
            cat = T.CategoriaVeiculoDNIT(veic_codigo)
            veiculo = T.VEICULOS_DNIT[cat]
        except (ValueError, KeyError):
            return [f"Veículo DNIT '{veic_codigo}' não encontrado. Use: VP, CO, O, SR, RE"]
    elif veic_codigo in T.VEICULOS_ESPECIAIS:
        esp = T.VEICULOS_ESPECIAIS[veic_codigo]
        # Cria objeto temporário com dados parciais
        veiculo = T.VeiculoProjetoDNIT(
            codigo=T.CategoriaVeiculoDNIT.VP,  # placeholder
            descricao=esp["descricao"],
            comprimento_total_m=esp["comprimento_total_m"],
            largura_m=esp["largura_m"],
            raio_externo_minimo_m=12.0,
            raio_interno_minimo_m=6.0,
            status_validacao=esp["status_validacao"],
            observacoes=esp["observacoes"]
        )
    else:
        return [f"Veículo desconhecido: {veic_codigo}. Disponíveis: VP, CO, O, SR, RE, O-14, O-18, C-30, BITREM, RODOTREM, ONIBUS_URBANO"]
    
    try:
        traj = T.calcular_trajetoria_ackermann(veiculo, caminho, vel)
        win.commands.push_undo()
        
        # Desenha envelope no modelo (como polilinha fechada)
        model = win.model
        if traj.envelope and len(traj.envelope) >= 3:
            # Fecha o polígono
            poly = list(traj.envelope) + [traj.envelope[0]]
            old_layer = model.current_layer
            model.current_layer = model.add_layer("TRAFEGO_SWEEP", 1)  # vermelho
            eid = model.polyline(poly, closed=True)
            model.current_layer = old_layer
            if hasattr(win, 'adapter') and hasattr(win.adapter, 'add'):
                win.adapter.add(eid)
        
        out = [
            f"SWEPT {veic_codigo} ({veiculo.descricao}):",
            f"  Pontos da trajetória: {len(traj.pontos)}",
            f"  Vértices do envelope: {len(traj.envelope)}",
            f"  Tempo total: {traj.tempo_total:.1f}s",
            f"  Velocidade: {traj.velocidade_media_kmh:.1f} km/h",
        ]
        if traj.avisos:
            out.extend([f"  AVISO: {a}" for a in traj.avisos])
        return out
    except Exception as e:
        traceback.print_exc()
        return [f"Erro no swept path: {e}"]


def executar_semaforo(win, args):
    if len(args) < 2:
        return ["TRAFEGO SEMAFORO: fluxos_json saturacoes_json [ciclo=120] [perdido=4] [min_verde=7]"]
    try:
        fluxos = json.loads(args[0])
        saturacoes = json.loads(args[1])
    except json.JSONDecodeError as e:
        return [f"JSON inválido: {e}"]
    
    ciclo = _parse_float(args[2], 120.0) if len(args) > 2 else 120.0
    perdido = _parse_float(args[3], 4.0) if len(args) > 3 else 4.0
    min_verde = _parse_float(args[4], 7.0) if len(args) > 4 else 7.0
    
    try:
        ciclo_obj = T.calcular_tempos_semaforo_webster(fluxos, saturacoes, ciclo, perdido, min_verde)
        erros = ciclo_obj.validar()
        win.commands.push_undo()
        out = [f"Ciclo Semafórico: {ciclo_obj.tempo_ciclo_s:.0f}s ({len(ciclo_obj.fases)} fases)"]
        for f in ciclo_obj.fases:
            out.append(f"  {f.nome}: Verde={f.duracao_min_s:.0f}s Amarelo={f.amarelo_s}s AllRed={f.vermelho_todos_s}s")
        if erros:
            out.append("  ERROS DE VALIDAÇÃO:")
            out.extend([f"    - {e}" for e in erros])
        return out
    except Exception as e:
        return [f"Erro no cálculo semafórico: {e}"]


def executar_intersecao_validar(win, args):
    if len(args) < 1:
        return ["TRAFEGO INTERSECAO_VALIDAR: intersecao_json"]
    try:
        data = json.loads(args[0])
    except json.JSONDecodeError as e:
        return [f"JSON inválido: {e}"]
    
    # Constrói objeto IntersecaoGeometrica
    try:
        inter = T.IntersecaoGeometrica(
            tipo=data.get("tipo", "cruzamento"),
            eixos=data.get("eixos", []),
            ilhas=data.get("ilhas", []),
            raio_central_m=data.get("raio_central_m"),
            velocidade_diretriz_kmh=data.get("velocidade_diretriz_kmh", 60.0)
        )
        avisos = T.validar_intersecao_basica(inter)
        win.commands.push_undo()
        out = [f"Validação de Interseção ({inter.tipo}, V={inter.velocidade_diretriz_kmh} km/h):"]
        if avisos:
            out.extend([f"  - {a}" for a in avisos])
        else:
            out.append("  Sem avisos/erros geométricos básicos.")
        return out
    except Exception as e:
        return [f"Erro na validação: {e}"]


def executar_veiculos_lista(win, args):
    out = ["Veículos de Projeto DNIT (IPR 718):"]
    for cat, v in T.VEICULOS_DNIT.items():
        out.append(f"  {cat.value}: {v.descricao} | L={v.comprimento_total_m}m W={v.largura_m}m "
                   f"R_ext={v.raio_externo_minimo_m}m R_int={v.raio_interno_minimo_m}m "
                   f"[{v.status_validacao}]")
    
    out.append("\nVeículos Especiais (nível 2 - geometria a validar):")
    for cod, esp in T.VEICULOS_ESPECIAIS.items():
        out.append(f"  {cod}: {esp['descricao']} | L={esp['comprimento_total_m']}m W={esp['largura_m']}m "
                   f"[{esp['status_validacao']}]")
    return out


def executar_capacidade(win, args):
    if len(args) < 1:
        return ["TRAFEGO CAPACIDADE: n_faixas [largura=3.5] [vel_livre=80] [terreno=plano] [pesados=0.1] [exclusiva=false]"]
    n_faixas = _parse_int(args[0], 0)
    larg = _parse_float(args[1], 3.5) if len(args) > 1 else 3.5
    v_livre = _parse_float(args[2], 80.0) if len(args) > 2 else 80.0
    terreno = args[3] if len(args) > 3 else "plano"
    pesados = _parse_float(args[4], 0.1) if len(args) > 4 else 0.1
    exclusiva = _parse_bool(args[5], False) if len(args) > 5 else False
    
    if n_faixas <= 0:
        return ["Número de faixas deve ser > 0"]
    
    cap = T.capacidade_faixa_basica(larg, terreno, pesados, exclusiva, v_livre) * n_faixas
    return [f"Capacidade: {cap:.0f} veic/h ({n_faixas} faixa(s))"]


def executar(win, rest: str):
    """Ponto de entrada do comando TRAFEGO."""
    tokens = rest.strip().split()
    if not tokens:
        return list(HELP)
    
    sub = tokens[0].upper()
    args = tokens[1:]
    
    dispatch = {
        "DVU": executar_dvu,
        "DVP": executar_dvp,
        "LRV": executar_lrv,
        "LOS": executar_los_dispatch,
        "SWEPT": executar_swept,
        "SEMAFORO": executar_semaforo,
        "INTERSECAO_VALIDAR": executar_intersecao_validar,
        "VEICULOS_LISTA": executar_veiculos_lista,
        "CAPACIDADE": executar_capacidade,
    }
    
    fn = dispatch.get(sub)
    if fn is None:
        return [f"Subcomando '{sub}' não reconhecido. Use: TRAFEGO AJUDA"]
    
    try:
        return fn(win, args)
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        return [f"TRAFEGO {sub}: erro inesperado ({type(exc).__name__}: {exc})"]


def executar_los_dispatch(win, args):
    if not args:
        return ["TRAFEGO LOS: informe tipo (PISTA_SIMPLES, MULTIPLAS_FAIXAS, AUTOESTRADA, SEMAFORO, NAO_SEMAFORO)"]
    tipo = args[0].upper()
    dispatch_los = {
        "PISTA_SIMPLES": executar_los_pista_simples,
        "MULTIPLAS_FAIXAS": executar_los_multiplas_faixas,
        "AUTOESTRADA": executar_los_autoestrada,
        "SEMAFORO": executar_los_semaforo,
        "NAO_SEMAFORO": executar_los_nao_semaforo,
    }
    fn = dispatch_los.get(tipo)
    if fn is None:
        return [f"Tipo de LOS '{tipo}' não reconhecido. Use: PISTA_SIMPLES, MULTIPLAS_FAIXAS, AUTOESTRADA, SEMAFORO, NAO_SEMAFORO"]
    return fn(win, args[1:])


def install(win):
    try:
        cm = win.commands
        if getattr(cm, "_vc_trafego_installed", False):
            return
        cm._vc_trafego_installed = True
        
        # Registra no catálogo de comandos
        try:
            from core.command_manager import ALIASES
            if "TRAFEGO" not in ALIASES:
                ALIASES["TRAFEGO"] = "TRAFEGO"
        except Exception:
            pass
        
        # Registra comandos com argumentos no space_rules
        try:
            from core.space_rules import ARG_COMMANDS
            for cmd in ("TRAFEGO",):
                if cmd not in ARG_COMMANDS:
                    ARG_COMMANDS.add(cmd)
        except Exception:
            pass
        
        prev = cm.start
        
        def start(token, _p=prev):
            t = " ".join((token or "").strip().upper().split())
            if t == "TRAFEGO" or t.startswith("TRAFEGO "):
                cm.cancel(silent=True)
                try:
                    lines = executar(win, t[len("TRAFEGO"):].strip())
                except Exception as exc:
                    sys.stderr.write(traceback.format_exc())
                    lines = [f"TRAFEGO: erro inesperado ({type(exc).__name__}: {exc})"]
                for ln in lines:
                    win.cli.log(ln)
                return
            _p(token)
        
        cm.start = start
        
        # Help
        try:
            from core import help as H
            H.ALL_HELP["TRAFEGO"] = " ".join(HELP[:1]) + " - engenharia de tráfego (MBST/DNIT/HCM)."
        except Exception:
            pass
        
        win.cli.log("TRAFEGO: comandos de tráfego disponíveis (TRAFEGO AJUDA).")
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: TRAFEGO indisponível:", exc)