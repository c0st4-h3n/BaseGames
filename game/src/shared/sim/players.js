// Jogadores humanos: conexão, comandos do protocolo, movimento validado, zonas, morte/renascimento e regeneração.
import { C, S, INTERACT_RANGE } from '../protocol.js';
import { ITEMS, SELL_RATIO, resolveItem } from '../data/items.js';
import { NPCS } from '../data/npcs.js';
import { ZONES, START_ZONE } from '../data/zones.js';
import { HP_REGEN_OOC, MP_REGEN } from '../data/classes.js';
import { dist } from '../util.js';
import { addEnt, emit, fire, own, pub, r2, rand, removeEnt, zoneOf } from './world.js';
import { addGold, addItem, createPlayer, err, equipUid, findUid, flushSelf, mark, saveData, selfState, sys, tell, unequip, wantSave } from './character.js';
import { hostile, setAuto, tickAuto, tickEffects, useItem, useSkill, forceMove, clearBuffs, buffMul } from './combat.js';
import { abandonQuest, acceptQuest, questsChanged, turnInQuest } from './quests.js';

const NPC_SLACK = 1.5, SAVE_EVERY = 20000;
export const EMOTES = ['wave', 'cheer', 'sit'];

export function nearNpc(W, p, npcId) {
  const Z = p.zone && zoneOf(W, p), n = Z && Z.npcs.get(npcId);
  return !!n && dist(n.x, n.z, p.x, p.z) <= INTERACT_RANGE + NPC_SLACK;
}

/** Coloca/move o jogador para uma zona (portal, renascimento, entrada). */
export function enterZone(W, p, zoneId, x, z, rot) {
  if (p.zone) { const old = zoneOf(W, p); clearBuffs(W, p); removeEnt(W, old, p); }
  const Z = W.zones[zoneId], q = Z.nav.collide(x, z, 0.5);
  p.x = q.x; p.z = q.z; p.rot = rot; p.moving = false; p.sitting = false; p.target = 0; p.combatUntil = 0;
  p.nextAtk = 0; p.busyUntil = 0; p.lockUntil = W.time + 1500; p.lockFrom = null; p.moveBudget = 6; p.lastPos = W.time; p.protectUntil = W.time + 4000; p.arrivedAt = W.time;
  if (p.auto) setAuto(p, false);
  addEnt(W, Z, p); // avisa quem já estava lá e só então entra na lista
  if (p.send) {
    flushSelf(p);
    p.send({ t: S.ZONE, zone: zoneId, x: r2(p.x), z: r2(p.z), rot: r2(p.rot), ents: [...Z.ents.values()].map((e) => pub(W, e)) });
    for (const e of Z.ents.values()) {
      for (const b of e.buffs) if (b.until > W.time) p.send({ t: S.BUFF, id: e.id, buff: b.id, ms: Math.round(b.until - W.time) });
      if (e.sitting) p.send({ t: S.EMOTE, id: e.id, name: 'sit' });
    }
  }
  fire(W, 'enter', p, Z);
}

export function travel(W, p, portalId) {
  if (p.dead) return err(p, 'dead', 'Você está morto.');
  const po = zoneOf(W, p).def.portals.find((q) => q.id === portalId);
  if (!po) return err(p, 'portal', 'Portal desconhecido.');
  if (dist(p.x, p.z, po.x, po.z) > po.r + 3) return err(p, 'range', 'Chegue mais perto do portal.');
  enterZone(W, p, po.to, po.tx + (p.bot ? rand(W, -2.5, 2.5) : 0), po.tz, po.trot); wantSave(W, p); return null;
}
export function respawn(W, p) {
  if (!p.dead) return;
  p.dead = false; p.hp = p.maxHp; p.mp = p.maxMp; mark(p, 'dead', 'hp', 'mp');
  const z = ZONES[START_ZONE];
  enterZone(W, p, z.id, z.spawn.x + (p.bot ? rand(W, -4, 4) : 0), z.spawn.z + (p.bot ? rand(W, -3, 1) : 0), z.spawn.rot);
}
export function doEmote(W, p, name) {
  p.sitting = name === 'sit'; emit(zoneOf(W, p), { t: S.EMOTE, id: p.id, name }); fire(W, 'emote', p, name);
}
export function sendChat(W, p, ch, text) {
  const msg = { t: S.CHAT, ch, id: p.id, name: p.name, text };
  if (ch === 'world') { for (const Z of Object.values(W.zones)) emit(Z, msg); } else emit(zoneOf(W, p), msg);
  fire(W, 'chat', p, ch, text);
}

