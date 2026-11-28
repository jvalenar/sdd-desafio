import pytest

from reembolso.normalizacao import normalizar_categoria
from conftest import tabela_v4
from reembolso.politica import resolver


@pytest.mark.parametrize("texto", ["alimentacao", "ALIMENTACAO", " Alimentação ", "AlImEnTaÇãO"])
def test_rn002_variacoes_de_alimentacao_sao_a_mesma_categoria(texto):
    assert normalizar_categoria(texto) == "alimentacao"


@pytest.mark.parametrize("texto", ["transporte urbano", "Transporte-Urbano", "TRANSPORTE_URBANO"])
def test_rn002_espaco_e_hifen_equivalem_a_underscore(texto):
    assert normalizar_categoria(texto) == "transporte_urbano"


def test_rn002_categorias_reconhecidas_sao_exatamente_as_tres():
    # v4: o padrão aceita as mesmas três categorias da v3 (RN-016)
    assert resolver(tabela_v4(), None).categorias == {"alimentacao", "transporte_urbano", "hospedagem"}


def test_rn002_coworking_continua_coworking():
    assert normalizar_categoria("coworking") == "coworking"
