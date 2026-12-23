// Monstros: nascimento, IA (vagar → perseguir → atacar → voltar) e especiais telegrafados.
import { S } from '../protocol.js';
import { MONSTERS } from '../data/monsters.js';
import { dist, dist2, yawTo, angDiff } from '../util.js';
import { addEnt, after, emit, fire, inSafeArea, pick, r2, rand, removeEnt, stepTo, turnTo } from './world.js';
import { addBuff, addDot, buffMul, clearBuffs, forceMove, miss, strike, tickEffects } from './combat.js';

export const BASIC = 'basic'; // id de skill usado no ataque comum de monstro (o cliente distingue por src.def)

const KNOCK = { treant_slam: 3, morvak_slam: 5, morvak_sweep: 3.5 }; // empurrão (m) dos especiais

export function initSpawns(W) {
  W.spawnMob = (Z, sp, i) => spawnMob(W, Z, sp, i);
  for (const Z of Object.values(W.zones)) for (const sp of Z.def.spawns) {
    const n = sp.fixed ? sp.fixed.length : sp.count;
    for (let i = 0; i < n; i++) spawnMob(W, Z, sp, i);
  }
}
function spawnMob(W, Z, sp, i) {
  const m = MONSTERS[sp.monster]; let x = sp.x, z = sp.z;
  if (sp.fixed) [x, z] = sp.fixed[i];
  else for (let k = 0; k < 12; k++) {
    const a = rand(W, 0, Math.PI * 2), r = Math.sqrt(W.rng()) * sp.r; x = sp.x + Math.cos(a) * r; z = sp.z + Math.sin(a) * r;
    if (Z.nav.solidAt(x, z, m.radius + 0.2)) continue;
    if (Z.mobs.some((o) => !o.dead && dist2(o.x, o.z, x, z) < 25)) continue;
    if (!Z.players.some((p) => dist2(p.x, p.z, x, z) < 64)) break; // não nasce em cima de ninguém
  }
  if (!sp.fixed) { const q = Z.nav.collide(x, z, m.radius); x = q.x; z = q.z; }
  return createMob(W, Z, m, x, z, sp.fixed ? yawTo(x, z, x - 1, z - 1) : m.boss ? Math.PI : rand(W, -Math.PI, Math.PI), sp, i);
}
function createMob(W, Z, m, x, z, rot, spawn, spawnIdx) {
  const e = {
    id: W.nextId++, kind: 'mob', def: m.id, m, name: m.name, x, z, rot, hx: x, hz: z, hp: m.hp, maxHp: m.hp, level: m.level, dead: false,
    atk: m.atk, armor: m.def, crit: m.attack ? 0.05 : 0, moving: false, combatUntil: 0, buffs: [], dots: [], hidden: false, searchUntil: 0, stunUntil: 0, busyUntil: 0, nextAtk: 0,
    mode: 'idle', threat: new Map(), dmgBy: new Map(), target: 0, thinkAt: W.time + rand(W, 0, 400), wanderAt: W.time + rand(W, 1000, 9000), wx: x, wz: z,
    special: null, spAt: null, used: null, minions: null, summoned: false, spawn, spawnIdx, wake: false, stuck: 0,
  };
  addEnt(W, Z, e); return e;
}

const canTarget = (W, Z, p) => p && !p.dead && !p.hidden && p.zone === Z.id && !(Z.safeAreas.length && inSafeArea(Z, p.x, p.z));

export function tickMob(W, Z, e, dt) {
  if (e.dead) return;
  if (e.buffs.length || e.dots.length) { tickEffects(W, Z, e); if (e.dead) return; }
  if (e.m.immortal) { if (e.threat.size && e.combatUntil < W.time) { e.threat.clear(); e.dmgBy.clear(); } return; }
  if (e.mode === 'return') return goHome(W, Z, e, dt);
  if (e.stunUntil > W.time) return;
  if (e.mode === 'idle') { if (e.wake) { e.wake = false; engage(W, Z, e); } else return idle(W, Z, e, dt); }
  chase(W, Z, e, dt);
}

