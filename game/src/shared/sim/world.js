// Contexto da simulação (W): relógio, zonas, entidades, agendador e envio de mensagens. Sem estado global.
import { S, FLAG_MOVING, FLAG_COMBAT } from '../protocol.js';
import { ZONES } from '../data/zones.js';
import { NPCS } from '../data/npcs.js';
import { makeRng, dist, yawTo } from '../util.js';
import { createNav } from './nav.js';

export const own = (o, k) => ((typeof k === 'string' || typeof k === 'number') && Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined);
export const r2 = (v) => Math.round(v * 100) / 100;

export function createWorld(opts) {
  const W = {
    time: 0, rng: makeRng(opts.seed), nextId: 1, zones: {}, players: new Map(), // id -> jogador (humano ou bot)
    timers: [], seq: 0, listeners: {}, opts,
  };
  for (const def of Object.values(ZONES)) {
    const Z = { id: def.id, def, ents: new Map(), mobs: [], players: [], npcs: new Map(), teles: [], nav: createNav(def), safeAreas: (def.areas || []).filter((a) => a.safe) };
    for (const n of def.npcs) {
      const d = NPCS[n.npc];
      const e = { id: W.nextId++, kind: 'npc', def: d.id, name: d.name, look: d.look, x: n.x, z: n.z, rot: n.rot, hp: 1, maxHp: 1, level: 1, dead: false, moving: false, combatUntil: 0, buffs: [] };
      Z.ents.set(e.id, e); Z.npcs.set(d.id, e);
    }
    W.zones[def.id] = Z;
  }
  return W;
}

export const rand = (W, a, b) => a + W.rng() * (b - a);
export const randInt = (W, a, b) => a + Math.floor(W.rng() * (b - a + 1));
export const pick = (W, arr) => arr[Math.floor(W.rng() * arr.length)];

// --- eventos internos (bots escutam) ---
export function on(W, name, fn) { (W.listeners[name] ||= []).push(fn); }
export function fire(W, name, a, b, c) { const l = W.listeners[name]; if (l) for (let i = 0; i < l.length; i++) l[i](a, b, c); }

// --- agendador (heap por tempo, estável) ---
const less = (a, b) => a.at < b.at || (a.at === b.at && a.seq < b.seq);
export function after(W, ms, fn) {
  const h = W.timers, it = { at: W.time + ms, seq: W.seq++, fn };
  let k = h.length; h.push(it);
  while (k > 0) { const p = (k - 1) >> 1; if (!less(it, h[p])) break; h[k] = h[p]; k = p; } h[k] = it;
}
export function runTimers(W) {
  const h = W.timers;
  while (h.length && h[0].at <= W.time) {
    const top = h[0], it = h.pop(), n = h.length;
    if (n) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= n) break; if (c + 1 < n && less(h[c + 1], h[c])) c++; if (!less(h[c], it)) break; h[k] = h[c]; k = c; } h[k] = it; }
    top.fn();
  }
}

// --- mensagens ---
export function emit(Z, msg) { const l = Z.players; for (let i = 0; i < l.length; i++) if (l[i].send) l[i].send(msg); }
export function flagsOf(W, e) { return (e.moving ? FLAG_MOVING : 0) | (e.combatUntil > W.time ? FLAG_COMBAT : 0); }
export function pub(W, e) {
  const o = { id: e.id, kind: e.kind, name: e.name, x: r2(e.x), z: r2(e.z), rot: r2(e.rot), hp: e.hp, maxHp: e.maxHp, level: e.level, dead: e.dead, flags: flagsOf(W, e) };
  if (e.kind === 'player') { o.look = e.look; o.cls = e.cls; if (e.bot) o.bot = true; } else { o.def = e.def; if (e.look) o.look = e.look; }
  return o;
}
export function snapshot(W, Z) {
  const a = [];
  for (const e of Z.ents.values()) {
    if (e.kind === 'npc') continue;
    const f = flagsOf(W, e);
    if (f === e.sf && Math.abs(e.x - e.snx) < 0.01 && Math.abs(e.z - e.snz) < 0.01 && Math.abs(e.rot - e.srot) < 0.02) continue;
    e.sf = f; e.snx = e.x; e.snz = e.z; e.srot = e.rot;
    a.push(e.id, r2(e.x), r2(e.z), r2(e.rot), f);
  }
  if (a.length) emit(Z, { t: S.SNAP, time: Math.round(W.time), a });
}

// --- entidades ---
export function addEnt(W, Z, e) {
  e.zone = Z.id; e.sf = -1; e.snx = e.x; e.snz = e.z; e.srot = e.rot;
  emit(Z, { t: S.ENTER, e: pub(W, e) });
  Z.ents.set(e.id, e);
  (e.kind === 'player' ? Z.players : Z.mobs).push(e);
}
export function removeEnt(W, Z, e, silent) {
  if (!Z.ents.delete(e.id)) return;
  const l = e.kind === 'player' ? Z.players : Z.mobs; const i = l.indexOf(e); if (i >= 0) l.splice(i, 1);
  if (!silent) emit(Z, { t: S.LEAVE, id: e.id });
}
export const zoneOf = (W, e) => W.zones[e.zone];
export function inSafeArea(Z, x, z) {
  if (Z.def.safe) return true;
  for (const a of Z.safeAreas) if (dist(x, z, a.x, a.z) < a.r) return true;
  return false;
}

/** Anda em direção a (tx,tz) deslizando em colisores. Devolve a distância que falta. */
export function stepTo(Z, e, tx, tz, speed, dt, radius) {
  const dx = tx - e.x, dz = tz - e.z, d = Math.sqrt(dx * dx + dz * dz);
  if (d < 1e-3) return 0;
  const st = Math.min(d, speed * dt / 1000), ox = e.x, oz = e.z;
  const ux = dx / d, uz = dz / d;
  let q = Z.nav.collide(ox + ux * st, oz + uz * st, radius);
  let nx = q.x, nz = q.z;
  if (q.hit && (nx - ox) * ux + (nz - oz) * uz < st * 0.35) { // de frente para o sólido: contorna por um lado fixo
    const s = e.side || (e.side = e.id & 1 ? 1 : -1);
    q = Z.nav.collide(ox + uz * s * st, oz - ux * s * st, radius); nx = q.x; nz = q.z;
    if (Math.abs(nx - ox) + Math.abs(nz - oz) < st * 0.3) e.side = -s;
  }
  // nunca anda mais que o passo permitido por causa do empurrão (evita saltos visíveis)
  const mx = nx - ox, mz = nz - oz, ml = Math.sqrt(mx * mx + mz * mz), cap = st * 1.6 + 0.02;
  if (ml > cap) { e.x = ox + mx / ml * cap; e.z = oz + mz / ml * cap; } else { e.x = nx; e.z = nz; }
  if (ml > 0.002) turnTo(e, yawTo(ox, oz, nx, nz), dt);
  return Math.sqrt((tx - e.x) ** 2 + (tz - e.z) ** 2);
}
/** Gira suavemente para o yaw pedido. */
export function turnTo(e, yaw, dt, rate = 11) {
  let d = (yaw - e.rot) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; else if (d < -Math.PI) d += Math.PI * 2;
  const m = rate * dt / 1000; e.rot += d > m ? m : d < -m ? -m : d;
  if (e.rot > Math.PI) e.rot -= Math.PI * 2; else if (e.rot < -Math.PI) e.rot += Math.PI * 2;
}
