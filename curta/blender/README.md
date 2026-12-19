# O ovo preto em Blender (caminho B)

Teste de estilo "Gibi 3D com luz de cinema", em Cycles. Usa os mesmos personagens, cores e posições de `film.html`.

- `ovo_lib.py`: biblioteca da cena.
  - Malhas: rounded box, cápsula, esfera parcial com UV.
  - Materiais: pele com subsurface, tecido com sheen, vidro.
  - Traço de nanquim por casco invertido (Solidify), que só aparece para raios de câmera.
  - Rosto em textura gerada por numpy (boca, rubor, curativo, sardas).
  - Personagens com poses e expressões, multidão aleatória, pets (dragão e Breu), ovo, praça com cenografia.
  - Céu com retícula, luzes, câmera e compositor (glow e vinheta).
- `frames.py`: monta e renderiza um quadro-chave.
- `fonts/`: Bangers e Nunito Black (licença OFL).

```
blender -b -P frames.py -- lendario preview saida.png   # 40% e 24 amostras, para testar
blender -b -P frames.py -- breu_mao final saida.png     # 1080×1920 e 112 amostras
blender -b -P frames.py -- praca final saida.png
```

Testado com Blender 4.2.5 LTS (binário oficial), Cycles em CPU, com denoise OIDN.
