// Regras de combate comuns: dano, buffs, veneno, morte, recompensas e habilidades dos jogadores (humanos e bots).
import { S } from '../protocol.js';
import { SKILLS, CLASSES, GLOBAL_CD, COMBAT_TIMEOUT } from '../data/classes.js';
import { ITEMS, resolveItem } from '../data/items.js';
import { dist, yawTo, angDiff } from '../util.js';
import { after, emit, fire, rand, randInt, r2, zoneOf, removeEnt } from './world.js';
import { addGold, addItem, addXp, err, flushSelf, mark, tell, wantSave } from './character.js';
import { questKill, questsChanged } from './quests.js';

export const RANGE_SLACK = 0.7;       // folga por latência/arredondamento
const CRIT_MUL = 1.75;
const CORPSE_MS = 4500, BOSS_CORPSE_MS = 12000;

// --- buffs ---
const statsChanged = (e) => { if (e.kind === 'player') mark(e, 'speed'); };
export function addBuff(W, e, b) { // b: {id, ms, atkMul?, defMul?, speedMul?, shield?, stealth?, nextMul?}
  let o = e.buffs.find((x) => x.id === b.id);
  if (!o) e.buffs.push(o = { id: b.id });
  o.until = W.time + b.ms; o.atkMul = b.atkMul || 1; o.defMul = b.defMul || 1; o.speedMul = b.speedMul || 1; o.nextMul = b.nextMul || 1;
  o.absorb = b.shield ? Math.round(e.maxHp * b.shield) : 0;
  if (b.stealth) { o.stealth = true; e.hidden = true; }
  statsChanged(e);
  const msg = { t: S.BUFF, id: e.id, buff: b.id, ms: b.ms }; if (o.absorb) msg.shield = o.absorb;
  emit(zoneOf(W, e), msg);
}
function dropBuff(Z, e, i) {
  const [o] = e.buffs.splice(i, 1); if (o.stealth) e.hidden = false;
  statsChanged(e); emit(Z, { t: S.BUFF, id: e.id, buff: o.id, ms: 0 });
}
export function removeBuff(W, e, id) { const i = e.buffs.findIndex((x) => x.id === id); if (i >= 0) dropBuff(zoneOf(W, e), e, i); }
export function clearBuffs(W, e) {
  if (e.zone) for (let i = e.buffs.length - 1; i >= 0; i--) dropBuff(zoneOf(W, e), e, i);
  e.buffs.length = 0; e.dots.length = 0; e.stunUntil = 0; e.hidden = false;
}
export const buffMul = (e, k) => { let m = 1; for (let i = 0; i < e.buffs.length; i++) m *= e.buffs[i][k]; return m; };
const unstoppable = (e) => e.m && (e.m.boss || e.m.immortal); // chefes são imunes a atordoamento e lentidão
export function stun(W, e, ms) {
  if (e.dead || unstoppable(e)) return;
  if (e.m && e.m.elite) ms *= 0.5;
  e.stunUntil = Math.max(e.stunUntil, W.time + ms);
  e.moving = false; addBuff(W, e, { id: 'stun', ms });
}
const debuff = (W, e, b) => { if (!e.dead && !unstoppable(e)) addBuff(W, e, b); };
export function tickEffects(W, Z, e) {
  const b = e.buffs;
  for (let i = b.length - 1; i >= 0; i--) if (b[i].until <= W.time) dropBuff(Z, e, i);
  const d = e.dots;
  for (let i = d.length - 1; i >= 0; i--) {
    const o = d[i]; if (o.next > W.time) continue;
    o.next += o.tickMs; o.left--; if (o.left <= 0) d.splice(i, 1);
    applyDamage(W, Z, Z.ents.get(o.src) || null, e, Math.max(1, Math.round(o.dmg)), o.kind, o.skill, false);
    if (e.dead || !d.length) return;
  }
}
/** Dano ao longo do tempo (kind/buff 'poison' ou 'bleed'). Da mesma fonte renova; de fontes diferentes acumula. */
export function addDot(W, src, dst, dot, kind, skill) { // dot: {dmg, ticks, tickMs}
  if (dst.dead) return;
  const cur = dst.dots.find((o) => o.src === src.id && o.kind === kind);
  if (cur) { cur.left = dot.ticks; cur.dmg = dot.dmg; }
  else if (dst.dots.length < 8) dst.dots.push({ src: src.id, dmg: dot.dmg, left: dot.ticks, tickMs: dot.tickMs, next: W.time + dot.tickMs, skill, kind });
  addBuff(W, dst, { id: kind, ms: dot.ticks * dot.tickMs + 100 });
}

