"""Testes para o modulo puro model/via_placas (Bloco IV-D - biblioteca de placas MBST)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from model import via_placas as P


def test_biblioteca_nao_vazia():
    """A biblioteca deve ter placas cadastradas."""
    assert len(P.PLACAS_BIBLIOTECA) > 0


def test_placas_tem_categorias_validas():
    """Todas as placas devem ter categoria valida."""
    for p in P.PLACAS_BIBLIOTECA.values():
        assert p.categoria in P.CATEGORIAS, "categoria invalida: %s" % p.categoria


def test_placas_tem_formatos_validos():
    """Todas as placas devem ter formato valido."""
    for p in P.PLACAS_BIBLIOTECA.values():
        assert p.formato in P.FORMATOS, "formato invalido: %s" % p.formato


def test_placas_nao_confirmadas_inicialmente():
    """Inicialmente nenhuma placa esta confirmada (valores de partida)."""
    assert len(P.placas_confirmadas()) == 0
    assert len(P.placas_nao_confirmadas()) == len(P.PLACAS_BIBLIOTECA)


def test_buscar_placa_existente():
    """Buscar placa existente deve retornar o objeto."""
    p = P.buscar_placa("R-1")
    assert p is not None
    assert p.codigo == "R-1"
    assert p.nome == "PARE"
    assert p.categoria == "REGULAMENTACAO"


def test_buscar_placa_inexistente():
    """Buscar placa inexistente deve retornar None."""
    assert P.buscar_placa("ZZ-99") is None


def test_buscar_placa_case_insensitive():
    """Busca deve ser case insensitive."""
    assert P.buscar_placa("r-1") is not None
    assert P.buscar_placa("R-1") is not None


def test_placas_por_categoria():
    """Filtro por categoria deve funcionar."""
    regul = P.placas_por_categoria("REGULAMENTACAO")
    assert len(regul) > 0
    assert all(p.categoria == "REGULAMENTACAO" for p in regul)


def test_dimensoes_circulo():
    """Dimensoes de placa circular deve mostrar diametro."""
    p = P.buscar_placa("R-1")
    d = P.dimensoes(p)
    assert "diametro" in d


def test_dimensoes_retangulo():
    """Dimensoes de placa retangular deve mostrar largura x altura."""
    p = P.buscar_placa("I-1")
    d = P.dimensoes(p)
    assert "x" in d


def test_incluir_placa_valida():
    """Incluir placa valida deve funcionar."""
    antes = len(P.PLACAS_BIBLIOTECA)
    placa = P.Placa(codigo="TEST-1", nome="Placa Teste", categoria="REGULAMENTACAO",
                    formato="RETANGULO", largura=0.60, altura=0.40, fonte="TESTE")
    err = P.incluir_placa(placa)
    assert err is None
    assert len(P.PLACAS_BIBLIOTECA) == antes + 1
    assert P.buscar_placa("TEST-1") is not None
    # limpa
    P.apagar_placa("TEST-1")


def test_incluir_placa_codigo_vazio():
    """Codigo vazio deve rejeitar."""
    placa = P.Placa(codigo="", nome="Teste", categoria="REGULAMENTACAO")
    err = P.incluir_placa(placa)
    assert err is not None and "obrigatorio" in err


def test_incluir_placa_categoria_invalida():
    """Categoria invalida deve rejeitar."""
    placa = P.Placa(codigo="TEST-2", nome="Teste", categoria="INVALIDA")
    err = P.incluir_placa(placa)
    assert err is not None


def test_incluir_placa_formato_invalido():
    """Formato invalido deve rejeitar."""
    placa = P.Placa(codigo="TEST-3", nome="Teste", categoria="REGULAMENTACAO", formato="INVALIDO")
    err = P.incluir_placa(placa)
    assert err is not None


def test_incluir_placa_circular_sem_diametro():
    """Placa circular sem diametro deve rejeitar."""
    placa = P.Placa(codigo="TEST-4", nome="Teste", categoria="REGULAMENTACAO", formato="CIRCULO")
    err = P.incluir_placa(placa)
    assert err is not None and "diametro" in err


def test_apagar_placa():
    """Apagar placa existente deve funcionar."""
    placa = P.Placa(codigo="TEST-5", nome="Placa Temporaria", categoria="ADVERTENCIA",
                    formato="TRIANGULO", lado=0.60)
    P.incluir_placa(placa)
    assert P.apagar_placa("TEST-5") is True
    assert P.buscar_placa("TEST-5") is None


def test_apagar_placa_inexistente():
    """Apagar placa inexistente deve retornar False."""
    assert P.apagar_placa("NAO_EXISTE") is False


def test_posicao_padrao():
    """Regras de posicao padrao devem retornar dict valido."""
    for tipo in ("urbana", "rural"):
        pos = P.posicao_padrao(tipo)
        assert "afast" in pos
        assert "alt_borda" in pos
        assert "angulo" in pos


def test_resumo_biblioteca():
    """Resumo deve conter contagem de placas."""
    txt = P.resumo_biblioteca()
    assert str(len(P.PLACAS_BIBLIOTECA)) in txt
    assert "Confirmadas:" in txt


def test_nomes_reais_conferidos():
    """Confirma identificadores reais usados pelo modulo."""
    import model.via_placas as M
    assert hasattr(M, "PLACAS_BIBLIOTECA")
    assert hasattr(M, "Placa")
    assert hasattr(M, "buscar_placa")
    assert hasattr(M, "incluir_placa")
    assert hasattr(M, "apagar_placa")
    assert hasattr(M, "placas_nao_confirmadas")
    assert hasattr(M, "placas_confirmadas")
    assert hasattr(M, "posicao_padrao")
    assert hasattr(M, "dimensoes")
    assert hasattr(M, "resumo_biblioteca")
