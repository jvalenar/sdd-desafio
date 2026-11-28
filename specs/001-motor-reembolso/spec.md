# Spec: Motor de Cálculo de Reembolso

Versão 2.0 · última alteração em 28/11/2026 (política v4, ver D-004)

Aqui fica o que o sistema faz e por quê. Linguagem, bibliotecas e estrutura do
código ficam no `plan.md`. A ideia é que alguém que nunca viu o projeto consiga,
lendo só este arquivo, calcular à mão o resultado de qualquer entrada e conferir
se o sistema bate.

---

## 1. Problema

Hoje o financeiro abre a planilha de despesas de cada colaborador e confere item
por item contra a Política de Reembolso. Demora, cada analista entende a
política de um jeito, e no fim ninguém consegue explicar por que um item foi
cortado.

Desde a v4, a política não é mais uma só: cada centro de custo tem a sua tabela
de limites, mantida pelo financeiro num arquivo que muda sem aviso, e há
despesas em moeda estrangeira.

## 2. Objetivo

Receber as despesas de um colaborador num período e dizer quanto de cada uma é
reembolsável, com o motivo de cada decisão. Rodar duas vezes a mesma entrada tem
que dar o mesmo resultado.

## 3. Fora de escopo

- Pagamento e integração com folha ou sistema financeiro.
- Validar se a nota fiscal é verdadeira. O sistema só olha se ela foi informada.
- Interpretar a descrição da despesa. A única exceção é a quantidade de diárias
  de uma hospedagem (RN-015).
- Mais de um colaborador por execução.
- Buscar cotação em outra fonte que não o arquivo de câmbio, ou converter os
  limites para outra moeda. Limites são sempre em reais (RN-017).
- Conferir se a tabela do financeiro faz sentido (um limite alto demais, por
  exemplo). O sistema aplica o que está no arquivo.
- Fila de aprovação manual acima de R$ 500 (item C da v4, opcional). Ficou de
  fora nesta versão (AMB-034).
- Aprovação manual, contestação ou exceção aberta pelo gestor.
- Histórico entre execuções. Duplicata só é detectada dentro da mesma entrada (AMB-008).
- Regras de calendário, como fim de semana e feriado (AMB-015).

## 4. Entrada e saída

### 4.1 Entrada

O formato é o de `exemplos/despesas-exemplo.json`.

| Campo | Tipo | O que é | Obrigatório |
|---|---|---|---|
| `colaborador.id` | texto | id do colaborador | sim |
| `colaborador.nome` | texto | nome | sim |
| `colaborador.centro_custo` | texto | centro de custo; escolhe a tabela de limites (RN-016). Se faltar, vale a tabela padrão | não |
| `periodo.competencia` | texto `AAAA-MM` | mês de competência; só é repetido na saída (AMB-011) | não |
| `periodo.inicio` | data `AAAA-MM-DD` | primeiro dia do período (entra) | sim |
| `periodo.fim` | data `AAAA-MM-DD` | último dia do período (entra) | sim |
| `despesas[]` | lista | despesas a avaliar; pode vir vazia | sim |
| `despesas[].id` | texto | id da despesa | sim |
| `despesas[].data` | data `AAAA-MM-DD` | dia em que a despesa aconteceu | sim |
| `despesas[].categoria` | texto | categoria informada (ver RN-002) | sim |
| `despesas[].descricao` | texto | texto livre; só é lido para saber as diárias de hospedagem (RN-015) | não |
| `despesas[].fornecedor` | texto | fornecedor; usado para achar duplicata | sim |
| `despesas[].valor` | número | valor na moeda da despesa; pode ter mais de duas casas e pode ser negativo | sim |
| `despesas[].moeda` | texto ISO 4217 (`BRL`, `USD`, `EUR`...) | moeda do valor; se faltar, é `BRL` (RN-017) | não |
| `despesas[].tem_nota_fiscal` | booleano | se tem nota | sim |

Entrada inválida (RN-014): falta de campo obrigatório, tipo errado, data que não
existe, `inicio` depois de `fim`, `moeda` que não é texto ou vem vazia, ou
arquivo de política ou de câmbio ausente ou malformado (seção 4.5). Nesses casos o sistema não gera arquivo de
saída, mostra qual despesa e qual campo estão com problema e termina com código 2.

Categoria desconhecida, valor negativo, data fora do período e moeda sem
cotação não são entrada inválida. São problemas de conteúdo, e a despesa é
recusada normalmente.

### 4.2 Saída

Um JSON com os campos abaixo. Os valores que o sistema calcula (solicitado,
reembolsável, glosado, limite e totais) são em reais e têm no máximo duas casas
decimais. O `valor_informado` é repetido como veio, na moeda original e sem
arredondar.

| Campo | Tipo | O que é |
|---|---|---|
| `politica` | texto | versão que está no arquivo de política (`"v4"`) |
| `centro_custo_aplicado` | texto | centro de custo cuja tabela foi usada, ou `"padrao"` (RN-016) |
| `colaborador` | objeto | cópia do que veio na entrada |
| `periodo` | objeto | cópia do que veio na entrada |
| `itens[]` | lista | um item por despesa, na mesma ordem da entrada |
| `itens[].id` | texto | id da despesa |
| `itens[].data` | texto | data da despesa |
| `itens[].categoria` | texto | categoria já normalizada (RN-002) |
| `itens[].moeda` | texto | moeda da despesa, em maiúsculas (`BRL` quando não veio) |
| `itens[].taxa_cambio` | número ou `null` | reais por unidade da moeda; `null` para `BRL` e para moeda sem cotação (RN-017) |
| `itens[].data_cotacao` | texto ou `null` | data da cotação usada; `null` quando `taxa_cambio` é `null` |
| `itens[].valor_informado` | número | valor exatamente como veio, na moeda da despesa |
| `itens[].valor_solicitado` | número | valor em reais: convertido (RN-017) e arredondado para centavos (RN-001). Em moeda sem cotação, é 0 |
| `itens[].valor_reembolsavel` | número | quanto vai ser pago (nunca negativo) |
| `itens[].valor_glosado` | número | solicitado menos reembolsável; zero quando o valor é zero ou negativo |
| `itens[].status` | texto | `aprovado` (inteiro), `parcial` ou `recusado` |
| `itens[].motivo` | texto | código do motivo (tabela 4.3) |
| `itens[].justificativa` | texto | frase explicando a decisão, com os números usados |
| `itens[].limite_diario` | número ou `null` | limite do dia aplicado; `null` se a despesa foi recusada antes de chegar no limite |
| `itens[].em_viagem` | booleano | se o dia contou como viagem (RN-010) |
| `itens[].duplicata_de` | texto ou `null` | id da despesa original, quando é duplicata |
| `itens[].observacoes[]` | lista de texto | avisos que não mudam o status: `VALOR_ARREDONDADO`, `CATEGORIA_NORMALIZADA`, `DIARIAS_LIDAS_DA_DESCRICAO`, `COTACAO_DE_DATA_ANTERIOR`, `LIMITE_DO_PADRAO` |
| `resumo.quantidade_itens` | inteiro | quantas despesas vieram |
| `resumo.aprovados` / `parciais` / `recusados` | inteiro | contagem por status |
| `resumo.total_solicitado` | número | soma do solicitado, só dos itens com valor positivo |
| `resumo.total_reembolsavel` | número | soma do reembolsável |
| `resumo.total_glosado` | número | total solicitado menos total reembolsável |