// --- dano ---
export function rollDamage(W, src, dst, power, forceCrit) {
  const crit = forceCrit || W.rng() < (src.crit || 0);
  const k = 30 + 6 * src.level, armor = dst.armor * buffMul(dst, 'defMul');
  const dmg = src.atk * buffMul(src, 'atkMul') * power * (k / (k + armor)) * rand(W, 0.9, 1.1) * (crit ? CRIT_MUL : 1);
  return { dmg: Math.max(1, Math.round(dmg)), crit };
}
export function strike(W, Z, src, dst, power, skill, kind = 'phys', forceCrit = false) {
  if (src.hidden) { power *= buffMul(src, 'nextMul'); removeBuff(W, src, 'stealth'); } // o primeiro golpe sai da furtividade
  const r = rollDamage(W, src, dst, power, forceCrit);
  applyDamage(W, Z, src, dst, r.dmg, kind, skill, r.crit);
}
export function miss(Z, src, dst, skill) { emit(Z, { t: S.HIT, src: src.id, dst: dst.id, skill, dmg: 0, crit: false, kind: 'miss', hp: dst.hp }); }

export function applyDamage(W, Z, src, dst, dmg, kind, skill, crit) {
  if (dst.dead || dst.zone !== Z.id) return;
  if (dst.kind === 'mob') {
    if (dst.mode === 'return') return miss(Z, src || dst, dst, skill);
    if (src && src.kind === 'player') {
      dst.threat.set(src.id, (dst.threat.get(src.id) || 0) + dmg);
      dst.dmgBy.set(src.id, (dst.dmgBy.get(src.id) || 0) + Math.min(dmg, dst.hp));
      if (dst.mode === 'idle' && !dst.m.immortal) dst.wake = true;
    }
  } else if (dst.protectUntil > W.time) return miss(Z, src || dst, dst, skill);
  let abs = 0;
  if (dst.kind === 'player') for (let i = dst.buffs.length - 1; i >= 0 && dmg > 0; i--) { // escudo
    const o = dst.buffs[i]; if (!o.absorb) continue;
    const n = Math.min(o.absorb, dmg); o.absorb -= n; dmg -= n; abs += n; if (o.absorb <= 0) dropBuff(Z, dst, i);
  }
  if (!dst.m || !dst.m.immortal) dst.hp = Math.max(0, dst.hp - dmg);
  dst.combatUntil = W.time + COMBAT_TIMEOUT;
  if (src) { src.combatUntil = W.time + COMBAT_TIMEOUT; if (dst.kind === 'player') dst.lastAttacker = src.id; }
  if (dst.kind === 'player') dst.sitting = false;
  const msg = { t: S.HIT, src: src ? src.id : 0, dst: dst.id, skill, dmg, crit, kind, hp: dst.hp }; if (abs) msg.abs = abs;
  emit(Z, msg);
  if (dst.hp <= 0) (dst.kind === 'mob' ? killMob : killPlayer)(W, Z, dst, src);
}
export function heal(W, Z, src, dst, amount, skill) {
  const n = Math.min(Math.round(amount), dst.maxHp - dst.hp); dst.hp += n;
  emit(Z, { t: S.HIT, src: src.id, dst: dst.id, skill, dmg: n, crit: false, kind: 'heal', hp: dst.hp });
}

