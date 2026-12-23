# Véu de Cinzas — direção de arte v2: PESADELO LÚCIDO (preto, ouro e sangue)

O dono do projeto jogou o M1 (rodou fluido no celular) e achou a estética **fraca**: fantasia medieval genérica, casinhas e pinheiros, personagens com cara de boneco. Ele quer **dreamcore + dark fantasy**, na vertente **pesadelo lúcido**, com paleta **preto, ouro e sangue**. Esta v2 substitui a direção de `docs/ART.md` em TUDO que é visual; as regras técnicas de ART.md (glTF, cor de vértice, nomes de material, origem, escala, eixos, animação sem deslocamento da raiz) continuam valendo. `docs/CONTRACTS.md` continua valendo.

## O sentimento

Um sonho ruim do qual não se acorda — belo, solene e errado. Não é terror sangrento nem "halloween": é **sacro, silencioso e impossível**. Catedral sem deus sob um sol negro. Escala absurda (coisas colossais ao fundo), rostos ausentes, mãos demais, olhos onde não deveriam estar, arquitetura que não obedece à gravidade, simetria ritual quebrada por um detalhe torto. O jogador deve parar e olhar.

Motivos recorrentes (use e repita — é o que dá identidade):
- **Sem rosto**: máscaras lisas de porcelana, elmos sem fenda, capuzes vazios, um buraco onde ficaria a face.
- **Mãos**: mãos colossais de pedra saindo do chão, dedos longos, mãos em prece, criaturas feitas de mãos.
- **Olhos**: o olho no céu, olhos dourados em obeliscos e paredes, lágrimas de sangue.
- **Halos e coroas**: aros de ouro, auréolas partidas, coroas de lâminas/espinhos flutuando atrás da cabeça.
- **O sol negro**: eclipse com coroa de ouro; discos negros com aro dourado.
- **Arquitetura impossível**: escadas para lugar nenhum, portas soltas de pé no vazio, arcos e torres flutuando ou de cabeça para baixo, correntes descendo do céu.
- **Velas e sangue**: milhares de velas, panos carmesim, flores vermelhas (lírio-aranha), água vermelho-escura.

## Paleta (rígida)

- **Preto** domina: obsidiana, carvão, azul-quase-preto, pedra negra com leve brilho. 60–70% da imagem.
- **Ouro velho** é a luz e o sagrado: filigranas, halos, velas, a Chama, olhos, runas, luz de janela. Do âmbar escuro ao ouro-branco. É o `mat_glow` principal e o metal principal.
- **Sangue** é o perigo e a vida: carmesim profundo a vermelho vivo — estandartes, flores, água, lua, corações, ataques inimigos, lágrimas.
- **Branco-osso / porcelana** só como acento de forma (máscaras, estátuas, árvores-osso, pele pálida).
- **Proibido**: verde, ciano, azul saturado, roxo, laranja de desenho animado, marrom de madeira alegre. Nada de "cogumelo neon". Qualquer cor fora de preto/ouro/sangue/osso precisa estar quase totalmente dessaturada.
- Valores: como o jogo tem névoa escura e pós-processamento que esmaga os pretos, as bases NÃO podem ser preto puro na cor de vértice — trabalhe pedra/tecido em cinzas-carvão 0.10–0.30 com gradiente, e deixe ouro/sangue/osso saltarem. Silhueta legível sempre (borda mais clara, contraluz dourada).

## Estilo de forma

Low-poly facetado continua (desempenho), mas **elegante e anguloso**, não fofo: proporções alongadas (góticas), pontas, lâminas, arcos ogivais altos, verticais exageradas. Menos "caixote", mais catedral, relicário e escultura. Personagens esguios e altos, cabeça pequena, ombros e mãos marcados — figura de ilustração dark fantasy, não boneco.

## Personagens (`hero.glb` + `gear_mage.glb` + `gear_assassin.glb`)

O **esqueleto atual de hero.glb fica EXATAMENTE como está** (mesmos ossos, mesmas posições de repouso) — é o que permite trabalhar em paralelo e manter as animações. Muda a malha.

