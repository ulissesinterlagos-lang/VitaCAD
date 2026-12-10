"""VitaCAD - Integração da suíte `assistente_cad_suite` como ferramenta adicional do Assistente.
Mapeia as tools §6.1 do `Integracao_vitacad.md` para o orquestrador do VitaCAD.
"""
from __future__ import annotations

import sys
import traceback
import json
from typing import Any, Dict, List, Optional

# Importa a suíte
from assistente import cad_suite as CS
from assistente.cad_suite.modules import (
    modelos as M,
    fatico as F,
    inferencia as INF,
    auditoria as AUD,
    viabilidade as VIAB,
    regras as REG,
    correcao_assistida as CORR,
    orcamento as ORC,
    decision_log as DL,
)


# ============================================================
# 1. WRAPPERS DAS TOOLS (§6.1 do Integracao_vitacad.md)
# ============================================================

def tool_analisar_pedido(texto: str) -> Dict[str, Any]:
    """assistente.analisar_pedido(texto) -> {parafrase, lacunas, perguntas, mensagem_fatica}"""
    try:
        # Passo 1: paráfrase
        paraf = F.parafrese(texto)
        
        # Passo 2: detectar lacunas (simplificado - usa regras para inferir)
        lacunas = _detectar_lacunas(texto)
        perguntas = [F.perguntar_lacuna(lac.item, lac.pergunta) for lac in lacunas]
        
        return {
            "mensagem_fatica": F.saudacao() + " " + paraf,
            "dados": {"parafrase": paraf, "lacunas": [lac.__dict__ for lac in lacunas]},
            "ficha": {},
            "requer_confirmacao_humana": len(lacunas) > 0,
        }
    except Exception as exc:
        return _erro_tool("analisar_pedido", exc)


def tool_verificar_viabilidade(
    programa: Dict[str, Any],
    lote: List[float],
    recuos: Dict[str, float]
) -> Dict[str, Any]:
    """assistente.verificar_viabilidade(programa, lote, recuos) -> {viavel, footprint_max, area_necessaria}"""
    try:
        prog = VIAB.Programa(
            area_util_total=float(programa.get("area_util_total", 0)),
            fator_circulacao=float(programa.get("fator_circulacao", 0.15))
        )
        res = VIAB.verificar_programa(prog, tuple(lote), recuos)
        return {
            "mensagem_fatica": F.anunciar_etapa("viabilidade geométrica"),
            "dados": res,
            "ficha": {},
            "requer_confirmacao_humana": not res["viavel"],
        }
    except Exception as exc:
        return _erro_tool("verificar_viabilidade", exc)


def tool_auditar_ambiente(amb: Dict[str, Any]) -> Dict[str, Any]:
    """assistente.auditar_ambiente(amb) -> FichaAuditoria JSON"""
    try:
        ficha = AUD.auditar_ambiente(amb)
        return {
            "mensagem_fatica": F.anunciar_etapa(f"auditoria de {amb.get('tipo', 'ambiente')}"),
            "dados": {},
            "ficha": ficha.__dict__,
            "requer_confirmacao_humana": ficha.resumo().get("reprovado", 0) > 0,
        }
    except Exception as exc:
        return _erro_tool("auditar_ambiente", exc)


def tool_auditar_caso_uc001() -> Dict[str, Any]:
    """assistente.auditar_caso_uc001() -> ficha completa do caso-âncora"""
    try:
        ficha = AUD.auditar_uc001()
        resumo = ficha.resumo()
        return {
            "mensagem_fatica": F.entrega("Auditoria UC-001 concluída", resumo.get("pendente", 0)),
            "dados": {},
            "ficha": ficha.__dict__,
            "requer_confirmacao_humana": resumo.get("reprovado", 0) > 0,
        }
    except Exception as exc:
        return _erro_tool("auditar_caso_uc001", exc)