// --- morte ---
function killPlayer(W, Z, p, src) {
  p.dead = true; p.hp = 0; p.moving = false; p.auto = false; p.deadAt = W.time; clearBuffs(W, p);
  mark(p, 'dead', 'hp', 'auto'); flushSelf(p);
  emit(Z, { t: S.DIE, id: p.id, killer: src ? src.id : 0 });
  fire(W, 'death', p, src);
}
export function killMob(W, Z, e, src) {
  const m = e.m;
  e.dead = true; e.hp = 0; e.moving = false; e.combatUntil = 0; clearBuffs(W, e); e.special = null;
  emit(Z, { t: S.DIE, id: e.id, killer: src ? src.id : 0 });
  after(W, m.boss ? BOSS_CORPSE_MS : CORPSE_MS, () => removeEnt(W, Z, e));
  if (e.minions) for (const o of e.minions) if (!o.dead) killMob(W, Z, o, null);
  if (e.spawn) after(W, m.respawn, () => W.spawnMob(Z, e.spawn, e.spawnIdx));
  reward(W, Z, e);
  fire(W, 'kill', e, src);
}
/** XP, ouro, itens e missões para quem participou. Elite/chefe: recompensa cheia para todos; comum: piso de 60%. */
function reward(W, Z, e) {
  const m = e.m; let total = 0; for (const d of e.dmgBy.values()) total += d;
  if (!total) return;
  const min = m.boss ? 0.005 : 0.03, big = m.boss || m.elite;
  for (const [pid, d] of e.dmgBy) {
    const p = W.players.get(pid); if (!p || p.zone !== Z.id) continue;
    if (d < total * min) continue; // só encostou
    const share = d / total, f = big || share > 0.95 ? 1 : Math.max(0.6, Math.min(1, share * 1.3));
    const over = p.level - m.level, lv = over <= 2 ? 1 : Math.max(0.15, 1 - 0.2 * (over - 2));
    addXp(W, p, Math.max(1, Math.round(m.xp * f * lv * (e.summoned ? 0.25 : 1))), e.id);
    if (e.summoned) { questKill(W, p, m.id); continue; }
    const gold = Math.round(randInt(W, m.gold[0], m.gold[1]) * f), items = []; let full = false;
    for (const dr of m.drops) {
      if (W.rng() >= dr.chance) continue;
      const id = resolveItem(dr.item, p.cls); if (!id) continue;
      const qty = randInt(W, dr.min, dr.max), it = ITEMS[id];
      if (p.bot) { if (it.slot) fire(W, 'botdrop', p, it); continue; }
      const got = addItem(p, id, qty); if (got < qty) full = true;
      if (got) items.push({ item: id, qty: got });
      if (got && (it.rarity === 'epic' || it.rarity === 'rare')) fire(W, 'raredrop', p, it);
    }
    if (gold) addGold(p, gold);
    if (gold || items.length) tell(p, { t: S.LOOT, from: e.id, gold, items });
    if (full) err(p, 'bag', 'Mochila cheia! Parte do espólio ficou para trás.');
    questKill(W, p, m.id); questsChanged(W, p); wantSave(W, p, big ? 1200 : 6000);
  }
}

// --- ações do jogador ---
export const hostile = (t) => t && t.kind === 'mob' && !t.dead;
export const getTarget = (W, p) => (p.target ? zoneOf(W, p).ents.get(p.target) || null : null);
export const edgeDist = (p, t) => dist(p.x, p.z, t.x, t.z) - (t.m ? t.m.radius : 0);
const inArc = (p, yaw, arc, t) => { const d = dist(p.x, p.z, t.x, t.z); return d < (t.m.radius + 0.6) || Math.abs(angDiff(yaw, yawTo(p.x, p.z, t.x, t.z))) <= (arc / 2) * Math.PI / 180 + Math.asin(Math.min(1, t.m.radius / d)); };

function begin(W, p, sk, dst, ms) {
  const Z = zoneOf(W, p);
  p.busyUntil = W.time + ms; p.nextAtk = Math.max(p.nextAtk, W.time + ms + 150);
  p.combatUntil = sk.type === 'buff' ? p.combatUntil : W.time + COMBAT_TIMEOUT; p.sitting = false; p.protectUntil = 0;
  emit(Z, { t: S.CAST, src: p.id, skill: sk.id, dst: dst ? dst.id : 0, x: r2(p.x), z: r2(p.z), ms: Math.round(ms) });
  return Z;
}
const alive = (p, Z) => !p.dead && p.zone === Z.id;