function idle(W, Z, e, dt) {
  const m = e.m;
  if (W.time >= e.thinkAt) {
    e.thinkAt = W.time + 250;
    if (m.aggro) for (const p of Z.players) {
      const diff = p.level - m.level, r = m.aggro * (m.boss ? 1 : Math.max(0.35, Math.min(1.15, 1 - 0.12 * diff)));
      if (dist2(p.x, p.z, e.x, e.z) < r * r && p.protectUntil < W.time && canTarget(W, Z, p)) { e.threat.set(p.id, 1); engage(W, Z, e); return; }
    }
    if (W.time >= e.wanderAt && !m.boss) {
      e.wanderAt = W.time + rand(W, 4000, 11000);
      const a = rand(W, 0, Math.PI * 2), r = rand(W, 1.5, m.elite ? 4 : 6); e.wx = e.hx + Math.cos(a) * r; e.wz = e.hz + Math.sin(a) * r; e.wanderEnd = W.time + 5000;
    }
  }
  if (e.wx !== e.x || e.wz !== e.z) {
    const left = stepTo(Z, e, e.wx, e.wz, m.speed * 0.36, dt, m.radius);
    e.moving = true;
    if (left < 0.25 || W.time > e.wanderEnd) { e.wx = e.x; e.wz = e.z; e.moving = false; }
  }
}

function engage(W, Z, e) {
  e.mode = 'chase'; e.thinkAt = 0; e.combatUntil = W.time + 6000; e.engagedAt = W.time;
  if (e.m.specials) { e.spAt = e.m.specials.map((s) => W.time + Math.min(s.cd, 30000) * rand(W, 0.35, 0.6)); e.used = {}; }
  fire(W, 'engage', e);
}
function giveUp(W, Z, e) {
  e.mode = 'return'; e.threat.clear(); e.dmgBy.clear(); e.target = 0; e.moving = true; e.combatUntil = 0; e.returnAt = W.time; e.wake = false;
  clearBuffs(W, e);
  if (e.minions) { for (const o of e.minions) if (!o.dead) { o.dead = true; removeEnt(W, Z, o); } e.minions = null; }
}
function goHome(W, Z, e, dt) {
  let left = stepTo(Z, e, e.hx, e.hz, Math.max(6, e.m.speed * 1.7), dt, e.m.radius);
  if (left > 0.4 && W.time - e.returnAt > 12000) { // preso na decoração: reaparece em casa
    e.x = e.hx; e.z = e.hz; left = 0; emit(Z, { t: S.MOVE, id: e.id, x: r2(e.x), z: r2(e.z), rot: r2(e.rot), ms: 0, kind: 'teleport' });
  }
  if (left > 0.4) return;
  e.mode = 'idle'; e.moving = false; e.hp = e.maxHp; e.wx = e.x; e.wz = e.z; e.wake = false; e.wanderAt = W.time + rand(W, 3000, 8000);
  emit(Z, { t: S.HP, id: e.id, hp: e.hp, maxHp: e.maxHp });
  if (e.summoned) removeEnt(W, Z, e);
}

function selectTarget(W, Z, e) {
  let best = null, bt = -1; const cur = e.target, far = (e.m.leash + (e.m.attack.ranged ? e.m.attack.range : 3)) ** 2;
  for (const [id, th] of e.threat) {
    const p = W.players.get(id);
    if (!canTarget(W, Z, p)) { e.threat.delete(id); continue; }
    if (dist2(p.x, p.z, e.hx, e.hz) > far) continue; // fora do território: escolhe outro (só desiste se não sobrar ninguém)
    const v = id === cur ? th * 1.25 + 1 : th; if (v > bt) { bt = v; best = p; }
  }
  e.target = best ? best.id : 0; return best;
}

