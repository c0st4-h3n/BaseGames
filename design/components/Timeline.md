# Timeline

Linha do tempo em trilhas (Corpo, Boca, Voz): células de quadro com três estados e blocos de boca vindos do lip sync.

- **Quadro-chave** (`keyframe` + `on-accent`): o usuário desenhou ou posou.
- **Gerado** (`frame-generated`, borda `frame-generated-line`): criado pela interpolação. Tocar em um gerado e editá-lo o promove a chave.
- **Vazio** (`surface`, borda `line`, número `ink-muted`).
- **Atual**: anel de 2 px em `ink` (não usa cor, para funcionar sobre os três estados).
- Números sempre `tabular-nums`; células de `size-frame-cell` (28 px) com 2 px de gap, raio `radius-xs`.
- Trilha Boca: blocos com a letra do formato (A, E, O, U, M, F, L, X); "repouso" em borda tracejada. Arrastar a borda de um bloco ajusta a duração.
- A legenda (Quadro-chave · Gerado · Vazio) aparece até o usuário ter feito 3 animações; depois some.
