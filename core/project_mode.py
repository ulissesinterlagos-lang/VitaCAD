"""VitaCAD - Modo de Projeto (DXF/GIS/Híbrido)."""
from __future__ import annotations

import json
import os
from enum import Enum
from typing import Optional

from model.cad_model import CADModel


class ProjectMode(Enum):
    DXF = "dxf"           # Modo desenho técnico puro (DXF nativo)
    GIS = "gpkg"          # Modo GIS/Cadastral (GeoPackage)
    HYBRID = "hibrido"    # Modo híbrido (DXF + GeoPackage sincronizados)


class ProjectConfig:
    """Configuração do modo de projeto."""
    
    def __init__(self, mode: ProjectMode = ProjectMode.DXF):
        self.mode = mode
        self.gpkg_path: Optional[str] = None
        self.sync_on_save = True
        self.auto_link_entities = True
    
    def to_dict(self):
        return {
            "mode": self.mode.value,
            "gpkg_path": self.gpkg_path,
            "sync_on_save": self.sync_on_save,
            "auto_link_entities": self.auto_link_entities,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        cfg = cls(ProjectMode(data.get("mode", "dxf")))
        cfg.gpkg_path = data.get("gpkg_path")
        cfg.sync_on_save = data.get("sync_on_save", True)
        cfg.auto_link_entities = data.get("auto_link_entities", True)
        return cfg


# Caminho padrão do arquivo de configuração
def config_path() -> str:
    return os.path.join(os.path.expanduser("~"), ".vitacad", "project_config.json")


def load_config() -> ProjectConfig:
    """Carrega configuração do modo de projeto."""
    path = config_path()
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ProjectConfig.from_dict(data)
        except Exception:
            pass
    return ProjectConfig()


def save_config(cfg: ProjectConfig):
    """Salva configuração do modo de projeto."""
    path = config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg.to_dict(), f, ensure_ascii=False, indent=2)


def apply_mode(model: CADModel, cfg: ProjectConfig):
    """Aplica o modo de projeto ao modelo."""
    # Garante que o modelo tem suporte a GeoPackage se necessário
    if cfg.mode in (ProjectMode.GIS, ProjectMode.HYBRID):
        from core import gpkg as gpkg_mod
        # Inicializa tabelas GPKG se necessário
        if not hasattr(model, "gpkg_layers"):
            gpkg_mod.ensure_gpkg(model)
    
    # Modo DXF: comportamento padrão (já funciona)
    # Modo GIS/Híbrido: funcionalidades GPKG ativas
    model._project_mode = cfg.mode
    model._project_config = cfg


def get_mode(model: CADModel) -> ProjectMode:
    """Retorna o modo atual do modelo."""
    return getattr(model, "_project_mode", ProjectMode.DXF)


def set_mode(model: CADModel, mode: ProjectMode, gpkg_path: str = None):
    """Altera o modo de projeto."""
    cfg = ProjectConfig(mode)
    if gpkg_path:
        cfg.gpkg_path = gpkg_path
    apply_mode(model, cfg)
    save_config(cfg)


def toggle_mode(model: CADModel):
    """Alterna entre modos (DXF -> HYBRID -> GIS -> DXF)."""
    current = get_mode(model)
    if current == ProjectMode.DXF:
        new = ProjectMode.HYBRID
    elif current == ProjectMode.HYBRID:
        new = ProjectMode.GIS
    else:
        new = ProjectMode.DXF
    set_mode(model, new)
    return new


def install(win):
    """Instala o modo de projeto na janela principal.
    - Carrega configuração salva
    - Aplica ao modelo atual
    - Registra hook 'after_new' para reaplicar após blank_model()
    """
    from core.project_mode import load_config, apply_mode
    
    # Aplica modo salvo ao modelo atual
    cfg = load_config()
    apply_mode(win.model, cfg)
    
    # Registra hook para reaplicar após 'Novo desenho' (blank_model)
    if not hasattr(win, "_hooks"):
        win._hooks = {}
    if "after_new" not in win._hooks:
        win._hooks["after_new"] = []
    if _reapply_project_mode not in win._hooks["after_new"]:
        win._hooks["after_new"].append(_reapply_project_mode)
    
    return True


def _reapply_project_mode(win):
    """Callback para hook 'after_new' - reaplica o modo de projeto após blank_model()."""
    from core.project_mode import load_config, apply_mode
    cfg = load_config()
    apply_mode(win.model, cfg)