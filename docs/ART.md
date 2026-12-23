# Véu de Cinzas — guia de arte e especificação de modelos (M1)

## Direção

Fantasia sombria **estilizada**: low-poly facetado, silhuetas fortes e exageradas (mãos, ombros e armas grandes; formas pontudas e tortas), leitura clara à distância e em tela de celular. Mundo escuro e enevoado, mas **nunca lamacento**: bases frias dessaturadas (azul-ardósia, verde-musgo escuro, cinza-pedra, madeira queimada) com **acentos luminosos** bem saturados — brasa laranja/âmbar (o Bastião, a Chama), ciano espectral (fogos-fátuos, runas, cogumelos), verde doentio (podridão), carmesim (estandartes, perigo). Cada modelo deve ter pelo menos um ponto de interesse de cor/brilho.

Qualidade esperada: nada de primitivas cruas. Chanfros, quebras de silhueta, assimetria, desgaste sugerido por cor. Cor de vértice com **gradiente e oclusão falsa** (mais escuro embaixo e em reentrâncias, mais claro em cima/bordas) e leve variação entre faces — isso é o que dá riqueza sem texturas.

## Técnica (obrigatório)

- Geração 100% por script Python com `bpy` (Blender 5.3 como módulo: `python3 script.py`). Scripts reproduzíveis em `tools/blender/<modulo>/`. Sem arquivos .blend no repositório.
- **Sem texturas, sem UV.** Só cor de vértice: atributo `Color` (domínio CORNER, BYTE_COLOR), ativo para render. Cores em sRGB como se vê.
- Exportação: `bpy.ops.export_scene.gltf(filepath=..., export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_apply=True, export_animations=True, export_animation_mode='ACTIONS' (ou NLA_TRACKS), export_skins=True, export_morph=False, export_materials='EXPORT')`. Draco/meshopt indisponíveis (ignore os avisos). Confira os parâmetros reais com `bpy.ops.export_scene.gltf.get_rna_type().properties`.
- No Blender: Z para cima, frente do modelo em **−Y** (vira +Z no glTF/three). 1 unidade = 1 m. Origem no chão, no centro dos pés/base.
- Sombreamento facetado (normais por face) como padrão; suave só onde ajuda (esferas de brilho, tecido).
- **Nomes de material são contrato** (o jogo troca pelos materiais dele por nome):
  - `mat_vc` — cor de vértice pura (a maioria).
  - `mat_skin`, `mat_hair`, `mat_primary`, `mat_secondary` — só no herói: pinte em tons de cinza claro (0.75–1.0, com oclusão); o jogo multiplica pela cor escolhida.
  - `mat_metal` — cor de vértice (metais).
  - `mat_glow` — emissivo sem iluminação (chamas, runas, olhos, janelas acesas). Cor de vértice = cor emitida.
- Orçamento: herói ≤ 2.200 triângulos (corpo) + 100–450 por peça de equipamento; monstro comum ≤ 1.500; elite ≤ 2.500; chefe ≤ 4.500; prop pequeno ≤ 150; prop médio ≤ 500; construção ≤ 1.200; `grass_tuft` ≤ 12. Arquivos: herói ≤ 600 KB, monstro ≤ 300 KB, kit ≤ 1,2 MB.
- Animações: ações nomeadas exatamente como abaixo, 30 fps, **sem deslocamento da raiz** (no lugar), poses amplas com antecipação e *follow-through* (squash & stretch por escala de ossos é bem-vindo). Loops devem fechar sem tranco. Até 4 influências por vértice. Exportar só ossos de deformação.
- Verificação visual obrigatória: `http://localhost:8080/dev/viewer.html?model=<nome>&anim=<anim>&t=<0..1>&yaw=..&pitch=..` (parâmetros no topo de `game/dev/viewer.html`) + `node tools/shot.mjs`. Olhe o modelo de vários ângulos e as animações em vários instantes; itere até ficar bonito. `--eval "window.__info"` lista animações, malhas, ossos, triângulos e bbox.

## hero.glb (jogador, bots e NPCs humanoides)

Humanoide heroico estilizado, 1,8 m, proporção levemente cartunesca (cabeça e mãos um pouco maiores, ombros largos, cintura marcada). Rosto simples e expressivo (olhos, sobrancelha, nariz sugerido).

