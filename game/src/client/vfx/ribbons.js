// Fitas de rastro (arma, investida, projéteis): RIB fitas com histórico curto, numa só malha. 1 draw call.
import * as THREE from 'three';
import { fxMaterial } from './common.js';
const RIB = 18, H = 14, SUB = 3, SEC = (H - 1) * SUB + 1;
const VERT = /* glsl */`
attribute vec4 aU; attribute vec2 aC; varying vec4 vU; varying vec3 vC0; varying vec3 vC1; varying float vFog;
void main() { vec4 mv = viewMatrix * vec4(position, 1.0); float d = length(mv.xyz); vFog = fogKeep(d); gl_Position = projectionMatrix * mv; vU = aU; vC0 = unpackC(aC.x); vC1 = unpackC(aC.y); }`;
const FRAG = /* glsl */`
varying vec4 vU; varying vec3 vC0; varying vec3 vC1; varying float vFog; // vU = (idade 0..1, atravessado 0..1, tipo, intensidade)
void main() {
  float s = 1.0 - vU.x, v = vU.y; float a; vec3 col; float add = 1.0;
  if (vU.z < 0.5) { float n = vnoise(vec2(vU.x * 5.0, v * 10.0)); a = pow(max(s, 0.0), 1.5) * (pow(v, 3.0) * 0.9 + 0.55 * v * n); col = mix(vC1, vC0, v * s) + pow(v, 8.0) * s * 0.6; add = 0.85; }
  else { float w = abs(v - 0.5) * 2.0; float n = vnoise(vec2(vU.x * 9.0 - uTime * 6.0, v * 4.0)); a = pow(max(s, 0.0), 1.3) * exp(-w * w * 4.0) * (0.45 + 0.85 * n); col = mix(vC1, vC0, s * exp(-w * w * 3.0)) + exp(-w * w * 26.0) * s * 0.4 * vC0; }
  if (vU.z > 1.5) { float w = abs(v - 0.5) * 2.0, n = vnoise(vec2(vU.x * 7.0 - uTime * 3.0, v * 3.0)); float b = smoothstep(0.75, 0.35, w + (n - 0.5) * 0.7) * pow(max(s, 0.0), 0.7); float g = exp(-abs(w - 0.6 - (n - 0.5) * 0.5) * 9.0) * s; a = max(b * 0.95, g) * vFog; if (a < 0.004) discard; fxOut(mix(vC0, vC1, 0.4) * g * vU.w / max(max(b, g), 0.01), a, 0.4 * (1.0 - b)); return; } // sombra com contraluz
  a *= vFog; if (a < 0.004) discard; fxOut(col * vU.w, a, add);
}`;
export function createRibbons(scene, camera) {
  const nv = RIB * SEC * 2; const pos = new Float32Array(nv * 3), au = new Float32Array(nv * 4), ac = new Float32Array(nv * 2), idx = new Uint16Array(RIB * (SEC - 1) * 6);
  const geo = new THREE.BufferGeometry(); const pa = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage), ua = new THREE.BufferAttribute(au, 4).setUsage(THREE.DynamicDrawUsage), ca = new THREE.BufferAttribute(ac, 2).setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', pa); geo.setAttribute('aU', ua); geo.setAttribute('aC', ca); const ia = new THREE.BufferAttribute(idx, 1).setUsage(THREE.DynamicDrawUsage); geo.setIndex(ia);
  const mesh = new THREE.Mesh(geo, fxMaterial(VERT, FRAG, {})); mesh.frustumCulled = false; mesh.renderOrder = 21; mesh.name = 'vfx_ribbons'; scene.add(mesh);
  const R = []; for (let i = 0; i < RIB; i++) R.push({ on: false, gen: 0, n: 0, open: false, p: new Float32Array(H * 7), life: 0.2, type: 0, w: 0.2, c0: 0, c1: 0, inten: 1, minD: 0.05 });
  let now = 0; const get = (h) => { const r = R[(h & 31) - 1]; return h > 0 && r && r.gen === (h >> 5) && r.on ? r : null; };
  const cr = (a, b, c, d, t) => { const t2 = t * t, t3 = t2 * t; return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (3 * b - a - 3 * c + d) * t3); };
  return {
    mesh,
    /** type 0 = lâmina (duas bordas), 1 = fita de frente para a câmera (largura w), 2 = idem, de sombra com contraluz. */
    open(type, life, c0, c1, inten = 1.5, w = 0.2) {
      let s = R.findIndex((r) => !r.on); if (s < 0) s = R.findIndex((r) => !r.open); if (s < 0) return 0;
      const r = R[s]; r.on = r.open = true; r.gen = (r.gen + 1) & 0xffff; r.n = 0; r.type = type; r.life = life; r.c0 = c0; r.c1 = c1; r.inten = inten; r.w = w; return s + 1 + (r.gen << 5);
    },
    /** Novo ponto no início da fita: (x,y,z) base e, no tipo 0, (x2,y2,z2) ponta. */
    push(h, x, y, z, x2 = 0, y2 = 0, z2 = 0) {
      const r = get(h); if (!r || !r.open) return false; const p = r.p;
      const same = r.n > 1 && Math.hypot(p[7] - x, p[8] - y, p[9] - z) + (r.type ? 0 : Math.hypot(p[10] - x2, p[11] - y2, p[12] - z2)) < 0.12;
      if (!same) { p.copyWithin(7, 0, (H - 1) * 7); if (r.n < H) r.n++; } // senão só atualiza a cabeça
      p[0] = x; p[1] = y; p[2] = z; p[3] = x2; p[4] = y2; p[5] = z2; p[6] = now; return true;
    },
    close(h) { const r = get(h); if (r) r.open = false; },
    update(t, warm) {
      now = t; let nvx = 0, ni = 0; const cx = camera.position.x, cy = camera.position.y, cz = camera.position.z;
      for (let i = 0; i < RIB; i++) {
        const r = R[i]; if (!r.on) continue; const p = r.p;
        while (r.n > 0 && t - p[(r.n - 1) * 7 + 6] > r.life) r.n--;
        if (r.n < 1 && !r.open) { r.on = false; continue; } if (r.n < 2) continue;
        const secs = (r.n - 1) * SUB + 1; const v0 = nvx;
        for (let s = 0; s < secs; s++) {
          const k = Math.min(r.n - 2, (s / SUB) | 0), f = s / SUB - k; const a = Math.max(0, k - 1) * 7, b = k * 7, c = (k + 1) * 7, d = Math.min(r.n - 1, k + 2) * 7;
          let x = cr(p[a], p[b], p[c], p[d], f), y = cr(p[a + 1], p[b + 1], p[c + 1], p[d + 1], f), z = cr(p[a + 2], p[b + 2], p[c + 2], p[d + 2], f), X, Y, Z;
          const al = s / (secs - 1); const age = Math.min(1, Math.max((t - (p[b + 6] + (p[c + 6] - p[b + 6]) * f)) / r.life, al * al)); // afina a cauda mesmo se o histórico acabar antes
          if (r.type === 0) { X = cr(p[a + 3], p[b + 3], p[c + 3], p[d + 3], f); Y = cr(p[a + 4], p[b + 4], p[c + 4], p[d + 4], f); Z = cr(p[a + 5], p[b + 5], p[c + 5], p[d + 5], f); }
          else {
            const dx = p[b] - p[c], dy = p[b + 1] - p[c + 1], dz = p[b + 2] - p[c + 2], ex = cx - x, ey = cy - y, ez = cz - z;
            let sx = dy * ez - dz * ey, sy = dz * ex - dx * ez, sz = dx * ey - dy * ex; const l = r.w * (1 - age * 0.6) / (Math.hypot(sx, sy, sz) || 1); sx *= l; sy *= l; sz *= l;
            X = x + sx; Y = y + sy; Z = z + sz; x -= sx; y -= sy; z -= sz;
          }
          for (let e = 0; e < 2; e++) { const o = nvx * 3, u = nvx * 4; pos[o] = e ? X : x; pos[o + 1] = e ? Y : y; pos[o + 2] = e ? Z : z; au[u] = age; au[u + 1] = e; au[u + 2] = r.type; au[u + 3] = r.inten; ac[nvx * 2] = r.c0; ac[nvx * 2 + 1] = r.c1; nvx++; }
          if (s > 0) { const o = v0 + s * 2; idx[ni++] = o - 2; idx[ni++] = o - 1; idx[ni++] = o; idx[ni++] = o; idx[ni++] = o - 1; idx[ni++] = o + 1; }
        }
      }
      mesh.visible = warm || ni > 0; geo.setDrawRange(0, ni);
      if (ni) { pa.clearUpdateRanges(); pa.addUpdateRange(0, nvx * 3); ua.clearUpdateRanges(); ua.addUpdateRange(0, nvx * 4); ca.clearUpdateRanges(); ca.addUpdateRange(0, nvx * 2); ia.clearUpdateRanges(); ia.addUpdateRange(0, ni); pa.needsUpdate = ua.needsUpdate = ca.needsUpdate = ia.needsUpdate = true; }
    },
    clear() { for (const r of R) { r.on = r.open = false; r.n = 0; } geo.setDrawRange(0, 0); },
    alive() { let n = 0; for (const r of R) if (r.on) n++; return n; },
  };
}
