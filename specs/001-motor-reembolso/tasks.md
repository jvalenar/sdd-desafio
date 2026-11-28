# Tasks — Motor de Cálculo de Reembolso

> Cada task vira um commit. `[x]` é marcado no próprio commit da task.
> A coluna **Commit** é preenchida em lote num commit `docs(tasks)` posterior
> (o hash só existe depois do commit).
>
> **Nota de 28/11:** as tasks T-001 a T-015 foram feitas em 20–21/11 com um commit
> por task num clone do agente. Ao levar os arquivos para o meu repositório, copiei
> só os arquivos e perdi aquele histórico. Recriei os commits em 28/11: o código
> de todas as tasks está num commit só (`e1868b5`) e os testes, num commit por task.
> Os hashes antigos citados em `docs/sessions/01-*` não existem neste repositório.
> Detalhes no `RELATORIO.md` (Diligência).

**Formato do commit:** `feat(T-003): <descrição>` · `test(T-003): <descrição>`

---

## Fase 1 — Fundação

- [x] **T-001** — Projeto Python com pytest configurado e pacote importável.
  - **Atende:** — (infra)
  - **Aceite:** `pytest` roda e `tests/test_t001_smoke.py` passa.
  - **Commit:** `e1868b5` (código), `d7baa37` (teste)

- [x] **T-002** — Leitura e validação da entrada; lista vazia é válida.
  - **Atende:** RN-014, spec 4.1
  - **Aceite:** `tests/test_rn014_entrada_invalida.py` passa (campo ausente, tipo errado, data inexistente, `inicio > fim`, lista vazia válida).
  - **Commit:** `e1868b5` (código), `87ec442` (teste)

- [x] **T-003** — Política v3 como dados + normalização de valor e categoria.
  - **Atende:** RN-001, RN-002, AMB-012, AMB-013
  - **Aceite:** `tests/test_rn001_arredondamento.py` e `tests/test_rn002_categoria.py` passam.
  - **Commit:** `e1868b5` (código), `0ec6ae4` (teste)

## Fase 2 — Regras de elegibilidade

- [x] **T-004** — Esqueleto do motor (ordem de processamento, saída na ordem da entrada) + recusa de valor não positivo.
  - **Atende:** RN-003, RN-013 (ordem), AMB-009, spec seção 8 passo 2
  - **Aceite:** `tests/test_rn003_valor_nao_positivo.py` e `tests/test_rn013_ordem.py` passam.
  - **Commit:** `e1868b5` (código), `acee0e0` (teste)

- [x] **T-005** — Recusa de categoria fora da política.
  - **Atende:** RN-004
  - **Aceite:** `tests/test_rn004_categoria_fora.py` passa.
  - **Commit:** `e1868b5` (código), `a4f69f0` (teste)

- [x] **T-006** — Recusa fora do período de competência (inclusivo).
  - **Atende:** RN-005, AMB-011
  - **Aceite:** `tests/test_rn005_periodo.py` passa.
  - **Commit:** `e1868b5` (código), `d847408` (teste)

- [x] **T-007** — Detecção e recusa de duplicatas.
  - **Atende:** RN-006, AMB-008, AMB-014
  - **Aceite:** `tests/test_rn006_duplicatas.py` passa.
  - **Commit:** `e1868b5` (código), `5c45afb` (teste)

- [x] **T-008** — Nota fiscal obrigatória acima de R$ 100,00.
  - **Atende:** RN-007, AMB-004, AMB-005, AMB-006
  - **Aceite:** `tests/test_rn007_nota_fiscal.py` passa.
  - **Commit:** `e1868b5` (código), `c31fb7f` (teste)

## Fase 3 — Limites

- [x] **T-009** — Limite diário com saldo compartilhado por data/categoria e reembolso parcial.
  - **Atende:** RN-008, RN-009, AMB-001, AMB-002, AMB-003, AMB-010, AMB-016
  - **Aceite:** `tests/test_rn008_rn009_limite_diario.py` passa.
  - **Commit:** `e1868b5` (código), `fb6ccd4` (teste)

- [x] **T-010** — Dia em viagem e ampliação de 50% (alimentação e transporte).
  - **Atende:** RN-010, AMB-007
  - **Aceite:** `tests/test_rn010_viagem.py` passa.
  - **Commit:** `e1868b5` (código), `e0a95c7` (teste)

## Fase 4 — Saída e CLI

- [x] **T-011** — Montagem da saída: schema 4.2, totais, justificativa obrigatória.
  - **Atende:** RN-011, RN-012, spec 4.2
  - **Aceite:** `tests/test_rn011_totais.py` e `tests/test_rn012_justificativa.py` passam.
  - **Commit:** `e1868b5` (código), `52c32c4` (teste)

- [x] **T-012** — CLI `calcular --input --output`, código 2 em entrada inválida, saída determinística.
  - **Atende:** RN-013, RN-014, interface fixa
  - **Aceite:** `tests/test_cli.py` passa.
  - **Commit:** `e1868b5` (código), `aeca0ac` (teste), `2c06b42` (fix Windows)

- [x] **T-013** — Ponta a ponta com `exemplos/despesas-exemplo.json` contra a tabela 7.2.
  - **Atende:** spec 7.2, spec 9
  - **Aceite:** `tests/test_e2e_exemplo.py` passa.
  - **Commit:** `e1868b5` (código), `9dea939` (teste)

- [x] **T-014** — README com instalação, execução e testes.
  - **Atende:** spec 9 (último critério)
  - **Aceite:** seguir o README do zero roda o exemplo e os testes.
  - **Commit:** `b75aea7`

---

## Fase 4b — Revisão da spec (D-002)