### 4.3 Códigos de motivo

| Código | Status | Quando acontece |
|---|---|---|
| `DENTRO_DO_LIMITE` | aprovado | passou em tudo e coube inteira no saldo do dia |
| `LIMITE_DIARIO_PARCIAL` | parcial | só parte coube no saldo do dia |
| `LIMITE_DIARIO_ESGOTADO` | recusado | o saldo do dia já tinha acabado |
| `VALOR_NAO_POSITIVO` | recusado | valor zero ou negativo (RN-003) |
| `CATEGORIA_FORA_DA_POLITICA` | recusado | a categoria não está na tabela do centro de custo do colaborador (RN-004, RN-016) |
| `MOEDA_SEM_COTACAO` | recusado | não há cotação da moeda na data nem antes dela (RN-017) |
| `NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO` | recusado | a tabela do centro de custo tem limite 0 para a categoria (RN-018) |
| `FORA_DO_PERIODO` | recusado | data fora do período (RN-005) |
| `DUPLICATA` | recusado | igual a outra despesa já considerada (RN-006) |
| `NOTA_FISCAL_AUSENTE` | recusado | acima de R$ 100,00 sem nota (RN-007) |

### 4.4 Exemplo de um item

Colaborador do `CC-COMERCIAL`, alimentação em 14/07/2026 de 22,00 EUR, com nota,
sem outra alimentação no dia e sem hospedagem cobrindo o dia (é o e-002 do envelope):

```json
{
  "id": "e-002",
  "data": "2026-07-14",
  "categoria": "alimentacao",
  "moeda": "EUR",
  "taxa_cambio": 5.93,
  "data_cotacao": "2026-07-14",
  "valor_informado": 22.0,
  "valor_solicitado": 130.46,
  "valor_reembolsavel": 90.0,
  "valor_glosado": 40.46,
  "status": "parcial",
  "motivo": "LIMITE_DIARIO_PARCIAL",
  "justificativa": "Convertido 22.00 EUR × 5.93 (cotação de 2026-07-14) = R$ 130.46. Limite diário de alimentação R$ 90.00 em 2026-07-14; saldo disponível R$ 90.00; reembolsado R$ 90.00 de R$ 130.46.",
  "limite_diario": 90.0,
  "em_viagem": false,
  "duplicata_de": null,
  "observacoes": []
}
```

Os resultados completos dos arquivos de exemplo estão nas seções 7.2 a 7.4.

### 4.5 Arquivos de política e de câmbio

Os dois vêm do financeiro e são lidos a cada execução. O formato é o de
`exemplos/envelope/politica-v4.json` e `exemplos/envelope/cambio.json`.

Política:

| Campo | O que é |
|---|---|
| `versao` | texto repetido na saída, em `politica` |
| `moeda_base` | precisa ser `BRL` |
| `padrao` | tabela usada quando o centro de custo não está no arquivo (RN-016) |
| `centros_custo.<CC>` | tabela de um centro de custo |
| `<tabela>.<categoria>.limite` | número ≥ 0, em reais |
| `<tabela>.<categoria>.periodicidade` | `dia` (saldo por data) ou `diaria` (saldo por data × diárias, RN-015) |
| `nota_fiscal_obrigatoria_acima_de` | valor da RN-007, em reais |
| `acrescimo_em_viagem_percentual` | aumento da RN-010, em % |

Campos como `vigencia` e `observacao` são aceitos e não mudam o cálculo (AMB-031).

Câmbio: `moeda_base` precisa ser `BRL`, e `taxas` é um objeto de data
(`AAAA-MM-DD`) para um objeto de moeda e taxa. A taxa é um número maior que zero,
em reais por unidade da moeda.

Se não forem indicados na execução, valem os arquivos de `exemplos/envelope/`
do próprio projeto (AMB-029). Arquivo que não existe, JSON malformado, campo
obrigatório faltando, limite negativo, taxa zero ou negativa, periodicidade
diferente de `dia` e `diaria`, ou `moeda_base` diferente de `BRL` tornam a
execução inválida: código 2, sem arquivo de saída, com a mensagem dizendo qual
arquivo e qual campo (AMB-030).

## 5. Regras de negócio

### RN-001: arredondamento para centavos

Todo valor é arredondado para duas casas antes de qualquer outra regra, com meio
centavo subindo (0,005 vira 0,01). Daí em diante, comparações e somas usam o
valor arredondado. Se o arredondamento mudou o valor, o item ganha a observação
`VALOR_ARREDONDADO`. Em moeda estrangeira, o arredondamento é feito uma vez só,
no valor já convertido para reais (RN-017, AMB-026).

- Origem: d-011 vem com 33,333 (AMB-012).
- Como conferir: 33.333 sai como 33,33. 100.004 vira 100,00 e não exige nota.

### RN-002: categoria normalizada

A categoria é comparada sem diferenciar maiúscula de minúscula, sem acento e sem
espaço nas pontas. Espaço e hífen no meio contam como `_`. Se a categoria precisou
ser ajustada, o item ganha a observação `CATEGORIA_NORMALIZADA`. As
categorias aceitas são as da tabela do centro de custo do colaborador (RN-016);
na v4, `alimentacao`, `transporte_urbano`, `hospedagem` e, só no `CC-COMERCIAL`,
`representacao`.

- Origem: d-014 vem como `ALIMENTACAO` (AMB-013).
- Como conferir: `"ALIMENTACAO"`, `" Alimentação "` e `"alimentacao"` são a mesma categoria.

### RN-003: valor zero ou negativo

Despesa com valor zero ou negativo é recusada (`VALOR_NAO_POSITIVO`). Ela não
desconta nada de outras despesas e fica fora do total solicitado.

- Origem: d-009 é um estorno de −45,00 (AMB-009).
- Como conferir: d-009 recusada com reembolso 0, e o −45,00 não aparece no total solicitado.

### RN-004: categoria fora da política

Se depois da RN-002 a categoria não estiver na tabela do centro de custo do
colaborador (RN-016), a despesa é recusada inteira (`CATEGORIA_FORA_DA_POLITICA`).
Uma categoria que só existe na tabela de outro centro de custo também é fora da
política para este colaborador (AMB-019).

- Origem: item 9 da política v3; item A da v4.
- Como conferir: d-005 (coworking, R$ 89,00) recusada. f-003 (representação, colaborador de centro de custo que não está na tabela) recusada; e-001 (representação no `CC-COMERCIAL`) segue para o limite.

### RN-005: período de competência

Despesa com data antes de `periodo.inicio` ou depois de `periodo.fim` é recusada
(`FORA_DO_PERIODO`). O primeiro e o último dia do período entram.

- Origem: item 7 da política (AMB-011).
- Como conferir: d-008 (15/04, período de julho) recusada. d-014 (31/07, último dia) avaliada normalmente.

