"""VitaCAD Assistente - sonda de hardware, backend GGUF e motor de regras.

Sem llama-cpp-python o assistente continua funcionando pelo motor de regras.
Nenhum download automatico de modelo: o usuario aponta um arquivo .gguf local.
"""
from __future__ import annotations

import json
import os
import re
import subprocess

from assistant import prompts

CLASSES = [
    {"classe": "1.0-1.6B Q4_K_M", "ram_gb": 1.1, "vram_gb": 1.4, "ctx": 2048,
     "min_ram": 3.0, "nota": "recomendado para 4 GB / 6 cores"},
    {"classe": "3B Q4_K_M", "ram_gb": 2.0, "vram_gb": 2.4, "ctx": 3072,
     "min_ram": 4.5, "nota": "melhor seguimento de esquema; requer folga"},
    {"classe": "3-4B Q5_K_M", "ram_gb": 2.9, "vram_gb": 3.4, "ctx": 4096,
     "min_ram": 6.0, "nota": "qualidade superior de args"},
    {"classe": "7B Q4_K_M", "ram_gb": 4.4, "vram_gb": 5.2, "ctx": 4096,
     "min_ram": 8.0, "nota": "acima do alvo; use apenas com folga"},
]

DEFAULT_PROFILE = {"model_path": "", "chat_template": "chatml", "n_ctx": 2048,
                   "n_threads": 5, "n_gpu_layers": 0, "n_batch": 128,
                   "max_tokens": 320, "temperature": 0.0, "seed": 7,
                   "use_grammar": True, "max_repair": 2}


def _ram_gb():
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong),
                            ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            m = MS()
            m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return round(m.ullTotalPhys / (1024.0 ** 3), 2)
        if os.path.isfile("/proc/meminfo"):
            with open("/proc/meminfo", "r", encoding="utf-8") as fh:
                for ln in fh:
                    if ln.startswith("MemTotal:"):
                        return round(int(ln.split()[1]) / (1024.0 ** 2), 2)
        v = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        return round(v / (1024.0 ** 3), 2)
    except Exception:
        return 0.0


def _vram_gb():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.total",
                              "--format=csv,noheader,nounits"],
                             capture_output=True, timeout=4)
        if out.returncode == 0:
            txt = out.stdout.decode("utf-8", "replace").strip().splitlines()
            if txt:
                return round(float(txt[0]) / 1024.0, 2)
    except Exception:
        pass
    return 0.0


def probe():
    ram = _ram_gb()
    cores = os.cpu_count() or 4
    vram = _vram_gb()
    budget = max(ram * 0.55, vram if vram else 0.0)
    rec = CLASSES[0]
    for c in CLASSES:
        if budget >= c["min_ram"]:
            rec = c
    prof = dict(DEFAULT_PROFILE)
    prof["n_ctx"] = rec["ctx"]
    prof["n_threads"] = max(1, min(cores - 1, 8))
    prof["n_gpu_layers"] = 0 if not vram else (24 if vram >= rec["vram_gb"] else 8)
    return {"ram_gb": ram, "cores": cores, "vram_gb": vram,
            "orcamento_gb": round(budget, 2), "recomendado": rec,
            "perfil_sugerido": prof,
            "aviso": "tamanhos de modelo sao aproximados; confirme o arquivo GGUF local"}


def llama_available():
    try:
        import llama_cpp  # noqa: F401
        return True
    except Exception:
        return False


class LlamaBackend:
    def __init__(self):
        self.llm = None
        self.path = ""
        self.profile = dict(DEFAULT_PROFILE)
        self.last_error = ""

    @property
    def loaded(self):
        return self.llm is not None

    def load(self, path, profile):
        self.unload()
        self.last_error = ""
        if not path or not os.path.isfile(path):
            self.last_error = "arquivo GGUF nao encontrado: " + str(path)
            return False
        try:
            from llama_cpp import Llama
        except Exception as exc:
            self.last_error = "llama-cpp-python ausente: " + str(exc)
            return False
        p = dict(DEFAULT_PROFILE)
        p.update(profile or {})
        try:
            self.llm = Llama(model_path=str(path), n_ctx=int(p["n_ctx"]),
                             n_threads=int(p["n_threads"]),
                             n_gpu_layers=int(p["n_gpu_layers"]),
                             n_batch=int(p["n_batch"]), seed=int(p["seed"]),
                             logits_all=False, verbose=False)
        except Exception as exc:
            self.last_error = "falha ao carregar: " + str(exc)
            self.llm = None
            return False
        self.path = str(path)
        self.profile = p
        return True

    def unload(self):
        if self.llm is not None:
            try:
                self.llm.close()
            except Exception:
                pass
        self.llm = None
        self.path = ""

    def decide(self, system, user, tools):
        if self.llm is None:
            return None, "modelo nao carregado"
        tpl = prompts.CHAT_TEMPLATES.get(self.profile.get("chat_template", "chatml"),
                                         prompts.CHAT_TEMPLATES["chatml"])
        prompt = tpl.replace("{system}", system).replace("{user}", user)
        kw = {"prompt": prompt, "max_tokens": int(self.profile["max_tokens"]),
              "temperature": float(self.profile["temperature"]), "top_p": 1.0,
              "stop": ["<|im_end|>", "<|eot_id|>", "<|end|>", chr(10) + "USER:"],
              "echo": False}
        if self.profile.get("use_grammar"):
            try:
                from llama_cpp import LlamaGrammar
                kw["grammar"] = LlamaGrammar.from_string(prompts.build_grammar(tools))
            except Exception as exc:
                self.last_error = "gramatica indisponivel: " + str(exc)
        try:
            out = self.llm.create_completion(**kw)
            txt = out["choices"][0]["text"].strip()
        except Exception as exc:
            return None, "inferencia falhou: " + str(exc)
        return parse_call(txt), None


