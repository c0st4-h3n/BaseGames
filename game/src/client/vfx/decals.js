// Decalques de chão: avisos de área, ondas de choque, crateras, anel de alvo, círculos rúnicos.
// Uma única malha com SLOTS malhas de grade; a altura de cada vértice segue o relevo (amostrada uma vez no nascimento).
import * as THREE from 'three';
import { fxMaterial } from './common.js';

export const DK = { CIRCLE: 0, CONE: 1, LINE: 2, SHOCK: 3, CRATER: 4, TARGET: 5, RUNES: 6, GLOW: 7, SWIRL: 8, SCORCH: 9 };
const SLOTS = 24, N = 15, V = N * N, LIFT = 0.05;

const VERT = /* glsl */`
#define SLOTS ${SLOTS}
attribute vec3 aSlot; // x,z de grade [-1,1], slot
uniform vec4 uA[SLOTS]; uniform vec4 uB[SLOTS]; uniform vec4 uC[SLOTS]; uniform vec4 uD[SLOTS];
flat varying vec4 vB; flat varying vec4 vC; flat varying vec4 vD; varying vec2 vQ; varying float vFog;
void main() {
  int i = int(aSlot.z + 0.5); vec4 A = uA[i]; vB = uB[i]; vC = uC[i]; vD = uD[i];
  float t = (uTime - vB.y) / vB.z;
  if (t < 0.0 || t >= 1.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec2 o = aSlot.xy * A.w; float s = sin(vB.w), c = cos(vB.w);
  vQ = vec2(o.x * c - o.y * s, o.x * s + o.y * c);   // y = para frente (direção de rot)
  vec3 p = vec3(A.x + o.x, A.y + position.y + dot(o, vD.zw), A.z + o.y);
  vec4 mv = viewMatrix * vec4(p, 1.0); float d = length(mv.xyz);
  mv.xyz *= 1.0 - min(0.22, d * 0.3) / d;
  gl_Position = projectionMatrix * mv;
  float k = vB.x; vFog = k < 2.5 ? mix(1.0, fogKeep(d), 0.35) : fogKeep(d);
  vB.x = k; vB.z = t; vD.zw = vec2(A.w, vB.y);
}`;
const FRAG = /* glsl */`
flat varying vec4 vB; flat varying vec4 vC; flat varying vec4 vD; varying vec2 vQ; varying float vFog;
vec3 unp(float p) { vec3 c = vec3(floor(p / 65536.0), mod(floor(p / 256.0), 256.0), mod(p, 256.0)) / 255.0; return c * c * (0.3 + 0.7 * c); }
float line(float d, float w) { float aa = fwidth(d) + 0.002; return 1.0 - smoothstep(w - aa * 0.5, w + aa, abs(d)); }
// distância à borda de Voronoi (rachaduras)
float cracks(vec2 x) {
  vec2 n = floor(x), f = fract(x); vec2 mr = vec2(0.0); float md = 8.0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)); vec2 o = vec2(hash2(n + g), hash2(n + g + 37.7)); vec2 r = g + o - f; float d = dot(r, r); if (d < md) { md = d; mr = r; } }
  md = 8.0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)); vec2 o = vec2(hash2(n + g), hash2(n + g + 37.7)); vec2 r = g + o - f; vec2 q = r - mr; if (dot(q, q) > 0.0001) md = min(md, dot(0.5 * (mr + r), normalize(q))); }
  return md;
}
void main() {
  int k = int(vB.x + 0.5); float t = vB.z, R = vD.z, birth = vD.w; float age = uTime - birth, life = age / max(t, 1e-6);
  float r = length(vQ), ang = atan(vQ.x, vQ.y); vec3 c0 = unp(vC.x), c1 = unp(vC.y); float I = vC.z, add = vC.w;
  vec3 col = c0; float a = 0.0;
  if (k <= 2) {                                  // --- avisos de área. D.x = ângulo(rad)|largura ; D.y = fração do tempo até explodir
    float M = vD.x, sz, d, s;
    if (k == 0) { sz = R - 0.5; d = r - sz; s = r / sz; }
    else if (k == 1) { sz = R - 0.5; float side = r * sin(min(abs(ang) - M * 0.5, 1.57)); d = max(r - sz, side); s = r / sz; }
    else { sz = R - 0.5; d = max(abs(vQ.x) - M * 0.5, max(-vQ.y, vQ.y - sz)); s = vQ.y / sz; }
    float p = t / vD.y; float done = step(1.0, p); float q = min(p, 1.0);
    if (d > 0.45) discard;
    float inside = smoothstep(0.03, -0.03, d);
    float fill = inside * smoothstep(q + 0.012, q - 0.012, s);
    float freq = mix(7.0, 26.0, q * q); float pulse = 0.5 + 0.5 * sin(age * freq);
    float edgeW = 0.07 + 0.012 * sz; float border = line(d + edgeW, edgeW);
    float halo = exp(-abs(d) * 5.0);
    float lead = exp(-abs(s - q) * sz * 3.2) * inside * (1.0 - done);
    float haz = smoothstep(0.35, 0.65, vnoise(vQ * 1.3 + vec2(0.0, age * 0.5))) ;
    float stripes = smoothstep(0.42, 0.5, abs(fract(s * sz * 0.55 - age * 0.9) - 0.5));
    a = inside * 0.36 + fill * (0.30 + 0.14 * haz) + stripes * inside * 0.10;
    col = mix(c1, c0, fill * 0.55 + 0.1 * haz);
    float b = border * (0.75 + 0.25 * pulse) + lead * 0.75 + halo * (0.22 + 0.2 * pulse);
    col = mix(col, mix(c0, vec3(1.0, 0.72, 0.34), 0.35 * pulse + 0.45 * lead) * 1.5, sat(b)); a = max(a, sat(b));
    a *= smoothstep(0.0, 0.05, t);
    float f = done * (1.0 - smoothstep(vD.y, 1.0, t)); // clarão final
    if (done > 0.5) { a = (inside * 0.3 + halo * 0.4 + border * 0.5) * f * f; col = mix(c0, vec3(1.0, 0.75, 0.4), 0.5 * f) * 1.2; }
  } else if (k == 3) {                           // --- onda de choque. D.x = espessura relativa
    float e = 1.0 - pow(1.0 - t, 2.6); float head = e * 0.94; float x = r / R; vec2 cd = vQ / max(r, 0.001); float n = vnoise(cd * 5.0 + vec2(r * 0.5 - age * 1.6, birth));
    float w = vD.x * (1.0 - 0.55 * t);
    float front = smoothstep(head + 0.02, head, x), body = front * exp(-(head - x) / w * 1.6);
    float rim = exp(-abs(x - head) * 60.0);
    a = (body * (0.35 + 0.75 * n) + rim) * pow(1.0 - t, 1.25); col = mix(c1, c0, body * 0.8) + rim * 0.35 * c0; 
  } else if (k == 4 || k == 9) {                 // --- cratera rachada em brasa
    float x = r / R; float wob = vnoise(vQ / max(r, 0.001) * 2.2 + birth) * 0.35; float m = smoothstep(1.0, 0.55, x + wob);
    float cr = k == 4 ? cracks(vQ * (3.4 / R) + birth * 3.1 + 0.12 * vec2(vnoise(vQ * 5.0), vnoise(vQ * 5.0 + 9.0))) : 1.0;
    float w = mix(0.10, 0.035, x); float open = smoothstep(0.0, 0.06, t);
    float c = smoothstep(w * 1.3 * open, w * 0.3 * open, cr) * m; float heat = pow(1.0 - t, 1.6);
    float glow = exp(-cr * 9.0) * m;
    float scorch = m * 0.62 * (1.0 - smoothstep(0.6, 1.0, t));
    float hot = c * heat * 1.8 + glow * heat * 0.55 + smoothstep(0.35, 0.0, x) * heat * heat * 0.7;
    col = (mix(c1, c0, sat(heat * 1.2)) * hot * I); float dark = max(scorch, c * (1.0 - smoothstep(0.6, 1.0, t)) * 0.9);
    // brilho por cima do chamuscado: emite direto em pré-multiplicado
    fxOut(col / max(sat(dark + hot * 0.6), 0.001), sat(dark + hot * 0.6) * vFog, sat(hot * 0.5)); return;
  } else if (k == 5) {                           // --- anel de alvo
    float pop = 1.0 + 0.7 * exp(-age * 11.0); float x = r / R * 1.22 / pop; float pul = 0.5 + 0.5 * sin(age * 4.2);
    float aa = fwidth(x) + 0.004;
    float a1 = ang + age * 0.9; float arcs = smoothstep(0.30, 0.36, abs(fract(a1 / 1.5708) - 0.5) + 0.0) ; arcs = 1.0 - arcs;
    float outer = (1.0 - smoothstep(0.045, 0.045 + aa, abs(x - 0.93))) * arcs;
    float inner = (1.0 - smoothstep(0.012, 0.012 + aa, abs(x - 0.80))) * 0.7;
    float fa = (fract((ang - age * 0.5) / 1.5708) - 0.5) * 1.5708; vec2 tp = vec2(sin(fa), cos(fa)) * x; float ty = tp.y - (0.98 + 0.045 * pul);
    float tri = smoothstep(aa, -aa, max(abs(tp.x) - ty * 0.62, ty - 0.15)) * step(0.0, ty);
    float gl = exp(-abs(x - 0.9) * 9.0) * 0.32 + smoothstep(0.9, 0.2, x) * 0.10;
    a = max(max(outer, inner), tri) + gl * (0.75 + 0.25 * pul); col = mix(c1, c0, sat(max(outer, tri))) ; a *= smoothstep(1.22, 1.12, r / R * 1.22);
  } else if (k == 6) {                           // --- círculo rúnico
    float x = r / R; float aa = fwidth(x) + 0.003; float rot = ang + age * vD.x;
    float ringA = (1.0 - smoothstep(0.014, 0.014 + aa, abs(x - 0.95))), ringB = (1.0 - smoothstep(0.009, 0.009 + aa, abs(x - 0.74)));
    float cell = rot / 6.2832 * 14.0; float ci = mod(floor(cell), 14.0); vec2 g = vec2(fract(cell) - 0.5, (x - 0.845) / 0.15);
    float h = hash2(vec2(ci, 3.0)); vec2 gg = g * vec2(1.6, 1.0); float gw = 0.055 + aa * 2.0;
    float gl = 1.0 - smoothstep(gw * 0.5, gw, abs(gg.x)); gl *= step(abs(gg.y), 0.36);
    float d1 = abs(gg.y - gg.x * (h > 0.5 ? 1.0 : -1.0) * 0.9 - (h - 0.5) * 0.4); gl = max(gl, (1.0 - smoothstep(gw * 0.5, gw, d1)) * step(abs(gg.x), 0.26) * step(abs(gg.y), 0.4));
    float r2 = ang - age * vD.x * 1.6; vec2 pq = vec2(sin(r2), cos(r2)) * x; float tri = 9.0;
    for (int i = 0; i < 2; i++) { float b = float(i) * 3.14159; for (int j = 0; j < 3; j++) { float an = b + float(j) * 2.0944; float dd = dot(pq, vec2(sin(an), cos(an))) - 0.37; tri = min(tri, abs(dd) + step(0.74, x)); } }
    float star = (1.0 - smoothstep(0.008, 0.008 + aa, tri)) * 0.55;
    float grow = smoothstep(0.0, min(life * 0.14, 0.3), age), env = grow * (1.0 - smoothstep(life - min(life * 0.25, 0.6), life, age)); 
    a = (max(max(ringA, ringB), max(gl, star)) + 0.16 * exp(-abs(x - 0.85) * 9.0) + 0.06) * env * step(x, 1.0); col = mix(c1, c0, ringA + gl) ;
    a *= smoothstep(grow * 1.1, grow * 1.1 - 0.1, x);
    // fundo escurecido: o círculo lê bem também em pedra clara
    float und = max(a, 0.42 * env * smoothstep(1.0, 0.9, x) * grow); col *= a / max(und, 0.001); a = und; add = 0.35;
  } else if (k == 7) {                           // --- mancha de luz
    float x = r / R; a = pow(sat(1.0 - x), 1.8) * (0.88 + 0.12 * sin(age * 5.0)) * smoothstep(0.0, min(life * 0.1, 0.3), age) * (1.0 - smoothstep(vD.x, 1.0, t)); col = mix(c1, c0, sat(1.0 - x));
  } else {                                       // --- redemoinho
    float x = r / R; float sp = ang + age * 9.0 + log(max(x, 0.05)) * 2.6; float n = vnoise(vec2(sin(sp), cos(sp)) * 2.4 + vec2(x * 7.0, 0.0));
    float arms = pow(0.5 + 0.5 * cos(sp * 3.0), 3.0); float env = smoothstep(0.0, 0.1, t) * (1.0 - smoothstep(0.8, 1.0, t));
    float rim = exp(-abs(x - 0.88) * R * 7.0) * smoothstep(1.0, 0.94, x); 
    a = ((0.2 + 0.9 * arms) * smoothstep(0.3, 0.75, n + x * 0.25) * smoothstep(0.1, 0.4, x) * smoothstep(0.92, 0.8, x) * 0.8 + rim * (0.55 + 0.45 * arms)) * env; col = mix(c1, c0, sat(arms * 0.6 + rim));
  }
  a *= vFog; if (a < 0.004) discard;
  fxOut(col * I, a, k > 2 ? add * 0.72 : add);
}`;