### RN-006: duplicatas

Duas despesas são duplicadas quando batem em data, categoria normalizada,
fornecedor (sem diferenciar maiúscula e sem espaço nas pontas), moeda e valor
solicitado em reais. Id e descrição não entram na comparação. 50,00 EUR e
50,00 BRL no mesmo dia não são duplicata (AMB-027).

A primeira, na ordem de processamento da seção 8, é a original e segue o fluxo
normal. As seguintes são recusadas (`DUPLICATA`), com `duplicata_de` apontando
para a original. Só entram na comparação despesas que já passaram pelos testes
3.1 a 3.4 da seção 8.

- Origem: item 8 da política (AMB-008).
- Como conferir: d-006 aprovada (R$ 54,90); d-007 recusada com `duplicata_de: "d-006"`.

### RN-007: nota fiscal

Despesa acima do valor do arquivo de política (`nota_fiscal_obrigatoria_acima_de`,
R$ 100,00 na v4) sem nota é recusada inteira (`NOTA_FISCAL_AUSENTE`). O valor
exato não precisa de nota. A comparação é com o valor solicitado em reais de
cada despesa, já convertido (AMB-023), antes de aplicar limite, e não muda em
viagem nem por centro de custo.

- Origem: item 5 da política (AMB-004, AMB-005, AMB-006, AMB-023).
- Como conferir: d-003 (100,00 sem nota) segue para o limite. d-004 (100,01 sem nota) é recusada. e-005 (40,00 USD × 5,50 = R$ 220,00, sem nota) é recusada; e-003 (14,50 EUR = R$ 85,26, sem nota) segue.

### RN-008: limites por dia

O limite de cada categoria vem da tabela do centro de custo do colaborador
(RN-016), em reais. Com periodicidade `dia`, é um saldo por data e por
categoria, dividido entre todas as despesas daquele dia. Com periodicidade
`diaria`, o saldo do dia é o limite vezes as diárias (RN-015). Não é um limite
por despesa.

Na v4 (`exemplos/envelope/politica-v4.json`), a título de conferência:

| Tabela | alimentação | transporte urbano | hospedagem (por diária) | representação |
|---|---|---|---|---|
| padrão | 60,00 | 80,00 | 250,00 | — (fora) |
| CC-ENG-PLATAFORMA | 75,00 | 80,00 | 0,00 (RN-018) | — (fora) |
| CC-COMERCIAL | 90,00 | 150,00 | 400,00 | 300,00 |
| CC-ADM | 45,00 | 60,00 | 250,00 (do padrão) | — (fora) |

- Origem: itens 1, 2 e 3 da v3; item A da v4 (AMB-001, AMB-010, AMB-017).
- Como conferir: e-001 (representação, R$ 340,00, `CC-COMERCIAL`) parcial em 300,00. No exemplo original (`CC-ENG-PLATAFORMA`), d-001 (72,50) e d-002 (38,00) são do mesmo dia; juntas recebem 75,00.

### RN-009: reembolso parcial e uso do saldo

As despesas que chegam até aqui são processadas na ordem da seção 8. Cada uma
recebe o menor valor entre o que pediu e o que sobrou do saldo do dia:

- recebeu tudo: `aprovado`, `DENTRO_DO_LIMITE`;
- recebeu uma parte: `parcial`, `LIMITE_DIARIO_PARCIAL`, e o resto é glosado;
- o saldo já era zero: `recusado`, `LIMITE_DIARIO_ESGOTADO`.

O saldo diminui pelo que foi pago. Despesa recusada antes desta etapa não gasta saldo.

- Origem: item 4 da política (AMB-002, AMB-003).
- Como conferir (exemplo original, `CC-ENG-PLATAFORMA`): d-001 aprovada em 72,50; d-002 parcial em 2,50; d-003 (transporte 100,00) parcial em 80,00.

### RN-010: dia em viagem

Uma hospedagem que passou pelos testes 3.1 a 3.5 da seção 8 marca como viagem
o dia da sua data e os seguintes, até completar as suas diárias (RN-015): uma
hospedagem de 3 noites em 22/07 marca 22, 23 e 24/07 (AMB-032). Ter ou não nota
fiscal não importa, e uma hospedagem não reembolsável no centro de custo
(RN-018) também marca (AMB-021).

Nos dias de viagem, os limites de alimentação e transporte urbano sobem o
percentual do arquivo de política (`acrescimo_em_viagem_percentual`, 50% na v4),
com arredondamento para centavos. Os de hospedagem e representação não mudam
(AMB-007, AMB-022). Todos os itens do dia saem com `em_viagem: true`.

- Origem: item 6 da política (AMB-007, AMB-021, AMB-022, AMB-032).
- Como conferir: tabela padrão, hotel de 1 diária em 14/07 e almoço de R$ 85,00 no mesmo dia: almoço aprovado inteiro (limite 90,00). O mesmo almoço em 15/07: parcial em 60,00. No envelope, e-008 (R$ 95,00 em 23/07, dentro das 3 noites de e-007, `CC-COMERCIAL`) tem limite 135,00 e é aprovado inteiro.

### RN-011: totais

`total_solicitado` soma o solicitado só dos itens com valor positivo.
`total_reembolsavel` soma o reembolsável de todos. `total_glosado` é a diferença.
As contagens por status somam a quantidade de itens.

- Origem: o financeiro precisa fechar a conta.
- Como conferir: no exemplo, solicitado 1861,84, reembolsável 815,43, glosado 1046,41.

### RN-012: justificativa em todo item

Todo item sai com `motivo` e com uma `justificativa` que cita os números que
levaram à decisão: limite, saldo, valor, id da original ou datas do período,
conforme o caso.

- Origem: a política pede que cada decisão seja justificada.
- Como conferir: nenhum item sai com motivo ou justificativa vazios.

### RN-013: ordem e repetibilidade

A lista `itens` sai na mesma ordem da entrada; o processamento interno segue a
seção 8. A mesma entrada gera sempre o mesmo arquivo, byte a byte.

- Origem: auditoria.
- Como conferir: rodar duas vezes e comparar os arquivos.

### RN-014: entrada inválida

Segue o que está em 4.1: não gera arquivo, mostra despesa e campo, sai com
código 2. Lista de despesas vazia não é erro: gera saída com `itens: []` e
totais zerados.

- Como conferir: despesa sem `valor` dá código 2 e uma mensagem com o id e o campo `valor`.

### RN-015: diárias de hospedagem

Para hospedagem, a quantidade de diárias sai da descrição, sem diferenciar
maiúscula e sem acento. Vale o primeiro número (em algarismo, ou por extenso de
"um/uma" até "dez") seguido de "diaria(s)", "noite(s)" ou "pernoite(s)". Se não
achar nada, ou se o número for zero, conta 1 diária.

O limite de hospedagem do dia é o limite por diária da tabela do centro de
custo (R$ 250,00 no padrão) vezes a maior quantidade de diárias entre as
hospedagens daquele dia. Esse é o saldo usado na RN-009. Quando a quantidade
veio da descrição e é maior que 1, o item ganha a observação
`DIARIAS_LIDAS_DA_DESCRICAO`, e a justificativa mostra "N diárias × R$ X".
A quantidade também define os dias de viagem (RN-010). A leitura vale para as
categorias com periodicidade `diaria` no arquivo de política (na v4, só
hospedagem); nas outras, a descrição não é lida.

