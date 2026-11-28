# Mudanças na spec

Toda mudança na spec depois da v1.0 (commit `87f5889`) entra aqui, da mais
recente para a mais antiga.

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
