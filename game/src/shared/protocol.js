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
  JOIN: 'join',           // {name, look:Look, cls:'knight'|'mage'|'assassin', save:SaveData|null}  com save válido, vale save.cls (save antigo sem cls = knight)
  POS: 'pos',             // {x, z, rot, moving:bool}  ~10 Hz; o movimento do próprio jogador é do cliente (sim valida velocidade/limites)
  TARGET: 'target',       // {id}  alvo selecionado (0 limpa)
  ATTACK: 'attack',       // {id}  liga o ataque automático no alvo (também define alvo)
  STOP: 'stop',           // {}    desliga o ataque automático
  SKILL: 'skill',         // {slot:1..5, rot?}  usa habilidade no alvo atual (ou em área/si mesmo). rot (opcional) = direção do blink ou do arco/cone sem alvo; sem ele vale o rot do último POS
  USE: 'use',             // {uid}  usa consumível do inventário
  EQUIP: 'equip',         // {uid}
  UNEQUIP: 'unequip',     // {slot:'weapon'|'helm'|'chest'}
  BUY: 'buy',             // {npc:npcId, item:itemId, qty}  item já resolvido por resolveItem (a referência '@weapon2' também é aceita)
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
  HIT: 'hit',             // {src, dst, skill:skillId, dmg, crit:bool, kind:'phys'|'magic'|'poison'|'bleed'|'heal'|'miss', hp, abs?}  hp = vida de dst depois; dmg já descontado do escudo; abs = quanto o escudo absorveu (dmg 0 com abs > 0 = golpe todo absorvido, não é erro)
  TELEGRAPH: 'tele',      // {src, skill, shape:'circle'|'cone'|'line', x, z, rot, r, angle, w, ms, friendly?}  aviso de ataque em área; friendly:true = área de um JOGADOR (Coroa de Espinhos, Eclipse), não fere jogadores
  PROJECTILE: 'proj',     // {src, dst, skill, ms}  projétil viajando de src até dst em ms
  MOVE: 'move',           // {id, x, z, rot, ms, kind:'dash'|'teleport'|'knock', skill?}  movimento forçado (vale também para o próprio jogador). skill = habilidade que causou (charge, shadowstep, veil_step); 'teleport' SEM skill = correção de posição
  DIE: 'die',             // {id, killer}
  BUFF: 'buff',           // {id, buff:buffId, ms, shield?}   ms=0 remove (expirou, quebrou ou acabou o escudo); shield = pontos que o escudo absorve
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
  ERR: 'err',             // {code, text}  ex.: 'range','mana','cd','dead','gold','bag','class','level','target','blocked'  (texto pronto em PT-BR)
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
export const LOOK_SKIN = [0xe6d2c4, 0xc9a58c, 0x9a705a, 0x6a4a3c, 0xd9d6d2, 0xa9a39c];
export const LOOK_HAIR = [0x16141a, 0x3a2a26, 0x6b4a34, 0xb89a62, 0xe2ddd6, 0x7a1a22, 0x8a8790, 0x4a1016];
export const LOOK_DYE = [0x8a1420, 0x5a0d16, 0xb0202a, 0x2a2a30, 0x9a7a2e, 0x3c3a42, 0xc9a84a, 0xd8d2c6, 0x15151a, 0x6a5a48];
export const HAIR_STYLES = 4; // 0 = careca, 1..3 = meshes hair_1..hair_3
