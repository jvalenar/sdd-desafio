from decimal import Decimal as D

import pytest

from conftest import avaliar, despesa


def test_rn008_limite_e_por_dia_nao_por_despesa():
    """AMB-001: d-001 + d-002 em 2026-07-03 somam contra um único teto de 60."""
    r = avaliar(
        despesa(id="d-001", data="2026-07-03", valor=72.50, fornecedor="Tavola"),
        despesa(id="d-002", data="2026-07-03", valor=38.00, fornecedor="Cantina"),
    )
    assert r["d-001"].valor_reembolsavel + r["d-002"].valor_reembolsavel == D("60.00")


def test_rn009_primeira_leva_o_limite_e_segunda_fica_esgotada():
    """AMB-003: consumo na ordem de processamento."""
    r = avaliar(
        despesa(id="d-001", data="2026-07-03", valor=72.50, fornecedor="Tavola"),
        despesa(id="d-002", data="2026-07-03", valor=38.00, fornecedor="Cantina"),
    )
    assert (r["d-001"].status, r["d-001"].motivo) == ("parcial", "LIMITE_DIARIO_PARCIAL")
    assert r["d-001"].valor_reembolsavel == D("60.00")
    assert r["d-001"].valor_glosado == D("12.50")
    assert (r["d-002"].status, r["d-002"].motivo) == ("recusado", "LIMITE_DIARIO_ESGOTADO")
    assert r["d-002"].valor_reembolsavel == D("0")


def test_rn009_saldo_restante_vai_para_a_seguinte():
    r = avaliar(
        despesa(id="a", valor=40, fornecedor="A"),
        despesa(id="b", valor=30, fornecedor="B"),
    )
    assert r["a"].status == "aprovado"
    assert (r["b"].status, r["b"].valor_reembolsavel) == ("parcial", D("20.00"))


def test_rn009_parcial_corta_excedente_nao_recusa_inteiro():
    """AMB-002."""
    a = avaliar(despesa(id="d-003", categoria="transporte_urbano", valor=100.00, nf=False))["d-003"]
    assert (a.status, a.valor_reembolsavel, a.valor_glosado) == ("parcial", D("80.00"), D("20.00"))


def test_rn009_valor_igual_ao_limite_e_integral():
    """AMB-016."""
    a = avaliar(despesa(valor=60.00))["d-1"]
    assert (a.status, a.motivo, a.valor_reembolsavel) == ("aprovado", "DENTRO_DO_LIMITE", D("60.00"))


def test_rn009_categoria_em_caixa_alta_no_ultimo_dia():
    a = avaliar(despesa(id="d-014", data="2026-07-31", categoria="ALIMENTACAO", valor=61))["d-014"]
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("60.00"))


@pytest.mark.parametrize("categoria,limite", [
    ("alimentacao", "60.00"), ("transporte_urbano", "80.00"), ("hospedagem", "250.00"),
])
def test_rn008_limites_base_por_categoria(categoria, limite):
    a = avaliar(despesa(categoria=categoria, valor=999))["d-1"]
    assert a.limite_diario == D(limite)
    assert a.valor_reembolsavel == D(limite)


def test_rn008_hospedagem_sem_quantidade_na_descricao_conta_uma_diaria():
    """AMB-010 (v1.2): sem indicação de diárias, vale 1."""
    a = avaliar(despesa(id="h", categoria="hospedagem", valor=480, descricao="Hotel"))["h"]
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("250.00"))


def test_rn008_saldo_e_separado_por_categoria():
    r = avaliar(
        despesa(id="a", categoria="alimentacao", valor=60),
        despesa(id="b", categoria="transporte_urbano", valor=80),
    )
    assert r["a"].status == r["b"].status == "aprovado"


def test_rn008_saldo_e_separado_por_data():
    r = avaliar(despesa(id="a", data="2026-07-10", valor=60),
                despesa(id="b", data="2026-07-11", valor=60))
    assert r["a"].status == r["b"].status == "aprovado"


def test_rn009_recusada_por_nota_nao_consome_saldo():
    """AMB-014: transporte 150 sem nota + 50 com nota no mesmo dia."""
    r = avaliar(
        despesa(id="a", categoria="transporte_urbano", valor=150, nf=False, fornecedor="A"),
        despesa(id="b", categoria="transporte_urbano", valor=50, nf=True, fornecedor="B"),
    )
    assert r["a"].motivo == "NOTA_FISCAL_AUSENTE"
    assert (r["b"].status, r["b"].valor_reembolsavel) == ("aprovado", D("50.00"))


def test_rn009_duplicata_nao_consome_saldo():
    r = avaliar(despesa(id="a", valor=30), despesa(id="b", valor=30))
    assert r["a"].valor_reembolsavel == D("30.00")
    assert r["b"].motivo == "DUPLICATA"


def test_rn009_limite_diario_e_nulo_quando_recusada_antes_da_etapa():
    a = avaliar(despesa(categoria="coworking"))["d-1"]
    assert a.limite_diario is None


def test_amb015_fim_de_semana_nao_afeta():
    """AMB-015: 2026-07-18 é sábado."""
    a = avaliar(despesa(id="d-012", data="2026-07-18", valor=47.20))["d-012"]
    assert (a.status, a.valor_reembolsavel) == ("aprovado", D("47.20"))
