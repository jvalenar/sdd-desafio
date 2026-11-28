# Sessão 02 — Revisão do resultado: hospedagem com várias diárias

**Data:** 2026-11-20 · **Ferramenta:** Claude (app) · Mesma conversa da sessão 01, retomada.
**Formato:** registro escrito pelo agente (alternativa do `FAQ.md`).

## Mensagens do usuário (literais, resumidas só nos blocos de código colados)

1. "tem como eu executar ?" → agente passou os comandos (PowerShell e bash).
2. Erro `No module named reembolso` duas vezes: o terminal estava fora da pasta do
   projeto, depois numa pasta dupla criada pelo "Extrair tudo". Corrigido entrando na pasta certa.
3. "o desafio é criar um SDD. Ele já está pronto ou precisamos configurar outra coisa
   para ele funcionar?" → agente conferiu o GitHub: fork ainda sem os commits; listou o que falta.
4. "fiz a execução e deu esse resultado: 14 despesas · reembolsável R$ 585.43 de R$ 1861.84.
   Achei o valor muito baixo." (colou a política e d-003/d-004, apontando a viagem)
   → agente decompôs a glosa por item e mostrou que viagem em 06/07 renderia só +R$ 20,
   enquanto a decisão de 1 diária por hospedagem cortava R$ 230 de d-010.
5. "ele teve duas diarias no hotel, que deu 480 no caso ele tem 250 por diaria que ele
   poderia ter ate 500 caso fosse o valor de 250 uma diaria, mas duas deu 480 então ele
   recebe sim o 480" → **decisão do usuário**: ler as diárias da descrição.

## O que o agente fez (na ordem do desafio)

1. `f43e451` docs(spec): v1.2 — AMB-010 revista, nova RN-015, 7.1/7.2/RN-011 atualizados; D-002.
2. `6350819` docs(tasks): T-015.
3. Implementou e rodou a suíte: quebraram exatamente os 3 testes previstos no D-002.
4. `ab82ccf` feat(T-015): código + `tests/test_rn015_diarias_hospedagem.py` + ajuste dos 3 testes. 141 testes passando.
5. Resultado do exemplo: R$ 815,43 de R$ 1.861,84.

## Fica em aberto

- 15/07 (segunda noite do hotel) continua não sendo dia em viagem (spec §10). Sem impacto no exemplo.