- **Corpo**: mais esguio e adulto; cabeça menor; rosto quase sem traços — olhos fundos em sombra ou apenas sugeridos (nada de sobrancelha de desenho). Pele pálida funciona com as cores de `LOOK_SKIN`. Cabelos mais longos/dramáticos.
- **3 classes, silhuetas inconfundíveis** (ids = campo `visual`/id em `game/src/shared/data/items.js`):
  - **Cavaleiro Oco** (`knight`, em `hero.glb`): placas negras com filigrana de ouro, tecidos carmesim. Armas `sword_rusty`, `sword_iron`, `sword_knight`, `greatsword_ember` (veio de sangue `mat_glow`), `blade_morvak`; elmos `helm_leather` (capuz de penitente), `helm_iron` (elmo liso SEM ROSTO), `helm_knight` (elmo com halo de lâminas douradas flutuando atrás); peitorais `chest_cloth`, `chest_iron`, `chest_knight`. (Saem `axe_bone` e `chest_leather`.)
  - **Arauto do Eclipse** (`mage`, em `gear_mage.glb`): mantos longos até o chão, mangas largas, capuz fundo, joias de ouro. Cajados (mão direita, altos, 1,9–2,2 m) `staff_ash`, `staff_bone` (falanges em prece), `staff_gold` (olho dourado `mat_glow`), `staff_eye` (disco de eclipse negro com aro de ouro `mat_glow`), `staff_morvak` (coração vermelho `mat_glow` pulsante numa gaiola de espinhos); cabeças `hood_cloth`, `circlet_thorn`, `crown_halo` (auréola partida flutuando atrás da cabeça, `mat_glow`); corpos `robe_novice`, `robe_cult`, `robe_gold`.
  - **Lâmina do Silêncio** (`assassin`, em `gear_assassin.glb`): justo ao corpo, faixas, capa curta rasgada, fivelas de ouro, forro carmesim. Armas são PARES de adagas (uma malha com as duas: uma pesada em `hand_r`, outra em `hand_l`) `dagger_rust`, `dagger_iron`, `dagger_fang`, `dagger_gold`, `dagger_morvak`; cabeças `mask_cloth` (véu de luto), `mask_porcelain` (máscara lisa rachada, sem olhos), `mask_gold` (rosto dourado com lágrima de sangue `mat_glow`); corpos `garb_rags`, `garb_leather`, `garb_shadow`.
- Os arquivos `gear_*.glb` contêm o MESMO armature (mesmos nomes de ossos e repouso) e só malhas de equipamento skinned; sem animações. O jogo religa as malhas ao esqueleto do herói pelos nomes dos ossos.
- Cores tingíveis continuam (`mat_primary`/`mat_secondary`/`mat_skin`/`mat_hair`), mas a maior parte de cada peça deve ser `mat_vc` preto/ouro para a paleta se impor; o tingimento entra em panos e detalhes. Ouro = `mat_metal` com cor de vértice dourada (o jogo dá brilho especular a `mat_metal`).
- **Animações novas em `hero.glb`** (além das 15 atuais, que ficam; melhore-as se quiser): mago — `cast_bolt` 0,5 s (impacto 0,30), `cast_big` 0,8 s (0,45), `blink` 0,4 s, `nova` 0,9 s (crava o cajado; 0,60), `ward` 0,7 s, `channel` 1,8 s (ergue o cajado, corpo flutuando levemente; pulsos em 1,1/1,6/2,1 s — segure a pose), `idle_mage` loop (cajado apoiado), `run_mage` loop; assassino — `stab1` 0,4 s (0,16), `stab2` 0,4 s (0,16; outra mão), `twin` 0,55 s (0,18 e 0,36), `shadowstep` 0,5 s (some agachando → golpe pelas costas), `throw` 0,6 s (0,25; leque com as duas mãos), `vanish` 0,5 s, `flurry` 1,1 s (seis cortes; último maior), `idle_assassin` loop (agachado, pronto), `run_assassin` loop (corrida baixa, braços para trás).

