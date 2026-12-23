// Retorno de combate (impactos, números), buffs persistentes, alvo, mortes, recompensas e chegadas.
import * as THREE from 'three';
import { ITEMS } from '../../shared/data/items.js';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial } from './tools.js';
const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
const RANK = ['common', 'uncommon', 'rare', 'epic', 'legendary'];
const FAM = { // detritos do impacto (st, c0, c1) e brilho da morte (d0, d1)
  beast: { st: 'drip', c0: 0xb01018, c1: 0x42060a, d0: 0xff6a50, d1: COL.bloodMid }, bone: { st: 'gilt', c0: 0xd8a848, c1: 0x4a3a22, d0: COL.goldHot, d1: COL.goldMid },
  insect: { st: 'blackBlood', c0: 0x6a080e, c1: 0x1c0406, d0: COL.bone, d1: COL.boneMid }, spirit: { st: 'drip', c0: 0xe0141c, c1: 0x7a060c, d0: 0xff7a60, d1: COL.blood },
  wood: { st: 'splinter', c0: 0x7a6a60, c1: 0x382e2c, d0: 0xff7a60, d1: COL.bloodMid }, giant: { st: 'shard', c0: 0x5a5050, c1: 0x2c2627, d0: 0xffa070, d1: COL.blood }, human: { st: 'drip', c0: 0xc01018, c1: 0x4a060a, d0: COL.goldHot, d1: COL.gold },
};
/** raridade lida só em osso, ouro e sangue */
const RCOL = { common: COL.boneMid, uncommon: COL.bone, rare: COL.gold, epic: 0xff3a30, legendary: COL.goldHot };

