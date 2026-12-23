// Motor de partículas: UMA malha instanciada de billboards, pool circular, simulação inteira no vertex shader.
// A CPU só escreve no nascimento; por frame custa apenas o upload do trecho novo.
import * as THREE from 'three';
import { fxMaterial, flushRing, quadGeometry } from './common.js';
import { particleAtlas, ATLAS_ROWS } from './atlas.js';

const STRIDE = 24;
const VERT = /* glsl */`
attribute vec4 aA; attribute vec4 aB; attribute vec4 aC; attribute vec4 aD; attribute vec4 aE; attribute vec4 aF;
varying vec2 vUv; varying vec4 vCol; varying vec3 vCol1; varying vec3 vT;
void main() {
  float age = uTime - aA.w; float life = aB.w; float t = age / life;
  if (t < 0.0 || t >= 1.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float grav = aE.y, drag = aE.z;
  float decay = drag > 0.01 ? exp(-drag * age) : 1.0;
  float e = drag > 0.01 ? (1.0 - decay) / drag : age;
  vec3 p = aA.xyz; vec3 v = aB.xyz;
  if (aF.y != 0.0) {                       // órbita: vel = (raio, vy, ângulo inicial)
    float ang = v.z + aF.y * age; float rr = v.x * (1.0 + 0.25 * t);
    p += vec3(cos(ang) * rr, v.y * age, sin(ang) * rr);
    v = vec3(-sin(ang) * rr * aF.y, v.y, cos(ang) * rr * aF.y);
  } else {
    p += v * e; p.y -= grav * (drag > 0.01 ? (age - e) / drag : 0.5 * age * age);
    v = v * decay; v.y -= grav * (drag > 0.01 ? e : age);
  }
  if (aF.x > 0.0) {
    float s = hash1(aA.w * 7.31 + aD.z * 3.7 + aB.x);
    p += aF.x * t * vec3(sin(age * 2.7 + s * 40.0), 0.4 * sin(age * 3.9 + s * 77.0), cos(age * 2.3 + s * 63.0));
  }
  float home = 0.0;
  if (aF.z > 0.0) { home = clamp((t - aF.z) / (1.0 - aF.z), 0.0, 1.0); home *= home; vec3 q = mix(p, uSelf, home); v = (uSelf - p) * home * 2.0 + v * (1.0 - home); p = q; }
  vec4 mv = viewMatrix * vec4(p, 1.0);
  float depth = max(-mv.z, 0.01);
  float size = mix(aD.x, aD.y, 1.0 - (1.0 - t) * (1.0 - t));
  vec2 c = position.xy; float st = aE.w; vec2 off;
  if (st > 0.0) {
    vec2 dir = (viewMatrix * vec4(v, 0.0)).xy; float sp = length(dir); dir = sp > 0.001 ? dir / sp : vec2(0.0, 1.0);
    off = (dir * c.y * (1.0 + st * sp) + vec2(dir.y, -dir.x) * c.x) * size;
  } else { float r = aD.z + aD.w * age; float cs = cos(r), sn = sin(r); off = vec2(c.x * cs - c.y * sn, c.x * sn + c.y * cs) * size; }
  mv.xy += off;
  mv.xyz *= 1.0 - min(aF.w, depth * 0.5) / depth;   // puxa para a câmera sem mudar a posição na tela
  gl_Position = projectionMatrix * mv;
  float shape = aE.x; vUv = (vec2(mod(shape, 4.0), floor(shape * 0.25)) + (c * 0.5 + 0.5)) * vec2(0.25, ${(1 / ATLAS_ROWS).toFixed(8)});
  float add = aC.w; float al;
  if (aF.z > 0.0) al = min(1.0, t * 10.0) * (1.0 - smoothstep(0.96, 1.0, t));
  else if (add > 0.5) al = min(1.0, t * 14.0) * (1.0 - t * t * t) * (1.0 - smoothstep(0.7, 1.0, t));
  else al = smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(0.35, 1.0, t));
  al *= smoothstep(0.4, 1.8, depth) * fogKeep(depth);
  vCol = vec4(unpackC(aC.x), al); vCol1 = unpackC(aC.y); vT = vec3(t, aC.z, add);
}`;
const FRAG = /* glsl */`
uniform sampler2D uAtlas;
varying vec2 vUv; varying vec4 vCol; varying vec3 vCol1; varying vec3 vT;
void main() {
  vec4 tx = texture2D(uAtlas, vUv); float a = tx.r * vCol.a;
  if (a < 0.004) discard;
  if (vT.z > 0.05 && vT.z < 0.45) {   // sombra: corpo quase negro com contraluz na cor c1 (senão some sobre fundo preto)
    float rim = smoothstep(0.03, 0.22, tx.r) * (1.0 - smoothstep(0.22, 0.6, tx.r));
    vec3 s = vCol.rgb * (0.35 + 1.0 * tx.g) + vCol1 * (rim * 0.62 + 0.18 * max(tx.g - 0.5, 0.0)) * (1.0 - 0.6 * vT.x);
    fxOut(s, a * vT.y, 0.0); return;
  }
  vec3 col = mix(vCol.rgb, vCol1, vT.x);
  if (vT.z > 0.5) { col = col * vT.y + (col * 0.75 + 0.25) * tx.g * vT.y * 0.6; fxOut(col, a, vT.z); }
  else fxOut(col * (0.45 + 1.1 * tx.g), a * vT.y, vT.z);
}`;

