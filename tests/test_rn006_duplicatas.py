from decimal import Decimal

from conftest import avaliar, despesa


def _almoco(id, **kw):
    base = dict(id=id, data="2026-07-09", categoria="alimentacao", valor=54.90,
                fornecedor="Bistro Central", descricao="Almoco")
    base.update(kw)
    return despesa(**base)


def test_rn006_segunda_igual_e_duplicata_da_primeira():
    r = avaliar(_almoco("d-006"), _almoco("d-007"))
    assert r["d-006"].status == "aprovado"
    assert r["d-006"].valor_reembolsavel == Decimal("54.90")
    assert r["d-007"].status == "recusado"
    assert r["d-007"].motivo == "DUPLICATA"
    assert r["d-007"].duplicata_de == "d-006"
    assert "d-006" in r["d-007"].justificativa


def test_rn006_fornecedor_com_caixa_e_espacos_diferentes_ainda_e_duplicata():
    r = avaliar(_almoco("a", fornecedor="Bistro"), _almoco("b", fornecedor="BISTRO "))
    assert r["b"].duplicata_de == "a"


def test_rn006_descricao_diferente_nao_impede_duplicata():
    r = avaliar(_almoco("a", descricao="Almoco"), _almoco("b", descricao="Almoço equipe"))
    assert r["b"].motivo == "DUPLICATA"


def test_rn006_mesmo_id_e_mesmo_conteudo_e_duplicata():
    r = avaliar(_almoco("x"), _almoco("x"))
    # chaves repetidas no dict de resultado: confere pela lista
    assert r["x"].motivo == "DUPLICATA"


def test_rn006_data_diferente_nao_e_duplicata():
    r = avaliar(_almoco("a"), _almoco("b", data="2026-07-10"))
    assert r["b"].status == "aprovado"


def test_rn006_valor_diferente_nao_e_duplicata():
    r = avaliar(_almoco("a"), _almoco("b", valor=54.91))
    assert r["b"].motivo != "DUPLICATA"


def test_rn006_valores_iguais_apos_arredondamento_sao_duplicata():
    r = avaliar(_almoco("a", valor=54.90), _almoco("b", valor=54.904))
    assert r["b"].duplicata_de == "a"


def test_rn006_categoria_normalizada_entra_na_comparacao():
    r = avaliar(_almoco("a"), _almoco("b", categoria="ALIMENTACAO"))
    assert r["b"].duplicata_de == "a"


def test_rn006_duplicata_de_itens_fora_do_periodo_reporta_periodo():
    """Seção 8: só compara despesas que passaram de 3.1–3.3."""
    r = avaliar(_almoco("a", data="2026-04-09"), _almoco("b", data="2026-04-09"))
    assert r["a"].motivo == "FORA_DO_PERIODO"
    assert r["b"].motivo == "FORA_DO_PERIODO"


def test_rn006_original_e_a_primeira_na_ordem_de_processamento():
    """Empate de data: vale a posição na entrada."""
    r = avaliar(_almoco("segundo-id"), _almoco("primeiro-id"))
    assert r["primeiro-id"].duplicata_de == "segundo-id"
