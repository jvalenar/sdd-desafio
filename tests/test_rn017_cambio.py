"""RN-017 (parte 1): campo moeda na entrada e busca da cotação no arquivo de câmbio."""

import json
from datetime import date
from decimal import Decimal as D
from pathlib import Path

import pytest

from conftest import despesa, entrada_json
from reembolso import cambio
from reembolso.entrada import EntradaInvalida, carregar_texto

CAMBIO_V4 = Path(__file__).resolve().parents[1] / "exemplos" / "envelope" / "cambio.json"


@pytest.fixture(scope="module")
def cambio_v4():
    return cambio.carregar_arquivo(CAMBIO_V4)


def _moeda(valor_moeda):
    d = despesa(id="x")
    d["moeda"] = valor_moeda
    return carregar_texto(entrada_json(d)).despesas[0].moeda


def test_rn017_moeda_ausente_e_brl():
    assert carregar_texto(entrada_json(despesa(id="x"))).despesas[0].moeda == "BRL"


def test_rn017_amb028_moeda_sem_caixa_e_sem_espacos():
    assert _moeda(" eur ") == "EUR"


@pytest.mark.parametrize("ruim", ["", "   ", 12, True])
def test_rn017_amb028_moeda_vazia_ou_nao_texto_e_entrada_invalida(ruim):
    with pytest.raises(EntradaInvalida, match="moeda"):
        _moeda(ruim)


def test_rn017_cotacao_do_proprio_dia(cambio_v4):
    c = cambio_v4.cotacao("EUR", date(2026, 7, 14))
    assert (c.taxa, c.data) == (D("5.93"), date(2026, 7, 14))


def test_rn017_amb024_sabado_usa_a_sexta(cambio_v4):
    """e-004: 18/07 é sábado; vale a cotação de 17/07."""
    c = cambio_v4.cotacao("EUR", date(2026, 7, 18))
    assert (c.taxa, c.data) == (D("5.96"), date(2026, 7, 17))


def test_rn017_amb024_depois_da_ultima_data_usa_a_ultima(cambio_v4):
    assert cambio_v4.cotacao("USD", date(2026, 7, 31)).data == date(2026, 7, 28)


def test_rn017_amb025_moeda_que_nao_existe(cambio_v4):
    """e-006: GBP."""
    assert cambio_v4.cotacao("GBP", date(2026, 7, 21)) is None


def test_rn017_amb025_antes_da_primeira_cotacao(cambio_v4):
    assert cambio_v4.cotacao("USD", date(2026, 7, 1)) is None


@pytest.mark.parametrize("bruto, trecho", [
    ({"moeda_base": "USD", "taxas": {}}, "moeda_base"),
    ({"moeda_base": "BRL"}, "taxas"),
    ({"moeda_base": "BRL", "taxas": {"2026-02-30": {"USD": 5}}}, "data inválida"),
    ({"moeda_base": "BRL", "taxas": {"2026-07-13": {"USD": 0}}}, "maior que zero"),
    ({"moeda_base": "BRL", "taxas": {"2026-07-13": {"USD": "5.4"}}}, "maior que zero"),
])
def test_rn017_amb030_arquivo_de_cambio_invalido(bruto, trecho):
    with pytest.raises(EntradaInvalida, match=trecho):
        cambio.carregar_texto(json.dumps(bruto))


def test_rn017_amb030_cambio_inexistente(tmp_path):
    with pytest.raises(EntradaInvalida, match="não foi possível ler"):
        cambio.carregar_arquivo(tmp_path / "nao-existe.json")
