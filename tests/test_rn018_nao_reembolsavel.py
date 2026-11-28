"""RN-018: categoria com limite 0 no centro de custo."""

from decimal import Decimal as D

from conftest import avaliar, despesa

ENG = "CC-ENG-PLATAFORMA"
HOTEL = dict(categoria="hospedagem", fornecedor="Hotel", nf=True)


def test_rn018_hospedagem_no_eng_plataforma_e_recusada():
    """d-010 no exemplo original."""
    a = avaliar(despesa(id="d-010", data="2026-07-14", valor=480, descricao="Hotel Rio - 2 diarias", **HOTEL),
                centro_custo=ENG)["d-010"]
    assert (a.status, a.motivo, a.valor_reembolsavel) == ("recusado", "NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO", D("0.00"))
    assert "CC-ENG-PLATAFORMA" in a.justificativa and "R$ 0.00" in a.justificativa


def test_rn018_amb020_vem_antes_da_nota_fiscal():
    """d-013: R$ 690 sem nota — o motivo é o limite 0, não a nota."""
    a = avaliar(despesa(id="d-013", data="2026-07-22", categoria="hospedagem", valor=690,
                        fornecedor="Airbnb", nf=False), centro_custo=ENG)["d-013"]
    assert a.motivo == "NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO"


def test_rn018_amb021_hospedagem_nao_reembolsavel_ainda_marca_viagem():
    r = avaliar(despesa(id="h", data="2026-07-14", valor=200, **HOTEL),
                despesa(id="a", data="2026-07-14", valor=100), centro_custo=ENG)
    assert r["h"].motivo == "NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO"
    assert r["a"].em_viagem is True
    assert r["a"].limite_diario == D("112.50")  # 75 × 1,5
    assert (r["a"].status, r["a"].valor_reembolsavel) == ("aprovado", D("100.00"))


def test_rn018_outras_categorias_do_eng_seguem_normais():
    a = avaliar(despesa(id="a", valor=80), centro_custo=ENG)["a"]
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("75.00"))


def test_rn018_recusada_por_limite_zero_nao_e_limite_esgotado():
    a = avaliar(despesa(id="h", valor=50, **HOTEL), centro_custo=ENG)["h"]
    assert a.motivo != "LIMITE_DIARIO_ESGOTADO"
    assert a.limite_diario is None
