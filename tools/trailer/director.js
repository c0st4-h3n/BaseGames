// Direção de cena, do lado da página: câmera, marcação dos atores e registro dos sons pedidos pelo jogo.
(() => {
  const T = window.__T = { t: 0, sfx: [], rec: false, cam: null, shake: 0, shk: 0 };
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
  T.ease = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); }; T.soft = (x) => { x = clamp(x); return x * x * (3 - 2 * x); }; T.out = (x) => 1 - (1 - clamp(x)) ** 3; T.clamp = clamp; T.mix = mix;
  const v3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
  /** câmera de A a B: {p:[x,y,z], l:[x,y,z], f:fov}. y é a altura acima do terreno quando `g` não é falso. */
  T.move = (A, B, dur, ease = 'soft') => (t) => { const k = (T[ease] || ((x) => clamp(x)))(t / dur); return { p: v3(A.p, B.p, k), l: v3(A.l, B.l, k), f: mix(A.f ?? 45, B.f ?? A.f ?? 45, k), r: mix(A.r || 0, B.r || 0, k) }; };
  T.lin = (x) => clamp(x);
  T.ground = (x, z) => __game.world.heightAt(x, z);
  // chamado pelo SfxPlayer remendado
  const loops = []; let L = null;
  window.__TRSFX = null;
  T.log = (name, o, P) => { if (!T.rec) return null; const e = { name, at: T.t + Math.max(0, o.delay || 0), t: T.t, vol: o.vol ?? 1, pitch: o.pitch ?? 1, exact: o.exact ? 1 : 0, gap: o.gap ?? 45, bus: o.bus, wet: o.wet, prio: o.prio, gain: P.gain, pan: P.pan, far: P.far }; T.sfx.push(e); return { stop: (f = 0.05) => { e.stop = T.t + f; } }; };

  T.install = () => {
    const g = window.__game, cam = g.cam, base = cam.update.bind(cam);
    cam.shake = (i, ms = 250) => { T.shk = Math.min(1, Math.max(T.shk, i)); T.shkD = 1000 / Math.max(120, ms); };
    cam.update = (dt, ...a) => {
      base(dt, ...a); if (!T.cam) return;
      const c = T.cam(T.t), C = g.camera, y = (q) => q[1]; C.position.set(c.p[0], y(c.p), c.p[2]);
      const h = 0.012 * (T.hand ?? 0.5), tt = T.t; C.lookAt(c.l[0] + Math.sin(tt * 1.1) * h * 8, y(c.l) + Math.sin(tt * 1.7 + 1) * h * 6, c.l[2] + Math.sin(tt * 0.9 + 2) * h * 8);
      if (c.r) C.rotateZ(c.r);
      if (T.shk > 0.01) { const s = T.shk * T.shk * (T.shakeK ?? 1), q = tt * 34; C.position.x += (Math.sin(q * 1.1) + Math.sin(q * 2.3 + 1)) * 0.09 * s; C.position.y += (Math.sin(q * 1.7 + 2) + Math.sin(q * 2.9)) * 0.08 * s; C.rotateZ((Math.sin(q * 0.9 + 4) + Math.sin(q * 2.1)) * 0.012 * s); T.shk = Math.max(0, T.shk - dt * (T.shkD || 3) * Math.max(0.25, T.shk)); }
      if (Math.abs(C.fov - c.f) > 1e-3) { C.fov = c.f; C.updateProjectionMatrix(); } C.updateMatrixWorld();
    };
  };
  /** esconde placas de nome e números de dano */
  T.plates = (on) => { __game.core.overlay.visible = on; };
  const W = () => window.__SIM;
  T.me = () => { const id = __game.state.selfId; return W().players.get(id); };
  T.Z = () => W().zones[T.me().zone];
  T.mods = async () => { const b = new URL('./src/shared/sim/', location.href).href; const [pl, co, wo, mo, ch] = await Promise.all(['players', 'combat', 'world', 'mobs', 'character'].map((n) => import(b + n + '.js'))); T.pl = pl; T.co = co; T.wo = wo; T.mo = mo; T.ch = ch; T.MON = (await import(new URL('./src/shared/data/monsters.js', location.href).href)).MONSTERS; };
  /** Coloca o jogador num ponto exato (sim e cliente juntos). */
  T.place = (x, z, rot = 0) => { const p = T.me(), m = __game.state.me(); p.x = m.x = m.sx = m.px = x; p.z = m.z = m.sz = m.pz = z; p.rot = m.rot = m.srot = m.prot = rot; p.moveBudget = 12; p.lockUntil = 0; p.lockFrom = null; __game.core.player.stop(); };
  T.warp = (e, x, z, rot) => { e.x = x; e.z = z; if (rot !== undefined) e.rot = rot; T.wo.emit(W().zones[e.zone], { t: 'move', id: e.id, x, z, rot: e.rot, ms: 0, kind: 'teleport' }); };
  T.toZone = (zone, x, z, rot) => T.pl.enterZone(W(), T.me(), zone, x, z, rot);
  /** Tira todos os monstros comuns de perto (longe do quadro) e põe o elenco pedido. */
  T.clear = (x, z, r) => { const Z = T.Z(); for (const m of Z.mobs.slice()) if (Math.hypot(m.x - x, m.z - z) < r) { m.spawn = null; T.wo.removeEnt(W(), Z, m); } };
  T.mob = (kind, x, z, rot = 0, o = {}) => { const Z = T.Z(), e = W().spawnMob(Z, { monster: kind, fixed: [[x, z]], x, z, r: 0 }, 0); e.spawn = null; e.rot = rot; e.wanderAt = 1e12; T.warp(e, x, z, rot); Object.assign(e, o); return e; };
  T.skill = (slot, target, rot) => { const p = T.me(); if (target) p.target = target.id; p.cds[slot] = 0; p.gcdUntil = 0; p.busyUntil = 0; p.mp = p.maxMp; const r = T.co.useSkill(W(), p, slot, rot); T.ch.flushSelf(p); return r; };
  T.faceTo = (e, a) => Math.atan2(a.x - e.x, a.z - e.z);
  T.look = (rot) => { __game.state.me().rot = rot; T.me().rot = rot; };
  T.immortal = () => { T.me().protectUntil = 1e15; };
  T.bots = () => window.__AI?.list || [];
  const BEST = { knight: ['greatsword_ember', 'helm_knight', 'chest_knight'], mage: ['staff_eye', 'crown_halo', 'robe_gold'], assassin: ['dagger_gold', 'mask_gold', 'garb_shadow'] };
  /** Veste um bot com o conjunto pedido (ou o melhor da classe) e o sobe de nível. */
  T.dress = (b, items = BEST[b.cls], look = {}) => { b.level = 10; Object.assign(b.look, look); ['weapon', 'helm', 'chest'].forEach((s, i) => { b.equip[s] = items[i] ? { uid: b.nextUid++, item: items[i], qty: 1 } : null; }); T.ch.gearChanged(W(), b); T.ch.recalc(b); b.hp = b.maxHp; b.mp = b.maxMp; };
  /** Leva um bot para a zona do jogador, parado no lugar. */
  T.post = (b, x, z, rot = 0) => { T.pl.enterZone(W(), b, T.me().zone, x, z, rot); const q = b.brain; Object.assign(q, { state: b.zone === 'bastiao' ? 'pose' : 'stay', until: 1e15, goal: null, path: null, mob: 0, face: null, raid: null, escort: null, bye: 1e15, dodge: null }); b.sitting = false; b.rot = rot; b.protectUntil = 0; };
  T.fight = (b, m) => { const q = b.brain; q.state = 'fight'; q.mob = m.id; q.goal = q.path = null; q.stuckAt = W().time; q.skillAt = 0; q.thinkAt = 0; b.target = m.id; b.protectUntil = 0; b.mp = b.maxMp; };
  T.aggro = (m, p = T.me()) => { m.threat.set(p.id, 1); m.wake = true; };
  /** Chefe desperto, mas parado, até o primeiro especial. */
  T.hold = (m) => { T.aggro(m); m.busyUntil = 1e15; };
  /** Força o especial `i` do chefe no próximo passo da simulação. */
  T.special = (m, i) => { if (!m.spAt) { m.spAt = m.m.specials.map(() => 1e15); m.used = {}; } m.spAt = m.spAt.map(() => 1e15); m.spAt[i] = 0; m.busyUntil = 0; m.nextAtk = W().time + 5000; };
  T.away = () => { for (const b of T.bots()) if (b.zone === T.me().zone) T.pl.enterZone(W(), b, T.me().zone === 'bosque' ? 'bastiao' : 'bosque', 0, T.me().zone === 'bosque' ? -9 : -156, 0); };
  T.after = (s, fn) => T.wo.after(W(), s * 1000, fn);
  T.ent = (e) => __game.state.ents.get(e.id);
  T.hero = () => { const m = __game.state.me(), y = T.ground(m.x, m.z); return [m.x, y, m.z]; };
})();
