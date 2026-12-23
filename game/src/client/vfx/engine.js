// Núcleo do vfx: junta os lotes, relógio, agenda, emissores contínuos, seguidores e consultas defensivas a entidades.
import * as THREE from 'three';
import { U } from './common.js';
import { createParticles } from './particles.js';
import { createDecals } from './decals.js';
import { createMeshFx } from './meshfx.js';
import { createRibbons } from './ribbons.js';
import { createSolids } from './solids.js';
import { createNumbers } from './numbers.js';
import { MONSTERS } from '../../shared/data/monsters.js';

export const BUDGET = { low: { particles: 700, scale: 0.3 }, medium: { particles: 2200, scale: 0.75 }, high: { particles: 3400, scale: 1 } };
const TIMERS = 128, FOLLOW = 48, EMIT = 32;

export function createEngine(ctx) {
  const { scene, camera, state } = ctx;
  const H = (x, z) => { const h = ctx.world?.heightAt?.(x, z); return h === undefined || h !== h ? 0 : h; };
  const fx = { ctx, H, now: 0 };
  fx.P = createParticles(scene, BUDGET.high.particles);
  fx.D = createDecals(scene, H); fx.M = createMeshFx(scene); fx.K3 = createSolids(scene); fx.R = createRibbons(scene, camera); fx.N = createNumbers(ctx.core?.overlay || scene); // sobreposição do core: nítido, sem bloom e por cima das placas de nome
  let warm = 6;

  fx.setQuality = (q) => { const b = BUDGET[q] || BUDGET.medium; fx.quality = BUDGET[q] ? q : 'medium'; fx.P.setBudget(b.particles, b.scale); };
  fx.resize = () => { U.uView.value.set(innerWidth, innerHeight); fx.N.base = Math.max(19, Math.min(30, Math.min(innerWidth * 1.3, innerHeight) * 0.036)); };

  // --- posições (com ou sem ctx.entities) ---
  fx.ent = (id) => state.ents.get(id) || null;
  fx.view = (id) => { const v = ctx.entities?.get?.(id); return v && v.obj ? v : null; };
  fx.height = (id) => { const v = fx.view(id); if (v && v.height > 0) return v.height; const e = fx.ent(id); return (e && e.kind === 'mob' && MONSTERS[e.def]?.height) || 1.8; };
  fx.radius = (id) => { const e = fx.ent(id); return (e && e.kind === 'mob' && MONSTERS[e.def]?.radius) || 0.55; };
  fx.family = (id) => { const e = fx.ent(id); return e && e.kind === 'mob' ? MONSTERS[e.def]?.sfx || 'beast' : 'human'; };
  /** pés; devolve false se a entidade não existe */
  fx.feet = (id, out) => {
    const v = fx.view(id); if (v) { out.copy(v.obj.position); return true; }
    const e = fx.ent(id); if (!e) return false; out.set(e.x, H(e.x, e.z), e.z); return true;
  };
  fx.center = (id, out) => {
    const v = fx.view(id); if (v && v.centerPos) { v.centerPos(out); return true; }
    if (!fx.feet(id, out)) return false; out.y += fx.height(id) * 0.55; return true;
  };
  fx.head = (id, out) => {
    const v = fx.view(id); if (v && v.headPos) { v.headPos(out); return true; }
    if (!fx.feet(id, out)) return false; out.y += fx.height(id) + 0.2; return true;
  };
  /** yaw de src olhando para dst (ou o rot atual) */
  fx.yaw = (src, dst) => { const a = fx.ent(src), b = dst && dst !== src ? fx.ent(dst) : null; if (a && b) { const dx = b.x - a.x, dz = b.z - a.z; if (dx * dx + dz * dz > 0.01) return Math.atan2(dx, dz); } return a ? a.rot : 0; };
  /** fator de detalhe por distância à câmera: 1 perto, 0 = não vale a pena desenhar */
  fx.lod = (x, z) => { const d = Math.hypot(x - camera.position.x, z - camera.position.z); return d < 26 ? 1 : d < 42 ? 0.5 : d < 60 ? 0.25 : 0; };
  fx.isSelf = (id) => !!id && id === state.selfId;
  fx.nearSelf = (x, z, r) => { const m = state.me(); return m ? Math.max(0, 1 - Math.hypot(m.x - x, m.z - z) / r) : 0; };
  fx.shake = (k, ms) => { if (k > 0.02 && state.settings.shake !== false) ctx.cam?.shake?.(Math.min(1, k), ms); };
  /** n partículas em função da qualidade e da distância */
  fx.n = (base, lod = 1, min = 1) => Math.max(min, Math.round(base * fx.P.scale * lod));

  // --- agenda (relógio do vfx) ---
  const timers = []; for (let i = 0; i < TIMERS; i++) timers.push({ at: 0, fn: null, own: 0 });
  /** executa fn daqui a `s` segundos; own = id de entidade (cancelável por fx.cancel) */
  fx.after = (s, fn, own = 0) => { if (s <= 0) { fn(); return; } for (const t of timers) if (!t.fn) { t.at = fx.now + s; t.fn = fn; t.own = own; return; } };
  fx.cancel = (own) => { for (const t of timers) if (t.fn && t.own === own) t.fn = null; };

  // --- emissores contínuos: fn(dt, u) chamado por frame até `dur`; taxa acumulada fica a cargo de `rate` ---
  const emitters = []; for (let i = 0; i < EMIT; i++) emitters.push({ fn: null, t0: 0, dur: 0, rate: 0, acc: 0, own: 0 });
  /** chama fn(u) `rate` vezes por segundo (já escalado pela qualidade) durante `dur` s */
  fx.emitter = (dur, rate, fn, own = 0) => { for (const e of emitters) if (!e.fn) { e.fn = fn; e.t0 = fx.now; e.dur = dur; e.rate = rate * Math.max(0.35, fx.P.scale); e.acc = 0; e.own = own; return e; } return null; };

  // --- seguidores: decalque/malha que acompanha uma entidade ---
  const follow = []; for (let i = 0; i < FOLLOW; i++) follow.push({ h: 0, kind: 0, id: 0, y: 0 }); const fv = new THREE.Vector3();
  fx.follow = (kind, h, id, y = 0) => { if (!h) return h; for (const f of follow) if (!f.h) { f.h = h; f.kind = kind; f.id = id; f.y = y; return h; } return h; }; // kind: 'd' decalque, 'm' malha, 'h' malha sobre a cabeça

  fx.screen = (c0, center, edge, life) => fx.M.put(5, 0, 0, 0, 0, 0, 0, 0, 0, 0, edge * 0.8, life, c0, c0, 0.4, 0.5, 0, 0, 0, center * 0.3);
  /** escurece a tela (preto) e sustenta por `life` s */
  fx.darken = (center, edge, life) => fx.M.put(5, 0, 0, 0, 0, 0, 0, 0, 0, 0, edge, life, 0x000000, 0x000000, -1, 0, 0, 0, 0, center);
  /** congelamento visual sutil: só o relógio dos efeitos anda devagar por `s` segundos reais (o jogo não para) */
  let slow = 0; fx.hold = (s) => { slow = Math.max(slow, Math.min(0.16, s)); };

  fx.update = (dt) => {
    dt = Math.min(Math.max(dt, 0), 0.25); if (slow > 0) { slow -= dt; dt *= 0.12; }
    fx.now += dt; const now = fx.now; U.uTime.value = now;
    if (!(state.selfId && fx.center(state.selfId, U.uSelf.value))) U.uSelf.value.copy(camera.position).setY(camera.position.y - 1);
    for (const t of timers) if (t.fn && t.at <= now) { const f = t.fn; t.fn = null; f(); }
    for (const e of emitters) { if (!e.fn) continue; const u = (now - e.t0) / e.dur; if (u >= 1) { e.fn = null; continue; } e.acc = Math.min(e.acc + dt * e.rate, 24); while (e.acc >= 1) { e.acc -= 1; e.fn(u); } }
    for (const f of follow) {
      if (!f.h) continue; const ok = f.kind === 'd' ? fx.D.ok(f.h) : fx.M.ok(f.h);
      if (!ok || !(f.kind === 'h' ? fx.head(f.id, fv) : fx.feet(f.id, fv))) { if (ok) (f.kind === 'd' ? fx.D : fx.M).kill(f.h); f.h = 0; continue; }
      if (f.kind === 'd') fx.D.move(f.h, fv.x, fv.z); else fx.M.move(f.h, fv.x, fv.y + f.y, fv.z);
    }
  };
  /** depois de toda a emissão do frame: sobe buffers */
  fx.flush = () => { const w = warm > 0; if (w) warm--; fx.P.update(fx.now, w); fx.D.update(fx.now, w); fx.M.update(fx.now, w); fx.K3.update(fx.now, w); fx.R.update(fx.now, w); fx.N.update(fx.now, w); };
  fx.clear = () => { for (const t of timers) t.fn = null; for (const e of emitters) e.fn = null; for (const f of follow) f.h = 0; fx.P.clear(); fx.D.clear(); fx.M.clear(); fx.K3.clear(); slow = 0; fx.R.clear(); fx.N.clear(); warm = 6; };
  fx.stats = () => {
    const m = [fx.P.mesh, fx.D.mesh, fx.M.mesh, fx.K3.mesh, fx.R.mesh, fx.N.mesh];
    return { particles: fx.P.alive(), particleCap: (BUDGET[fx.quality] || BUDGET.medium).particles, decals: fx.D.alive(), meshes: fx.M.alive(), solids: fx.K3.alive(), ribbons: fx.R.alive(), dropped: fx.P.dropped + fx.D.dropped + fx.M.dropped + fx.K3.dropped, drawCalls: m.filter((o) => o.visible).length, quality: fx.quality };
  };
  fx.setQuality(state.quality); fx.resize();
  return fx;
}
