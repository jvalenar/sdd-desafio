# Plano técnico: Motor de Cálculo de Reembolso

Versão 2.0, baseada na spec 2.0 (política v4, D-004).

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
politica.py   lê e valida o arquivo de política (4.5) e resolve a tabela do
   |            colaborador pelo centro de custo (RN-016) -> Politica
cambio.py     lê e valida o arquivo de câmbio (4.5) e busca a cotação (RN-017)
   |
motor.py      regras, sem nenhum I/O, recebendo a Politica como parâmetro
   |            1. conversão (RN-017) + normalizacao.py (RN-001, RN-002, RN-015)
   |            2. ordena por data e posição
   |            3. RN-003, RN-017 (sem cotação), RN-004, RN-005, RN-006
   |            4. dias de viagem, cobrindo as noites (RN-010)
   |            5. limite 0 no centro de custo (RN-018)
   |            6. nota fiscal (RN-007)
   |            7. limite do dia (RN-008, RN-009, RN-010, RN-015)
   |
saida.py      monta o JSON de saída e o resumo (RN-011, RN-013)
   |
cli.py        argumentos, leitura/escrita de arquivo, código de saída
```

`motor.py` e `normalizacao.py` não leem nem escrevem nada: recebem objetos e
devolvem objetos. `politica.py` e `cambio.py` têm duas partes: a leitura do
arquivo (que levanta `EntradaInvalida`, como a entrada) e as funções puras de
resolução e busca, que o motor usa. Arquivo, JSON e código de saída ficam em `entrada.py`,
`saida.py` e `cli.py`. Assim, quando uma regra mudar, mexo na política ou num
passo do motor e não preciso tocar no I/O. Foi o que aconteceu na D-002.

## 3. Modelo de dados

```text
Despesa    posicao, id, data, categoria_informada, descricao, fornecedor,
           valor_informado (Decimal), tem_nota_fiscal, moeda (texto, "BRL" se ausente)
Periodo    inicio, fim, bruto (o objeto original, repetido na saída)
Entrada    colaborador, periodo, despesas
Avaliacao  despesa, categoria, valor_solicitado, valor_reembolsavel, status,
           motivo, justificativa, limite_diario, em_viagem, duplicata_de,
           observacoes, diarias, moeda, taxa_cambio, data_cotacao
Politica   versao, centro_custo_aplicado, limites_diarios, categorias_por_diaria,
           categorias_do_padrao, fator_viagem, categorias_ampliadas_em_viagem,
           categoria_que_caracteriza_viagem, limiar_nota_fiscal
           (já resolvida para um colaborador; o motor não sabe de centro de custo)
TabelaPolitica  o arquivo inteiro validado: versao, padrao, centros_custo,
           limiar_nota_fiscal, acrescimo_percentual
Cambio     taxas por moeda: lista ordenada de (data, taxa)
```

A `justificativa` é escrita no momento em que a decisão é tomada. Ela nunca é
montada depois a partir do status.

## 4. Onde fica a política

Desde a v4, num arquivo JSON do financeiro (spec 4.5), lido a cada execução. O
código não tem nenhum limite, percentual ou valor de nota. O que continua no
código, como constante em `politica.py`, são as decisões da spec que o arquivo
não traz: quais categorias o acréscimo de viagem amplia (AMB-022) e qual
categoria marca viagem (AMB-007).

`politica.resolver(tabela, centro_custo)` devolve um `Politica` com os limites
já mesclados (RN-016). O motor recebe esse objeto e não sabe que existe centro
de custo. Foi a mesma separação que deixou a v3 como um objeto passado por
parâmetro: a troca da v3 pela v4 não mexe na lógica dos passos do motor.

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

### DT-006: busca de cotação

As taxas de cada moeda ficam numa lista ordenada por data. A cotação de uma
despesa é a de maior data menor ou igual à data da despesa (`bisect`). Descartei
completar os dias faltantes no carregamento, que esconderia de onde veio a taxa
e impediria a observação `COTACAO_DE_DATA_ANTERIOR`.

### DT-007: arquivos padrão relativos ao projeto

Sem `--politica` e `--cambio`, a CLI usa `exemplos/envelope/politica-v4.json` e
`exemplos/envelope/cambio.json` relativos à raiz do projeto (a pasta acima de
`src/`), e não à pasta de onde o comando foi chamado. Assim o comando fixo
funciona de qualquer lugar. Descartei variável de ambiente, que mais uma vez
dependeria de terminal (o problema do Windows na T-012).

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
  Desde a v4, `avaliar` lê o `politica-v4.json` real e aceita `centro_custo=...`;
  sem ele, vale o padrão. Os testes de câmbio montam a tabela de taxas em memória.

## 7. Riscos

| Risco | Chance | Plano |
|---|---|---|
| O envelope do Dia 2 muda a regra de viagem ou de duplicata | alta | cada regra é um passo isolado: spec, DECISIONS, task, passo do motor |
| O envelope muda limites ou valores | média | aconteceu (v4): a política foi para arquivo e `POLITICA_V3` saiu |
| O envelope cria campo novo na entrada | média | `entrada.py` e `Despesa`, com o campo opcional para não quebrar o exemplo |
| Caso oculto com número vindo como texto | baixa | já cai na RN-014 como entrada inválida |
