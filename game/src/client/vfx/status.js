// Retorno de combate (impactos, números), buffs persistentes, alvo, mortes, recompensas e chegadas.
import * as THREE from 'three';
import { ITEMS, RARITY } from '../../shared/data/items.js';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial } from './knight.js';
const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
const RANK = ['common', 'uncommon', 'rare', 'epic', 'legendary'];
const FAM = { // detritos do impacto e cores da morte
  beast: { st: 'drip', c0: 0xa01818, c1: 0x4a0808, d0: 0xb8c4d8, d1: 0x4a5468 }, bone: { st: 'shard', c0: 0xe0d6bc, c1: 0x9a8f78, d0: 0x9adfe6, d1: 0x2a6a74 },
  insect: { st: 'drip', c0: 0x9be83a, c1: 0x3a6a14, d0: 0xb6f06a, d1: 0x4a2a70 }, spirit: { st: 'mote', c0: 0xb8f6ff, c1: 0x1b9fe0, d0: 0xb8f6ff, d1: 0x1b9fe0 },
  wood: { st: 'splinter', c0: 0x9a7650, c1: 0x4a3524, d0: 0xc8f078, d1: 0x4a7a1c }, giant: { st: 'shard', c0: 0x7a8084, c1: 0x3a4144, d0: 0xa8ffe2, d1: 0x14a884 }, human: { st: 'drip', c0: 0xc02018, c1: 0x5a0808, d0: 0xffc890, d1: 0xa04018 },
};

