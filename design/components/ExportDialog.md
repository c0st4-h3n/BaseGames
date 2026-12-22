# ExportDialog

Dialog para transformar a animação em vídeo ou GIF, tudo no tablet, sem internet.

- **Formato** (Segmented alto): Vídeo MP4 ("para a galeria e redes") ou GIF ("repete sozinho, sem som"). Se o aparelho não tiver codificador de vídeo, o MP4 aparece desabilitado com o motivo.
- **Tamanho** (Segmented): o tamanho do projeto e a metade. O GIF sai no máximo com 960 px de largura (arquivo menor).
- Durante a exportação, o ProgressBar substitui os campos e "Exportar" vira "Cancelar". No fim, as ações viram **Salvar na galeria** (`primary`) e **Compartilhar**.
- O personagem original e o onion skin nunca entram no arquivo; a folha sai com o fundo `sheet` do tema claro.
- **Com voz** (Fase 6): o MP4 diz "com a voz"; o GIF continua "sem som". Se o aparelho não grava som no vídeo, o diálogo avisa antes de exportar.
