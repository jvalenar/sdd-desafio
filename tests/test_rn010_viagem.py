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


# ------------------------------------------------------------ T-018 (spec 2.0)
def test_rn010_amb032_viagem_cobre_as_noites_da_hospedagem():
    """e-007 + e-008: hotel de 3 noites em 22/07, almoço de R$ 95 em 23/07 (CC-COMERCIAL)."""
    r = avaliar(despesa(id="e-007", data="2026-07-22", categoria="hospedagem", valor=1200,
                        fornecedor="Premier Inn", descricao="Hotel Londres - 3 noites"),
                despesa(id="e-008", data="2026-07-23", valor=95, fornecedor="Tavola"),
                centro_custo="CC-COMERCIAL")
    assert r["e-008"].em_viagem is True
    assert r["e-008"].limite_diario == D("135.00")
    assert (r["e-008"].status, r["e-008"].valor_reembolsavel) == ("aprovado", D("95.00"))


def test_rn010_amb032_ultima_noite_ainda_e_viagem_e_checkout_nao():
    hotel = despesa(id="h", data="2026-07-22", categoria="hospedagem", valor=600,
                    fornecedor="Hotel", descricao="3 noites")
    r = avaliar(hotel, despesa(id="d24", data="2026-07-24", valor=85),
                despesa(id="d25", data="2026-07-25", valor=85))
    assert r["d24"].em_viagem is True
    assert r["d25"].em_viagem is False


def test_rn010_amb032_hospedagem_sem_quantidade_cobre_so_o_dia():
    r = avaliar(despesa(id="h", data="2026-07-14", **HOTEL),
                despesa(id="a", data="2026-07-15", valor=85))
    assert r["a"].em_viagem is False


def test_rn010_amb022_representacao_nao_e_ampliada():
    r = avaliar(despesa(id="h", data="2026-07-13", categoria="hospedagem", valor=300, fornecedor="H"),
                despesa(id="r", data="2026-07-13", categoria="representacao", valor=340),
                centro_custo="CC-COMERCIAL")
    assert r["r"].em_viagem is True
    assert r["r"].limite_diario == D("300.00")


def test_rn010_percentual_vem_do_arquivo():
    import json
    from conftest import POLITICA_V4, entrada_json
    from reembolso.entrada import carregar_texto
    from reembolso.motor import avaliar as motor
    from reembolso.politica import carregar_tabela_texto, resolver
    bruto = json.loads(POLITICA_V4.read_text(encoding="utf-8"))
    bruto["acrescimo_em_viagem_percentual"] = 100
    politica = resolver(carregar_tabela_texto(json.dumps(bruto)), None)
    e = carregar_texto(entrada_json(despesa(id="h", data="2026-07-14", **HOTEL),
                                    despesa(id="a", data="2026-07-14", valor=200)))
    a = {x.despesa.id: x for x in motor(e, politica)}["a"]
    assert a.limite_diario == D("120.00")
