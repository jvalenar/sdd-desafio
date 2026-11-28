# Spec: Motor de Cálculo de Reembolso

Versão 1.2 · última alteração em 21/11/2026

Aqui fica o que o sistema faz e por quê. Linguagem, bibliotecas e estrutura do
código ficam no `plan.md`. A ideia é que alguém que nunca viu o projeto consiga,
lendo só este arquivo, calcular à mão o resultado de qualquer entrada e conferir
se o sistema bate.

---

## 1. Problema

Hoje o financeiro abre a planilha de despesas de cada colaborador e confere item
por item contra a Política de Reembolso v3. Demora, cada analista entende a
política de um jeito, e no fim ninguém consegue explicar por que um item foi
cortado.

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
- Conversão de moeda. Tudo é tratado como real.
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
| `colaborador.centro_custo` | texto | centro de custo | não |
| `periodo.competencia` | texto `AAAA-MM` | mês de competência; só é repetido na saída (AMB-011) | não |
| `periodo.inicio` | data `AAAA-MM-DD` | primeiro dia do período (entra) | sim |
| `periodo.fim` | data `AAAA-MM-DD` | último dia do período (entra) | sim |
| `despesas[]` | lista | despesas a avaliar; pode vir vazia | sim |
| `despesas[].id` | texto | id da despesa | sim |
| `despesas[].data` | data `AAAA-MM-DD` | dia em que a despesa aconteceu | sim |
| `despesas[].categoria` | texto | categoria informada (ver RN-002) | sim |
| `despesas[].descricao` | texto | texto livre; só é lido para saber as diárias de hospedagem (RN-015) | não |
| `despesas[].fornecedor` | texto | fornecedor; usado para achar duplicata | sim |
| `despesas[].valor` | número | valor em reais; pode ter mais de duas casas e pode ser negativo | sim |
| `despesas[].tem_nota_fiscal` | booleano | se tem nota | sim |

Entrada inválida (RN-014): falta de campo obrigatório, tipo errado, data que não
existe ou `inicio` depois de `fim`. Nesses casos o sistema não gera arquivo de
saída, mostra qual despesa e qual campo estão com problema e termina com código 2.

Categoria desconhecida, valor negativo ou data fora do período não são entrada
inválida. São problemas de conteúdo, e a despesa é recusada normalmente.

### 4.2 Saída

Um JSON com os campos abaixo. Os valores que o sistema calcula (solicitado,
reembolsável, glosado, limite e totais) têm no máximo duas casas decimais. O
`valor_informado` é repetido como veio, sem arredondar.

| Campo | Tipo | O que é |
|---|---|---|
| `politica` | texto | versão da política usada: `"v3"` |
| `colaborador` | objeto | cópia do que veio na entrada |
| `periodo` | objeto | cópia do que veio na entrada |
| `itens[]` | lista | um item por despesa, na mesma ordem da entrada |
| `itens[].id` | texto | id da despesa |
| `itens[].data` | texto | data da despesa |
| `itens[].categoria` | texto | categoria já normalizada (RN-002) |
| `itens[].valor_informado` | número | valor exatamente como veio |
| `itens[].valor_solicitado` | número | valor arredondado para centavos (RN-001) |
| `itens[].valor_reembolsavel` | número | quanto vai ser pago (nunca negativo) |
| `itens[].valor_glosado` | número | solicitado menos reembolsável; zero quando o valor é zero ou negativo |
| `itens[].status` | texto | `aprovado` (inteiro), `parcial` ou `recusado` |
| `itens[].motivo` | texto | código do motivo (tabela 4.3) |
| `itens[].justificativa` | texto | frase explicando a decisão, com os números usados |
| `itens[].limite_diario` | número ou `null` | limite do dia aplicado; `null` se a despesa foi recusada antes de chegar no limite |
| `itens[].em_viagem` | booleano | se o dia contou como viagem (RN-010) |
| `itens[].duplicata_de` | texto ou `null` | id da despesa original, quando é duplicata |
| `itens[].observacoes[]` | lista de texto | avisos que não mudam o status: `VALOR_ARREDONDADO`, `CATEGORIA_NORMALIZADA`, `DIARIAS_LIDAS_DA_DESCRICAO` |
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
| `CATEGORIA_FORA_DA_POLITICA` | recusado | não é alimentação, transporte urbano nem hospedagem (RN-004) |
| `FORA_DO_PERIODO` | recusado | data fora do período (RN-005) |
| `DUPLICATA` | recusado | igual a outra despesa já considerada (RN-006) |
| `NOTA_FISCAL_AUSENTE` | recusado | acima de R$ 100,00 sem nota (RN-007) |