export function createParticles(scene, cap) {
  const data = new Float32Array(cap * STRIDE); for (let i = 0; i < cap; i++) data[i * STRIDE + 3] = -1e4;
  const geo = quadGeometry(); const buf = new THREE.InstancedInterleavedBuffer(data, STRIDE, 1); buf.setUsage(THREE.DynamicDrawUsage);
  ['aA', 'aB', 'aC', 'aD', 'aE', 'aF'].forEach((n, i) => geo.setAttribute(n, new THREE.InterleavedBufferAttribute(buf, 4, i * 4)));
  geo.instanceCount = cap;
  const mat = fxMaterial(VERT, FRAG, { uAtlas: { value: particleAtlas() } });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 23; mesh.name = 'vfx_particles'; scene.add(mesh);
  const death = new Float32Array(cap);
  let head = 0, dirtyFrom = 0, dirty = 0, limit = cap, lastDeath = 0, now = 0, born = 0;

  const api = {
    mesh, scale: 1, cap, dropped: 0,
    /** Quantidade ajustada à qualidade; preserva pelo menos `min`. */
    n(base, min = 1) { return Math.max(min, Math.round(base * api.scale)); },
    setBudget(l, scale) { limit = Math.min(cap, l); api.scale = scale; geo.instanceCount = limit; if (head >= limit) head = 0; dirtyFrom = 0; dirty = limit; },
    /** st = estilo (styles.js). Velocidade em m/s; em estilos com `orbit`, (vx,vy,vz) = (raio, vy, ângulo). */
    emit(st, x, y, z, vx = 0, vy = 0, vz = 0, k = 1, c0 = -1, c1 = -1, delay = 0, life = 0) {
      if (++born > limit * 0.55) { api.dropped++; return; } // proteção: nenhum quadro sozinho enche a piscina
      const o = head * STRIDE, d = data; const r = Math.random();
      const lf = life || st.life[0] + (st.life[1] - st.life[0]) * Math.random();
      const sv = k * (1 - st.vary + 2 * st.vary * r);
      d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = now + delay;
      d[o + 4] = vx; d[o + 5] = vy; d[o + 6] = vz; d[o + 7] = lf;
      d[o + 8] = c0 < 0 ? st.c0 : c0; d[o + 9] = c1 < 0 ? (c0 < 0 ? st.c1 : c0) : c1; d[o + 10] = st.inten; d[o + 11] = st.add;
      d[o + 12] = st.size[0] * sv; d[o + 13] = st.size[1] * sv; d[o + 14] = st.rot === undefined ? Math.random() * 6.283 : st.rot; d[o + 15] = st.spin * (Math.random() * 2 - 1);
      d[o + 16] = st.shapes ? st.shapes[(Math.random() * st.shapes.length) | 0] : st.shape; d[o + 17] = st.grav; d[o + 18] = st.drag; d[o + 19] = st.stretch;
      d[o + 20] = st.turb; d[o + 21] = st.orbit; d[o + 22] = st.home; d[o + 23] = st.bias;
      const end = now + delay + lf; death[head] = end; if (end > lastDeath) lastDeath = end;
      if (!dirty) dirtyFrom = head; if (dirty < limit) dirty++;
      if (++head >= limit) head = 0;
    },
    update(t, warm) { now = t; born = 0; mesh.visible = warm || lastDeath > t; if (dirty) { if (dirtyFrom + dirty > limit) { dirtyFrom = 0; dirty = limit; } flushRing(buf, STRIDE, cap, dirtyFrom, dirty); dirty = 0; } },
    clear() { for (let i = 0; i < cap; i++) { data[i * STRIDE + 3] = -1e4; death[i] = 0; } lastDeath = 0; dirtyFrom = 0; dirty = limit; },
    alive() { let n = 0; for (let i = 0; i < limit; i++) if (death[i] > now) n++; return n; },
  };
  return api;
}