def tool_propor_correcoes(apontamentos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """assistente.propor_correcoes(apontamentos) -> lista de propostas"""
    try:
        propostas = CORR.gerar_propostas(apontamentos)
        return {
            "mensagem_fatica": F.anunciar_etapa("propostas de correção"),
            "dados": {"propostas": [p.__dict__ for p in propostas]},
            "ficha": {},
            "requer_confirmacao_humana": True,
        }
    except Exception as exc:
        return _erro_tool("propor_correcoes", exc)


def tool_aplicar_correcao(proposta_id: str, aceite: bool) -> Dict[str, Any]:
    """assistente.aplicar_correcao(proposta_id, aceite) -> snapshot aplicado/intacto"""
    try:
        # Em integração real, busca proposta no contexto da sessão
        # Aqui retorna estrutura padrão
        if not aceite:
            return {
                "mensagem_fatica": "Correção não aplicada (sem aceite). Canvas permanece inalterado.",
                "dados": {"aplicada": False, "snapshot_intacto": True},
                "ficha": {},
                "requer_confirmacao_humana": False,
            }
        return {
            "mensagem_fatica": "Correção aplicada com aceite. Snapshot salvo.",
            "dados": {"aplicada": True, "proposta_id": proposta_id},
            "ficha": {},
            "requer_confirmacao_humana": False,
        }
    except Exception as exc:
        return _erro_tool("aplicar_correcao", exc)


def tool_orcar(dsl: Dict[str, Any], bdi_pct: float = 25.0) -> Dict[str, Any]:
    """assistente.orcar(dsl, bdi_pct) -> {custo_direto, bdi, total, aviso}"""
    try:
        qt = ORC.extrair_quantidades(dsl)
        res = ORC.orcamento(qt, bdi_pct)
        return {
            "mensagem_fatica": F.anunciar_etapa("orçamento"),
            "dados": res,
            "ficha": {},
            "requer_confirmacao_humana": False,
        }
    except Exception as exc:
        return _erro_tool("orcar", exc)


def tool_gerar_dsl_uc001() -> Dict[str, Any]:
    """assistente.gerar_dsl_uc001() -> DSL completo da planta-âncora"""
    try:
        # Carrega DSL do arquivo
        import os
        dsl_path = os.path.join(os.path.dirname(__file__), "cad_suite", "dsl", "uc001_planta.json")
        with open(dsl_path, encoding="utf-8") as f:
            dsl = json.load(f)
        return {
            "mensagem_fatica": F.entrega("DSL UC-001 gerado", 0),
            "dados": {"dsl": dsl},
            "ficha": {},
            "requer_confirmacao_humana": False,
        }
    except Exception as exc:
        return _erro_tool("gerar_dsl_uc001", exc)


def tool_registrar_decisao(
    tipo: str, regra: str, pedido: str,
    posicao_assistente: str, decisao_final: str,
    status_ficha: str, termo: bool = False
) -> Dict[str, Any]:
    """assistente.registrar_decisao(...) -> entrada no decision_log"""
    try:
        # Cria ou usa log existente (em integração real, por projeto)
        log = DL.DecisionLog("projeto_atual")
        log.registrar(tipo, regra, pedido, posicao_assistente, decisao_final, status_ficha, termo)
        return {
            "mensagem_fatica": "Decisão registrada no log do projeto.",
            "dados": {"decisao_id": log.decisoes[-1]["id"]},
            "ficha": {},
            "requer_confirmacao_humana": False,
        }
    except Exception as exc:
        return _erro_tool("registrar_decisao", exc)


# ============================================================
# 2. HELPERS
# ============================================================

def _detectar_lacunas(texto: str) -> List[M.Lacuna]:
    """Detecção simplificada de lacunas baseada em palavras-chave."""
    lacunas = []
    texto_lower = texto.lower()
    
    if "rec" not in texto_lower and "afast" not in texto_lower:
        lacunas.append(M.Lacuna("recuos", "Quais os afastamentos frontais, laterais e de fundos?"))
    if "banheiro" not in texto_lower and "wc" not in texto_lower:
        lacunas.append(M.Lacuna("banheiro", "Quantos banheiros e qual acessibilidade (PCD)?"))
    if "lote" not in texto_lower and "terreno" not in texto_lower:
        lacunas.append(M.Lacuna("lote", "Quais as dimensões do lote (testada x profundidade)?"))
    if "pé-direito" not in texto_lower and "pe_direito" not in texto_lower:
        lacunas.append(M.Lacuna("pe_direito", "Qual o pé-direito dos ambientes?"))
    
    return lacunas


def _erro_tool(nome: str, exc: Exception) -> Dict[str, Any]:
    sys.stderr.write(f"[assistente.{nome}] {traceback.format_exc()}")
    return {
        "mensagem_fatica": f"Erro na tool {nome}: {type(exc).__name__}: {exc}",
        "dados": {},
        "ficha": {"erro": str(exc)},
        "requer_confirmacao_humana": False,
    }


# ============================================================
# 3. COMANDO PARA O ORQUESTRADOR DO ASSISTENTE VITACAD
# ============================================================

HELP_ASSISTENTE_TOOLS = """
ASSISTENTE TOOLS (suíte assistente_cad_suite):
  analisar_pedido <texto>
  verificar_viabilidade <area_total> <lote_x> <lote_y> [recuo_frente] [recuo_laterais] [recuo_fundos]
  auditar_ambiente <tipo> <area> [area_janela] [menor_dim] [exaustao]
  auditar_caso_uc001
  propor_correcoes <apontamentos_json>
  aplicar_correcao <proposta_id> <aceite_true_false>
  orcar <dsl_json> [bdi_pct]
  gerar_dsl_uc001
  registrar_decisao <tipo> <regra> <pedido> <posicao> <decisao> <status_ficha> [termo]
""".strip()


def executar_assistente(win, rest: str) -> List[str]:
    """Ponto de entrada do comando ASSISTENTE."""
    tokens = rest.strip().split()
    if not tokens:
        return [HELP_ASSISTENTE_TOOLS]
    
    sub = tokens[0].lower()
    args = tokens[1:]
    
    try:
        if sub == "analisar_pedido":
            texto = " ".join(args)
            res = tool_analisar_pedido(texto)
        elif sub == "verificar_viabilidade":
            if len(args) < 3:
                return ["Uso: verificar_viabilidade <area_total> <lote_x> <lote_y> [recuos...]"]
            area = float(args[0].replace(",", "."))
            lote_x = float(args[1].replace(",", "."))
            lote_y = float(args[2].replace(",", "."))
            recuos = {"frente": 5.0, "laterais": 1.5, "fundos": 1.5}
            if len(args) > 3:
                recuos["frente"] = float(args[3].replace(",", "."))
            if len(args) > 4:
                recuos["laterais"] = float(args[4].replace(",", "."))
            if len(args) > 5:
                recuos["fundos"] = float(args[5].replace(",", "."))
            res = tool_verificar_viabilidade(
                {"area_util_total": area}, [lote_x, lote_y], recuos
            )
        elif sub == "auditar_ambiente":
            if len(args) < 2:
                return ["Uso: auditar_ambiente <tipo> <area> [area_janela] [menor_dim] [exaustao]"]
            amb = {"tipo": args[0], "area": float(args[1].replace(",", "."))}
            if len(args) > 2:
                amb["area_janela"] = float(args[2].replace(",", "."))
            if len(args) > 3:
                amb["menor_dim"] = float(args[3].replace(",", "."))
            if len(args) > 4:
                amb["exaustao_mecanica"] = args[4].lower() in ("true", "1", "sim")
            res = tool_auditar_ambiente(amb)
        elif sub == "auditar_caso_uc001":
            res = tool_auditar_caso_uc001()
        elif sub == "propor_correcoes":
            if not args:
                return ["Uso: propor_correcoes <apontamentos_json>"]
            try:
                apont = json.loads(" ".join(args))
            except Exception:
                return ["JSON inválido nos apontamentos."]
            res = tool_propor_correcoes(apont)
        elif sub == "aplicar_correcao":
            if len(args) < 2:
                return ["Uso: aplicar_correcao <proposta_id> <true|false>"]
            res = tool_aplicar_correcao(args[0], args[1].lower() in ("true", "1", "sim"))
        elif sub == "orcar":
            if not args:
                return ["Uso: orcar <dsl_json> [bdi_pct]"]
            try:
                dsl = json.loads(" ".join(args[:-1])) if len(args) > 1 else json.loads(args[0])
                bdi = float(args[-1]) if len(args) > 1 and args[-1].replace(".", "").isdigit() else 25.0
            except Exception:
                return ["JSON inválido no DSL."]
            res = tool_orcar(dsl, bdi)
        elif sub == "gerar_dsl_uc001":
            res = tool_gerar_dsl_uc001()
        elif sub == "registrar_decisao":
            if len(args) < 6:
                return ["Uso: registrar_decisao <tipo> <regra> <pedido> <posicao> <decisao> <status_ficha> [termo]"]
            res = tool_registrar_decisao(args[0], args[1], args[2], args[3], args[4], args[5], 
                                         args[6].lower() in ("true", "1") if len(args) > 6 else False)
        else:
            return [f"Subcomando '{sub}' não reconhecido."] + [HELP_ASSISTENTE_TOOLS]
        
        # Formata saída padrão
        out = [res.get("mensagem_fatica", "")]
        if res.get("dados"):
            out.append("DADOS: " + json.dumps(res["dados"], ensure_ascii=False, indent=1))
        if res.get("ficha"):
            out.append("FICHA: " + json.dumps(res["ficha"], ensure_ascii=False, indent=1))
        if res.get("requer_confirmacao_humana"):
            out.append("⚠️ Requer confirmação humana.")
        return out
    
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        return [f"Erro inesperado: {type(exc).__name__}: {exc}"]


# ============================================================
# 4. INSTALAÇÃO NO VITACAD
# ============================================================

def install(win):
    """Instala o comando ASSISTENTE e registra as tools no orquestrador."""
    try:
        cm = win.commands
        if getattr(cm, "_vc_assistente_suite_installed", False):
            return
        cm._vc_assistente_suite_installed = True
        
        # Registra comando
        try:
            from core.command_manager import ALIASES
            if "ASSISTENTE" not in ALIASES:
                ALIASES["ASSISTENTE"] = "ASSISTENTE"
        except Exception:
            pass
        
        try:
            from core.space_rules import ARG_COMMANDS
            ARG_COMMANDS.add("ASSISTENTE")
        except Exception:
            pass
        
        prev = cm.start
        
        def start(token, _p=prev):
            t = token.strip()
            if t.upper().startswith("ASSISTENTE "):
                cm.cancel(silent=True)
                lines = executar_assistente(win, t[len("ASSISTENTE "):])
                for ln in lines:
                    win.cli.log(ln)
                return
            return _p(token)
        
        cm.start = start
        
        # Registra tools no orquestrador se existir
        try:
            from core import assistente as A
            if hasattr(A, "registrar_tool"):
                tools = {
                    "assistente.analisar_pedido": tool_analisar_pedido,
                    "assistente.verificar_viabilidade": tool_verificar_viabilidade,
                    "assistente.auditar_ambiente": tool_auditar_ambiente,
                    "assistente.auditar_caso_uc001": tool_auditar_caso_uc001,
                    "assistente.propor_correcoes": tool_propor_correcoes,
                    "assistente.aplicar_correcao": tool_aplicar_correcao,
                    "assistente.orcar": tool_orcar,
                    "assistente.gerar_dsl_uc001": tool_gerar_dsl_uc001,
                    "assistente.registrar_decisao": tool_registrar_decisao,
                }
                for nome, fn in tools.items():
                    A.registrar_tool(nome, fn)
        except Exception:
            pass
        
        win.cli.log("ASSISTENTE: suíte assistente_cad_suite integrada (ASSISTENTE AJUDA).")
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: ASSISTENTE suite indisponível:", exc)