// Protocolo cliente <-> simulação. A MESMA simulação roda num Web Worker (offline/artifact)
// ou num servidor Node com WebSocket. Todas as mensagens são objetos JSON simples com campo `t`.
//
// Convenções:
//  - Unidades: metros. Plano XZ, Y para cima. Centro da zona em (0,0).
//  - rot: yaw em radianos; 0 olha para +Z; direção = (sin(rot), cos(rot)).
//  - Tempo: milissegundos do relógio da simulação (sim.time).
//  - ids de entidade: inteiros > 0. 0/null = nenhum.

/** Cliente -> Simulação */
export const C = {
  JOIN: 'join',           // {name, look:Look, save:SaveData|null}
  POS: 'pos',             // {x, z, rot, moving:bool}  ~10 Hz; o movimento do próprio jogador é do cliente (sim valida velocidade/limites)
  TARGET: 'target',       // {id}  alvo selecionado (0 limpa)
  ATTACK: 'attack',       // {id}  liga o ataque automático no alvo (também define alvo)
  STOP: 'stop',           // {}    desliga o ataque automático
  SKILL: 'skill',         // {slot:1..5}  usa habilidade no alvo atual (ou em área/si mesmo, conforme a skill)
  USE: 'use',             // {uid}  usa consumível do inventário
  EQUIP: 'equip',         // {uid}
  UNEQUIP: 'unequip',     // {slot:'weapon'|'helm'|'chest'}
  BUY: 'buy',             // {npc:npcId, item:itemId, qty}
  SELL: 'sell',           // {uid, qty}
  QUEST_ACCEPT: 'qaccept',   // {id}
  QUEST_TURNIN: 'qturnin',   // {id}
  QUEST_ABANDON: 'qabandon', // {id}
  TRAVEL: 'travel',       // {portal:portalId}  jogador encostou num portal
  RESPAWN: 'respawn',     // {}  renasce no santuário do bastião
  CHAT: 'chat',           // {text}
  EMOTE: 'emote',         // {name:'wave'|'cheer'|'sit'}
};

/** Simulação -> Cliente */
export const S = {
  WELCOME: 'welcome',     // {id, time, self:SelfState}   logo depois vem ZONE
  ZONE: 'zone',           // {zone:zoneId, x, z, rot, ents:EntFull[]}  entrou/trocou de zona (lista completa da zona)
  ENTER: 'enter',         // {e:EntFull}   entidade apareceu (spawn, jogador chegou)
  LEAVE: 'leave',         // {id}          entidade sumiu (despawn do cadáver, jogador saiu)
  SNAP: 'snap',           // {time, a:number[]}  a = [id,x,z,rot,flags, id,x,z,rot,flags, ...] só de quem se moveu/mudou; ~10 Hz
                          //   flags: bit0 = movendo, bit1 = em combate
  HP: 'hp',               // {id, hp, maxHp}      (regeneração, cura fora de HIT, etc.)
  CAST: 'cast',           // {src, skill:skillId, dst:id|0, x, z, ms}  começou ação (dispara animação/VFX/SFX). ms = duração do preparo
  HIT: 'hit',             // {src, dst, skill:skillId, dmg, crit:bool, kind:'phys'|'magic'|'poison'|'heal'|'miss', hp}  hp = vida de dst depois
  TELEGRAPH: 'tele',      // {src, skill, shape:'circle'|'cone'|'line', x, z, rot, r, angle, w, ms}  aviso de ataque em área
  PROJECTILE: 'proj',     // {src, dst, skill, ms}  projétil viajando de src até dst em ms
  MOVE: 'move',           // {id, x, z, rot, ms, kind:'dash'|'teleport'|'knock'}  movimento forçado (vale também para o próprio jogador)
  DIE: 'die',             // {id, killer}
  BUFF: 'buff',           // {id, buff:buffId, ms}   ms=0 remove
  LEVELUP: 'levelup',     // {id, level}  (visível a todos da zona)
  LOOK: 'look',           // {id, look:Look}  aparência/equipamento mudou
  EMOTE: 'emote',         // {id, name}
  CHAT: 'chat',           // {ch:'say'|'world'|'system', id, name, text}
  // --- só para o próprio jogador ---
  SELF: 'self',           // {patch:Partial<SelfState>}  mescla raso em state.self (campos inteiros são substituídos)
  CD: 'cd',               // {slot, ms}  recarga iniciada para o slot (0 = recarga global de ms)
  XP: 'xp',               // {amount, from:id}
  LOOT: 'loot',           // {from:id, gold, items:[{item:itemId, qty}]}
  QUEST: 'quest',         // {id, kind:'accepted'|'progress'|'ready'|'done'|'abandoned', text}
  ERR: 'err',             // {code, text}  ex.: 'range','mana','cd','dead','gold','bag'  (texto pronto em PT-BR)
  SAVE: 'save',           // {data:SaveData}  o cliente grava em localStorage
};

