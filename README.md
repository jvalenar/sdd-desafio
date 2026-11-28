# Motor de Cálculo de Reembolso (Desafio SDD)

CLI que lê as despesas de um colaborador em JSON, aplica a Política de Reembolso
(v4: limites por centro de custo, lidos de um arquivo do financeiro, e despesas
em moeda estrangeira com câmbio da data) e grava outro JSON dizendo quanto de
cada despesa é reembolsável e por quê.

Documentação do projeto:

- [`spec.md`](specs/001-motor-reembolso/spec.md): o que o sistema faz. Regras RN-001 a RN-018 e as 34 ambiguidades das políticas v3 e v4, com a decisão de cada uma.
- [`exemplos/envelope/`](exemplos/envelope/): comunicado da v4 (envelope do Dia 2), política, câmbio e os dois arquivos de despesas do envelope.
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
14 despesas · reembolsável R$ 351.43 de R$ 1861.84 → resultado.json
```

Sem outros parâmetros, a política vem de `exemplos/envelope/politica-v4.json` e
o câmbio de `exemplos/envelope/cambio.json`. Para usar outros arquivos:

```bash
python -m reembolso calcular --input despesas.json --output resultado.json \
    --politica outra-politica.json --cambio outro-cambio.json
```

Os arquivos do envelope rodam do mesmo jeito (resultados esperados nas seções
7.3 e 7.4 da spec):

```bash
python -m reembolso calcular --input exemplos/envelope/despesas-envelope.json --output resultado-envelope.json
python -m reembolso calcular --input exemplos/envelope/despesas-envelope-cc-desconhecido.json --output resultado-cc.json
```

Se preferir ter o comando `reembolso` instalado:

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
```

O programa termina com código `0` quando dá certo e `2` quando a entrada, a
política ou o câmbio são inválidos. No segundo caso, a mensagem sai no terminal e nenhum arquivo é criado.
O formato da saída está na seção 4.2 da spec, e o resultado esperado dos exemplos, nas 7.2 a 7.4.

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
com a tabela 7.2 da spec; o `tests/test_e2e_envelope.py` faz o mesmo com os
arquivos do envelope (7.3 e 7.4). A relação entre regra, task e teste está no fim do `tasks.md`.

## Organização

```
src/reembolso/              entrada.py, normalizacao.py, politica.py, cambio.py, motor.py, saida.py, cli.py
exemplos/envelope/          política v4, câmbio e despesas do envelope do Dia 2
tests/                      um arquivo por regra, mais CLI e ponta a ponta
specs/001-motor-reembolso/  spec, plan, tasks e DECISIONS
docs/                       RELATORIO.md e sessions/ (registro das conversas)
```

Desde a v4, os números da política (limites por centro de custo, % de viagem,
valor da nota) ficam no arquivo `exemplos/envelope/politica-v4.json`, e nenhum
deles aparece no código. `politica.py` lê o arquivo e escolhe a tabela pelo
centro de custo; `cambio.py` lê as cotações. As regras ficam no `motor.py`, uma função por etapa, na ordem da
seção 8 da spec.
