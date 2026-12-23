// Módulo VFX. Contrato em docs/CONTRACTS.md. 6 draw calls no máximo:
//   partículas · decalques de chão · malhas de efeito · sólidos (espinhos, mãos, lâminas) · fitas de rastro · números de dano.
// Tudo é criado no init, reciclado em pools e animado no vertex shader; a CPU só escreve no nascimento de cada efeito.
import { SKILLS } from '../../shared/data/classes.js';
import { createEngine } from './engine.js';
import { createTools } from './tools.js';
import { createKnight } from './knight.js';
import { createMage } from './mage.js';
import { createAssassin } from './assassin.js';
import { createMobs } from './mobs.js';
import { createStatus } from './status.js';

const SPECIALS = new Set(['treant_slam', 'morvak_slam', 'morvak_sweep', 'morvak_roots', 'morvak_summon', 'morvak_enrage']);
let lastFrame = 0, fx = null, T = null, K = null, G = null, A = null, B = null, S = null;

export async function init(ctx) {
  if (!ctx.scene || !ctx.camera) { ctx.vfx = { spawn() {}, stats: () => ({ particles: 0, drawCalls: 0 }) }; return; } // core ainda é stub
  const { bus, state } = ctx; fx = createEngine(ctx); T = createTools(fx); K = createKnight(fx, T); G = createMage(fx, T); A = createAssassin(fx, T); B = createMobs(fx, T, G); S = createStatus(fx, T, G);
  let zones = 0, wasDead = false, liveAt = 0; const lastCast = { id: 0, x: 0, z: 0 };

  // O relógio do vfx só anda com frames, mas os eventos chegam em tempo real: com a aba em segundo plano (ou travada)
  // os efeitos se acumulariam e estourariam todos juntos na volta. Sem frame há 0,8 s, efeitos passageiros são descartados.
  const awake = () => performance.now() - lastFrame < 800, live = (ev, fn) => bus.on(ev, (m) => { if (awake()) fn(m); });

  live('s:cast', (m) => {
    const e = fx.ent(m.src); const o = { id: m.src, dstId: m.dst || 0, x: m.x ?? e?.x ?? 0, z: m.z ?? e?.z ?? 0, rot: e?.rot || 0, ms: m.ms, skill: m.skill };
    if (SPECIALS.has(m.skill)) B.special(o); else if (e && e.kind === 'mob') B.mobAttack(o);
    else if (SKILLS[m.skill]) {
      const ty = SKILLS[m.skill].type; if (ty === 'dash' || ty === 'blink') { lastCast.id = m.src; lastCast.x = o.x; lastCast.z = o.z; }
      if (ty !== 'aoe_target') (K[m.skill] || G[m.skill] || A[m.skill])?.(o); // áreas no alvo: tudo sai do s:tele amigo, que traz o centro
    }
  });
  live('s:hit', (m) => S.hit({ id: m.src, dstId: m.dst, dmg: m.dmg, crit: m.crit, kind: m.kind, skill: m.skill, abs: m.abs || 0 }));
  live('s:tele', (m) => B.telegraph({ id: m.src, skill: m.skill, shape: m.shape, x: m.x, z: m.z, rot: m.rot, r: m.r, angle: m.angle, w: m.w, ms: m.ms, friendly: m.friendly }));
  live('s:proj', (m) => B.projectile({ id: m.src, dstId: m.dst, skill: m.skill, ms: m.ms }));
  live('s:move', (m) => {
    const e = fx.ent(m.id); if (!e) return; let x = e.x, z = e.z;
    if (m.kind === 'teleport' && !m.skill) return; // só correção de posição
    if (Math.hypot(x - m.x, z - m.z) < 0.6 && lastCast.id === m.id) { x = lastCast.x; z = lastCast.z; } // o core pode já ter movido a entidade
    if (m.kind === 'teleport') G.veilJump({ id: m.id, x, z, tx: m.x, tz: m.z });
    else if (m.kind === 'dash') (m.skill === 'shadowstep' ? A.shadowDash : K.dash)({ id: m.id, x, z, tx: m.x, tz: m.z, ms: m.ms || 200 });
    else if (m.kind === 'knock') S.poof({ x, z, y: fx.H(x, z) - 0.5 });
  });
  bus.on('s:die', (m) => { B.cancelTele(m.id); S.dropEntity(m.id); if (awake()) S.die({ id: m.id }); if (m.id === state.selfId) wasDead = true; });
  bus.on('s:leave', (m) => { B.cancelTele(m.id); S.dropEntity(m.id); if (awake()) S.leave(m.id); });
  bus.on('s:enter', (m) => { if (!awake() || fx.now < liveAt || !m.e || m.e.dead) return; if (m.e.kind === 'mob') S.spawnIn({ id: m.e.id }); else if (m.e.kind === 'player') S.portal({ id: m.e.id }); });
  bus.on('s:buff', (m) => S.buff(m.id, m.buff, m.ms));
  live('s:levelup', (m) => S.levelup({ id: m.id }));
  live('s:loot', (m) => S.loot(m));
  live('s:xp', (m) => S.xp(m));
  bus.on('s:self', (m) => { if (wasDead && m.patch && m.patch.dead === false) { wasDead = false; fx.after(0.1, () => S.respawn({ id: state.selfId })); } });
  bus.on('target:changed', (m) => S.target(m?.id || 0));
  bus.on('zone:loading', () => clear());
  bus.on('s:zone', () => { clear(); liveAt = fx.now + 0.5; const first = zones++ === 0, dead = wasDead; wasDead = !!state.self?.dead; fx.after(0.35, () => (first || dead ? S.respawn : S.portal)({ id: state.selfId })); });
  bus.on('quality:changed', (m) => fx.setQuality(m?.quality || state.quality));
  addEventListener('resize', fx.resize);

  function clear() { fx.clear(); T.clear(); B.clear(); S.clear(); }
  const alias = { slam: (o) => B.IMPACT.generic({ r: 4, shape: 'circle', angle: 1.6, w: 2, rot: 0, ...o }), hit: (o) => S.hit({ dmg: 0, kind: 'phys', ...o }), stun: (o) => S.buff(o.id, 'stun', o.ms ?? 1500), shock: (o) => fx.D.put(3, o.x, o.z, (o.scale ?? 1) * 4, 0, (o.ms ?? 600) / 1000, o.color ?? 0xffe0a0, o.color ?? 0x8a5a14, 1.1, 0.9, 0.28) };
  ctx.vfx = {
    /** spawn(nome, {x,y,z,id,dstId,color,scale,ms,rot,...}). Nomes: ver ctx.vfx.names. Devolve false se o nome não existir. */
    spawn(name, o = {}) {
      const q = { ...o }; if (q.id && q.x === undefined) { const e = fx.ent(q.id); if (e) { q.x = e.x; q.z = e.z; q.rot ??= e.rot; } } q.rot ??= 0;
      if (q.x === undefined && !q.id) return false; const f = alias[name] || K[name] || G[name] || A[name] || B[name] || S[name] || B.IMPACT[name]; if (typeof f !== 'function') return false; f(q); return true;
    },
    names: ['basic', 'cleave', 'charge', 'dash', 'dashEnd', 'whirl', 'warcry', 'execute', 'm_basic', 'blood_lance', 'veil_step', 'veilJump', 'thorn_crown', 'gilded_veil', 'eclipse', 'a_basic', 'twin_fang', 'shadowstep', 'shadowDash', 'knife_fan', 'vanish', 'thousand_cuts', 'mobAttack', 'projectile', 'projHit', 'telegraph', 'treant_slam', 'morvak_slam', 'morvak_sweep', 'morvak_roots', 'summon', 'enrage', 'slam', 'shock', 'hit', 'heal', 'levelup', 'die', 'loot', 'xp', 'portal', 'respawn', 'spawnIn', 'poof', 'stun'],
    stats: () => ({ ...fx.stats(), buffs: S.buffCount() }),
    clear, _fx: fx,
  };
}

export function update(dt) { if (!fx) return; lastFrame = performance.now(); const t0 = fx.now; fx.update(dt); const d = fx.now - t0;
  if (d > 0) { T.update(); B.update(d); S.update(d); } fx.flush(); // emissão contínua presa ao relógio do vfx: relógio parado, nada nasce
 }