function chase(W, Z, e, dt) {
  const m = e.m, now = W.time;
  if (now < e.busyUntil) { e.moving = false; return; }
  let t = W.players.get(e.target);
  if (now >= e.thinkAt || !canTarget(W, Z, t)) {
    e.thinkAt = now + 250; t = selectTarget(W, Z, e);
    if (!t && now < e.searchUntil) { e.moving = false; e.rot += Math.sin(now / 350 + e.id) * 0.12; return; } // perdeu de vista: procura em volta
    if (!t || dist(e.x, e.z, e.hx, e.hz) > m.leash) return giveUp(W, Z, e);
  }
  e.combatUntil = now + 2000;
  const d = dist(e.x, e.z, t.x, t.z), at = m.attack;
  if (m.specials && trySpecial(W, Z, e, t, d)) return;
  const spd = m.speed * buffMul(e, 'speedMul');
  if (d <= at.range) {
    e.stuck = 0;
    if (now >= e.nextAtk) return attack(W, Z, e, t);
    if (d > at.range * 0.82 && !at.ranged) { stepTo(Z, e, t.x, t.z, spd, dt, m.radius); e.moving = true; } else { e.moving = false; turnTo(e, yawTo(e.x, e.z, t.x, t.z), dt, 8); }
  } else {
    const ox = e.x, oz = e.z;
    stepTo(Z, e, t.x, t.z, spd, dt, m.radius); e.moving = true;
    if (dist2(ox, oz, e.x, e.z) < (spd * dt / 1000 * 0.25) ** 2) { e.stuck += dt; if (e.stuck > 4000) { e.stuck = 0; return giveUp(W, Z, e); } } else e.stuck = 0;
  }
  separate(Z, e, dt);
}
/** Afasta monstros sobrepostos. */
function separate(Z, e, dt) {
  const l = Z.mobs;
  for (let i = 0; i < l.length; i++) {
    const o = l[i]; if (o === e || o.dead) continue;
    const dx = e.x - o.x, dz = e.z - o.z, min = (e.m.radius + o.m.radius) * 0.95; if (dx > min || dx < -min || dz > min || dz < -min) continue;
    const d2 = dx * dx + dz * dz; if (d2 >= min * min) continue;
    const d = Math.sqrt(d2), push = Math.min((min - d) * 0.5, 3.5 * dt / 1000);
    const ux = d > 1e-3 ? dx / d : (e.id & 1 ? 1 : -1), uz = d > 1e-3 ? dz / d : 0.3;
    const q = Z.nav.collide(e.x + ux * push, e.z + uz * push, e.m.radius); e.x = q.x; e.z = q.z;
  }
}

const cast = (Z, e, skill, dst, ms) => emit(Z, { t: S.CAST, src: e.id, skill, dst: dst ? dst.id : 0, x: r2(e.x), z: r2(e.z), ms });

function attack(W, Z, e, t) {
  const at = e.m.attack;
  e.moving = false; e.rot = yawTo(e.x, e.z, t.x, t.z);
  e.busyUntil = W.time + at.windup + 120; e.nextAtk = W.time + at.cd * rand(W, 0.92, 1.1);
  cast(Z, e, BASIC, t, at.windup);
  after(W, at.windup, () => {
    if (e.dead || e.mode !== 'chase' || e.stunUntil > W.time || t.dead || t.zone !== Z.id) return;
    if (t.hidden) return miss(Z, e, t, BASIC);
    if (at.ranged) {
      emit(Z, { t: S.PROJECTILE, src: e.id, dst: t.id, skill: BASIC, ms: at.projMs });
      after(W, at.projMs, () => { if (!t.dead && t.zone === Z.id && e.mode !== 'return') strike(W, Z, e, t, 1, BASIC, at.kind); });
      return;
    }
    if (dist(e.x, e.z, t.x, t.z) > at.range * 1.3 + 0.5) return miss(Z, e, t, BASIC);
    strike(W, Z, e, t, 1, BASIC, at.kind);
    if (at.poison) addDot(W, e, t, at.poison, 'poison', BASIC);
  });
}