### 4.4 Exemplo de um item

Alimentação em 03/07/2026, R$ 72,50, com nota, sem outra alimentação no mesmo dia:

```json
{
  "id": "d-001",
  "data": "2026-07-03",
  "categoria": "alimentacao",
  "valor_informado": 72.5,
  "valor_solicitado": 72.5,
  "valor_reembolsavel": 60.0,
  "valor_glosado": 12.5,
  "status": "parcial",
  "motivo": "LIMITE_DIARIO_PARCIAL",
  "justificativa": "Limite diário de alimentação R$ 60.00 em 2026-07-03; saldo disponível R$ 60.00; reembolsado R$ 60.00 de R$ 72.50.",
  "limite_diario": 60.0,
  "em_viagem": false,
  "duplicata_de": null,
  "observacoes": []
}
```

O resultado completo do arquivo de exemplo está na seção 7.2.

## 5. Regras de negócio

### RN-001: arredondamento para centavos

Todo valor é arredondado para duas casas antes de qualquer outra regra, com meio
centavo subindo (0,005 vira 0,01). Daí em diante, comparações e somas usam o
valor arredondado. Se o arredondamento mudou o valor, o item ganha a observação
`VALOR_ARREDONDADO`.

- Origem: d-011 vem com 33,333 (AMB-012).
- Como conferir: 33.333 sai como 33,33. 100.004 vira 100,00 e não exige nota.

### RN-002: categoria normalizada

A categoria é comparada sem diferenciar maiúscula de minúscula, sem acento e sem
espaço nas pontas. Espaço e hífen no meio contam como `_`. As categorias aceitas
são `alimentacao`, `transporte_urbano` e `hospedagem`. Se a categoria precisou
ser ajustada, o item ganha a observação `CATEGORIA_NORMALIZADA`.

- Origem: d-014 vem como `ALIMENTACAO` (AMB-013).
- Como conferir: `"ALIMENTACAO"`, `" Alimentação "` e `"alimentacao"` são a mesma categoria.

### RN-003: valor zero ou negativo

Despesa com valor zero ou negativo é recusada (`VALOR_NAO_POSITIVO`). Ela não
desconta nada de outras despesas e fica fora do total solicitado.

- Origem: d-009 é um estorno de −45,00 (AMB-009).
- Como conferir: d-009 recusada com reembolso 0, e o −45,00 não aparece no total solicitado.

### RN-004: categoria fora da política

Se depois da RN-002 a categoria não for uma das três aceitas, a despesa é
recusada inteira (`CATEGORIA_FORA_DA_POLITICA`).

- Origem: item 9 da política.
- Como conferir: d-005 (coworking, R$ 89,00) recusada, reembolso 0.

### RN-005: período de competência

Despesa com data antes de `periodo.inicio` ou depois de `periodo.fim` é recusada
(`FORA_DO_PERIODO`). O primeiro e o último dia do período entram.

- Origem: item 7 da política (AMB-011).
- Como conferir: d-008 (15/04, período de julho) recusada. d-014 (31/07, último dia) avaliada normalmente.

### RN-006: duplicatas

Duas despesas são duplicadas quando batem em data, categoria normalizada,
fornecedor (sem diferenciar maiúscula e sem espaço nas pontas) e valor
arredondado. Id e descrição não entram na comparação.

A primeira, na ordem de processamento da seção 8, é a original e segue o fluxo
normal. As seguintes são recusadas (`DUPLICATA`), com `duplicata_de` apontando
para a original. Só entram na comparação despesas que já passaram pelas RN-003,
RN-004 e RN-005.

- Origem: item 8 da política (AMB-008).
- Como conferir: d-006 aprovada (R$ 54,90); d-007 recusada com `duplicata_de: "d-006"`.

### RN-007: nota fiscal