export function createStatus(fx) {
  const { P, D, M, N, ctx } = fx; const state = ctx.state;
  const num = (id, text, c0, c1, k, crit, life, rise, side = 0) => { if (state.settings.dmgNumbers === false || !fx.head(id, a)) return; fx.center(id, b); a.y = Math.min(a.y, b.y + 2.2); N.add(text, a.x, a.y + 0.3, a.z, c0, c1, k, crit, life, rise); };

  const S = {
    /** o = {id(src), dstId, dmg, crit, kind, skill} */
    hit(o) {
      const { dstId, kind } = o; if (!fx.center(dstId, b)) return; const L = fx.lod(b.x, b.z); const toSelf = fx.isSelf(dstId), bySelf = fx.isSelf(o.id), mine = toSelf || bySelf; const dmg = Math.round(o.dmg || 0), crit = !!o.crit;
      if (kind === 'heal') { S.heal({ id: dstId }); if (mine && dmg > 0) num(dstId, '+' + dmg, 0xc8ffd0, 0x35c964, 1.05, 0, 1.1, 62); return; }
      if (kind === 'miss' || (kind !== 'heal' && !dmg)) { if (mine) num(dstId, 'Errou', 0xe4e6ec, 0x9098a8, 0.78, 0, 0.8, 40); if (L) radial(fx, ST.dust, fx.n(2, L), b.x, b.y, b.z, 0.5, 1.5, 0, 0.6, 0.5); return; }
      if (kind === 'poison') { if (L) { radial(fx, ST.bubble, fx.n(5, L), b.x, b.y, b.z, 0.2, 0.9, 0.3, 1.2, 1, -1, -1, 0.4); radial(fx, ST.miasma, fx.n(2, L), b.x, b.y, b.z, 0.1, 0.5, 0, 0.5, 0.8); } if (mine) num(dstId, '' + dmg, 0xc6ff6a, 0x9a4fd8, 0.86, 0, 0.9, 46); return; }
      if (mine) {
        if (toSelf) num(dstId, '-' + dmg, crit ? 0xffb0a0 : 0xff8a7a, 0xe01a1a, crit ? 1.35 : 1.0, crit ? 1 : 0, 0.95, 50);
        else if (crit) num(dstId, dmg + '!', 0xfff0a0, 0xff8a14, 1.45, 1, 1.15, 78); else num(dstId, '' + dmg, 0xffffff, kind === 'magic' ? 0x9adfff : 0xd8d2c8, 1.0, 0, 0.9, 58);
        // o core já treme em críticos e dano recebido e escurece a borda no passe final; aqui só o que falta (golpe comum; borda vermelha na rota direta, sem pós)
        if (toSelf) { const mx = state.self?.maxHp || 120; const direct = state.quality === 'low' || (state.quality === 'medium' && state.isTouch); if (direct && dmg / mx > 0.05) fx.screen(0xb00c0c, 0, Math.min(0.5, 0.2 + dmg / mx), 0.4); } else if (!crit) fx.shake(0.08, 90);
      }
      if (!L) return;
      // ponto de impacto: superfície do corpo voltada para o atacante
      let dx = 0, dz = 1; if (o.id && fx.center(o.id, c)) { dx = b.x - c.x; dz = b.z - c.z; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; }
      const r = fx.radius(dstId), hgt = fx.height(dstId), x = b.x - dx * r * 0.7, z = b.z - dz * r * 0.7, y = hgt > 3 ? Math.min(b.y, (c.y || b.y) + 0.5) : b.y; const F = FAM[fx.family(dstId)] || FAM.beast; const sz = (mine ? 1 : 0.7) * (crit ? 1.55 : 1) * (hgt > 3 ? 1.3 : 1); const magic = kind === 'magic';
      const h0 = magic ? 0xe0fbff : 0xfff4dc, h1 = magic ? 0x2fb0e8 : toSelf ? 0xff4a28 : 0xffa838;
      P.emit(ST.flash, b.x, b.y, b.z, 0, 0, 0, (0.5 + r * 0.5) * (crit ? 1.25 : 1), h0, h0); // clarão branco sobre o corpo
      P.emit(ST.burst, x, y, z, 0, 0, 0, sz, h0, h1); if (crit) { P.emit(ST.flare, x, y, z, 0, 0, 0, 2.1, 0xffffff, h1); P.emit(ST.ring, x, y, z, 0, 0, 0, 1.4, h0, h1); }
      for (let i = fx.n((crit ? 20 : 11) * (mine ? 1 : 0.5), L, 2); i--;) { const s = rnd(4, crit ? 13 : 9), e = rnd(-0.7, 0.7), ca = Math.cos(e), sa = Math.sin(e); P.emit(i % 3 ? ST.spark : ST.sparkLong, x, y, z, (dx * ca - dz * sa) * s, rnd(-0.5, 4.5), (dz * ca + dx * sa) * s, crit ? 1.25 : 1, magic ? h0 : -1, magic ? h1 : -1); }
      const ds = ST[F.st]; for (let i = fx.n((crit ? 9 : 5), L); i--;) { const s = rnd(1, 4), e = rnd(-1.2, 1.2), ca = Math.cos(e), sa = Math.sin(e); P.emit(ds, x, y, z, (dx * ca - dz * sa) * s, rnd(0.5, 3.5), (dz * ca + dx * sa) * s, F.st === 'shard' ? 0.7 : 0.9, F.c0, F.c1); }
    },
    heal(o) { const o2 = o.id && fx.feet(o.id, c) ? c : o; const { x, y = fx.H(x, z), z } = o2; const c0 = o.color ?? 0x9dffb0, c1 = o.color ?? 0x3fd36a; radial(fx, ST.cross, fx.n(9, 1, 4), x, y + 0.5, z, 0.3, 1.1, 0.9, 2.2, 1, c0, c1, 0.6); radial(fx, ST.mote, fx.n(16), x, y + 0.2, z, 0.2, 1, 1, 3, 0.9, c0, c1, 0.7); D.put(DK.GLOW, x, z, 1.6, 0, 0.8, c0, c1, 0.8, 1, 0.3, 0, 0); M.put(MK.HELIX, x, y, z, 0, 0, 0, 0.7, 0.5, 2.1, 1.3, 0.85, c0, c1, 1.0, 1, 0.14, 4, 0); },

    levelup(o) {
      const id = o.id; if (id ? !fx.feet(id, c) : (c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z), false)) return; const { x, y, z } = c; const L = fx.lod(x, z); if (!L) return; const fo = (k, h, yy) => (id ? fx.follow(k, h, id, yy) : h);
      fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 1.15, 1.35, 9, 0.8, 1.9, 0xffcc60, 0xff9a1c, 1.15, 1)); fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.45, 0.55, 12, 0.3, 1.4, 0xffeeb8, 0xffc050, 1.4, 1));
      fo('d', D.put(DK.RUNES, x, z, 2.8, 0, 2.4, 0xffd468, 0xf89820, 1.3, 1, 1.1, 0, 1, true)); D.put(DK.SHOCK, x, z, 6, 0, 0.8, 0xffc850, 0xd08018, 1.3, 1, 0.25, 0, 1);
      for (let i = 0; i < 2; i++) fo('m', M.put(MK.HELIX, x, y, z, 0, 0, 0, 1.35, 0.7, 4.2, 1.7, 1.7, 0xffd880, 0xff9a20, 1.6, 1, 0.24, 5.5, i * Math.PI));
      for (let i = 0; i < 3; i++) fx.after(i * 0.28, () => D.put(DK.SHOCK, x, z, 3.4, 0, 0.55, 0xfff0c0, 0xffb040, 1.0, 1, 0.2, 0, 0));
      P.emit(ST.burst, x, y + 1.1, z, 0, 0, 0, 3.2, 0xfffbe8, COL.gold); P.emit(ST.flare, x, y + 1.2, z, 0, 0, 0, 4, 0xffffff, COL.gold);
      radial(fx, ST.mote, fx.n(44, L), x, y + 0.6, z, 2, 8, 2, 8, 1.3); radial(fx, ST.rune, fx.n(10, L, 4), x, y + 0.4, z, 0.6, 2.2, 1.6, 3.6, 1.3); fx.emitter(1.5, 50 * L, () => { if (id && fx.feet(id, c)) { /* acompanha */ } P.emit(ST.orbitMote, c.x, c.y, c.z, rnd(0.6, 1.5), rnd(2, 4.5), Math.random() * TAU, 1.1); P.emit(ST.twinkle, c.x + rnd(-1.4, 1.4), c.y + rnd(0.2, 3), c.z + rnd(-1.4, 1.4), 0, 0.6, 0); });
      if (fx.isSelf(id)) { fx.screen(0xffd070, 0.1, 0.26, 0.6); fx.shake(0.25, 300); }
    },

    /** dissolução em cinzas + alma */
    die(o) {
      const id = o.id; if (!fx.feet(id, c)) return; const x = c.x, y = c.y, z = c.z, L = fx.lod(x, z); if (!L) return; const h = fx.height(id), r = fx.radius(id), fam = fx.family(id), F = FAM[fam], boss = h > 5, k = Math.min(3, 0.7 + h * r * 0.22), t0 = boss ? 1.5 : 0.55, dur = boss ? 1.8 : 0.9;
      const rec = deaths[(di = (di + 1) % deaths.length)]; rec.id = id; rec.x = x; rec.y = y; rec.z = z; rec.h = h; rec.r = r; rec.F = F;
      radial(fx, ST.dust, fx.n(6 * k, L), x, y + 0.2, z, 0.8, 2.2, 0.1, 0.6, k * 0.8); P.emit(ST.glow, x, y + h * 0.4, z, 0, 0, 0, 1 + k * 0.5, F.d0, F.d1);
      fx.after(t0, () => {
        const flat = Math.min(h * 0.5, 2.2);
        fx.emitter(dur, 70 * k * L, () => { const q = Math.random() * TAU, d = Math.sqrt(Math.random()) * (r + 0.35); const px = x + Math.sin(q) * d, pz = z + Math.cos(q) * d, py = y + rnd(0.05, flat); P.emit(ST.ashUp, px, py, pz, rnd(-0.4, 0.4), rnd(0.4, 1.6), rnd(-0.4, 0.4), 1.25); if (Math.random() < 0.5) P.emit(ST.ember, px, py, pz, rnd(-0.3, 0.3), rnd(0.6, 1.8), rnd(-0.3, 0.3), 0.95, F.d0, F.d1); if (Math.random() < 0.12) P.emit(ST.smoke, px, py, pz, 0, 0.7, 0, 0.8 * k, 0x5c5854, 0x24211f); });
        D.put(DK.SCORCH, x, z, r + 0.9, 0, 2.6, F.d0, F.d1, 0.6, 1, 0, 0, 0);
      });
      fx.after(t0 + dur * 0.35, () => { P.emit(ST.soul, x, y + 0.5 + r * 0.3, z, 0, 0.9, 0, 1.1 + k * 0.45, F.d0, F.d1); P.emit(ST.glow, x, y + 0.6, z, 0, 0.8, 0, 1.1, F.d0, F.d1); radial(fx, ST.mote, fx.n(8, L), x, y + 0.5, z, 0.2, 0.9, 1, 2.4, 1, F.d0, F.d1); });
      if (boss) { fx.shake(0.7 * Math.min(1, fx.nearSelf(x, z, 40) * 2), 900); fx.after(t0 + 0.9, () => { M.put(MK.PILLAR, x, y, z, 0, 0, 0, 2, 2.6, 16, 0.3, 1.8, 0xdafff0, 0x1fbf94, 1.3, 1); D.put(DK.SHOCK, x, z, 14, 0, 1.1, 0xb8ffe6, 0x0a5a4c, 1.4, 0.9, 0.25, 0, 1); radial(fx, ST.soul, fx.n(12, 1, 6), x, y + 1.5, z, 1, 5, 1, 4, 1.4, F.d0, F.d1); radial(fx, ST.ember, fx.n(80), x, y + 1, z, 2, 12, 2, 9, 1.8, F.d0, F.d1); radial(fx, ST.dust, fx.n(24), x, y + 0.4, z, 4, 12, 0.4, 1.6, 2); fx.shake(0.8 * fx.nearSelf(x, z, 50), 700); }); }
    },
    /** cadáver sumiu: última lufada */
    leave(id) { for (const d of deaths) if (d.id === id) { d.id = 0; const L = fx.lod(d.x, d.z); if (L) { radial(fx, ST.ashUp, fx.n(26, L), d.x, d.y + 0.2, d.z, 0.2, 1.2, 0.4, 1.8, 1.2, -1, -1, d.r + 0.3); radial(fx, ST.smoke, fx.n(6, L), d.x, d.y + 0.3, d.z, 0.2, 0.8, 0.3, 0.9, 0.9, -1, -1, d.r); } return; } },

    /** o = {x,y,z | from, gold, items:[{item,qty}]} */
    loot(o) {
      if (!(o.from && fx.feet(o.from, c))) { const d = deaths.find((q) => q.id && q.id === o.from); if (d) c.set(d.x, d.y, d.z); else if (o.x !== undefined) c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z); else return; }
      const x = c.x, y = c.y + 0.35, z = c.z; let best = -1; for (const it of o.items || []) best = Math.max(best, RANK.indexOf(ITEMS[it.item]?.rarity)); const gold = o.gold || 0;
      fx.after(0.3, () => {
        for (let i = Math.min(16, Math.ceil(Math.sqrt(gold) * 1.8)); i-- > 0;) { const q = Math.random() * TAU, s = rnd(0.8, 2.2); P.emit(ST.coin, x, y, z, Math.sin(q) * s, rnd(4.5, 6.5), Math.cos(q) * s, 1, -1, -1, rnd(0, 0.18)); }
        if (gold) { P.emit(ST.flare, x, y + 0.2, z, 0, 0, 0, 1, 0xffffff, COL.gold); radial(fx, ST.twinkle, fx.n(6, 1, 3), x, y, z, 0.6, 1.8, 1, 3); }
        if (best < 0) return; const col = parseInt(RARITY[RANK[best]].color.slice(1), 16); const n = Math.min(5, (o.items || []).length);
        for (let i = 0; i < n; i++) { const col2 = parseInt((RARITY[ITEMS[o.items[i].item]?.rarity]?.color || '#ffffff').slice(1), 16), q = Math.random() * TAU, dl = 0.12 + i * 0.09, vx = Math.sin(q) * 1.1, vz = Math.cos(q) * 1.1, lf = 1.35, k = 1 + best * 0.12; P.emit(ST.itemGlow, x, y, z, vx, 5.4, vz, k * 1.2, col2, col2, dl, lf); P.emit(ST.item, x, y, z, vx, 5.4, vz, k, 0xffffff, col2, dl, lf); }
        radial(fx, ST.twinkle, fx.n(8 + best * 7, 1, 4), x, y, z, 0.6, 2.4, 1.5, 4.5, 1.1, 0xffffff, col);
        D.put(DK.GLOW, x, z, 1.5 + best * 0.35, 0, 1.5, col, col, 0.75, 1, 0.4, 0, 0); if (best >= 2) { M.put(MK.PILLAR, x, y - 0.35, z, 0, 0, 0, 0.14 + best * 0.06, 0.2 + best * 0.07, 4 + best * 1.6, 0.4, 1.0 + best * 0.3, col, col, 1.0 + best * 0.12, 1); D.put(DK.SHOCK, x, z, 2.2 + best * 0.5, 0, 0.6, col, col, 1.1, 1, 0.25, 0, 1); } if (best === 4) fx.screen(col, 0, 0.3, 0.7);
      });
    },
    xp(o) {
      const n = Math.max(3, Math.min(14, Math.round((o.amount || 10) / 8))); if (!(o.from && fx.center(o.from, c))) { const d = deaths.find((q) => q.id && q.id === o.from); if (d) c.set(d.x, d.y + 0.5, d.z); else if (o.x !== undefined) c.set(o.x, (o.y ?? fx.H(o.x, o.z)) + 0.8, o.z); else c.y = NaN; }
      if (c.y === c.y) radial(fx, ST.xp, n, c.x, c.y, c.z, 1.4, 3.4, 0.6, 3, 1, -1, -1, 0.3, 0.25);
      if (o.amount > 0) fx.after(0.95, () => num(state.selfId, '+' + o.amount + ' XP', 0xe6d8ff, 0x9a70ff, 0.74, 0, 1.15, 44));
    },

    /** chegada por portal (ciano) / renascer na Chama (âmbar) / surgimento de monstro */
    portal(o) { arrive(o, 0xc8f8ff, 0x1c9fe0, false); }, respawn(o) { arrive(o, 0xffe0a8, 0xff7a20, true); },
    spawnIn(o) { const id = o.id; if (!fx.feet(id, c)) return; const L = fx.lod(c.x, c.z); if (!L) return; const F = FAM[fx.family(id)], r = fx.radius(id), h = fx.height(id); radial(fx, ST.smoke, fx.n(7, L), c.x, c.y + 0.3, c.z, 0.4, 1.4, 0.3, 1.2, 0.7 + r * 0.5, 0x5c5854, 0x201e1c); radial(fx, ST.ashUp, fx.n(12, L), c.x, c.y + 0.1, c.z, 0.2, 1, 0.5, 2, 1, -1, -1, r + 0.3); radial(fx, ST.mote, fx.n(8, L), c.x, c.y + h * 0.4, c.z, 0.5, 2, 0, 1.5, 1, F.d0, F.d1); D.put(DK.GLOW, c.x, c.z, r + 1, 0, 0.7, F.d0, F.d1, 0.6, 1, 0.2, 0, 0); },
    poof(o) { const y = o.y ?? fx.H(o.x, o.z); radial(fx, ST.smoke, fx.n(10), o.x, y + 0.8, o.z, 0.5, 2, 0, 1.2, 1.1); radial(fx, ST.ash, fx.n(18), o.x, y + 0.9, o.z, 0.8, 3, 0, 2.4, 1.1); },

    // --- anel de alvo ---
    target(id) {
      D.kill(ring); ring = 0; ringId = id || 0; const e = id && fx.ent(id); if (!e) return;
      const col = e.kind === 'npc' ? [0xffe6a0, 0xffa82a] : e.kind === 'player' ? [0xb8dcff, 0x2f86ff] : [0xff9a80, 0xff2214];
      ring = D.put(DK.TARGET, e.x, e.z, (fx.radius(id) + 0.32) * 1.22, 0, 1e6, col[0], col[1], 1.35, 0.75, 0, 0, 2, true);
    },

    // --- buffs ---
    buff(id, buff, ms) {
      const key = id + ':' + buff; let r = buffs.get(key); if (ms <= 0) { if (r) endBuff(key, r); return; }
      const def = AURA[buff]; if (!def) return; if (r) { r.end = fx.now + ms / 1000; if (buff === 'stun') { M.kill(r.h); r.h = 0; } } else { r = { id, def, end: fx.now + ms / 1000, h: 0, acc: 0, buff }; buffs.set(key, r); } if (def.start) def.start(r, ms / 1000);
    },
    dropEntity(id) { for (const [k, r] of buffs) if (r.id === id) endBuff(k, r); if (ringId === id) S.target(0); },
    update(dt) {
      if (ring && !(ringId === state.targetId && fx.feet(ringId, c) && !fx.ent(ringId)?.dead)) { D.kill(ring); ring = 0; } else if (ring) D.move(ring, c.x, c.z);
      for (const [k, r] of buffs) {
        if (fx.now >= r.end || !fx.feet(r.id, c)) { endBuff(k, r); continue; } const L = fx.lod(c.x, c.z); if (r.def.keep) r.def.keep(r, L); if (!L) continue;
        r.acc = Math.min(3, r.acc + dt * r.def.rate * L * Math.max(0.4, P.scale)); while (r.acc >= 1) { r.acc--; r.def.tick(r, c.x, c.y, c.z); }
      }
    },
    clear() { buffs.clear(); ring = 0; ringId = 0; for (const d of deaths) d.id = 0; },
    buffCount: () => buffs.size,
  };
  let ring = 0, ringId = 0, di = 0; const deaths = []; for (let i = 0; i < 24; i++) deaths.push({ id: 0, x: 0, y: 0, z: 0, h: 1, r: 1, F: null }); const buffs = new Map();
  function endBuff(k, r) { buffs.delete(k); if (r.h) { M.kill(r.h); D.kill(r.d || 0); r.h = 0; } if (r.d) { D.kill(r.d); r.d = 0; } }
  /** decalque persistente renovado (sobrevive a despejo por falta de slot) */
  const keepRing = (r, kind, size, c0, c1, inten, p0, L) => { if (!L) { if (r.d) { D.kill(r.d); r.d = 0; } return; } if (!r.d || !D.ok(r.d)) r.d = D.put(kind, c.x, c.z, size, 0, Math.max(0.3, r.end - fx.now), c0, c1, inten, 1, p0, 0, fx.isSelf(r.id) || r.buff === 'enrage' ? 1 : 0, true); else D.move(r.d, c.x, c.z); };
  const AURA = {
    warcry: { rate: 11, keep: (r, L) => keepRing(r, DK.RUNES, 1.25, 0xffd98a, 0xc87a18, 0.75, 0.7, fx.isSelf(r.id) || L === 1 ? L : 0), tick: (r, x, y, z) => { if (Math.random() < 0.72) P.emit(ST.orbitMote, x, y + rnd(0, 0.6), z, rnd(0.55, 0.9), rnd(0.7, 1.5), Math.random() * TAU, 0.75); else P.emit(ST.ember, x + rnd(-0.5, 0.5), y + 0.1, z + rnd(-0.5, 0.5), 0, 0.8, 0, 0.8, 0xffe0a0, 0xff9a20); } },
    poison: { rate: 13, tick: (r, x, y, z) => { const h = fx.height(r.id), R0 = fx.radius(r.id), q = Math.random() * TAU, d = rnd(0.2, R0 + 0.15); const px = x + Math.sin(q) * d, pz = z + Math.cos(q) * d, u = Math.random(); if (u < 0.6) P.emit(ST.bubble, px, y + rnd(0.2, h * 0.8), pz, 0, rnd(0.2, 0.7), 0, 1); else if (u < 0.85) P.emit(ST.miasma, px, y + rnd(0.2, h * 0.7), pz, 0, 0.3, 0, 0.75); else P.emit(ST.drip, px, y + h * 0.6, pz, 0, 0.3, 0, 0.8); } },
    regen: { rate: 7, tick: (r, x, y, z) => P.emit(Math.random() < 0.4 ? ST.cross : ST.mote, x + rnd(-0.6, 0.6), y + rnd(0.1, 1), z + rnd(-0.6, 0.6), 0, rnd(0.5, 1.2), 0, 0.85, 0x9dffb0, 0x3fd36a) },
    enrage: { rate: 70, keep: (r, L) => keepRing(r, DK.GLOW, fx.radius(r.id) * 2.8, 0xff4a20, 0xa00804, 1.1, 0.9, L), tick: (r, x, y, z) => { const h = fx.height(r.id), R0 = fx.radius(r.id), q = Math.random() * TAU, d = rnd(R0 * 0.75, R0 * 1.35), px = x + Math.sin(q) * d, pz = z + Math.cos(q) * d, k = 0.8 + R0 * 0.35, u = Math.random(); if (u < 0.55) P.emit(ST.ember, px, y + rnd(0.1, h * 0.9), pz, 0, rnd(1, 2.6), 0, k, 0xffa070, 0xff1c0c); else if (u < 0.85) P.emit(ST.fire, px, y + rnd(0.1, h * 0.75), pz, 0, rnd(0.9, 2.2), 0, k * rnd(0.8, 1.3), 0xff7a28, 0xb01804); else P.emit(ST.smoke, px, y + rnd(0.3, h), pz, 0, 1, 0, k * 0.9, 0x40100c, 0x140606); } },
    stun: { rate: 5, start: (r, s) => { if (!fx.head(r.id, a)) return; const k = 0.75 + fx.radius(r.id) * 0.35; r.h = fx.follow('h', M.put(MK.STARS, a.x, a.y, a.z, 0, 0, 0, 0.42 * k, 0.42 * k, 0.34 * k, 0, s, 0xfff2a8, 0xffb020, 1.2, 0), r.id); }, tick: (r) => { if (fx.head(r.id, a)) P.emit(ST.twinkle, a.x + rnd(-0.4, 0.4), a.y + rnd(0, 0.25), a.z + rnd(-0.4, 0.4), 0, 0.2, 0, 0.6); } },
  };
  function arrive(o, c0, c1, fire) {
    const id = o.id; if (id) { if (!fx.feet(id, c)) return; } else c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z); const { x, y, z } = c, L = fx.lod(x, z); if (!L) return; const fo = (k, h) => (id ? fx.follow(k, h, id) : h);
    fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 1.1, 0.8, 6.5, 0.15, 1.1, c0, c1, 1.15, 1)); for (let i = 0; i < 3; i++) fo('m', M.put(MK.HELIX, x, y, z, 0, 0, 0, 1.3, 0.35, 3.4, 1.2, 1.1, c0, c1, 1.3, 1, 0.26, -6, i * TAU / 3));
    fo('d', D.put(DK.RUNES, x, z, 2.3, 0, 1.7, c0, c1, 1.5, 1, -1.6, 0, 1, true)); D.put(DK.SHOCK, x, z, 4, 0, 0.6, c0, c1, 1.1, 1, 0.25, 0, 0); P.emit(ST.burst, x, y + 1, z, 0, 0, 0, 2.2, 0xffffff, c1);
    radial(fx, ST.mote, fx.n(30, L), x, y + 0.8, z, 1.5, 5, 0, 5, 1.1, c0, c1); radial(fx, ST.rune, fx.n(7, L, 3), x, y + 0.5, z, 0.6, 1.8, 1, 2.6, 1.1, c0, c1); radial(fx, ST.ashUp, fx.n(22, L), x, y + 0.2, z, 0.4, 2, 0.5, 3, 1.1); if (fire) radial(fx, ST.fire, fx.n(16, L), x, y + 0.3, z, 0.4, 1.6, 1, 4, 1.3);
    fx.emitter(0.9, 45 * L, () => P.emit(ST.orbitMote, x, y, z, rnd(0.5, 1.4), rnd(1.5, 4), Math.random() * TAU, 1, c0, c1));
  }
  return S;
}