- Origem: item 3 da política ("por diária"), AMB-010, D-002.
- Como conferir: na tabela padrão, uma hospedagem "Hotel Rio - 2 diarias" de R$ 480,00, com nota, tem limite de 500,00 e é aprovada inteira. No envelope, e-007 ("Hotel Londres - 3 noites", R$ 1.200,00, `CC-COMERCIAL`) tem limite 1.200,00 e é aprovada inteira.

### RN-016: tabela de limites por centro de custo

A tabela de um colaborador sai do arquivo de política (seção 4.5):

1. O `colaborador.centro_custo` é comparado com os centros de custo do arquivo
   sem espaço nas pontas e sem diferenciar maiúscula.
2. Se o centro de custo não está no arquivo, ou não veio na entrada, vale a
   tabela `padrao` inteira. `centro_custo_aplicado` sai `"padrao"` (AMB-018).
3. Se está, vale a tabela dele. Para cada categoria do padrão que a tabela dele
   não lista, vale o limite do padrão, e o item dessa categoria ganha a
   observação `LIMITE_DO_PADRAO` (AMB-017). Categorias que só a tabela dele
   lista (como `representacao`) também valem.

As categorias aceitas para o colaborador (RN-004) são as dessa tabela final.

- Origem: item A da v4.
- Como conferir: `CC-SUPORTE-N2` não está no arquivo: hospedagem de R$ 310,00 (f-002) é parcial em 250,00 e `centro_custo_aplicado` é `"padrao"`. No `CC-ADM`, hospedagem usa 250,00 do padrão, com `LIMITE_DO_PADRAO`.

### RN-017: moeda e conversão para reais

A despesa sem `moeda` é em reais (`BRL`). A moeda é comparada em maiúsculas e
sem espaço nas pontas. Despesa em `BRL` não é convertida e sai com
`taxa_cambio` e `data_cotacao` nulos.

Outra moeda é convertida antes de qualquer regra, com a cotação da data da
despesa no arquivo de câmbio. Se o arquivo não tem cotação dessa moeda nessa
data (fim de semana, feriado), vale a cotação mais recente antes dela, e o item
ganha a observação `COTACAO_DE_DATA_ANTERIOR` (AMB-024). O valor em reais é
`valor × taxa`, arredondado uma vez para centavos (RN-001, AMB-026). Todas as
regras seguintes (duplicata, nota fiscal, limite, totais) usam esse valor.

Se não existe cotação da moeda nem na data nem antes dela, a despesa é recusada
(`MOEDA_SEM_COTACAO`), com valor solicitado 0, e o resto da entrada segue normal
(AMB-025). A justificativa de todo item convertido começa com a conversão:
"Convertido V MOEDA × taxa (cotação de DATA) = R$ X.".

- Origem: item B da v4.
- Como conferir: e-002 (22,00 EUR em 14/07, taxa 5,93) vira R$ 130,46. e-004 (30,00 EUR no sábado 18/07) usa a taxa de 17/07 (5,96): R$ 178,80, com `COTACAO_DE_DATA_ANTERIOR`. e-006 (55,00 GBP) é recusada por `MOEDA_SEM_COTACAO`.

### RN-018: categoria não reembolsável no centro de custo

Se a tabela do centro de custo tem limite 0 para a categoria, a despesa é
recusada inteira (`NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO`), antes da nota fiscal
(AMB-020). Ela continua contando para marcar viagem quando é hospedagem (AMB-021).

- Origem: item A da v4 ("CC-ENG-PLATAFORMA não reembolsa hospedagem de forma alguma").
- Como conferir: no exemplo original (`CC-ENG-PLATAFORMA`), d-010 (hotel de R$ 480,00 com nota) e d-013 (R$ 690,00 sem nota) são recusadas com esse motivo, e d-011 (15/07, dentro das 2 diárias de d-010) sai com `em_viagem: true`.

---

## 6. Ambiguidades e o que decidi

Encontrei 16 pontos na v3 e mais 18 na v4 (AMB-017 a AMB-034). Marquei cada um com o tipo:
U para unidade (a que a regra se aplica), F para fronteira (limite, comparação,
arredondamento) e D para dado que falta na entrada.

### AMB-001 (U): "por dia" é por dia ou por despesa?

RH: "Alimentação tem limite de R$ 60 por dia."

No exemplo, d-001 e d-002 são do mesmo dia. Dá para ler que cada uma tem seu
limite de R$ 60 ou que as duas dividem um único limite.

Decisão: um saldo só por dia e por categoria.
Por quê: "por dia" fala do dia; se fosse por despesa, bastaria dividir a conta em duas para passar do limite.
Regra: RN-008.

### AMB-002 (U): reembolso parcial corta o excesso ou recusa tudo?

RH: "Despesas acima do limite são reembolsadas parcialmente."

Decisão: paga até o limite e corta o que passar.
Por quê: é o que "parcialmente" quer dizer; recusar tudo contradiz o texto.
Regra: RN-009.

### AMB-003 (U): várias despesas no mesmo dia, quem leva o corte?

A política não fala disso; é consequência da AMB-001. Dava para ratear, cortar a
mais cara ou seguir a ordem.

Decisão: segue a ordem (data e depois posição na entrada). A primeira leva o que couber, as outras o que sobrar.
Por quê: é fácil de conferir na mão e o total do dia é o mesmo em qualquer critério.
Regra: RN-009.

### AMB-004 (F): "acima de R$ 100" inclui os R$ 100,00?

RH: "Nota fiscal é obrigatória acima de R$ 100."

O exemplo tem d-003 com 100,00 e d-004 com 100,01, os dois sem nota.

Decisão: só acima mesmo. 100,00 não precisa de nota, 100,01 precisa.
Por quê: "acima de" não inclui o próprio valor; a política não diz "a partir de".
Regra: RN-007.

### AMB-005 (U): a nota olha a despesa ou a soma do dia?

Duas corridas de R$ 60 no mesmo dia somam R$ 120. Precisam de nota?

Decisão: olha cada despesa, pelo valor pedido, antes do limite.
Por quê: a nota é de cada despesa; não existe uma nota da soma do dia.
Regra: RN-007.

### AMB-006 (U): sem nota acima de R$ 100, recusa tudo ou paga até R$ 100?

Decisão: recusa tudo.
Por quê: a nota é condição para reembolsar; pagar uma parte sem comprovante esvazia a regra.
Regra: RN-007.

Pensei em mudar isso depois (pagar até R$ 100 sem nota) e desisti; ver seção 10.

### AMB-007 (D): o que é estar "em viagem"? Quais limites aumentam?

RH: "Colaborador em viagem tem limites ampliados em 50%."

A entrada não tem campo dizendo se a pessoa estava viajando. A política também
não diz se a hospedagem aumenta, nem se vale para o mês inteiro ou só para o dia.