export function createStatus(fx, T, G) {
  const { P, D, M, N, ctx } = fx, K3 = fx.K3; const state = ctx.state;
  // rajadas (Mil Cortes, Redemoinho): números seguidos no mesmo alvo abrem em leque em vez de empilhar
  const FAN = [0, 0.62, -0.62, 0.32, -0.9, 0.95, -0.3], fan = { id: 0, t: -9, n: 0 };
  const num = (id, text, c0, c1, k, crit, life, rise) => { if (state.settings.dmgNumbers === false || !fx.head(id, a)) return; fx.center(id, b); a.y = Math.min(a.y, b.y + 2.2);
    if (fan.id === id && fx.now - fan.t < 0.45) fan.n++; else { fan.id = id; fan.n = 0; } fan.t = fx.now; const e = ctx.camera.matrixWorld.elements, f = FAN[fan.n % 7] * Math.min(1.6, a.distanceTo(ctx.camera.position) * 0.1); a.x += e[0] * f; a.z += e[2] * f; a.y += Math.abs(f) * -0.18;
    N.add(text, a.x, a.y + 0.3, a.z, c0, c1, k, crit, life, rise); };

  const S = {
    /** o = {id(src), dstId, dmg, crit, kind, skill} */
    hit(o) {
      const { dstId, kind } = o; if (!fx.center(dstId, b)) return; const L = fx.lod(b.x, b.z); const toSelf = fx.isSelf(dstId), bySelf = fx.isSelf(o.id), mine = toSelf || bySelf; const dmg = Math.round(o.dmg || 0), crit = !!o.crit;
      if (kind === 'heal') { S.heal({ id: dstId }); if (mine && dmg > 0) num(dstId, '+' + dmg, COL.goldHot, COL.gold, 1.05, 0, 1.1, 62); return; }
      if (o.abs > 0) { // o Véu Dourado bebe o golpe: aro, auréola e lascas de ouro
        if (L) { P.emit(ST.ring, b.x, b.y, b.z, 0, 0, 0, 1.5, COL.goldHot, COL.gold); P.emit(ST.halo, b.x, b.y, b.z, 0, 0, 0, 1.5); radial(fx, ST.gilt, fx.n(9, L), b.x, b.y, b.z, 1.5, 4.5, 0, 3); }
        if (!dmg) { if (mine) num(dstId, 'Absorvido', COL.goldHot, COL.goldMid, 0.8, 0, 0.9, 44); return; }
      }
      if (kind === 'miss' || (kind !== 'heal' && !dmg)) { if (mine) num(dstId, 'Errou', 0xb8ac98, 0x7a6e5e, 0.78, 0, 0.8, 40); if (L) radial(fx, ST.dust, fx.n(2, L), b.x, b.y, b.z, 0.5, 1.5, 0, 0.6, 0.5); return; }
      if (kind === 'poison' || kind === 'bleed') { const bl = kind === 'bleed'; if (L) { radial(fx, bl ? ST.drip : ST.blackBlood, fx.n(bl ? 8 : 6, L), b.x, b.y, b.z, 0.5, 2, 0.5, 2.6, 1); radial(fx, bl ? ST.bloodMist : ST.miasma, fx.n(2, L), b.x, b.y, b.z, 0.1, 0.5, 0, 0.5, 0.8); } if (mine) num(dstId, (toSelf ? '-' : '') + dmg, 0xff5a4a, 0x9a0a12, 0.84, 0, 0.9, 46); return; }
      if (mine) {
        if (toSelf) num(dstId, '-' + dmg, crit ? 0xff8a78 : 0xff5444, 0xb80a14, crit ? 1.35 : 1.0, crit ? 1 : 0, 0.95, 50);
        else if (crit) num(dstId, dmg + '!', 0xffeeb4, 0xe89a1c, 1.45, 1, 1.15, 78); else num(dstId, '' + dmg, 0xfaf4e6, 0xc8bca2, 1.0, 0, 0.9, 58);
        // o core já treme em críticos e dano recebido e escurece a borda no passe final; aqui só o que falta (golpe comum; borda vermelha na rota direta, sem pós)
        if (toSelf) { const mx = state.self?.maxHp || 120; const direct = state.quality === 'low' || (state.quality === 'medium' && state.isTouch); if (direct && dmg / mx > 0.05) fx.screen(0xb00c0c, 0, Math.min(0.5, 0.2 + dmg / mx), 0.4); } else if (!crit) fx.shake(0.08, 90);
      }
      if (!L) return;
      // ponto de impacto: superfície do corpo voltada para o atacante
      let dx = 0, dz = 1; if (o.id && fx.center(o.id, c)) { dx = b.x - c.x; dz = b.z - c.z; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; }
      const r = fx.radius(dstId), hgt = fx.height(dstId), x = b.x - dx * r * 0.7, z = b.z - dz * r * 0.7, y = hgt > 3 ? Math.min(b.y, (c.y || b.y) + 0.5) : b.y; const F = FAM[fx.family(dstId)] || FAM.beast; const sz = (mine ? 1 : 0.7) * (crit ? 1.55 : 1) * (hgt > 3 ? 1.3 : 1);
      const h0 = toSelf ? 0xffe0d4 : COL.bone, h1 = toSelf ? COL.blood : COL.gold;
      P.emit(ST.flash, b.x, b.y, b.z, 0, 0, 0, (0.5 + r * 0.5) * (crit ? 1.25 : 1), h0, h0); // clarão branco sobre o corpo
      P.emit(ST.burst, x, y, z, 0, 0, 0, sz, h0, h1); if (crit) { P.emit(ST.flare, x, y, z, 0, 0, 0, 2.0, COL.bone, h1); P.emit(ST.ring, x, y, z, 0, 0, 0, 1.4, h0, h1); }
      for (let i = fx.n((crit ? 20 : 11) * (mine ? 1 : 0.5), L, 2); i--;) { const s = rnd(4, crit ? 13 : 9), e = rnd(-0.7, 0.7), ca = Math.cos(e), sa = Math.sin(e); P.emit(i % 3 ? ST.spark : ST.sparkLong, x, y, z, (dx * ca - dz * sa) * s, rnd(-0.5, 4.5), (dz * ca + dx * sa) * s, crit ? 1.25 : 1, toSelf ? 0xff9a80 : -1, toSelf ? COL.blood : -1); }
      const ds = ST[F.st]; for (let i = fx.n((crit ? 9 : 5), L); i--;) { const s = rnd(1, 4), e = rnd(-1.2, 1.2), ca = Math.cos(e), sa = Math.sin(e); P.emit(ds, x, y, z, (dx * ca - dz * sa) * s, rnd(0.5, 3.5), (dz * ca + dx * sa) * s, F.st === 'shard' ? 0.7 : 1, F.c0, F.c1); }
    },
    heal(o) { const o2 = o.id && fx.feet(o.id, c) ? c : o; const { x, y = fx.H(x, z), z } = o2; const c0 = o.color ?? COL.goldHot, c1 = o.color ?? COL.gold; radial(fx, ST.cross, fx.n(9, 1, 4), x, y + 0.5, z, 0.3, 1.1, 0.9, 2.2, 1, c0, c1, 0.6); radial(fx, ST.mote, fx.n(16), x, y + 0.2, z, 0.2, 1, 1, 3, 0.9, c0, c1, 0.7); D.put(DK.GLOW, x, z, 1.6, 0, 0.8, c0, c1, 0.8, 1, 0.3, 0, 0); M.put(MK.HELIX, x, y, z, 0, 0, 0, 0.7, 0.5, 2.1, 1.3, 0.85, c0, c1, 1.0, 1, 0.14, 4, 0); },

    levelup(o) {
      const id = o.id; if (id ? !fx.feet(id, c) : (c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z), false)) return; const { x, y, z } = c; const L = fx.lod(x, z); if (!L) return; const fo = (k, h, yy) => (id ? fx.follow(k, h, id, yy) : h);
      fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.95, 1.1, 10, 0.8, 1.9, COL.gold, COL.goldDeep, 0.8, 1)); fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.32, 0.4, 13, 0.3, 1.5, COL.gold, COL.goldMid, 0.5, 1));
      fo('m', M.put(MK.DISC, x, y + 3.5, z, 0, 0, 0, 0.4, 3.0, 0, 1.3, 2.2, COL.goldHot, COL.goldMid, 1.15, 1, 0, 4, 0, 1), 3.5); // o sol negro coroa quem ascende
      fo('d', D.put(DK.RUNES, x, z, 2.9, 0, 2.5, COL.goldHot, COL.goldMid, 1.2, 1, 1.1, 0, 1, true)); D.put(DK.SHOCK, x, z, 6, 0, 0.8, COL.gold, COL.goldDeep, 1.1, 1, 0.2, 0, 1);
      for (let i = 0; i < 2; i++) fo('m', M.put(MK.HELIX, x, y, z, 0, 0, 0, 1.35, 0.7, 4.2, 1.7, 1.7, COL.goldHot, COL.goldMid, 1.3, 1, 0.2, 5.5, i * Math.PI));
      for (let i = 0; i < 3; i++) fx.after(i * 0.28, () => D.put(DK.SHOCK, x, z, 3.4, 0, 0.55, COL.goldHot, COL.gold, 0.9, 1, 0.16, 0, 0));
      P.emit(ST.burst, x, y + 1.1, z, 0, 0, 0, 2.6, COL.bone, COL.gold); radial(fx, ST.gilt, fx.n(20, L), x, y + 1, z, 1.5, 5, 3, 8, 1.1); radial(fx, ST.petal, fx.n(16, L), x, y + 1.2, z, 1.5, 5, 1, 4, 1.1);
      radial(fx, ST.mote, fx.n(44, L), x, y + 0.6, z, 2, 8, 2, 8, 1.3); radial(fx, ST.rune, fx.n(10, L, 4), x, y + 0.4, z, 0.6, 2.2, 1.6, 3.6, 1.3); fx.emitter(1.5, 50 * L, () => { if (id && fx.feet(id, c)) { /* acompanha */ } P.emit(ST.orbitMote, c.x, c.y, c.z, rnd(0.6, 1.5), rnd(2, 4.5), Math.random() * TAU, 1.1); P.emit(ST.twinkle, c.x + rnd(-1.4, 1.4), c.y + rnd(0.2, 3), c.z + rnd(-1.4, 1.4), 0, 0.6, 0); });
      if (fx.isSelf(id)) { fx.screen(COL.gold, 0.04, 0.22, 0.6); fx.shake(0.25, 300); }
    },

    /** dissolução em cinzas + alma */
    die(o) {
      const id = o.id; if (!fx.feet(id, c)) return; const x = c.x, y = c.y, z = c.z, L = fx.lod(x, z); if (!L) return; const h = fx.height(id), r = fx.radius(id), fam = fx.family(id), F = FAM[fam], boss = h > 5, k = Math.min(3, 0.7 + h * r * 0.22), t0 = boss ? 1.5 : 0.55, dur = boss ? 1.8 : 0.9;
      const rec = deaths[(di = (di + 1) % deaths.length)]; rec.id = id; rec.x = x; rec.y = y; rec.z = z; rec.h = h; rec.r = r; rec.F = F;
      radial(fx, ST.dust, fx.n(6 * k, L), x, y + 0.2, z, 0.8, 2.2, 0.1, 0.6, k * 0.8); P.emit(ST.glow, x, y + h * 0.4, z, 0, 0, 0, 1 + k * 0.5, F.d0, F.d1);
      fx.after(t0, () => {
        const flat = Math.min(h * 0.5, 2.2);
        fx.emitter(dur, 70 * k * L, () => { const q = Math.random() * TAU, d = Math.sqrt(Math.random()) * (r + 0.35); const px = x + Math.sin(q) * d, pz = z + Math.cos(q) * d, py = y + rnd(0.05, flat); P.emit(ST.ashUp, px, py, pz, rnd(-0.4, 0.4), rnd(0.4, 1.6), rnd(-0.4, 0.4), 1.25); if (Math.random() < 0.5) P.emit(ST.ember, px, py, pz, rnd(-0.3, 0.3), rnd(0.6, 1.8), rnd(-0.3, 0.3), 0.95, F.d0, F.d1); if (Math.random() < 0.12) P.emit(ST.smoke, px, py, pz, 0, 0.7, 0, 0.8 * k, 0x3a3030, 0x141012); });
        D.put(DK.SCORCH, x, z, r + 0.9, 0, 2.6, F.d0, F.d1, 0.6, 1, 0, 0, 0);
      });
      fx.after(t0 + dur * 0.35, () => { P.emit(ST.soul, x, y + 0.5 + r * 0.3, z, 0, 0.9, 0, 1.0 + k * 0.4); P.emit(ST.halo, x, y + 0.5 + r * 0.3, z, 0, 0.9, 0, 1.0 + k * 0.3, COL.goldHot, COL.goldMid, 0, 1.7); if (fam !== 'bone') D.put(DK.BLOOD, x, z, r + 0.9, r * 9, 3.4, 0x9a0c14, 0x2a0306, 1, 0, 0, 0, 0); P.emit(ST.glow, x, y + 0.6, z, 0, 0.8, 0, 1.1, F.d0, F.d1); radial(fx, ST.mote, fx.n(8, L), x, y + 0.5, z, 0.2, 0.9, 1, 2.4, 1, F.d0, F.d1); });
      if (boss) { fx.shake(0.7 * Math.min(1, fx.nearSelf(x, z, 40) * 2), 900); fx.after(t0 + 0.9, () => { M.put(MK.PILLAR, x, y, z, 0, 0, 0, 1.8, 2.3, 16, 0.3, 1.9, COL.goldHot, COL.blood, 0.9, 1); M.put(MK.DISC, x, y + 7.5, z, 0, 0, 0, 1, 7, 0, 1.4, 2.6, COL.goldHot, COL.goldMid, 1.2, 1, 0, 2.4, 0, 2); radial(fx, ST.petal, fx.n(50), x, y + 3, z, 2, 9, 1, 6, 1.8); D.put(DK.SHOCK, x, z, 14, 0, 1.1, COL.goldHot, COL.bloodMid, 1.2, 0.9, 0.25, 0, 1); radial(fx, ST.soul, fx.n(12, 1, 6), x, y + 1.5, z, 1, 5, 1, 4, 1.4); radial(fx, ST.ember, fx.n(80), x, y + 1, z, 2, 12, 2, 9, 1.8, F.d0, F.d1); radial(fx, ST.dust, fx.n(24), x, y + 0.4, z, 4, 12, 0.4, 1.6, 2); fx.shake(0.8 * fx.nearSelf(x, z, 50), 700); }); }
    },
    /** cadáver sumiu: última lufada */
    leave(id) { for (const d of deaths) if (d.id === id) { d.id = 0; const L = fx.lod(d.x, d.z); if (L) { radial(fx, ST.ashUp, fx.n(26, L), d.x, d.y + 0.2, d.z, 0.2, 1.2, 0.4, 1.8, 1.2, -1, -1, d.r + 0.3); radial(fx, ST.smoke, fx.n(6, L), d.x, d.y + 0.3, d.z, 0.2, 0.8, 0.3, 0.9, 0.9, -1, -1, d.r); } return; } },

    /** o = {x,y,z | from, gold, items:[{item,qty}]} */
    loot(o) {
      if (!(o.from && fx.feet(o.from, c))) { const d = deaths.find((q) => q.id && q.id === o.from); if (d) c.set(d.x, d.y, d.z); else if (o.x !== undefined) c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z); else return; }
      const x = c.x, y = c.y + 0.35, z = c.z; let best = -1; for (const it of o.items || []) best = Math.max(best, RANK.indexOf(ITEMS[it.item]?.rarity)); const gold = o.gold || 0;
      fx.after(0.3, () => {
        for (let i = Math.min(16, Math.ceil(Math.sqrt(gold) * 1.8)); i-- > 0;) { const q = Math.random() * TAU, s = rnd(0.8, 2.2); P.emit(ST.coin, x, y, z, Math.sin(q) * s, rnd(4.5, 6.5), Math.cos(q) * s, 1, -1, -1, rnd(0, 0.18)); }
        if (gold) { P.emit(ST.flare, x, y + 0.2, z, 0, 0, 0, 1, COL.bone, COL.gold); radial(fx, ST.twinkle, fx.n(6, 1, 3), x, y, z, 0.6, 1.8, 1, 3); }
        if (best < 0) return; const col = RCOL[RANK[best]]; const n = Math.min(5, (o.items || []).length);
        for (let i = 0; i < n; i++) { const col2 = RCOL[ITEMS[o.items[i].item]?.rarity] ?? COL.bone, q = Math.random() * TAU, dl = 0.12 + i * 0.09, vx = Math.sin(q) * 1.1, vz = Math.cos(q) * 1.1, lf = 1.35, k = 1 + best * 0.12; P.emit(ST.itemGlow, x, y, z, vx, 5.4, vz, k * 1.2, col2, col2, dl, lf); P.emit(ST.item, x, y, z, vx, 5.4, vz, k, COL.bone, col2, dl, lf); }
        radial(fx, ST.twinkle, fx.n(8 + best * 7, 1, 4), x, y, z, 0.6, 2.4, 1.5, 4.5, 1.1, COL.bone, col);
        D.put(DK.GLOW, x, z, 1.5 + best * 0.35, 0, 1.5, col, col, 0.75, 1, 0.4, 0, 0); if (best >= 2) { M.put(MK.PILLAR, x, y - 0.35, z, 0, 0, 0, 0.14 + best * 0.06, 0.2 + best * 0.07, 4 + best * 1.6, 0.4, 1.0 + best * 0.3, col, col, 1.0 + best * 0.12, 1); D.put(DK.SHOCK, x, z, 2.2 + best * 0.5, 0, 0.6, col, col, 1.1, 1, 0.25, 0, 1); } if (best === 4) fx.screen(col, 0, 0.3, 0.7);
      });
    },
    xp(o) {
      const n = Math.max(3, Math.min(14, Math.round((o.amount || 10) / 8))); if (!(o.from && fx.center(o.from, c))) { const d = deaths.find((q) => q.id && q.id === o.from); if (d) c.set(d.x, d.y + 0.5, d.z); else if (o.x !== undefined) c.set(o.x, (o.y ?? fx.H(o.x, o.z)) + 0.8, o.z); else c.y = NaN; }
      if (c.y === c.y) radial(fx, ST.xp, n, c.x, c.y, c.z, 1.4, 3.4, 0.6, 3, 1, -1, -1, 0.3, 0.25);
      if (o.amount > 0) fx.after(0.95, () => num(state.selfId, '+' + o.amount + ' XP', 0xf4e6bc, 0xc89a3c, 0.74, 0, 1.15, 44));
    },

    /** chegada pelo aro de eclipse / renascer na Chama / surgimento de monstro */
    portal(o) { arrive(o, COL.goldHot, COL.goldMid, false); }, respawn(o) { arrive(o, COL.goldHot, COL.gold, true); },
    spawnIn(o) { const id = o.id; if (!fx.feet(id, c)) return; const L = fx.lod(c.x, c.z); if (!L) return; const F = FAM[fx.family(id)], r = fx.radius(id), h = fx.height(id); radial(fx, ST.shadow, fx.n(7, L), c.x, c.y + 0.3, c.z, 0.4, 1.4, 0.3, 1.2, 0.7 + r * 0.5); radial(fx, ST.ashUp, fx.n(12, L), c.x, c.y + 0.1, c.z, 0.2, 1, 0.5, 2, 1, -1, -1, r + 0.3); radial(fx, ST.mote, fx.n(8, L), c.x, c.y + h * 0.4, c.z, 0.5, 2, 0, 1.5, 1, F.d0, F.d1); D.put(DK.GLOW, c.x, c.z, r + 1, 0, 0.7, F.d0, F.d1, 0.6, 1, 0.2, 0, 0); },
    poof(o) { const y = o.y ?? fx.H(o.x, o.z); radial(fx, ST.shadow, fx.n(10), o.x, y + 0.8, o.z, 0.5, 2, 0, 1.2, 1.1); radial(fx, ST.ash, fx.n(18), o.x, y + 0.9, o.z, 0.8, 3, 0, 2.4, 1.1); },

    // --- anel de alvo ---
    target(id) {
      D.kill(ring); ring = 0; ringId = id || 0; const e = id && fx.ent(id); if (!e) return;
      const col = e.kind === 'npc' ? [COL.goldHot, COL.gold] : e.kind === 'player' ? [COL.bone, COL.boneMid] : [0xff7a60, 0xe0101a];
      ring = D.put(DK.TARGET, e.x, e.z, (fx.radius(id) + 0.32) * 1.22, 0, 1e6, col[0], col[1], 1.35, 0.75, 0, 0, 2, true);
    },

    // --- buffs ---
    buff(id, buff, ms) {
      const key = id + ':' + buff; let r = buffs.get(key); const was = !!r; if (ms <= 0) { if (r) endBuff(key, r); return; }
      const def = AURA[buff]; if (!def) return; if (r) { r.end = fx.now + ms / 1000; if (buff === 'stun') { M.kill(r.h); r.h = 0; } } else { r = { id, def, end: fx.now + ms / 1000, h: 0, acc: 0, buff }; buffs.set(key, r); } if (def.start) def.start(r, ms / 1000, was);
    },
    dropEntity(id) { for (const [k, r] of buffs) if (r.id === id) endBuff(k, r, true); if (ringId === id) S.target(0); },
    update(dt) {
      if (ring && !(ringId === state.targetId && fx.feet(ringId, c) && !fx.ent(ringId)?.dead)) { D.kill(ring); ring = 0; } else if (ring) D.move(ring, c.x, c.z);
      for (const [k, r] of buffs) {
        const here = fx.feet(r.id, c); if (fx.now >= r.end || !here) { endBuff(k, r, !here); continue; } const L = fx.lod(c.x, c.z); if (r.def.keep) r.def.keep(r, L); if (!L) continue;
        r.acc = Math.min(3, r.acc + dt * r.def.rate * L * Math.max(0.4, P.scale)); while (r.acc >= 1) { r.acc--; r.def.tick(r, c.x, c.y, c.z); }
      }
    },
    clear() { buffs.clear(); ring = 0; ringId = 0; for (const d of deaths) d.id = 0; },
    buffCount: () => buffs.size,
  };
  let ring = 0, ringId = 0, di = 0; const deaths = []; for (let i = 0; i < 24; i++) deaths.push({ id: 0, x: 0, y: 0, z: 0, h: 1, r: 1, F: null }); const buffs = new Map();
  function endBuff(k, r, quiet) { buffs.delete(k); if (r.h) { M.kill(r.h); r.h = 0; } if (r.d) { D.kill(r.d); r.d = 0; } if (!quiet && r.def.stop) r.def.stop(r); }
  /** decalque persistente renovado (sobrevive a despejo por falta de slot) */
  const keepRing = (r, kind, size, c0, c1, inten, p0, L) => { if (!L) { if (r.d) { D.kill(r.d); r.d = 0; } return; } if (!r.d || !D.ok(r.d)) r.d = D.put(kind, c.x, c.z, size, 0, Math.max(0.3, r.end - fx.now), c0, c1, inten, 1, p0, 0, fx.isSelf(r.id) || r.buff === 'enrage' ? 1 : 0, true); else D.move(r.d, c.x, c.z); };
  const body = (r, x, y, z, k = 0.15) => { const q = Math.random() * TAU, d = rnd(0.2, fx.radius(r.id) + k); a.set(x + Math.sin(q) * d, y + rnd(0.2, 0.85) * fx.height(r.id), z + Math.cos(q) * d); return a; };
  const AURA = {
    warcry: { rate: 10, keep: (r, L) => keepRing(r, DK.RUNES, 1.25, COL.goldHot, COL.goldMid, 0.7, 0.7, fx.isSelf(r.id) || L === 1 ? L : 0), tick: (r, x, y, z) => { if (Math.random() < 0.72) P.emit(ST.orbitMote, x, y + rnd(0, 0.6), z, rnd(0.55, 0.9), rnd(0.7, 1.5), Math.random() * TAU, 0.7); else P.emit(ST.petal, x + rnd(-0.5, 0.5), y + 0.2, z + rnd(-0.5, 0.5), 0, 2, 0, 0.6); } },
    poison: { rate: 11, tick: (r, x, y, z) => { const q = body(r, x, y, z); if (Math.random() < 0.7) P.emit(ST.blackBlood, q.x, q.y, q.z, rnd(-0.3, 0.3), 0.6, rnd(-0.3, 0.3), 1); else P.emit(ST.miasma, q.x, q.y, q.z, 0, 0.3, 0, 0.75); } },
    bleed: { rate: 13, tick: (r, x, y, z) => { const q = body(r, x, y, z); P.emit(ST.drip, q.x, q.y, q.z, rnd(-0.7, 0.7), rnd(0, 1.2), rnd(-0.7, 0.7), 0.95); if (Math.random() < 0.05) D.put(DK.BLOOD, q.x, q.z, 0.55, Math.random() * TAU, 2, 0xb01018, 0x30040a, 1, 0, 0, 0, 0); } },
    slow: { rate: 9, keep: (r, L) => keepRing(r, DK.SIGIL, (fx.radius(r.id) + 0.55) / 0.7, COL.gold, COL.goldDeep, 0.7, 0, L), start: (r, s, was) => { if (was || K3.alive() > 34 || !fx.feet(r.id, b)) return; const R0 = fx.radius(r.id) + 0.35, n = P.scale < 0.5 ? 3 : 5; for (let i = 0; i < n; i++) { const q = i / n * TAU, X = b.x + Math.sin(q) * R0, Z = b.z + Math.cos(q) * R0; K3.spike(X, fx.H(X, Z), Z, q + Math.PI / 2, 0, 0.09, 0.9 + R0 * 0.3, 0.42, Math.min(1.6, s), COL.gold, 0x2a2223, 1.1, 0.2, 0.1 + i * 0.03); } }, tick: (r, x, y, z) => P.emit(ST.shadow, x + rnd(-0.6, 0.6), y + 0.15, z + rnd(-0.6, 0.6), 0, 0.1, 0, 0.55, 0x0a0708, 0x7a4a18) },
    gilded_veil: { rate: 9, start: (r, s, was) => { if (!fx.feet(r.id, b)) return; M.kill(r.h); r.h = fx.follow('m', M.put(MK.SHELL, b.x, b.y, b.z, 0, 0, 0, 0.92, 2.3, 0, 0, s + 0.1, COL.goldHot, COL.goldMid, 0.85, 0.8), r.id); if (was) return; P.emit(ST.ring, b.x, b.y + 1.1, b.z, 0, 0, 0, 1.6); radial(fx, ST.gilt, fx.n(14), b.x, b.y + 0.3, b.z, 0.6, 1.8, 2, 6, 0.8); D.put(DK.SHOCK, b.x, b.z, 2.6, 0, 0.5, COL.gold, COL.goldDeep, 0.9, 0.9, 0.2, 0, 0); }, keep: (r, L) => keepRing(r, DK.RUNES, 1.2, COL.goldHot, COL.goldMid, 0.6, 1.2, L), tick: (r, x, y, z) => P.emit(ST.orbitMote, x, y + rnd(0.1, 1.4), z, rnd(0.8, 1.0), rnd(0.2, 0.7), Math.random() * TAU, 0.6), stop: (r) => G.veilShatter(r.id) },
    stealth: { rate: 8, keep: (r, L) => keepRing(r, DK.SIGIL, 0.95 / 0.7, COL.goldMid, COL.goldDeep, 0.5, 0, fx.isSelf(r.id) ? L : 0), tick: (r, x, y, z) => { const q = body(r, x, y, z, -0.2); if (fx.isSelf(r.id) || Math.random() < 0.3) P.emit(Math.random() < 0.6 ? ST.shadow : ST.petalBlack, q.x, q.y, q.z, rnd(-0.2, 0.2), 0.2, rnd(-0.2, 0.2), 0.42, 0x0a0708, 0x9a6a20); }, stop: (r) => { if (fx.feet(r.id, b)) { radial(fx, ST.shadow, fx.n(9), b.x, b.y + 0.8, b.z, 0.8, 2.4, 0, 1, 1); radial(fx, ST.petalBlack, fx.n(8), b.x, b.y + 1, b.z, 1, 3, 0.4, 2, 0.9); } } },
    regen: { rate: 7, tick: (r, x, y, z) => P.emit(Math.random() < 0.35 ? ST.cross : ST.mote, x + rnd(-0.6, 0.6), y + rnd(0.1, 1), z + rnd(-0.6, 0.6), 0, rnd(0.5, 1.2), 0, 0.85) },
    enrage: { rate: 60, keep: (r, L) => keepRing(r, DK.GLOW, fx.radius(r.id) * 2.8, 0xff3a20, 0x8a0408, 0.9, 0.9, L), tick: (r, x, y, z) => { const h = fx.height(r.id), R0 = fx.radius(r.id), q = Math.random() * TAU, d = rnd(R0 * 0.75, R0 * 1.35), px = x + Math.sin(q) * d, pz = z + Math.cos(q) * d, k = 0.8 + R0 * 0.35, u = Math.random(); if (u < 0.5) P.emit(ST.ember, px, y + rnd(0.1, h * 0.9), pz, 0, rnd(1, 2.6), 0, k, 0xffa088, 0xf01810); else if (u < 0.68) P.emit(ST.petal, px, y + rnd(0.3, h), pz, rnd(-1, 1), rnd(0.5, 2), rnd(-1, 1), k * 0.8); else if (u < 0.8) P.emit(ST.drip, px, y + rnd(0.4, h), pz, 0, 0, 0, k); else P.emit(ST.shadow, px, y + rnd(0.2, h), pz, 0, 1, 0, k * 0.9); } },
    stun: { rate: 5, start: (r, s) => { if (!fx.head(r.id, a)) return; const k = 0.75 + fx.radius(r.id) * 0.35; r.h = fx.follow('h', M.put(MK.STARS, a.x, a.y, a.z, 0, 0, 0, 0.42 * k, 0.42 * k, 0.34 * k, 0, s, COL.goldHot, COL.gold, 1.1, 0), r.id); }, tick: (r) => { if (fx.head(r.id, a)) P.emit(ST.twinkle, a.x + rnd(-0.4, 0.4), a.y + rnd(0, 0.25), a.z + rnd(-0.4, 0.4), 0, 0.2, 0, 0.6); } },
  };
  function arrive(o, c0, c1, fire) {
    const id = o.id; if (id) { if (!fx.feet(id, c)) return; } else c.set(o.x, o.y ?? fx.H(o.x, o.z), o.z); const { x, y, z } = c, L = fx.lod(x, z); if (!L) return; const fo = (k, h, yy) => (id ? fx.follow(k, h, id, yy) : h);
    fo('m', M.put(MK.DISC, x, y + 1.75, z, 0, 0, 0, 0.3, 3.9, 0, 1.15, fire ? 1.0 : 1.25, c0, c1, 1.15, 1, 0, 3.2, 0, fire ? 0.0 : 0.9), 1.75); if (fire) fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.9, 0.65, 7, 0.15, 1.1, c0, c1, 0.75, 1)); else fo('m', M.put(MK.RIFT, x, y + 1.2, z, 0, 0, 0, 1.1, 1.9, 0, 0, 0.9, c0, c1, 1.2, 0), 1.2);
    for (let i = 0; i < 2; i++) fo('m', M.put(MK.HELIX, x, y, z, 0, 0, 0, 1.3, 0.35, 3.4, 1.2, 1.1, c0, c1, 1.0, 1, 0.18, -6, i * Math.PI)); fo('d', D.put(DK.RUNES, x, z, 2.4, 0, 1.8, c0, c1, 1.2, 1, -1.6, 0, 1, true)); D.put(DK.SHOCK, x, z, 4, 0, 0.6, c0, c1, 0.9, 1, 0.2, 0, 0);
    radial(fx, ST.mote, fx.n(22, L), x, y + 0.8, z, 1.5, 5, 0, 5, 1.1); radial(fx, ST.petal, fx.n(20, L), x, y + 1, z, 1.2, 4.5, 0.6, 4, 1.1); radial(fx, ST.petalBlack, fx.n(14, L), x, y + 0.8, z, 0.8, 3, 0.6, 3, 1.1); radial(fx, ST.rune, fx.n(5, L, 2), x, y + 0.5, z, 0.6, 1.8, 1, 2.6, 1.1); radial(fx, ST.ashUp, fx.n(16, L), x, y + 0.2, z, 0.4, 2, 0.5, 3, 1.1); if (fire) radial(fx, ST.fire, fx.n(12, L), x, y + 0.3, z, 0.4, 1.6, 1, 4, 1.1);
    fx.emitter(0.9, 45 * L, () => P.emit(ST.orbitMote, x, y, z, rnd(0.5, 1.4), rnd(1.5, 4), Math.random() * TAU, 1, c0, c1));
  }
  return S;
}
