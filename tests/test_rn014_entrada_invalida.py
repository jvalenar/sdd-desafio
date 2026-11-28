import json

import pytest

from reembolso.entrada import EntradaInvalida, carregar_texto
from conftest import despesa, entrada_json


def test_rn014_lista_vazia_e_valida():
    e = carregar_texto(entrada_json())
    assert e.despesas == []


@pytest.mark.parametrize("campo", ["id", "data", "categoria", "fornecedor", "valor", "tem_nota_fiscal"])
def test_rn014_campo_obrigatorio_ausente_cita_id_e_campo(campo):
    d = despesa(id="d-77")
    del d[campo]
    with pytest.raises(EntradaInvalida) as exc:
        carregar_texto(entrada_json(d))
    msg = str(exc.value)
    assert campo in msg
    if campo != "id":
        assert "d-77" in msg


def test_rn014_valor_texto_e_invalido():
    with pytest.raises(EntradaInvalida, match="valor"):
        carregar_texto(entrada_json(despesa(valor="10.00")))


def test_rn014_valor_booleano_e_invalido():
    with pytest.raises(EntradaInvalida, match="valor"):
        carregar_texto(entrada_json(despesa(valor=True)))


def test_rn014_nota_fiscal_nao_booleana_e_invalida():
    with pytest.raises(EntradaInvalida, match="tem_nota_fiscal"):
        carregar_texto(entrada_json(despesa(nf="sim")))


def test_rn014_data_inexistente_e_invalida():
    with pytest.raises(EntradaInvalida, match="data"):
        carregar_texto(entrada_json(despesa(data="2026-02-30")))


def test_rn014_inicio_posterior_ao_fim_e_invalido():
    per = {"inicio": "2026-07-31", "fim": "2026-07-01"}
    with pytest.raises(EntradaInvalida, match="inicio"):
        carregar_texto(entrada_json(periodo=per))


def test_rn014_json_malformado():
    with pytest.raises(EntradaInvalida, match="JSON"):
        carregar_texto("{nao é json")


def test_rn014_valor_lido_sem_perda_de_precisao():
    e = carregar_texto(entrada_json(despesa(valor=33.333)))
    assert str(e.despesas[0].valor_informado) == "33.333"


def test_rn014_descricao_e_centro_custo_sao_opcionais():
    d = despesa()
    del d["descricao"]
    texto = json.dumps({"colaborador": {"id": "c", "nome": "n"},
                        "periodo": {"inicio": "2026-07-01", "fim": "2026-07-31"},
                        "despesas": [d]})
    assert carregar_texto(texto).despesas[0].descricao is None
