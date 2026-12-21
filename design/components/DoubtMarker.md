# DoubtMarker

Padrão "Para conferir": marca na folha tudo o que a IA reconheceu com pouca certeza, para o usuário revisar antes de seguir.

- Anel tracejado (4/3, 2 px) em `doubt` em volta do item: junta do esqueleto, contorno de uma parte recortada, boca gerada.
- Sempre junto de uma etiqueta de texto (`doubt` sobre `sheet`, borda `doubt`) com o nome do item e "Confira". Nunca só cor.
- No palco, um chip resume a contagem ("2 para conferir"); tocar nele leva ao próximo item.
- Some quando o usuário mexe no item ou toca "Está certo". O guia só avança quando não sobra nenhum, ou quando o usuário confirma tudo de uma vez.
- Usa `doubt`, e não `danger`: não é erro, é pedido de revisão.
- Também marca o **ponto de giro** que o app colocou sozinho numa parte ("Ombro · Confira") e as áreas que o laço deixou em dúvida ao separar uma parte. Arrastar o ponto ou tocar "Está certo" confirma.
