# Mudanças na spec

Toda mudança na spec depois da v1.0 (commit `87f5889`) entra aqui, da mais
recente para a mais antiga.

---

## D-004: política v4 — limites por centro de custo e moeda estrangeira (28/11/2026)

O que motivou: o envelope do Dia 2 (`exemplos/envelope/COMUNICADO-v4.md`),
aberto em 28/11 às 17:56. O RH trocou a política única por uma tabela por centro
de custo, num arquivo do financeiro, e passou a aceitar despesas em moeda
estrangeira com câmbio da data. O item C (aprovação manual) é opcional.

O que mudou na spec (1.2 para 2.0):

- Novas regras: RN-016 (tabela por centro de custo), RN-017 (moeda e conversão),
  RN-018 (categoria com limite 0 no centro de custo).
- Regras alteradas: RN-001 (arredonda o valor convertido), RN-002 e RN-004
  (categorias aceitas vêm da tabela do colaborador), RN-006 (moeda entra na
  duplicata), RN-007 (limiar do arquivo, comparado em reais), RN-008 (limites do
  arquivo), RN-010 (percentual do arquivo; a viagem cobre as noites da
  hospedagem), RN-015 (limite por diária do arquivo).
- Seções: 3 (moeda sai do fora de escopo; aprovação manual entra), 4.1 (campo
  `moeda`), 4.2 (`centro_custo_aplicado`, `moeda`, `taxa_cambio`,
  `data_cotacao`, observações `COTACAO_DE_DATA_ANTERIOR` e `LIMITE_DO_PADRAO`),
  4.3 (motivos `MOEDA_SEM_COTACAO` e `NAO_REEMBOLSAVEL_NO_CENTRO_CUSTO`), nova
  4.5 (arquivos de política e câmbio), 7.1 (22 casos novos), 7.2 refeita,
  novas 7.3 e 7.4, 8 (passos novos 0, 3.2 e 5), 9 e 10.
- Ambiguidades novas: AMB-017 a AMB-034.

Decisões que mais pesam no resultado:

- AMB-017: centro de custo sem a categoria usa o padrão (não proíbe).
- AMB-019: representação só existe para quem tem na tabela.
- AMB-020/021: limite 0 tem motivo próprio, vem antes da nota e o hotel ainda marca viagem.
- AMB-023: nota fiscal comparada em reais.
- AMB-024/025: sem cotação no dia, usa a anterior; moeda sem cotação recusa só o item.
- AMB-032: revi a AMB-007. A viagem passa a cobrir as noites da hospedagem.
  Eu tinha deixado isso em aberto na seção 10 da v1.2; o e-008 (R$ 95,00 em
  Londres, no dia seguinte ao check-in) tornou a incoerência concreta.
- AMB-034: item C fora de escopo.

Por quê: o comunicado é de vigência imediata e retroativa à competência atual
(AMB-031). A v3 deixa de existir no comportamento.

O que deve quebrar (previsto antes de mexer no código):

- `test_e2e_exemplo.py` inteiro: a colaboradora do exemplo é do
  `CC-ENG-PLATAFORMA`; d-001, d-002, d-010, d-013, d-014 e o resumo mudam
  (reembolsável de 815,43 para 351,43). Quebra esperada; a 7.2 foi refeita.
- `test_rn002_categoria.py`: importa a política v3 fixa no código, que deixa de existir.
- `test_rn012_justificativa.py`: a saída ganha `centro_custo_aplicado` e
  `politica` passa a ser `"v4"`.
- Os demais testes unitários usam um colaborador de centro de custo fora da
  tabela, ou seja, o padrão da v4, que tem os mesmos números da v3. Não devem
  quebrar. Se quebrarem, é sinal de que a mudança vazou para onde não devia.

Tasks afetadas: T-003 (política como dados), T-010 (viagem), T-011 (saída),
T-012 (CLI), T-013 (ponta a ponta). Novas tasks: T-016 a T-024.

Custo (medido ao fim, commits `b37fe16` a `5232bb4`):

- Código: 6 arquivos de `src/`, +332/−53. Um arquivo novo (`cambio.py`); `politica.py`
  reescrito (de constante para leitura de arquivo). No `motor.py` entraram dois
  passos novos (3.2 e 5) e mudaram a marcação de viagem e a chave de duplicata;
  a estrutura de um passo por regra ficou igual. `normalizacao.py` não mudou.
- Testes: 5 arquivos novos e 7 alterados, +645/−31. Total de 185 para 225.
- Docs: spec, DECISIONS, plan, tasks, README e CLAUDE.md, +643/−118.

