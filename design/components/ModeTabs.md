# ModeTabs

Segmentado das quatro etapas do editor (Desenhar → Esqueleto → Rosto → Animar), no centro da barra superior.

- É o fio condutor do fluxo guiado: cada etapa troca o trilho de ferramentas, o painel direito e o cartão de guia.
- Etapas sempre nessa ordem e com esses nomes. Nunca mais de quatro.
- **Animar** só abre quando existe um esqueleto; **Rosto** está sempre aberta (sem uma boca separada, o guia ajuda a criar). Etapa fechada fica com `opacity-disabled`.
- Em **Desenhar** o personagem aparece como foi desenhado, mesmo que o quadro tenha pose, para o traço cair no lugar certo; ao tocar a animação, as poses aparecem.
- Ativa: `accent` + `on-accent`. Trilho: `surface` com borda `line`, raio `radius-lg`; aba interna `radius-md`.
- No celular vira a barra de etapas abaixo do topo, com rolagem horizontal se precisar.
