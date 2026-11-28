# Relatório: Desafio SDD

João Vitor Valença Araujo · https://github.com/jvalenar/sdd-desafio · novembro de 2026

Onde está escrito "[preencher]" é um ponto que ainda vou completar. O envelope do
Dia 2 ainda não chegou.

---

## Delegação

Sobre o histórico, vou direto ao ponto: a primeira versão de tudo (spec, plan, tasks, código
e testes) foi gerada pelo Claude numa sessão só, a partir de um pedido meu para
montar o repositório completo. Isso aparece no `git log`: de `87f5889` (spec v1)
até `bc1ab92` (hashes nas tasks) são uns dez minutos de commits.

Meu trabalho veio depois: rodar o sistema, olhar o resultado e questionar as
decisões que não faziam sentido para mim.

| Atividade | Quem fez | Observação |
|---|---|---|
| Achar as ambiguidades | Claude | 16, na seção 6 da spec |
| Decidir as ambiguidades | Claude propôs, eu revisei | mudei a AMB-010 (D-002); questionei a AMB-006 e a AMB-007 e mantive (D-003) |
| Escrever a spec | Claude | `87f5889`, depois revisada por mim |
| Arquitetura | Claude | `70d2dfc` |
| Código e testes | Claude, uma task por commit | `fd1358d` a `bc1ab92` |
| Correção da hospedagem | eu decidi, Claude implementou | `f43e451`, `6350819`, `ab82ccf` |
| Envelope | [preencher] | |

Onde deleguei e me arrependi: em pedir tudo de uma vez. Com spec, código e testes
saindo juntos, a primeira versão parecia pronta, mas tinha uma decisão errada (a
da hospedagem) com teste passando. Eu só peguei porque fui conferir o resultado.
Se tivesse revisado a spec antes de deixar escrever o código, teria pegado mais
cedo e sem precisar refazer teste.

Onde não deleguei e deveria ter delegado: [preencher]

Subagentes, skills, MCP ou hooks: não usei. Foi uma conversa no app do Claude,
com ele trabalhando num clone do meu fork.

---

## Descrição

Escolhi a regra da hospedagem, porque foi a que mais mudou.

O que o RH escreveu:

```
Hospedagem tem limite de R$ 250 por diária.
```

Primeira versão na spec (`87f5889`, AMB-010):

```
Decisão: cada lançamento de hospedagem é uma diária na sua data; a descrição é
ignorada. d-010 é reembolsado em R$ 250,00.
Justificativa: interpretar texto livre não é verificável nem reproduzível; a regra
incentiva lançar uma despesa por diária.
```

Versão final (`f43e451`, AMB-010 e RN-015; texto revisado em `15697fe`):

```
Decisão: a quantidade sai da descrição, como está na RN-015. Sem indicação, conta 1.
d-010 fica com limite de 500 e é paga inteira.
Por quê: o limite é por diária, não por lançamento. Duas noites a R$ 240 estão
dentro da política e não podem ser cortadas só porque vieram numa nota só.
```

