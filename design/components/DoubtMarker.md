# DoubtMarker

Padrão "Para conferir": marca na folha tudo o que a IA reconheceu com pouca certeza, para o usuário revisar antes de seguir.

- Anel tracejado (4/3, 2 px) em `doubt` em volta do item: junta do esqueleto, contorno de uma parte recortada, boca gerada.
- Sempre junto de uma etiqueta de texto (`doubt` sobre `sheet`, borda `doubt`) com o nome do item e "Confira". Nunca só cor.
- Etiqueta demais tapa o desenho: com mais de 6 dúvidas no esqueleto, ou no celular, ficam só os anéis, e a etiqueta aparece na junta escolhida (o chip leva de uma em uma).
- No palco, um chip resume a contagem ("2 para conferir"); tocar nele leva ao próximo item.
- Some quando o usuário mexe no item ou toca "Está certo". O guia só avança quando não sobra nenhum, ou quando o usuário confirma tudo de uma vez.
- No esqueleto, as etiquetas ficam do lado de fora do corpo (à esquerda nas juntas da esquerda da tela) para não cobrir o desenho.
- O chip fica no app, não na folha: usa `warning`, que muda com o tema. `doubt` é só para o que está em cima da folha branca.
- Usa `doubt`, e não `danger`: não é erro, é pedido de revisão.
- Em **Gerar o meio**, marca o par de traços em que o app ficou na dúvida ("Confira", no meio do caminho entre os dois).
- Também marca o **ponto de giro** que o app colocou sozinho numa parte ("Ombro · Confira") e as áreas que o laço deixou em dúvida ao separar uma parte. Arrastar o ponto ou tocar "Está certo" confirma.
