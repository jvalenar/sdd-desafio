import pytest

from conftest import avaliar, despesa


def test_rn005_despesa_de_abril_em_competencia_julho_e_recusada():
    a = avaliar(despesa(id="d-008", data="2026-04-15", valor=41.00))["d-008"]
    assert a.status == "recusado"
    assert a.motivo == "FORA_DO_PERIODO"
    assert "2026-07-01" in a.justificativa and "2026-07-31" in a.justificativa


@pytest.mark.parametrize("data", ["2026-07-01", "2026-07-31"])
def test_rn005_datas_limite_sao_inclusivas(data):
    assert avaliar(despesa(data=data))["d-1"].status == "aprovado"


@pytest.mark.parametrize("data", ["2026-06-30", "2026-08-01"])
def test_rn005_um_dia_fora_e_recusado(data):
    assert avaliar(despesa(data=data))["d-1"].motivo == "FORA_DO_PERIODO"


def test_rn005_competencia_divergente_nao_importa_vale_inicio_fim():
    """AMB-011: 'competencia' é só rótulo."""
    per = {"competencia": "2026-01", "inicio": "2026-07-01", "fim": "2026-07-31"}
    assert avaliar(despesa(), periodo=per)["d-1"].status == "aprovado"
