#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Prepara DXFs para validação no AutoCAD real.
Gera 3 DXFs (R12, R2000, Nativo) com:
1. Via simples (eixo reto + seção COLETORA4F + GERAR HATCH=ON)
2. VIA SINAL aplicada (marcas LFO/LMS/LBO)
"""
from __future__ import annotations

import sys
import os
import tempfile
import subprocess

# Adiciona raiz do projeto
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Stub PySide6 para rodar sem GUI
import types
class _Qt:
    Key_Escape = 16777216; Key_Space = 32; Key_Up = 16777235; Key_Down = 16777237
try:
    import PySide6.QtWidgets
except ImportError:
    for mod in ['PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets']:
        sys.modules[mod] = types.ModuleType(mod)
    sys.modules['PySide6.QtCore'].Qt = _Qt

from model.cad_model_ext import CADModelEx as Model
from model.via_param import Secao, Lado, gerar, padroes
from core import dxf, dxf2000, dxf_native


def create_test_drawing():
    """Cria desenho de teste completo usando funções diretas do modelo."""
    m = Model()
    
    # Cria eixo simples (reta horizontal 100m)
    eixo_pts = [(0, 0), (100, 0)]
    eixo_id = m.polyline(eixo_pts, closed=False)
    m.entities[eixo_id].layer = "VIA_EIXO"
    
    # Usa seção COLETORA4F padrão (2 faixas 3.5m cada lado, acostamento 1.5)
    sec = padroes()["COLETORA4F"]
    
    # Gera via (chama função direta do model)
    res = gerar(
        eixo=[(float(x), float(y)) for x, y in eixo_pts],
        sec=sec,
        raio=0.0,
        passo=5.0,
        lbo_recuo=0.15,
        alcas=True,
        placas=True,
        tipo_via="urbana",
        placa_larg=0.50,
        curva_r_max=1000.0,
    )
    
    # Desenha as linhas geradas no modelo
    for nome, pts in res.linhas.items():
        if len(pts) >= 2:
            layer = "VIA_" + nome.split(":")[0] if ":" in nome else "VIA_GERADA"
            m.current_layer = layer
            m.polyline(pts, closed=False)
    
    # Desenha polígonos (hachuras) - cria hatches
    for nome, pts in res.poligonos.items():
        if len(pts) >= 3:
            layer = "VIA_SH_" + nome
            m.current_layer = layer
            m.hatch(pts, "SOLID")
    
    # ALCAS de posição (para sinalização) - marca como pontos simples
    for alca in res.alcas:
        # Marca a posição da alca com um ponto (usa polyline pequeno como marcador)
        x, y = alca["x"], alca["y"]
        m.current_layer = "VIA_ALCAS"
        m.polyline([(x - 0.2, y - 0.2), (x + 0.2, y + 0.2)], closed=False)
        m.polyline([(x - 0.2, y + 0.2), (x + 0.2, y - 0.2)], closed=False)
        # Adiciona info como texto
        m.current_layer = "VIA_ALCAS_TXT"
        m.text((x + 0.5, y + 0.5), f'{alca["uso"]}:{alca["ref"]}', height=1.0)
    
    # SINALIZAÇÃO (marcas LFO, LMS, LBO)
    # Simula VIA SINAL: gera hachuras das marcas
    # Usa as linhas já geradas (LFO, LMS, LBO)
    for lado in ("D", "E"):
        for marca in ["LFO-1", "LFO-2", "LMS-1", "LMS-2", "LBO"]:
            # Procura a linha correspondente
            key = f"{lado}:{marca}"
            # As marcas são geradas como polígonos/hachuras
            pass  # As hachuras já estão nos poligonos
    
    # Camadas auxiliares
    m.add_layer("VIA_EIXO", "#FF0000", "CONTINUOUS", 0.25)
    m.add_layer("VIA_GERADA", "#00FF00", "CONTINUOUS", 0.25)
    m.add_layer("VIA_SH_PAVIMENTO", "#FFFF00", "CONTINUOUS", 0.13)
    m.add_layer("VIA_SH_SARJETA_D", "#FFA500", "CONTINUOUS", 0.13)
    m.add_layer("VIA_SH_MEIO_FIO_D", "#FF00FF", "CONTINUOUS", 0.13)
    m.add_layer("VIA_SH_PASSEIO_D", "#00FFFF", "CONTINUOUS", 0.13)
    m.add_layer("VIA_SH_CANTEIRO", "#800080", "CONTINUOUS", 0.13)
    m.add_layer("VIA_ALCAS", "#FFFFFF", "CONTINUOUS", 0.18)
    m.add_layer("VIA_ALCAS_TXT", "#FFFFFF", "CONTINUOUS", 0.10)
    
    return m


def run_dxfcheck(dxf_path):
    """Roda DXFCHECK no arquivo gerado."""
    try:
        from core.dxf_check import check_file
        result = check_file(dxf_path)
        return result
    except Exception as e:
        return f"DXFCHECK erro: {e}"


def export_all_formats(model, base_name, out_dir):
    """Exporta nos 3 formatos DXF."""
    results = {}
    
    # R12
    r12_path = os.path.join(out_dir, f"{base_name}_R12.dxf")
    try:
        dxf.save(r12_path, model)
        results["R12"] = r12_path
        print(f"✅ R12 salvo: {r12_path}")
    except Exception as e:
        results["R12"] = f"ERRO: {e}"
        print(f"❌ R12 falhou: {e}")
    
    # R2000
    r2000_path = os.path.join(out_dir, f"{base_name}_R2000.dxf")
    try:
        dxf2000.save(r2000_path, model)
        results["R2000"] = r2000_path
        print(f"✅ R2000 salvo: {r2000_path}")
    except Exception as e:
        results["R2000"] = f"ERRO: {e}"
        print(f"❌ R2000 falhou: {e}")
    
    # Nativo (AC1027/AC1032)
    native_path = os.path.join(out_dir, f"{base_name}_Nativo.dxf")
    try:
        dxf_native.save(native_path, model)
        results["Nativo"] = native_path
        print(f"✅ Nativo salvo: {native_path}")
    except Exception as e:
        results["Nativo"] = f"ERRO: {e}"
        print(f"❌ Nativo falhou: {e}")
    
    return results


def main():
    print("=" * 60)
    print("VitaCAD - Preparação Validação AutoCAD")
    print("=" * 60)
    
    # Cria diretório de saída
    out_dir = os.path.join(os.path.dirname(__file__), "..", "autocad_test_dxfs")
    os.makedirs(out_dir, exist_ok=True)
    print(f"📁 Diretório de saída: {out_dir}")
    
    # Cria modelo
    print("\n🔧 Criando desenho de teste...")
    model = create_test_drawing()
    
    # Mostra estatísticas
    print(f"\n📊 Entidades criadas: {len(model.entities)}")
    for eid, ent in model.entities.items():
        print(f"   ID={eid} kind={ent.kind} layer={ent.layer}")
    
    # Exporta
    print("\n💾 Exportando DXFs...")
    results = export_all_formats(model, "autocad_validation", out_dir)
    
    # Roda DXFCHECK
    print("\n🔍 Rodando DXFCHECK...")
    for fmt, path in results.items():
        if isinstance(path, str) and os.path.exists(path):
            print(f"\n--- {fmt} ---")
            result = run_dxfcheck(path)
            print(result)
    
    # Resumo
    print("\n" + "=" * 60)
    print("RESUMO")
    print("=" * 60)
    for fmt, path in results.items():
        status = "✅" if isinstance(path, str) and os.path.exists(path) else "❌"
        print(f"  {fmt}: {status} -> {path}")
    
    print(f"\n📂 Arquivos em: {out_dir}")
    print("\n📋 PRÓXIMOS PASSOS PARA VALIDAÇÃO NO AUTOCAD:")
    print("   1. Abra cada .dxf no AutoCAD real")
    print("   2. Verifique:")
    print("      - Via: eixo + hachuras (faixas/acostamento/canteiro)")
    print("      - VIA SINAL: marcas LFO (amarelo), LMS/LBO (branco)")
    print("      - Swept path: envelope do veículo VP")
    print("      - Camadas: VIA_EIXO, VIA_*, VIA_SH_*, VIA_SWEPT")
    print("   3. Rode DXFCHECK no AutoCAD (se tiver plugin) ou anote erros")
    print("   4. Relate: 'OK' ou 'ERRO: <mensagem> na linha X'")
    
    return results


if __name__ == "__main__":
    main()