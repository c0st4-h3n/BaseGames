// Texturas geradas por código: padrão repetido do chão (pedra, ruído, grão, rachaduras) e mapa de pesos por zona.
import * as THREE from 'three';
import { ZONES } from '../../shared/data/zones.js';
import { roadDist, heightAt, WATER, HALF } from '../../shared/terrain.js';
import { clamp, fbm, valueNoise, makeRng } from '../../shared/util.js';

let tile = null;
/** 512² RGBA repetível: R = calçamento (0 = junta, 1 = topo da pedra), G = ruído suave, B = grão/seixos, A = rachaduras */
export function tileTexture() {
  if (tile) return tile;
  const N = 512, data = new Uint8Array(N * N * 4), rng = makeRng(99);
  const cells = (n, jit) => { const p = new Float32Array(n * n * 3); for (let i = 0; i < n * n; i++) { p[i * 3] = 0.5 + (rng() - 0.5) * jit; p[i * 3 + 1] = 0.5 + (rng() - 0.5) * jit; p[i * 3 + 2] = rng(); } return p; };
  const out = [0, 0, 0];
  const voro = (u, v, n, p) => { // F1, F2, id (periódico)
    const x = u * n, y = v * n, xi = Math.floor(x), yi = Math.floor(y); let f1 = 9, f2 = 9, id = 0;
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const cx = xi + i, cy = yi + j, k = (((cy % n) + n) % n * n + ((cx % n) + n) % n) * 3, dx = cx + p[k] - x, dy = cy + p[k + 1] - y, d = Math.sqrt(dx * dx + dy * dy);
      if (d < f1) { f2 = f1; f1 = d; id = p[k + 2]; } else if (d < f2) f2 = d;
    }
    out[0] = f1; out[1] = f2; out[2] = id;
  };
  const cob = cells(9, 0.72), peb = cells(30, 0.9), crk = cells(5, 0.95), crk2 = cells(11, 0.95);
  // ruído periódico por grade
  const grids = [6, 12, 24, 48].map((n) => { const g = new Float32Array(n * n); for (let i = 0; i < g.length; i++) g[i] = rng(); return { n, g }; });
  const noise = (u, v) => { let s = 0, a = 0.5, t = 0; for (const { n, g } of grids) { const x = u * n, y = v * n, i = x | 0, j = y | 0; let fx = x - i, fy = y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); const i1 = (i + 1) % n, j1 = (j + 1) % n; s += a * ((g[j * n + i] * (1 - fx) + g[j * n + i1] * fx) * (1 - fy) + (g[j1 * n + i] * (1 - fx) + g[j1 * n + i1] * fx) * fy); t += a; a *= 0.55; } return s / t; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N, v = y / N, k = (y * N + x) * 4, n = noise(u, v), n2 = noise((u + 0.37) % 1, (v + 0.71) % 1);
    const wu = (u + (n - 0.5) * 0.03 + 1) % 1, wv = (v + (n2 - 0.5) * 0.03 + 1) % 1;
    voro(wu, wv, 9, cob); const e = clamp((out[1] - out[0]) * 3.6, 0, 1), top = Math.sqrt(e) * (0.66 + 0.34 * out[2]) * (0.86 + 0.14 * n2);
    data[k] = clamp(top, 0, 1) * 255;
    data[k + 1] = clamp((n - 0.5) * 2 + 0.5, 0, 1) * 255;
    voro(u, v, 30, peb); data[k + 2] = clamp(0.35 + (n2 - 0.5) * 0.9 + (out[2] > 0.72 ? clamp(1 - out[0] * 2.6, 0, 1) * 0.7 : 0), 0, 1) * 255;
    voro(wu, wv, 5, crk); let c = clamp(1 - (out[1] - out[0]) * 9, 0, 1); voro(wv, wu, 11, crk2); c = Math.max(c, 0.55 * clamp(1 - (out[1] - out[0]) * 8, 0, 1));
    data[k + 3] = c * 255;
  }
  tile = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); tile.wrapS = tile.wrapT = THREE.RepeatWrapping;
  tile.minFilter = THREE.LinearMipmapLinearFilter; tile.magFilter = THREE.LinearFilter; tile.generateMipmaps = true; tile.anisotropy = 4; tile.needsUpdate = true;
  return tile;
}

