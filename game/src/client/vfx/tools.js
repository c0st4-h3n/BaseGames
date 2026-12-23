// Ferramentas comuns às habilidades: leques de partículas, posição do conjurador, ponta da arma e rastro da lâmina.
import * as THREE from 'three';
import { rnd, TAU } from './common.js';
import { COL } from './styles.js';
const v = new THREE.Vector3(), w = new THREE.Vector3();

/** partículas lançadas pela lâmina ao longo de um arco horizontal */
export function arcSpray(fx, st, n, x, y, z, yaw, a0, sweep, r0, r1, tan, out, up, dur, k = 1, c0 = -1, c1 = -1) {
  for (let i = 0; i < n; i++) {
    const f = Math.random(), a = yaw + a0 + sweep * f, r = rnd(r0, r1), s = Math.sin(a), c = Math.cos(a), sg = Math.sign(sweep), T = tan * rnd(0.5, 1.2), O = out * rnd(0.4, 1.2);
    fx.P.emit(st, x + s * r, y + rnd(-0.12, 0.12), z + c * r, s * O + c * sg * T, up * rnd(-0.3, 1), c * O - s * sg * T, k, c0, c1, f * dur);
  }
}
/** explosão radial: n partículas em leque para cima */
export function radial(fx, st, n, x, y, z, sp0, sp1, up0, up1, k = 1, c0 = -1, c1 = -1, r = 0.1, delay = 0) {
  for (let i = 0; i < n; i++) { const a = Math.random() * TAU, s = Math.sin(a), c = Math.cos(a), sp = rnd(sp0, sp1), q = r * rnd(0.3, 1); fx.P.emit(st, x + s * q, y, z + c * q, s * sp, rnd(up0, up1), c * sp, k, c0, c1, delay); }
}
/** jorro dirigido: cone em torno de (dx,dz) */
export function jet(fx, st, n, x, y, z, dx, dz, spread, sp0, sp1, up0, up1, k = 1, c0 = -1, c1 = -1) {
  for (let i = 0; i < n; i++) { const e = rnd(-spread, spread), ca = Math.cos(e), sa = Math.sin(e), sp = rnd(sp0, sp1); fx.P.emit(st, x, y, z, (dx * ca - dz * sa) * sp, rnd(up0, up1), (dz * ca + dx * sa) * sp, k, c0, c1); }
}
/** partículas convergindo para (x,y,z) de um raio r0..r1 em ~0,3 s */
export function converge(fx, st, x, y, z, r0, r1, k = 1, c0 = -1, c1 = -1, flat = 1) {
  const a = Math.random() * TAU, e = rnd(-0.9, 0.9) * flat, r = rnd(r0, r1), sx = Math.sin(a) * Math.cos(e) * r, sy = Math.sin(e) * r, sz = Math.cos(a) * Math.cos(e) * r;
  fx.P.emit(st, x + sx, y + sy, z + sz, -sx * 3.2, -sy * 3.2, -sz * 3.2, k, c0, c1);
}

export function createTools(fx) {
  const { R } = fx; const tipCache = new Map(); const trails = []; for (let i = 0; i < 8; i++) trails.push({ h: 0, bone: null, tip: null, t1: 0 });
  const FILES = ['hero', 'gear_mage', 'gear_assassin'];
  /** ponta da arma no espaço do osso, medida na malha-fonte (o core funde as peças; na entidade não dá para medir) */
  function weaponTip(id, hand) {
    const name = fx.ent(id)?.look?.gear?.weapon; if (!name) return null; const key = hand + name; let tip = tipCache.get(key); if (tip !== undefined) return tip; tip = null;
    let src = null; for (const f of FILES) { src = fx.ctx.assets?.get?.(f)?.scene.getObjectByName(name); if (src) break; } if (!src) return null; const staff = name.startsWith('staff'); let best = -1e9;
    src.traverse((mesh) => {
      if (!mesh.isSkinnedMesh) return; const i = mesh.skeleton.bones.findIndex((b) => b.name === hand); if (i < 0) return; const p = mesh.geometry.attributes.position, si = mesh.geometry.attributes.skinIndex, sw = mesh.geometry.attributes.skinWeight;
      for (let k = 0; k < p.count; k++) {
        let mine = 0; for (let q = 0; q < 4; q++) if (si.getComponent(k, q) === i) mine += sw.getComponent(k, q); if (mine < 0.2) continue; // adagas vêm em par: só a desta mão
        v.fromBufferAttribute(p, k).applyMatrix4(mesh.bindMatrix); const hy = v.y; v.applyMatrix4(mesh.skeleton.boneInverses[i]); const l = staff ? hy : v.lengthSq(); if (l > best) { best = l; tip = (tip || new THREE.Vector3()).copy(v); }
      }
    });
    tipCache.set(key, tip); return tip;
  }
  const T = {
    v, w,
    /** atualiza o.x/y/z/rot com a posição atual do dono */
    at(o) { if (o.id && fx.feet(o.id, v)) { o.x = v.x; o.y = v.y; o.z = v.z; o.rot = fx.yaw(o.id, o.dstId); } else o.y ??= fx.H(o.x, o.z); return o; },
    /** ponta do cajado (ou um ponto acima do ombro, se a arma não puder ser medida) */
    muzzle(id, out, o) {
      const bone = id && fx.view(id)?.bone?.('hand_r'), tip = bone && weaponTip(id, 'hand_r');
      if (tip) { bone.updateWorldMatrix(true, false); out.copy(tip).applyMatrix4(bone.matrixWorld); if (out.y > (o?.y ?? out.y - 1) + 0.6) return out; }
      const x = o?.x ?? 0, z = o?.z ?? 0, r = o?.rot ?? 0; return out.set(x + Math.sin(r) * 0.55 - Math.cos(r) * 0.45, (o?.y ?? fx.H(x, z)) + 1.85, z + Math.cos(r) * 0.55 + Math.sin(r) * 0.45);
    },
    trail(id, t0, t1, c0 = COL.bone, c1 = COL.goldMid, inten = 1.3, hand = 'hand_r') {
      if (!id) return; fx.after(t0, () => {
        const bone = fx.view(id)?.bone?.(hand); if (!bone) return; const tip = weaponTip(id, hand); if (!tip) return;
        const s = trails.find((q) => !q.h); if (!s) return; s.h = R.open(0, 0.16, c0, c1, inten); s.bone = bone; s.tip = tip; s.t1 = fx.now + (t1 - t0);
      }, id);
    },
    update() {
      for (const s of trails) {
        if (!s.h) continue; if (fx.now > s.t1 || !s.bone.parent) { R.close(s.h); s.h = 0; s.bone = null; continue; }
        s.bone.updateWorldMatrix(true, false); v.setFromMatrixPosition(s.bone.matrixWorld); w.copy(s.tip).applyMatrix4(s.bone.matrixWorld); v.lerp(w, 0.3); R.push(s.h, v.x, v.y, v.z, w.x, w.y, w.z);
      }
    },
    clear() { for (const s of trails) { s.h = 0; s.bone = null; } },
    /** ponto de impacto no alvo (centro limitado à altura de um homem) */
    mark(o, out) { if (o.dstId && fx.center(o.dstId, out)) { const f = fx.ent(o.dstId), y0 = fx.H(f.x, f.z); out.y = Math.min(out.y, y0 + 1.7); return out; } T.at(o); return out.set(o.x + Math.sin(o.rot) * 1.8, o.y + 1.1, o.z + Math.cos(o.rot) * 1.8); },
    fol(id) { return (k, h, y) => (id ? fx.follow(k, h, id, y) : h); },
  };
  return T;
}
