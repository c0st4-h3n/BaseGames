// Sólidos de efeito: espinhos, mãos que brotam do chão, lâminas arremessadas e lanças. Opacos, com profundidade e luz própria
// (contraluz dourada), forma inteira no vertex shader. Uma malha instanciada = 1 draw call.
import * as THREE from 'three';
import { fxMaterial } from './common.js';

export const SK = { SPIKE: 0, HAND: 1, BLADE: 2, LANCE: 3 };
const CAP = 56, STRIDE = 24, STRIPS = 6, SEG = 6, SV = 9;
const VERT = /* glsl */`
attribute vec4 aA; attribute vec4 aQ; attribute vec4 aP; attribute vec4 aD; attribute vec4 aE; attribute vec4 aX;
flat varying vec4 vK; flat varying vec3 vC0; flat varying vec3 vC1; varying vec3 vUv; varying vec3 vW; varying float vDepth;
vec3 qrot(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
float pop(float a) { float s = min(a, 1.0) - 1.0; return 1.0 + 2.2 * s * s * s + 1.2 * s * s; }
void main() {
  float age = uTime - aD.x, t = age / aD.y, k = aA.w, seed = aD.z;
  if (t < 0.0 || t >= 1.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float s = position.z, f = position.x, u = (s + f) / 6.0, v = position.y; vec3 l; vec3 p = aA.xyz;
  if (k == 0.0) {                    // espinho: P = (raio, altura, curvatura, lados)
    float a = floor(u * aP.w + 0.001) / aP.w * 6.283185 + seed * 6.0; float g = pop(age / 0.15), sink = smoothstep(0.72, 1.0, t);
    float R = aP.x * pow(1.0 - v, 0.8) * (1.0 + 0.22 * sin(v * 11.0 + seed * 9.0) * (1.0 - v));
    l = vec3(sin(a) * R + aP.z * v * v * g, (v * g - sink * 1.1) * aP.y - 0.12, cos(a) * R + 0.3 * aP.z * sin(v * 5.0 + seed * 7.0) * v * (1.0 - v));
  } else if (k == 1.0) {             // mão: P = (altura, garra final, lado, -)
    float Hh = aP.x, a = f * 6.283185, g = pop(age / 0.24), sink = smoothstep(0.74, 1.0, t);
    float grip = mix(0.25, aP.y, smoothstep(0.10, 0.34, t)) + 0.06 * sin(age * 5.0 + s * 1.7 + seed * 9.0);
    if (s > 4.5) {                   // antebraço e palma
      float wx = mix(0.085, 0.175, smoothstep(0.25, 0.75, v)) * (v > 0.95 ? 0.45 : 1.0), wz = mix(0.08, 0.06, v) * (v > 0.95 ? 0.4 : 1.0);
      l = vec3(cos(a) * wx, v * 0.52, sin(a) * wz) * Hh;
    } else {
      float th = step(3.5, s), i = s - 1.5; float L = th > 0.5 ? 0.34 : 0.50 - 0.045 * abs(i - 0.2) - 0.05 * step(2.5, s); float c = max(grip * (th > 0.5 ? 0.7 : 1.0 + 0.12 * i), 0.05), q = c * v;
      float joint = 1.0 + 0.28 * pow(abs(cos(v * 9.42)), 6.0); float R = 0.036 * (1.0 - 0.55 * v) * joint * (v > 0.95 ? 0.25 : 1.0);
      vec3 ax = vec3(0.0, L * sin(q) / c, L * (1.0 - cos(q)) / c); vec3 nn = vec3(0.0, -sin(q), cos(q)); ax += nn * sin(a) * R + vec3(cos(a) * R, 0.0, 0.0); // eixo x, normal da curva
      float sp = th > 0.5 ? -0.95 : i * 0.16; float cs = cos(sp), sn = sin(sp); ax = vec3(ax.x * cs + ax.y * sn, -ax.x * sn + ax.y * cs, ax.z);
      l = (ax + (th > 0.5 ? vec3(-0.12, 0.24, 0.01) : vec3(i * 0.095, 0.49 - 0.02 * abs(i), 0.0))) * Hh;
    }
    l.x *= aP.z; l.y += (g - 1.0 - sink) * Hh * 1.12 - 0.1;
  } else if (k == 2.0) {             // lâmina arremessada: P = (comprimento, largura) ; X = (velocidade xyz, giro)
    float a = (floor(u * 4.0 + 0.001)) * 1.570796 + age * aX.w; float w = v < 0.24 ? 0.16 : v < 0.36 ? 0.62 : pow(max(1.0 - (v - 0.36) / 0.64, 0.0), 0.75) * 0.5; float g = smoothstep(0.0, 0.05, t) * (1.0 - smoothstep(0.88, 1.0, t));
    l = vec3(cos(a) * w * aP.y, (v - 0.5) * aP.x, sin(a) * w * aP.y * 0.4) * g; p += aX.xyz * age;
  } else {                           // lança torcida: P = (comprimento, raio) ; cresce em v
    float a = floor(u * 5.0 + 0.001) / 5.0 * 6.283185 + v * 4.0 + age * aX.w; float g = min(1.0, age / max(aP.z, 0.001)); float w = v < 0.62 ? pow(v / 0.62, 1.3) : pow(1.0 - (v - 0.62) / 0.38, 0.9); w *= 1.0 + 0.25 * sin(v * 24.0);
    l = vec3(cos(a) * w * aP.y, (v - 0.62) * aP.x * mix(0.3, 1.0, g), sin(a) * w * aP.y) * mix(0.4, 1.0, g); p += aX.xyz * age;
  }
  vec3 wp = p + qrot(aQ, l); vW = wp; vec4 mv = viewMatrix * vec4(wp, 1.0); vDepth = -mv.z; gl_Position = projectionMatrix * mv;
  vK = vec4(k, t, seed, age); vC0 = unpackC(aE.x) * aE.z; vC1 = unpackC(aE.y); vUv = vec3(u, v, aE.w);
}`;
const FRAG = /* glsl */`
uniform vec3 fogColor;
#ifdef FOG_EXP2
  uniform float fogDensity;
#else
  uniform float fogNear; uniform float fogFar;
#endif
flat varying vec4 vK; flat varying vec3 vC0; flat varying vec3 vC1; varying vec3 vUv; varying vec3 vW; varying float vDepth;
void main() {
  vec3 V = normalize(cameraPosition - vW), n = normalize(cross(dFdx(vW), dFdy(vW))); if (dot(n, V) < 0.0) n = -n;
  float k = vK.x, seed = vK.z, age = vK.w, v = vUv.y, metal = vUv.z; float dif = max(dot(n, normalize(vec3(0.35, 0.8, 0.45))), 0.0), rim = pow(1.0 - max(dot(n, V), 0.0), 2.2); float sp = pow(max(dot(reflect(-V, n), normalize(vec3(-0.3, 0.75, 0.5))), 0.0), 14.0);
  float heat = exp(-age * 2.4); vec3 q = vW * (k == 1.0 ? 3.2 : 4.5) + seed * 17.0; float nz = vnoise(q.xy + q.z * 1.3);
  vec3 c = vC1 * (0.35 + 1.0 * dif + 0.35 * nz + 0.35 * v) ;
  // ouro velho: reflexo de um céu inventado (escuro embaixo, faixas claras em cima), sulcos negros e base enterrada na sombra
  vec3 rf = reflect(-V, n); float env = smoothstep(-0.35, 0.95, rf.y) * (0.55 + 0.45 * sin(rf.x * 5.0 + rf.z * 3.0 + v * 4.0)); float groove = smoothstep(0.02, 0.07, abs(nz - 0.46));
  c = mix(c, (vC1 * (0.16 + 2.1 * env * env) + (vC1 * 0.6 + 0.35) * (sp * 1.6 + pow(env, 6.0) * 0.8)) * mix(0.25, 1.0, groove) * mix(0.30, 1.0, smoothstep(0.0, 0.45, v)), metal);
  float vein = smoothstep(0.05, 0.0, abs(nz - 0.5)) * (1.0 - metal);
  c += vC0 * (vein * (0.35 + heat) + rim * (0.16 + 0.35 * heat)) + vC0 * exp(-v * 7.0) * heat * (k < 1.5 ? 0.5 : 0.0);
  if (k < 0.5) c += vC0 * smoothstep(0.72, 1.0, v) * 0.5 * (1.0 - metal);                      // ponta acesa
  if (k > 2.5) c += vC0 * (0.25 + 0.75 * smoothstep(0.55, 0.0, abs(v - 0.62))) * (0.6 + 0.4 * sin(v * 30.0 - age * 26.0));
  #ifdef FOG_EXP2
    float f = 1.0 - exp(-fogDensity * fogDensity * vDepth * vDepth);
  #else
    float f = smoothstep(fogNear, fogFar, vDepth);
  #endif
  c = mix(c, fogColor, f * 0.8);
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function createSolids(scene) {
  const data = new Float32Array(CAP * STRIDE), geo = new THREE.InstancedBufferGeometry(); const cols = STRIPS * (SEG + 1), nv = cols * (SV + 1), p = new Float32Array(nv * 3), idx = []; let q = 0;
  for (let j = 0; j <= SV; j++) for (let s = 0; s < STRIPS; s++) for (let i = 0; i <= SEG; i++) { p[q++] = i / SEG; p[q++] = j / SV; p[q++] = s; }
  for (let s = 0; s < STRIPS; s++) for (let j = 0; j < SV; j++) for (let i = 0; i < SEG; i++) { const a = j * cols + s * (SEG + 1) + i, b = a + cols; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.setIndex(idx);
  const buf = new THREE.InstancedInterleavedBuffer(data, STRIDE, 1); buf.setUsage(THREE.DynamicDrawUsage);
  ['aA', 'aQ', 'aP', 'aD', 'aE', 'aX'].forEach((n, i) => geo.setAttribute(n, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); geo.instanceCount = 1;
  for (let i = 0; i < CAP; i++) { data[i * STRIDE + 12] = -1e4; data[i * STRIDE + 13] = 1; }
  const mat = fxMaterial(VERT, FRAG, {}, { transparent: false, depthWrite: true, blending: THREE.NoBlending }); const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 1; mesh.name = 'vfx_solids'; scene.add(mesh);
  const end = new Float64Array(CAP), gen = new Int32Array(CAP); const Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), Y = new THREE.Vector3(0, 1, 0), d3 = new THREE.Vector3(); let now = 0, dirty = false, born = 0;
  function write(kind, x, y, z, p0, p1, p2, p3, life, c0, c1, inten, metal, vx, vy, vz, spin, delay) {
    if (++born > CAP * 0.7) { api.dropped++; return 0; }
    let s = -1; for (let i = 0; i < CAP; i++) if (end[i] <= now) { s = i; break; }
    if (s < 0) { let be = Infinity; for (let i = 0; i < CAP; i++) if (end[i] < be) { be = end[i]; s = i; } }
    gen[s] = (gen[s] + 1) & 0xffff; end[s] = now + delay + life; const o = s * STRIDE, d = data;
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = kind; d[o + 4] = Q.x; d[o + 5] = Q.y; d[o + 6] = Q.z; d[o + 7] = Q.w; d[o + 8] = p0; d[o + 9] = p1; d[o + 10] = p2; d[o + 11] = p3;
    d[o + 12] = now + delay; d[o + 13] = life; d[o + 14] = Math.random(); d[o + 16] = c0; d[o + 17] = c1; d[o + 18] = inten; d[o + 19] = metal; d[o + 20] = vx; d[o + 21] = vy; d[o + 22] = vz; d[o + 23] = spin; dirty = true; return s + 1 + gen[s] * 128;
  }
  const api = {
    mesh, dropped: 0,
    /** espinho na vertical, inclinado por pitch/roll; `bend` positivo curva para +x local */
    spike(x, y, z, yaw, pitch, rad, h, bend, life, glow, base, inten = 1.2, metal = 0, delay = 0) { E.set(pitch, yaw, 0); Q.setFromEuler(E); return write(SK.SPIKE, x, y, z, rad, h, bend, 5, life, glow, base, inten, metal, 0, 0, 0, 0, delay); },
    /** mão de pedra de altura h; palma voltada para `yaw`; grip = quanto os dedos fecham (0,3 aberta … 2,2 punho) */
    hand(x, y, z, yaw, pitch, h, grip, life, glow, base, inten = 1.1, side = 1, delay = 0) { E.set(pitch, yaw, 0); Q.setFromEuler(E); return write(SK.HAND, x, y, z, h, grip, side, 0, life, glow, base, inten, 0, 0, 0, 0, 0, delay); },
    /** adaga voando na direção (dx,dy,dz) (unitária) a `sp` m/s */
    blade(x, y, z, dx, dy, dz, sp, len, wid, life, glow, base, inten = 1, spin = 0, delay = 0) { Q.setFromUnitVectors(Y, d3.set(dx, dy, dz)); return write(SK.BLADE, x, y, z, len, wid, 0, 0, life, glow, base, inten, 1, dx * sp, dy * sp, dz * sp, spin, delay); },
    lance(x, y, z, dx, dy, dz, sp, len, rad, grow, life, glow, base, inten = 1.4, spin = 9) { Q.setFromUnitVectors(Y, d3.set(dx, dy, dz)); return write(SK.LANCE, x, y, z, len, rad, grow, 0, life, glow, base, inten, 0, dx * sp, dy * sp, dz * sp, spin, 0); },
    ok(h) { const s = (h % 128) - 1; return h > 0 && gen[s] === Math.floor(h / 128) && end[s] > now; },
    move(h, x, y, z, dx, dy, dz) { if (!api.ok(h)) return false; const o = ((h % 128) - 1) * STRIDE; data[o] = x; data[o + 1] = y; data[o + 2] = z; if (dx !== undefined) { Q.setFromUnitVectors(Y, d3.set(dx, dy, dz)); data[o + 4] = Q.x; data[o + 5] = Q.y; data[o + 6] = Q.z; data[o + 7] = Q.w; } dirty = true; return true; },
    kill(h) { if (!api.ok(h)) return; const s = (h % 128) - 1; end[s] = now; data[s * STRIDE + 12] = -1e4; dirty = true; },
    update(t, warm) { now = t; born = 0; let top = 0; for (let i = CAP - 1; i >= 0; i--) if (end[i] > t) { top = i + 1; break; } mesh.visible = warm || top > 0; geo.instanceCount = Math.max(1, top); if (dirty) { buf.clearUpdateRanges(); buf.needsUpdate = true; dirty = false; } },
    clear() { for (let i = 0; i < CAP; i++) { end[i] = 0; data[i * STRIDE + 12] = -1e4; } dirty = true; },
    alive() { let n = 0; for (let i = 0; i < CAP; i++) if (end[i] > now) n++; return n; },
  };
  return api;
}
