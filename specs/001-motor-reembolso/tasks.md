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

## Fase 5 — Envelope (criar no Dia 2)

> Numeração continua em T-016. Ordem: spec → DECISIONS → tasks → código.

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
| Spec 7.2 | T-013 | `test_e2e_*` |
