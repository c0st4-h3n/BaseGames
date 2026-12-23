# Véu de Cinzas — contratos entre módulos (M1)

MMORPG 3D original de fantasia sombria, para navegador (PC + celular), em PT-BR.
Three.js r188 em módulos ES puros, **sem build, sem bundler, sem minificar**. Todo texto visível ao jogador em português do Brasil.

## Regras para todos os agentes

- Edite **somente** os arquivos/pastas do seu módulo (tabela abaixo). Outros agentes trabalham em paralelo no mesmo diretório.
- Arquivos de fundação (`main.js`, `index.html`, `protocol.js`, `state.js`, `bus.js`, `assets.js`, `net/*`, `shared/data/*`, `shared/util.js`, `shared/questlogic.js`) são contrato. Se achar um bug neles, faça a correção mínima e **relate no relatório final**. Não mude ids, nomes de eventos nem assinaturas.
- Não faça `git add/commit/push`. Não instale dependências globais. Não rode `npm install` de pacotes novos sem necessidade.
- Imports: `import * as THREE from 'three'` e `three/addons/...` (import map em `index.html`). Se precisar de outro addon do three, copie de `node_modules/three/examples/jsm/` para `game/vendor/three/addons/` (mesma estrutura).
- Nada de rede externa em tempo de execução (o jogo roda num artifact com CSP: sem fetch/WebSocket externos, sem imagens remotas). Tudo é arquivo próprio do jogo, gerado por código ou `data:`/`blob:`.
- Áudio, fullscreen e pointer lock só a partir de um gesto do usuário. `alert/confirm/prompt` não funcionam: use UI própria.
- `localStorage` pode faltar/lançar: sempre `try/catch`.
- Desempenho é requisito: meta 60 fps em PC e 30+ fps em celular intermediário. Sem alocação por frame em caminhos quentes (reutilize vetores), pools para partículas/DOM, `InstancedMesh` para repetição, poucos draw calls (< 150), nada de luzes dinâmicas por entidade.
- Servidor de desenvolvimento: `node tools/serve.mjs 8080` (já deve estar rodando; se a porta não responder, suba em background). Jogo: `http://localhost:8080/index.html?autostart` (pula a tela inicial). `?fresh` ignora o save. `?touch` força modo celular. `?bots=N`.
- Verifique o seu trabalho **visualmente**: `node tools/shot.mjs <url> <saida.png> [--wait ms] [--mobile] [--landscape] [--click x,y] [--key KeyW:800] [--eval "js"] [--log]` e abra o PNG com a ferramenta Read. Guarde capturas em `/home/user/BaseGames/.shots/<seu-modulo>/`. O script sai com erro se a página lançar exceções — trate todas. `window.__game` (o `ctx`) fica exposto para `--eval`. O Chromium headless usa WebGL por software (lento): fps medido ali não vale; meça custo por contagem (draw calls, triângulos, `renderer.info`).
- Enquanto os outros módulos não ficam prontos, eles são stubs que não fazem nada (`ctx.vfx = {}`, etc.). **Sempre** chame APIs de outros módulos de forma defensiva (`ctx.vfx?.spawn?.(...)`, `ctx.world?.heightAt?.(x, z) ?? 0`) e trate asset ausente (`assets.get(name)` pode ser `null`: use um placeholder simples). A simulação provisória (`game/dev/stub-sim.js`) implementa só um subconjunto do protocolo; a real chega depois — programe pelo **protocolo**, não pelo stub.
- Relatório final (curto): o que foi feito, arquivos, API real exposta, o que falta/riscos, correções feitas em arquivos de fundação.

## Donos dos arquivos

