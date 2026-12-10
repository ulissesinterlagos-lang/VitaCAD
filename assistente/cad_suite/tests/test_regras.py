"""Testes unitários (pytest) das regras implementadas."""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from modules import regras, auditoria
from modules.modelos import Status


def test_r001_reprova_janela_insuficiente():
    v = regras.r001_iluminacao(16.2, 2.4)   # 16.2/6 = 2.7 > 2.4
    assert v.status == Status.REPROVADO


def test_r001_aprova_duas_janelas():
    v = regras.r001_iluminacao(16.2, 4.8)
    assert v.status == Status.APROVADO


def test_banheiro_nao_usa_regra_geral():
    """Banheiro com 0,36 m² NÃO pode reprovar: segue regra específica."""
    ficha = auditoria.auditar_ambiente(
        {"tipo": "banheiro", "area": 3.00, "area_janela": 0.36})
    assert not ficha.tem_reprovado()


def test_banheiro_ventilacao_036_aprova():
    assert regras.r_banheiro_ventilacao(0.36).status == Status.APROVADO


def test_banheiro_ventilacao_insuficiente():
    assert regras.r_banheiro_ventilacao(0.30).status == Status.REPROVADO


def test_banheiro_exaustao_mecanica_alerta():
    v = regras.r_banheiro_ventilacao(0.0, exaustao_mecanica=True)
    assert v.status == Status.ALERTA


def test_r003_aprova_quarto_13_5():
    assert regras.r003_dormitorio(13.5, 2.5).status == Status.APROVADO


def test_r003_reprova_menor_dimensao():
    assert regras.r003_dormitorio(12.0, 2.3).status == Status.REPROVADO


def test_r005_corredor():
    assert regras.r005_corredor(1.2).status == Status.APROVADO
    assert regras.r005_corredor(0.8).status == Status.REPROVADO


def test_r015_blondel():
    assert regras.r015_escada(0.28, 0.175).status == Status.APROVADO
    assert regras.r015_escada(0.25, 0.20).status == Status.REPROVADO


def test_r031_laje():
    assert regras.r031_laje(3.0, 10).status == Status.APROVADO
    assert regras.r031_laje(3.0, 8).status == Status.REPROVADO


def test_r046_iluminacao_eletrica():
    assert regras.r046_iluminacao_eletrica(16.2) == 280.0   # 100 + 3×60
    assert regras.r046_iluminacao_eletrica(12.15) == 220.0  # 100 + 2×60


def test_r047_tug():
    assert regras.r047_tug_por_perimetro(16.8) == 4


def test_r060_limites():
    assert regras.r060_pressao_max(450).status == Status.REPROVADO
    assert regras.r060_pressao_min(4).status == Status.REPROVADO


def test_r063_declividade():
    assert regras.r063_declividade_esgoto(100, 1.0).status == Status.APROVADO
    assert regras.r063_declividade_esgoto(50, 2.0).status == Status.REPROVADO


def test_r078_fossa():
    assert regras.r078_fossa_septica(4, 130, 1.0, 0.5, 400) == 720.0


def test_r094_raio():
    assert regras.r094_raio_minimo(60, 150).status == Status.APROVADO
    assert regras.r094_raio_minimo(60, 100).status == Status.REPROVADO


def test_auditoria_uc001_sem_reprovados():
    ficha = auditoria.auditar_uc001()
    assert not ficha.tem_reprovado()
