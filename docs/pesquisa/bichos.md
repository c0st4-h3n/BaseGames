# Moradores de massinha: o que foi visto e o que ficou

**Escolhas e por quê**

- **Silhueta primeiro.** Na palestra da equipe de *Animal Crossing: New Horizons* no CEDEC 2020, os personagens novos começam pelo contorno. Aqui cada bicho tem uma peça que só ele tem, visível de cima a 43°: gorro (capivara), orelhas e bigode (tatu), crista (angola), rabo-arbusto e chapéu (tamanduá), rabo de anéis (quati), bico (arara e tucano), olhos no alto (sapo), braços compridos (preguiça), pintas (onça), casco (jabuti), orelhão e pernas (lobo).
- **Rosto que recebe.** Olho grande com o brilho em cima, sobrancelha caída para fora e canto da boca subindo. Focinho comprido esconde a boca de quem olha de cima; por isso tamanduá, quati e lobo sorriem pelos lados, e a boca aberta põe a língua para fora. No tatu, o bigode pula quando ele fala.
- **12 poses por segundo, chave em degrau.** É o "animar de dois em dois" do stop-motion. A pose fica parada; quem dá vida é antecipação, exagero e volta.
- **Um esqueleto para todos** (o do personagem mais mão direita, rabo em dois ossos, orelhas e a bancada do ofício). As animações são as mesmas funções com números de cada bicho: vivacidade, peso, tempo, passo, ginga. Sapo anda aos pulos; tatu vira bola no susto; jabuti recolhe o pescoço.
- **Um osso por vértice.** A massa não dobra: as peças se cruzam por dentro, e nenhuma pose abre fresta à vista.
- **Triângulo onde se olha.** Cabeça com densidade 1,35, pés 0,75 e pernas 0,7. A conversa chega perto do rosto.
- **O pé manda na velocidade.** O chão anda o mesmo tanto por pose enquanto o pé está apoiado; a velocidade sai da animação (`passada` em `moradores.json`), e não o contrário.

**Custo no celular**

- A Godot 4.8 deforma a malha na placa de vídeo, uma conta por superfície, e só quando o esqueleto muda. Com chave em degrau isso deve acontecer 12 vezes por segundo, não 60 (lido em `mesh_storage.cpp`, não medido).
- O custo cresce com vértices, não com ossos: os sete ossos a mais quase não pesam; triângulo demais pesa.
- O texto da Arm sobre a Godot põe a maior despesa em luz, sombra e pixel. Por isso cada malha tem um material só.

**Links**

- https://nintendosoup.com/?p=196954 e https://www.siliconera.com/?p=850169 (palestra do CEDEC 2020)
- https://github.com/godotengine/godot/blob/4.8-stable/servers/rendering/renderer_rd/storage_rd/mesh_storage.cpp
- https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html
- https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/optimizing-3d-scenes-in-godot-on-arm-gpus-part-2
- https://forum.unity.com/threads/3d-animation-on-twos-in-unity.707120/

**Não deu para confirmar**

- Medida pública do custo de 12 personagens com esqueleto no modo Mobile da Godot: não achei. Falta medir num celular de verdade.
- A página da Siliconera recusou a leitura direta; dela só vi o resumo da busca.
