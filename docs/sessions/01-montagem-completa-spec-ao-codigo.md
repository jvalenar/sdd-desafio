# Sessão 01 — Montagem completa: spec → plan → tasks → código

**Data:** 2026-11-20 · **Ferramenta:** Claude (app), agente com acesso a um clone do fork
**Formato:** registro escrito pelo agente ao fim da sessão, conforme a alternativa do
`FAQ.md` ("exporte as mensagens desta janela de contexto"). Não é o `/export` do
Claude Code; a conversa original está no histórico do app.

---

## Mensagens do usuário (literais)

**1.** Colou a estrutura que o fork precisa ter ao final:

```
seu-fork/
├── CLAUDE.md
├── README.md
├── specs/001-motor-reembolso/{spec,plan,tasks,DECISIONS}.md
├── src/
├── tests/
└── docs/{sessions/, RELATORIO.md}
```

**2.** O agente conferiu o fork e perguntou o que fazer. Respostas escolhidas:
- "O que você quer que eu faça?" → **Montar tudo** (spec, plan, tasks, código Python +
  testes, um commit por task, entregue como pacote para push).
- "Já recebeu o envelope?" → **Ainda não recebi**.

## O que o agente fez

1. Clonou `jvalenar/sdd-desafio`: estava idêntico ao original (último commit `bc3d841`, do autor do desafio).
2. Leu `DESAFIO.md`, `RUBRICA.md`, `FAQ.md`, os templates e o exemplo item por item.
3. Mapeou cada despesa do exemplo a uma ambiguidade antes de escrever a spec:
   d-001/002 → AMB-001/003 · d-003/004 → AMB-004 · d-005 → RN-004 · d-006/007 → AMB-008 ·
   d-008 → AMB-011 · d-009 → AMB-009 · d-010/013 → AMB-010/007 · d-011 → AMB-012 ·
   d-012 → AMB-015 · d-014 → AMB-013 e fronteira do período.
4. Commits, em ordem: estrutura (`418d501`) → spec v1 (`87f5889`) → plan (`70d2dfc`) →
   tasks (`99235da`) → CLAUDE.md/DECISIONS (`54b513d`) → T-001..T-014 (`fd1358d`..`ee92e24`)
   → hashes nas tasks (`bc1ab92`).
5. Erros encontrados no caminho (detalhes no `RELATORIO.md`, Discernimento):
   - literal "50%" no motor após T-010 → corrigido em `5175507`;
   - contradição na spec 4.2 sobre casas decimais de `valor_informado` → spec 1.1, D-001 (`a0cec9e`).
6. Verificação final: 123 testes passando; exemplo processado com total reembolsável
   R$ 585,43 de R$ 1.861,84, conforme tabela 7.2; README testado num ambiente limpo.

## Pendências deixadas para o usuário

- Revisar e assumir (ou mudar) as decisões AMB-001..AMB-016.
- Completar os trechos ✍️ PREENCHER do `RELATORIO.md`, incluindo um caso de Discernimento próprio.
- Exportar as próximas sessões (revisão, envelope) em arquivos `02-...`, `03-...`.
