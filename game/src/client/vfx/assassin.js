// Lâmina do Silêncio: cortes secos de osso, sangue e fumaça negra.
import * as THREE from 'three';
import { SKILLS } from '../../shared/data/classes.js';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial, jet } from './tools.js';
const p = new THREE.Vector3(); const D2R = Math.PI / 180;

export function createAssassin(fx, T) {
  const { P, D, M, R } = fx, K3 = fx.K3; let alt = 0;
  /** risco no alvo, de frente para a câmera; k = escala, roll = ângulo na tela */
  const cut = (x, y, z, len, th, roll, life, c1 = COL.blood, inten = 1.4, bend = 0, sh = 1, delay = 0) => M.put(MK.CUT, x, y, z, 0, 0, 0, len, th, roll, bend, life, COL.bone, c1, inten, 0, sh, 0, 0, 0, delay);
  const smoke = (x, y, z, k, L) => { radial(fx, ST.shadow, fx.n(16 * k, L), x, y + 0.7, z, 0.3, 1.8, 0, 1.4, 1.15 * Math.sqrt(k), 0x0a0708, 0x5a0a10, 0.35); radial(fx, ST.shadow, fx.n(7 * k, L), x, y + 0.2, z, 1.5, 3.2, 0, 0.3, 0.9, 0x0a0708, 0x6a4414, 0.3); radial(fx, ST.petalBlack, fx.n(10 * k, L), x, y + 0.9, z, 0.8, 2.8, 0.3, 2.4, 1, 0x120c0d, COL.bloodMid); };
  const facing = (o) => { let dx = p.x - o.x, dz = p.z - o.z; const l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };

  const A = {
    a_basic(o) {
      const ms = (o.ms ?? SKILLS.a_basic.windup) / 1000, f = (alt ^= 1) ? 1 : -1; T.trail(o.id, ms - 0.12, ms + 0.1, COL.bone, COL.goldMid, 1.2, f > 0 ? 'hand_r' : 'hand_l');
      fx.after(ms - 0.05, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; T.mark(o, p); const [dx, dz] = facing(o), r = o.dstId ? fx.radius(o.dstId) * 0.6 : 0.3, x = p.x - dx * r, z = p.z - dz * r, y = p.y + rnd(-0.12, 0.12);
        M.put(MK.SLASH, o.x, o.y + 1.1, o.z, o.rot, -0.15, 0.55 * f, 1.0, 1.95, -0.95 * f, 1.9 * f, 0.18, COL.bone, COL.goldMid, 1.25, 0.8);
        cut(x, y, z, 0.95, 0.10, 0.62 * f + rnd(-0.15, 0.15), 0.17, COL.gold, 1.3); jet(fx, ST.sparkLong, fx.n(4, L, 1), x, y, z, dx, dz, 0.9, 4, 9, -1, 3, 0.8);
      }, o.id);
    },

    twin_fang(o) {
      const S = SKILLS.twin_fang, ms = (o.ms ?? S.windup) / 1000; T.trail(o.id, ms - 0.12, ms + 0.08, COL.bone, COL.blood, 1.4, 'hand_r'); T.trail(o.id, ms + S.tickMs / 1000 - 0.12, ms + S.tickMs / 1000 + 0.08, COL.bone, COL.blood, 1.4, 'hand_l');
      for (let i = 0; i < 2; i++) fx.after(ms + i * S.tickMs / 1000 - 0.05, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; T.mark(o, p); const [dx, dz] = facing(o), r = (o.dstId ? fx.radius(o.dstId) : 0.5) * 0.6, x = p.x - dx * r, y = p.y, z = p.z - dz * r, s = i ? -1 : 1;
        M.put(MK.SLASH, o.x, o.y + 1.05, o.z, o.rot, -0.2, 0.75 * s, 0.9, 2.3, -1.1 * s, 2.2 * s, 0.26, 0xffd8c8, COL.blood, 1.4, 0.7);
        cut(x, y, z, 1.55, 0.17, 0.8 * s, 0.3, COL.blood, 1.6); jet(fx, ST.drip, fx.n(12, L), x, y, z, dx, dz, 1.0, 2, 7, 0, 4.5, 1.1); jet(fx, ST.sparkLong, fx.n(4, L), x, y, z, dx, dz, 1.2, 5, 11, -1, 3);
        if (i) { // o X fica gravado em sangue por um instante
          cut(x, y, z, 1.35, 0.13, 0.8, 0.55, COL.bloodMid, 1.1, 0, 0.6, 0.06); cut(x, y, z, 1.35, 0.13, -0.8, 0.55, COL.bloodMid, 1.1, 0, 0.6, 0.06); P.emit(ST.burst, x, y, z, 0, 0, 0, 1.1, 0xffe0d0, COL.blood);
          radial(fx, ST.bloodMist, fx.n(5, L), x, y, z, 0.4, 1.8, 0, 0.8); D.put(DK.BLOOD, p.x + dx * 0.5, p.z + dz * 0.5, 1.35, rnd(0, 6), 2.8, 0xc01018, 0x36040a, 1, 0, 0, 0, 0); if (fx.isSelf(o.id)) fx.shake(0.12, 110);
        }
      }, o.id);
    },

    /** some na fumaça; o trajeto vem do s:move (shadowDash) e o golpe sai no fim do preparo */
    shadowstep(o) {
      const ms = (o.ms ?? SKILLS.shadowstep.windup) / 1000;
      fx.after(ms - 0.03, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; T.mark(o, p); const [dx, dz] = facing(o), x = p.x, y = p.y, z = p.z;
        M.put(MK.SLASH, o.x, o.y + 1.1, o.z, o.rot, -0.1, -0.5, 0.9, 2.9, 1.5, -3.0, 0.34, COL.bone, COL.blood, 1.7, 0.75); cut(x, y, z, 2.5, 0.24, -0.42, 0.36, COL.gold, 1.7, 0.18); cut(x, y, z, 1.7, 0.12, 0.95, 0.26, COL.blood, 1.5, 0, 1, 0.05);
        P.emit(ST.flare, x, y, z, 0, 0, 0, 2.3); P.emit(ST.ring, x, y, z, 0, 0, 0, 1.6, COL.bone, COL.blood); jet(fx, ST.drip, fx.n(20, L), x, y, z, dx, dz, 0.8, 3, 9, 0, 5, 1.25); jet(fx, ST.sparkLong, fx.n(9, L), x, y, z, dx, dz, 1.1, 6, 13, -1, 4, 1.1); D.put(DK.BLOOD, x + dx * 0.8, z + dz * 0.8, 1.3, rnd(0, 6), 2.6, 0xc01018, 0x36040a, 1, 0, 0, 0, 0);
        if (fx.isSelf(o.id)) { fx.shake(0.3, 180); fx.screen(COL.bone, 0.05, 0.12, 0.16); }
      }, o.id);
    },
    /** o = {id, x,z, tx,tz, ms} */
    shadowDash(o) {
      const L = Math.max(fx.lod(o.x, o.z), fx.lod(o.tx, o.tz)); if (!L) return; const y0 = fx.H(o.x, o.z), dx = o.tx - o.x, dz = o.tz - o.z, len = Math.hypot(dx, dz) || 1, dur = Math.max(0.06, (o.ms || 160) / 1000), sx = dz / len, sz = -dx / len;
      smoke(o.x, y0, o.z, 1, L); M.put(MK.RIFT, o.x, y0 + 1, o.z, 0, 0, 0, 0.75, 1.25, 0.15, 0, 0.5, 0xff7a60, COL.blood, 1.3, 0); D.put(DK.SCORCH, o.x, o.z, 1.4, 0, 1.2, 0x6a0a10, 0x1a0406, 0.5, 1, 0, 0, 0);
      const h1 = R.open(2, 0.5, COL.blood, COL.bloodDeep, 1.3, 0.55), h2 = R.open(2, 0.36, COL.gold, COL.goldDeep, 1.1, 0.2), t0 = fx.now; let last = 0;
      const step = () => {
        const u = Math.min(1, (fx.now - t0) / dur), e = u * u * (3 - 2 * u), b = Math.sin(u * Math.PI) * Math.min(1.4, len * 0.18), x = o.x + dx * e + sx * b, z = o.z + dz * e + sz * b, y = fx.H(x, z);
        R.push(h1, x, y + 0.75, z); R.push(h2, x - sx * b * 0.7, y + 1.15, z - sz * b * 0.7);
        for (const along = e * len; last < along; last += 0.42 / Math.max(0.4, P.scale * L)) { const f = last / len; P.emit(ST.shadow, o.x + dx * f + sx * b, y + rnd(0.2, 1), o.z + dz * f + sz * b, rnd(-0.4, 0.4), rnd(0, 0.6), rnd(-0.4, 0.4), 0.85); if (Math.random() < 0.6) P.emit(ST.petalBlack, o.x + dx * f, y + rnd(0.3, 1.4), o.z + dz * f, rnd(-1, 1), rnd(0, 1), rnd(-1, 1), 0.9, 0x120c0d, COL.bloodMid); }
        if (u < 1) { fx.after(0.001, step); return; } R.close(h1); R.close(h2); smoke(o.tx, fx.H(o.tx, o.tz), o.tz, 0.7, L);
      }; step();
    },

    knife_fan(o) {
      const S = SKILLS.knife_fan, ms = (o.ms ?? S.windup) / 1000, arc = S.arc * D2R; T.trail(o.id, ms - 0.14, ms + 0.1, COL.goldHot, COL.goldMid, 1.3); T.trail(o.id, ms - 0.14, ms + 0.1, COL.goldHot, COL.goldMid, 1.3, 'hand_l');
      fx.after(ms - 0.03, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; const { x, z, rot } = o, y = o.y + 1.15, n = P.scale < 0.5 ? 7 : 13, sp = 30, life = (S.range + 0.7) / sp;
        for (let i = 0; i < n; i++) {
          const a = rot + (i / (n - 1) - 0.5) * arc, dx = Math.sin(a), dz = Math.cos(a), dl = Math.abs(i - (n - 1) / 2) * 0.006, yy = y + (i % 2) * 0.16;
          K3.blade(x + dx * 0.6, yy, z + dz * 0.6, dx, 0, dz, sp, 1.3, 0.27, life, COL.goldHot, 0xf0c060, 2.0, 16, dl);
          M.put(MK.BEAM, x + dx * 0.9, yy, z + dz * 0.9, dx * S.range, -0.25, dz * S.range, 0.07, 0, 0, 0, 0.34, COL.goldHot, COL.goldMid, 1.0, 0.9, 0, 0, 0, 0, dl + 0.05);
          for (let k = fx.n(3, L); k--;) P.emit(ST.sparkLong, x + dx, yy, z + dz, dx * sp * rnd(0.5, 0.95), rnd(-0.4, 0.6), dz * sp * rnd(0.5, 0.95), 0.8, COL.goldHot, COL.goldMid, dl);
          const ex = x + dx * S.range, ez = z + dz * S.range; fx.after(life + dl, () => { radial(fx, ST.gilt, fx.n(2, L), ex, y - 0.3, ez, 0.5, 2.5, 0.5, 3, 0.8); P.emit(ST.twinkle, ex, y - 0.2, ez, 0, 0, 0, 1.1); });
        }
        M.put(MK.SLASH, x, y - 0.1, z, rot, 0, 0, 1.2, 3.4, -arc / 2, arc, 0.32, COL.goldHot, COL.goldMid, 1.2, 0.85); M.put(MK.SLASH, x, y - 0.25, z, rot, 0, 0, 0.8, 4.6, -arc / 2, arc, 0.46, 0x3a3030, 0x0c090a, 1, 0, 0.3); D.put(DK.SHOCK, x, z, 2.4, 0, 0.35, COL.gold, COL.goldDeep, 0.7, 0.8, 0.25, 0, 0);
        if (fx.isSelf(o.id)) fx.shake(0.14, 130);
      }, o.id);
    },

    vanish(o) {
      const ms = (o.ms ?? SKILLS.vanish.windup) / 1000;
      fx.after(ms * 0.6, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; const { x, y, z } = o; smoke(x, y, z, 1.7, L); M.put(MK.RIFT, x, y + 1.05, z, 0, 0, 0, 0.8, 1.5, 0, 0, 0.6, COL.goldHot, COL.goldMid, 1.1, 0);
        fx.emitter(0.5, 90 * L, () => { P.emit(ST.petalBlack, x + rnd(-0.35, 0.35), y + rnd(0.1, 1.8), z + rnd(-0.35, 0.35), rnd(-0.5, 0.5), rnd(0.8, 2.6), rnd(-0.5, 0.5), 1, 0x120c0d, 0xb8862c); }); radial(fx, ST.petal, fx.n(10, L), x, y + 1, z, 0.8, 2.6, 0.3, 2); D.put(DK.SIGIL, x, z, 1.7, 0, 0.9, COL.gold, COL.goldDeep, 0.8, 1, 0, 0, 0);
        if (fx.isSelf(o.id)) fx.screen(0x000000, 0, 0.4, 0.45);
      }, o.id);
    },

    thousand_cuts(o) {
      const S = SKILLS.thousand_cuts, ms = (o.ms ?? S.windup) / 1000, tk = S.tickMs / 1000, N = S.hits, ANG = [0.7, -0.55, 1.35, -1.05, 0.15, -0.35], self = fx.isSelf(o.id); if (self) fx.darken(0.0, 0.6, ms + N * tk + 0.35);
      T.trail(o.id, ms - 0.1, ms + N * tk, COL.bone, COL.blood, 1.2, 'hand_r'); T.trail(o.id, ms - 0.1, ms + N * tk, COL.bone, COL.goldMid, 1.1, 'hand_l');
      for (let i = 0; i < N; i++) fx.after(ms + i * tk - 0.03, () => {
        T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; T.mark(o, p); const [dx, dz] = facing(o), last = i === N - 1, sz = 1 + (o.dstId ? Math.min(0.5, (fx.radius(o.dstId) - 0.5) * 0.4) : 0), x = p.x + rnd(-0.25, 0.25), y = p.y + rnd(-0.3, 0.35), z = p.z + rnd(-0.25, 0.25);
        if (!last) {
          cut(x, y, z, rnd(1.5, 2.1) * sz, 0.13, ANG[i], 0.32, i % 2 ? COL.gold : COL.blood, 1.5, rnd(-0.25, 0.25)); M.put(MK.SLASH, p.x, p.y, p.z, rnd(0, TAU), rnd(-0.8, 0.8), rnd(-0.6, 0.6), 1.1 * sz, 1.9 * sz, -1.2, 2.4, 0.26, COL.bone, i % 2 ? COL.goldMid : COL.bloodMid, 1.1, 0.7);
          jet(fx, ST.drip, fx.n(6, L), p.x, p.y, p.z, dx, dz, 2.4, 2, 7, 0, 4); jet(fx, ST.sparkLong, fx.n(4, L), p.x, p.y, p.z, dx, dz, 3, 5, 11, -2, 4); P.emit(ST.shadow, p.x, p.y, p.z, rnd(-1, 1), 0.4, rnd(-1, 1), 0.9); if (self) fx.shake(0.1, 80);
          return;
        }
        cut(p.x, p.y, p.z, 5.2 * sz, 0.42, ANG[i], 0.62, COL.blood, 1.8, 0.35, 1.2); cut(p.x, p.y, p.z, 3.4 * sz, 0.12, ANG[i] + 0.06, 0.5, COL.gold, 1.6, 0.3, 0, 0.04); for (let k = 0; k < 4; k++) cut(p.x, p.y, p.z, 1.6 * sz, 0.07, ANG[k], 0.6, COL.bloodMid, 1.1, 0, 0.5, 0.05); // os cortes anteriores se abrem de novo
        M.put(MK.RIFT, p.x, p.y, p.z, 0, 0, 0, 0.5, 2.0 * sz, ANG[i] - Math.PI / 2, 0, 0.5, 0xff8a70, COL.blood, 1.3, 0); P.emit(ST.lily, p.x, p.y, p.z, 0, 0, 0, 2.6 * sz); P.emit(ST.burst, p.x, p.y, p.z, 0, 0, 0, 1.9, COL.bone, COL.blood); P.emit(ST.flare, p.x, p.y, p.z, 0, 0, 0, 2.8);
        radial(fx, ST.drip, fx.n(46, L), p.x, p.y, p.z, 2, 10, 0, 7, 1.4); radial(fx, ST.bloodMist, fx.n(12, L), p.x, p.y, p.z, 0.8, 3.4, -0.3, 1.4, 1.5); radial(fx, ST.petal, fx.n(26, L), p.x, p.y, p.z, 1.5, 6, 0.5, 4.5, 1.2); radial(fx, ST.petalBlack, fx.n(12, L), p.x, p.y, p.z, 1.5, 5, 0.5, 3.5, 1.1);
        D.put(DK.BLOOD, p.x, p.z, 2.8 * sz, rnd(0, 6), 3.8, 0xd0121a, 0x3a0408, 1, 0, 0, 0, 1); D.put(DK.SHOCK, p.x, p.z, 4, 0, 0.45, 0xffb0a0, COL.bloodMid, 1, 0.8, 0.2, 0, 0); if (self) { fx.hold(0.11); fx.shake(0.65, 300); fx.screen(COL.bone, 0.10, 0.22, 0.2); }
      }, o.id);
    },
  };
  return A;
}
