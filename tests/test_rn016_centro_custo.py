"""RN-016: tabela de limites por centro de custo, lida do arquivo (spec 4.5)."""

import json
from decimal import Decimal as D

import pytest

from conftest import POLITICA_V4, avaliar, despesa, tabela_v4
from reembolso.entrada import EntradaInvalida
from reembolso.politica import carregar_tabela_arquivo, carregar_tabela_texto, resolver

HOTEL = dict(categoria="hospedagem", fornecedor="Hotel", nf=True)


def _politica_alterada(**mudancas):
    bruto = json.loads(POLITICA_V4.read_text(encoding="utf-8"))
    for caminho, valor in mudancas.items():
        alvo = bruto
        *meio, ultimo = caminho.split("__")
        for k in meio:
            alvo = alvo[k]
        alvo[ultimo] = valor
    return json.dumps(bruto)


def test_rn016_centro_custo_fora_da_tabela_usa_padrao():
    """AMB-018"""
    assert resolver(tabela_v4(), "CC-SUPORTE-N2").centro_custo_aplicado == "padrao"
    r = avaliar(despesa(id="a", valor=70), centro_custo="CC-SUPORTE-N2")
    assert r["a"].valor_reembolsavel == D("60.00")


def test_rn016_centro_custo_ausente_usa_padrao():
    """AMB-018"""
    assert resolver(tabela_v4(), None).centro_custo_aplicado == "padrao"
    r = avaliar(despesa(id="a", valor=70), centro_custo=None)
    assert r["a"].valor_reembolsavel == D("60.00")


def test_rn016_centro_custo_sem_caixa_e_sem_espacos():
    """AMB-018"""
    p = resolver(tabela_v4(), "  cc-comercial ")
    assert p.centro_custo_aplicado == "CC-COMERCIAL"
    assert p.limites_diarios["alimentacao"] == D("90.00")


def test_rn016_cc_comercial_aplica_limites_proprios():
    r = avaliar(despesa(id="a", valor=100),
                despesa(id="t", categoria="transporte_urbano", valor=160),
                centro_custo="CC-COMERCIAL")
    assert (r["a"].status, r["a"].valor_reembolsavel) == ("parcial", D("90.00"))
    assert (r["t"].status, r["t"].valor_reembolsavel) == ("parcial", D("150.00"))


def test_rn016_categoria_so_do_cc_vale_para_ele():
    """e-001: representação no CC-COMERCIAL, limite 300."""
    r = avaliar(despesa(id="e-001", data="2026-07-13", categoria="representacao", valor=340),
                centro_custo="CC-COMERCIAL")
    a = r["e-001"]
    assert (a.status, a.motivo, a.valor_reembolsavel) == ("parcial", "LIMITE_DIARIO_PARCIAL", D("300.00"))


def test_rn016_amb019_categoria_de_outro_cc_e_fora_da_politica():
    """f-003: representação no padrão."""
    a = avaliar(despesa(id="f-003", categoria="representacao", valor=190),
                centro_custo="CC-SUPORTE-N2")["f-003"]
    assert (a.status, a.motivo) == ("recusado", "CATEGORIA_FORA_DA_POLITICA")
    assert "padrao" in a.justificativa


def test_rn016_amb017_categoria_faltando_no_cc_usa_padrao_com_observacao():
    a = avaliar(despesa(id="h", valor=300, **HOTEL), centro_custo="CC-ADM")["h"]
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("250.00"))
    assert "LIMITE_DO_PADRAO" in a.observacoes


def test_rn016_cc_adm_alimentacao_45_sem_observacao_de_padrao():
    a = avaliar(despesa(id="a", valor=50), centro_custo="CC-ADM")["a"]
    assert a.valor_reembolsavel == D("45.00")
    assert "LIMITE_DO_PADRAO" not in a.observacoes


def test_rn016_padrao_tem_os_numeros_da_v3():
    p = resolver(tabela_v4(), "CC-QUALQUER")
    assert p.limites_diarios == {"alimentacao": D("60.00"), "transporte_urbano": D("80.00"),
                                 "hospedagem": D("250.00")}
    assert p.limiar_nota_fiscal == D("100.00")
    assert p.fator_viagem == D("1.5")
    assert p.categorias_por_diaria == {"hospedagem"}


def test_rn016_trocar_limite_no_arquivo_muda_o_resultado():
    """Spec 9: mudar o arquivo muda o cálculo sem mudar o sistema."""
    tabela = carregar_tabela_texto(_politica_alterada(padrao__alimentacao__limite=70))
    assert resolver(tabela, None).limites_diarios["alimentacao"] == D("70")


def test_rn016_amb031_vigencia_nao_muda_o_calculo():
    tabela = carregar_tabela_texto(_politica_alterada(vigencia="2027-01-01"))
    assert resolver(tabela, None).limites_diarios["alimentacao"] == D("60.00")


@pytest.mark.parametrize("mudanca, trecho", [
    ({"padrao__alimentacao__periodicidade": "semana"}, "periodicidade"),      # AMB-033
    ({"padrao__alimentacao__limite": -1}, "negativo"),
    ({"padrao__alimentacao__limite": "60"}, "limite"),
    ({"moeda_base": "USD"}, "moeda_base"),
    ({"nota_fiscal_obrigatoria_acima_de": None}, "nota_fiscal"),
    ({"padrao": []}, "padrao"),
])
def test_rn016_amb030_arquivo_de_politica_invalido(mudanca, trecho):
    with pytest.raises(EntradaInvalida, match=trecho):
        carregar_tabela_texto(_politica_alterada(**mudanca))


def test_rn016_amb030_politica_malformada_ou_inexistente(tmp_path):
    with pytest.raises(EntradaInvalida, match="JSON malformado"):
        carregar_tabela_texto("{")
    with pytest.raises(EntradaInvalida, match="não foi possível ler"):
        carregar_tabela_arquivo(tmp_path / "nao-existe.json")