Despesa acima de R$ 100,00 sem nota é recusada inteira (`NOTA_FISCAL_AUSENTE`).
R$ 100,00 exatos não precisam de nota. A comparação é com o valor de cada
despesa, antes de aplicar limite, e não muda em viagem.

- Origem: item 5 da política (AMB-004, AMB-005, AMB-006).
- Como conferir: d-003 (100,00 sem nota) segue para o limite. d-004 (100,01 sem nota) e d-013 (690,00 sem nota) são recusadas.

### RN-008: limites por dia

| Categoria | Limite por dia |
|---|---|
| alimentacao | R$ 60,00 |
| transporte_urbano | R$ 80,00 |
| hospedagem | R$ 250,00 por diária (ver RN-015) |

O limite é um saldo por data e por categoria, dividido entre todas as despesas
daquele dia. Não é um limite por despesa.

- Origem: itens 1, 2 e 3 da política (AMB-001, AMB-010).
- Como conferir: d-001 (72,50) e d-002 (38,00) são do mesmo dia; juntas recebem 60,00.

### RN-009: reembolso parcial e uso do saldo

As despesas que chegam até aqui são processadas na ordem da seção 8. Cada uma
recebe o menor valor entre o que pediu e o que sobrou do saldo do dia:

- recebeu tudo: `aprovado`, `DENTRO_DO_LIMITE`;
- recebeu uma parte: `parcial`, `LIMITE_DIARIO_PARCIAL`, e o resto é glosado;
- o saldo já era zero: `recusado`, `LIMITE_DIARIO_ESGOTADO`.

O saldo diminui pelo que foi pago. Despesa recusada antes desta etapa não gasta saldo.

- Origem: item 4 da política (AMB-002, AMB-003).
- Como conferir: d-001 parcial em 60,00; d-002 recusada (saldo zero); d-003 (transporte 100,00) parcial em 80,00.

### RN-010: dia em viagem

Um dia conta como viagem quando tem pelo menos uma hospedagem que passou pelas
RN-003 a RN-006. Ter ou não nota fiscal não importa para isso. Nesse dia, os
limites de alimentação e transporte urbano sobem 50% (R$ 90,00 e R$ 120,00). O
de hospedagem não muda. Todos os itens do dia saem com `em_viagem: true`.

- Origem: item 6 da política (AMB-007).
- Como conferir: hotel em 14/07 e almoço de R$ 85,00 no mesmo dia: almoço aprovado inteiro. O mesmo almoço em 15/07, sem hotel no dia: parcial em 60,00.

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

O limite de hospedagem do dia é R$ 250,00 vezes a maior quantidade de diárias
entre as hospedagens daquele dia. Esse é o saldo usado na RN-009. Quando a
quantidade veio da descrição e é maior que 1, o item ganha a observação
`DIARIAS_LIDAS_DA_DESCRICAO`, e a justificativa mostra "N diárias × R$ 250,00".
Nas outras categorias a descrição não é lida.

- Origem: item 3 da política ("por diária"), AMB-010, D-002.
- Como conferir: d-010 ("Hotel Rio - 2 diarias", R$ 480,00, com nota) tem limite de 500,00 e é aprovada inteira.

---

## 6. Ambiguidades e o que decidi

Encontrei 16 pontos em que a política deixa dúvida. Marquei cada um com o tipo:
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

Decisão: o dia é de viagem quando tem hospedagem válida nesse dia (RN-010). Aumentam alimentação e transporte desse dia. Hospedagem não aumenta.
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

---

## 7. Casos de borda

### 7.1 Tabela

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
| Lista vazia | `despesas: []` | itens vazios, totais zero | RN-014 |
| Falta campo obrigatório | despesa sem `valor` | código 2, sem arquivo | RN-014 |

### 7.2 Resultado esperado de `exemplos/despesas-exemplo.json`