O que estava ambíguo: a política limita por diária, mas a entrada não diz quantas
diárias cada lançamento tem. Essa informação só aparece no texto livre ("Hotel Rio -
2 diarias", "Airbnb 3 noites").

Como percebi: rodei o exemplo e o total de R$ 585,43 de R$ 1.861,84 me pareceu
baixo. Fui item por item contra a política e vi o d-010, R$ 480 por duas noites,
sendo pago em R$ 250. Pela política, cabia até R$ 500.

Também questionei duas outras decisões e resolvi manter, depois de ver o impacto.
Isso está registrado na seção 10 da spec (D-003):

- O d-004 (R$ 100,01 sem nota) é recusado por um centavo. Pensei em arredondar
  para 100 ou em pagar até R$ 100 sem nota. Desisti: mesmo dispensando a nota,
  ele receberia zero, porque o d-003 do mesmo dia já usa todo o limite de
  transporte (R$ 80). E "obrigatória acima de R$ 100" não deixa margem.
- As corridas de 06/07 ("aeroporto", "hotel") indicam viagem, mas não tem hotel
  nesse dia. Marcar viagem por palavra da descrição renderia só R$ 20 no exemplo e
  deixaria a regra dependendo de como cada um escreve.

---

## Discernimento

### Caso 1: hospedagem cortada sem motivo (eu peguei)

O que o Claude propôs: na spec v1 (`87f5889`), contar cada hospedagem como uma
diária e ignorar a descrição. Com isso o d-010 ("2 diarias", R$ 480, com nota) era
pago em R$ 250.

Por que estava errado: a política limita por diária. Duas diárias dão até R$ 500,
e R$ 240 por noite está dentro. O sistema cortava R$ 230 de uma despesa correta.

Como detectei: pelo resultado, não pelos testes. Os testes passavam, e um deles
(`test_rn008_hospedagem_com_varias_diarias_na_descricao_conta_uma`) testava
justamente a decisão errada. Foi rodar o exemplo, achar o total baixo e comparar as
despesas com a política.

O que fiz: mudei pela spec, como o desafio pede. Primeiro a spec 1.2, com a
RN-015 nova e a AMB-010 revista (`f43e451`); depois o D-002 e a task T-015
(`6350819`); por último o código (`ab82ccf`). O total do exemplo foi para R$ 815,43.

Evidência: `docs/sessions/02-revisao-hospedagem-diarias.md`.

O que aprendi: teste passando não quer dizer regra certa. Se quem escreve a regra
e o teste é o mesmo agente, o teste só confirma o que ele já tinha decidido.

### Caso 2: contradição dentro da spec (o Claude pegou)

A spec v1 dizia que todo valor monetário tinha no máximo duas casas e, na mesma
tabela, que o `valor_informado` repete a entrada. O d-011 vem com 33,333, então as
duas frases não podiam valer juntas. Quem achou foi o próprio Claude, ao conferir a
saída do exemplo (T-013). Corrigido só no texto, na spec 1.1 (D-001, `a0cec9e`).

### Caso 3: número da política escrito no meio do código (o Claude pegou)

Na T-010 (`fb02d58`), o texto da justificativa tinha "ampliado em 50%" escrito
direto no `motor.py`, contra a regra do `CLAUDE.md` de que número da política só
fica em `politica.py`. Se o fator mudasse, o cálculo mudaria e o texto continuaria
dizendo 50%. Corrigido em `5175507`, em commit separado.

Padrão que notei: [preencher]

---

## Diligência

O que dá para verificar no histórico: os testes rodaram antes de cada commit de
task, e nenhum foi feito com teste falhando. O exemplo foi conferido contra a
tabela 7.2 da spec, e o README foi testado instalando do zero.

O que eu fiz: rodei o exemplo no meu computador (Windows, PowerShell) seguindo o
README. Travei duas vezes com `No module named reembolso`, porque estava fora da
pasta e depois numa pasta dupla criada pelo "Extrair tudo". Isso virou uma nota no
README. Depois olhei o `resultado.json` e comparei com a política, e foi assim que
achei o caso da hospedagem. [preencher: o que mais eu li, se li os diffs, se rodei os testes]

O que aceitei sem verificar direito: a primeira versão inteira da spec. Ela só foi
questionada depois que o código já existia, e por isso a correção da hospedagem
teve que mexer em spec, task, código e teste em vez de só na spec.

Sobre os testes: foram escritos pelo mesmo agente que escreveu o código, que é o
risco que o desafio aponta. O que ajuda um pouco é que a tabela 7.2 da spec, usada
no teste ponta a ponta, foi escrita antes do código (`87f5889` vem antes de
`fd1358d`). Mas o caso da hospedagem mostra que isso não basta: a tabela tinha o
mesmo erro da regra. [preencher: se conferi a tabela 7.2 na mão]

---

## O envelope

[preencher no Dia 2]

Quantos arquivos mexi na mão:
Quanto tempo levou:
Tamanho da mudança (`git diff <antes> HEAD --stat`):
O que a estrutura já suportava:
O que deu trabalho:
Ordem em que fiz:
O que eu teria feito diferente na spec se soubesse da mudança:

---

## Fechamento

Para que tamanho de projeto isso vale a pena: [preencher]

Para qual não vale: [preencher]

O que eu faria diferente: dividir em sessões menores. Primeiro só a spec, revisada
por mim; depois plan e tasks; depois o código, fase por fase, exportando cada
sessão. Gerar tudo de uma vez deixou a revisão para o final, quando já tinha
código e teste em cima de uma decisão errada.

O que mais me incomodou sobre trabalhar com IA: [preencher]
