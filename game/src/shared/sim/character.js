// Ficha do jogador (humano ou bot): atributos, inventário, equipamento, XP e save.
import { S, BAG_SIZE, SAVE_VERSION, LOOK_SKIN, LOOK_HAIR, LOOK_DYE, HAIR_STYLES } from '../protocol.js';
import { CLASSES, MAX_LEVEL, xpForLevel } from '../data/classes.js';
import { ITEMS, canEquip } from '../data/items.js';
import { QUESTS } from '../data/quests.js';
import { emit, own, zoneOf, fire } from './world.js';
import { questsChanged } from './quests.js';

export const SLOTS = ['weapon', 'helm', 'chest'];
const MAX_GOLD = 9999999;
const int = (v, a, b, d) => (Number.isFinite(v) ? Math.max(a, Math.min(b, Math.floor(v))) : d);

const LEGACY = { axe_bone: 'sword_knight', chest_leather: 'chest_iron' }; // itens da v1 que deixaram de existir

export function sanitizeName(raw) {
  let s = typeof raw === 'string' ? raw : '';
  s = s.normalize('NFC').replace(/[^\p{L}\p{N} _\-'.]/gu, '').replace(/\s+/g, ' ').trim();
  s = Array.from(s).slice(0, 16).join('').trim();
  return s.length >= 2 ? s : 'Viajante';
}
export function sanitizeLook(l) {
  l = l && typeof l === 'object' ? l : {};
  return {
    skin: int(l.skin, 0, LOOK_SKIN.length - 1, 0), hair: int(l.hair, 0, LOOK_HAIR.length - 1, 0), hairStyle: int(l.hairStyle, 0, HAIR_STYLES - 1, 1),
    primary: int(l.primary, 0, LOOK_DYE.length - 1, 0), secondary: int(l.secondary, 0, LOOK_DYE.length - 1, 5), gear: { weapon: null, helm: null, chest: null },
  };
}

/** Cria o registro de um jogador. `save` já pode vir malformado: tudo é validado. */
export function createPlayer(W, { name, look, cls, save, bot = false, send = null }) {
  const saved = save && typeof save === 'object' && save.v === SAVE_VERSION;
  if (saved) cls = save.cls; // a classe do save manda; save antigo sem classe = cavaleiro
  cls = own(CLASSES, cls) ? cls : 'knight';
  const C = CLASSES[cls];
  const p = {
    id: W.nextId++, kind: 'player', bot, send, name: sanitizeName(name), cls, look: sanitizeLook(look), zone: null, x: 0, z: 0, rot: 0,
    level: 1, xp: 0, gold: 20, inv: [], equip: { weapon: null, helm: null, chest: null }, quests: {}, nextUid: 1,
    hp: 1, maxHp: 1, mp: 1, maxMp: 1, atk: 1, armor: 0, crit: 0, speed: C.base.speed, dead: false, auto: false, moving: false, combatUntil: 0,
    target: 0, nextAtk: 0, gcdUntil: 0, busyUntil: 0, cds: [0, 0, 0, 0, 0, 0], potUntil: 0, buffs: [], dots: [], hidden: false, stunUntil: 0,
    strikeSeq: 0, lockUntil: 0, lockFrom: null, protectUntil: 0, moveBudget: 6, lastPos: W.time, regenAt: W.time + 500, attackers: 0, sitting: false,
    dirty: new Set(), dirtyHp: false, saveAt: 0, chatTokens: 4, chatAt: W.time, xpMul: 1,
  };
  if (saved) {
    const real = (id) => own(LEGACY, id) || id;
    p.level = int(save.level, 1, MAX_LEVEL, 1);
    p.xp = p.level >= MAX_LEVEL ? 0 : int(save.xp, 0, xpForLevel(p.level) - 1, 0);
    p.gold = int(save.gold, 0, MAX_GOLD, 0);
    if (Array.isArray(save.inv)) for (const s of save.inv.slice(0, BAG_SIZE * 2)) if (s && own(ITEMS, real(s.item))) addItem(p, real(s.item), int(s.qty, 1, 999, 1));
    const eq = save.equip && typeof save.equip === 'object' ? save.equip : {};
    for (const slot of SLOTS) {
      const it = own(ITEMS, real(eq[slot])); if (!it || it.slot !== slot) continue;
      if (it.level <= p.level && canEquip(it, cls)) p.equip[slot] = { uid: p.nextUid++, item: it.id, qty: 1 };
      else if (own(LEGACY, eq[slot])) addItem(p, it.id, 1); // convertido, mas ainda sem nível: vai para a mochila
    }
    const qs = save.quests && typeof save.quests === 'object' ? save.quests : {};
    for (const q of Object.values(QUESTS)) {
      const st = own(qs, q.id); if (!st || !['active', 'ready', 'done'].includes(st.state)) continue;
      p.quests[q.id] = { state: st.state === 'done' ? 'done' : 'active', prog: q.objectives.map((o, i) => int(Array.isArray(st.prog) ? st.prog[i] : 0, 0, o.count, 0)) };
    }
  } else {
    for (const slot of SLOTS) if (C.startGear[slot]) p.equip[slot] = { uid: p.nextUid++, item: C.startGear[slot], qty: 1 };
    addItem(p, 'potion_hp_s', 3);
  }
  recalc(p); p.hp = p.maxHp; p.mp = p.maxMp;
  p.look.gear = gearLook(p);
  questsChanged(W, p, true);
  return p;
}

export function recalc(p) {
  const C = CLASSES[p.cls], L = p.level - 1, b = C.base, g = C.perLevel;
  let hp = b.hp + g.hp * L, mp = b.mp + g.mp * L, atk = b.atk + g.atk * L, def = b.def + g.def * L, crit = b.crit;
  for (const slot of SLOTS) { const s = p.equip[slot] && ITEMS[p.equip[slot].item].stats; if (s) { hp += s.hp || 0; mp += s.mp || 0; atk += s.atk || 0; def += s.def || 0; crit += s.crit || 0; } }
  p.maxHp = Math.round(hp); p.maxMp = Math.round(mp); p.atk = Math.round(atk); p.armor = Math.round(def); p.crit = Math.round(crit * 1000) / 1000;
  p.hp = Math.min(p.hp, p.maxHp); p.mp = Math.min(p.mp, p.maxMp);
  mark(p, 'maxHp', 'maxMp', 'atk', 'def', 'crit', 'speed', 'hp', 'mp');
}
const gearLook = (p) => { const g = {}; for (const s of SLOTS) g[s] = p.equip[s] ? ITEMS[p.equip[s].item].visual : null; return g; };

/** Equipamento mudou: recalcula e avisa a zona. */
export function gearChanged(W, p) {
  recalc(p);
  p.look = { ...p.look, gear: gearLook(p) }; mark(p, 'look', 'equip', 'inv');
  if (p.zone) { const Z = zoneOf(W, p); emit(Z, { t: S.LOOK, id: p.id, look: p.look }); emit(Z, { t: S.HP, id: p.id, hp: p.hp, maxHp: p.maxHp }); }
  wantSave(W, p);
}

// --- SELF incremental ---
export function mark(p, ...keys) { if (p.send) for (const k of keys) p.dirty.add(k); }
const copyItem = (i) => (i ? { uid: i.uid, item: i.item, qty: i.qty } : null);
function field(p, k) {
  switch (k) {
    case 'inv': return p.inv.map(copyItem);
    case 'equip': return { weapon: copyItem(p.equip.weapon), helm: copyItem(p.equip.helm), chest: copyItem(p.equip.chest) };
    case 'quests': { const o = {}; for (const id of Object.keys(p.quests)) o[id] = { state: p.quests[id].state, prog: p.quests[id].prog.slice() }; return o; }
    case 'xpNext': return p.level >= MAX_LEVEL ? 0 : xpForLevel(p.level);
    case 'def': return p.armor;
    case 'speed': { let v = p.speed; for (const b of p.buffs) v *= b.speedMul; return Math.round(v * 100) / 100; }
    case 'mp': return Math.floor(p.mp);
    case 'look': return { ...p.look, gear: { ...p.look.gear } };
    default: return p[k];
  }
}
const SELF_KEYS = ['name', 'cls', 'look', 'level', 'xp', 'xpNext', 'hp', 'maxHp', 'mp', 'maxMp', 'atk', 'def', 'crit', 'speed', 'gold', 'inv', 'equip', 'quests', 'dead', 'auto'];
export function selfState(p) { const o = {}; for (const k of SELF_KEYS) o[k] = field(p, k); return o; }
export function flushSelf(p) {
  if (!p.send || !p.dirty.size) return;
  const patch = {}; for (const k of p.dirty) patch[k] = field(p, k);
  p.dirty.clear(); p.send({ t: S.SELF, patch });
}
/** Mensagem privada; garante que o SELF pendente chegue antes. */
export function tell(p, msg) { if (!p.send) return; flushSelf(p); p.send(msg); }
export function err(p, code, text) { if (p.send) p.send({ t: S.ERR, code, text }); return code; }
export const sys = (p, text) => tell(p, { t: S.CHAT, ch: 'system', id: 0, name: '', text });

// --- inventário ---
export const countOf = (p, item) => { let n = 0; for (const s of p.inv) if (s.item === item) n += s.qty; return n; };
/** Adiciona até onde couber; devolve quanto entrou. */
export function addItem(p, item, qty) {
  const max = ITEMS[item].stack || 1; let left = qty;
  if (max > 1) for (const s of p.inv) if (s.item === item && s.qty < max) { const n = Math.min(left, max - s.qty); s.qty += n; left -= n; if (!left) break; }
  while (left > 0 && p.inv.length < BAG_SIZE) { const n = Math.min(left, max); p.inv.push({ uid: p.nextUid++, item, qty: n }); left -= n; }
  if (left < qty) mark(p, 'inv');
  return qty - left;
}
export function takeItem(p, item, qty) {
  for (let i = p.inv.length - 1; i >= 0 && qty > 0; i--) { const s = p.inv[i]; if (s.item !== item) continue; const n = Math.min(qty, s.qty); s.qty -= n; qty -= n; if (!s.qty) p.inv.splice(i, 1); }
  mark(p, 'inv');
}
/** Cabe tudo isto na mochila (depois de retirar `minus`)? */
export function canFit(p, items, minus = []) {
  const t = { inv: p.inv.map(copyItem), nextUid: 1, dirty: p.dirty, send: null };
  for (const m of minus) takeItem(t, m.item, m.qty);
  for (const i of items) if (addItem(t, i.item, i.qty) < i.qty) return false;
  return true;
}
export const findUid = (p, uid) => (Number.isFinite(uid) ? p.inv.findIndex((s) => s.uid === uid) : -1);

export function equipUid(W, p, uid) {
  const i = findUid(p, uid); if (i < 0) return err(p, 'item', 'Item não encontrado na mochila.');
  const it = ITEMS[p.inv[i].item];
  if (!it.slot) return err(p, 'item', 'Isso não pode ser equipado.');
  if (!canEquip(it, p.cls)) return err(p, 'class', `Só ${CLASSES[it.cls].name} pode usar isto.`);
  if (p.level < it.level) return err(p, 'level', `Requer nível ${it.level}.`);
  const old = p.equip[it.slot];
  p.equip[it.slot] = p.inv[i]; if (old) p.inv[i] = old; else p.inv.splice(i, 1);
  gearChanged(W, p); return null;
}
export function unequip(W, p, slot) {
  if (!SLOTS.includes(slot) || !p.equip[slot]) return err(p, 'item', 'Nada equipado aí.');
  if (p.inv.length >= BAG_SIZE) return err(p, 'bag', 'Mochila cheia.');
  p.inv.push(p.equip[slot]); p.equip[slot] = null; gearChanged(W, p); return null;
}

export function addGold(p, n) { p.gold = Math.max(0, Math.min(MAX_GOLD, p.gold + n)); mark(p, 'gold'); }

export function addXp(W, p, amount, from) {
  amount = Math.round(amount * p.xpMul);
  if (amount <= 0 || p.level >= MAX_LEVEL) return;
  p.xp += amount; let up = false;
  while (p.level < MAX_LEVEL && p.xp >= xpForLevel(p.level)) { p.xp -= xpForLevel(p.level); p.level++; up = true; }
  if (p.level >= MAX_LEVEL) p.xp = 0;
  mark(p, 'xp', 'xpNext');
  tell(p, { t: S.XP, amount, from });
  if (up) {
    recalc(p); if (!p.dead) { p.hp = p.maxHp; p.mp = p.maxMp; }
    mark(p, 'level'); flushSelf(p);
    if (p.zone) { const Z = zoneOf(W, p); emit(Z, { t: S.LEVELUP, id: p.id, level: p.level }); emit(Z, { t: S.HP, id: p.id, hp: p.hp, maxHp: p.maxHp }); }
    questsChanged(W, p, true); wantSave(W, p); fire(W, 'level', p);
  }
}

// --- save ---
export function wantSave(W, p, ms = 1200) { if (p.send && (!p.saveAt || p.saveAt > W.time + ms)) p.saveAt = W.time + ms; }
export function saveData(p) {
  const e = (s) => (p.equip[s] ? p.equip[s].item : null);
  return { v: SAVE_VERSION, name: p.name, cls: p.cls, look: field(p, 'look'), level: p.level, xp: p.xp, gold: p.gold, inv: p.inv.map((s) => ({ item: s.item, qty: s.qty })), equip: { weapon: e('weapon'), helm: e('helm'), chest: e('chest') }, quests: field(p, 'quests') };
}
