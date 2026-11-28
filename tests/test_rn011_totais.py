from conftest import despesa, saida


def test_rn011_totais_excluem_valores_nao_positivos():
    s = saida(
        despesa(id="a", valor=72.50, fornecedor="A"),           # parcial 60
        despesa(id="b", valor=-45, categoria="transporte_urbano"),
        despesa(id="c", valor=89, categoria="coworking"),       # recusado
    )
    r = s["resumo"]
    assert r["total_solicitado"] == 161.50
    assert r["total_reembolsavel"] == 60.00
    assert r["total_glosado"] == 101.50


def test_rn011_contagens_somam_quantidade_de_itens():
    s = saida(despesa(id="a", valor=10), despesa(id="b", valor=70, fornecedor="B"),
              despesa(id="c", categoria="coworking"))
    r = s["resumo"]
    assert (r["aprovados"], r["parciais"], r["recusados"]) == (1, 1, 1)
    assert r["aprovados"] + r["parciais"] + r["recusados"] == r["quantidade_itens"] == 3


def test_rn011_lista_vazia_tem_totais_zerados():
    s = saida()
    assert s["itens"] == []
    assert s["resumo"] == {"quantidade_itens": 0, "aprovados": 0, "parciais": 0, "recusados": 0,
                           "total_solicitado": 0.0, "total_reembolsavel": 0.0, "total_glosado": 0.0}


def test_rn011_soma_em_centavos_sem_erro_de_ponto_flutuante():
    s = saida(*[despesa(id=f"t{i}", categoria="transporte_urbano", valor=0.1,
                        fornecedor=f"F{i}") for i in range(3)])
    assert s["resumo"]["total_reembolsavel"] == 0.3
