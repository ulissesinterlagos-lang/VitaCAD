"""VitaCAD - Decision Log Persistence: persistência do log de decisões por projeto.
Implementa §6.5 do `Integracao_vitacad.md`: JSON por projeto no workspace do VitaCAD.
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from assistente.cad_suite.modules import decision_log as DL


# ============================================================
# 1. ARQUIVO DE PERSISTÊNCIA
# ============================================================

def _caminho_log(projeto: str) -> Path:
    """Retorna caminho do arquivo de log do projeto."""
    # No workspace do VitaCAD: <doc_path>_decision_log.json
    # ou em pasta dedicada .vitacad/decisions/
    base = Path.home() / ".vitacad" / "decisions"
    base.mkdir(parents=True, exist_ok=True)
    # Sanitiza nome do projeto
    safe = "".join(c for c in projeto if c.isalnum() or c in ("-", "_")).strip()
    return base / f"{safe}_decision_log.json"


# ============================================================
# 2. CLASSE DE PERSISTÊNCIA
# ============================================================

class DecisionLogPersist:
    """Wrapper do DecisionLog com persistência automática em arquivo JSON."""
    
    def __init__(self, projeto: str):
        self.projeto = projeto
        self.caminho = _caminho_log(projeto)
        self.log = DL.DecisionLog(projeto)
        self._carregar()
    
    def _carregar(self) -> None:
        """Carrega log existente do arquivo."""
        if self.caminho.exists():
            try:
                with open(self.caminho, encoding="utf-8") as f:
                    data = json.load(f)
                self.log.projeto = data.get("projeto", self.projeto)
                self.log.decisoes = data.get("decisoes", [])
            except Exception as exc:
                sys.stderr.write(f"[DecisionLogPersist] Erro ao carregar: {exc}\n")
    
    def _salvar(self) -> None:
        """Salva log no arquivo (atômico)."""
        try:
            # Escrita atômica via arquivo temporário
            tmp = self.caminho.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({
                    "projeto": self.log.projeto,
                    "decisoes": self.log.decisoes,
                    "ultima_atualizacao": datetime.now().isoformat()
                }, f, ensure_ascii=False, indent=2)
            # Atomic rename
            tmp.replace(self.caminho)
        except Exception as exc:
            sys.stderr.write(f"[DecisionLogPersist] Erro ao salvar: {exc}\n")
    
    def registrar(self, tipo: str, regra: str, pedido: str,
                  posicao_assistente: str, decisao_final: str,
                  status_ficha: str, termo: bool = False) -> Dict[str, Any]:
        """Registra decisão e persiste automaticamente."""
        self.log.registrar(tipo, regra, pedido, posicao_assistente,
                          decisao_final, status_ficha, termo)
        self._salvar()
        return self.log.decisoes[-1]
    
    def obter_todas(self) -> List[Dict[str, Any]]:
        return self.log.decisoes
    
    def obter_por_regra(self, regra_id: str) -> List[Dict[str, Any]]:
        return [d for d in self.log.decisoes if d.get("regra_afetada") == regra_id]
    
    def obter_por_tipo(self, tipo: str) -> List[Dict[str, Any]]:
        return [d for d in self.log.decisoes if d.get("tipo") == tipo]
    
    def exportar_json(self) -> str:
        return self.log.to_json()
    
    def limpar(self) -> None:
        """Limpa o log (após confirmação)."""
        self.log.decisoes.clear()
        self._salvar()


# ============================================================
# 3. GERENCIADOR GLOBAL (por sessão/projeto)
# ============================================================

_logs_ativos: Dict[str, DecisionLogPersist] = {}


def obter_log(projeto: str) -> DecisionLogPersist:
    """Obtém ou cria log para o projeto."""
    if projeto not in _logs_ativos:
        _logs_ativos[projeto] = DecisionLogPersist(projeto)
    return _logs_ativos[projeto]


def limpar_logs_ativos() -> None:
    _logs_ativos.clear()


# ============================================================
# 4. HOOKS PARA INTEGRAÇÃO COM VITACAD
# ============================================================

def hook_after_new(win):
    """Novo desenho: inicia log para projeto 'sem_nome' ou baseado no path."""
    # O nome do projeto pode vir do caminho do arquivo depois
    pass


def hook_before_import(win, path, kind="open"):
    """Antes de importar: prepara log para o projeto."""
    nome = os.path.splitext(os.path.basename(path))[0]
    win._assistente_log = obter_log(nome)


def hook_after_import(win, path, kind="open"):
    """Após importar: log já disponível em win._assistente_log."""
    pass


def hook_after_save(win, path):
    """Após salvar: garante log persistido."""
    if hasattr(win, "_assistente_log"):
        win._assistente_log._salvar()


# ============================================================
# 5. COMANDO CLI
# ============================================================

HELP_DECISION_LOG = """
DECISION_LOG:
  DECISION_LOG NOVO <projeto>         -- inicia novo log
  DECISION_LOG REGISTRAR <tipo> <regra> <pedido> <posicao> <decisao> <status_ficha> [termo]
  DECISION_LOG LISTAR                 -- lista decisões do projeto atual
  DECISION_LOG REGRA <R-XXX>          -- filtra por regra
  DECISION_LOG TIPO <tipo>            -- filtra por tipo
  DECISION_LOG EXPORTAR               -- exporta JSON
  DECISION_LOG LIMPAR                 -- limpa log (confirmação)
