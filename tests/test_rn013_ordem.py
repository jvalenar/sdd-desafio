from reembolso.entrada import carregar_texto
from reembolso.motor import avaliar
from reembolso.politica import resolver

from conftest import tabela_v4

from conftest import despesa, entrada_json


def test_rn013_saida_na_ordem_da_entrada_mesmo_com_datas_fora_de_ordem():
    texto = entrada_json(
        despesa(id="c", data="2026-07-20"),
        despesa(id="a", data="2026-07-05"),
        despesa(id="b", data="2026-07-10"),
    )
    assert [a.despesa.id for a in avaliar(carregar_texto(texto), resolver(tabela_v4(), None))] == ["c", "a", "b"]