Previsto × quebrado: previ 3 testes quebrando (e2e, rn002, rn012) e quebraram
esses 3 por comportamento. Quebrou também um que eu não previ:
`test_rn013_ordem.py`, por assinatura e não por regra (o motor passou a exigir a
política como parâmetro). O `conftest.py` mudou para carregar a v4 real. Os
outros 124 testes passaram sem nenhuma alteração, o que confirma que o padrão da
v4 é igual à v3 e que a mudança ficou contida.

O que a arquitetura absorveu de graça: a política já era um objeto passado por
parâmetro (plan §4), então a troca da v3 pela v4 foi trocar quem constrói o
objeto. O que resistiu: a "categoria por diária" era um texto só e virou um
conjunto vindo do arquivo; a viagem ignorava as diárias (AMB-032).

---

## D-003: reescrita do texto da spec (21/11/2026)

O que motivou: relendo a spec, achei o texto muito formal e carregado
(negrito em tudo, frases longas, formato repetitivo). Ficou difícil de ler e com
cara de documento gerado.

O que mudou: só a redação. Regras, IDs, números, tabelas e a ordem da seção 8
continuam iguais. Na seção 10 entraram duas decisões que eu tinha discutido na
conversa e ainda não estavam escritas:

- viagem em 06/07 (d-003 "Corrida aeroporto", d-004 "Corrida hotel"): avaliei
  marcar viagem por palavras da descrição e mantive a regra atual;
- AMB-006: avaliei pagar até R$ 100 sem nota e mantive a recusa total.

Pela regra 2 do desafio, isso precisava estar na spec e não só no chat.

O que quebrou: nada. Nenhum teste depende do texto da spec.

Tasks afetadas: nenhuma.

Custo: só o `spec.md` (e o `plan.md`, revisado no mesmo estilo).

---

## D-002: hospedagem passa a respeitar o número de diárias (20/11/2026)

O que motivou: rodei o exemplo e achei o total baixo (R$ 585,43 de R$ 1.861,84).
Conferindo item por item, o d-010 ("Hotel Rio - 2 diarias", R$ 480,00, com nota)
estava sendo pago em só R$ 250,00. A política diz R$ 250 por diária: com duas
diárias o limite é R$ 500,00, e R$ 480,00 cabe.

O que mudou:

- AMB-010 deixou de ser "cada lançamento é uma diária, a descrição é ignorada" e
  passou a ser "a quantidade de diárias vem da descrição; sem indicação, 1".
- Nova regra RN-015, com o jeito de ler a quantidade e de calcular o limite.
- RN-008: limite de hospedagem do dia = R$ 250,00 × diárias.
- Seção 3: a descrição passa a ser lida só nesse caso.
- Seção 4.2: nova observação `DIARIAS_LIDAS_DA_DESCRICAO`.
- Seções 7.1 e 7.2: casos novos; d-010 aprovado em R$ 480,00; total reembolsável
  R$ 815,43 e glosado R$ 1.046,41.
- Versão 1.1 para 1.2.

Por quê: a v1 cortava R$ 230,00 de uma despesa que está dentro da política. Não
vale a pena evitar ler a descrição se o preço é glosar errado.

O que quebrou: `test_rn008_hospedagem_com_varias_diarias_na_descricao_conta_uma`
(esperava 250,00) e, no ponta a ponta, o d-010 e o resumo. O d-013 ("3 noites",
R$ 690,00) não muda: continua recusado por falta de nota, que é checada antes do limite.

Tasks afetadas: nova T-015. Os testes da T-009 e da T-013 foram ajustados dentro da T-015.

Custo: 3 arquivos de `src/` (+46/−6), um arquivo de teste novo, 2 ajustados e o
README. Quebraram exatamente os 3 testes que eu tinha previsto acima.

---

## D-001: casas decimais do `valor_informado` (20/11/2026)

O que motivou: na conferência da saída do exemplo (T-013), o d-011 saía com
`valor_informado: 33.333`. A spec 4.2 dizia que todo valor monetário tinha no
máximo duas casas.

O que mudou: a frase da 4.2 passou a valer só para os valores calculados. O
`valor_informado` repete a entrada sem arredondar. Versão 1.0 para 1.1.

Por quê: a própria tabela da 4.2 já dizia que o `valor_informado` é "exatamente
como veio". As duas frases se contradiziam. Guardar o valor original é o que
permite conferir o arredondamento da RN-001.

O que quebrou: nada no código, que já fazia o que a tabela dizia. Só o texto estava errado.

Tasks afetadas: nenhuma.

Custo: 1 arquivo, 3 linhas.