/** Projétil: sai no fim do preparo e causa dano quando chega. */
function shoot(W, Z, p, t, sk) {
  if (!alive(p, Z) || !hostile(t)) return;
  if (edgeDist(p, t) > sk.range + RANGE_SLACK + 4) return miss(Z, p, t, sk.id);
  emit(Z, { t: S.PROJECTILE, src: p.id, dst: t.id, skill: sk.id, ms: sk.projMs });
  after(W, sk.projMs, () => { if (alive(p, Z) && hostile(t)) strike(W, Z, p, t, sk.power, sk.id, sk.kind); });
}
/** Golpe básico do ataque automático (corpo a corpo ou projétil, conforme a classe). */
export const basicOf = (p) => SKILLS[CLASSES[p.cls].skills[0]];
function basicAttack(W, p, t, sk) {
  const Z = begin(W, p, sk, t, sk.windup);
  p.nextAtk = W.time + sk.cd; const seq = p.strikeSeq;
  after(W, sk.windup, () => {
    if (seq !== p.strikeSeq) return; // cancelado (entrou em furtividade)
    if (sk.type === 'ranged') return shoot(W, Z, p, t, sk);
    if (alive(p, Z) && hostile(t)) { if (edgeDist(p, t) <= sk.range + RANGE_SLACK + 1.2) strike(W, Z, p, t, sk.power, sk.id); else miss(Z, p, t, sk.id); }
  });
}
export function tickAuto(W, p) {
  if (!p.auto || p.dead) return;
  const t = getTarget(W, p);
  if (!hostile(t)) { p.auto = false; mark(p, 'auto'); return; }
  if (W.time < p.nextAtk || W.time < p.busyUntil || W.time < p.stunUntil) return;
  const sk = basicOf(p); if (edgeDist(p, t) <= sk.range + RANGE_SLACK) basicAttack(W, p, t, sk);
}
export function setAuto(p, on) { if (p.auto !== on) { p.auto = on; mark(p, 'auto'); } }