## Monstros (ids/arquivos iguais; visual e nome novos — ver `monsters.js`)

Todos em preto/osso/ouro com o ponto de luz em sangue ou ouro. Esqueletos e animações atuais podem ser reaproveitados se servirem.
- `mob_dummy` **Efígie de Treino**: manequim crucificado de pano negro com máscara de porcelana rachada e aro dourado.
- `mob_wolf` **Cão Sem Olhos**: galgo esquelético negro, sem olhos, focinheira/máscara de ouro, costelas à mostra com brilho de sangue por dentro.
- `mob_spider` **Tecelã de Dedos**: "aranha" cujas pernas são dedos humanos longos e pálidos; o corpo é uma máscara de porcelana virada para cima; fios dourados.
- `mob_skeleton` **Armadura Vazia**: armadura negra-dourada sem ninguém dentro, sem cabeça, com um halo flutuando onde ficaria a cabeça; espada longa.
- `mob_wisp` **Olho Chorão**: grande olho flutuante de íris dourada dentro de um aro de ouro com espinhos, chorando sangue (`mat_glow`), panos pendentes.
- `mob_treant` **O Suplicante** (elite, 4 m): figura ajoelhada/curvada feita de dezenas de braços e mãos em prece, coroa de espinhos dourada, um vão negro no lugar do rosto.
- `mob_morvak` **Morvak, o Colosso Oco** (chefe, 6,5 m): colosso de pedra negra e ouro com um **buraco perfeitamente redondo atravessando a cabeça** (vê-se o céu por ele), halo de lâminas girando atrás, peito aberto com o coração de sangue `mat_glow`, vários braços (um em clava, outros em gesto de bênção), correntes partidas. Solene e aterrador.

## Cenário (kits: mesmos NOMES de props, formas novas + props novos)

Os nomes existentes de `kit_hub.glb`/`kit_forest.glb` continuam (o layout em `decor.js` os usa), mas cada prop é redesenhado:
- **Hub = santuário-catedral em ruínas sob o sol negro.** `house_*` viram capelas/relicários negros altos e estreitos com vitrais dourados acesos; `wall_segment`/`wall_tower`/`gate_arch` = muralha de catedral negra com arcobotantes, pináculos e estátuas sem rosto; `forge` = forja-altar; `apothecary` = relicário de frascos de sangue e velas; `shrine_brazier` = mãos colossais de pedra em concha segurando a Chama (dourada-branca); `statue_knight` = estátua velada sem rosto; `lamp_post` = candelabro de ferro com velas; `banner_pole` = estandarte carmesim com o sol negro; `well` = poço de onde sobe luz dourada; `portal_arch` = arco com aro de eclipse (runas de ouro); demais props no mesmo espírito.
- **Bosque = jardim morto do pesadelo.** `tree_dead_*` = árvores brancas como osso com galhos de falanges; `tree_pine_*` = ciprestes/agulhas negras altíssimas e finas; `tree_twisted` = árvore colossal cujo tronco é um torso com braços erguidos; `mushroom_glow_*` → tufos de **velas acesas** (ouro) em vez de cogumelos; `bush_*`/`fern` = arbustos de espinhos negros e samambaia cinza; `rock_*` = lascas de obsidiana; `grass_tuft`/`reed` = lâminas escuras; `crypt`, lápides e ruínas = brancas-osso com ouro; `web_cluster` = fios dourados; `cocoon` = casulo pálido com mão saindo; `lantern_post` = gaiola pendurada com vela; `throne_roots` = trono colossal de mãos e espinhos sob um aro de eclipse; `root_spike` = dedo/espinho de pedra de 6 m; `campfire`, `tent`, `signpost` sóbrios.
- **Props novos (nomes exatos; o módulo world vai posicioná-los):**
  - `kit_hub`: `hand_colossal` (mão de pedra de 12 m saindo do chão, dedos entreabertos), `stair_floating` (lance de escada solto, 6 m), `door_lone` (porta dourada de pé sozinha, entreaberta com luz `__glow`), `eye_obelisk` (obelisco de 6 m com olho dourado `__glow`), `statue_weeping` (estátua velada de 6 m chorando sangue `__glow`), `candle_field` (tapete de dezenas de velas, r 1,5 m), `chain_censer` (corrente de 14 m com incensário aceso na ponta de baixo; origem no chão sob o incensário, que fica a 2,5 m), `ruin_floating` (pedaço de arco/torre para flutuar no céu, ~8 m, origem no centro), `spire_black` (pináculo de catedral de 28 m para o horizonte), `mirror_tall` (espelho ogival de 4 m com moldura dourada; vidro `__glow` pálido).
  - `kit_forest`: `hand_ground_a`, `hand_ground_b` (mãos de pedra de 2–4 m brotando do chão), `flower_blood` (lírio-aranha vermelho, ≤ 40 tris, para instanciar aos milhares; pétalas `__glow` opcional), `face_buried` (rosto/máscara colossal semienterrado, 8 m, um olho aberto dourado `__glow`), `cage_hanging` (gaiola em poste torto com vela), `thorn_coil` (rolo de espinhos negros, 3 m), `rock_floating` (lasca de obsidiana para flutuar, 2–4 m, origem no centro), `ribcage_giant` (caixa torácica colossal formando túnel/arco de 8 m), `eye_stalk` (haste com olho dourado `__glow`, 2 m), `monolith_gold` (monólito negro de 5 m com veio de ouro `__glow`).
