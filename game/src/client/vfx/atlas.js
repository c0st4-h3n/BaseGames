// Atlas gerados por código: formas de partícula (4x6 células de 128 px; R = máscara, G = sombreado/núcleo)
// e algarismos dos números de dano (R = miolo, G = miolo + contorno).
import * as THREE from 'three';
import { fbm } from '../../shared/util.js';

export const SH = { GLOW: 0, SPARK: 1, SMOKE: 2, SMOKE2: 3, RING: 4, SHARD: 5, FLAKE: 6, FLARE: 7, BURST: 8, BUBBLE: 9, COIN: 10, CROSS: 11, RUNE: 12, RUNE2: 13, STAR: 14, SOUL: 15,
  PETAL: 16, BLADE: 17, DROP: 18, EYE: 19, HALO: 20, MASK: 21, THORN: 22, LILY: 23 };
export const ATLAS_ROWS = 6;

const cl = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
const ss = (a, b, v) => { const t = cl((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const seg = (px, py, ax, ay, bx, by) => { const vx = bx - ax, vy = by - ay; const t = cl(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)); return Math.hypot(px - ax - vx * t, py - ay - vy * t); };
const strokes = (list) => (x, y, r) => { let d = 9; for (const s of list) d = Math.min(d, seg(x, y, s[0], s[1], s[2], s[3])); return [cl(ss(0.11, 0.05, d) + 0.4 * Math.exp(-d * 9) * cl(1.4 - 1.4 * r)), ss(0.08, 0.0, d)]; };
const poly = (n, seedR, seedA) => { const p = []; for (let i = 0; i < n; i++) { const a = (i + seedA[i % seedA.length]) / n * Math.PI * 2; const r = seedR[i % seedR.length]; p.push([Math.cos(a) * r, Math.sin(a) * r]); } return p; };
function inPoly(p, x, y) { // distância assinada (convexo) e aresta mais próxima
  let best = 9, edge = 0;
  for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; const ex = b[0] - a[0], ey = b[1] - a[1]; const d = (ex * (y - a[1]) - ey * (x - a[0])) / Math.hypot(ex, ey); if (d < best) { best = d; edge = i; } }
  return [best, edge];
}
const smoke = (seed) => (x, y, r) => { const n = fbm(x * 2.2 + 5, y * 2.2 + 9, seed, 5); const n2 = fbm(x * 2.2 + 5.25, y * 2.2 + 8.6, seed, 5); return [ss(0.98, 0.15, r + (n - 0.5) * 1.25) * (0.5 + 0.5 * n) * ss(1, 0.62, r), cl(0.5 + (n - n2) * 3.2 + y * 0.18)]; };
const SHARD = poly(5, [0.85, 0.5, 0.75, 0.55, 0.8], [0, 0.15, -0.1]);
const FLAKE = poly(6, [0.75, 0.45, 0.7, 0.5, 0.35, 0.65], [0, 0.2, -0.15]);
const CELLS = [
  (x, y, r) => [Math.exp(-r * r * 4.2) * ss(1, 0.6, r), Math.exp(-r * r * 16)],
  (x, y) => { const t = (y + 1) / 2; const w = 0.26 * Math.pow(t, 0.7) * ss(1, 0.86, t) + 0.015; return [Math.exp(-(x * x) / (w * w)) * Math.pow(t, 1.1) * ss(1, 0.9, t), Math.exp(-(x * x) / (w * w * 0.2)) * t * ss(1, 0.9, t)]; },
  smoke(3), smoke(11),
  (x, y, r) => { const d = Math.abs(r - 0.76); return [cl(Math.exp(-d * d * 320) + 0.35 * Math.exp(-d * d * 40)) * ss(1, 0.92, r), Math.exp(-d * d * 1500)]; },
  (x, y) => { const [d, e] = inPoly(SHARD, x, y); return [ss(0, 0.04, d), [0.95, 0.55, 0.3, 0.45, 0.8][e] + (d > 0.3 ? 0.1 : 0)]; },
  (x, y) => { const [d, e] = inPoly(FLAKE, x, y); return [ss(0, 0.1, d), 0.45 + 0.12 * (e % 4)]; },
  (x, y, r) => { const a = Math.exp(-Math.abs(x) * 26) * Math.pow(cl(1 - Math.abs(y)), 1.6), b = Math.exp(-Math.abs(y) * 26) * Math.pow(cl(1 - Math.abs(x)), 1.6); const g = Math.exp(-r * r * 22); return [cl(a + b + g), cl(g * 1.3 + (a + b) * 0.5)]; },
  (x, y, r) => { const a = Math.atan2(y, x) / (Math.PI * 2) + 0.5; const k = a * 17, i = Math.floor(k), f = k - i; const h = Math.abs(Math.sin((i % 17) * 91.7 + 1) * 43.37) % 1; const len = 0.35 + 0.63 * h; const w = 1 - Math.abs(f - 0.5) * 2; const sp = cl((w - r / len) * 3.5 + 0.15) * ss(len, len * 0.6, r); const g = Math.exp(-r * r * 14); return [cl(sp + g), cl(g * 1.4 + sp * 0.35)]; },
  (x, y, r) => { const d = Math.abs(r - 0.72); const hi = Math.exp(-((x + 0.3) ** 2 + (y - 0.35) ** 2) * 40); return [cl(Math.exp(-d * d * 220) + hi + 0.22 * ss(0.76, 0.7, r)), cl(hi * 1.2 + Math.exp(-d * d * 900) * 0.4)]; },
  (x, y, r) => { const m = ss(0.86, 0.8, r); const rim = ss(0.6, 0.68, r); return [m, cl(0.45 + rim * 0.35 + (y - x) * 0.3 + (Math.abs(x) + Math.abs(y) < 0.3 ? 0.3 : 0))]; },
  (x, y) => { const d = Math.max(Math.min(Math.abs(x), Math.abs(y)) - 0.17, Math.max(Math.abs(x), Math.abs(y)) - 0.62); return [cl(ss(0.03, -0.03, d) + 0.35 * Math.exp(-Math.max(d, 0) * 9) * ss(1, 0.8, Math.max(Math.abs(x), Math.abs(y)))), ss(0.0, -0.12, d)]; },
  strokes([[0, -0.75, 0, 0.75], [0, 0.75, 0.45, 0.35], [0, 0.25, 0.45, -0.1], [-0.3, -0.4, 0, -0.1]]),
  strokes([[-0.4, -0.7, -0.4, 0.7], [0.4, -0.7, 0.4, 0.7], [-0.4, 0.45, 0.4, -0.2], [-0.4, -0.2, 0.4, 0.45]]),
  (x, y, r) => { const a = Math.atan2(x, y); const k = Math.PI * 2 / 5; const f = Math.abs(((a % k) + k * 1.5) % k - k / 2); const edge = 0.36 / Math.cos(f * 1.0) ; const rr = 0.86 - (0.86 - 0.38) * (f / (k / 2)); const d = r - Math.max(rr, edge * 0.9); return [cl(ss(0.03, -0.03, d) + 0.35 * Math.exp(-Math.max(d, 0) * 8) * ss(1, 0.85, r)), ss(0, -0.35, d)]; },
  (x, y) => { const t = (y + 1) / 2; const wob = Math.sin(t * 7) * 0.16 * (1 - t); const w = 0.4 * Math.sqrt(cl(t * 1.1)) * ss(1, 0.72, t) + 0.01; const X = x - wob; const body = Math.exp(-(X * X) / (w * w)) * ss(0, 0.35, t); const eye = Math.exp(-((Math.abs(x) - 0.13) ** 2 * 130 + (y - 0.32) ** 2 * 60)); return [cl(body * (1 - eye * 0.85)), cl(Math.exp(-(X * X) / (w * w * 0.3)) * ss(0.4, 0.8, t) * (1 - eye))]; },
  // pétala curva com nervura
  (x, y) => { const t = (y + 1) / 2; const X = x - 0.22 * Math.sin(t * 3.1) + 0.1; const w = 0.36 * Math.pow(Math.max(0, Math.sin(Math.pow(cl(t), 0.8) * 3.1416)), 0.8); const d = w - Math.abs(X); return [ss(0, 0.05, d) * ss(0, 0.05, t), cl(0.35 + 0.5 * t + (X > 0 ? 0.18 : -0.1) - 0.5 * Math.exp(-X * X * 900))]; },
  // lâmina de arremesso apontando para +y
  (x, y) => { const ax = Math.abs(x); const bl = y > -0.18 ? 0.19 * Math.pow(cl((1 - y) / 1.18), 0.7) : 0; const gd = Math.abs(y + 0.22) < 0.05 ? 0.3 : 0; const hd = y < -0.2 && y > -0.86 ? 0.055 : 0; const pm = Math.hypot(x, y + 0.88) < 0.1 ? 0.1 : 0; const w = Math.max(bl, gd, hd, pm); return [ss(0, 0.03, w - ax), bl ? (x > 0 ? 0.95 : 0.4) + 0.4 * Math.exp(-ax * ax * 2500) : 0.55]; },
  // gota/lágrima: cabeça em +y, cauda em -y
  (x, y) => { const r = Math.hypot(x, y - 0.42) - 0.4; const t = cl((y + 1) / 1.42); const w = 0.4 * Math.pow(t, 1.7); const d = y > 0.42 ? -r : Math.max(w - Math.abs(x), -r); return [ss(-0.02, 0.06, d), cl(0.3 + 0.9 * Math.exp(-((x + 0.14) ** 2 + (y - 0.56) ** 2) * 60) + 0.25 * (1 - Math.abs(x) * 2))]; },
  // olho amendoado
  (x, y, r) => { const lid = 0.5 * (1 - x * x * 1.15); const d = lid - Math.abs(y); const edge = Math.exp(-((d - 0.03) ** 2) * 900) * (Math.abs(x) < 0.94 ? 1 : 0); const iris = Math.exp(-((r - 0.27) ** 2) * 420) * (d > 0 ? 1 : 0); const slit = Math.exp(-(x * x * 900 + y * y * 26)); const fill = d > 0 ? 0.28 * ss(0.95, 0.2, r) : 0; return [cl(edge + iris + fill + slit), cl(slit + iris * 0.6 + edge * 0.4)]; },
  // auréola partida com raios
  (x, y, r) => { const a = Math.atan2(y, x); const gap = ss(0.1, 0.25, Math.abs(((a + 5.1) % 6.2832) - 3.1416 - 0.6)); const ring = Math.exp(-((r - 0.62) ** 2) * 1500) + 0.6 * Math.exp(-((r - 0.52) ** 2) * 3000); const k = Math.abs((((a / 6.2832) * 20) % 1 + 1) % 1 - 0.5) * 2; const ray = ss(0.72, 1, k) * ss(0.96, 0.7, r) * ss(0.63, 0.66, r); return [cl((ring + ray) * gap + 0.18 * Math.exp(-((r - 0.62) ** 2) * 60)), cl(ring * gap)]; },
  // máscara lisa com um vão redondo no lugar do rosto
  (x, y) => { const w = 0.52 * Math.sqrt(cl(1 - Math.pow(Math.abs(y - 0.08) / 0.86, 2.2))) * (y < 0 ? 1 + y * 0.42 : 1); const d = w - Math.abs(x); const hole = Math.hypot(x, (y - 0.12) * 0.85); return [ss(0, 0.05, d) * (0.06 + 0.94 * ss(0.19, 0.23, hole)), cl(0.35 + 0.35 * y + 0.3 * x + 0.9 * Math.exp(-((hole - 0.24) ** 2) * 1600))]; },
  // espinho recurvo
  (x, y) => { const t = (y + 1) / 2; const X = x + 0.3 * t * t - 0.12; const w = 0.24 * Math.pow(1 - t, 0.9); const d = w - Math.abs(X); return [ss(0, 0.04, d) * ss(0, 0.05, t), X > 0 ? 0.95 : 0.35]; },
  // lírio-aranha: seis pétalas finas e estames
  (x, y, r) => { const a = Math.atan2(y, x) + r * 0.7; const k = 6 / 6.2832; const f = Math.abs((((a * k) % 1) + 1) % 1 - 0.5) * 2; const p = ss(0.62, 0.95, f + 0.2 * Math.sin(r * 3.1)) * ss(0.95, 0.75, r); const g = Math.abs((((a * k * 2 + 0.5) % 1) + 1) % 1 - 0.5) * 2; const st = ss(0.86, 0.98, g) * ss(1.0, 0.9, r) * 0.7; return [cl(p + st + ss(0.16, 0.08, r)), cl(0.3 + 0.5 * f * (1 - r) + st * 0.6)]; },
];

export function particleAtlas() {
  const C = 128, S = C * 4; const data = new Uint8Array(S * C * ATLAS_ROWS * 4);
  for (let c = 0; c < CELLS.length; c++) {
    const ox = (c % 4) * C, oy = (c >> 2) * C;
    for (let j = 0; j < C; j++) for (let i = 0; i < C; i++) {
      const x = ((i + 0.5) / C * 2 - 1) * 1.06, y = ((j + 0.5) / C * 2 - 1) * 1.06, r = Math.hypot(x, y);
      const v = CELLS[c](x, y, r); const k = ((oy + j) * S + ox + i) * 4;
      const b = ss(1.06, 0.98, Math.max(Math.abs(x), Math.abs(y))); // borda limpa p/ mipmaps
      data[k] = cl(v[0]) * b * 255; data[k + 1] = cl(v[1]) * 255; data[k + 3] = 255;
    }
  }
  const t = new THREE.DataTexture(data, S, C * ATLAS_ROWS, THREE.RGBAFormat);
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}

const CHARS = '0123456789+-!.ErouXPCíticAbsvd';
export function glyphAtlas() {
  const cols = 8, rows = 4, cw = 64, ch = 80;
  const cv = document.createElement('canvas'); cv.width = cols * cw; cv.height = rows * ch;
  const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height);
  g.font = '900 60px "Arial Black", "Segoe UI Black", Impact, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; g.lineWidth = 13;
  const map = {}; let k = 0;
  for (const c of new Set(CHARS)) {
    const mw = g.measureText(c).width, sq = Math.min(1, 46 / mw); // nunca vaza da célula
    const cx = (k % cols) * cw + cw / 2, cy = (k / cols | 0) * ch + 62;
    g.save(); g.translate(cx, cy); g.scale(sq, 1);
    g.globalCompositeOperation = 'source-over'; g.fillStyle = g.strokeStyle = '#0f0'; g.strokeText(c, 0, 0); g.fillText(c, 0, 0);
    g.globalCompositeOperation = 'lighter'; g.fillStyle = '#f00'; g.fillText(c, 0, 0); g.restore();
    map[c] = { i: k, w: (mw * sq) / ch }; k++;
  }
  const t = new THREE.CanvasTexture(cv); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 1;
  return { tex: t, map, cols, rows, aspect: cw / ch };
}
