// Ataques de monstros, projéteis, especiais telegrafados.
import * as THREE from 'three';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial, arcSpray } from './knight.js';
const v = new THREE.Vector3(), w = new THREE.Vector3();

export function createMobs(fx) {
  const { P, D, M, R } = fx; const tele = []; for (let i = 0; i < 24; i++) tele.push({ h: 0, src: 0, until: 0 });
  const proj = []; for (let i = 0; i < 12; i++) proj.push({ on: false, x: 0, y: 0, z: 0, tx: 0, ty: 0, tz: 0, dst: 0, t0: 0, dur: 0, rb: 0, rb2: 0, orb: 0, c0: 0, c1: 0, acc: 0, side: 0 });
  const at = (o) => { if (o.id && fx.feet(o.id, v)) { o.x = v.x; o.y = v.y; o.z = v.z; o.rot = fx.yaw(o.id, o.dstId); } else o.y ??= fx.H(o.x, o.z); return o; };
  const selfShake = (x, z, r, k, ms) => fx.shake(k * Math.min(1, fx.nearSelf(x, z, r) * 1.6), ms);
  const spikes = (n, x, y, z, r0, r1, h0, h1, rad0, rad1, life, c0, c1, inten, dl = 0.012) => { for (let i = 0; i < n; i++) { const a = (i + rnd(-0.3, 0.3)) / n * TAU, r = rnd(r0, r1); const h = rnd(h0, h1), px = x + Math.sin(a) * r, pz = z + Math.cos(a) * r; M.put(MK.SPIKE, px, fx.H(px, pz), pz, a - Math.PI / 2, 0, 0, rnd(rad0, rad1), h, rnd(0.15, 0.45) * h, 5, life * rnd(0.85, 1.1), c0, c1, inten, 0, 0, 0, 0, 0, i * dl); } };

  /** esmagamento circular genérico, com paleta */
  function slam(x, z, r, c, big = 1) {
    const L = fx.lod(x, z); if (!L) return; const y = fx.H(x, z); const q = r / 5.5;
    D.put(DK.CRATER, x, z, r * 0.92, 0, 3.2, c.hot, c.deep, 1.9, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, r * 1.45, 0, 0.75, c.wave, c.deep, 1.4, 0.8, 0.28, 0, 1);
    M.put(MK.WALL, x, y, z, 0, 0, 0, r * 1.45, 0, 1.5 + r * 0.16, 0, 0.75, c.wave, c.deep, 1.2, 0.65);
    const n = fx.P.scale < 0.5 ? 7 : 12; spikes(n, x, y, z, r * 0.5, r * 0.88, 0.8 * q, 2.1 * q, 0.2 * q + 0.08, 0.4 * q + 0.1, 1.7, c.hot, c.rock, 1.2);
    P.emit(ST.burst, x, y + 1, z, 0, 0, 0, 3 * big, 0xfff6e0, c.hot); P.emit(ST.glow, x, y + 0.8, z, 0, 0, 0, 3 * big, c.hot, c.deep);
    radial(fx, ST.shard, fx.n(30 * big, L), x, y + 0.2, z, 2, 8 * q, 5, 11, 1.6 * big, c.debris, c.debrisD, r * 0.5); radial(fx, ST.dust, fx.n(26, L), x, y + 0.3, z, 4 * q, 10 * q, 0.3, 1.8, 1.8 * q, -1, -1, r * 0.4);
    radial(fx, ST.ember, fx.n(34 * big, L), x, y + 0.3, z, 2, 9 * q, 2, 7, 1.35, c.wave, c.hot, r * 0.5); radial(fx, ST.sparkLong, fx.n(18, L), x, y + 0.4, z, 9, 19, 2, 7, 1.3, 0xffffff, c.hot); radial(fx, ST.ashUp, fx.n(24, L), x, y + 0.2, z, 0.5, 4, 0.5, 3, 1.4, -1, -1, r * 0.7);
  }
  const PAL = {
    treant: { hot: 0xa8e84a, deep: 0x2e5a12, wave: 0xd8e890, rock: 0x3c2f22, debris: 0x6b5034, debrisD: 0x3a2b1c },
    morvak: { hot: 0x4dffc3, deep: 0x0a5a4c, wave: 0xb8ffe6, rock: 0x33383a, debris: 0x6a7074, debrisD: 0x3a4144 },
    generic: { hot: 0xff7a28, deep: 0x8a1c06, wave: 0xffc890, rock: 0x3a342f, debris: 0x6e6860, debrisD: 0x4a453f },
  };
  const IMPACT = {
    treant_slam(o) { slam(o.x, o.z, o.r, PAL.treant); radial(fx, ST.miasma, fx.n(14), o.x, fx.H(o.x, o.z) + 0.5, o.z, 1, 4, 0.3, 1.4, 1.6); selfShake(o.x, o.z, 22, 0.75, 420); },
    morvak_slam(o) { slam(o.x, o.z, o.r, PAL.morvak, 1.35); const y = fx.H(o.x, o.z); M.put(MK.PILLAR, o.x, y, o.z, 0, 0, 0, 1.7, 1.2, 10, 0.2, 0.6, 0xdafff0, 0x1fbf94, 1.1, 1); fx.after(0.13, () => D.put(DK.SHOCK, o.x, o.z, o.r * 1.9, 0, 0.8, 0x8affda, 0x0a5a4c, 0.8, 0.9, 0.18, 0, 0)); selfShake(o.x, o.z, 32, 1, 600); if (fx.nearSelf(o.x, o.z, 14)) fx.screen(0x9affe0, 0.12, 0.14, 0.3); },
    morvak_sweep(o) {
      const y = fx.H(o.x, o.z), L = fx.lod(o.x, o.z) || 0.25, A = o.angle, x = o.x, z = o.z, r = o.r;
      M.put(MK.SLASH, x, y + 1.0, z, o.rot, 0.02, 0, r * 0.28, r, -A / 2, A, 0.55, 0x6affcc, 0x0e9a78, 1.9, 0.75, 0.6); M.put(MK.SLASH, x, y + 0.7, z, o.rot, 0, 0, r * 0.2, r * 0.95, -A / 2, A, 0.8, 0x7d8482, 0x2a3030, 1, 0, 1.4, 0, 0, 0, 0.03); M.put(MK.SLASH, x, y + 1.7, z, o.rot, 0, 0.05, r * 0.8, r * 1.02, -A / 2, A, 0.4, 0xc8fff0, 0x3df0b4, 1.7, 1, 0, 0, 0, 0, 0.03);
      arcSpray(fx, ST.dust, fx.n(26, L), x, y + 0.4, z, o.rot, -A / 2, A, r * 0.4, r * 0.95, 8, 4, 1.4, 0.2, 1.8); arcSpray(fx, ST.shard, fx.n(26, L), x, y + 0.4, z, o.rot, -A / 2, A, r * 0.4, r * 0.95, 9, 4, 8, 0.2, 1.5, 0x6a7074, 0x3a4144); arcSpray(fx, ST.ember, fx.n(34, L), x, y + 0.8, z, o.rot, -A / 2, A, r * 0.4, r, 7, 4, 3, 0.2, 1.3, 0xb8ffe6, 0x4dffc3); arcSpray(fx, ST.ash, fx.n(30, L), x, y + 0.8, z, o.rot, -A / 2, A, r * 0.4, r, 8, 3, 3, 0.2, 1.5);
      selfShake(x, z, 26, 0.7, 350);
    },
    morvak_roots(o) {
      const L = fx.lod(o.x, o.z); if (!L) return; const { x, z, r } = o, y = fx.H(x, z);
      spikes(1, x, y, z, 0, 0.3, 4, 4.8, 0.55, 0.65, 1.9, 0x4dffc3, 0x33291f, 1.1); spikes(fx.P.scale < 0.5 ? 4 : 7, x, y, z, r * 0.35, r * 0.85, 1.6, 3.2, 0.26, 0.42, 1.75, 0x4dffc3, 0x3a2e23, 1.0, 0.018);
      D.put(DK.CRATER, x, z, r, 0, 2.6, 0x4dffc3, 0x0a5a4c, 1.4, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, r * 1.25, 0, 0.5, 0xb8ffe6, 0x0a5a4c, 1.1, 0.8, 0.3, 0, 0);
      P.emit(ST.glow, x, y + 0.8, z, 0, 0, 0, 2.4, 0x4dffc3, 0x0a5a4c); radial(fx, ST.dust, fx.n(12, L), x, y + 0.3, z, 2, 5, 0.6, 2, 1.3); radial(fx, ST.shard, fx.n(14, L), x, y + 0.2, z, 1, 4, 5, 10, 1.1, 0x5a4634, 0x33271c, r * 0.6); radial(fx, ST.splinter, fx.n(14, L), x, y + 0.4, z, 2, 6, 4, 9, 1.4); radial(fx, ST.ember, fx.n(16, L), x, y + 0.3, z, 1, 4, 2, 6, 1.2, 0xb8ffe6, 0x4dffc3);
      selfShake(x, z, 14, 0.4, 260);
    },
    generic(o) {
      if (o.shape === 'cone') { const A = o.angle; M.put(MK.SLASH, o.x, fx.H(o.x, o.z) + 0.9, o.z, o.rot, 0, 0, o.r * 0.3, o.r, -A / 2, A, 0.5, 0xffd8a0, 0xff5a18, 1.5, 0.8, 0.4); arcSpray(fx, ST.dust, fx.n(18), o.x, fx.H(o.x, o.z) + 0.3, o.z, o.rot, -A / 2, A, o.r * 0.3, o.r, 5, 3, 1, 0.15, 1.3); }
      else if (o.shape === 'line') { const sx = Math.sin(o.rot), sz = Math.cos(o.rot); for (let d = 1; d < o.r; d += 1.6) { const x = o.x + sx * d, z = o.z + sz * d, y = fx.H(x, z); fx.after(d * 0.014, () => { spikes(2, x, y, z, 0.1, o.w * 0.4, 1, 2, 0.2, 0.35, 1.2, 0xff8a30, 0x3a342f, 1.2); radial(fx, ST.dust, fx.n(3), x, y + 0.2, z, 1, 3, 0.4, 1.5, 1); radial(fx, ST.ember, fx.n(5), x, y + 0.2, z, 1, 4, 2, 5); }); } }
      else slam(o.x, o.z, o.r, PAL.generic); selfShake(o.x, o.z, 20, 0.5, 300);
    },
  };

  const B = {
    /** o = {id(src), skill, shape, x, z, rot, r, angle (graus), w, ms} */
    telegraph(o) {
      const ms = Math.max(0.15, (o.ms ?? 1500) / 1000), total = ms + 0.24, shape = o.shape || 'circle', r = o.r || 4, rot = o.rot || 0; const ang = Math.abs(o.angle || 90) * Math.PI / 180;
      const k = shape === 'cone' ? DK.CONE : shape === 'line' ? DK.LINE : DK.CIRCLE;
      const h = D.put(k, o.x, o.z, r + 0.5, rot, total, 0xff4a12, 0xa80c0c, 1.15, 0.12, shape === 'cone' ? ang : o.w || 2, ms / total, 2);
      const s = tele.find((q) => q.until <= fx.now) || tele[0]; s.h = h; s.src = o.id || 0; s.until = fx.now + total;
      const q = { x: o.x, z: o.z, r, rot, angle: ang, w: o.w || 2, shape }; const lead = o.skill === 'morvak_sweep' ? 0.08 : 0;
      fx.after(ms - lead, () => (IMPACT[o.skill] || IMPACT.generic)(q), o.id || 0);
      // brasas subindo da borda enquanto carrega
      if (shape === 'circle') { const y = fx.H(o.x, o.z); fx.emitter(ms, 14 + r * 3, () => { const a = Math.random() * TAU; P.emit(ST.ember, o.x + Math.sin(a) * r, y + 0.1, o.z + Math.cos(a) * r, 0, rnd(0.3, 1), 0, 0.9, 0xff9a50, 0xd02a10); }, o.id || 0); }
    },
    cancelTele(src) { fx.cancel(src); for (const s of tele) if (s.until > fx.now && s.src === src) { D.kill(s.h); s.until = 0; } },

    /** golpe normal conforme a família do monstro */
    mobAttack(o) {
      const ms = (o.ms ?? 400) / 1000, fam = fx.family(o.id), hgt = fx.height(o.id), rad = fx.radius(o.id);
      if (fam === 'spirit') { at(o); fx.follow('m', M.put(MK.ORB, o.x, o.y + hgt * 0.6, o.z, 0, 0, 0, 0.25, 1.25, 0.12, 0, ms, 0xaef4ff, 0x1b8fd0, 1.1, 1), o.id, hgt * 0.6); fx.emitter(ms * 0.8, 45, () => { const a = Math.random() * TAU, r = rnd(1, 1.6), e = rnd(-0.8, 0.8); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + hgt * 0.6 + e, o.z + Math.cos(a) * r, -Math.sin(a) * r * 3.3, -e * 3.3, -Math.cos(a) * r * 3.3, 1, 0x4fe6ff, 0xd8fbff); }, o.id); return; }
      fx.after(ms - 0.07, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; let x = o.x + Math.sin(o.rot) * (rad + 0.6), z = o.z + Math.cos(o.rot) * (rad + 0.6), y = o.y + Math.min(1.1, hgt * 0.6);
        if (fam === 'beast' || fam === 'insect') {
          const c0 = fam === 'insect' ? 0xd8ff9a : 0xfff0e0, c1 = fam === 'insect' ? 0x5f9a20 : 0xd02a20; const s = Math.random() < 0.5 ? 1 : -1;
          M.put(MK.CLAW, x - Math.sin(o.rot) * 0.9, y + 0.1, z - Math.cos(o.rot) * 0.9, o.rot, 0, -0.75 * s, 0.75, 1.75, -0.85 * s, 1.7 * s, 0.3, c0, c1, 1.6, 0.85, 0.75, 0, 0, 3);
          if (fam === 'insect') { radial(fx, ST.drip, fx.n(9, L), x, y, z, 1, 3, 0.5, 3); radial(fx, ST.bubble, fx.n(5, L), x, y, z, 0.3, 1.2, 0, 1); }
        } else if (fam === 'bone') M.put(MK.SLASH, o.x, o.y + 1.05, o.z, o.rot, -0.35, 0.5, 0.7, 2.4, 1.25, -2.5, 0.34, 0xc8f0e8, 0x3a8a90, 1.5, 0.65);
        else {
          const R0 = rad + (fam === 'giant' ? 4 : 2.6), c = fam === 'giant' ? 0x4dffc3 : 0xb8e070; M.put(MK.SLASH, o.x, o.y + hgt * 0.36, o.z, o.rot, 0.1, 0.35, R0 * 0.5, R0, 1.1, -2.2, 0.42, 0xe8e2d0, c, 1.0, 0.45, 0.6);
          x = o.x + Math.sin(o.rot) * R0 * 0.8; z = o.z + Math.cos(o.rot) * R0 * 0.8; y = fx.H(x, z); radial(fx, ST.dust, fx.n(9, L), x, y + 0.2, z, 1.5, 4, 0.2, 1, 1.2); radial(fx, ST.shard, fx.n(7, L), x, y + 0.2, z, 1, 3, 2, 5, 0.9); D.put(DK.SHOCK, x, z, R0 * 0.5, 0, 0.4, 0xc8bca0, 0x4a4034, 0.8, 0.4, 0.3, 0, 0); selfShake(x, z, 9, fam === 'giant' ? 0.35 : 0.2, 160);
        }
      }, o.id);
    },

    /** preparo dos especiais (o impacto vem do telegraph; summon/enrage não têm telegraph) */
    special(o) {
      const ms = (o.ms ?? 1500) / 1000; at(o); const hgt = fx.height(o.id), tr = o.skill === 'treant_slam', c0 = tr ? 0xc8f078 : 0xa8ffe2, c1 = tr ? 0x5a9a1c : 0x14a884, rad = fx.radius(o.id);
      if (o.skill === 'morvak_enrage') return B.enrage(o); if (o.skill === 'morvak_summon') return B.summon(o);
      fx.emitter(ms * 0.85, 50, () => { const a = Math.random() * TAU, r = rnd(rad + 0.6, rad + 2.4); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + rnd(0.1, 1), o.z + Math.cos(a) * r, -Math.sin(a) * r * 1.6, hgt * 2.1, -Math.cos(a) * r * 1.6, 1.6, c1, c0); if (Math.random() < 0.4) P.emit(ST.ember, o.x + rnd(-1, 1) * rad, o.y + hgt * rnd(0.3, 0.9), o.z + rnd(-1, 1) * rad, 0, 1, 0, 1.4, c0, c1); }, o.id);
      if (o.skill === 'morvak_slam' || tr) M.put(MK.ORB, o.x, o.y + hgt * 1.08, o.z, 0, 0, 0, 0.4, hgt * 0.42, 0.1, 0, ms, c0, c1, 0.9, 1);
    },
    summon(o) {
      const ms = (o.ms ?? 1200) / 1000; at(o); const { x, y, z } = o, rad = fx.radius(o.id) + 1.8;
      D.put(DK.RUNES, x, z, rad + 1.2, 0, ms + 0.6, 0x9af4ff, 0x1486b8, 1.5, 1, 1.4, 0, 1); for (let i = 0; i < 3; i++) M.put(MK.HELIX, x, y, z, 0, 0, 0, rad, rad * 0.35, 6.5, 1.1, ms + 0.3, 0xc8f8ff, 0x1c90c8, 1.1, 1, 0.45, 3.5, i * TAU / 3);
      fx.emitter(ms, 40, () => P.emit(ST.orbitMote, x, y + rnd(0, 1.5), z, rnd(rad * 0.6, rad + 0.6), rnd(2, 5), Math.random() * TAU, 1.5, 0xb8f4ff, 0x2fb0e8), o.id);
      fx.after(ms, () => { D.put(DK.SHOCK, x, z, rad * 2.4, 0, 0.6, 0x9af4ff, 0x0f6f9c, 1.2, 1, 0.25, 0, 0); radial(fx, ST.soul, fx.n(8, 1, 4), x, y + 1.5, z, 2, 5, 1, 3, 1.3); radial(fx, ST.mote, fx.n(30), x, y + 1.5, z, 3, 9, 1, 5, 1.3, 0xc8f8ff, COL.cyan); selfShake(x, z, 24, 0.35, 260); }, o.id);
    },
    enrage(o) {
      const ms = (o.ms ?? 1500) / 1000; at(o); const { x, y, z } = o, hgt = fx.height(o.id), rad = fx.radius(o.id);
      fx.emitter(ms, 80, () => { const a = Math.random() * TAU, r = rnd(rad + 1, rad + 4); P.emit(ST.gather, x + Math.sin(a) * r, y + rnd(0, hgt), z + Math.cos(a) * r, -Math.sin(a) * r * 3, 0, -Math.cos(a) * r * 3, 1.7, 0xff2a18, 0xffb090); }, o.id); D.put(DK.GLOW, x, z, rad * 3.2, 0, ms + 0.3, 0xff2a18, 0x7a0606, 0.9, 1, 0.8);
      fx.after(ms * 0.7, () => {
        D.put(DK.SHOCK, x, z, rad * 6, 0, 0.9, 0xff8a60, 0xa00c08, 1.6, 0.9, 0.3, 0, 1); D.put(DK.SHOCK, x, z, rad * 3.8, 0, 0.6, 0xffd0a0, 0xff2a10, 1.4, 1, 0.3, 0, 0); D.put(DK.CRATER, x, z, rad * 2.1, 0, 3.5, 0xff4a20, 0x8a0804, 1.8, 1);
        M.put(MK.WALL, x, y, z, 0, 0, 0, rad * 4.6, 0, 3, 0, 0.8, 0xff7a50, 0x8a0a08, 1.3, 0.85); M.put(MK.PILLAR, x, y, z, 0, 0, 0, rad * 1.15, rad * 1.5, hgt * 1.9, 0.7, 1.1, 0xffa070, 0xc0100a, 1.2, 1);
        P.emit(ST.burst, x, y + hgt * 0.6, z, 0, 0, 0, 6, 0xffe0c0, 0xff3018); radial(fx, ST.ember, fx.n(60), x, y + hgt * 0.4, z, 3, 13, 1, 7, 1.7, 0xffb080, 0xff2010); radial(fx, ST.fire, fx.n(18), x, y + 0.6, z, 2, 7, 1, 4, 2.2, 0xff6030, 0x800604); radial(fx, ST.dust, fx.n(18), x, y + 0.3, z, 6, 12, 0.3, 1, 1.8);
        selfShake(x, z, 40, 0.9, 700); if (fx.nearSelf(x, z, 34)) fx.screen(0xff2010, 0.05, 0.32, 0.7);
      }, o.id);
    },

    /** o = {id(src), dstId, ms, color?} */
    projectile(o) {
      if (!o.id || !fx.center(o.id, v)) { if (o.x === undefined) return; v.set(o.x, o.y ?? fx.H(o.x, o.z) + 1, o.z); }
      const p = proj.find((q) => !q.on) || proj[0]; if (p.on) finish(p); p.on = true; p.x = v.x; p.y = v.y; p.z = v.z; p.dst = o.dstId || 0;
      if (p.dst && fx.center(p.dst, w)) { p.tx = w.x; p.ty = w.y; p.tz = w.z; } else { p.tx = o.tx ?? p.x; p.ty = o.ty ?? p.y; p.tz = o.tz ?? p.z + 6; }
      p.c0 = o.color ?? 0xb8f6ff; p.c1 = o.color ?? 0x1b9fe0; p.t0 = fx.now; p.dur = Math.max(0.08, (o.ms ?? 450) / 1000); p.acc = 0; p.side = rnd(-0.7, 0.7);
      p.rb = R.open(1, 0.3, p.c0, p.c1, 1.7, 0.26); p.rb2 = R.open(1, 0.42, p.c1, p.c1, 0.8, 0.5); p.orb = M.put(MK.ORB, p.x, p.y, p.z, 0, 0, 0, 0.85, 0.95, 0.12, 0, p.dur + 0.15, p.c0, p.c1, 1.7, 1);
      P.emit(ST.flare, p.x, p.y, p.z, 0, 0, 0, 1.4, 0xffffff, p.c1); radial(fx, ST.mote, fx.n(8), p.x, p.y, p.z, 1, 4, -1, 2, 1, p.c0, p.c1);
    },
    projHit(o) {
      const { x, y, z } = o, c0 = o.c0 ?? 0xb8f6ff, c1 = o.c1 ?? 0x1b9fe0, L = fx.lod(x, z); if (!L) return;
      P.emit(ST.burst, x, y, z, 0, 0, 0, 1.25, c0, c1); P.emit(ST.glow, x, y, z, 0, 0, 0, 1.0, c1, c1); P.emit(ST.ring, x, y, z, 0, 0, 0, 1.3, c0, c1); P.emit(ST.ring, x, y, z, 0, 0, 0, 0.8, 0xffffff, c1, 0.05); P.emit(ST.flare, x, y, z, 0, 0, 0, 1.8, 0xffffff, c1);
      radial(fx, ST.mote, fx.n(20, L), x, y, z, 2, 6, -2, 4, 1.1, c0, c1); radial(fx, ST.sparkLong, fx.n(12, L), x, y, z, 5, 11, -3, 6, 1, 0xffffff, c1); D.put(DK.GLOW, x, z, 2.2, 0, 0.4, c0, c1, 0.8, 1, 0.1, 0, 0);
    },
  };
  function finish(p) { p.on = false; R.close(p.rb); R.close(p.rb2); M.kill(p.orb); B.projHit({ x: p.tx, y: p.ty, z: p.tz, c0: p.c0, c1: p.c1 }); }
  B.update = (dt) => {
    for (const p of proj) {
      if (!p.on) continue; if (p.dst && fx.center(p.dst, w)) { p.tx = w.x; p.ty = w.y; p.tz = w.z; }
      const u = Math.min(1, (fx.now - p.t0) / p.dur), e = u * u * 0.35 + u * 0.65, b = Math.sin(u * Math.PI), dx = p.tx - p.x, dz = p.tz - p.z, l = Math.hypot(dx, dz) || 1;
      const x = p.x + dx * e - dz / l * b * p.side, y = p.y + (p.ty - p.y) * e + b * 0.35, z = p.z + dz * e + dx / l * b * p.side;
      R.push(p.rb, x, y, z); R.push(p.rb2, x, y, z); M.move(p.orb, x, y, z);
      p.acc += dt * 70 * Math.max(0.35, P.scale); while (p.acc >= 1) { p.acc--; P.emit(ST.mote, x + rnd(-0.12, 0.12), y + rnd(-0.12, 0.12), z + rnd(-0.12, 0.12), rnd(-0.6, 0.6), rnd(-0.4, 0.8), rnd(-0.6, 0.6), 0.9, p.c0, p.c1); }
      if (u >= 1) finish(p);
    }
  };
  B.clear = () => { for (const p of proj) p.on = false; for (const s of tele) s.until = 0; };
  B.IMPACT = IMPACT;
  return B;
}
