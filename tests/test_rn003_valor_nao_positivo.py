from decimal import Decimal

from conftest import avaliar, despesa


def test_rn003_estorno_negativo_e_recusado():
    r = avaliar(despesa(id="d-009", categoria="transporte_urbano", valor=-45.00, nf=False))
    a = r["d-009"]
    assert a.status == "recusado"
    assert a.motivo == "VALOR_NAO_POSITIVO"
    assert a.valor_reembolsavel == Decimal("0")
    assert a.valor_glosado == Decimal("0")


def test_rn003_valor_zero_e_recusado():
    a = avaliar(despesa(valor=0))["d-1"]
    assert a.motivo == "VALOR_NAO_POSITIVO"


def test_rn003_valor_que_arredonda_para_zero_e_recusado():
    a = avaliar(despesa(valor=0.004))["d-1"]
    assert a.motivo == "VALOR_NAO_POSITIVO"


def test_rn003_estorno_nao_abate_outra_despesa_do_dia():
    """AMB-009: o estorno não devolve saldo nem reduz o reembolso de outra despesa."""
    r = avaliar(
        despesa(id="a", categoria="transporte_urbano", valor=50),
        despesa(id="b", categoria="transporte_urbano", valor=-45),
    )
    assert r["a"].valor_reembolsavel == Decimal("50.00")
    assert r["b"].valor_reembolsavel == Decimal("0")
