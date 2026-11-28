from decimal import Decimal

import pytest

from conftest import avaliar, despesa


def test_rn007_exatamente_100_sem_nota_nao_exige_nota():
    """AMB-004: 'acima de' é estritamente maior."""
    a = avaliar(despesa(id="d-003", categoria="transporte_urbano", valor=100.00, nf=False))["d-003"]
    assert a.motivo != "NOTA_FISCAL_AUSENTE"


def test_rn007_um_centavo_acima_sem_nota_e_recusado_integralmente():
    """AMB-006: recusa integral, não paga até 100."""
    a = avaliar(despesa(id="d-004", categoria="transporte_urbano", valor=100.01, nf=False))["d-004"]
    assert a.status == "recusado"
    assert a.motivo == "NOTA_FISCAL_AUSENTE"
    assert a.valor_reembolsavel == Decimal("0")


def test_rn007_hospedagem_690_sem_nota_e_recusada():
    a = avaliar(despesa(id="d-013", categoria="hospedagem", valor=690, nf=False))["d-013"]
    assert a.motivo == "NOTA_FISCAL_AUSENTE"


def test_rn007_acima_de_100_com_nota_segue():
    a = avaliar(despesa(categoria="hospedagem", valor=200, nf=True))["d-1"]
    assert a.motivo != "NOTA_FISCAL_AUSENTE"


def test_rn007_arredondamento_acontece_antes_do_limiar():
    """RN-001 antes de RN-007: 100,004 vira 100,00 e não exige nota."""
    a = avaliar(despesa(categoria="transporte_urbano", valor=100.004, nf=False))["d-1"]
    assert a.motivo != "NOTA_FISCAL_AUSENTE"


def test_rn007_limiar_e_por_despesa_nao_pela_soma_do_dia():
    """AMB-005: duas despesas de 60 sem nota no mesmo dia não exigem nota."""
    r = avaliar(
        despesa(id="a", categoria="transporte_urbano", valor=60, nf=False, fornecedor="A"),
        despesa(id="b", categoria="transporte_urbano", valor=60, nf=False, fornecedor="B"),
    )
    assert r["a"].motivo != "NOTA_FISCAL_AUSENTE"
    assert r["b"].motivo != "NOTA_FISCAL_AUSENTE"


@pytest.mark.parametrize("valor", [0.01, 50, 99.99, 100])
def test_rn007_ate_100_sem_nota_e_aceito(valor):
    a = avaliar(despesa(categoria="hospedagem", valor=valor, nf=False))["d-1"]
    assert a.motivo != "NOTA_FISCAL_AUSENTE"
