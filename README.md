# Motor de Cálculo de Reembolso (Desafio SDD)

CLI que lê as despesas de um colaborador em JSON, aplica a Política de Reembolso
v3 e grava outro JSON dizendo quanto de cada despesa é reembolsável e por quê.

Documentação do projeto:

- [`spec.md`](specs/001-motor-reembolso/spec.md): o que o sistema faz. Regras RN-001 a RN-015 e as 16 ambiguidades da política, com a decisão de cada uma.
- [`plan.md`](specs/001-motor-reembolso/plan.md): como foi construído.
- [`tasks.md`](specs/001-motor-reembolso/tasks.md): as tasks, com o commit de cada uma.
- [`DECISIONS.md`](specs/001-motor-reembolso/DECISIONS.md): o que mudou na spec ao longo do caminho.
- [`docs/RELATORIO.md`](docs/RELATORIO.md): relatório final. O enunciado original está em [`DESAFIO.md`](DESAFIO.md).

## O que precisa

Python 3.11 ou mais novo. Para rodar não precisa instalar nada; o `pytest` só é
necessário para os testes.

## Como rodar

Abra o terminal na pasta raiz do projeto, a que tem `src/`, `tests/` e `exemplos/`.

Windows (PowerShell):

```powershell
$env:PYTHONPATH="src"
python -m reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
```

Linux, Mac ou Git Bash:

```bash
PYTHONPATH=src python -m reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
```

O terminal deve mostrar:

```
14 despesas · reembolsável R$ 815.43 de R$ 1861.84 → resultado.json
```

Se preferir ter o comando `reembolso` instalado:

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
```

O programa termina com código `0` quando dá certo e `2` quando a entrada é
inválida. No segundo caso, a mensagem sai no terminal e nenhum arquivo é criado.
O formato da saída está na seção 4.2 da spec, e o resultado esperado do exemplo, na 7.2.

Se aparecer `No module named reembolso`, o terminal não está na pasta raiz.
Quem baixar o zip no Windows e usar "Extrair tudo" fica com uma pasta dentro da
outra (`sdd-desafio\sdd-desafio`); é preciso entrar na de dentro.

## Como testar

```bash
python -m pip install pytest
python -m pytest
```

Cada regra tem seu arquivo, `tests/test_rnNNN_*.py`, e o nome de cada teste começa
com o ID da regra. O `tests/test_e2e_exemplo.py` roda o exemplo oficial e compara
com a tabela 7.2 da spec. A relação entre regra, task e teste está no fim do `tasks.md`.

## Organização

```
src/reembolso/              entrada.py, normalizacao.py, politica.py, motor.py, saida.py, cli.py
tests/                      um arquivo por regra, mais CLI e ponta a ponta
specs/001-motor-reembolso/  spec, plan, tasks e DECISIONS
docs/                       RELATORIO.md e sessions/ (registro das conversas)
```

Os números da política (limites, 50% de viagem, R$ 100 da nota) ficam todos em
`politica.py`. As regras ficam no `motor.py`, uma função por etapa, na ordem da
seção 8 da spec.