/** Pesos do chão da zona: R = estrada (campo de distância: 1 no eixo, 0 a 8 m), G = terra batida, B = queimado/lama, A = variação de musgo. */
export function splatTexture(zoneId) {
  const N = 512, half = HALF[zoneId], data = new Uint8Array(N * N * 4), Z = ZONES[zoneId];
  const near = (x, z, cx, cz, r0, r1) => clamp((r1 - Math.hypot(x - cx, z - cz)) / (r1 - r0), 0, 1);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = ((i + 0.5) / N) * 2 * half - half, z = ((j + 0.5) / N) * 2 * half - half, k = (j * N + i) * 4;
    const rd = roadDist(zoneId, x, z); let road = clamp(1 - rd / 8, 0, 1), dirt = 0, burn = 0;
    const n = fbm(x / 9, z / 9, 41, 3);
    if (zoneId === 'bastiao') {
      const d = Math.hypot(x, z);
      road = Math.max(road, clamp(1 - (d - 13.6) / 8, 0, 1));
      road = Math.max(road, clamp(1.02 - Math.abs(d - 27.2 - (n - 0.5) * 1.6) / 6.2, 0, 1)); // rua anelar ligando os quarteirões
      dirt = d < 47 ? clamp(0.72 + (n - 0.5) * 1.7 - clamp((d - 33) / 14, 0, 1) * 0.55, 0, 1) : clamp(0.9 - rd / 8 + (n - 0.5), 0, 1);
      dirt = Math.max(dirt, near(x, z, 27, 25, 7, 12) * 1, near(x, z, -26, 7, 6, 10), near(x, z, 27, -4, 5, 9) * 0.8, near(x, z, -14, -24, 5, 10) * 0.9);
      burn = near(x, z, -26, 6, 2, 9) * 0.55 + near(x, z, 0, 0, 3, 7) * 0.5;
    } else {
      dirt = clamp(1.05 - rd / 7 + (n - 0.5) * 1.2, 0, 1);
      dirt = Math.max(dirt, near(x, z, 9, -144, 7, 14), near(x, z, -34, 48, 16, 30) * clamp(0.3 + n * 0.9, 0, 1), near(x, z, 52, 58, 10, 20) * 0.8, near(x, z, -8, 96, 4, 12), near(x, z, 112, 14, 4, 12), clamp((n - 0.56) * 4, 0, 0.8));
      burn = near(x, z, 0, 150, 27, 38);
      for (const w of WATER.bosque) { const h = heightAt(zoneId, x, z) - w.y; if (Math.hypot(x - w.x, z - w.z) < w.r + 10) dirt = Math.max(dirt, clamp(1 - (h - 0.1) / 0.7, 0, 1)); }
    }
    data[k] = road * 255; data[k + 1] = dirt * 255; data[k + 2] = burn * 255; data[k + 3] = clamp((valueNoise(x / 17, z / 17, 8) * 0.6 + valueNoise(x / 6, z / 6, 15) * 0.4 - 0.5) * 1.6 + 0.5, 0, 1) * 255;
  }
  const t = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; t.userData = { data, N, half };
  return t;
}

/** R = altura do chão, G = densidade de grama (0..1): amostrada no vértice pela grama e pela água. */
export function heightTexture(zoneId, grid, splat, bald) {
  const { n, half, cell, data } = grid, out = new Uint16Array(n * n * 2), S = splat.userData, H = THREE.DataUtils.toHalfFloat;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = j * n + i, x = i * cell - half, z = j * cell - half;
    const si = clamp(((x + half) / (2 * half)) * S.N | 0, 0, S.N - 1), sj = clamp(((z + half) / (2 * half)) * S.N | 0, 0, S.N - 1), s = (sj * S.N + si) * 4;
    const road = S.data[s] / 255, dirt = S.data[s + 1] / 255, burn = S.data[s + 2] / 255;
    let g = clamp((0.6 - road) * 6, 0, 1) * clamp(1.15 - dirt * 1.05, 0, 1) * clamp(1 - burn * 4, 0, 1);
    g *= clamp(0.35 + valueNoise(x / 7, z / 7, 33) * 1.1, 0, 1);
    for (const w of WATER[zoneId]) if (Math.hypot(x - w.x, z - w.z) < w.r + 4 && data[k] < w.y + 0.12) g = 0;
    out[k * 2] = H(data[k]); out[k * 2 + 1] = H(bald ? g * bald(x, z) : g);
  }
  // índice de textura = vértice da grade: a conversão uv usa meia célula (ver GRID_UV)
  const t = new THREE.DataTexture(out, n, n, THREE.RGFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}
/** GLSL: uv na textura de alturas (texel = vértice da grade) */
export const GRID_UV = /* glsl */`
uniform sampler2D uHeight; uniform float uHN;
vec2 groundInfo( vec2 p ) { vec2 g = ( p / ( 2.0 * uHalf ) + 0.5 ) * ( uHN - 1.0 ); return texture2D( uHeight, ( g + 0.5 ) / uHN ).rg; }`;

/** Mapa de luz falsa: soma de discos coloridos. lights: [{x,z,r,c:THREE.Color,i}] */
export function lightTexture(zoneId, lights) {
  const N = 256, half = HALF[zoneId], acc = new Float32Array(N * N * 3), px = (2 * half) / N;
  for (const l of lights) {
    const r = l.r, i0 = Math.max(0, Math.floor((l.x - r + half) / px)), i1 = Math.min(N - 1, Math.ceil((l.x + r + half) / px)), j0 = Math.max(0, Math.floor((l.z - r + half) / px)), j1 = Math.min(N - 1, Math.ceil((l.z + r + half) / px));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const dx = (i + 0.5) * px - half - l.x, dz = (j + 0.5) * px - half - l.z, q = 1 - (dx * dx + dz * dz) / (r * r); if (q <= 0) continue;
      const f = q * q * q * l.i * 1.15 + q * q * l.i * 0.2, k = (j * N + i) * 3; acc[k] += l.c.r * f; acc[k + 1] += l.c.g * f; acc[k + 2] += l.c.b * f;
    }
  }
  const out = new Uint16Array(N * N * 4), H = THREE.DataUtils.toHalfFloat;
  for (let k = 0; k < N * N; k++) { const a = acc[k * 3], b = acc[k * 3 + 1], c = acc[k * 3 + 2], m = Math.max(a, b, c), s = m > 1.4 ? (1.4 + (m - 1.4) / (1 + (m - 1.4) * 0.45)) / m : 1; out[k * 4] = H(a * s); out[k * 4 + 1] = H(b * s); out[k * 4 + 2] = H(c * s); out[k * 4 + 3] = 15360; }
  const t = new THREE.DataTexture(out, N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}
