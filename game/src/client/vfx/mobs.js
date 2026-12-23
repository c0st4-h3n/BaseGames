// Criaturas do pesadelo: ataques comuns, projéteis (de monstros e jogadores), avisos de área e especiais do chefe.
// Paleta: sangue = perigo, borda de ouro = limite sagrado do aviso, preto = pedra/vazio.
import * as THREE from 'three';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial, arcSpray, converge } from './tools.js';
const v = new THREE.Vector3(), w = new THREE.Vector3();
const STONE_D = 0x2a2324;

/** projéteis por habilidade: cores, largura das fitas, orbe, partícula de rastro e desvio lateral */
const PROJ = {
  m_basic: { c0: COL.goldHot, c1: COL.gold, w0: 0.13, w1: 0.24, orb: 0.42, trail: 'mote', rate: 55, side: 0.25, arc: 0.12, life: 0.16 },
  blood_lance: { c0: 0xff8a70, c1: COL.blood, w0: 0.16, w1: 0.55, orb: 0.75, trail: 'drip', rate: 90, side: 0, arc: 0, life: 0.26, lance: true },
  tear: { c0: 0xff6a58, c1: COL.bloodMid, w0: 0.22, w1: 0.44, orb: 0.8, trail: 'drip', rate: 60, side: 0.6, arc: 0.45, life: 0.32, tear: true },
};