Decisão: o dia é de viagem quando tem hospedagem válida nesse dia (RN-010). Aumentam alimentação e transporte desse dia. Hospedagem não aumenta. Na v2.0 da spec, a viagem passou a cobrir também as noites seguintes da hospedagem (AMB-032).
Por quê: pagar hotel é a única prova de viagem que existe na entrada. E se a hospedagem aumentasse, toda hospedagem já seria viagem e o limite de 250 nunca valeria.
Regra: RN-010.

### AMB-008 (U/D): o que é duplicata e o que fazer com ela?

RH: "Duplicatas devem ser tratadas."

d-006 e d-007 têm ids diferentes e todo o resto igual. Podem ser lançamento em
dobro ou dois almoços de verdade.

Decisão: é duplicata se data, categoria, fornecedor e valor batem. Paga a primeira e recusa as outras, apontando a original.
Por quê: id diferente com o resto igual é o caso típico de lançar duas vezes; se foram mesmo dois almoços, o colaborador relança com comprovante.
Regra: RN-006.

### AMB-009 (D): valor negativo ou zero

d-009 é um estorno de −45,00. Dava para descontar do transporte, descontar do
dia ou ignorar.

Decisão: valor zero ou negativo é recusado, não desconta nada e fica fora do total solicitado.
Por quê: estorno é dinheiro que voltou para o colaborador, não despesa a reembolsar. Descontar esconderia cortes de outros itens.
Regra: RN-003, RN-011.

### AMB-010 (D): quantas diárias tem uma hospedagem?

RH: "Hospedagem tem limite de R$ 250 por diária."

A entrada não tem campo de diárias. Essa informação só aparece na descrição:
d-010 diz "2 diarias" (R$ 480) e d-013 diz "3 noites".

Decisão: a quantidade sai da descrição, como está na RN-015. Sem indicação, conta 1. d-010 fica com limite de 500 e é paga inteira.
Por quê: o limite é por diária, não por lançamento. Duas noites a R$ 240 estão dentro da política e não podem ser cortadas só porque vieram numa nota só.
Regra: RN-008, RN-015.

Na v1 eu contava uma diária por lançamento e ignorava a descrição. Mudei depois
de rodar o exemplo e ver o d-010 perder R$ 230 (D-002).

### AMB-011 (F): o que é "dentro do período de competência"?

RH: "Despesas devem ser lançadas dentro do período de competência."

Não fica claro se vale a data da despesa ou a do lançamento (que nem vem na
entrada), se o primeiro e o último dia entram, e o que fazer se `competencia`
não bater com `inicio` e `fim`.

Decisão: vale a data da despesa; o primeiro e o último dia entram; `competencia` é só um rótulo.
Por quê: a data da despesa é o único dado que existe, e d-014 em 31/07 é claramente de julho.
Regra: RN-005.

### AMB-012 (F): valor com mais de duas casas

d-011 vem com 33,333. Truncar, arredondar ou recusar?

Decisão: arredondar para centavos antes de tudo, com meio centavo subindo.
Por quê: reembolso é pago em centavos, e recusar por isso puniria um erro de digitação sem importância.
Regra: RN-001.

### AMB-013 (F): categoria escrita diferente

d-014 vem como `ALIMENTACAO`. Isso é "categoria fora da política"?

Decisão: não; a comparação ignora maiúscula, acento e espaços (RN-002).
Por quê: é a mesma categoria, e recusar por caixa alta não protege nada.
Regra: RN-002.

### AMB-014 (U): ordem entre as regras

Uma despesa duplicada e sem nota é recusada por qual motivo? Uma despesa recusada
por falta de nota gasta o limite do dia?

Decisão: a ordem é fixa (seção 8) e vale o primeiro motivo. Só gasta saldo quem chega na etapa do limite.
Por quê: cada item precisa de um motivo só, sempre o mesmo, e uma despesa recusada não pode tirar saldo de outra válida.
Regra: seção 8, RN-009.

### AMB-015 (D): fim de semana e feriado

d-012 é "almoço de sábado - plantão". A política não fala de dia da semana.

Decisão: o dia da semana não muda nada.
Por quê: a política não restringe, e o próprio exemplo mostra trabalho de verdade no sábado.
Regra: nenhuma; está no fora de escopo.

### AMB-016 (F): valor igual ao limite

Uma alimentação de exatamente R$ 60,00 é "acima do limite"?

Decisão: não; se cabe no saldo, é aprovada inteira.
Por quê: só tem o que cortar quando passa do limite.
Regra: RN-009.

### AMB-017 (U): o centro de custo existe, mas não lista a categoria

v4: "Cada centro de custo tem a sua tabela." O `CC-ADM` não tem hospedagem.

Dá para ler que o `CC-ADM` não reembolsa hospedagem ou que, para ela, vale o padrão.

Decisão: vale o limite do padrão para essa categoria, com a observação `LIMITE_DO_PADRAO`.
Por quê: quando o financeiro quis proibir, escreveu limite 0 (`CC-ENG-PLATAFORMA`); ausência é falta de exceção, não proibição.
Regra: RN-016.

### AMB-018 (D): centro de custo fora da tabela ou ausente

v4: "Alguns centros de custo não têm entrada na tabela. Nesse caso, aplica-se a política padrão."

"Política padrão" pode ser a v3 (que estava no código) ou o bloco `padrao` do
arquivo. E a entrada pode nem trazer `centro_custo`, que era opcional.

Decisão: vale o bloco `padrao` do arquivo; centro de custo ausente é tratado como fora da tabela. O nome é comparado sem caixa e sem espaço nas pontas.
Por quê: a v4 diz que a política mora no arquivo e muda sem aviso; um padrão escondido no código contradiz isso.
Regra: RN-016.

### AMB-019 (U): categoria que só existe na tabela de outro centro de custo

f-003 é representação de um colaborador cujo centro de custo não está na
tabela. O padrão não tem representação; só o `CC-COMERCIAL` tem.

Decisão: fora da política para esse colaborador (`CATEGORIA_FORA_DA_POLITICA`).
Por quê: o comunicado diz que representação é do `CC-COMERCIAL`; estender a outros seria inventar um limite que ninguém definiu.
Regra: RN-004, RN-016.

### AMB-020 (F): limite 0 é "parcial de zero" ou recusa?

v4: "CC-ENG-PLATAFORMA não reembolsa hospedagem de forma alguma" (limite 0,00).

Aplicando a RN-009 sem mexer, uma hospedagem sairia "recusada por limite do
dia esgotado", o que é falso: não houve limite. E a nota fiscal, checada antes,
daria outro motivo para hotel sem nota.

Decisão: motivo próprio (`NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO`), checado antes da nota fiscal.
Por quê: o motivo precisa dizer a verdade; com ou sem nota, o resultado seria o mesmo.
Regra: RN-018, seção 8.

### AMB-021 (D): hospedagem não reembolsável ainda caracteriza viagem?

Decisão: sim. A hospedagem recusada por limite 0 marca os dias de viagem.
Por quê: a pessoa viajou; o que mudou foi quem paga o hotel, não a viagem. É a mesma lógica de hotel sem nota (AMB-007).
Regra: RN-010, RN-018.