/** Usa a habilidade do slot. `rot` (opcional) = direção do blink/cone sem alvo. Devolve null se começou, ou o código do erro. */
export function useSkill(W, p, slot, rot) {
  const C = CLASSES[p.cls];
  if (!Number.isInteger(slot) || slot < 1 || slot >= C.skills.length) return err(p, 'skill', 'Habilidade inválida.');
  const sk = SKILLS[C.skills[slot]], Z = zoneOf(W, p);
  if (p.dead) return err(p, 'dead', 'Você está morto.');
  if (p.level < C.unlock[slot]) return err(p, 'level', `${sk.name} é liberada no nível ${C.unlock[slot]}.`);
  if (W.time < p.stunUntil) return err(p, 'stun', 'Você está atordoado.');
  if (p.cds[slot] > W.time) return err(p, 'cd', 'Habilidade em recarga.');
  if (p.gcdUntil > W.time) return err(p, 'cd', 'Ainda não.');
  if (p.mp < sk.mp) return err(p, 'mana', 'Vigor insuficiente.');
  let t = getTarget(W, p); if (!hostile(t)) t = null;
  let ms = sk.windup;
  const reach = t ? edgeDist(p, t) : Infinity;

  if (Number.isFinite(rot)) p.rot = Math.atan2(Math.sin(rot), Math.cos(rot));

  if (sk.arc) { // arco corpo a corpo ou cone à distância
    if (reach > sk.range + RANGE_SLACK) { // alvo longe: só vale se houver outro inimigo na frente
      const near = Z.mobs.some((m) => hostile(m) && edgeDist(p, m) <= sk.range && inArc(p, p.rot, sk.arc, m));
      if (!near && t) return err(p, 'range', 'Alvo fora de alcance.');
      t = null;
    }
    const yaw = t ? null : p.rot;
    begin(W, p, sk, t, ms);
    after(W, ms, () => {
      if (!alive(p, Z)) return;
      const dir = yaw ?? (t.dead ? p.rot : yawTo(p.x, p.z, t.x, t.z));
      for (const m of Z.mobs.slice()) if (hostile(m) && edgeDist(p, m) <= sk.range + RANGE_SLACK && inArc(p, dir, sk.arc, m)) strike(W, Z, p, m, sk.power, sk.id, sk.kind);
    });
  } else if (sk.type === 'melee') {
    if (!t) return err(p, 'target', 'Selecione um inimigo.');
    if (reach > sk.range + RANGE_SLACK) return err(p, 'range', 'Alvo fora de alcance.');
    begin(W, p, sk, t, ms);
    after(W, ms, () => {
      if (!alive(p, Z) || !hostile(t)) return;
      if (edgeDist(p, t) > sk.range + RANGE_SLACK + 1.5) return miss(Z, p, t, sk.id);
      const low = sk.execute && !t.m.immortal && t.hp / t.maxHp < sk.execute.below;
      strike(W, Z, p, t, sk.power * (low ? sk.execute.bonus : 1), sk.id);
    });
  } else if (sk.type === 'ranged') {
    if (!t) return err(p, 'target', 'Selecione um inimigo.');
    if (reach > sk.range + RANGE_SLACK) return err(p, 'range', 'Alvo fora de alcance.');
    begin(W, p, sk, t, ms); after(W, ms, () => shoot(W, Z, p, t, sk));
  } else if (sk.type === 'multi') {
    if (!t) return err(p, 'target', 'Selecione um inimigo.');
    if (reach > sk.range + RANGE_SLACK) return err(p, 'range', 'Alvo fora de alcance.');
    begin(W, p, sk, t, ms); p.nextAtk = Math.max(p.nextAtk, W.time + ms + sk.hits * sk.tickMs + 100);
    const seq = p.strikeSeq;
    for (let i = 0; i < sk.hits; i++) after(W, ms + i * sk.tickMs, () => {
      if (seq !== p.strikeSeq || !alive(p, Z) || !hostile(t)) return;
      if (edgeDist(p, t) > sk.range + RANGE_SLACK + 1.5) { if (!i) miss(Z, p, t, sk.id); return; }
      const last = i === sk.hits - 1;
      strike(W, Z, p, t, sk.power * (last && sk.finisher ? sk.finisher : 1), sk.id, sk.kind);
      if (last && sk.bleed && hostile(t) && t.mode !== 'return') addDot(W, p, t, { ...sk.bleed, dmg: p.atk * buffMul(p, 'atkMul') * sk.bleed.dmg }, 'bleed', sk.id);
    });
  } else if (sk.type === 'blink') {
    const to = blinkSpot(Z, p, sk.dist);
    if (dist(to.x, to.z, p.x, p.z) < 1.5) return err(p, 'blocked', 'Não há espaço para atravessar.');
    begin(W, p, sk, null, ms);
    after(W, ms, () => { if (alive(p, Z)) { const q = blinkSpot(Z, p, sk.dist); forceMove(W, Z, p, q.x, q.z, p.rot, 0, 'teleport', sk.id); } });
  } else if (sk.type === 'aoe_target') {
    if (!t) return err(p, 'target', 'Selecione um inimigo.');
    if (reach > sk.range + RANGE_SLACK) return err(p, 'range', 'Alvo fora de alcance.');
    const x = t.x, z = t.z, n = sk.ticks || 1; // a área fica onde o alvo estava
    begin(W, p, sk, t, ms);
    emit(Z, { t: S.TELEGRAPH, src: p.id, skill: sk.id, shape: 'circle', x: r2(x), z: r2(z), rot: 0, r: sk.radius, angle: 0, w: 0, ms, friendly: true });
    for (let i = 0; i < n; i++) after(W, ms + i * (sk.tickMs || 0), () => {
      if (!alive(p, Z)) return;
      for (const m of Z.mobs.slice()) {
        if (!hostile(m) || dist(m.x, m.z, x, z) - m.m.radius > sk.radius) continue;
        strike(W, Z, p, m, sk.power, sk.id, sk.kind);
        if (sk.buff && m.mode !== 'return') debuff(W, m, sk.buff);
      }
    });
  } else if (sk.type === 'dash') {
    if (!t) return err(p, 'target', 'Selecione um inimigo.');
    if (reach > sk.range) return err(p, 'range', 'Alvo fora de alcance.');
    const d = dist(p.x, p.z, t.x, t.z);
    if (d < sk.minRange) return err(p, 'range', 'Perto demais para a investida.');
    let q, yaw = yawTo(p.x, p.z, t.x, t.z), travel;
    if (sk.behind) { // ressurge às costas do alvo
      const back = t.m.radius + 1.3; q = Z.nav.collide(t.x - Math.sin(t.rot) * back, t.z - Math.cos(t.rot) * back, 0.4);
      yaw = yawTo(q.x, q.z, t.x, t.z); travel = Math.round(ms * 0.8);
    } else {
      const go = Math.max(0, d - t.m.radius - 1.3); q = Z.nav.collide(p.x + Math.sin(yaw) * go, p.z + Math.cos(yaw) * go, 0.4);
      travel = Math.round(Math.max(180, Math.min(380, go / 42 * 1000)));
    }
    ms = Math.max(ms, travel);
    begin(W, p, sk, t, ms);
    forceMove(W, Z, p, q.x, q.z, yaw, travel, 'dash', sk.id);
    after(W, ms, () => { if (alive(p, Z) && hostile(t)) { strike(W, Z, p, t, sk.power, sk.id, sk.kind, sk.guaranteedCrit); if (sk.stun && hostile(t)) stun(W, t, sk.stun); } });
  } else if (sk.type === 'aoe_self') {
    begin(W, p, sk, null, ms); p.nextAtk = Math.max(p.nextAtk, W.time + ms + sk.ticks * sk.tickMs - 100);
    for (let i = 0; i < sk.ticks; i++) after(W, ms + i * sk.tickMs, () => {
      if (alive(p, Z)) for (const m of Z.mobs.slice()) if (hostile(m) && edgeDist(p, m) <= sk.radius) strike(W, Z, p, m, sk.power, sk.id);
    });
  } else if (sk.type === 'buff') {
    begin(W, p, sk, null, ms);
    after(W, ms, () => {
      if (!alive(p, Z)) return;
      if (!sk.radius) addBuff(W, p, sk.buff); else for (const o of Z.players) if (!o.dead && dist(o.x, o.z, p.x, p.z) <= sk.radius) addBuff(W, o, sk.buff);
      if (sk.buff.stealth) { setAuto(p, false); vanish(W, Z, p, sk.buff.ms); }
    });
  }
  p.mp -= sk.mp; mark(p, 'mp');
  p.cds[slot] = W.time + sk.cd; p.gcdUntil = W.time + GLOBAL_CD;
  tell(p, { t: S.CD, slot, ms: sk.cd }); p.send?.({ t: S.CD, slot: 0, ms: GLOBAL_CD });
  if (t && !p.auto && sk.type !== 'buff' && sk.type !== 'blink') setAuto(p, true);
  return null;
}

