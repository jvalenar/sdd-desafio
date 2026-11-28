"""RN-017 (parte 2): conversão para reais antes das regras (AMB-023, 025, 026, 027)."""

from decimal import Decimal as D
from pathlib import Path

import pytest

from conftest import avaliar, despesa
from reembolso import cambio as _cambio

CAMBIO_V4 = _cambio.carregar_arquivo(
    Path(__file__).resolve().parents[1] / "exemplos" / "envelope" / "cambio.json")
COM = "CC-COMERCIAL"


def em(moeda, **kw):
    d = despesa(**kw)
    d["moeda"] = moeda
    return d


def av(*ds, centro_custo=COM):
    return avaliar(*ds, centro_custo=centro_custo, cambio=CAMBIO_V4)


def test_rn017_e002_euro_convertido_e_limitado_em_reais():
    a = av(em("EUR", id="e-002", data="2026-07-14", valor=22))["e-002"]
    assert (a.valor_solicitado, a.taxa_cambio, a.moeda) == (D("130.46"), D("5.93"), "EUR")
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("90.00"))


def test_rn017_amb023_e003_sem_nota_abaixo_de_100_em_reais():
    a = av(em("EUR", id="e-003", data="2026-07-15", valor=14.50, nf=False))["e-003"]
    assert a.valor_solicitado == D("85.26")
    assert (a.status, a.valor_reembolsavel) == ("aprovado", D("85.26"))


def test_rn017_amb023_e005_nota_comparada_em_reais():
    """40 USD < 100, mas R$ 220,00 > 100: exige nota."""
    a = av(em("USD", id="e-005", data="2026-07-20", valor=40, nf=False,
              categoria="transporte_urbano"))["e-005"]
    assert a.valor_solicitado == D("220.00")
    assert (a.status, a.motivo) == ("recusado", "NOTA_FISCAL_AUSENTE")


def test_rn017_amb024_e004_sabado_com_cotacao_de_sexta():
    a = av(em("EUR", id="e-004", data="2026-07-18", valor=30))["e-004"]
    assert a.valor_solicitado == D("178.80")
    assert str(a.data_cotacao) == "2026-07-17"
    assert "COTACAO_DE_DATA_ANTERIOR" in a.observacoes
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("90.00"))


def test_rn017_amb025_e006_moeda_sem_cotacao_recusa_so_o_item():
    r = av(em("GBP", id="e-006", data="2026-07-21", valor=55, categoria="representacao"),
           despesa(id="ok", data="2026-07-21", valor=50))
    assert (r["e-006"].status, r["e-006"].motivo) == ("recusado", "MOEDA_SEM_COTACAO")
    assert r["e-006"].valor_solicitado == D("0.00")
    assert r["e-006"].taxa_cambio is None
    assert "GBP" in r["e-006"].justificativa
    assert r["ok"].status == "aprovado"


def test_rn017_amb025_moeda_sem_cotacao_com_valor_negativo_e_valor_nao_positivo():
    a = av(em("GBP", id="x", valor=-10))["x"]
    assert a.motivo == "VALOR_NAO_POSITIVO"


def test_rn017_amb025_antes_da_primeira_cotacao():
    a = av(em("USD", id="x", data="2026-07-01", valor=10))["x"]
    assert a.motivo == "MOEDA_SEM_COTACAO"


def test_rn017_amb026_arredonda_uma_vez_no_valor_convertido():
    """10,01 USD × 5,42 = 54,2542 → 54,25."""
    a = av(em("USD", id="x", data="2026-07-13", valor=10.01))["x"]
    assert a.valor_solicitado == D("54.25")
    assert "VALOR_ARREDONDADO" in a.observacoes


def test_rn017_amb026_conversao_exata_nao_marca_arredondamento():
    a = av(em("EUR", id="x", data="2026-07-14", valor=22))["x"]
    assert "VALOR_ARREDONDADO" not in a.observacoes


def test_rn017_brl_explicito_igual_a_ausente():
    r = av(em("BRL", id="a", valor=50), despesa(id="b", valor=50, data="2026-07-11"))
    assert r["a"].taxa_cambio is None and r["a"].valor_solicitado == D("50.00")
    assert r["a"].moeda == r["b"].moeda == "BRL"


def test_rn017_amb027_moedas_diferentes_nao_sao_duplicata():
    r = av(em("EUR", id="a", data="2026-07-14", valor=10), em("BRL", id="b", data="2026-07-14", valor=10))
    assert r["b"].motivo != "DUPLICATA"


def test_rn017_amb027_mesma_moeda_e_valor_e_duplicata():
    r = av(em("EUR", id="a", data="2026-07-14", valor=10), em("EUR", id="b", data="2026-07-14", valor=10))
    assert (r["b"].motivo, r["b"].duplicata_de) == ("DUPLICATA", "a")


def test_rn017_limite_diario_soma_moedas_em_reais():
    """EUR e BRL no mesmo dia dividem o saldo, em reais."""
    r = av(em("EUR", id="a", data="2026-07-14", valor=10),   # 59,30
           despesa(id="b", data="2026-07-14", valor=50, fornecedor="Outro"))
    assert r["a"].valor_reembolsavel == D("59.30")
    assert (r["b"].status, r["b"].valor_reembolsavel) == ("parcial", D("30.70"))


def test_rn017_f004_dolar_no_padrao():
    a = av(em("USD", id="f-004", data="2026-07-21", valor=12, categoria="transporte_urbano"),
           centro_custo="CC-SUPORTE-N2")["f-004"]
    assert (a.valor_solicitado, a.status) == (D("65.76"), "aprovado")