export function tickPlayer(W, Z, p) {
  if (p.buffs.length || p.dots.length) tickEffects(W, Z, p);
  if (p.dead) return;
  if (!p.bot && p.moving && W.time - p.lastPos > 700) p.moving = false; // cliente calou
  tickAuto(W, p);
  if (W.time >= p.regenAt) {
    p.regenAt = W.time + 500;
    if (p.combatUntil < W.time && p.hp < p.maxHp) {
      p.hp = Math.min(p.maxHp, p.hp + Math.max(1, Math.round(p.maxHp * HP_REGEN_OOC * (p.sitting ? 0.75 : 0.5))));
      emit(Z, { t: S.HP, id: p.id, hp: p.hp, maxHp: p.maxHp });
    }
    if (p.mp < p.maxMp) { const o = Math.floor(p.mp); p.mp = Math.min(p.maxMp, p.mp + p.maxMp * MP_REGEN * 0.5 * (p.combatUntil < W.time ? 2 : 1)); if (Math.floor(p.mp) !== o) mark(p, 'mp'); }
  }
}
export function flushPlayer(W, p) {
  if (!p.send) return;
  if (p.saveAt && W.time >= p.saveAt) { p.saveAt = W.time + SAVE_EVERY; tell(p, { t: S.SAVE, data: saveData(p) }); }
  flushSelf(p);
}

// ---------------------------------------------------------------- conexão
export function connect(W, send) {
  let p = null, closed = false;
  return {
    get id() { return p ? p.id : 0; },
    close() {
      if (closed) return; closed = true;
      if (!p) return;
      p.send = null; removeEnt(W, zoneOf(W, p), p); W.players.delete(p.id); fire(W, 'leave', p); p.gone = true; p.dead = true;
    },
    receive(m) {
      if (closed || !m || typeof m !== 'object' || typeof m.t !== 'string') return;
      if (!p) { if (m.t === C.JOIN) p = join(W, m, send); return; }
      const h = own(HANDLERS, m.t); if (h) h(W, p, m);
      if (p) flushSelf(p);
    },
  };
}
function join(W, m, send) {
  const save = m.save && typeof m.save === 'object' ? m.save : null;
  const p = createPlayer(W, { name: m.name ?? save?.name, look: m.look ?? save?.look, cls: m.cls, save, send });
  W.players.set(p.id, p); p.dirty.clear();
  send({ t: S.WELCOME, id: p.id, time: Math.round(W.time), self: selfState(p) });
  const z = ZONES[START_ZONE];
  enterZone(W, p, z.id, z.spawn.x, z.spawn.z, z.spawn.rot);
  sys(p, save ? `A Chama reconhece você, ${p.name}. Bem-vindo de volta a Cinzalva.` : `Bem-vindo a Cinzalva, ${p.name}. A Capitã Ysolde procura voluntários na praça.`);
  wantSave(W, p, 500); fire(W, 'join', p); return p;
}

const HANDLERS = {
  [C.POS]: onPos,
  [C.TARGET](W, p, m) { p.target = validId(W, p, m.id); if (!p.target || !hostile(zoneOf(W, p).ents.get(p.target))) setAuto(p, false); },
  [C.ATTACK](W, p, m) {
    if (p.dead) return err(p, 'dead', 'Você está morto.');
    const id = validId(W, p, m.id), t = id && zoneOf(W, p).ents.get(id);
    if (!hostile(t)) return err(p, 'target', 'Alvo inválido.');
    p.target = id; setAuto(p, true); tickAuto(W, p);
  },
  [C.STOP](W, p) { setAuto(p, false); },
  [C.SKILL](W, p, m) { useSkill(W, p, m.slot, m.rot); },
  [C.USE](W, p, m) { useItem(W, p, findUid(p, m.uid)); questsChanged(W, p); },
  [C.EQUIP](W, p, m) { if (p.dead) return err(p, 'dead', 'Você está morto.'); equipUid(W, p, m.uid); },
  [C.UNEQUIP](W, p, m) { if (p.dead) return err(p, 'dead', 'Você está morto.'); unequip(W, p, m.slot); },
  [C.BUY]: onBuy, [C.SELL]: onSell,
  [C.QUEST_ACCEPT](W, p, m) { if (p.dead) return err(p, 'dead', 'Você está morto.'); acceptQuest(W, p, m.id); },
  [C.QUEST_TURNIN](W, p, m) { if (p.dead) return err(p, 'dead', 'Você está morto.'); turnInQuest(W, p, m.id); },
  [C.QUEST_ABANDON](W, p, m) { abandonQuest(W, p, m.id); },
  [C.TRAVEL](W, p, m) { if (W.time - p.arrivedAt > 1000) travel(W, p, m.portal); },
  [C.RESPAWN](W, p) { respawn(W, p); },
  [C.CHAT]: onChat,
  [C.EMOTE](W, p, m) { if (!p.dead && EMOTES.includes(m.name)) doEmote(W, p, m.name); },
};
const validId = (W, p, id) => (Number.isInteger(id) && id > 0 && zoneOf(W, p).ents.has(id) ? id : 0);