""".strip()


def executar(win, rest: str) -> List[str]:
    tokens = rest.strip().split()
    if not tokens:
        return [HELP_DECISION_LOG]
    
    sub = tokens[0].upper()
    args = tokens[1:]
    
    try:
        if sub == "NOVO":
            if not args:
                return ["Uso: DECISION_LOG NOVO <projeto>"]
            projeto = args[0]
            win._assistente_log = obter_log(projeto)
            return [f"DecisionLog iniciado para projeto: {projeto}"]
        
        log = getattr(win, "_assistente_log", None)
        if not log:
            # Tenta inferir do caminho do documento
            doc_path = getattr(win, "_doc_path", None)
            if doc_path:
                nome = os.path.splitext(os.path.basename(doc_path))[0]
                log = obter_log(nome)
                win._assistente_log = log
            else:
                log = obter_log("sem_nome")
                win._assistente_log = log
        
        if sub == "REGISTRAR":
            if len(args) < 6:
                return ["Uso: DECISION_LOG REGISTRAR <tipo> <regra> <pedido> <posicao> <decisao> <status_ficha> [termo]"]
            tipo, regra, pedido, posicao, decisao, status = args[:6]
            termo = args[6].lower() in ("true", "1", "sim") if len(args) > 6 else False
            entrada = log.registrar(tipo, regra, pedido, posicao, decisao, status, termo)
            return [f"Decisão registrada: {entrada['id']}"]
        
        elif sub == "LISTAR":
            decisoes = log.obter_todas()
            if not decisoes:
                return ["Nenhuma decisão registrada."]
            out = [f"Decision Log - Projeto: {log.projeto} ({len(decisoes)} decisões):"]
            for d in decisoes:
                out.append(f"  {d['id']} | {d['data_hora']} | {d['tipo']:15s} | {d['regra_afetada']:6s} | {d['status_ficha']} | termo={d['termo_registrado']}")
            return out
        
        elif sub == "REGRA":
            if not args:
                return ["Uso: DECISION_LOG REGRA <R-XXX>"]
            regra = args[0].upper()
            decisoes = log.obter_por_regra(regra)
            out = [f"Decisões para regra {regra} ({len(decisoes)}):"]
            for d in decisoes:
                out.append(f"  {d['id']} | {d['data_hora']} | {d['decisao_final']}")
            return out
        
        elif sub == "TIPO":
            if not args:
                return ["Uso: DECISION_LOG TIPO <tipo>"]
            tipo = args[0].lower()
            decisoes = log.obter_por_tipo(tipo)
            out = [f"Decisões do tipo '{tipo}' ({len(decisoes)}):"]
            for d in decisoes:
                out.append(f"  {d['id']} | {d['data_hora']} | {d['regra_afetada']} | {d['decisao_final']}")
            return out
        
        elif sub == "EXPORTAR":
            return [log.exportar_json()]
        
        elif sub == "LIMPAR":
            if len(args) > 0 and args[0].lower() == "confirmar":
                log.limpar()
                return ["Log limpo."]
            return ["Confirme com: DECISION_LOG LIMPAR confirmar"]
        
        else:
            return [f"Subcomando '{sub}' não reconhecido."] + [HELP_DECISION_LOG]
    
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        return [f"Erro: {type(exc).__name__}: {exc}"]


def install(win):
    try:
        # Instala hooks de arquivo
        if hasattr(win, "_hooks"):
            if "after_new" not in win._hooks:
                win._hooks["after_new"] = []
            if "before_import" not in win._hooks:
                win._hooks["before_import"] = []
            if "after_import" not in win._hooks:
                win._hooks["after_import"] = []
            if "after_save" not in win._hooks:
                win._hooks["after_save"] = []
            
            win._hooks["after_new"].append(lambda _w=win: hook_after_new(_w))
            win._hooks["before_import"].append(lambda p, k="open", _w=win: hook_before_import(_w, p, k))
            win._hooks["after_import"].append(lambda p, k="open", _w=win: hook_after_import(_w, p, k))
            win._hooks["after_save"].append(lambda p, _w=win: hook_after_save(_w, p))
        
        # Comando CLI
        cm = win.commands
        if getattr(cm, "_vc_decision_log_installed", False):
            return
        cm._vc_decision_log_installed = True
        
        try:
            from core.command_manager import ALIASES
            ALIASES["DECISION_LOG"] = "DECISION_LOG"
        except Exception:
            pass
        
        try:
            from core.space_rules import ARG_COMMANDS
            ARG_COMMANDS.add("DECISION_LOG")
        except Exception:
            pass
        
        prev = cm.start
        
        def start(token, _p=prev):
            t = token.strip().upper()
            if t == "DECISION_LOG" or t.startswith("DECISION_LOG "):
                cm.cancel(silent=True)
                lines = executar(win, t[len("DECISION_LOG"):].strip())
                for ln in lines:
                    win.cli.log(ln)
                return
            return _p(token)
        
        cm.start = start
        win.cli.log("DECISION_LOG: log de decisões por projeto disponível (DECISION_LOG AJUDA).")
    except Exception as exc:
        sys.stderr.write(traceback.format_exc())
        print("VitaCAD: DECISION_LOG indisponível:", exc)


import os