// Números de combate: glifos instanciados (1 draw call, animação no vertex shader, tamanho constante em px).
import * as THREE from 'three';
import { fxMaterial, flushRing, quadGeometry } from './common.js';
import { glyphAtlas } from './atlas.js';
const CAP = 192, STRIDE = 16;
const VERT = /* glsl */`
attribute vec4 aA; attribute vec4 aB; attribute vec4 aC; attribute vec4 aD; uniform vec4 uGrid;
varying vec2 vUv; varying vec3 vC0; varying vec3 vC1; varying vec2 vAl;
void main() {
  float age = uTime - aA.w, life = aB.w, t = age / life;
  if (t < 0.0 || t >= 1.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec4 clip = projectionMatrix * viewMatrix * vec4(aA.xyz, 1.0);
  if (clip.w < 0.5) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float crit = aD.x;
  float pop = age < 0.09 ? mix(0.35, 1.35 + crit * 0.3, age / 0.09) : mix(1.35 + crit * 0.3, 1.0, smoothstep(0.09, 0.26 + crit * 0.08, age));
  float px = aB.z * pop * clamp(1.35 - clip.w * 0.018, 0.65, 1.15);
  float rise = 16.0 + (1.0 - pow(1.0 - t, 2.4)) * aD.w;
  vec2 o = vec2(aB.x * px + aD.y * (1.0 - pow(1.0 - t, 2.0)), rise);
  if (crit > 0.5) o += vec2(sin(age * 90.0), cos(age * 77.0)) * 4.0 * (1.0 - smoothstep(0.05, 0.3, age));
  o += position.xy * vec2(uGrid.z, 1.0) * 0.5 * px;
  clip.xy += o * 2.0 / uView * clip.w;
  // monstros altos: não deixa o número entrar na faixa do quadro de alvo nem sair por cima
  float cy = (clip.y / clip.w) - position.y * px / uView.y; clip.y -= max(0.0, cy - 0.70) * clip.w; gl_Position = clip;
  vec2 q = vec2(position.x, -position.y) * 0.5 + 0.5; float g = aB.y;
  vUv = (vec2(mod(g, uGrid.x), floor(g / uGrid.x)) + q) / uGrid.xy;
  vC0 = unpackC(aC.x); vC1 = unpackC(aC.y); vAl = vec2(1.0 - smoothstep(0.62, 1.0, t), q.y);
}`;
const FRAG = /* glsl */`
uniform sampler2D uAtlas; varying vec2 vUv; varying vec3 vC0; varying vec3 vC1; varying vec2 vAl;
void main() {
  vec4 t = texture2D(uAtlas, vUv); float o = smoothstep(0.25, 0.6, t.g), f = smoothstep(0.35, 0.65, t.r);
  if (o < 0.01) discard;
  vec3 c = mix(vC0, vC1, smoothstep(0.3, 0.75, vAl.y));
  gl_FragColor = vec4(mix(vec3(0.004, 0.003, 0.006), c, f), 1.0);
  #include <colorspace_fragment>
  float a = max(o * 0.94, f) * vAl.x; gl_FragColor = vec4(gl_FragColor.rgb * a, a);
}`;
export function createNumbers(scene) {
  const atlas = glyphAtlas(); const data = new Float32Array(CAP * STRIDE); for (let i = 0; i < CAP; i++) data[i * STRIDE + 3] = -1e4;
  const geo = quadGeometry(); const buf = new THREE.InstancedInterleavedBuffer(data, STRIDE, 1); buf.setUsage(THREE.DynamicDrawUsage);
  ['aA', 'aB', 'aC', 'aD'].forEach((n, i) => geo.setAttribute(n, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); geo.instanceCount = CAP;
  const mat = fxMaterial(VERT, FRAG, { uAtlas: { value: atlas.tex }, uGrid: { value: new THREE.Vector4(atlas.cols, atlas.rows, atlas.aspect, 0) } }, { depthTest: false, toneMapped: false, fog: false });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 200; mesh.name = 'vfx_numbers'; scene.add(mesh);
  let head = 0, from = 0, dirty = 0, last = 0, now = 0, lane = 0;
  return {
    mesh, base: 26,
    /** text; k = escala; c0/c1 = gradiente topo/base; crit 0|1 */
    add(text, x, y, z, c0, c1, k = 1, crit = 0, life = 0.95, rise = 58) {
      let w = 0; for (let i = 0; i < text.length; i++) w += (atlas.map[text[i]]?.w ?? 0.3) + 0.015;
      let cx = -w / 2; lane = (lane + 1) % 5; const dx = (lane - 2) * 17 + (Math.random() - 0.5) * 8, ph = Math.random() * 8;
      for (let i = 0; i < text.length; i++) {
        const g = atlas.map[text[i]]; const gw = g ? g.w : 0.3;
        if (g) {
          const o = head * STRIDE, d = data;
          d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = now;
          d[o + 4] = cx + gw / 2; d[o + 5] = g.i; d[o + 6] = this.base * k * 1.34; d[o + 7] = life;
          d[o + 8] = c0; d[o + 9] = c1; d[o + 12] = crit; d[o + 13] = dx; d[o + 15] = rise + ph;
          if (!dirty) from = head; if (dirty < CAP) dirty++; if (++head >= CAP) head = 0;
        }
        cx += gw + 0.015;
      }
      last = Math.max(last, now + life);
    },
    update(t, warm) { now = t; mesh.visible = warm || last > t; if (dirty) { flushRing(buf, STRIDE, CAP, from, dirty); dirty = 0; } },
    clear() { for (let i = 0; i < CAP; i++) data[i * STRIDE + 3] = -1e4; last = 0; from = 0; dirty = CAP; },
  };
}