/** Movimento é do cliente; aqui há um orçamento de distância (velocidade × tempo, com folga). */
function onPos(W, p, m) {
  const { x, z, rot } = m;
  if (p.dead || !Number.isFinite(x) || !Number.isFinite(z) || !Number.isFinite(rot)) return;
  const Z = zoneOf(W, p), q = Z.nav.clampBounds(x, z), nx = q.x, nz = q.z, d = dist(p.x, p.z, nx, nz), sp = p.speed * buffMul(p, 'speedMul');
  p.moveBudget = Math.min(sp * 1.6 + 2, p.moveBudget + sp * 1.25 * (W.time - p.lastPos) / 1000);
  p.lastPos = W.time;
  const f = p.lockFrom; // logo após um movimento forçado, POS mais perto da origem que do destino é mensagem atrasada
  if (W.time < p.lockUntil && f && dist(f[0], f[1], nx, nz) < d) return;
  if (d > p.moveBudget || W.time < p.lockUntil && d > 3.5) {
    if (W.time < p.lockUntil) return; // posições antigas ainda em trânsito depois de investida/portal/correção
    return forceMove(W, Z, p, p.x, p.z, p.rot, 0, 'teleport');
  }
  p.moveBudget -= d;
  p.x = nx; p.z = nz; p.rot = Math.atan2(Math.sin(rot), Math.cos(rot)); p.moving = m.moving === true;
  if (p.moving || d > 0.3) { p.sitting = false; if (d > 0.3) p.protectUntil = Math.min(p.protectUntil, W.time + 1500); }
}

function shopQty(q) { return Number.isFinite(q) ? Math.max(1, Math.min(99, Math.floor(q))) : 1; }
function onBuy(W, p, m) {
  const n = own(NPCS, m.npc), it = typeof m.item === 'string' ? own(ITEMS, resolveItem(m.item, p.cls)) : null; // aceita o id resolvido ou a referência '@...'
  if (p.dead) return err(p, 'dead', 'Você está morto.');
  if (!n || !it || !n.shop || !n.shop.some((ref) => resolveItem(ref, p.cls) === it.id)) return err(p, 'shop', 'Isso não está à venda aqui.');
  if (!nearNpc(W, p, n.id)) return err(p, 'range', `Chegue mais perto de ${n.name}.`);
  const qty = shopQty(m.qty), cost = it.price * qty;
  if (p.gold < cost) return err(p, 'gold', 'Ouro insuficiente.');
  const got = addItem(p, it.id, qty); // se não couber tudo, cobra só o que entrou
  if (!got) return err(p, 'bag', 'Mochila cheia.');
  addGold(p, -it.price * got); questsChanged(W, p); wantSave(W, p);
  if (got < qty) err(p, 'bag', 'Mochila cheia: nem tudo coube.');
}
function onSell(W, p, m) {
  if (p.dead) return err(p, 'dead', 'Você está morto.');
  if (![...zoneOf(W, p).npcs.keys()].some((id) => NPCS[id].shop && nearNpc(W, p, id))) return err(p, 'range', 'Chegue mais perto de um mercador.');
  const i = findUid(p, m.uid); if (i < 0) return err(p, 'item', 'Item não encontrado na mochila.');
  const s = p.inv[i], qty = Math.min(s.qty, m.qty === undefined ? s.qty : shopQty(m.qty));
  addGold(p, Math.max(1, Math.floor(ITEMS[s.item].price * SELL_RATIO)) * qty);
  s.qty -= qty; if (s.qty <= 0) p.inv.splice(i, 1);
  mark(p, 'inv'); questsChanged(W, p); wantSave(W, p);
}

const CMD = { sentar: 'sit', sit: 'sit', acenar: 'wave', wave: 'wave', comemorar: 'cheer', cheer: 'cheer' };
function onChat(W, p, m) {
  if (typeof m.text !== 'string') return;
  let text = Array.from(m.text.replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e\u2066-\u2069]/g, ' ').replace(/\s+/g, ' ').trim()).slice(0, 160).join('');
  if (!text) return;
  p.chatTokens = Math.min(4, p.chatTokens + (W.time - p.chatAt) / 1500); p.chatAt = W.time;
  if (p.chatTokens < 1) return err(p, 'chat', 'Calma! Espere um pouco para falar de novo.');
  p.chatTokens--;
  let ch = 'say';
  if (text[0] === '/') { // "/m texto" ou "/mundo texto" fala no canal mundo; "/sentar", "/acenar", "/comemorar" são emotes
    const [, cmd, rest] = text.match(/^\/(\S*)\s*(.*)$/), k = cmd.toLowerCase();
    if (own(CMD, k)) { if (!p.dead) doEmote(W, p, CMD[k]); return; }
    if (k === 'm' || k === 'mundo' || k === 'w' || k === 'world') ch = 'world'; else if (k !== 's' && k !== 'local') return err(p, 'chat', 'Comando desconhecido. Use /mundo, /sentar, /acenar ou /comemorar.');
    text = rest; if (!text) return;
  }
  sendChat(W, p, ch, text);
}
