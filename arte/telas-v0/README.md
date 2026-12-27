# Telas-conceito da V0

Como a V0 deve parecer: fazenda de dia, ataque à noite e os inimigos, com a interface de celular por cima. São **imagens de conceito**, não o jogo rodando.

- `gerar_telas.py`: monta as cenas no Blender, reaproveitando as peças de `../testes-visuais/`. Uso: `python gerar_telas.py [dia] [noite] [inimigos] [--amostras 40]`.
- `cenas/`: as imagens sem interface.
- `interface/`: a interface em HTML e a prancha do guia visual. Para gerar de novo, dentro da pasta: `npm i @fontsource-variable/baloo-2 playwright`, depois `node capturar.js telas.html ../../../docs/imagens dia replay manha` e `node capturar.js prancha.html ../../../docs/imagens prancha`.

As imagens finais ficam em `docs/imagens/` e são explicadas no [guia visual](../../docs/GUIA_VISUAL.md).