// --- especiais ---
function trySpecial(W, Z, e, t, d) {
  const l = e.m.specials;
  for (let i = l.length - 1; i >= 0; i--) { // os últimos da lista são os condicionais (fúria, invocação): prioridade
    const s = l[i];
    if (W.time < e.spAt[i] || (s.hpBelow && e.hp / e.maxHp > s.hpBelow) || (s.range && d > s.range)) continue;
    e.spAt[i] = W.time + s.cd;
    for (let k = 0; k < l.length; k++) e.spAt[k] = Math.max(e.spAt[k], W.time + s.windup + 2200); // respiro entre especiais
    e.busyUntil = W.time + s.windup + 350; e.nextAtk = Math.max(e.nextAtk, e.busyUntil + 300); e.moving = false;
    e.rot = yawTo(e.x, e.z, t.x, t.z);
    cast(Z, e, s.id, t, s.windup);
    if (s.shape) telegraph(W, Z, e, t, s);
    else after(W, s.windup, () => {
      if (e.dead || e.mode !== 'chase') return;
      if (s.buff) addBuff(W, e, s.buff);
      if (s.summon) summon(W, Z, e, s.summon);
    });
    return true;
  }
  return false;
}
function telegraph(W, Z, e, t, s) {
  const list = [];
  const add = (x, z) => list.push({ src: e.id, skill: s.id, shape: s.shape, x, z, rot: e.rot, r: s.r, angle: s.angle || 0, w: s.w || 0, end: W.time + s.windup });
  if (s.multi) {
    const near = Z.players.filter((p) => canTarget(W, Z, p) && dist(p.x, p.z, e.x, e.z) <= s.range);
    for (let i = near.length - 1; i > 0; i--) { const j = Math.floor(W.rng() * (i + 1)); [near[i], near[j]] = [near[j], near[i]]; }
    for (let i = 0; i < s.multi; i++) {
      if (i < near.length) add(near[i].x, near[i].z);
      else { const b = near.length ? pick(W, near) : t, a = rand(W, 0, Math.PI * 2), r = rand(W, s.r * 1.2, s.r * 2.4); add(b.x + Math.cos(a) * r, b.z + Math.sin(a) * r); }
    }
  } else if (s.shape === 'circle') { // um passo à frente do monstro
    const off = Math.min(2, dist(e.x, e.z, t.x, t.z)); add(e.x + Math.sin(e.rot) * off, e.z + Math.cos(e.rot) * off);
  } else add(e.x, e.z);
  for (const a of list) {
    Z.teles.push(a);
    emit(Z, { t: S.TELEGRAPH, src: a.src, skill: a.skill, shape: a.shape, x: r2(a.x), z: r2(a.z), rot: r2(a.rot), r: a.r, angle: a.angle, w: a.w, ms: s.windup });
  }
  fire(W, 'tele', Z, list);
  after(W, s.windup, () => {
    for (const a of list) Z.teles.splice(Z.teles.indexOf(a), 1);
    if (e.dead || e.mode !== 'chase') return;
    for (const p of Z.players.slice()) {
      if (p.dead || !list.some((a) => inTele(a, p.x, p.z, -0.25))) continue;
      strike(W, Z, e, p, s.power, s.id);
      const knock = KNOCK[s.id];
      if (knock && !p.dead) {
        const yaw = yawTo(e.x, e.z, p.x, p.z), q = Z.nav.collide(p.x + Math.sin(yaw) * knock, p.z + Math.cos(yaw) * knock, 0.5);
        forceMove(W, Z, p, q.x, q.z, p.rot, 300, 'knock');
      }
    }
  });
}
/** O ponto está dentro do aviso? `pad` > 0 aumenta a área (margem de segurança dos bots). */
export function inTele(a, x, z, pad = 0) {
  const d = dist(a.x, a.z, x, z);
  if (a.shape === 'circle') return d <= a.r + pad;
  if (a.shape === 'cone') return d <= a.r + pad && (d < 0.8 + pad || Math.abs(angDiff(a.rot, yawTo(a.x, a.z, x, z))) <= a.angle / 2 * Math.PI / 180 + pad / Math.max(1, d));
  const dx = x - a.x, dz = z - a.z, f = dx * Math.sin(a.rot) + dz * Math.cos(a.rot), l = Math.abs(dx * Math.cos(a.rot) - dz * Math.sin(a.rot)); // line: r = comprimento, w = largura
  return f >= -pad && f <= a.r + pad && l <= a.w / 2 + pad;
}
function summon(W, Z, e, s) {
  e.minions = (e.minions || []).filter((o) => !o.dead);
  if (e.minions.length >= s.count * 2) return;
  for (let i = 0; i < s.count; i++) {
    const a = e.rot + Math.PI / 2 + i * (Math.PI * 2 / s.count), q = Z.nav.collide(e.x + Math.sin(a) * 6, e.z + Math.cos(a) * 6, 0.6);
    const o = createMob(W, Z, MONSTERS[s.monster], q.x, q.z, a, null, 0);
    o.summoned = true; o.hx = e.hx; o.hz = e.hz; for (const id of e.threat.keys()) o.threat.set(id, 1 + W.rng() * 5);
    engage(W, Z, o); e.minions.push(o);
  }
}