- Esqueleto (nomes exatos): `root`, `hips`, `spine`, `chest`, `neck`, `head`, `shoulder_l/r`, `upper_arm_l/r`, `forearm_l/r`, `hand_l/r`, `thigh_l/r`, `shin_l/r`, `foot_l/r`, opcional `cape_1`, `cape_2`. A arma fica presa a `hand_r` (malha com peso 100% em `hand_r`, cabo na palma, lâmina apontando para a frente/para cima do punho).
- Malhas (todas skinned ao mesmo esqueleto; o jogo liga/desliga por nome):
  - `body` — cabeça, mãos (`mat_skin`), braços/pernas/botas/luvas (`mat_secondary`/`mat_vc`), sempre visível. Olhos em `mat_vc`.
  - `hair_1`, `hair_2`, `hair_3` (`mat_hair`) — curto bagunçado; longo preso/rabo; moicano/lateral raspada. (Estilo 0 = careca.)
  - Peitorais (cobrem tronco, ombros, cintura; exatamente um visível): `chest_cloth` (túnica de recruta com brasão; `mat_primary`+`mat_secondary`), `chest_leather` (gibão com tiras; `mat_primary` + couro `mat_vc`), `chest_iron` (placas + ombreiras; `mat_metal` + `mat_primary`), `chest_knight` (armadura pesada ornamentada, ombreiras grandes, tabardo/capa curta; `mat_metal` escuro + `mat_primary` + detalhes `mat_glow` âmbar).
  - Elmos (zero ou um visível; com elmo o jogo esconde o cabelo): `helm_leather` (capuz), `helm_iron` (elmo aberto com nasal), `helm_knight` (elmo fechado com chifres e fenda de visor em `mat_glow`).
  - Armas (zero ou uma visível): `sword_rusty` (curta, lascada), `sword_iron` (reta, guarda simples), `axe_bone` (machado de ossos e couro), `sword_knight` (longa, guarda larga, pomo com gema), `greatsword_ember` (montante largo com veio de brasa `mat_glow` laranja), `blade_morvak` (lendária: lâmina escura de raízes petrificadas com núcleo `mat_glow` ciano-esverdeado).
- Animações (nome → duração aprox. → descrição):
  - `idle` 2,4 s loop — respiração, peso alternando, arma baixa.
  - `walk` 1,0 s loop; `run` 0,6 s loop — corrida inclinada e enérgica, braços e arma balançando.
  - `attack1` 0,6 s — corte diagonal; impacto em **0,28 s**.
  - `attack2` 0,7 s — arco horizontal largo girando o tronco; impacto em **0,30 s**.
  - `charge` 0,5 s — pose de investida, corpo inclinado com a arma à frente; termina em golpe.
  - `whirl` 1,2 s — três giros completos com a arma estendida (giro no osso `hips`, não em `root`).
  - `cast` 0,8 s — bate o pé, ergue a arma e brada.
  - `execute` 1,0 s — salto e golpe vertical esmagador; impacto em **0,55 s**; recuperação pesada.
  - `hit` 0,3 s — recuo curto.
  - `death` 1,3 s — cai de joelhos e tomba; mantém a última pose.
  - `sit` 1,0 s (entra e segura), `wave` 1,6 s, `cheer` 1,6 s, `talk` 2,0 s loop (gestos leves; para NPCs).

## Monstros (`mob_<id>.glb`) — ver `game/src/shared/data/monsters.js` (altura/raio)

Cada um com esqueleto próprio e animações: `idle` (loop), `walk` (loop), `attack` (impacto no instante = `attack.windup`), `hit`, `death` (segura última pose; ~1,2 s); elite/chefe também `special` (e `special2`, `cast`, `enrage` no chefe). Olhos sempre em `mat_glow`.

- `mob_dummy` — espantalho de treino: estaca, saco de palha com elmo amassado e escudo rachado, flechas cravadas. `idle` (balanço leve), `hit` (chacoalha).
- `mob_wolf` — lobo esguio de pelo eriçado em placas angulares, cinza-azulado, costas escuras, olhos âmbar. `run` extra (loop 0,5 s).
- `mob_spider` — aranha grande (corpo ~1,6 m), abdômen bulboso roxo-escuro com marcas verde-veneno em `mat_glow`, 8 pernas pontudas articuladas, muitos olhos vermelhos. Andar com pernas alternadas.
- `mob_skeleton` — esqueleto de vigia com restos de armadura enferrujada, elmo quebrado, espada denteada e meio escudo; olhos ciano. Postura curvada.
- `mob_wisp` — fogo-fátuo: núcleo `mat_glow` ciano dentro de uma lanterna/caveira rachada flutuante com farrapos de pano pendurados e fragmentos orbitando; flutua (bob no `idle`), 1,6 m do chão ao topo. `attack` = pulso para a frente.
- `mob_treant` — ent apodrecido (4 m): tronco torto com face oca, braços-galho longos, fungos e pústulas verde-doentias em `mat_glow`, ombros com cogumelos. `special` 1,5 s = ergue os dois braços e esmaga o chão (impacto no fim).
- `mob_morvak` — **chefe** (6,5 m): colosso de raízes e pedra com uma **cavidade no peito** onde bate um coração `mat_glow` (ciano-esverdeado), galhadas enormes como coroa, um braço-clava de raízes e um braço de garras, musgo e ruínas incrustadas, olhos ardendo. Assimétrico e imponente. `special` 1,7 s (esmagar com os dois braços), `special2` 1,3 s (varrida horizontal com o braço-clava), `cast` 1,4 s (crava as garras no chão / invoca), `enrage` 1,5 s (rugido, peito aberto), `death` 2,5 s (desmorona).

