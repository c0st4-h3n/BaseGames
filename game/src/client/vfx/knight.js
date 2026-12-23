// Habilidades do Cavaleiro Oco: ouro velho, brasa de sangue e cinza negra. Cada função recebe
// o = {id, dstId, x, z, y, rot, ms} e se sincroniza com o windup (o.ms).
import * as THREE from 'three';
import { SKILLS } from '../../shared/data/classes.js';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial, arcSpray } from './tools.js';
const D2R = Math.PI / 180, w = new THREE.Vector3();

export function createKnight(fx, T) {
  const { P, D, M, R } = fx, K3 = fx.K3, { at, trail } = T; let alt = 0;

  const K = {
    basic(o) {
      const ms = (o.ms ?? SKILLS.basic.windup) / 1000; const flip = (alt ^= 1); trail(o.id, ms - 0.17, ms + 0.12, 0xfff0d8, 0x96681e);
      fx.after(ms - 0.07, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; const roll = flip ? -0.5 : -0.66, y = o.y + 1.08;
        M.put(MK.SLASH, o.x, y, o.z, o.rot, -0.3, roll, 0.75, 2.4, -1.3, 2.6, 0.32, 0xf5d890, 0xb17b23, 1.6, 0.75); M.put(MK.SLASH, o.x, y, o.z, o.rot, -0.3, roll, 2.0, 2.5, -1.2, 2.4, 0.26, 0xfff4e0, 0xf5d483, 1.5, 1, 0, 0, 0, 0, 0.02);
        for (let i = fx.n(7, L); i--;) { const a = o.rot + rnd(-1, 1), s = Math.sin(a), c = Math.cos(a); P.emit(ST.ash, o.x + s * 2, y + (a - o.rot) * -0.8, o.z + c * 2, c * 3 + s, rnd(-1, 1), -s * 3 + c, 0.8); }
      }, o.id);
    },

    cleave(o) {
      const ms = (o.ms ?? SKILLS.cleave.windup) / 1000, arc = SKILLS.cleave.arc * D2R, ro = SKILLS.cleave.range + 0.75; trail(o.id, ms - 0.2, ms + 0.18, 0xf2d6a0, 0xecb050, 1.6);
      fx.after(ms - 0.1, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; const y = o.y + 1.0, a0 = -arc / 2 - 0.12, sw = arc + 0.24;
        M.put(MK.SLASH, o.x, y, o.z, o.rot, -0.2, -0.1, 1.0, ro, a0, sw, 0.52, 0xecb050, 0xc07e28, 2.0, 0.78, 0.25);
        M.put(MK.SLASH, o.x, y - 0.12, o.z, o.rot, -0.16, -0.06, 0.7, ro * 0.95, a0 - 0.1, sw + 0.1, 0.78, 0x8d857c, 0x2c2826, 1.0, 0.0, 0.5, 0, 0, 0, 0.03);
        M.put(MK.SLASH, o.x, y + 0.16, o.z, o.rot, -0.24, -0.16, 2.9, ro * 1.1, a0 + 0.15, sw - 0.2, 0.36, 0xf5d992, 0xecb050, 1.7, 1, 0, 0, 0, 0, 0.04);
        arcSpray(fx, ST.ash, fx.n(46, L), o.x, y, o.z, o.rot, a0, sw, 1.6, ro, 5, 2.2, 1.2, 0.13, 1.25);
        arcSpray(fx, ST.ember, fx.n(26, L), o.x, y, o.z, o.rot, a0, sw, 2, ro, 4.5, 2.5, 1.5, 0.13, 0.8);
        arcSpray(fx, ST.spark, fx.n(16, L), o.x, y, o.z, o.rot, a0, sw, 2.4, ro, 9, 4, 2.5, 0.12);
        arcSpray(fx, ST.dust, fx.n(9, L), o.x, o.y + 0.2, o.z, o.rot, a0, sw, 1.6, ro * 0.9, 3, 2, 0.6, 0.14, 0.75);
        if (fx.isSelf(o.id)) fx.shake(0.16, 160);
      }, o.id);
    },

    charge(o) { // preparo; o rastro propriamente dito vem do s:move (dash)
      const ms = (o.ms ?? SKILLS.charge.windup) / 1000; at(o); const L = fx.lod(o.x, o.z); if (!L) return; trail(o.id, ms * 0.5, ms + 0.5, 0xf5d78a, 0xc07e28, 1.5);
      M.put(MK.ORB, o.x, o.y + 1, o.z, 0, 0, 0, 0.5, 1.5, 0.08, 0, ms + 0.05, 0xecb050, 0x9a0b12, 0.8, 1);
      fx.emitter(ms, 60, () => { const a = Math.random() * TAU, r = rnd(1.2, 2); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + rnd(0.1, 1.6), o.z + Math.cos(a) * r, -Math.sin(a) * r * 3.6, rnd(-0.5, 0.8), -Math.cos(a) * r * 3.6); }, o.id);
      radial(fx, ST.dust, fx.n(7, L), o.x, o.y + 0.15, o.z, 0.6, 1.8, 0.1, 0.5, 0.7);
    },
    /** rastro da investida; o = {id, x,z (origem), tx,tz, ms} */
    dash(o) {
      const y0 = fx.H(o.x, o.z), dx = o.tx - o.x, dz = o.tz - o.z, len = Math.hypot(dx, dz) || 1, nx = dx / len, nz = dz / len, dur = Math.max(0.08, o.ms / 1000), L = fx.lod(o.tx, o.tz); if (!L) return;
      const yaw = Math.atan2(nx, nz); const rb = [R.open(1, 0.5, 0xecb050, 0xd00f18, 1.7, 0.5), R.open(1, 0.6, 0xecb050, 0x8a0a10, 1.4, 0.7), R.open(1, 0.3, 0xffe2b0, 0xecb050, 1.5, 0.06), R.open(1, 0.3, 0xffe2b0, 0xecb050, 1.5, 0.06)];
      radial(fx, ST.dust, fx.n(12, L), o.x, y0 + 0.2, o.z, 1, 3.2, 0.2, 1); D.put(DK.SHOCK, o.x, o.z, 2.4, 0, 0.4, 0xecb050, 0x8a0a10, 1.1, 0.9, 0.25, 0, 0);
      let last = 0, burn = 1.2; const t0 = fx.now;
      const step = () => {
        const u = Math.min(1, (fx.now - t0) / dur); let x = o.x + dx * u, z = o.z + dz * u;
        if (o.id && fx.feet(o.id, w)) { const pr = (w.x - o.x) * nx + (w.z - o.z) * nz; if (pr > 0.05 && Math.abs((w.x - o.x) * nz - (w.z - o.z) * nx) < 1.5) { x = w.x; z = w.z; } }
        const y = fx.H(x, z); const along = (x - o.x) * nx + (z - o.z) * nz;
        R.push(rb[0], x, y + 1.25, z); R.push(rb[1], x, y + 0.75, z); R.push(rb[2], x - nz * 0.42, y + 1.5, z + nx * 0.42); R.push(rb[3], x + nz * 0.42, y + 0.5, z - nx * 0.42);
        if (along > burn) { D.put(DK.CRATER, x, z, 1.35, 0, 1.6, 0xecb050, 0x9a0b12, 1.5, 1, 0, 0, 0); burn += 2.0; }
        const gap = 0.2 / Math.max(0.4, P.scale * L);
        for (; last < along; last += gap) {
          const px = o.x + nx * last, pz = o.z + nz * last, sd = rnd(-0.45, 0.45), bx = px + nz * sd, bz = pz - nx * sd;
          P.emit(ST.ashUp, bx, y + rnd(0.2, 1.7), bz, nx * 3 + nz * sd * 4, rnd(0, 1.2), nz * 3 - nx * sd * 4, 1.1); P.emit(ST.ember, bx, y + rnd(0.2, 1.6), bz, nx * 4 + rnd(-1, 1), rnd(0, 1.6), nz * 4 + rnd(-1, 1), 0.9);
          if (Math.random() < 0.55) P.emit(ST.shadow, bx, y + rnd(0.3, 1.2), bz, nx * 1.5, 0.4, nz * 1.5, 0.85); if (Math.random() < 0.7) P.emit(ST.fire, bx, y + rnd(0.2, 1.3), bz, nx * 6, 0.8, nz * 6, rnd(0.5, 1));
        }
        if (u < 1) { fx.after(0.001, step); return; }
        for (const h of rb) R.close(h); K.dashEnd({ id: o.id, x, z, rot: yaw });
      };
      step();
    },
    dashEnd(o) {
      const y = fx.H(o.x, o.z), L = fx.lod(o.x, o.z), fxx = o.x + Math.sin(o.rot) * 0.9, fz = o.z + Math.cos(o.rot) * 0.9;
      D.put(DK.SHOCK, fxx, fz, 4.4, 0, 0.55, 0xf0c67c, 0xc00d16, 1.5, 0.85, 0.3, 0, 1); D.put(DK.CRATER, fxx, fz, 2.0, 0, 2.2, 0xecb050, 0xa00b13, 1.5, 1);
      M.put(MK.WALL, fxx, y, fz, 0, 0, 0, 4.4, 0, 1.1, 0, 0.55, 0xf5cc64, 0x755117, 1.2, 0.7);
      M.put(MK.SLASH, o.x, y + 1.05, o.z, o.rot, -0.25, -0.35, 1, 3.1, -1.3, 2.6, 0.34, 0xecb050, 0xc07e28, 1.6, 0.85);
      P.emit(ST.burst, fxx, y + 1.0, fz, 0, 0, 0, 1.6); P.emit(ST.flare, fxx, y + 1.0, fz, 0, 0, 0, 1.6);
      radial(fx, ST.spark, fx.n(26, L), fxx, y + 0.7, fz, 4, 11, 1, 6); radial(fx, ST.ash, fx.n(26, L), fxx, y + 0.4, fz, 2, 6, 1, 4, 1.2); radial(fx, ST.dust, fx.n(12, L), fxx, y + 0.2, fz, 3, 6, 0.2, 0.9, 1.1); radial(fx, ST.shard, fx.n(9, L), fxx, y + 0.2, fz, 1.5, 4.5, 3, 6.5, 0.9);
      if (fx.isSelf(o.id)) fx.shake(0.42, 240);
    },

    whirl(o) {
      const S = SKILLS.whirl, ms = (o.ms ?? S.windup) / 1000, dur = S.ticks * S.tickMs / 1000 + 0.2, R0 = S.radius; trail(o.id, ms * 0.6, ms + dur - 0.1, 0xffe0b0, 0xecb050, 1.2);
      fx.after(ms * 0.55, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; const { x, y, z } = o, W = 15.5;
        const add = (y1, ri, ro, ph, len, c0, c1, inten, ad, lift, l) => fx.follow('m', M.put(MK.SPIN, x, y, z, 0, 0, 0, ri, ro, ph + o.rot, W, l || dur, c0, c1, inten, ad, len, y1, lift), o.id, 0);
        add(1.05, 1.5, R0, -1.2, 2.5, 0xf5c754, 0xc07e28, 1.7, 0.8, 0.25); add(0.85, 1.7, R0 * 0.97, 1.94, 2.3, 0xecb050, 0xc07e28, 1.6, 0.8, 0.35);
        add(0.6, 0.7, R0 * 0.88, 0.4, 3.4, 0x9c958d, 0x35312e, 0.9, 0.0, 0.7); add(1.5, 0.8, R0 * 0.72, 3.4, 3.0, 0x8a847d, 0x2f2c2a, 0.8, 0.0, 0.9);
        fx.follow('d', D.put(DK.SWIRL, x, z, R0 / 0.88, 0, dur + 0.15, 0xecb050, 0x6a625a, 1.15, 0.6, 0, 0, 1, true), o.id);
        for (let i = 0; i < 2; i++) fx.follow('m', M.put(MK.HELIX, x, y, z, 0, 0, 0, R0 * 0.75, 0.9, 3.0, 1.5, dur, 0xf0c274, 0xc80e17, 1.0, 0.9, 0.3, W * 0.8, i * Math.PI + o.rot), o.id);
        const own = o.id; const c = { x, y, z }; const ct = () => { if (own && fx.feet(own, w)) { c.x = w.x; c.y = w.y; c.z = w.z; } return c; };
        fx.emitter(dur, 190 * L, () => { ct(); P.emit(Math.random() < 0.3 ? ST.swirlPetal : ST.swirl, c.x, c.y + rnd(0.05, 1.5), c.z, rnd(1, R0), rnd(0.5, 2.6), Math.random() * TAU, 1.1); });
        fx.emitter(dur, 42 * L, () => { ct(); P.emit(ST.shadowOrbit, c.x, c.y + rnd(0.1, 0.9), c.z, rnd(1, R0 * 0.8), rnd(0.4, 1.6), Math.random() * TAU, 0.9); });
        fx.emitter(dur, 100 * L, () => { ct(); P.emit(ST.swirlEmber, c.x, c.y + rnd(0.2, 1.7), c.z, rnd(1.4, R0), rnd(0.3, 2.2), Math.random() * TAU); });
        for (let i = 0; i < S.ticks; i++) fx.after(ms * 0.45 + i * S.tickMs / 1000, () => { ct(); D.put(DK.SHOCK, c.x, c.z, R0 * 1.08, 0, 0.36, 0xf0c274, 0x684815, 0.9, 0.8, 0.16, 0, 0); radial(fx, ST.dust, fx.n(8, L), c.x, c.y + 0.15, c.z, 3, 5, 0.1, 0.5, 0.8, -1, -1, 2.5); if (fx.isSelf(own)) fx.shake(0.13, 130); });
      }, o.id);
    },

    warcry(o) {
      const S = SKILLS.warcry, ms = (o.ms ?? S.windup) / 1000; at(o);
      fx.emitter(ms, 90, () => { const a = Math.random() * TAU, r = rnd(1.6, 2.6); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + rnd(0.1, 0.5), o.z + Math.cos(a) * r, -Math.sin(a) * r * 3.2, 3.6, -Math.cos(a) * r * 3.2, 1, 0xecb050, 0xfff0b0); }, o.id);
      fx.after(ms, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; const { x, y, z } = o, fo = T.fol(o.id);
        D.put(DK.SHOCK, x, z, S.radius / 0.94, 0, 0.85, COL.gold, COL.goldDeep, 1.0, 0.85, 0.16, 0, 1); D.put(DK.SHOCK, x, z, S.radius * 0.66, 0, 0.6, COL.bloodHot, COL.bloodDeep, 0.9, 0.8, 0.22, 0, 0);
        M.put(MK.WALL, x, y, z, 0, 0, 0, S.radius, 0, 1.3, 0, 0.8, COL.gold, COL.bloodMid, 0.8, 0.7);
        fo('m', M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.7, 0.95, 7, 0.5, 0.9, COL.gold, COL.goldDeep, 0.6, 1)); fo('m', M.put(MK.DISC, x, y + 3.1, z, 0, 0, 0, 0.5, 1.9, 0, 1, 1.15, COL.goldHot, COL.goldMid, 1.0, 1, 0, 3.4, 0, 1), 3.1);
        fo('d', D.put(DK.RUNES, x, z, 3.2, 0, 1.7, COL.goldHot, COL.goldMid, 1.1, 1, 0.9, 0, 1, true));
        for (let i = 0; i < 2; i++) P.emit(ST.ring, x, y + 1.6, z, 0, 0, 0, 1.0 + i, COL.gold, COL.goldDeep, i * 0.08);
        radial(fx, ST.mote, fx.n(34, L), x, y + 0.4, z, 3, 11, 0.6, 3.5, 1.1); radial(fx, ST.halo, fx.n(4, L, 2), x, y + 0.7, z, 1.6, 4, 0.8, 2, 0.8); radial(fx, ST.petal, fx.n(18, L), x, y + 0.8, z, 3, 8, 0.6, 3, 1.1); radial(fx, ST.dust, fx.n(12, L), x, y + 0.15, z, 5, 9, 0.1, 0.5, 1.1);
        if (fx.isSelf(o.id)) { fx.shake(0.32, 320); fx.screen(COL.goldMid, 0, 0.12, 0.35); }
      }, o.id);
    },

    execute(o) {
      const ms = (o.ms ?? SKILLS.execute.windup) / 1000; at(o); const own = o.id;
      const P0 = { x: o.x, y: o.y, z: o.z }; const top = 2.7;
      fx.follow('m', M.put(MK.ORB, o.x, o.y + top, o.z, 0, 0, 0, 0.3, 1.7, 0.1, 0, ms, 0xf5ca5c, 0xd00f18, 1.2, 1), own, top);
      fx.follow('d', D.put(DK.RUNES, o.x, o.z, 2.3, 0, ms + 0.25, 0xecb050, 0xc07e28, 1.3, 1, -2.2, 0, 1, true), own);
      fx.follow('m', M.put(MK.HELIX, o.x, o.y, o.z, 0, 0, 0, 1.6, 0.25, 2.7, 1.6, ms, 0xf0c274, 0xc07e28, 1.3, 1, 0.22, 7, 0), own); fx.follow('m', M.put(MK.HELIX, o.x, o.y, o.z, 0, 0, 0, 1.6, 0.25, 2.7, 1.6, ms, 0xf0c274, 0xc07e28, 1.3, 1, 0.22, 7, 3.14), own);
      fx.emitter(ms * 0.8, 150, () => { if (own && fx.feet(own, w)) { P0.x = w.x; P0.y = w.y; P0.z = w.z; } const a = Math.random() * TAU, e = rnd(-0.7, 0.9), r = rnd(1.7, 2.7), sx = Math.sin(a) * Math.cos(e) * r, sy = Math.sin(e) * r, sz = Math.cos(a) * Math.cos(e) * r; P.emit(ST.gather, P0.x + sx, P0.y + top + sy, P0.z + sz, -sx * 3.3, -sy * 3.3, -sz * 3.3, 1.1); }, own);
      trail(own, ms - 0.24, ms + 0.08, 0xffe6b0, 0xc07e28, 1.8);
      fx.after(ms - 0.09, () => {
        at(o); const { x, y, z, rot } = o; if (!fx.lod(x, z)) return;
        M.put(MK.SLASH, x, y + 0.9, z, rot, 0, -Math.PI / 2, 1.3, 4.5, -2.1, 2.75, 0.5, 0xecb050, 0xc07e28, 2.2, 0.8, 0.5);
        M.put(MK.SLASH, x, y + 0.9, z, rot, 0, -Math.PI / 2 + 0.05, 0.8, 4.0, -2.2, 2.85, 0.68, 0x8f8880, 0x2c2927, 1.0, 0, 0.8, 0, 0, 0, 0.03);
        M.put(MK.SLASH, x, y + 0.9, z, rot, 0, -Math.PI / 2 - 0.06, 3.3, 4.9, -1.8, 2.4, 0.36, 0xffe6b0, 0xecb050, 1.8, 1, 0, 0, 0, 0, 0.03);
      }, own);
      fx.after(ms, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; let x = o.x + Math.sin(o.rot) * 2.4, z = o.z + Math.cos(o.rot) * 2.4;
        if (o.dstId && fx.feet(o.dstId, w) && Math.hypot(w.x - o.x, w.z - o.z) < 5) { x = w.x; z = w.z; } const y = fx.H(x, z);
        D.put(DK.CRATER, x, z, 3.5, 0, 3.4, 0xecb050, 0xb40d15, 2.0, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, 6.4, 0, 0.7, 0xf0c274, 0xa37121, 1.35, 0.8, 0.28, 0, 1);
        M.put(MK.WALL, x, y, z, 0, 0, 0, 6.4, 0, 2.0, 0, 0.7, 0xf0c67c, 0x8a0a10, 1.3, 0.75); M.put(MK.PILLAR, x, y, z, 0, 0, 0, 0.75, 0.55, 8, 0.15, 0.55, 0xfff0c8, 0xecb050, 1.6, 1);
        const nS = fx.P.scale < 0.5 ? 5 : 8; for (let i = 0; i < nS; i++) { const a = o.rot + (i + rnd(-0.2, 0.2)) / nS * TAU, r = rnd(1.5, 2.3); K3.spike(x + Math.sin(a) * r, y, z + Math.cos(a) * r, a - Math.PI / 2, 0, rnd(0.2, 0.34), rnd(0.9, 1.8), rnd(0.2, 0.55), rnd(1.3, 1.9), COL.gold, 0x2c2526, 1.3, 0, i * 0.008); }
        P.emit(ST.burst, x, y + 0.8, z, 0, 0, 0, 2.6); P.emit(ST.flare, x, y + 0.9, z, 0, 0, 0, 3.4, 0xffffff, COL.gold); P.emit(ST.glow, x, y + 0.8, z, 0, 0, 0, 1.7);
        radial(fx, ST.spark, fx.n(54, L), x, y + 0.3, z, 4, 15, 2, 11, 1.25); radial(fx, ST.shard, fx.n(24, L), x, y + 0.2, z, 2, 7, 4, 10, 1.35); radial(fx, ST.ember, fx.n(46, L), x, y + 0.3, z, 1.5, 8, 1, 6, 1.2);
        radial(fx, ST.fire, fx.n(14, L), x, y + 0.4, z, 1, 4, 0.5, 3, 1.3); radial(fx, ST.dust, fx.n(20, L), x, y + 0.25, z, 4, 8.5, 0.3, 1.6, 1.4); radial(fx, ST.ashUp, fx.n(30, L), x, y + 0.2, z, 0.5, 3.5, 0.5, 3, 1.2);
        if (fx.isSelf(own)) { fx.shake(0.85, 420); fx.screen(0xf2d6a0, 0.28, 0.12, 0.26); } else fx.shake(0.3 * fx.nearSelf(x, z, 14), 220);
      }, own);
    },
  };
  return K;
}
