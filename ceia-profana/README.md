# Ceia Profana

Protótipo de jogo em primeira pessoa, em português, com visual de fantasia sombria de 1999 a 2001: malhas facetadas, texturas pequenas e borradas, luz verde de um lado, luar violeta do outro e muita névoa.

A comida do reino se levantou da mesa. Fale com o Monge de Cera, junte três ingredientes (sal na cripta, caldo no pátio, vinho no pomar), jogue tudo no caldeirão e enfrente o Bispo Abissal na capela.

## Como jogar

| Ação | Teclado e mouse | Toque |
|---|---|---|
| Andar | WASD ou setas (as laterais giram) | polegar esquerdo |
| Olhar | mouse | polegar direito |
| Atacar | clique ou F | botão do garfo |
| Esquivar | Espaço ou botão direito | botão das setas |
| Correr | Shift | – |
| Interagir | E | botão do balão |
| Comer pão | R ou Q | botão do pão |
| Pausar | P ou Esc | Pausar |

O **Bestiário**, na capa, mostra cada personagem em retrato. Arraste para girar e use "Só a foto" para esconder os textos.

## Rodar no computador

Os arquivos precisam de um servidor local:

```bash
cd ceia-profana/web && python3 -m http.server 8000
```

Depois abra `http://localhost:8000`.

## Pastas

- `blender/`: scripts que modelam, pintam, animam e exportam tudo no Blender 4.5.
  - `kit.py` é a caixa de ferramentas e `mats.py` guarda os materiais.
  - Cada personagem tem o seu script. `mundo.py` faz o cenário; `ceu.py`, o céu, a lua, o vitral e a textura de detalhe.
  - `blend/` guarda os arquivos `.blend` prontos para abrir.
- `web/`: o jogo.
  - `engine.js` tem os shaders, a névoa e a tonalização.
  - `jogo.js` tem as regras, `som.js` o áudio sintetizado e `assets/` o que o Blender exportou.

## Gerar os modelos de novo

1. Instale `scipy` e `pillow` no Python do Blender.
2. Baixe as texturas listadas abaixo (1K, JPG) no ambientCG, uma pasta por textura, por exemplo `photos/Rust009/Rust009_1K-JPG_Color.jpg`.
3. Rode um script por vez:

```bash
ACG_DIR=/caminho/para/photos blender -b -P blender/chaleira.py
```

## Créditos

- Texturas de base: [ambientCG](https://ambientcg.com), licença CC0: Bark012, Bark014, Bricks113A, Fabric030, Grass004, Ground103, Leather030, Metal021, Metal064, PavingStones138, Rock051, Rock064, RoofingTiles003, Rust009, WoodFloor051.
- [three.js](https://threejs.org) r160 (MIT). Fontes Grenze e Grenze Gotisch (OFL), via Google Fonts.
- O estilo foi estudado em um carrossel de @darkfantasyvault no TikTok. Os personagens daqui são originais e nenhuma imagem do carrossel está no repositório.
