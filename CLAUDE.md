# CLAUDE.md

## O projeto

Motor de cálculo de reembolso. Uma CLI que lê as despesas de um colaborador em
JSON e grava um JSON com o valor reembolsável e a justificativa de cada item.

## Onde está cada coisa

- `specs/001-motor-reembolso/spec.md`: o que o sistema faz (RN e AMB).
- `specs/001-motor-reembolso/plan.md`: como.
- `specs/001-motor-reembolso/tasks.md`: em que ordem.
- `specs/001-motor-reembolso/DECISIONS.md`: histórico de mudanças da spec.

Se o código e a spec discordarem, a spec vale e o código está errado. A não ser
que a spec esteja errada: aí corrige a spec primeiro e registra no `DECISIONS.md`.

Antes de implementar, leia a task no `tasks.md`. Se o que eu pedir não estiver
em nenhuma task, me avise antes de sair fazendo.

## Como trabalhar

- Regra de negócio fica na spec. Não no chat, não em comentário de código.
- Se eu explicar uma regra que não está na spec, pare e me avise antes de
  escrever código. Isso é falha da spec.
- Mudança de regra segue esta ordem: `spec.md`, depois `DECISIONS.md`, depois a
  task, e só então o código.
- Todo commit cita a task: `feat(T-003): ...`, `test(T-003): ...`. Documentação
  usa `docs(spec):`, `docs(plan):`, `docs(tasks):` ou `docs:`.
- Nenhuma regra entra sem teste, e o nome do teste começa com o ID da regra
  (`test_rn007_...`).
- O `[x]` da task é marcado no mesmo commit da task.

## Comandos

- Python 3.11+, só biblioteca padrão no código; pytest nos testes.
- Rodar: `PYTHONPATH=src python -m reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json`
- Instalar o comando: `python -m pip install -e ".[dev]"`
- Testes: `python -m pytest`

## Código

- Pacote em `src/reembolso/`. As regras ficam em `motor.py` e `normalizacao.py`,
  que não fazem I/O. `politica.py` e `cambio.py` leem os arquivos do financeiro e
  entregam objetos prontos ao motor. Leitura e escrita da entrada e da saída ficam
  em `entrada.py`, `saida.py` e `cli.py`.
- Dinheiro é sempre `decimal.Decimal`. Vira float só na hora de gravar, em `saida.py`.
- Número da política (limite, percentual de viagem, valor da nota) só existe no
  arquivo `exemplos/envelope/politica-v4.json`, nunca no código (desde a v4, D-004).
  Câmbio só no `exemplos/envelope/cambio.json`.
- Comentário no código cita o ID da regra (`# RN-009`) em vez de explicar a regra de novo.

## O que não fazer

- Ver a seção 3 da spec. Em resumo: não ler a descrição para nada além das
  diárias de hospedagem (RN-015), não guardar nada entre execuções e não
  integrar com outros sistemas.