| Módulo | Dono de |
|---|---|
| chars | `tools/blender/chars/**`, `game/assets/models/hero.glb` |
| monsters | `tools/blender/monsters/**`, `game/assets/models/mob_*.glb` |
| env | `tools/blender/env/**`, `game/assets/models/kit_hub.glb`, `kit_forest.glb` |
| sim | `game/src/shared/sim/**`, `tests/sim/**` (pode ajustar **números** de balanceamento em `shared/data/*`) |
| core | `game/src/client/core/**` |
| world | `game/src/client/world/**`, `game/src/shared/terrain.js`, `game/src/shared/data/decor.js` |
| ui | `game/src/client/ui/**`, `game/css/**` |
| audio | `game/src/client/audio/**` |
| vfx | `game/src/client/vfx/**` |

Cada módulo pode criar páginas de teste próprias em `game/dev/<modulo>-*.html`.

## Convenções

- Metros; plano XZ, Y para cima; centro da zona em (0,0). `rot` = yaw em radianos, 0 olha para +Z, direção = `(sin(rot), cos(rot))`. Modelos olham para +Z.
- Protocolo: `game/src/shared/protocol.js` (leia inteiro). Dados: `game/src/shared/data/*.js`.
- Fluxo de mensagem da simulação: `main.js` → `state.apply(msg)` → `bus.emit('s:' + msg.t, msg)`. Exceção: `S.ZONE` — `main.js` emite `zone:loading`, espera `world.loadZone()`, depois emite `s:zone` e `zone:ready`.
- Cada módulo cliente exporta `async init(ctx)` e `update(dt)` (dt em segundos); `core` também `render(dt)`; `world` também `async loadZone(zoneId)`. Ordem de init: ui, core, world, vfx, audio. Ordem por frame: core.update, world.update, vfx.update, audio.update, ui.update, core.render.

## `ctx` (contexto compartilhado)

`ctx.bus`, `ctx.state` (ver `client/state.js`), `ctx.assets` (ver `client/assets.js`), `ctx.net.send(msg)`, `ctx.canvas` (`#game`), `ctx.uiRoot` (`#ui-root`, `pointer-events:none`; os widgets da UI ligam `pointer-events:auto` em si), `ctx.params` (URLSearchParams).

### core preenche
- `ctx.renderer`, `ctx.scene`, `ctx.camera` (PerspectiveCamera).
- `ctx.entities`: `get(id)` → view ou `null`; `forEach(fn)`. View: `{ id, ent, obj (Object3D com origem nos pés), height (m), headPos(outVec3) (ponto acima da cabeça, mundo), centerPos(outVec3) (meio do corpo, mundo), bone(name) → Object3D|null (ex.: 'hand_r') }`.
- `ctx.input`: `setJoystick(x, y)` (−1..1; y+ = para frente em relação à câmera), `lookBy(dx, dy)` (gira a câmera, px), `zoomBy(delta)`.
- `ctx.actions`: `setTarget(id)`, `targetNearest()` (cicla inimigos próximos), `attack()` (ataca o alvo atual ou o inimigo mais próximo; corre até o alcance e liga o automático), `stopAttack()`, `useSkill(slot)` (aproxima se preciso e envia `C.SKILL`), `interact()` (NPC/portal mais próximo no alcance), `emote(name)`.
- `ctx.cam`: `shake(intensidade 0..1, ms)`, `yaw` (rad, leitura).
- `ctx.state.quality` resolvido (`'low'|'medium'|'high'`) e evento `quality:changed`.
- Emite: `target:changed {id}`, `npc:interact {id, npc}` (jogador clicou/tocou um NPC ao alcance, ou usou interact), `fx:step {id, x, z}` (passo de quem está perto; para som), `fx:swing {id, skill}` (momento do golpe na animação).
- Teclas do core: WASD/setas (mover), Tab (próximo alvo), mouse (arrastar = câmera, roda = zoom, clique = selecionar; clique no alvo já selecionado = atacar/interagir). O core ignora teclado quando um `<input>/<textarea>` está em foco, e ignora cliques no mundo quando `ctx.ui?.isOpen?.()` é verdadeiro.
- Desenha: entidades (herói modular com equipamento, monstros, NPCs), animações, interpolação de rede, sombras-blob, placas de nome/vida sobre entidades, marcadores de missão (`!` dourado = disponível, `?` dourado = pronta para entregar, `?` cinza = em andamento; use `npcQuestStatus` de `shared/questlogic.js`).