export const FLAG_MOVING = 1;
export const FLAG_COMBAT = 2;

/**
 * @typedef {Object} Look aparência de humanoide (jogador, bot, NPC)
 * @property {number} skin  índice em LOOK_SKIN
 * @property {number} hair  índice em LOOK_HAIR (cor)
 * @property {number} hairStyle 0..3 (0 = careca)
 * @property {number} primary  índice em LOOK_DYE (cor principal da roupa)
 * @property {number} secondary índice em LOOK_DYE
 * @property {{weapon:string|null, helm:string|null, chest:string|null}} gear  ids VISUAIS (campo `visual` do item)
 *
 * @typedef {Object} EntFull
 * @property {number} id
 * @property {'player'|'mob'|'npc'} kind
 * @property {string} name
 * @property {number} x @property {number} z @property {number} rot
 * @property {number} hp @property {number} maxHp @property {number} level
 * @property {boolean} dead
 * @property {string} [def]   mob: id em MONSTERS; npc: id em NPCS
 * @property {Look} [look]    player (e bots): aparência
 * @property {string} [cls]   player: id da classe
 * @property {boolean} [bot]  player controlado por IA
 * @property {number} [flags]
 *
 * @typedef {Object} InvItem
 * @property {number} uid  id único da pilha no inventário
 * @property {string} item id em ITEMS
 * @property {number} qty
 *
 * @typedef {Object} SelfState estado privado do jogador
 * @property {string} name @property {string} cls @property {Look} look
 * @property {number} level @property {number} xp @property {number} xpNext
 * @property {number} hp @property {number} maxHp @property {number} mp @property {number} maxMp
 * @property {number} atk @property {number} def @property {number} crit  (crit em 0..1)
 * @property {number} speed  m/s
 * @property {number} gold
 * @property {InvItem[]} inv   (máx. BAG_SIZE pilhas)
 * @property {{weapon:InvItem|null, helm:InvItem|null, chest:InvItem|null}} equip
 * @property {Object<string,{state:'active'|'ready'|'done', prog:number[]}>} quests  por id de missão; prog[i] = progresso do objetivo i
 * @property {boolean} dead
 * @property {boolean} auto  ataque automático ligado
 *
 * @typedef {Object} SaveData
 * @property {number} v @property {string} name @property {string} cls @property {Look} look
 * @property {number} level @property {number} xp @property {number} gold
 * @property {{item:string, qty:number}[]} inv
 * @property {{weapon:string|null, helm:string|null, chest:string|null}} equip  (ids de ITEMS)
 * @property {Object} quests
 */

export const BAG_SIZE = 30;
export const SNAP_HZ = 10;
export const TICK_HZ = 20;
export const POS_HZ = 10;
export const INTERACT_RANGE = 4.5;
export const SAVE_VERSION = 1;

// Paletas de aparência (hex). Índices usados em Look.
export const LOOK_SKIN = [0xe8c4a0, 0xc99873, 0x9a6b4a, 0x6b4630, 0xb9c4c9, 0x8fa39a];
export const LOOK_HAIR = [0x1c1a1f, 0x4a3223, 0x8a5a2b, 0xc9b27a, 0xd8d8e0, 0x7a2430, 0x2f4a6b, 0x4b2d6b];
export const LOOK_DYE = [0x7a1f2b, 0x243b63, 0x2f5d44, 0x5a2d73, 0x8a5a1c, 0x3a3f4b, 0x1f6b6b, 0xa8a9b0, 0x1b1c22, 0x8c3d12];
export const HAIR_STYLES = 4; // 0 = careca, 1..3 = meshes hair_1..hair_3
