// Arauto do Eclipse. Ouro sagrado, sangue e sombra; tudo sincronizado com o preparo (o.ms).
import * as THREE from 'three';
import { SKILLS } from '../../shared/data/classes.js';
import { ST, COL } from './styles.js';
import { DK } from './decals.js';
import { MK } from './meshfx.js';
import { rnd, TAU } from './common.js';
import { radial, converge } from './tools.js';
const p = new THREE.Vector3(), q = new THREE.Vector3();

export function createMage(fx, T) {
  const { P, D, M } = fx, K3 = fx.K3;
  /** mãos de pedra em roda, voltadas para o centro */
  const hands = (n, x, z, r, h0, h1, grip, life, glow, base, inten, a0 = 0, delay = 0) => { for (let i = 0; i < n; i++) { const a = a0 + (i + rnd(-0.15, 0.15)) / n * TAU, X = x + Math.sin(a) * r, Z = z + Math.cos(a) * r; K3.hand(X, fx.H(X, Z), Z, a + Math.PI, rnd(0.05, 0.3), rnd(h0, h1), grip, life * rnd(0.92, 1.05), glow, base, inten, i % 2 ? 1 : -1, delay + i * 0.03); } };

  /** onde pendurar o sol negro: o mais alto possível sem sair do quadro (a câmera de jogo olha para baixo); resultado em q */
  function skyAnchor(x, y, z) {
    const cam = fx.ctx.camera, dx = x - cam.position.x, dz = z - cam.position.z, l = Math.hypot(dx, dz) || 1; let up = 7.2, back = 0; if (l > 45) { q.set(x, y + up, z); return; }
    for (let i = 0; i < 14; i++) { q.set(x + dx / l * back, y + up, z + dz / l * back); p.copy(q).setY(q.y + 2.3).project(cam); if (p.z < 1 && p.y < 0.86) return; up = Math.max(4.2, up - 0.35); back = Math.min(5, back + 0.45); }
  }

  const G = {
    hands,
    m_basic(o) {
      const ms = (o.ms ?? SKILLS.m_basic.windup) / 1000; T.at(o); if (!fx.lod(o.x, o.z)) return; T.muzzle(o.id, p, o);
      const h = M.put(MK.ORB, p.x, p.y, p.z, 0, 0, 0, 0.1, 0.55, 0.12, 0, ms + 0.03, COL.goldHot, COL.goldMid, 1.3, 1);
      fx.emitter(ms, 45, () => { T.muzzle(o.id, p, o); M.move(h, p.x, p.y, p.z); converge(fx, ST.gather, p.x, p.y, p.z, 0.4, 0.9, 0.8); }, o.id);
      T.trail(o.id, ms - 0.12, ms + 0.1, COL.goldHot, COL.goldDeep, 1);
    },

    blood_lance(o) { // a lança se forma acima do ombro, bebendo sangue do ar
      const ms = (o.ms ?? SKILLS.blood_lance.windup) / 1000; T.at(o); const L = fx.lod(o.x, o.z); if (!L) return; let h = 0, orb = 0;
      const place = () => { T.at(o); T.muzzle(o.id, p, o); p.y = Math.max(p.y, o.y + 1.95); T.mark(o, q); const l = q.distanceTo(p) || 1; q.sub(p).multiplyScalar(1 / l); };
      place(); h = K3.lance(p.x, p.y, p.z, q.x, q.y, q.z, 0, 2.9, 0.17, ms * 0.85, ms + 0.02, COL.bloodHot, 0x5a060a, 1.5); orb = M.put(MK.ORB, p.x, p.y, p.z, 0, 0, 0, 0.3, 1.0, 0.1, 0, ms + 0.04, 0xff3a30, COL.bloodMid, 1.1, 0.9);
      fx.emitter(ms, 130, () => { place(); K3.move(h, p.x, p.y, p.z, q.x, q.y, q.z); M.move(orb, p.x, p.y, p.z); converge(fx, Math.random() < 0.7 ? ST.drip : ST.gather, p.x, p.y, p.z, 0.8, 1.7, 1.1, 0xe8202a, COL.bloodMid); }, o.id);
      T.fol(o.id)('d', D.put(DK.RUNES, o.x, o.z, 1.5, 0, ms + 0.25, 0xff4a38, COL.bloodMid, 1.1, 1, 2, 0, 0, true));
      fx.after(ms, () => { place(); P.emit(ST.ring, p.x, p.y, p.z, 0, 0, 0, 0.75, 0xffc0a8, COL.blood); radial(fx, ST.drip, fx.n(9, L), p.x, p.y, p.z, 1, 3, -0.5, 2); }, o.id);
    },
    /** a lança atravessa o alvo; o = {x,y,z, dx,dz, dstId} */
    lanceHit(o) {
      const { x, y, z, dx, dz } = o, L = fx.lod(x, z); if (!L) return; const gy = fx.H(x, z);
      K3.lance(x + dx * 0.7, y, z + dz * 0.7, dx, -0.1, dz, 0, 2.5, 0.15, 0.01, 0.55, COL.bloodHot, 0x5a060a, 1.3, 2);
      M.put(MK.BEAM, x - dx * 0.4, y, z - dz * 0.4, dx * 4.6, -0.3, dz * 4.6, 0.34, 0, 0, 0, 0.3, 0xff6a50, COL.blood, 1.5, 0.85);
      const roll = rnd(-0.5, 0.5); M.put(MK.CUT, x, y, z, 0, 0, 0, 1.5, 0.12, roll, 0, 0.24, COL.bone, COL.blood, 1.5, 0, 1);
      P.emit(ST.burst, x, y, z, 0, 0, 0, 1.5, 0xffe0d0, COL.blood); P.emit(ST.lily, x, y, z, 0, 0, 0, 1.7); P.emit(ST.ring, x + dx * 0.8, y, z + dz * 0.8, 0, 0, 0, 1.7, 0xff9a80, COL.blood);
      for (let i = fx.n(30, L); i--;) { const e = rnd(-0.45, 0.45), s = rnd(4, 12), ca = Math.cos(e), sa = Math.sin(e); P.emit(ST.drip, x + dx * 0.5, y, z + dz * 0.5, (dx * ca - dz * sa) * s, rnd(-0.5, 5), (dz * ca + dx * sa) * s, 1.3); }
      radial(fx, ST.bloodMist, fx.n(8, L), x + dx * 0.6, y, z + dz * 0.6, 0.6, 2.4, -0.2, 1, 1.1); radial(fx, ST.petal, fx.n(9, L), x, y, z, 1, 3.5, 0.5, 3);
      D.put(DK.BLOOD, x + dx * 1.4, z + dz * 1.4, 1.9, rnd(0, 6), 3.2, 0xc81018, 0x3a0408, 1, 0, 0, 0, 0); D.put(DK.GLOW, x, z, 2, 0, 0.35, 0xff4030, COL.bloodMid, 0.7, 1, 0.1, 0, 0);
    },

    /** preparo do salto; origem e destino vêm do s:move (veilJump) */
    veil_step(o) {
      const ms = (o.ms ?? SKILLS.veil_step.windup) / 1000; T.at(o); if (!fx.lod(o.x, o.z)) return; const y = o.y + 1;
      for (let i = fx.n(16); i--;) converge(fx, ST.gatherShadow, o.x, y, o.z, 1.1, 1.9, 1.2, 0x0a0708, COL.goldDeep); for (let i = fx.n(14); i--;) converge(fx, ST.gather, o.x, y, o.z, 1.2, 2);
      M.put(MK.RIFT, o.x, y + 0.05, o.z, 0, 0, 0, 0.9, 1.35, 0, 0, ms + 0.4, COL.goldHot, COL.goldMid, 1.3, 0);
    },
    /** o = {id, x,z (origem), tx,tz} */
    veilJump(o) {
      const L = Math.max(fx.lod(o.x, o.z), fx.lod(o.tx, o.tz)); if (!L) return; const y0 = fx.H(o.x, o.z), y1 = fx.H(o.tx, o.tz), dx = o.tx - o.x, dz = o.tz - o.z, len = Math.hypot(dx, dz) || 1;
      // origem: o corpo implode em sombra e deixa a fenda aberta
      radial(fx, ST.shadow, fx.n(14, L), o.x, y0 + 0.9, o.z, 0.3, 1.6, 0, 1.2, 1.15, 0x0a0708, 0x8a5a18, 0.2); radial(fx, ST.petalBlack, fx.n(16, L), o.x, y0 + 0.9, o.z, 0.5, 2.6, 0.4, 2.4, 1.1); D.put(DK.SHOCK, o.x, o.z, 2.2, 0, 0.4, COL.gold, COL.goldDeep, 0.8, 0.9, 0.25, 0, 0);
      // costura entre os dois pontos
      M.put(MK.BEAM, o.x, y0 + 1.05, o.z, dx, y1 - y0, dz, 0.42, 0, 0, 0, 0.34, COL.goldHot, COL.goldMid, 1.1, 0, 0, 0, 0, 1);
      for (let i = fx.n(Math.min(26, len * 2.6), L); i--;) { const f = Math.random(); P.emit(i % 3 ? ST.petalBlack : ST.mote, o.x + dx * f, y0 + (y1 - y0) * f + rnd(0.4, 1.7), o.z + dz * f, dx / len * rnd(0, 2), rnd(-0.2, 0.8), dz / len * rnd(0, 2), 0.9); }
      // destino: véu rasgado, pétalas e cinza
      const { tx: x, tz: z } = o; M.put(MK.RIFT, x, y1 + 1.15, z, 0, 0, 0, 1.25, 1.75, 0, 0, 0.62, COL.goldHot, COL.goldMid, 1.4, 0); D.put(DK.SIGIL, x, z, 2.1, 0, 0.9, COL.goldHot, COL.goldMid, 1.1, 1, 0, 0, 1);
      radial(fx, ST.petal, fx.n(30, L), x, y1 + 1, z, 1.4, 5, 0.5, 3.6, 1.15); radial(fx, ST.petalBlack, fx.n(18, L), x, y1 + 0.9, z, 1.2, 4, 0.4, 3, 1.1); radial(fx, ST.ash, fx.n(16, L), x, y1 + 0.8, z, 1, 4, 0.3, 2.5); radial(fx, ST.mote, fx.n(14, L), x, y1 + 0.9, z, 1, 4, 0, 3); radial(fx, ST.shadow, fx.n(6, L), x, y1 + 0.5, z, 0.8, 2.2, 0.1, 0.6, 0.9, 0x0a0708, 0x8a5a18);
      P.emit(ST.ring, x, y1 + 1.1, z, 0, 0, 0, 1.6, COL.goldHot, COL.goldMid); if (fx.isSelf(o.id)) fx.screen(0x000000, 0, 0.34, 0.3);
    },

    /** área no chão: chamado pelo s:tele amigo. o = {id, x, z, r, ms} */
    thorn_crown(o) {
      const S = SKILLS.thorn_crown, ms = (o.ms ?? S.windup) / 1000, r = o.r ?? S.radius, { x, z } = o, y = fx.H(x, z), L = fx.lod(x, z); if (!L) return;
      D.put(DK.CIRCLE, x, z, r + 0.5, 0, ms + 0.2, COL.gold, COL.goldDeep, 1, 0.8, 2, ms / (ms + 0.2), 2); if (o.id) { T.at(o.src ??= { id: o.id }); T.fol(o.id)('d', D.put(DK.RUNES, o.src.x, o.src.z, 1.7, 0, ms + 0.3, COL.goldHot, COL.goldMid, 1, 1, 2, 0, 0, true)); }
      fx.emitter(ms, 60 * L, () => { const a = Math.random() * TAU, d = r * rnd(0.75, 1); P.emit(Math.random() < 0.5 ? ST.ember : ST.ashUp, x + Math.sin(a) * d, y + 0.1, z + Math.cos(a) * d, -Math.sin(a) * 1.5, rnd(0.4, 1.4), -Math.cos(a) * 1.5); });
      fx.after(ms, () => {
        const lo = P.scale < 0.5, n = lo ? 9 : 15, m = lo ? 5 : 9;
        for (let i = 0; i < n; i++) { const a = i / n * TAU, big = i % 3 === 0, X = x + Math.sin(a) * r * 0.84, Z = z + Math.cos(a) * r * 0.84; K3.spike(X, fx.H(X, Z), Z, a - Math.PI / 2, 0, big ? 0.3 : 0.2, big ? 3.0 : rnd(1.5, 2), big ? 0.85 : 0.5, rnd(1.7, 1.95), COL.gold, 0xb8842c, 0.7, 0.9, i * 0.006); }
        for (let i = 0; i < m; i++) { const a = (i + 0.5) / m * TAU, d = r * rnd(0.32, 0.5), X = x + Math.sin(a) * d, Z = z + Math.cos(a) * d; K3.spike(X, fx.H(X, Z), Z, a + Math.PI / 2, 0, rnd(0.14, 0.22), rnd(1.1, 2.1), rnd(0.3, 0.6), rnd(1.5, 1.8), COL.gold, 0x2a2223, 1.3, 0.1, 0.04 + i * 0.008); }
        M.put(MK.DISC, x, y + 3.6, z, 0, 0, 0, 1.2, 3.6, 0, 1, 0.75, COL.goldHot, COL.goldMid, 0.95, 1, 0, 2.2, 0, 0.0); // auréola que coroa os espinhos
        D.put(DK.CRATER, x, z, r * 0.95, 0, 2.4, COL.gold, COL.goldDeep, 1.4, 1, 0, 0, 1); D.put(DK.SHOCK, x, z, r * 1.35, 0, 0.6, COL.goldHot, COL.goldDeep, 1.05, 0.8, 0.24, 0, 0); M.put(MK.WALL, x, y, z, 0, 0, 0, r * 1.2, 0, 1.3, 0, 0.55, COL.gold, COL.goldDeep, 0.9, 0.7);
        radial(fx, ST.gilt, fx.n(26, L), x, y + 0.4, z, 1, 5, 3, 8, 1.2, -1, -1, r * 0.8); radial(fx, ST.thorn, fx.n(12, L), x, y + 0.4, z, 1, 5, 4, 8, 1, -1, -1, r * 0.8); radial(fx, ST.shard, fx.n(14, L), x, y + 0.2, z, 1, 4, 3, 7, 1, -1, -1, r * 0.8); radial(fx, ST.dust, fx.n(14, L), x, y + 0.2, z, 2, 5, 0.2, 1, 1.2, -1, -1, r * 0.7); radial(fx, ST.ember, fx.n(24, L), x, y + 0.3, z, 0.5, 4, 1, 5, 1.1, -1, -1, r * 0.8);
        fx.shake(0.34 * Math.min(1, fx.nearSelf(x, z, 20) * 1.6), 260);
      });
    },

    gilded_veil(o) { // o casulo em si vem do s:buff
      const ms = (o.ms ?? SKILLS.gilded_veil.windup) / 1000; T.at(o); if (!fx.lod(o.x, o.z)) return;
      fx.emitter(ms, 110, () => { const a = Math.random() * TAU, r = rnd(1.2, 1.9); P.emit(ST.gather, o.x + Math.sin(a) * r, o.y + rnd(0, 0.5), o.z + Math.cos(a) * r, -Math.sin(a) * r * 2.2, 4.5, -Math.cos(a) * r * 2.2); }, o.id);
      T.fol(o.id)('d', D.put(DK.RUNES, o.x, o.z, 1.8, 0, ms + 1.0, COL.goldHot, COL.goldMid, 1.15, 1, 2, 0, 1, true));
    },
    veilShatter(id) {
      if (!fx.feet(id, p)) return; const { x, y, z } = p; if (!fx.lod(x, z)) return;
      M.put(MK.SHELL, x, y, z, 0, 0, 0, 0.95, 2.35, 0.9, 1, 0.5, COL.goldHot, COL.goldMid, 1.2, 0.8); radial(fx, ST.gilt, fx.n(34), x, y + 1.1, z, 1.5, 5.5, 0, 4.5, 1.15, -1, -1, 0.8); radial(fx, ST.twinkle, fx.n(10), x, y + 1.1, z, 0.8, 3, 0, 2); P.emit(ST.ring, x, y + 1.1, z, 0, 0, 0, 1.6);
    },

    /** O ultimate. o = {id, x, z, r, ms}: sol negro acima do alvo, o Olho se abre, três pulsos de raios. */
    eclipse(o) {
      const S = SKILLS.eclipse, ms = (o.ms ?? S.windup) / 1000, r = o.r ?? S.radius, tk = S.tickMs / 1000, N = S.ticks, { x, z } = o, y = fx.H(x, z), L = fx.lod(x, z) || 0.25, end = ms + (N - 1) * tk, lo = P.scale < 0.5, near = fx.nearSelf(x, z, 40) > 0; skyAnchor(x, y, z); const sx = q.x, sz = q.z, top = q.y;
      if (near) fx.darken(0.22, 0.88, end + 0.75);
      M.put(MK.DISC, sx, top, sz, 0, 0, 0, 0.6, 5.6, 0, 1.15, end + 0.7, COL.goldHot, COL.goldMid, 1.25, 1, 0, (end + 0.7) / (ms * 0.9), 0, 2);
      D.put(DK.SIGIL, x, z, r / 0.70, 0, end + 0.6, COL.goldHot, COL.goldMid, 1.1, 1, 0, 0, 2);
      if (o.id) { T.at(o.src ??= { id: o.id }); const f = T.fol(o.id); f('d', D.put(DK.RUNES, o.src.x, o.src.z, 2.2, 0, end + 0.2, COL.goldHot, COL.goldMid, 1.1, 1, 2.2, 0, 1, true)); f('m', M.put(MK.HELIX, o.src.x, o.src.y ?? y, o.src.z, 0, 0, 0, 0.9, 0.5, 3, 1.5, ms, COL.gold, COL.goldDeep, 0.9, 1, 0.12, 4, 0)); }
      // mãos em súplica erguem-se em volta, voltadas para o sol
      hands(lo ? 5 : 8, x, z, r * 0.86, 2.2, 3.3, 0.45, end + 0.9, COL.gold, 0x37302f, 0.9, rnd(0, 1), ms * 0.25);
      // cinza, pétalas e luz sugadas para cima
      fx.emitter(ms, 120 * L, () => { const a = Math.random() * TAU, d = r * Math.sqrt(Math.random()), u = Math.random(), X = x + Math.sin(a) * d, Z = z + Math.cos(a) * d; if (u < 0.45) P.emit(ST.gather, X, y + 0.1, Z, -Math.sin(a) * d * 1.6, 12, -Math.cos(a) * d * 1.6, 1.4, COL.goldMid, COL.goldHot, 0, 0.5); else if (u < 0.8) P.emit(ST.petalBlack, X, y + 0.1, Z, -Math.sin(a) * d * 0.8, rnd(4, 8), -Math.cos(a) * d * 0.8, 1.3); else P.emit(ST.petal, X, y + 0.2, Z, -Math.sin(a) * d * 0.8, rnd(4, 8), -Math.cos(a) * d * 0.8, 1.2); });
      for (let i = 0; i < N; i++) fx.after(ms + i * tk - 0.05, () => pulse(i === N - 1, i));
      const pulse = (last, idx) => {
        const n = lo ? 5 : 9, a0 = idx * 0.7 + rnd(0, 0.5);
        M.put(MK.BEAM, sx, top - 0.8, sz, x - sx, y - top + 0.7, z - sz, last ? 2.6 : 1.7, 0, 0, 0, last ? 0.6 : 0.42, COL.goldHot, COL.goldMid, 1.3, 0, 0, 0, 0, 1);
        for (let i = 0; i < n; i++) { const a = a0 + (i + rnd(-0.25, 0.25)) / n * TAU, d = r * rnd(0.35, 0.92), X = x + Math.sin(a) * d, Z = z + Math.cos(a) * d, Y = fx.H(X, Z); M.put(MK.BEAM, sx + Math.sin(a) * 1.6, top - 0.6, sz + Math.cos(a) * 1.6, X - sx - Math.sin(a) * 1.6, Y - top + 0.6, Z - sz - Math.cos(a) * 1.6, last ? 0.75 : 0.55, 0, 0, 0, rnd(0.3, 0.45), COL.goldHot, COL.goldMid, 1.25, 0, 0, 0, 0, 1, i * 0.012); radial(fx, ST.sparkLong, fx.n(3, L), X, Y + 0.2, Z, 2, 7, 2, 7, 1.1); radial(fx, ST.gilt, fx.n(2, L), X, Y + 0.2, Z, 1, 4, 3, 7); P.emit(ST.shadow, X, Y + 0.4, Z, 0, 0.8, 0, 1.3, 0x0a0708, 0x9a6418); }
        P.emit(ST.halo, sx, top, sz, 0, 0, 0, last ? 11 : 8, COL.goldHot, COL.goldMid); D.put(DK.SHOCK, x, z, r * (last ? 1.6 : 1.08), 0, last ? 0.8 : 0.5, COL.goldHot, COL.goldDeep, last ? 1.3 : 1, 0.85, last ? 0.3 : 0.2, 0, 1); M.put(MK.WALL, x, y, z, 0, 0, 0, r * (last ? 1.5 : 1.05), 0, last ? 2.6 : 1.3, 0, last ? 0.8 : 0.5, COL.gold, COL.goldDeep, last ? 1.1 : 0.85, 0.7);
        P.emit(ST.burst, x, y + 0.8, z, 0, 0, 0, last ? 4.2 : 2.6); radial(fx, ST.ember, fx.n(last ? 44 : 18, L), x, y + 0.4, z, 2, 10, 1, 7, 1.4, -1, -1, r * 0.5); radial(fx, ST.shard, fx.n(last ? 22 : 8, L), x, y + 0.2, z, 2, 7, 4, 10, 1.3, -1, -1, r * 0.5); radial(fx, ST.dust, fx.n(last ? 20 : 8, L), x, y + 0.3, z, 4, 9, 0.3, 1.4, 1.5);
        if (last) {
          D.put(DK.CRATER, x, z, r * 0.95, 0, 3.6, COL.gold, 0x8a1408, 1.7, 1, 0, 0, 1); radial(fx, ST.petalBlack, fx.n(34, L), sx, top, sz, 2, 9, -3, 4, 1.7, -1, -1, 1.5); radial(fx, ST.petal, fx.n(24, L), sx, top, sz, 2, 8, -3, 3, 1.6, -1, -1, 1.5); radial(fx, ST.gilt, fx.n(26, L), x, y + 0.4, z, 3, 9, 4, 11, 1.4);
          if (near) fx.screen(COL.gold, 0, 0.16, 0.4); if (fx.isSelf(o.id)) fx.hold(0.07);
        }
        fx.shake((last ? 0.9 : 0.4) * Math.min(1, fx.nearSelf(x, z, 34) * 1.6), last ? 520 : 220);
      };
    },
  };
  return G;
}
