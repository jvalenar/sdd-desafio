"""Spec 7.3 e 7.4: resultado esperado dos arquivos do envelope (política v4)."""

from pathlib import Path

import pytest

from reembolso import cambio, saida
from reembolso.entrada import carregar_arquivo
from reembolso.motor import avaliar
from reembolso.politica import carregar_tabela_arquivo, resolver

ENVELOPE = Path(__file__).resolve().parents[1] / "exemplos" / "envelope"


def _rodar(nome):
    e = carregar_arquivo(ENVELOPE / nome)
    p = resolver(carregar_tabela_arquivo(ENVELOPE / "politica-v4.json"), e.colaborador.get("centro_custo"))
    c = cambio.carregar_arquivo(ENVELOPE / "cambio.json")
    return saida.montar(e, avaliar(e, p, c), p)


# id: (moeda, solicitado em reais, status, motivo, reembolsável) — tabela 7.3
ESPERADO_7_3 = {
    "e-001": ("BRL", 340.00, "parcial", "LIMITE_DIARIO_PARCIAL", 300.00),
    "e-002": ("EUR", 130.46, "parcial", "LIMITE_DIARIO_PARCIAL", 90.00),
    "e-003": ("EUR", 85.26, "aprovado", "DENTRO_DO_LIMITE", 85.26),
    "e-004": ("EUR", 178.80, "parcial", "LIMITE_DIARIO_PARCIAL", 90.00),
    "e-005": ("USD", 220.00, "recusado", "NOTA_FISCAL_AUSENTE", 0.00),
    "e-006": ("GBP", 0.00, "recusado", "MOEDA_SEM_COTACAO", 0.00),
    "e-007": ("BRL", 1200.00, "aprovado", "DENTRO_DO_LIMITE", 1200.00),
    "e-008": ("BRL", 95.00, "aprovado", "DENTRO_DO_LIMITE", 95.00),
    "e-009": ("BRL", 120.00, "recusado", "CATEGORIA_FORA_DA_POLITICA", 0.00),
    "e-010": ("BRL", 88.00, "aprovado", "DENTRO_DO_LIMITE", 88.00),
}

# tabela 7.4
ESPERADO_7_4 = {
    "f-001": ("BRL", 58.00, "aprovado", "DENTRO_DO_LIMITE", 58.00),
    "f-002": ("BRL", 310.00, "parcial", "LIMITE_DIARIO_PARCIAL", 250.00),
    "f-003": ("BRL", 190.00, "recusado", "CATEGORIA_FORA_DA_POLITICA", 0.00),
    "f-004": ("USD", 65.76, "aprovado", "DENTRO_DO_LIMITE", 65.76),
}


@pytest.fixture(scope="module")
def envelope():
    return _rodar("despesas-envelope.json")


@pytest.fixture(scope="module")
def desconhecido():
    return _rodar("despesas-envelope-cc-desconhecido.json")


def _linha(item):
    return (item["moeda"], item["valor_solicitado"], item["status"], item["motivo"],
            item["valor_reembolsavel"])


@pytest.mark.parametrize("id_", list(ESPERADO_7_3))
def test_e2e_envelope_item_bate_com_tabela_7_3(envelope, id_):
    item = next(i for i in envelope["itens"] if i["id"] == id_)
    assert _linha(item) == ESPERADO_7_3[id_]


def test_e2e_envelope_detalhes_7_3(envelope):
    por_id = {i["id"]: i for i in envelope["itens"]}
    assert por_id["e-004"]["data_cotacao"] == "2026-07-17"
    assert "COTACAO_DE_DATA_ANTERIOR" in por_id["e-004"]["observacoes"]
    assert por_id["e-007"]["limite_diario"] == 1200.0
    assert por_id["e-008"]["em_viagem"] is True and por_id["e-008"]["limite_diario"] == 135.0
    assert por_id["e-010"]["moeda"] == "BRL" and por_id["e-010"]["taxa_cambio"] is None


def test_e2e_envelope_resumo_7_3(envelope):
    assert envelope["centro_custo_aplicado"] == "CC-COMERCIAL"
    assert envelope["resumo"] == {
        "quantidade_itens": 10, "aprovados": 4, "parciais": 3, "recusados": 3,
        "total_solicitado": 2457.52, "total_reembolsavel": 1948.26, "total_glosado": 509.26,
    }


@pytest.mark.parametrize("id_", list(ESPERADO_7_4))
def test_e2e_cc_desconhecido_item_bate_com_tabela_7_4(desconhecido, id_):
    item = next(i for i in desconhecido["itens"] if i["id"] == id_)
    assert _linha(item) == ESPERADO_7_4[id_]


def test_e2e_cc_desconhecido_resumo_7_4(desconhecido):
    assert desconhecido["centro_custo_aplicado"] == "padrao"
    assert desconhecido["resumo"] == {
        "quantidade_itens": 4, "aprovados": 2, "parciais": 1, "recusados": 1,
        "total_solicitado": 623.76, "total_reembolsavel": 373.76, "total_glosado": 250.0,
    }
