"""Runner da suíte de regressão (sem dependências externas).
Uso (a partir da raiz da suite):  python tests/run_tests.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from modules import regras, orcamento, auditoria, viabilidade, inferencia
from modules.correcao_assistida import PropostaCorrecao, aplicar, gerar_propostas
from modules.modelos import Lacuna, Premissa, FichaAuditoria

FALHAS = []
SUITE = pathlib.Path(__file__).resolve().parents[1]


def checar(teste_id, cond, msg):
    print(f"  [{'PASS' if cond else 'FAIL'}] {teste_id}: {msg}")
    if not cond:
        FALHAS.append(teste_id)


def _intersecta(r1, r2):
    (x1a, y1a), (x1b, y1b) = r1
    (x2a, y2a), (x2b, y2b) = r2
    return not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a)


def _ret_pilar(p):
    cx, cy = p["centro"]
    b, h = p["secao"]
    return [[cx - b / 2, cy - h / 2], [cx + b / 2, cy + h / 2]]


def run_pipeline_dummy():
    def detectar(entrada):
        return [Lacuna("criterio_dimensoes", "úteis ou eixo a eixo?")]

    def adotar(lacunas):
        return [Premissa("criterio", "uteis", "padrao_mercado", "media")]

    def viavel(premissas):
        return True

    def dimensionar(premissas):
        return None

    def auditar(premissas):
        return FichaAuditoria()

    return inferencia.pipeline("3 quartos de 12m²", detectar, adotar,
                               viavel, dimensionar, auditar)


def run_caso(t):
    tid, e, esp = t["teste_id"], t.get("entrada", {}), t["esperado"]

    if t["uc"] == "UC-001" and "lote" in e:
        prog = viabilidade.Programa(area_util_total=67.0)  # 3×12+16+12+3
        res = viabilidade.verificar_programa(prog, tuple(e["lote"]),
                                             {"frente": 5.0, "laterais": 1.5, "fundos": 1.5})
        checar(tid, res["viavel"] and res["footprint_max"] == esp["footprint_max"],
               f"viavel={res['viavel']} footprint={res['footprint_max']}")
    elif t["uc"] == "PIPELINE" and "texto" in e:
        r = run_pipeline_dummy()
        checar(tid, any("?" in m for m in r.mensagens), "pergunta fática presente")
    elif t["uc"] == "PIPELINE" and "lacuna" in e:
        r = run_pipeline_dummy()
        checar(tid, len(r.premissas) > 0 and all(p.fonte for p in r.premissas),
               "premissa registrada com fonte")
    elif t["uc"] == "AUDITORIA" and "area_piso" in e:
        v = regras.r001_iluminacao(e["area_piso"], e["area_janela"])
        checar(tid, v.status.value == esp["status_R-001"], "R-001")
    elif t["uc"] == "AUDITORIA" and "largura_corredor" in e:
        v = regras.r005_corredor(e["largura_corredor"])
        checar(tid, v.status.value == esp["status_R-005"], "R-005")
    elif t["uc"] == "AUDITORIA" and "area" in e:
        v = regras.r003_dormitorio(e["area"], e["menor_dim"])
        checar(tid, v.status.value == esp["status_R-003"], "R-003")
    elif t["uc"] == "TRANSPORTES":
        v = regras.r094_raio_minimo(e["v"], e["raio"])
        checar(tid, v.status.value == esp["status_R-094"], "R-094")
    elif t["uc"] == "CORRECAO" and e.get("aceite") is False:
        p = PropostaCorrecao("CORR-001", "R-003", "ampliar quarto", aceita=False)
        snap = {"geometria": "original"}
        resultado = aplicar(p, snap, lambda s, pr: {"geometria": "alterada"})
        checar(tid, resultado == snap, "snapshot intacto sem aceite")
    elif t["uc"] == "CORRECAO" and e.get("correcao") == "ampliar_quarto":
        props = gerar_propostas([{
            "regra": "R-003",
            "impacto": ["corredor passa de 1,20 para 1,00 m (R-005)"]}])
        ok = bool(props) and bool(props[0].impacto) and "R-005" in props[0].impacto[0]
        checar(tid, ok, "cascata declarada")
    elif t["uc"] == "ORCAMENTO" and "dsl" in e:
        dsl = json.loads((SUITE / e["dsl"]).read_text(encoding="utf-8"))
        qt = orcamento.extrair_quantidades(dsl)
        checar(tid, qt["portas"] == esp["portas"], f"portas={qt['portas']}")
    elif t["uc"] == "INTEGRACAO":
        data = json.loads((SUITE / "dsl" / "uc_integ_001_consolidado.json")
                          .read_text(encoding="utf-8"))
        vg = data["verificacao_geometrica"]
        conflito = False
        for pil in vg["pilares"]:
            rp = _ret_pilar(pil)
            for porta in vg["portas"]:
                if _intersecta(rp, porta["retangulo"]):
                    conflito = True
        checar(tid, not conflito, "nenhum pilar intersecta vão de porta")
    elif t["uc"] == "FATICO":
        from modules import fatico
        termo = fatico.termo_dispensa("2026-12-07T00:00:00")
        checar(tid, "TERMO DE DISPENSA" in termo, "termo gerado sem falsificar status")
    else:
        print(f"  [SKIP] {tid}: verificação a mapear")


def test_auditoria_uc001():
    """Caso-âncora: a planta final do UC-001 não pode ter reprovados."""
    ficha = auditoria.auditar_uc001()
    checar("T-801", not ficha.tem_reprovado(),
           f"UC-001 sem reprovações (resumo: {ficha.resumo()})")


def main():
    casos = SUITE / "tests" / "casos_de_teste.jsonl"
    for linha in casos.read_text(encoding="utf-8").splitlines():
        if linha.strip():
            run_caso(json.loads(linha))
    test_auditoria_uc001()
    print("\nResumo:", "TODOS PASSARAM ✔" if not FALHAS else f"FALHAS: {FALHAS}")
    sys.exit(1 if FALHAS else 0)


if __name__ == "__main__":
    main()
