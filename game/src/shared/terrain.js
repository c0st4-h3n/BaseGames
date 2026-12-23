// Relevo das zonas: puro e determinístico (sem THREE/DOM). Usado pelo cliente e, se quiser, pela simulação.
// O relevo é calculado uma vez por zona numa grade de CELL metros e depois interpolado EXATAMENTE como os
// triângulos da malha do cliente (mesma diagonal), então ninguém flutua nem afunda no chão desenhado.
import { ZONES } from './data/zones.js';
import { clamp, lerp, fbm, valueNoise, distToSeg } from './util.js';

export const CELL = 2;
/** meia-extensão da malha de cada zona (vai além dos limites caminháveis, com serras escondendo a borda) */
export const HALF = { bastiao: 130, bosque: 224 };

export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** menor distância até as estradas da zona */
export function roadDist(zoneId, x, z) {
  let d = 1e9;
  for (const r of ZONES[zoneId].roads) for (let i = 1; i < r.length; i++) {
    const v = distToSeg(x, z, r[i - 1][0], r[i - 1][1], r[i][0], r[i][1]); if (v < d) d = v;
  }
  return d;
}

/** Lâminas de água: {x, z, r, y}. */
export const WATER = {
  bastiao: [],
  bosque: [{ id: 'charco', x: 96, z: 104, r: 44, y: -2.6 }, { id: 'lagoa', x: -98, z: 98, r: 34, y: -2.2 }],
};

function bastion(x, z) {
  const d = Math.hypot(x, z);
  const rd = Math.abs(x) + (z < 40 ? 99 : 0);
  // monte do bastião: topo plano até a muralha e encosta suave do lado de fora
  let h = -3.2 * smooth(50, 72, d);
  const hills = (fbm(x / 26, z / 26, 11, 3) - 0.42) * 7;
  h += hills * smooth(52, 74, d) * smooth(5, 16, rd);
  // bordas
  const e = Math.max(Math.abs(x), Math.abs(z));
  h -= Math.pow(smooth(80, 132, e), 1.3) * (52 + 30 * fbm(x / 17, z / 17, 5, 3)); // a ilha acaba: penhasco para o vazio
  // clareira do portal
  const p = Math.hypot(x, z - 74);
  return lerp(h, -3.2 * smooth(50, 72, z), smooth(11, 5.5, p));
}

function forest(x, z) {
  const base = (valueNoise(x / 95 + 7, z / 95 + 3, 21) - 0.5) * 5;
  const rd = roadDist('bosque', x, z);
  const off = smooth(3.5, 20, rd);
  let amp = 1;
  const near = (cx, cz, r0, r1) => smooth(r1, r0, Math.hypot(x - cx, z - cz));
  amp *= 1 - 0.65 * near(-34, -104, 18, 44);
  amp *= 1 - 0.65 * near(44, -92, 16, 42);
  amp *= 1 - 0.8 * near(-34, 48, 24, 42);
  amp *= 1 - 0.6 * near(52, 58, 12, 34);
  amp *= 1 - 0.95 * near(4, -150, 15, 30);
  const web = near(-5, -24, 45, 85);
  const hills = (fbm(x / 34, z / 34, 31, 3) - 0.36) * (9 + 6 * web) + (valueNoise(x / 9, z / 9, 77) - 0.5) * 0.9;
  let h = base + hills * off * amp;
  // charcos: bacia rasa com ilhotas; a estrada vira uma trilha de lama logo acima da água
  for (const w of WATER.bosque) {
    const k = smooth(w.r + 14, w.r - 12, Math.hypot(x - w.x, z - w.z));
    if (k <= 0) continue;
    const bed = w.y - 0.42 + smooth(0.52, 0.8, fbm(x / 13, z / 13, 55, 2)) * 1.3;
    h = lerp(h, Math.max(bed, w.y + 0.28 - smooth(1.8, 7, rd) * 1.6), k);
  }
  // arena do chefe e acampamento: discos planos
  h = lerp(h, -1.2, smooth(46, 31, Math.hypot(x, z - 150)));
  h = lerp(h, 0.2, smooth(30, 14, Math.hypot(x - 3, z + 152)));
  h = lerp(h, 0.2, smooth(9, 4, Math.hypot(x, z + 170)));
  for (const [tx, tz] of [[-8, 96], [112, 14]]) h = lerp(h, base, smooth(12, 6, Math.hypot(x - tx, z - tz)));
  // o jardim também é uma ilha: penhasco para o vazio bem além do limite caminhável
  const e = Math.max(Math.abs(x), Math.abs(z));
  return h - Math.pow(smooth(182, 224, e), 1.3) * (48 + 34 * fbm(x / 17, z / 17, 9, 3));
}

const RAW = { bastiao: bastion, bosque: forest };
const grids = new Map();

/** Grade de alturas da zona: {n, half, cell, data: Float32Array(n*n)} (linha = z, coluna = x). */
export function heightGrid(zoneId) {
  let g = grids.get(zoneId);
  if (g) return g;
  const half = HALF[zoneId] ?? 100, n = Math.round((half * 2) / CELL) + 1, data = new Float32Array(n * n), f = RAW[zoneId];
  if (f) for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) data[j * n + i] = f(i * CELL - half, j * CELL - half);
  g = { n, half, cell: CELL, data };
  grids.set(zoneId, g);
  return g;
}

/** @returns {number} altura Y do chão em (x,z) da zona */
export function heightAt(zoneId, x, z) {
  const g = grids.get(zoneId) || heightGrid(zoneId), n = g.n;
  const u = clamp((x + g.half) / CELL, 0, n - 1.001), v = clamp((z + g.half) / CELL, 0, n - 1.001);
  const i = u | 0, j = v | 0, fx = u - i, fz = v - j, k = j * n + i, d = g.data;
  const a = d[k], b = d[k + 1], c = d[k + n], e = d[k + n + 1];
  // diagonal b–c (i+1,j)–(i,j+1)
  return fx + fz <= 1 ? a + (b - a) * fx + (c - a) * fz : e + (c - e) * (1 - fx) + (b - e) * (1 - fz);
}