- Orçamentos de ART.md valem; os kits podem ir até 1,6 MB cada.

## Céu, luz e pós-processamento (world + core)

- **Céu**: vazio negro-carmesim. Um **sol negro em eclipse** enorme com coroa de ouro; uma **lua de sangue**; e **o Olho** — um olho colossal que se abre devagar entre as nuvens e **acompanha o jogador** (sutil, de arrepiar). Ruínas e escadas flutuando ao longe (`ruin_floating`, `stair_floating`, `rock_floating`), torres invertidas penduradas no céu, correntes descendo das nuvens, silhuetas de mãos/estátuas colossais no horizonte, chuva lenta de cinza/pétalas vermelhas. Estrelas que às vezes piscam em uníssono.
- **Luz**: fria e quase monocromática no ambiente; ouro quente em poças ao redor de velas/Chama; névoa negra-avermelhada. Bosque: névoa de sangue rasteira, fachos de luz do eclipse. Arena do chefe: o sol negro diretamente acima, tudo em vermelho e ouro.
- **Pós (core)**: vinheta forte, granulação de filme sutil, leve aberração cromática nas bordas, gradação que esmaga os pretos e preserva ouro e vermelho, bloom nos `mat_glow` (também no celular em `medium` — o aparelho do dono rodou fluido). Um "respirar" lento da imagem (escala/vinheta pulsando muito de leve) para o clima de sonho. Tudo desligável por qualidade.
- **Materiais (core, em `assets.js`)**: sair do Lambert chapado — contraluz/rim light dourado sutil nos personagens e monstros, especular estilizado em `mat_metal` (ouro que brilha), sombreamento em faixas suaves. Barato (um shader compartilhado).

## Interface e som

- **UI**: preto, ouro e sangue. Fundo preto quase opaco, **linhas finas de ouro**, ornamentos geométricos sacros (halos, losangos, olhos, raios de eclipse), serifada elegante nos títulos; vida = sangue, vigor = ouro pálido/osso; nada de azul. Tela de título refeita: sol negro, o Olho, mãos colossais. Animações lentas e solenes.
- **VFX**: ouro (sagrado/jogador), sangue (inimigo/dano), preto (vazio/sombra), branco-osso (impacto). Sem ciano/verde.
- **Áudio**: mais onírico e inquietante — caixinha de música desafinada, coro sussurrado, sinos distantes, drones graves, reverberação enorme; silêncio usado como instrumento.