### AMB-022 (U): o acréscimo de viagem vale para representação?

O arquivo tem um `acrescimo_em_viagem_percentual` só, sem dizer a que categorias se aplica.

Decisão: continua valendo só para alimentação e transporte urbano.
Por quê: é o que a AMB-007 já decidia; representação é verba de relacionamento, não custo de estar fora de casa.
Regra: RN-010.

### AMB-023 (F): "acima de R$ 100" em moeda estrangeira

e-005 tem 40,00 USD sem nota: abaixo de 100 na moeda, R$ 220,00 em reais.

Decisão: compara o valor já convertido para reais.
Por quê: a v4 diz que os limites da política são sempre em reais; 40 dólares não são 40 reais.
Regra: RN-007.

### AMB-024 (D): data sem cotação

v4: "A conversão usa a taxa da data da despesa." O `cambio.json` avisa que só
tem cotação em dia útil. e-004 é de um sábado (18/07).

Decisão: usa a cotação mais recente antes da data (para e-004, a de 17/07), com a observação `COTACAO_DE_DATA_ANTERIOR`.
Por quê: é a convenção da PTAX, a própria fonte do arquivo; usar a do dia seguinte seria usar uma taxa que não existia quando a despesa foi feita.
Regra: RN-017.

### AMB-025 (D): moeda que não está no arquivo de câmbio

e-006 é em libra (GBP), e o arquivo só tem USD e EUR.

Decisão: recusa só essa despesa (`MOEDA_SEM_COTACAO`), com valor solicitado 0; as outras seguem. Vale também quando a moeda existe, mas não há cotação nem antes da data.
Por quê: invalidar a entrada inteira por um item deixaria de pagar nove despesas corretas.
Regra: RN-017.

### AMB-026 (F): quando arredondar a conversão

22,00 EUR × 5,93 dá 130,46 exatos, mas outras combinações têm mais casas.

Decisão: multiplica o valor informado pela taxa e arredonda uma vez, para centavos, com meio centavo subindo.
Por quê: arredondar antes e depois da multiplicação acumula erro; uma vez só é o que dá para conferir na calculadora.
Regra: RN-001, RN-017.

### AMB-027 (U): duplicata em moedas diferentes

Decisão: a moeda entra no critério de duplicata, e o valor comparado é o em reais.
Por quê: 50 EUR e 50 BRL no mesmo fornecedor são despesas diferentes.
Regra: RN-006.

### AMB-028 (F): moeda escrita diferente

Decisão: compara em maiúsculas e sem espaço nas pontas (`eur` é `EUR`). `BRL` explícito é igual a moeda ausente. Moeda vazia ou que não é texto é entrada inválida.
Por quê: mesmo raciocínio da categoria (AMB-013); texto vazio não é moeda nenhuma.
Regra: RN-017, RN-014.

### AMB-029 (D): de onde vêm os arquivos de política e câmbio

A interface é fixa (`calcular --input --output`), mas a v4 exige ler a política
"de fora".

Decisão: a execução aceita indicar os dois arquivos; se não indicar, valem os de `exemplos/envelope/` do projeto. O comando antigo continua funcionando.
Por quê: o financeiro troca o arquivo sem aviso, então tem que dar para apontar outro; e quem já roda o comando fixo não pode quebrar.
Regra: seção 4.5.

### AMB-030 (F): arquivo de política ou de câmbio com problema

Decisão: execução inválida, código 2, sem arquivo de saída (como a RN-014).
Por quê: calcular com uma tabela pela metade daria valores errados com cara de certos.
Regra: seção 4.5, RN-014.

### AMB-031 (U): "vigência imediata, retroativa à competência atual"

O arquivo traz `vigencia: 2026-07-01`. Despesas antes disso usariam a v3?

Decisão: o sistema aplica só a política do arquivo, a toda a entrada; `vigencia` não muda o cálculo. A v3 deixa de existir no comportamento.
Por quê: a competência atual já é julho; despesa de antes disso é recusada pelo período (RN-005) de qualquer forma, e manter duas políticas ao mesmo tempo seria complexidade sem caso real.
Regra: seção 4.5.

### AMB-032 (D): a viagem cobre só o dia da hospedagem ou as noites também?

A v3 deixava em aberto (seção 10: "segunda noite do hotel"). Com a v4, e-007
(Londres, 3 noites em 22/07) e e-008 (R$ 95,00 em 23/07) mostram o problema: a
pessoa está em Londres no dia 23, mas a regra antiga dava limite normal.

Decisão: a hospedagem marca como viagem o dia da data e os seguintes até completar as diárias (RN-015). Revê a AMB-007.
Por quê: a RN-015 já lê as noites para o limite; usar a quantidade para o hotel e ignorá-la para a viagem era incoerente.
Regra: RN-010.

### AMB-033 (D): o que significa `periodicidade`

O arquivo diz `dia` ou `diaria`, sem explicar.

Decisão: `dia` é saldo por data (RN-008); `diaria` é saldo por data vezes as diárias lidas da descrição (RN-015). Qualquer outro valor torna o arquivo inválido.
Por quê: são as duas leituras que a v3 já tinha para "por dia" e "por diária".
Regra: RN-008, RN-015, seção 4.5.

### AMB-034 (U): fila de aprovação manual (item C da v4)

O próprio comunicado diz que é opcional. Ele também é ambíguo: "valor
reembolsável passe de R$ 500" é por item ou por dia? E o que acontece com o
saldo do dia enquanto o item está pendente?

Decisão: fora de escopo nesta versão (seção 3).
Por quê: mudaria o formato de saída de todos os itens (status vira estado) e exigiria responder essas perguntas; prefiro a spec consistente sem ele.
Regra: nenhuma.

---

## 7. Casos de borda

### 7.1 Tabela

Quando a linha não diz o centro de custo, vale a tabela padrão da v4
(alimentação 60,00, transporte 80,00, hospedagem 250,00 por diária), que tem os
mesmos números da v3. Valores em reais, salvo indicação.

