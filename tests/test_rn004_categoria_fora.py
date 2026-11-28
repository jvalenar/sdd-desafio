from decimal import Decimal

from conftest import avaliar, despesa


def test_rn004_coworking_e_recusado_integralmente():
    a = avaliar(despesa(id="d-005", categoria="coworking", valor=89.00))["d-005"]
    assert a.status == "recusado"
    assert a.motivo == "CATEGORIA_FORA_DA_POLITICA"
    assert a.valor_reembolsavel == Decimal("0")
    assert a.valor_glosado == Decimal("89.00")
    assert "coworking" in a.justificativa


def test_rn004_categoria_em_caixa_alta_nao_e_fora_da_politica():
    a = avaliar(despesa(categoria="ALIMENTACAO", valor=10))["d-1"]
    assert a.status == "aprovado"
    assert a.categoria == "alimentacao"
    assert "CATEGORIA_NORMALIZADA" in a.observacoes


def test_rn004_valor_nao_positivo_tem_precedencia_sobre_categoria():
    """Seção 8: primeiro motivo vence."""
    a = avaliar(despesa(categoria="coworking", valor=-1))["d-1"]
    assert a.motivo == "VALOR_NAO_POSITIVO"