### world preenche `ctx.world`
- `zoneId`, `heightAt(x, z)` (zona atual), `collide(x, z, r)` → `{x, z}` corrigido (empurra para fora de sólidos e dos limites), `colliders` (array `{x,z,r}`), `minimap(zoneId)` → `HTMLCanvasElement` (mapa visto de cima, 512 px, norte = +Z para cima; `worldToMap(x,z)` → `[u,v]` em 0..1), `areaAt(x, z)` → área de `ZONES[...].areas` ou `null`.
- Emite `area:enter {id, name, mood}` quando o jogador muda de área nomeada.
- Dono de: terreno, céu, névoa, luzes, água, decoração instanciada, portais, chama do santuário, partículas de AMBIENTE (cinzas, vaga-lumes, névoa), vento na vegetação, clima por `mood`.
- `shared/terrain.js` → `heightAt(zoneId, x, z)` e `shared/data/decor.js` → `getColliders(zoneId)` são puros (sem THREE/DOM): a simulação também importa.

### vfx preenche `ctx.vfx`
- `spawn(name, {x, y, z, id?, dstId?, color?, scale?, ms?})` para uso avulso. Escuta sozinho: `s:cast`, `s:hit`, `s:tele`, `s:proj`, `s:die`, `s:levelup`, `s:buff`, `s:move`, `s:loot`, `s:xp`, `target:changed`, `fx:swing`.
- Dono de: efeitos de habilidades (um por skill em `classes.js` e por especial em `monsters.js`), impactos, rastros de arma, projéteis, avisos de área (telegraphs) no chão, anel de alvo sob o alvo selecionado, números de dano flutuantes, level-up, brilho de loot, morte/dissolução, tremor de câmera (`ctx.cam.shake`).

### audio preenche `ctx.audio`
- `sfx(name, {x, z, vol?, pitch?})` (posicional simples em relação ao jogador), `uiSound(name)`, `setVolumes()` (lê `state.settings.music/sfx`), `setMood(mood)`.
- Escuta sozinho: `game:start` (destrava o AudioContext), `zone:ready`, `area:enter`, `s:*` de combate, `fx:step`, `fx:swing`, `ui:sound {name}`, `settings:changed`.
- Música adaptativa por `mood` (`bastion`, `forest`, `boss`) + camada de combate; tudo sintetizado (WebAudio), sem arquivos.

### ui preenche `ctx.ui`
- `startScreen({save})` → `Promise<{name, cls:'knight', look, save}>` (tela de título + criação de personagem, ou "Continuar" se houver save). `toast(text, kind)`, `isOpen()` (há janela modal aberta).
- Emite `ui:sound {name}` (`click`, `open`, `close`, `equip`, `buy`, `sell`, `error`, `quest_accept`, `quest_done`, `potion`) e `settings:changed`.
- Teclas da UI: 1–5 (habilidades via `ctx.actions.useSkill`), Espaço (`attack`), F/E (`interact`), Q (poção de vida), I/B (inventário), J/L (missões), M (mapa), Enter (chat), Esc (fecha janela / limpa alvo).
- No celular (`state.isTouch`): joystick virtual à esquerda (`ctx.input.setJoystick`), botões de ataque/habilidades/poção/alvo/interagir à direita. O arrasto de câmera sobre o canvas é do core.

## Eventos do barramento (resumo)

`load:progress {p, label}` · `game:start {name, look, cls}` · `zone:loading {zone}` · `zone:ready {zone}` · `area:enter {id, name, mood}` · `quality:changed {quality}` · `settings:changed` · `target:changed {id}` · `npc:interact {id, npc}` · `fx:step` · `fx:swing` · `ui:sound {name}` · `s:<tipo>` para toda mensagem `S.*` do protocolo.