def parse_call(text):
    s = str(text or "").strip()
    if s.startswith("```"):
        s = s.strip("`")
        s = s[s.find("{"):] if "{" in s else s
    i, j = s.find("{"), s.rfind("}")
    if i < 0 or j <= i:
        return None
    try:
        obj = json.loads(s[i:j + 1])
    except Exception:
        return None
    if not isinstance(obj, dict) or "tool" not in obj:
        return None
    args = obj.get("args", {})
    if not isinstance(args, dict):
        args = {}
    return {"tool": str(obj["tool"]), "args": args}


# ------------------------------------------------------------- motor de regras
def _nums(text):
    out = []
    for m in re.finditer(r"[-+]?[0-9]+(?:[.,][0-9]+)?", str(text)):
        try:
            out.append(float(m.group(0).replace(",", ".")))
        except ValueError:
            pass
    return out


def _sel_one(adapter, model, kinds=None):
    for eid in sorted(adapter.selected):
        e = model.entities.get(eid)
        if e is None:
            continue
        if kinds is None or e.kind in kinds:
            return eid
    return None


def rule_decide(text, ex):
    """Roteamento deterministico PT-BR. Nunca inventa: pede selecao quando falta."""
    t = str(text or "").lower()
    m = ex.model
    ad = ex.adapter

    def call(tool, **args):
        return {"tool": tool, "args": args}

    def need_sel(kinds, tool, **args):
        eid = _sel_one(ad, m, kinds)
        if eid is None:
            return {"tool": "_clarify",
                    "args": {"question": "Selecione no desenho o objeto alvo de "
                             + tool + " e repita o pedido."}}
        return call(tool, entity_id=eid, **args)

    if "tabela" in t or "quadro" in t or "roteiro" in t:
        if "ponto" in t and hasattr(m, "survey_points") and m.survey_points:
            names = sorted(m.survey_points)[:40]
            return call("draw_point_table", point_names=names)
        reg = getattr(m, "registry", None)
        if ("matricula" in t or "perimetric" in t) and reg is not None and reg.parcels:
            return call("draw_parcel_table", parcel_key=reg.keys()[0])
        return need_sel(("polyline", "hatch"), "draw_segment_table",
                        with_names=True, with_coordinates=True,
                        with_azimuth=True, with_distance=True)
    if ("utm" in t and ("geogr" in t or "lat" in t)) or "utm para" in t:
        n = _nums(text)
        if len(n) < 2:
            return {"tool": "_clarify",
                    "args": {"question": "Informe E, N e o fuso UTM no pedido."}}
        zone = int(n[2]) if len(n) >= 3 else 23
        if not (1 <= zone <= 60):
            return {"tool": "_clarify",
                    "args": {"question": "Fuso UTM invalido; informe um valor de 1 a 60."}}
        return call("utm_to_geographic", easting=n[0], northing=n[1], zone=zone)
    if "geogr" in t and "utm" in t:
        n = _nums(text)
        if len(n) < 2:
            return {"tool": "_clarify",
                    "args": {"question": "Informe latitude e longitude no pedido."}}
        return call("geographic_to_utm", latitude=n[0], longitude=n[1])
    if "memorial" in t:
        reg = getattr(m, "registry", None)
        if reg is None or not reg.parcels:
            return {"tool": "_clarify",
                    "args": {"question": "Registre uma matricula no SIG antes do memorial."}}
        return call("draw_memorial_text", parcel_key=reg.keys()[0])
    if "sobrepos" in t:
        reg = getattr(m, "registry", None)
        if reg is None or len(reg.parcels) < 2:
            return {"tool": "_clarify",
                    "args": {"question": "Sao necessarias 2 matriculas registradas."}}
        k = reg.keys()
        return call("overlap_check", key_a=k[0], key_b=k[1])
    if "desmembr" in t:
        reg = getattr(m, "registry", None)
        if reg is None or len(reg.parcels) < 2:
            return {"tool": "_clarify",
                    "args": {"question": "Registre a mae e ao menos uma parte."}}
        k = reg.keys()
        return call("subdivision_check", mother_key=k[0], part_keys=k[1:])
    if "fechamento" in t or "fecha" in t:
        return need_sel(("polyline", "hatch"), "closure_diagnostic")
    if "azimut" in t or "rumo" in t:
        return need_sel(("line",), "measure_segment")
    if "area" in t or "perimetro" in t:
        return need_sel(("polyline", "hatch", "circle"), "polygon_metrics")
    if "norte" in t:
        return call("draw_north")
    if "camada" in t or "layer" in t:
        return call("list_layers")
    if "selecao" in t or "selecionado" in t:
        return call("get_selection")
    if "estatistic" in t or "quantos" in t or "resumo" in t:
        return call("drawing_stats")
    if "ponto" in t:
        return call("list_points")
    if "matricula" in t or "imovel" in t or "imoveis" in t:
        return call("list_parcels")
    if "calcul" in t or "quanto e" in t:
        expr = re.sub(r"[^0-9a-zA-Z_ .+\-*/(),]", "", str(text))
        expr = expr.replace("calcul", "").replace("e", "").strip()
        if expr:
            return call("python_calc", expression=expr)
    return {"tool": "_unsupported",
            "args": {"reason": "Nenhuma regra deterministica cobre o pedido; "
                               + "carregue um modelo local ou use o catalogo."}}