/** Ponto mais distante até `max` m à frente sem atravessar sólidos nem limites. */
function blinkSpot(Z, p, max) {
  let x = p.x, z = p.z; const sx = Math.sin(p.rot), sz = Math.cos(p.rot);
  for (let d = 0.5; d <= max; d += 0.5) { const nx = p.x + sx * d, nz = p.z + sz * d; if (Z.nav.solidAt(nx, nz, 0.4)) break; x = nx; z = nz; }
  return { x, z };
}
/** Os monstros esquecem o jogador; quem só lutava com ele fica procurando por um instante antes de desistir. */
function vanish(W, Z, p, ms) {
  p.strikeSeq++; // golpes já em andamento são cancelados: não podem quebrar a furtividade recém-ativada
  for (const m of Z.mobs) if (!m.dead && m.threat.delete(p.id)) { if (m.target === p.id) m.target = 0; m.searchUntil = W.time + ms + 1000; }
}

/** Movimento forçado (investida, empurrão, correção). O servidor já assume o destino; POS antigo é ignorado por um instante. */
export function forceMove(W, Z, p, x, z, rot, ms, kind, skill) {
  p.lockFrom = [p.x, p.z]; p.x = x; p.z = z; p.rot = rot; p.lockUntil = W.time + ms + 350; if (skill || kind !== 'teleport') p.moveBudget = Math.max(p.moveBudget, 3);
  if (p.brain) p.brain.holdUntil = W.time + ms;
  const msg = { t: S.MOVE, id: p.id, x: r2(x), z: r2(z), rot: r2(rot), ms, kind }; if (skill) msg.skill = skill;
  emit(Z, msg);
}

export function useItem(W, p, i) {
  if (p.dead) return err(p, 'dead', 'Você está morto.');
  const s = p.inv[i], it = s && ITEMS[s.item];
  if (!it) return err(p, 'item', 'Item não encontrado na mochila.');
  if (it.type !== 'potion') return err(p, 'item', 'Isso não pode ser usado.');
  if (p.potUntil > W.time) return err(p, 'cd', 'Poção em recarga.');
  if (it.heal && !it.mana && p.hp >= p.maxHp) return err(p, 'full', 'Sua vida já está cheia.');
  if (it.mana && !it.heal && p.mp >= p.maxMp) return err(p, 'full', 'Seu vigor já está cheio.');
  if (it.heal) heal(W, zoneOf(W, p), p, p, it.heal, it.id);
  if (it.mana) { p.mp = Math.min(p.maxMp, p.mp + it.mana); mark(p, 'mp'); }
  s.qty--; if (s.qty <= 0) p.inv.splice(i, 1); mark(p, 'inv');
  p.potUntil = W.time + it.cd; tell(p, { t: S.CD, slot: 'potion', ms: it.cd });
  p.sitting = false; wantSave(W, p, 4000); return null;
}
