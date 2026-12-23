// Minimapa/mapa da zona: visto de cima, 512 px, norte (+Z) para cima. Estilo carta antiga escura.
// Olhando de cima com +Z para cima, +X fica à ESQUERDA (sistema destro do three): assim o que está à direita do
// jogador que anda para o norte também está à direita no mapa. Sempre converta com worldToMap().
import { ZONES } from '../../shared/data/zones.js';
import { heightAt, WATER } from '../../shared/terrain.js';
import { PROPS, getDecor } from '../../shared/data/decor.js';
import { clamp, valueNoise, fbm } from '../../shared/util.js';

const N = 512, cache = new Map();
export const toMap = (zoneId, x, z) => { const s = ZONES[zoneId].size; return [0.5 - x / s, 0.5 - z / s]; };

export function drawMinimap(zoneId) {
  if (cache.has(zoneId)) return cache.get(zoneId);
  const Z = ZONES[zoneId], S = Z.size, cv = document.createElement('canvas'); cv.width = cv.height = N;
  const g = cv.getContext('2d'), k = N / S, X = (x) => (0.5 - x / S) * N, Y = (z) => (0.5 - z / S) * N, hub = zoneId === 'bastiao';
  // relevo com luz rasante + papel escuro
  const img = g.createImageData(N, N), d = img.data;
  for (let v = 0; v < N; v++) for (let u = 0; u < N; u++) {
    const x = (0.5 - (u + 0.5) / N) * S, z = (0.5 - (v + 0.5) / N) * S, h = heightAt(zoneId, x, z), sl = (h - heightAt(zoneId, x + 1.5, z + 1.5)) * 0.22;
    const paper = (valueNoise(u / 2.2, v / 2.2, 3) - 0.5) * 0.07 + (fbm(u / 60, v / 60, 9, 3) - 0.5) * 0.26, l = clamp((hub ? 0.36 : 0.46) + sl + paper + h * 0.012, 0.08, 0.8);
    let r = 118 * l, gg = 124 * l, b = 104 * l; if (hub) { r = 132 * l; gg = 118 * l; b = 104 * l; }
    if (!hub) { const a = clamp((44 - Math.hypot(x, z - 150)) / 14, 0, 1); r += (120 * l + 22 - r) * a; gg += (48 * l - gg) * a; b += (44 * l - b) * a; }
    for (const w of WATER[zoneId]) if (Math.hypot(x - w.x, z - w.z) < w.r + 12) { const q = clamp((w.y - h + 0.03) * 9, 0, 1); r += (18 - r) * q; gg += (66 + paper * 90 - gg) * q; b += (72 + paper * 90 - b) * q; }
    const i = (v * N + u) * 4; d[i] = r; d[i + 1] = gg; d[i + 2] = b; d[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  g.lineCap = g.lineJoin = 'round';
  // estradas: contorno escuro + leito claro tracejado de pedra
  const road = (w, c) => { g.strokeStyle = c; g.lineWidth = w * k; for (const r of Z.roads) { g.beginPath(); r.forEach((p, i) => (i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])))); g.stroke(); } };
  road(hub ? 6 : 8, 'rgba(14,12,14,.55)'); road(hub ? 4.4 : 5, hub ? '#6d6458' : '#8a7d62'); road(hub ? 2.4 : 2, hub ? '#7e7364' : '#a4957a');
  if (hub) { g.fillStyle = 'rgba(14,12,14,.6)'; g.beginPath(); g.arc(X(0), Y(0), 15 * k, 0, 7); g.fill(); g.fillStyle = '#756b5e'; g.beginPath(); g.arc(X(0), Y(0), 14 * k, 0, 7); g.fill(); g.strokeStyle = 'rgba(30,24,24,.55)'; g.lineWidth = 1.2; for (const r of [4.6, 7.8, 11]) { g.beginPath(); g.arc(X(0), Y(0), r * k, 0, 7); g.stroke(); } }
  // decoração
  const rect = (it, w, h, fill, line) => { g.save(); g.translate(X(it.x), Y(it.z)); g.rotate(-it.rot + Math.PI); g.fillStyle = fill; g.strokeStyle = line; g.lineWidth = 1.2; const a = w * it.scale * (it.sx || 1) * k, b = h * it.scale * k; g.fillRect(-a / 2, -b / 2, a, b); g.strokeRect(-a / 2, -b / 2, a, b); g.restore(); };
  const dot = (it, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(X(it.x), Y(it.z), Math.max(0.8, r * k * it.scale), 0, 7); g.fill(); };
  const decor = [...getDecor(zoneId)].sort((a, b) => b.z - a.z), trees = decor.filter((o) => PROPS[o.prop].tree);
  for (const it of trees) { g.fillStyle = 'rgba(6,10,12,.42)'; g.beginPath(); g.arc(X(it.x) + 1.6, Y(it.z) + 2, (PROPS[it.prop].tree === 3 ? 3.6 : 2.2) * k * it.scale, 0, 7); g.fill(); }
  for (const it of trees) { const t = PROPS[it.prop].tree; if (t === 1) { const r = 1.7 * k * it.scale; g.strokeStyle = 'rgba(150,140,140,.5)'; g.lineWidth = 0.9; g.beginPath(); for (let i = 0; i < 3; i++) { const a = it.rot + i * 1.05; g.moveTo(X(it.x) - Math.cos(a) * r, Y(it.z) - Math.sin(a) * r); g.lineTo(X(it.x) + Math.cos(a) * r, Y(it.z) + Math.sin(a) * r); } g.stroke(); } else { dot(it, t === 3 ? 3.4 : 2, t === 3 ? '#2e4634' : '#21382f'); dot({ ...it, x: it.x + 0.5, z: it.z + 0.6 }, t === 3 ? 1.9 : 1.05, t === 3 ? '#456048' : '#355145'); } }
  for (const it of decor) switch (it.prop) {
    case 'wall_segment': rect(it, 8, 2.6, '#8b8a90', '#17151a'); break;
    case 'gate_arch': rect(it, 17, 3.4, '#a59a86', '#17151a'); break;
    case 'house_a': case 'house_b': rect(it, 7, 6, '#5d4238', '#17110f'); rect(it, 7, 0.8, '#8a6a55', 'rgba(0,0,0,0)'); break;
    case 'house_tall': rect(it, 6, 6, '#6b4a3c', '#17110f'); rect(it, 6, 0.8, '#97755c', 'rgba(0,0,0,0)'); break;
    case 'forge': rect(it, 8, 6, '#8a3f22', '#1b0f0b'); break;
    case 'apothecary': rect(it, 6, 5, '#3c6a72', '#0f1a1c'); break;
    case 'market_stall': rect(it, 3.4, 2.2, '#8c3a38', '#1c0f0f'); break;
    case 'crypt': rect(it, 5, 6, '#8d95a6', '#14161c'); break;
    case 'tent': rect(it, 3.6, 4, '#8a6b4a', '#1c140d'); break;
    case 'ruin_wall': rect(it, 6, 1, '#858b98', '#14161c'); break;
    case 'ruin_arch': rect(it, 6.4, 1.2, '#858b98', '#14161c'); break;
    case 'root_arch': rect(it, 8, 1.2, '#4a3a38', '#120d0d'); break;
    case 'gravestone_a': case 'gravestone_b': case 'gravestone_c': case 'grave_cross': rect(it, 1.4, 0.7, '#a2a9b8', 'rgba(16,18,24,.8)'); break;
    case 'rock_b': case 'rock_c': case 'rock_spire': dot(it, PROPS[it.prop].dim[0] * 0.5, '#6e757c'); break;
    case 'root_spike': dot(it, 1.1, '#2c1a1c'); break;
    case 'lamp_post': case 'lantern_post': { const u = X(it.x), v = Y(it.z), r = 5 * k + 2, q = g.createRadialGradient(u, v, 0, u, v, r); q.addColorStop(0, 'rgba(255,190,100,.85)'); q.addColorStop(0.25, 'rgba(255,160,70,.35)'); q.addColorStop(1, 'rgba(255,140,50,0)'); g.fillStyle = q; g.fillRect(u - r, v - r, r * 2, r * 2); break; }
    case 'mushroom_glow_b': dot(it, 0.9, 'rgba(90,230,210,.8)'); break;
    default: break;
  }
  for (const it of decor) if (it.prop === 'wall_tower') { dot(it, 4.2, '#17151a'); dot(it, 3.7, '#9a99a0'); dot(it, 1.9, '#5b5a62'); }
  const glow = (x, z, r, c) => { const u = X(x), v = Y(z), R = r * k, q = g.createRadialGradient(u, v, 0, u, v, R); q.addColorStop(0, c + 'e0'); q.addColorStop(0.3, c + '70'); q.addColorStop(1, c + '00'); g.fillStyle = q; g.fillRect(u - R, v - R, R * 2, R * 2); };
  if (hub) { glow(0, 0, 17, '#ff9a40'); glow(-29, 6, 8, '#ff6a20'); }
  else { glow(9.6, -142, 13, '#ff9a40'); for (const w of WATER.bosque) glow(w.x, w.z, w.r * 0.8, '#1fb8b0'); glow(0, 150, 34, '#c02a1c'); }
  for (const p of Z.portals) { glow(p.x, p.z, hub ? 7 : 12, '#48e0ee'); g.strokeStyle = '#bff8ff'; g.lineWidth = 2; g.beginPath(); g.arc(X(p.x), Y(p.z), 3.2 * k + 1, 0, 7); g.stroke(); }
  // moldura: papel queimado nas bordas
  const e = g.createRadialGradient(N / 2, N / 2, N * 0.36, N / 2, N / 2, N * 0.74); e.addColorStop(0, 'rgba(9,8,12,0)'); e.addColorStop(0.55, 'rgba(9,8,12,.35)'); e.addColorStop(1, 'rgba(7,6,10,.97)'); g.fillStyle = e; g.fillRect(0, 0, N, N);
  g.strokeStyle = 'rgba(190,160,110,.28)'; g.lineWidth = 1.5; g.strokeRect(5, 5, N - 10, N - 10); g.strokeStyle = 'rgba(190,160,110,.14)'; g.strokeRect(9.5, 9.5, N - 19, N - 19);
  cache.set(zoneId, cv); return cv;
}
