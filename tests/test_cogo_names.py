import sys
import types
from dataclasses import dataclass, field
from types import SimpleNamespace as NS

from core import cogo as C
from ui import cogo_install as CI


def test_sp_class_prefers_underscore_module_and_legacy_record_type(monkeypatch):
    @dataclass
    class SurveyPoint:
        name: str
        x: float
        y: float
        z: float = 0.0
        code: str = ""
        desc: str = ""
        ids: list = field(default_factory=list)
    mod = types.ModuleType("model.cad_model_topo")
    mod.SurveyPoint = SurveyPoint
    monkeypatch.setitem(sys.modules, "model.cad_model_topo", mod)
    assert C.sp_class(NS(survey_points={})) is SurveyPoint

    class Legacy:
        cogo = False
    assert C.sp_class(NS(survey_points={"X": Legacy()})) is Legacy


def test_sp_class_scans_loaded_modules_and_falls_back(monkeypatch):
    class Other:
        pass
    mod = types.ModuleType("pkg.CadModelTopo")
    mod.SurveyPoint = Other
    monkeypatch.setitem(sys.modules, "model.cad_model_topo", None)             # import falha
    monkeypatch.setitem(sys.modules, "model.cadmodeltopo", None)
    monkeypatch.setitem(sys.modules, "pkg.cad_model_topo", mod)
    assert C.sp_class(NS(survey_points={})) is Other
    monkeypatch.delitem(sys.modules, "pkg.cad_model_topo")
    assert C.sp_class(NS(survey_points={})) is C._SP


def test_find_grip_with_underscore_module(monkeypatch):
    class Grip:
        pass
    mod = types.ModuleType("model.cad_model_ext")
    mod.Grip = Grip
    monkeypatch.setitem(sys.modules, "model.cad_model_ext", mod)
    assert CI._find_grip() is Grip
    monkeypatch.setitem(sys.modules, "model.cad_model_ext", None)
    monkeypatch.setitem(sys.modules, "model.cadmodelext", None)
    other = types.ModuleType("x.CAD_Model_Ext")
    other.Grip = Grip
    monkeypatch.setitem(sys.modules, "x.cad_model_ext", other)
    assert CI._find_grip() is Grip
