from decimal import Decimal as D

import pytest

from reembolso.normalizacao import diarias_da_descricao
from conftest import avaliar, despesa


def hotel(id="h", valor=480, descricao="Hotel Rio - 2 diarias", **kw):
    return despesa(id=id, data="2026-07-14", categoria="hospedagem", valor=valor,
                   descricao=descricao, fornecedor=kw.pop("fornecedor", "Hotel"), **kw)


@pytest.mark.parametrize("texto,n", [
    ("Hotel Rio - 2 diarias", 2),
    ("Airbnb 3 noites", 3),
    ("2 Diárias", 2),
    ("duas noites no hotel", 2),
    ("TRÊS PERNOITES", 3),
    ("hotel 4noites", 4),
    ("1 diaria", 1),
    ("Hotel", None),
    ("0 diarias", None),
    ("Diaria em espaco compartilhado", None),
    (None, None),
])
def test_rn015_leitura_da_quantidade(texto, n):
    assert diarias_da_descricao(texto) == n


def test_rn015_d010_duas_diarias_de_240_e_reembolsada_integralmente():
    a = avaliar(hotel(id="d-010"))["d-010"]
    assert (a.status, a.motivo, a.valor_reembolsavel) == ("aprovado", "DENTRO_DO_LIMITE", D("480.00"))
    assert a.limite_diario == D("500.00")
    assert "DIARIAS_LIDAS_DA_DESCRICAO" in a.observacoes
    assert "2 diárias × R$ 250.00" in a.justificativa


def test_rn015_tres_noites_acima_do_limite_e_parcial():
    a = avaliar(hotel(valor=900, descricao="3 noites"))["h"]
    assert (a.status, a.valor_reembolsavel) == ("parcial", D("750.00"))


def test_rn015_por_extenso():
    a = avaliar(hotel(descricao="duas noites"))["h"]
    assert a.valor_reembolsavel == D("480.00")


def test_rn015_uma_diaria_nao_gera_observacao():
    a = avaliar(hotel(valor=200, descricao="1 diaria"))["h"]
    assert a.observacoes == []


def test_rn015_duas_hospedagens_na_mesma_data_compartilham_o_maior_limite():
    r = avaliar(hotel(id="a", valor=480, descricao="2 diarias", fornecedor="Hotel A"),
                hotel(id="b", valor=100, descricao="1 diaria", fornecedor="Hotel B"))
    assert r["a"].valor_reembolsavel == D("480.00")
    assert (r["b"].status, r["b"].valor_reembolsavel) == ("parcial", D("20.00"))
    assert r["b"].limite_diario == D("500.00")


def test_rn015_outra_categoria_ignora_diarias_na_descricao():
    a = avaliar(despesa(categoria="alimentacao", valor=100, descricao="2 diarias"))["d-1"]
    assert a.limite_diario == D("60.00")


def test_rn015_sem_nota_continua_recusada_antes_do_limite():
    """d-013: RN-007 vem antes da etapa de limite."""
    a = avaliar(hotel(id="d-013", valor=690, descricao="Airbnb 3 noites", nf=False))["d-013"]
    assert a.motivo == "NOTA_FISCAL_AUSENTE"
