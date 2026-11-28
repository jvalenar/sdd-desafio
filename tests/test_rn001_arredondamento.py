from decimal import Decimal

import pytest

from reembolso.normalizacao import arredondar


@pytest.mark.parametrize("entrada,esperado", [
    ("33.333", "33.33"),     # d-011 do exemplo
    ("10.005", "10.01"),     # meio centavo sobe
    ("10.004", "10.00"),
    ("100.004", "100.00"),
    ("72.5", "72.50"),
    ("-45", "-45.00"),
    ("0", "0.00"),
])
def test_rn001_arredonda_meio_para_cima(entrada, esperado):
    assert arredondar(Decimal(entrada)) == Decimal(esperado)


def test_rn001_nao_sofre_erro_de_ponto_flutuante():
    # 2.675 em float é 2.67499999...; em Decimal lido do texto, sobe.
    assert arredondar(Decimal("2.675")) == Decimal("2.68")