export function createMobs(fx, T, G) {
  const { P, D, M, R } = fx, K3 = fx.K3; const tele = []; for (let i = 0; i < 24; i++) tele.push({ h: 0, src: 0, until: 0 });
  const proj = []; for (let i = 0; i < 20; i++) proj.push({ on: false, x: 0, y: 0, z: 0, tx: 0, ty: 0, tz: 0, px: 0, py: 0, pz: 0, dst: 0, t0: 0, dur: 0, rb: 0, rb2: 0, orb: 0, lance: 0, k: null, acc: 0, side: 0, c0: 0, c1: 0 });
  const at = T.at;
  const selfShake = (x, z, r, k, ms) => fx.shake(k * Math.min(1, fx.nearSelf(x, z, r) * 1.6), ms);
  const spikes = (n, x, z, r0, r1, h0, h1, rad0, rad1, life, glow, base, inten, dl = 0.012) => { for (let i = 0; i < n; i++) { const a = (i + rnd(-0.3, 0.3)) / n * TAU, r = rnd(r0, r1), h = rnd(h0, h1), px = x + Math.sin(a) * r, pz = z + Math.cos(a) * r; K3.spike(px, fx.H(px, pz), pz, a - Math.PI / 2, 0, rnd(rad0, rad1), h, rnd(0.15, 0.45) * h, life * rnd(0.85, 1.1), glow, base, inten, 0, i * dl); } };

  /** esmagamento circular; c = {hot, deep, wave} */
  function slam(x, z, r, c, big = 1, sp = true) {
    const L = fx.lod(x, z); if (!L) return; const y = fx.H(x, z), q = r / 5.5;
    D.put(DK.CRATER, x, z, r * 0.92, 0, 3.2, c.hot, c.deep, 1.7, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, r * 1.45, 0, 0.75, c.wave, c.deep, 1.2, 0.8, 0.26, 0, 1);
    M.put(MK.WALL, x, y, z, 0, 0, 0, r * 1.45, 0, 1.5 + r * 0.14, 0, 0.75, c.wave, c.deep, 1.0, 0.6);
    if (sp) spikes(P.scale < 0.5 ? 7 : 12, x, z, r * 0.5, r * 0.88, 0.8 * q, 2.1 * q, 0.2 * q + 0.08, 0.4 * q + 0.1, 1.7, c.hot, STONE_D, 1.2);
    P.emit(ST.burst, x, y + 1, z, 0, 0, 0, 2.6 * big, COL.bone, c.hot); P.emit(ST.glow, x, y + 0.8, z, 0, 0, 0, 2.6 * big, c.hot, c.deep);
    radial(fx, ST.shard, fx.n(30 * big, L), x, y + 0.2, z, 2, 8 * q, 5, 11, 1.6 * big, -1, -1, r * 0.5); radial(fx, ST.dust, fx.n(24, L), x, y + 0.3, z, 4 * q, 10 * q, 0.3, 1.8, 1.8 * q, -1, -1, r * 0.4); radial(fx, ST.shadow, fx.n(9, L), x, y + 0.5, z, 2 * q, 6 * q, 0.2, 1.4, 1.8 * q, 0x0a0708, c.deep, r * 0.5);
    radial(fx, ST.ember, fx.n(30 * big, L), x, y + 0.3, z, 2, 9 * q, 2, 7, 1.3, c.wave, c.hot, r * 0.5); radial(fx, ST.sparkLong, fx.n(16, L), x, y + 0.4, z, 9, 19, 2, 7, 1.2, COL.bone, c.hot); radial(fx, ST.ashUp, fx.n(22, L), x, y + 0.2, z, 0.5, 4, 0.5, 3, 1.4, -1, -1, r * 0.7);
  }
  const BLOOD = { hot: COL.blood, deep: COL.bloodDeep, wave: 0xffb098 };
  const IMPACT = {
    /** O Suplicante: dezenas de mãos irrompem em prece */
    treant_slam(o) {
      slam(o.x, o.z, o.r, BLOOD, 1, false); const lo = P.scale < 0.5; G.hands(lo ? 6 : 10, o.x, o.z, o.r * 0.78, 1.6, 2.6, 1.5, 1.7, COL.blood, 0x4a4040, 1.0); G.hands(lo ? 3 : 6, o.x, o.z, o.r * 0.42, 1.1, 1.8, 1.2, 1.5, COL.blood, 0x4a4040, 1.0, 0.4, 0.06);
      radial(fx, ST.petal, fx.n(20), o.x, fx.H(o.x, o.z) + 0.5, o.z, 2, 6, 2, 6, 1.2); selfShake(o.x, o.z, 22, 0.75, 420);
    },
    morvak_slam(o) {
      slam(o.x, o.z, o.r, BLOOD, 1.3); const y = fx.H(o.x, o.z); if (fx.nearSelf(o.x, o.z, 14)) fx.screen(0xd01018, 0, 0.24, 0.35);
      M.put(MK.PILLAR, o.x, y, o.z, 0, 0, 0, 1.5, 1.0, 9, 0.2, 0.6, 0xffb890, COL.blood, 0.8, 1); M.put(MK.DISC, o.x, y + 0.9, o.z, 0, 0, 0, 1.5, o.r * 0.75, 0, 1.2, 0.5, COL.goldHot, COL.blood, 1.0, 1, 0, 1.6, 0, 1);
      fx.after(0.13, () => D.put(DK.SHOCK, o.x, o.z, o.r * 1.9, 0, 0.8, COL.gold, COL.goldDeep, 0.8, 0.9, 0.12, 0, 0)); radial(fx, ST.gilt, fx.n(24), o.x, y + 0.5, o.z, 3, 10, 4, 10, 1.4, -1, -1, 2); selfShake(o.x, o.z, 32, 1, 600);
    },
    morvak_sweep(o) {
      const y = fx.H(o.x, o.z), L = fx.lod(o.x, o.z) || 0.25, A = o.angle, x = o.x, z = o.z, r = o.r;
      M.put(MK.SLASH, x, y + 0.7, z, o.rot, 0, 0, r * 0.2, r * 0.97, -A / 2, A, 0.85, 0x3a3030, 0x0c090a, 1, 0, 1.4); M.put(MK.SLASH, x, y + 1.0, z, o.rot, 0.02, 0, r * 0.28, r, -A / 2, A, 0.55, 0xff3a2c, 0x7a060e, 1.8, 0.7, 0.6, 0, 0, 0, 0.02); M.put(MK.SLASH, x, y + 1.7, z, o.rot, 0, 0.05, r * 0.84, r * 1.02, -A / 2, A, 0.4, COL.goldHot, COL.gold, 1.5, 1, 0, 0, 0, 0, 0.03);
      arcSpray(fx, ST.dust, fx.n(24, L), x, y + 0.4, z, o.rot, -A / 2, A, r * 0.4, r * 0.95, 8, 4, 1.4, 0.2, 1.8); arcSpray(fx, ST.shard, fx.n(24, L), x, y + 0.4, z, o.rot, -A / 2, A, r * 0.4, r * 0.95, 9, 4, 8, 0.2, 1.5); arcSpray(fx, ST.ember, fx.n(24, L), x, y + 0.8, z, o.rot, -A / 2, A, r * 0.4, r, 7, 4, 3, 0.2, 1.3, 0xffb098, COL.blood); arcSpray(fx, ST.petal, fx.n(30, L), x, y + 0.8, z, o.rot, -A / 2, A, r * 0.4, r, 8, 3, 3, 0.2, 1.4);
      selfShake(x, z, 26, 0.7, 350);
    },
    /** uma mão colossal brota e fecha no centro, cercada de mãos menores */
    morvak_roots(o) {
      const L = fx.lod(o.x, o.z); if (!L) return; const { x, z, r } = o, y = fx.H(x, z), a = rnd(0, TAU), lo = P.scale < 0.5;
      K3.hand(x, y, z, a, 0, r * 1.25, 1.75, 2.1, COL.blood, 0x40383a, 1.1, Math.random() < 0.5 ? 1 : -1); G.hands(lo ? 3 : 6, x, z, r * 0.68, 1.3, 2.1, 1.4, 1.85, COL.blood, 0x40383a, 1.0, a, 0.05);
      D.put(DK.CRATER, x, z, r, 0, 2.6, COL.blood, COL.bloodDeep, 1.3, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, r * 1.25, 0, 0.5, 0xffb098, COL.bloodDeep, 1.0, 0.8, 0.26, 0, 0); P.emit(ST.glow, x, y + 0.8, z, 0, 0, 0, 2.2, COL.blood, COL.bloodDeep);
      radial(fx, ST.dust, fx.n(12, L), x, y + 0.3, z, 2, 5, 0.6, 2, 1.3); radial(fx, ST.shard, fx.n(16, L), x, y + 0.2, z, 1, 4, 5, 10, 1.1, -1, -1, r * 0.6); radial(fx, ST.drip, fx.n(14, L), x, y + 0.3, z, 1, 4, 3, 8, 1.3, -1, -1, r * 0.4); radial(fx, ST.petal, fx.n(8, L), x, y + 0.4, z, 1, 3, 2, 5, 1.1); selfShake(x, z, 14, 0.4, 260);
    },
    generic(o) {
      if (o.shape === 'cone') { const A = o.angle, y = fx.H(o.x, o.z); M.put(MK.SLASH, o.x, y + 0.9, o.z, o.rot, 0, 0, o.r * 0.3, o.r, -A / 2, A, 0.5, 0xff5a40, COL.bloodMid, 1.5, 0.75, 0.4); arcSpray(fx, ST.dust, fx.n(18), o.x, y + 0.3, o.z, o.rot, -A / 2, A, o.r * 0.3, o.r, 5, 3, 1, 0.15, 1.3); }
      else if (o.shape === 'line') { const sx = Math.sin(o.rot), sz = Math.cos(o.rot); for (let d = 1; d < o.r; d += 1.6) { const x = o.x + sx * d, z = o.z + sz * d, y = fx.H(x, z); fx.after(d * 0.014, () => { spikes(2, x, z, 0.1, o.w * 0.4, 1, 2, 0.2, 0.35, 1.2, COL.blood, STONE_D, 1.2); radial(fx, ST.dust, fx.n(3), x, y + 0.2, z, 1, 3, 0.4, 1.5, 1); radial(fx, ST.ember, fx.n(5), x, y + 0.2, z, 1, 4, 2, 5, 1, 0xffb098, COL.blood); }); } }
      else slam(o.x, o.z, o.r, BLOOD); selfShake(o.x, o.z, 20, 0.5, 300);
    },
  };

  const B = {
    /** o = {id(src), skill, shape, x, z, rot, r, angle (graus), w, ms, friendly} */
    telegraph(o) {
      const ms = Math.max(0.15, (o.ms ?? 1500) / 1000), total = ms + 0.24, shape = o.shape || 'circle', r = o.r || 4, rot = o.rot || 0, ang = Math.abs(o.angle || 90) * Math.PI / 180, fr = !!o.friendly;
      if (fr && (o.skill === 'eclipse' || o.skill === 'thorn_crown')) { G[o.skill](o); return; } // estas desenham o próprio aviso
      const k = shape === 'cone' ? DK.CONE : shape === 'line' ? DK.LINE : DK.CIRCLE;
      const h = D.put(k, o.x, o.z, r + 0.5, rot, total, fr ? COL.gold : 0xe0141c, fr ? COL.goldDeep : 0x7a060e, 1.15, fr ? 0.8 : 0.12, shape === 'cone' ? ang : o.w || 2, ms / total, 2);
      const s = tele.find((q) => q.until <= fx.now) || tele[0]; s.h = h; s.src = o.id || 0; s.until = fx.now + total; if (fr) return;
      const q = { x: o.x, z: o.z, r, rot, angle: ang, w: o.w || 2, shape }, lead = o.skill === 'morvak_sweep' ? 0.08 : 0;
      fx.after(ms - lead, () => (IMPACT[o.skill] || IMPACT.generic)(q), o.id || 0);
      // brasas e cinza subindo da borda enquanto carrega
      if (shape === 'circle') { const y = fx.H(o.x, o.z); fx.emitter(ms, 14 + r * 3, () => { const a = Math.random() * TAU; P.emit(ST.ember, o.x + Math.sin(a) * r, y + 0.1, o.z + Math.cos(a) * r, 0, rnd(0.3, 1), 0, 0.9, 0xff8a70, COL.blood); if (Math.random() < 0.3) P.emit(ST.petalBlack, o.x + Math.sin(a) * r * 0.9, y + 0.1, o.z + Math.cos(a) * r * 0.9, 0, rnd(0.6, 1.8), 0, 1, 0x120c0d, COL.blood); }, o.id || 0); }
    },
    cancelTele(src) { fx.cancel(src); for (const s of tele) if (s.until > fx.now && s.src === src) { D.kill(s.h); s.until = 0; } },

    /** golpe normal conforme a família: beast = cão, insect = dedos, bone = armadura, spirit = olho, wood = suplicante, giant = Morvak */
    mobAttack(o) {
      const ms = (o.ms ?? 400) / 1000, fam = fx.family(o.id), hgt = fx.height(o.id), rad = fx.radius(o.id);
      if (fam === 'spirit') { // o Olho verte uma lágrima
        at(o); const y = hgt * 0.62; fx.follow('m', M.put(MK.ORB, o.x, o.y + y, o.z, 0, 0, 0, 0.2, 1.1, 0.12, 0, ms, 0xff6a58, COL.bloodMid, 1.2, 1), o.id, y); fx.follow('m', M.put(MK.DISC, o.x, o.y + y, o.z, 0, 0, 0, 2.2, 1.5, 0, 0.9, ms + 0.1, COL.gold, COL.goldDeep, 0.7, 1, 0, 1, 0, 0), o.id, y);
        fx.emitter(ms * 0.8, 45, () => { if (fx.feet(o.id, w)) converge(fx, Math.random() < 0.6 ? ST.drip : ST.gather, w.x, w.y + y, w.z, 0.9, 1.5, 1, -1, -1); }, o.id); return;
      }
      fx.after(ms - 0.07, () => {
        at(o); const L = fx.lod(o.x, o.z); if (!L) return; const sn = Math.sin(o.rot), cs = Math.cos(o.rot); let x = o.x + sn * (rad + 0.6), z = o.z + cs * (rad + 0.6), y = o.y + Math.min(1.1, hgt * 0.6);
        if (fam === 'beast' || fam === 'insect') {
          const ins = fam === 'insect', s = Math.random() < 0.5 ? 1 : -1; M.put(MK.CLAW, x - sn * 0.9, y + 0.1, z - cs * 0.9, o.rot, 0, -0.75 * s, 0.75, 1.75, -0.85 * s, 1.7 * s, 0.3, COL.bone, ins ? 0x7a0a12 : COL.blood, 1.45, 0.75, 0.75, 0, 0, ins ? 5 : 3); // dedos arranham em cinco
          if (ins) { radial(fx, ST.blackBlood, fx.n(10, L), x, y, z, 1, 3, 0.5, 3, 1.2); radial(fx, ST.miasma, fx.n(3, L), x, y, z, 0.3, 1.2, 0, 1); }
        } else if (fam === 'bone') { M.put(MK.SLASH, o.x, o.y + 1.05, o.z, o.rot, -0.35, 0.5, 0.7, 2.5, 1.25, -2.5, 0.36, COL.bone, COL.goldMid, 1.25, 0.6); M.put(MK.SLASH, o.x, o.y + 0.95, o.z, o.rot, -0.35, 0.5, 0.6, 2.4, 1.3, -2.6, 0.5, 0x2a2223, 0x0c090a, 1, 0, 0.2, 0, 0, 0, 0.02); }
        else {
          const gi = fam === 'giant', R0 = rad + (gi ? 4 : 2.6); M.put(MK.SLASH, o.x, o.y + hgt * 0.36, o.z, o.rot, 0.1, 0.35, R0 * 0.5, R0, 1.1, -2.2, 0.42, 0xffc8a8, COL.bloodMid, 1.1, 0.5, 0.6); M.put(MK.SLASH, o.x, o.y + hgt * 0.33, o.z, o.rot, 0.1, 0.35, R0 * 0.35, R0 * 0.96, 1.15, -2.3, 0.6, 0x3a3030, 0x0c090a, 1, 0, 1, 0, 0, 0, 0.02);
          x = o.x + sn * R0 * 0.8; z = o.z + cs * R0 * 0.8; y = fx.H(x, z); radial(fx, ST.dust, fx.n(9, L), x, y + 0.2, z, 1.5, 4, 0.2, 1, 1.2); radial(fx, ST.shard, fx.n(8, L), x, y + 0.2, z, 1, 3, 2, 5, 0.9); D.put(DK.SHOCK, x, z, R0 * 0.5, 0, 0.4, 0xd8a890, 0x3a0a0c, 0.7, 0.4, 0.3, 0, 0); selfShake(x, z, 9, gi ? 0.35 : 0.2, 160);
        }
      }, o.id);
    },

    /** preparo dos especiais (o impacto vem do telegraph; summon/enrage não têm telegraph) */
    special(o) {
      if (o.skill === 'morvak_enrage') return B.enrage(o); if (o.skill === 'morvak_summon') return B.summon(o);
      const ms = (o.ms ?? 1500) / 1000; at(o); const hgt = fx.height(o.id), tr = o.skill === 'treant_slam', rad = fx.radius(o.id);
      fx.emitter(ms * 0.85, 50, () => { const a = Math.random() * TAU, r = rnd(rad + 0.6, rad + 2.4); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + rnd(0.1, 1), o.z + Math.cos(a) * r, -Math.sin(a) * r * 1.6, hgt * 2.1, -Math.cos(a) * r * 1.6, 1.6, COL.blood, 0xffb098); if (Math.random() < 0.35) P.emit(ST.petalBlack, o.x + rnd(-1, 1) * rad, o.y + hgt * rnd(0.2, 0.8), o.z + rnd(-1, 1) * rad, 0, 1.6, 0, 1.4, 0x120c0d, COL.blood); }, o.id);
      if (tr || o.skill === 'morvak_slam') M.put(MK.DISC, o.x, o.y + hgt * 1.12, o.z, 0, 0, 0, 0.4, hgt * 0.42, 0, 1, ms, 0xffb060, COL.blood, 1.0, 1, 0, 1.1, 0, 1); // pequeno sol negro sobre o golpe
    },
    summon(o) { // o chão vira eclipse e o véu se rasga para os Olhos passarem
      const ms = (o.ms ?? 1200) / 1000; at(o); const { x, y, z } = o, rad = fx.radius(o.id) + 1.8;
      D.put(DK.SIGIL, x, z, (rad + 1.2) / 0.7, 0, ms + 0.8, 0xffa060, COL.blood, 1.2, 1, 0, 0, 1); for (let i = 0; i < 3; i++) M.put(MK.HELIX, x, y, z, 0, 0, 0, rad, rad * 0.35, 6.5, 1.1, ms + 0.3, 0xff7a60, COL.bloodMid, 1.0, 1, 0.4, 3.5, i * TAU / 3);
      for (let i = 0; i < 2; i++) { const a = o.rot + (i ? 1.3 : -1.3); M.put(MK.RIFT, x + Math.sin(a) * (rad + 1.6), y + 1.8, z + Math.cos(a) * (rad + 1.6), 0, 0, 0, 1.3, 2.1, 0, 0, ms + 0.7, 0xffb080, COL.blood, 1.4, 0); }
      fx.emitter(ms, 40, () => { P.emit(ST.orbitMote, x, y + rnd(0, 1.5), z, rnd(rad * 0.6, rad + 0.6), rnd(2, 5), Math.random() * TAU, 1.5, 0xff9a80, COL.blood); if (Math.random() < 0.16) P.emit(ST.eye, x + rnd(-rad, rad), y + rnd(1.5, 5), z + rnd(-rad, rad), 0, 0.3, 0, 1.3); }, o.id);
      fx.after(ms, () => { D.put(DK.SHOCK, x, z, rad * 2.4, 0, 0.6, 0xffb098, COL.bloodMid, 1.1, 1, 0.22, 0, 0); radial(fx, ST.eye, fx.n(9, 1, 4), x, y + 2, z, 2, 5, 0.6, 2, 1.6); radial(fx, ST.drip, fx.n(26), x, y + 1.8, z, 2, 7, 1, 6, 1.4); radial(fx, ST.shadow, fx.n(12), x, y + 0.8, z, 2, 6, 0.3, 1.5, 1.8); selfShake(x, z, 24, 0.35, 260); }, o.id);
    },
    enrage(o) {
      const ms = (o.ms ?? 1500) / 1000; at(o); const { x, y, z } = o, hgt = fx.height(o.id), rad = fx.radius(o.id);
      fx.emitter(ms, 80, () => { const a = Math.random() * TAU, r = rnd(rad + 1, rad + 4), dk = Math.random() < 0.4; P.emit(dk ? ST.gatherShadow : ST.gather, x + Math.sin(a) * r, y + rnd(0, hgt), z + Math.cos(a) * r, -Math.sin(a) * r * 3, 0, -Math.cos(a) * r * 3, 1.7, dk ? 0x0a0708 : COL.blood, dk ? COL.blood : 0xff9a80); }, o.id); D.put(DK.GLOW, x, z, rad * 3.2, 0, ms + 0.3, 0xff2a18, 0x7a0606, 0.8, 1, 0.8);
      fx.after(ms * 0.7, () => {
        D.put(DK.SHOCK, x, z, rad * 6, 0, 0.9, 0xff8a70, 0x8a080c, 1.4, 0.9, 0.28, 0, 1); D.put(DK.SHOCK, x, z, rad * 3.8, 0, 0.6, COL.goldHot, COL.blood, 1.2, 1, 0.26, 0, 0); D.put(DK.CRATER, x, z, rad * 2.1, 0, 3.5, 0xff3020, 0x7a060a, 1.7, 1);
        M.put(MK.WALL, x, y, z, 0, 0, 0, rad * 4.6, 0, 3, 0, 0.8, 0xff6a50, 0x7a060a, 1.1, 0.8); M.put(MK.PILLAR, x, y, z, 0, 0, 0, rad * 1.15, rad * 1.5, hgt * 1.9, 0.7, 1.1, 0xff7a60, 0xb00c10, 0.95, 1); M.put(MK.DISC, x, y + hgt * 0.95, z, 0, 0, 0, 1, hgt * 1.0, 0, 1.4, 1.5, COL.goldHot, COL.blood, 1.0, 1, 0, 2.5, 0, 0.0);
        P.emit(ST.burst, x, y + hgt * 0.6, z, 0, 0, 0, 5, 0xffd0c0, COL.blood); radial(fx, ST.ember, fx.n(60), x, y + hgt * 0.4, z, 3, 13, 1, 7, 1.7, 0xffa088, 0xff2010); radial(fx, ST.petal, fx.n(40), x, y + hgt * 0.5, z, 3, 11, 1, 6, 1.6); radial(fx, ST.shadow, fx.n(18), x, y + 0.6, z, 3, 9, 0.4, 2, 2.4); radial(fx, ST.dust, fx.n(14), x, y + 0.3, z, 6, 12, 0.3, 1, 1.8);
        selfShake(x, z, 40, 0.9, 700); if (fx.nearSelf(x, z, 34)) fx.screen(0xe01018, 0.04, 0.32, 0.7);
      }, o.id);
    },

    /** o = {id(src), dstId, skill, ms, color?} */
    projectile(o) {
      const k = PROJ[o.skill] || PROJ.tear;
      if (o.id && k !== PROJ.tear) { at(o); T.muzzle(o.id, v, o); if (k.lance) v.y = Math.max(v.y, o.y + 1.95); } else if (!o.id || !fx.center(o.id, v)) { if (o.x === undefined) return; v.set(o.x, o.y ?? fx.H(o.x, o.z) + 1, o.z); }
      const p = proj.find((q) => !q.on) || proj[0]; if (p.on) finish(p); p.on = true; p.k = k; p.x = p.px = v.x; p.y = p.py = v.y; p.z = p.pz = v.z; p.dst = o.dstId || 0;
      if (p.dst && fx.center(p.dst, w)) aim(p); else { p.tx = o.tx ?? p.x; p.ty = o.ty ?? p.y; p.tz = o.tz ?? p.z + 6; }
      const c0 = o.color ?? k.c0, c1 = o.color ?? k.c1; p.c0 = c0; p.c1 = c1; p.t0 = fx.now; p.dur = Math.max(0.08, (o.ms ?? 450) / 1000); p.acc = 0; p.side = rnd(-k.side, k.side);
      p.rb = R.open(1, k.life, c0, c1, 1.5, k.w0); p.rb2 = R.open(k.lance ? 2 : 1, k.life * 1.4, k.lance ? COL.blood : c1, k.lance ? COL.bloodDeep : c1, k.lance ? 1.3 : 0.7, k.w1); p.orb = M.put(MK.ORB, p.x, p.y, p.z, 0, 0, 0, k.orb, k.orb * 1.1, 0.12, 0, p.dur + 0.15, c0, c1, 1.45, 1);
      if (k.lance) { const l = Math.hypot(p.tx - p.x, p.ty - p.y, p.tz - p.z) || 1; p.lance = K3.lance(p.x, p.y, p.z, (p.tx - p.x) / l, (p.ty - p.y) / l, (p.tz - p.z) / l, 0, 3.0, 0.18, 0.01, p.dur + 0.1, COL.bloodHot, 0x5a060a, 1.5, 22); }
      P.emit(ST.flare, p.x, p.y, p.z, 0, 0, 0, k === PROJ.m_basic ? 0.9 : 1.3, COL.bone, c1); radial(fx, ST[k.trail], fx.n(6), p.x, p.y, p.z, 1, 3, -1, 2);
    },
    projHit(o) {
      const { x, y, z } = o, k = o.k || PROJ.tear, c0 = o.c0 ?? k.c0, c1 = o.c1 ?? k.c1, L = fx.lod(x, z); if (!L) return;
      if (k.lance) { let dx = x - (o.sx ?? x), dz = z - (o.sz ?? z - 1); const l = Math.hypot(dx, dz) || 1; G.lanceHit({ x, y, z, dx: dx / l, dz: dz / l }); return; }
      const s = k.tear ? 1.15 : 0.85; P.emit(ST.burst, x, y, z, 0, 0, 0, s, k.tear ? 0xffd8c8 : COL.bone, c1); P.emit(ST.glow, x, y, z, 0, 0, 0, 0.8 * s, c1, c1); P.emit(ST.ring, x, y, z, 0, 0, 0, 1.2 * s, c0, c1);
      if (k.tear) { radial(fx, ST.drip, fx.n(24, L), x, y, z, 1.5, 6, -1, 5, 1.2); radial(fx, ST.bloodMist, fx.n(5, L), x, y, z, 0.5, 2, -0.2, 0.8, 1.1); P.emit(ST.lily, x, y, z, 0, 0, 0, 1.3); D.put(DK.BLOOD, x, z, 1.2, rnd(0, 6), 2.4, 0xc01018, 0x36040a, 1, 0, 0, 0, 0); }
      else { radial(fx, ST.mote, fx.n(10, L), x, y, z, 1.5, 5, -1.5, 3.5); radial(fx, ST.sparkLong, fx.n(8, L), x, y, z, 4, 9, -3, 5, 0.9); P.emit(ST.halo, x, y, z, 0, 0, 0, 0.9); }
    },
  };
  /** alvo do projétil: centro do corpo, no máximo à altura do peito em criaturas grandes */
  function aim(p) { const f = fx.ent(p.dst), y0 = f ? fx.H(f.x, f.z) : w.y - 1; p.tx = w.x; p.ty = Math.min(w.y, y0 + 2.4); p.tz = w.z; }
  function finish(p) { p.on = false; R.close(p.rb); R.close(p.rb2); M.kill(p.orb); K3.kill(p.lance); p.lance = 0; B.projHit({ x: p.tx, y: p.ty, z: p.tz, c0: p.c0, c1: p.c1, k: p.k, sx: p.x, sz: p.z }); }
  B.update = (dt) => {
    for (const p of proj) {
      if (!p.on) continue; if (p.dst && fx.center(p.dst, w)) aim(p); const k = p.k;
      const u = Math.min(1, (fx.now - p.t0) / p.dur), e = u * u * 0.35 + u * 0.65, b = Math.sin(u * Math.PI), dx = p.tx - p.x, dz = p.tz - p.z, l = Math.hypot(dx, dz) || 1;
      const x = p.x + dx * e - dz / l * b * p.side, y = p.y + (p.ty - p.y) * e + b * k.arc, z = p.z + dz * e + dx / l * b * p.side;
      R.push(p.rb, x, y, z); R.push(p.rb2, x, y, z); M.move(p.orb, x, y, z); if (p.lance) { const q = Math.hypot(dx, p.ty - p.y, dz) || 1; K3.move(p.lance, x, y, z, dx / q, (p.ty - p.y) / q, dz / q); }
      p.acc = Math.min(p.acc + dt * k.rate * Math.max(0.35, P.scale), 12);
      while (p.acc >= 1) { p.acc--; const f = Math.random(), X = p.px + (x - p.px) * f, Y = p.py + (y - p.py) * f, Z = p.pz + (z - p.pz) * f; P.emit(ST[k.trail], X + rnd(-0.1, 0.1), Y + rnd(-0.1, 0.1), Z + rnd(-0.1, 0.1), rnd(-0.6, 0.6), rnd(-0.6, 0.6), rnd(-0.6, 0.6), 0.85); }
      p.px = x; p.py = y; p.pz = z; if (u >= 1) finish(p);
    }
  };
  B.clear = () => { for (const p of proj) p.on = false; for (const s of tele) s.until = 0; };
  B.IMPACT = IMPACT;
  return B;
}