## Kits de cenário

Cada prop é **filho direto da raiz da cena**, uma única malha (pode ter vários materiais) com o **nome exato**, origem no chão no centro da base, em escala real. Partes emissivas podem ficar numa malha filha chamada `<nome>__glow` (`mat_glow`). Sem animação. Dentro do .glb, deixe os props todos na origem.

### `kit_hub.glb` — Bastião de Cinzalva (pedra escura, madeira queimada, telhas ardósia, estandartes carmesim, luz âmbar)
`wall_segment` (8 m larg. × 7 alt. × 2 esp., ameias; encaixa lado a lado), `wall_tower` (torre redonda r 3,5 × 13 m, telhado cônico, seteiras acesas), `gate_arch` (portão: vão de 9 m × 7 m, torres laterais, grade erguida, estandartes), `house_a`, `house_b` (casas góticas enxaimel ~7×6×8 m, telhado íngreme, janelas acesas `__glow`), `house_tall` (3 andares, torta, ~6×6×12 m), `forge` (ferraria aberta ~8×6 m: bigorna, fornalha com brasa `__glow`, chaminé, telheiro), `apothecary` (botica ~6×5 m: tenda/casinha com prateleiras de frascos `__glow` ciano/roxo, caldeirão), `market_stall` (banca com toldo listrado), `shrine_brazier` (santuário: plataforma de pedra em degraus r 3,2 m com grande braseiro de ferro no centro; brasas `__glow`; a chama em si é partícula do jogo), `statue_knight` (estátua de cavaleiro de 5 m apoiado na espada), `lamp_post` (poste de ferro com lanterna `__glow`), `banner_pole` (mastro 6 m com estandarte rasgado carmesim), `crate`, `barrel`, `cart`, `well`, `bench`, `weapon_rack`, `hay_bale`, `fence_iron` (4 m), `portal_arch` (arco de pedra rúnica de 5 m com runas `__glow` ciano; o véu do portal é efeito do jogo), `flagstone` (laje grande irregular r ~2 m, 5 cm de altura, para compor o piso da praça).

### `kit_forest.glb` — Bosque dos Sussurros (troncos quase pretos, musgo, névoa, brilhos ciano/verde)
`tree_dead_a`, `tree_dead_b`, `tree_dead_c` (árvores mortas retorcidas 7–10 m, galhos como garras), `tree_pine_a`, `tree_pine_b` (pinheiros escuros em camadas 9–13 m), `tree_twisted` (árvore enorme e torta, 13 m, copa rala com folhagem verde-escura e musgo pendente), `tree_stump`, `log_fallen` (5 m), `rock_a`, `rock_b`, `rock_c` (0,8–3 m, facetadas, musgo em cima), `rock_spire` (5 m), `bush_a`, `bush_b`, `fern`, `grass_tuft` (≤ 12 tris, 0,5 m), `reed` (junco do charco, ≤ 20 tris), `mushroom_glow_a`, `mushroom_glow_b` (cogumelos com chapéu `__glow` ciano), `root_arch` (raízes em arco, 6 m de vão), `gravestone_a`, `gravestone_b`, `gravestone_c`, `grave_cross`, `crypt` (mausoléu ~5×6×5 m, porta entreaberta com luz `__glow`), `ruin_pillar`, `ruin_pillar_broken`, `ruin_arch`, `ruin_wall` (6 m), `fence_broken` (4 m), `web_cluster` (teias entre estacas/galhos, fios finos brancos), `cocoon`, `bone_pile`, `lantern_post` (lanterna pendurada `__glow` âmbar), `tent`, `campfire` (toras + pedras, brasa `__glow`), `signpost`, `throne_roots` (pano de fundo da arena do chefe: trono/árvore morta colossal de 15 m com raízes abertas), `root_spike` (espinho de raiz de 6 m, para cercar a arena).