- [x] **T-015** — Ler a quantidade de diárias da descrição de hospedagem e multiplicar o limite.
  - **Atende:** RN-015, RN-008, AMB-010, D-002
  - **Aceite:** `tests/test_rn015_diarias_hospedagem.py` passa; `test_e2e_exemplo.py` atualizado para a tabela 7.2 v1.2 (d-010 = 480,00; reembolsável 815,43) passa.
  - **Commit:** `e1868b5` (código), `4eef262` (teste)

## Fase 5 — Envelope: política v4 (D-004)

> Criadas em 28/11, depois da spec 2.0 e do D-004. Ordem: spec → DECISIONS → tasks → código.

- [x] **T-016** — Política lida do arquivo e resolvida pelo centro de custo; sai a política fixa no código.
  - **Atende:** RN-016, RN-002, RN-004, RN-008, spec 4.5, AMB-017, AMB-018, AMB-019, AMB-030, AMB-031, AMB-033
  - **Aceite:** `tests/test_rn016_centro_custo.py` passa; os testes antigos (padrão = números da v3) continuam passando, exceto os previstos no D-004.
  - **Commit:** `55a92a5`

- [x] **T-017** — Categoria com limite 0 no centro de custo é recusada antes da nota.
  - **Atende:** RN-018, AMB-020, AMB-021
  - **Aceite:** `tests/test_rn018_nao_reembolsavel.py` passa.
  - **Commit:** `3daf6aa`

- [x] **T-018** — Viagem cobre as noites da hospedagem; percentual vem do arquivo.
  - **Atende:** RN-010, AMB-022, AMB-032
  - **Aceite:** testes novos de AMB-032 em `tests/test_rn010_viagem.py` passam.
  - **Commit:** `295cbee`

- [x] **T-019** — Campo `moeda` na entrada e arquivo de câmbio com busca da cotação.
  - **Atende:** RN-017 (leitura e busca), RN-014, AMB-024, AMB-025, AMB-028, spec 4.1, 4.5
  - **Aceite:** `tests/test_rn017_cambio.py` passa.
  - **Commit:** `c6cdfc6`

- [x] **T-020** — Conversão para reais antes das regras; moeda sem cotação; nota e duplicata em reais.
  - **Atende:** RN-017, RN-001, RN-006, RN-007, AMB-023, AMB-025, AMB-026, AMB-027
  - **Aceite:** `tests/test_rn017_conversao.py` passa.
  - **Commit:** `516aacb`

- [x] **T-021** — Saída com `centro_custo_aplicado`, `moeda`, `taxa_cambio`, `data_cotacao` e justificativa com a conversão.
  - **Atende:** spec 4.2, 4.3, RN-012, RN-017
  - **Aceite:** `tests/test_rn012_justificativa.py` atualizado passa.
  - **Commit:** `362aab5`

- [x] **T-022** — CLI com `--politica` e `--cambio` opcionais, padrão em `exemplos/envelope/`, código 2 para arquivo com problema.
  - **Atende:** spec 4.5, AMB-029, AMB-030, interface fixa
  - **Aceite:** `tests/test_cli.py` passa, inclusive o comando antigo sem os parâmetros novos.
  - **Commit:** `39ed732`

- [x] **T-023** — Ponta a ponta: 7.2 refeita e 7.3 e 7.4 com os arquivos do envelope.
  - **Atende:** spec 7.2, 7.3, 7.4, spec 9
  - **Aceite:** `tests/test_e2e_exemplo.py` e `tests/test_e2e_envelope.py` passam.
  - **Commit:** `1428ee7`

- [x] **T-024** — README e CLAUDE.md atualizados para a v4.
  - **Atende:** spec 9 (último critério)
  - **Aceite:** seguir o README do zero roda os três arquivos de exemplo e os testes.
  - **Commit:** `5232bb4`

---

## Cobertura

| Regra da spec | Task | Teste |
|---|---|---|
| RN-001 / AMB-012 | T-003 | `test_rn001_*` |
| RN-002 / AMB-013 | T-003 | `test_rn002_*` |
| RN-003 / AMB-009 | T-004 | `test_rn003_*` |
| RN-004 | T-005 | `test_rn004_*` |
| RN-005 / AMB-011 | T-006 | `test_rn005_*` |
| RN-006 / AMB-008 / AMB-014 | T-007 | `test_rn006_*` |
| RN-007 / AMB-004/005/006 | T-008 | `test_rn007_*` |
| RN-008 / RN-009 / AMB-001/002/003/016 | T-009 | `test_rn008_*`, `test_rn009_*` |
| RN-010 / AMB-007 | T-010 | `test_rn010_*` |
| RN-015 / AMB-010 | T-015 | `test_rn015_*` |
| RN-011 | T-011 | `test_rn011_*` |
| RN-012 | T-011 | `test_rn012_*` |
| RN-013 | T-004, T-012 | `test_rn013_*` |
| RN-014 | T-002, T-012 | `test_rn014_*` |
| AMB-015 | — (escopo negativo) | `test_amb015_fim_de_semana_nao_afeta` (em `test_rn009`) |
| Spec 7.2 | T-013, T-023 | `test_e2e_exemplo.py` |
| RN-016 / AMB-017/018/019/030/031/033 | T-016 | `test_rn016_*` |
| RN-018 / AMB-020/021 | T-017 | `test_rn018_*` |
| RN-010 / AMB-022/032 | T-018 | `test_rn010_*` |
| RN-017 / AMB-024/025/028 | T-019 | `test_rn017_cambio.py` |
| RN-017 / AMB-023/026/027 | T-020 | `test_rn017_conversao.py` |
| Spec 4.2 (v4) | T-021 | `test_rn012_*` |
| Spec 4.5 / AMB-029/030 | T-022 | `test_cli.py` |
| Spec 7.3, 7.4 | T-023 | `test_e2e_envelope.py` |
