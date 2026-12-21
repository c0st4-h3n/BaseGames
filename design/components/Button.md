# Button

Botão de ação: um primário (vermelho) por área, o resto secundário (contorno ink) ou fantasma (texto sublinhado).

- **primary** (`accent` + `on-accent`): a próxima ação do fluxo guiado ("Gerar intermediários", "Aplicar movimento"). No máximo um por painel/tela.
- **secondary** (borda `ink`): ações de apoio ("Exportar", "Prévia").
- **ghost**: ajuda e atalhos ("Ver exemplo").
- **danger** (`danger`, com ícone de lixeira e palavra): só destruição, sempre com confirmação. Nunca use o accent para destruir: o vermelho do Animô é convite, não alerta.
- **icon**: só-ícone, 44×44, `aria-label` obrigatório.
- **lg**: 52 px de altura, botão principal fixo no rodapé do celular.

Texto: verbo no infinitivo, sentence case, sem ponto. Altura mínima `size-touch`. Raio `radius-md`. Foco: anel `focus` 2px com 2px de respiro.