export function createDecals(scene, H) {
  const pos = new Float32Array(SLOTS * V * 3), slot = new Float32Array(SLOTS * V * 3);
  const idx = new Uint16Array(SLOTS * (N - 1) * (N - 1) * 6); let q = 0;
  for (let s = 0; s < SLOTS; s++) {
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = (s * V + j * N + i) * 3; slot[o] = i / (N - 1) * 2 - 1; slot[o + 1] = j / (N - 1) * 2 - 1; slot[o + 2] = s; }
    for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) { const a = s * V + j * N + i; idx[q++] = a; idx[q++] = a + N; idx[q++] = a + 1; idx[q++] = a + 1; idx[q++] = a + N; idx[q++] = a + N + 1; }
  }
  const geo = new THREE.BufferGeometry(); const posA = new THREE.BufferAttribute(pos, 3); posA.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', posA); geo.setAttribute('aSlot', new THREE.BufferAttribute(slot, 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const A = new Float32Array(SLOTS * 4), B = new Float32Array(SLOTS * 4).fill(-1e4), C = new Float32Array(SLOTS * 4), D = new Float32Array(SLOTS * 4);
  for (let i = 0; i < SLOTS; i++) B[i * 4 + 2] = 1;
  const mat = fxMaterial(VERT, FRAG, { uA: { value: A }, uB: { value: B }, uC: { value: C }, uD: { value: D } });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 10; mesh.name = 'vfx_decals'; scene.add(mesh);
  const prio = new Int8Array(SLOTS), gen = new Int32Array(SLOTS), end = new Float64Array(SLOTS), tilt = new Uint8Array(SLOTS);
  let now = 0;
  const free = (i) => end[i] <= now;
  const api = {
    mesh,
    /** Coloca um decalque. pr: 0 enfeite, 1 normal, 2 aviso de área (nunca é despejado por prioridade menor). follow: usa plano inclinado (barato) em vez de conformar. Devolve handle (>0) ou 0. */
    put(kind, x, z, size, rot, life, c0, c1, inten, add, p0 = 0, p1 = 0, pr = 1, follow = false) {
      let s = -1; for (let i = 0; i < SLOTS; i++) if (free(i)) { s = i; break; }
      if (s < 0) { let bp = pr + 1, be = Infinity; for (let i = 0; i < SLOTS; i++) if (prio[i] < bp || (prio[i] === bp && end[i] < be)) { bp = prio[i]; be = end[i]; s = i; } if (s < 0 || prio[s] > pr) return 0; }
      gen[s] = (gen[s] + 1) & 0xffff; prio[s] = pr; end[s] = now + life; tilt[s] = follow ? 1 : 0;
      const o = s * 4, y = H(x, z) + LIFT;
      A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = size; B[o] = kind; B[o + 1] = now; B[o + 2] = life; B[o + 3] = rot;
      C[o] = c0; C[o + 1] = c1; C[o + 2] = inten; C[o + 3] = add; D[o] = p0; D[o + 1] = p1; D[o + 2] = D[o + 3] = 0;
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const v = (s * V + j * N + i) * 3; pos[v + 1] = follow ? 0 : H(x + slot[v] * size, z + slot[v + 1] * size) + LIFT - y; }
      posA.addUpdateRange(s * V * 3, V * 3); posA.needsUpdate = true;
      if (follow) api.move(s + 1 + gen[s] * 64, x, z);
      return s + 1 + gen[s] * 64;
    },
    ok(h) { const s = (h % 64) - 1; return h > 0 && gen[s] === Math.floor(h / 64) && end[s] > now; },
    move(h, x, z, rot) {
      if (!api.ok(h)) return false; const s = (h % 64) - 1, o = s * 4, R = A[o + 3];
      A[o] = x; A[o + 2] = z; if (rot !== undefined) B[o + 3] = rot;
      const hx = (H(x + R, z) - H(x - R, z)), hz = (H(x, z + R) - H(x, z - R)), hc = H(x, z);
      A[o + 1] = hc + LIFT; D[o + 2] = hx / (2 * R); D[o + 3] = hz / (2 * R); return true;
    },
    recolor(h, c0, c1) { if (api.ok(h)) { const o = ((h % 64) - 1) * 4; C[o] = c0; C[o + 1] = c1; } },
    kill(h, fade = 0) { if (!api.ok(h)) return; const s = (h % 64) - 1; end[s] = now + fade; if (!fade) B[s * 4 + 1] = -1e4; },
    update(t, warm) {
      now = t; let top = 0; for (let i = 0; i < SLOTS; i++) { if (end[i] > t) top = i + 1; else if (B[i * 4 + 1] > -1e3) B[i * 4 + 1] = -1e4; }
      mesh.visible = warm || top > 0; geo.setDrawRange(0, Math.max(top, 1) * (N - 1) * (N - 1) * 6);
    },
    clear() { for (let i = 0; i < SLOTS; i++) { end[i] = 0; B[i * 4 + 1] = -1e4; } },
    alive() { let n = 0; for (let i = 0; i < SLOTS; i++) if (end[i] > now) n++; return n; },
  };
  return api;
}