| id | status | motivo | reembolsável |
|---|---|---|---|
| d-001 | parcial | LIMITE_DIARIO_PARCIAL | 60,00 |
| d-002 | recusado | LIMITE_DIARIO_ESGOTADO | 0,00 |
| d-003 | parcial | LIMITE_DIARIO_PARCIAL | 80,00 |
| d-004 | recusado | NOTA_FISCAL_AUSENTE | 0,00 |
| d-005 | recusado | CATEGORIA_FORA_DA_POLITICA | 0,00 |
| d-006 | aprovado | DENTRO_DO_LIMITE | 54,90 |
| d-007 | recusado | DUPLICATA (de d-006) | 0,00 |
| d-008 | recusado | FORA_DO_PERIODO | 0,00 |
| d-009 | recusado | VALOR_NAO_POSITIVO | 0,00 |
| d-010 | aprovado | DENTRO_DO_LIMITE (2 diárias, limite 500,00, em viagem) | 480,00 |
| d-011 | aprovado | DENTRO_DO_LIMITE (33,333 vira 33,33) | 33,33 |
| d-012 | aprovado | DENTRO_DO_LIMITE | 47,20 |
| d-013 | recusado | NOTA_FISCAL_AUSENTE | 0,00 |
| d-014 | parcial | LIMITE_DIARIO_PARCIAL | 60,00 |

Resumo: 14 itens, sendo 4 aprovados, 3 parciais e 7 recusados. Solicitado
1861,84, reembolsável 815,43, glosado 1046,41.

## 8. Ordem das regras

A ordem muda o resultado, então ela é fixa:

1. Arredonda o valor (RN-001) e normaliza a categoria (RN-002).
2. Ordena por data; no mesmo dia, pela posição na entrada.
3. Para cada despesa, nesta ordem, o primeiro teste que falhar é o motivo da recusa:
   1. valor zero ou negativo (RN-003)
   2. categoria fora da política (RN-004)
   3. fora do período (RN-005)
   4. igual a uma despesa anterior que passou pelos testes 3.1 a 3.3 (RN-006)
4. Marca os dias de viagem, olhando as hospedagens que passaram pelo passo 3 (RN-010).
5. Das que sobraram, recusa as acima de R$ 100,00 sem nota (RN-007).
6. As que sobraram usam o saldo do dia da sua categoria, na ordem do passo 2 (RN-008, RN-009, RN-010, RN-015).
7. Monta a saída na ordem da entrada e calcula os totais (RN-011).

## 9. Critérios de aceite

- [ ] Rodar o `exemplos/despesas-exemplo.json` dá exatamente a tabela 7.2 e o resumo.
- [ ] Cada linha da tabela 7.1 tem teste automatizado passando.
- [ ] Cada regra, da RN-001 à RN-015, tem pelo menos um teste com o ID no nome.
- [ ] Nenhum item sai com motivo ou justificativa vazios.
- [ ] Duas execuções da mesma entrada geram arquivos idênticos.
- [ ] Entrada inválida sai com código 2 e não cria arquivo.
- [ ] O comando `calcular --input ... --output ...` funciona seguindo só o README.

## 10. O que ficou em aberto

- Diárias (AMB-010): vêm da descrição (RN-015). Se a descrição for diferente do padrão, como "fim de semana no hotel", conta 1 diária. Pergunta para o RH: dá para ter um campo de diárias na entrada?
- Segunda noite do hotel (AMB-007): o hotel de 2 diárias em 14/07 só marca o dia 14 como viagem, não o 15. Deixei assim.
- Viagem sem hotel (AMB-007): bate-volta no mesmo dia não conta como viagem. No exemplo, d-003 ("Corrida aeroporto") e d-004 ("Corrida hotel") em 06/07 indicam viagem, mas não tem hospedagem nesse dia, então vale o limite normal. Avaliei usar palavras da descrição ("aeroporto", "hotel") para marcar viagem. O ganho no exemplo seria só R$ 20 (d-003 caberia no limite de 120), e a regra passaria a depender de como cada um escreve. Mantive como está. Pergunta para o RH: existe outro jeito oficial de indicar viagem?
- Sem nota acima de R$ 100 (AMB-006): também avaliei pagar até R$ 100 em vez de recusar tudo. No exemplo, o d-004 continuaria zerado (o d-003 já usa o limite do dia) e o d-013 passaria a receber R$ 100. Mantive a recusa total, porque a política diz que a nota é obrigatória.
- Duplicata de verdade (AMB-008): dois almoços iguais e reais no mesmo dia são tratados como duplicata. O colaborador precisa relançar com comprovante.
- Estorno (AMB-009): se o RH quiser que estorno desconte do reembolso, a RN-003 muda.