| Caso | Entrada | Resultado esperado | Regra |
|---|---|---|---|
| Duas alimentações no mesmo dia | 72,50 + 38,00 em 03/07 | 60,00 parcial + 0,00 recusada (saldo acabou) | RN-008, RN-009 |
| Valor igual ao limite | alimentação 60,00 | aprovada 60,00 | RN-009, AMB-016 |
| Exatamente R$ 100 sem nota | 100,00 | não precisa de nota | RN-007 |
| Um centavo acima sem nota | 100,01 | recusada, `NOTA_FISCAL_AUSENTE` | RN-007 |
| Arredondamento cai em 100 | 100,004 sem nota | vira 100,00 e não precisa de nota | RN-001, RN-007 |
| Meio centavo | 10,005 | 10,01 | RN-001 |
| Recusada por nota não gasta saldo | transporte 150 sem nota + 50 com nota, mesmo dia | 0 recusada + 50 aprovada | RN-009, AMB-014 |
| Duplicata | d-006 e d-007 iguais | d-006 aprovada, d-007 duplicata de d-006 | RN-006 |
| Fornecedor escrito diferente | "Bistro" e "BISTRO " | duplicata | RN-006 |
| Mesmo conteúdo, outro dia | 54,90 em 09/07 e 10/07 | não é duplicata | RN-006 |
| Duplicata fora do período | duas iguais em abril | as duas `FORA_DO_PERIODO` | RN-005, RN-006 |
| Estorno | −45,00 | recusada, fora dos totais | RN-003 |
| Valor zero | 0,00 | recusada, `VALOR_NAO_POSITIVO` | RN-003 |
| Fora do período | 15/04 | `FORA_DO_PERIODO` | RN-005 |
| Primeiro e último dia | 01/07 e 31/07 | avaliadas | RN-005 |
| Categoria em caixa alta | `ALIMENTACAO` 61,00 | parcial 60,00 + aviso `CATEGORIA_NORMALIZADA` | RN-002 |
| Categoria desconhecida | `coworking` | `CATEGORIA_FORA_DA_POLITICA` | RN-004 |
| Hotel "2 diarias" | 480,00 | aprovada 480,00 (limite 500,00) | RN-015 |
| Hotel "3 noites" acima do limite | 900,00 com nota | parcial 750,00 | RN-015 |
| Número por extenso | "duas noites", 480,00 | aprovada 480,00 | RN-015 |
| Hotel sem quantidade | "Hotel", 480,00 | parcial 250,00 | RN-015 |
| Dois hotéis no mesmo dia | "2 diarias" 480 + "1 diaria" 100 | limite do dia 500: 480 + 20 parcial | RN-015 |
| "Diária" fora de hospedagem | alimentação "2 diarias" 100 | limite 60, não multiplica | RN-015 |
| Viagem aumenta alimentação | hotel + alimentação 85 no mesmo dia | alimentação aprovada 85 (limite 90) | RN-010 |
| Viagem não aumenta hotel | hospedagem 300 | parcial 250 | RN-010 |
| Hotel sem nota ainda conta como viagem | hotel 690 sem nota + alimentação 85 no mesmo dia | hotel recusado; alimentação aprovada 85 | RN-010 |
| Hotel fora do período não conta como viagem | — | limites normais | RN-010 |
| Viagem cobre as noites | hotel "3 noites" em 22/07 + alimentação em 24/07 | 24/07 é viagem | RN-010, AMB-032 |
| Viagem não cobre o checkout | hotel "3 noites" em 22/07 + alimentação em 25/07 | 25/07 não é viagem | RN-010 |
| Centro de custo fora da tabela | `CC-SUPORTE-N2` | tabela padrão, `centro_custo_aplicado: "padrao"` | RN-016 |
| Centro de custo ausente | sem `centro_custo` | tabela padrão | RN-016 |
| Centro de custo em minúsculas | `cc-comercial` | tabela do `CC-COMERCIAL` | RN-016 |
| Categoria faltando na tabela do CC | `CC-ADM`, hospedagem 300 | parcial 250 (padrão) + `LIMITE_DO_PADRAO` | RN-016, AMB-017 |
| Categoria só de outro CC | representação no padrão | `CATEGORIA_FORA_DA_POLITICA` | RN-004, AMB-019 |
| Limite 0 | hospedagem no `CC-ENG-PLATAFORMA` | `NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO` | RN-018 |
| Limite 0 sem nota | hospedagem 690 sem nota no `CC-ENG-PLATAFORMA` | `NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO` (não nota) | RN-018, AMB-020 |
| Hotel não reembolsável marca viagem | idem + alimentação no mesmo dia | alimentação com limite ampliado | RN-010, AMB-021 |
| Sem moeda | sem campo `moeda` | BRL, `taxa_cambio: null` | RN-017 |
| Moeda em minúsculas | `eur` | tratada como `EUR` | RN-017, AMB-028 |
| Conversão com arredondamento | 10,01 USD × 5,42 = 54,2542 | R$ 54,25 + `VALOR_ARREDONDADO` | RN-017, AMB-026 |
| Data sem cotação | EUR no sábado | cotação da sexta + `COTACAO_DE_DATA_ANTERIOR` | RN-017, AMB-024 |
| Moeda fora do arquivo | GBP | `MOEDA_SEM_COTACAO`, solicitado 0 | RN-017, AMB-025 |
| Data antes da primeira cotação | USD em 01/07 | `MOEDA_SEM_COTACAO` | RN-017, AMB-025 |
| Nota pelo valor convertido | 40,00 USD (R$ 220,00) sem nota | `NOTA_FISCAL_AUSENTE` | RN-007, AMB-023 |
| Duplicata em moedas diferentes | 50 EUR e 50 BRL, mesmo dia e fornecedor | não é duplicata | RN-006, AMB-027 |
| Moeda vazia | `moeda: ""` | código 2 | RN-014, AMB-028 |
| Arquivo de política inexistente | caminho errado | código 2, sem arquivo de saída | AMB-030 |
| Periodicidade desconhecida | `"semana"` | código 2 | AMB-033 |
| Lista vazia | `despesas: []` | itens vazios, totais zero | RN-014 |
| Falta campo obrigatório | despesa sem `valor` | código 2, sem arquivo | RN-014 |

### 7.2 Resultado esperado de `exemplos/despesas-exemplo.json`

Colaboradora do `CC-ENG-PLATAFORMA`, com a política v4: alimentação 75,00,
transporte 80,00 e hospedagem não reembolsável. Tudo em reais.

| id | status | motivo | reembolsável |
|---|---|---|---|
| d-001 | aprovado | DENTRO_DO_LIMITE (limite 75,00) | 72,50 |
| d-002 | parcial | LIMITE_DIARIO_PARCIAL (sobra do dia) | 2,50 |
| d-003 | parcial | LIMITE_DIARIO_PARCIAL | 80,00 |
| d-004 | recusado | NOTA_FISCAL_AUSENTE | 0,00 |
| d-005 | recusado | CATEGORIA_FORA_DA_POLITICA | 0,00 |
| d-006 | aprovado | DENTRO_DO_LIMITE | 54,90 |
| d-007 | recusado | DUPLICATA (de d-006) | 0,00 |
| d-008 | recusado | FORA_DO_PERIODO | 0,00 |
| d-009 | recusado | VALOR_NAO_POSITIVO | 0,00 |
| d-010 | recusado | NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO (marca 14 e 15/07 como viagem) | 0,00 |
| d-011 | aprovado | DENTRO_DO_LIMITE (33,333 vira 33,33; em viagem, limite 112,50) | 33,33 |
| d-012 | aprovado | DENTRO_DO_LIMITE | 47,20 |
| d-013 | recusado | NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO | 0,00 |
| d-014 | aprovado | DENTRO_DO_LIMITE (limite 75,00) | 61,00 |

Resumo: 14 itens, sendo 5 aprovados, 2 parciais e 7 recusados. Solicitado
1861,84, reembolsável 351,43, glosado 1510,41. `centro_custo_aplicado`:
`CC-ENG-PLATAFORMA`.

Na v3 (spec 1.2) o reembolsável era 815,43. A diferença vem da v4: hospedagem
não reembolsável (−480,00 do d-010) e alimentação de 75,00 (+12,50 no d-001,
+2,50 no d-002, +1,00 no d-014).

