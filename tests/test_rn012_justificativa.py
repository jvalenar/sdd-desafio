from conftest import despesa, saida

CHAVES = ["id", "data", "categoria", "moeda", "taxa_cambio", "data_cotacao",
          "valor_informado", "valor_solicitado", "valor_reembolsavel", "valor_glosado", "status",
          "motivo", "justificativa", "limite_diario", "em_viagem", "duplicata_de", "observacoes"]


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
    assert list(s) == ["politica", "centro_custo_aplicado", "colaborador", "periodo", "itens", "resumo"]
    assert s["centro_custo_aplicado"] == "padrao"
    assert s["politica"] == "v4"  # D-004: versão vem do arquivo


# ------------------------------------------------------------ T-021 (spec 2.0, 4.2)
def test_rn012_item_em_reais_tem_taxa_e_data_de_cotacao_nulas():
    item = saida(despesa(id="a", valor=10))["itens"][0]
    assert (item["moeda"], item["taxa_cambio"], item["data_cotacao"]) == ("BRL", None, None)


def test_rn012_rn017_exemplo_4_4_item_convertido():
    """Spec 4.4: e-002 no CC-COMERCIAL."""
    from pathlib import Path
    from reembolso import cambio
    c = cambio.carregar_arquivo(Path(__file__).resolve().parents[1] / "exemplos" / "envelope" / "cambio.json")
    d = despesa(id="e-002", data="2026-07-14", valor=22.00)
    d["moeda"] = "EUR"
    s = saida(d, centro_custo="CC-COMERCIAL", cambio=c)
    assert s["centro_custo_aplicado"] == "CC-COMERCIAL"
    item = s["itens"][0]
    assert (item["moeda"], item["taxa_cambio"], item["data_cotacao"]) == ("EUR", 5.93, "2026-07-14")
    assert (item["valor_informado"], item["valor_solicitado"], item["valor_glosado"]) == (22.0, 130.46, 40.46)
    assert item["justificativa"] == (
        "Convertido 22.00 EUR × 5.93 (cotação de 2026-07-14) = R$ 130.46. "
        "Limite diário de alimentação R$ 90.00 em 2026-07-14; saldo disponível R$ 90.00; "
        "reembolsado R$ 90.00 de R$ 130.46.")
