from decimal import Decimal as D

from conftest import avaliar, despesa

HOTEL = dict(categoria="hospedagem", valor=200, fornecedor="Hotel", nf=True)


def test_rn010_hospedagem_no_dia_amplia_alimentacao_para_90():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-14", valor=85))
    assert r["a"].em_viagem is True
    assert r["a"].limite_diario == D("90.00")
    assert (r["a"].status, r["a"].valor_reembolsavel) == ("aprovado", D("85.00"))


def test_rn010_sem_hospedagem_no_dia_limite_base():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-15", valor=85))
    assert r["a"].em_viagem is False
    assert (r["a"].status, r["a"].valor_reembolsavel) == ("parcial", D("60.00"))


def test_rn010_transporte_em_viagem_vai_a_120():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="t", data="2026-07-14", categoria="transporte_urbano", valor=130))
    assert r["t"].limite_diario == D("120.00")
    assert r["t"].valor_reembolsavel == D("120.00")


def test_rn010_hospedagem_nao_e_ampliada():
    """AMB-007: evita circularidade."""
    a = avaliar(despesa(id="h", data="2026-07-14", categoria="hospedagem", valor=300))["h"]
    assert a.em_viagem is True
    assert a.limite_diario == D("250.00")
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("250.00"))


def test_rn010_hospedagem_sem_nota_ainda_caracteriza_viagem():
    r = avaliar(despesa(id="h", data="2026-07-22", categoria="hospedagem", valor=690, nf=False),
                despesa(id="a", data="2026-07-22", valor=85))
    assert r["h"].motivo == "NOTA_FISCAL_AUSENTE"
    assert (r["a"].em_viagem, r["a"].valor_reembolsavel) == (True, D("85.00"))


def test_rn010_hospedagem_fora_do_periodo_nao_caracteriza_viagem():
    per = {"inicio": "2026-07-15", "fim": "2026-07-31"}
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-15", valor=85), periodo=per)
    assert r["a"].em_viagem is False


def test_rn010_hospedagem_duplicada_conta_uma_vez_e_ainda_caracteriza_viagem():
    r = avaliar(despesa(id="h1", data="2026-07-14", **HOTEL),
                despesa(id="h2", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-14", valor=85))
    assert r["h2"].motivo == "DUPLICATA"
    assert r["a"].valor_reembolsavel == D("85.00")


def test_rn010_hospedagem_com_valor_negativo_nao_caracteriza_viagem():
    r = avaliar(despesa(id="h", data="2026-07-14", categoria="hospedagem", valor=-100),
                despesa(id="a", data="2026-07-14", valor=85))
    assert r["a"].em_viagem is False


def test_rn010_todos_os_itens_da_data_recebem_em_viagem():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="x", data="2026-07-14", categoria="coworking"))
    assert r["x"].em_viagem is True


def test_rn010_justificativa_menciona_ampliacao():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-14", valor=85))
    assert "viagem" in r["a"].justificativa
