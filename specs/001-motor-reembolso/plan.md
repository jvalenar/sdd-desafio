# Plano técnico: Motor de Cálculo de Reembolso

Versão 1.1, baseada na spec 1.2.

Aqui fica o como. Nenhuma regra de negócio nasce neste arquivo: tudo que é regra
aponta para um RN ou AMB da spec.

---

## 1. Stack

| O quê | Escolha | Por quê | O que descartei |
|---|---|---|---|
| Linguagem | Python 3.11+ | é o que eu resolvo mais rápido para uma CLI pequena, e a biblioteca padrão já tem JSON, datas e decimal | Java, que uso no trabalho, mas que pede muito mais estrutura para algo desse tamanho |
| Dependências | nenhuma em tempo de execução | quem for corrigir não precisa instalar nada para rodar | pydantic, que facilitaria a validação, mas é dependência a mais para uns 15 campos |
| Testes | pytest | testes curtos e parametrizados, bom para a tabela de casos de borda | unittest, verboso demais para isso |
| Validação | `json` + validação na mão | a RN-014 pede mensagem com id e campo, e assim eu controlo o texto | jsonschema, que dá mensagens genéricas |
| Dinheiro | `decimal.Decimal`, com o JSON lido via `parse_float=Decimal` | float erra em dinheiro (`0.1 + 0.2`), e a RN-001 precisa de meio-para-cima exato | float; e centavos em inteiro, que funcionaria, mas o 33,333 teria que passar por decimal de qualquer jeito |

## 2. Arquitetura

```
arquivo JSON
   |
entrada.py    lê e valida (RN-014) -> Entrada (colaborador, periodo, despesas)
   |
motor.py      regras, sem nenhum I/O, recebendo a Politica como parâmetro
   |            1. normalizacao.py (RN-001, RN-002, RN-015)
   |            2. ordena por data e posição
   |            3. RN-003, RN-004, RN-005, RN-006
   |            4. dias de viagem (RN-010)
   |            5. nota fiscal (RN-007)
   |            6. limite do dia (RN-008, RN-009, RN-010, RN-015)
   |
saida.py      monta o JSON de saída e o resumo (RN-011, RN-013)
   |
cli.py        argumentos, leitura/escrita de arquivo, código de saída
```

`motor.py`, `normalizacao.py` e `politica.py` não leem nem escrevem nada: recebem
objetos e devolvem objetos. Arquivo, JSON e código de saída ficam em `entrada.py`,
`saida.py` e `cli.py`. Assim, quando uma regra mudar, mexo na política ou num
passo do motor e não preciso tocar no I/O. Foi o que aconteceu na D-002.

## 3. Modelo de dados

```text
Despesa    posicao, id, data, categoria_informada, descricao, fornecedor,
           valor_informado (Decimal), tem_nota_fiscal
Periodo    inicio, fim, bruto (o objeto original, repetido na saída)
Entrada    colaborador, periodo, despesas
Avaliacao  despesa, categoria, valor_solicitado, valor_reembolsavel, status,
           motivo, justificativa, limite_diario, em_viagem, duplicata_de,
           observacoes, diarias
Politica   versao, limites_diarios, fator_viagem, categorias_ampliadas_em_viagem,
           categoria_que_caracteriza_viagem, categoria_com_limite_por_diaria,
           limiar_nota_fiscal
```

A `justificativa` é escrita no momento em que a decisão é tomada. Ela nunca é
montada depois a partir do status.

## 4. Onde fica a política

Num objeto só, `POLITICA_V3`, em `politica.py`. O motor recebe a política como
parâmetro e nenhum número dela aparece em outro arquivo. Mudar um limite é mudar
uma linha; uma v4 seria outro objeto.

## 5. Decisões técnicas

### DT-001: Decimal desde a leitura

`33.333` e `100.01` lidos como float viram `33.332999...` e `100.0099...`. Por isso
o JSON é lido com `parse_float=Decimal` e o arredondamento usa
`quantize(Decimal("0.01"), ROUND_HALF_UP)`. Descartei float com `round()`, porque
`round(2.675, 2)` dá 2.67. A contrapartida é converter na saída: uso `float()` de
um Decimal que já tem no máximo duas casas, então não há perda.

### DT-002: um passo por regra, em sequência

A spec fixa a ordem (seção 8) e diz que vale o primeiro motivo de recusa. O
`motor.avaliar` chama uma função por etapa, e cada uma só olha os itens ainda
pendentes. Pensei numa lista genérica de regras "plugáveis", mas para oito
regras isso só esconderia a ordem. Do jeito que está, a seção 8 dá para ler
direto no código.

### DT-003: saldo do dia num dicionário

A chave é `(data, categoria)` e o valor é o saldo, criado na primeira vez com o
limite do dia (já com viagem e diárias aplicadas). Ratear o limite entre as
despesas também funcionaria, mas não é o que a spec decidiu (AMB-003).

### DT-004: erro de entrada como exceção

`EntradaInvalida` com a mensagem. A CLI captura, escreve no stderr e sai com 2,
sem criar o arquivo de saída. Não escrevo um JSON de erro no `--output` porque
quem só olhasse se o arquivo existe acharia que deu certo.

### DT-005: saída sempre igual

`json.dumps(..., ensure_ascii=False, indent=2)`, chaves sempre na mesma ordem e
nenhum horário na saída.

## 6. Testes

- A maioria é teste unitário do `motor.avaliar`, com a entrada montada em memória.
  A CLI é testada via `subprocess`, e um teste ponta a ponta roda o exemplo
  oficial contra a tabela 7.2 da spec.
- Um arquivo por regra (`tests/test_rnNNN_<nome>.py`), e o nome de cada teste
  começa com o ID (`test_rn007_...`). A matriz no fim do `tasks.md` liga regra,
  task e teste.
- Cada linha da tabela 7.1 da spec vira um teste no arquivo da regra indicada.
- Quando um teste fixa uma decisão de ambiguidade, a docstring cita o AMB.
- `tests/conftest.py` tem os helpers `despesa(...)` e `avaliar(...)` para montar entradas curtas.

## 7. Riscos

| Risco | Chance | Plano |
|---|---|---|
| O envelope do Dia 2 muda a regra de viagem ou de duplicata | alta | cada regra é um passo isolado: spec, DECISIONS, task, passo do motor |
| O envelope muda limites ou valores | média | editar `POLITICA_V3` ou criar uma v4 |
| O envelope cria campo novo na entrada | média | `entrada.py` e `Despesa`, com o campo opcional para não quebrar o exemplo |
| Caso oculto com número vindo como texto | baixa | já cai na RN-014 como entrada inválida |
