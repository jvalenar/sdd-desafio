from conftest import despesa, saida

CHAVES = ["id", "data", "categoria", "valor_informado", "valor_solicitado", "valor_reembolsavel",
          "valor_glosado", "status", "motivo", "justificativa", "limite_diario", "em_viagem",
          "duplicata_de", "observacoes"]


def _mistura():
    return saida(
        despesa(id="ok", valor=10),
        despesa(id="parc", valor=70, fornecedor="B"),
        despesa(id="esg", valor=5, fornecedor="C"),
        despesa(id="neg", valor=-1),
        despesa(id="cat", categoria="coworking"),
        despesa(id="per", data="2026-01-01"),
        despesa(id="dup", valor=10),
        despesa(id="nf", categoria="hospedagem", valor=101, nf=False),
    )


def test_rn012_todo_item_tem_motivo_e_justificativa():
    for item in _mistura()["itens"]:
        assert item["motivo"], item
        assert item["justificativa"], item


def test_rn012_item_segue_o_schema_da_spec_4_2():
    for item in _mistura()["itens"]:
        assert list(item) == CHAVES


def test_rn012_justificativa_parcial_cita_limite_saldo_e_valores():
    item = saida(despesa(id="d-001", data="2026-07-03", valor=72.50))["itens"][0]
    assert item["justificativa"] == ("Limite diário de alimentação R$ 60.00 em 2026-07-03; "
                                     "saldo disponível R$ 60.00; reembolsado R$ 60.00 de R$ 72.50.")


def test_rn012_saida_tem_campos_de_topo():
    s = _mistura()
    assert list(s) == ["politica", "colaborador", "periodo", "itens", "resumo"]
    assert s["politica"] == "v4"  # D-004: versão vem do arquivo