### 7.3 Resultado esperado de `exemplos/envelope/despesas-envelope.json`

Colaborador do `CC-COMERCIAL`: alimentação 90,00, transporte 150,00, hospedagem
400,00 por diária, representação 300,00.

| id | moeda e conversão | status | motivo | reembolsável |
|---|---|---|---|---|
| e-001 | BRL | parcial | LIMITE_DIARIO_PARCIAL (representação, limite 300,00) | 300,00 |
| e-002 | 22,00 EUR × 5,93 = 130,46 | parcial | LIMITE_DIARIO_PARCIAL | 90,00 |
| e-003 | 14,50 EUR × 5,88 = 85,26 (sem nota, abaixo de 100) | aprovado | DENTRO_DO_LIMITE | 85,26 |
| e-004 | 30,00 EUR × 5,96 (de 17/07) = 178,80 | parcial | LIMITE_DIARIO_PARCIAL, `COTACAO_DE_DATA_ANTERIOR` | 90,00 |
| e-005 | 40,00 USD × 5,50 = 220,00 | recusado | NOTA_FISCAL_AUSENTE | 0,00 |
| e-006 | 55,00 GBP, sem cotação | recusado | MOEDA_SEM_COTACAO | 0,00 |
| e-007 | BRL | aprovado | DENTRO_DO_LIMITE (3 diárias × 400,00; marca 22 a 24/07) | 1200,00 |
| e-008 | BRL | aprovado | DENTRO_DO_LIMITE (em viagem, limite 135,00) | 95,00 |
| e-009 | BRL | recusado | CATEGORIA_FORA_DA_POLITICA | 0,00 |
| e-010 | sem moeda (BRL) | aprovado | DENTRO_DO_LIMITE | 88,00 |

Resumo: 10 itens, sendo 4 aprovados, 3 parciais e 3 recusados. Solicitado
2457,52, reembolsável 1948,26, glosado 509,26. `centro_custo_aplicado`:
`CC-COMERCIAL`.

### 7.4 Resultado esperado de `exemplos/envelope/despesas-envelope-cc-desconhecido.json`

Colaborador do `CC-SUPORTE-N2`, que não está no arquivo: vale o padrão.

| id | moeda e conversão | status | motivo | reembolsável |
|---|---|---|---|---|
| f-001 | BRL | aprovado | DENTRO_DO_LIMITE | 58,00 |
| f-002 | BRL | parcial | LIMITE_DIARIO_PARCIAL (1 diária × 250,00) | 250,00 |
| f-003 | BRL | recusado | CATEGORIA_FORA_DA_POLITICA (representação não está no padrão) | 0,00 |
| f-004 | 12,00 USD × 5,48 = 65,76 | aprovado | DENTRO_DO_LIMITE | 65,76 |

Resumo: 4 itens, sendo 2 aprovados, 1 parcial e 1 recusado. Solicitado 623,76,
reembolsável 373,76, glosado 250,00. `centro_custo_aplicado`: `"padrao"`.

## 8. Ordem das regras

A ordem muda o resultado, então ela é fixa:

0. Escolhe a tabela de limites pelo centro de custo (RN-016).
1. Converte para reais (RN-017), arredonda o valor (RN-001) e normaliza a categoria (RN-002).
2. Ordena por data; no mesmo dia, pela posição na entrada.
3. Para cada despesa, nesta ordem, o primeiro teste que falhar é o motivo da recusa:
   1. valor zero ou negativo (RN-003)
   2. moeda sem cotação (RN-017)
   3. categoria fora da tabela do colaborador (RN-004)
   4. fora do período (RN-005)
   5. igual a uma despesa anterior que passou pelos testes 3.1 a 3.4 (RN-006)
4. Marca os dias de viagem, olhando as hospedagens que passaram pelo passo 3 (RN-010).
5. Das que sobraram, recusa as de categoria com limite 0 no centro de custo (RN-018).
6. Das que sobraram, recusa as acima do valor da nota sem nota (RN-007).
7. As que sobraram usam o saldo do dia da sua categoria, na ordem do passo 2 (RN-008, RN-009, RN-010, RN-015).
8. Monta a saída na ordem da entrada e calcula os totais (RN-011).

## 9. Critérios de aceite

- [ ] Rodar o `exemplos/despesas-exemplo.json` dá exatamente a tabela 7.2 e o resumo.
- [ ] Rodar os dois arquivos de `exemplos/envelope/` dá exatamente as tabelas 7.3 e 7.4.
- [ ] Trocar um limite no arquivo de política muda o resultado sem mudar nada no sistema.
- [ ] Cada linha da tabela 7.1 tem teste automatizado passando.
- [ ] Cada regra, da RN-001 à RN-018, tem pelo menos um teste com o ID no nome.
- [ ] Nenhum item sai com motivo ou justificativa vazios.
- [ ] Duas execuções da mesma entrada geram arquivos idênticos.
- [ ] Entrada inválida sai com código 2 e não cria arquivo.
- [ ] O comando `calcular --input ... --output ...` funciona seguindo só o README.

## 10. O que ficou em aberto

- Diárias (AMB-010): vêm da descrição (RN-015). Se a descrição for diferente do padrão, como "fim de semana no hotel", conta 1 diária. Pergunta para o RH: dá para ter um campo de diárias na entrada?
- Segunda noite do hotel (AMB-007): resolvido na v2.0 pela AMB-032; a viagem cobre as noites.
- Viagem sem hotel (AMB-007): bate-volta no mesmo dia não conta como viagem. No exemplo, d-003 ("Corrida aeroporto") e d-004 ("Corrida hotel") em 06/07 indicam viagem, mas não tem hospedagem nesse dia, então vale o limite normal. Avaliei usar palavras da descrição ("aeroporto", "hotel") para marcar viagem. O ganho no exemplo seria só R$ 20 (d-003 caberia no limite de 120), e a regra passaria a depender de como cada um escreve. Mantive como está. Pergunta para o RH: existe outro jeito oficial de indicar viagem?
- Sem nota acima de R$ 100 (AMB-006): também avaliei pagar até R$ 100 em vez de recusar tudo. No exemplo, o d-004 continuaria zerado (o d-003 já usa o limite do dia) e o d-013 passaria a receber R$ 100. Mantive a recusa total, porque a política diz que a nota é obrigatória.
- Duplicata de verdade (AMB-008): dois almoços iguais e reais no mesmo dia são tratados como duplicata. O colaborador precisa relançar com comprovante.
- Estorno (AMB-009): se o RH quiser que estorno desconte do reembolso, a RN-003 muda.
- Cotação antiga (AMB-024): não há limite de quantos dias para trás a cotação pode ser buscada. No arquivo da v4 o maior intervalo é de um fim de semana. Pergunta para o financeiro: até quantos dias uma cotação vale?
- Moeda sem cotação (AMB-025): a despesa sai com solicitado 0 e não entra no total solicitado, porque não dá para dizer quanto ela vale em reais.
- Fila de aprovação manual (AMB-034): fora de escopo. Se entrar, as perguntas da AMB-034 precisam ser respondidas antes.
