// Minimapa/mapa da zona: visto de cima, 512 px, norte (+Z) para cima. Carta negra riscada a ouro e sangue.
// Olhando de cima com +Z para cima, +X fica à ESQUERDA (sistema destro do three): assim o que está à direita do
// jogador que anda para o norte também está à direita no mapa. Sempre converta com worldToMap().
import { ZONES } from '../../shared/data/zones.js';
import { heightAt, WATER } from '../../shared/terrain.js';
import { PROPS, getDecor } from '../../shared/data/decor.js';
import { flowerDensity } from './flowers.js';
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
    let r = 62 * l, gg = 52 * l, b = 54 * l;
    const fl = flowerDensity(zoneId, x, z) * (0.6 + paper * 3); r += (128 - r) * fl * 0.62; gg += (12 - gg) * fl * 0.62; b += (16 - b) * fl * 0.62; // tapetes de lírio
    if (!hub) { const a = clamp((44 - Math.hypot(x, z - 150)) / 14, 0, 1); r += (74 * l + 14 - r) * a; gg += (16 * l - gg) * a; b += (18 * l - b) * a; }
    for (const w of WATER[zoneId]) if (Math.hypot(x - w.x, z - w.z) < w.r + 12) { const q = clamp((w.y - h + 0.03) * 9, 0, 1); r += (112 + paper * 120 - r) * q; gg += (10 - gg) * q; b += (16 - b) * q; }
    { const q = clamp((-9 - h) / 16, 0, 1); r += (7 - r) * q; gg += (4 - gg) * q; b += (6 - b) * q; const e = Math.exp(-Math.abs(h + 10) * 0.9); r += 96 * e; gg += 62 * e; b += 24 * e; } // o abismo, com a beira riscada a ouro
    const i = (v * N + u) * 4; d[i] = r; d[i + 1] = gg; d[i + 2] = b; d[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  g.lineCap = g.lineJoin = 'round';
  // estradas: contorno escuro + leito claro tracejado de pedra
  const road = (w, c) => { g.strokeStyle = c; g.lineWidth = w * k; for (const r of Z.roads) { g.beginPath(); r.forEach((p, i) => (i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])))); g.stroke(); } };
  road(hub ? 6 : 8, 'rgba(4,2,3,.7)'); road(hub ? 4.6 : 5.2, '#9c7434'); road(hub ? 3.6 : 3.4, hub ? '#2a2326' : '#6e5f50');
  const sun = (cx, cz, R, c) => { const u = X(cx), v = Y(cz); g.fillStyle = '#080507'; g.beginPath(); g.arc(u, v, R * k, 0, 7); g.fill(); g.strokeStyle = c; g.lineWidth = 1.6; g.stroke(); g.fillStyle = c; for (let i = 0; i < 16; i++) { const a = i * 0.3927, r0 = R * 0.5 * k, r1 = R * (i % 2 ? 0.76 : 0.93) * k, w = 0.075; g.beginPath(); g.moveTo(u + Math.cos(a - w) * r0, v + Math.sin(a - w) * r0); g.lineTo(u + Math.cos(a) * r1, v + Math.sin(a) * r1); g.lineTo(u + Math.cos(a + w) * r0, v + Math.sin(a + w) * r0); g.fill(); } g.beginPath(); g.arc(u, v, R * 0.46 * k, 0, 7); g.stroke(); };
  if (hub) sun(0, 0, 14, '#d9a850'); else sun(0, 150, 27, '#c8862e');
  // decoração
  const rect = (it, w, h, fill, line) => { g.save(); g.translate(X(it.x), Y(it.z)); g.rotate(-it.rot + Math.PI); g.fillStyle = fill; g.strokeStyle = line; g.lineWidth = 1.2; const a = w * it.scale * (it.sx || 1) * k, b = h * it.scale * k; g.fillRect(-a / 2, -b / 2, a, b); g.strokeRect(-a / 2, -b / 2, a, b); g.restore(); };
  const dot = (it, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(X(it.x), Y(it.z), Math.max(0.8, r * k * it.scale), 0, 7); g.fill(); };
  const decor = [...getDecor(zoneId)].sort((a, b) => b.z - a.z), trees = decor.filter((o) => PROPS[o.prop].tree);
  for (const it of trees) { g.fillStyle = 'rgba(6,10,12,.42)'; g.beginPath(); g.arc(X(it.x) + 1.6, Y(it.z) + 2, (PROPS[it.prop].tree === 3 ? 3.6 : 2.2) * k * it.scale, 0, 7); g.fill(); }
  for (const it of trees) { const t = PROPS[it.prop].tree; if (t === 1) { const r = 1.7 * k * it.scale; g.strokeStyle = 'rgba(196,184,164,.5)'; g.lineWidth = 0.9; g.beginPath(); for (let i = 0; i < 3; i++) { const a = it.rot + i * 1.05; g.moveTo(X(it.x) - Math.cos(a) * r, Y(it.z) - Math.sin(a) * r); g.lineTo(X(it.x) + Math.cos(a) * r, Y(it.z) + Math.sin(a) * r); } g.stroke(); } else { dot(it, t === 3 ? 3.4 : 2, t === 3 ? '#2a1f20' : '#120e11'); dot({ ...it, x: it.x + 0.5, z: it.z + 0.6 }, t === 3 ? 1.9 : 1.05, t === 3 ? '#54403a' : '#2b2428'); } }
  const G0 = '#e0b45c', G1 = '#8a6630';
  const hand = (it, r, c) => { const u = X(it.x), v = Y(it.z), R = r * k * it.scale * 0.7; g.save(); g.translate(u, v); g.rotate(-it.rot); g.fillStyle = c; g.strokeStyle = '#0c0709'; g.lineWidth = 1; g.beginPath(); g.ellipse(0, 0, R * 0.55, R * 0.45, 0, 0, 7); g.fill(); g.stroke(); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * 0.42; g.beginPath(); g.ellipse(Math.cos(a) * R * 0.85, Math.sin(a) * R * 0.85, R * 0.42, R * 0.11, a, 0, 7); g.fill(); g.stroke(); } g.restore(); };
  for (const it of decor) switch (it.prop) {
    case 'wall_segment': rect(it, 8, 2.4, '#1a1518', G1); break;
    case 'gate_arch': rect(it, 17, 3.4, '#2a2124', G0); break;
    case 'house_a': case 'house_b': case 'house_tall': case 'market_stall': case 'tent': { const h = it.prop[0] === 'h'; rect(it, h ? 6.4 : 3.4, h ? 6 : 3, h ? '#171216' : '#4a1216', G1); if (h) dot(it, 0.9, G0); break; }
    case 'forge': rect(it, 8, 6, '#3a1712', G0); break;
    case 'apothecary': rect(it, 6, 5, '#5a0f14', G0); break;
    case 'crypt': rect(it, 5, 6, '#cfc3ae', '#120c0e'); break;
    case 'ruin_wall': rect(it, 6, 1, '#8d8274', '#120c0e'); break;
    case 'ruin_arch': rect(it, 6.4, 1.2, '#a89a86', '#120c0e'); break;
    case 'root_arch': rect(it, 8, 1.2, '#4a3a38', '#120d0d'); break;
    case 'ribcage_giant': rect(it, 10, 7, 'rgba(0,0,0,0)', '#cdbfa8'); rect(it, 0.6, 8, '#cdbfa8', '#120c0e'); break;
    case 'gravestone_a': case 'gravestone_b': case 'gravestone_c': case 'grave_cross': rect(it, 1.4, 0.7, '#a59a88', 'rgba(12,8,10,.8)'); break;
    case 'rock_b': case 'rock_c': case 'rock_spire': dot(it, PROPS[it.prop].dim[0] * 0.45, '#3a3336'); break;
    case 'root_spike': dot(it, 1.1, '#7a6a5a'); break;
    case 'spire_black': if (Math.abs(it.x) < S / 2 && Math.abs(it.z) < S / 2) { dot(it, 3, '#0c090b'); rect(it, 3, 3, '#1c1619', G1); } break;
    case 'door_lone': case 'mirror_tall': if (!it.y) rect(it, 2.6, 0.9, G0, '#120c0e'); break;
    case 'eye_obelisk': case 'monolith_gold': dot(it, 1.1, G1); break;
    case 'hand_colossal': hand(it, 3.4, '#8f8272'); break;
    case 'face_buried': dot(it, 4.4, '#120c0e'); dot(it, 3.8, '#b8ab98'); dot({ ...it, x: it.x + Math.sin(it.rot + 0.5) * 2.4, z: it.z + Math.cos(it.rot + 0.5) * 2.4 }, 0.9, '#ffc860'); break;
    case 'candle_field': case 'lamp_post': case 'lantern_post': { const u = X(it.x), v = Y(it.z), r = (hub ? 2.6 : 5) * k + 2, q = g.createRadialGradient(u, v, 0, u, v, r); q.addColorStop(0, 'rgba(255,206,120,.8)'); q.addColorStop(0.25, 'rgba(230,160,60,.3)'); q.addColorStop(1, 'rgba(200,120,30,0)'); g.fillStyle = q; g.fillRect(u - r, v - r, r * 2, r * 2); break; }
    default: break;
  }
  for (const it of decor) if (it.prop === 'wall_tower') { dot(it, 4.2, G1); dot(it, 3.7, '#151114'); dot(it, 1.5, G0); }
  const glow = (x, z, r, c) => { const u = X(x), v = Y(z), R = r * k, q = g.createRadialGradient(u, v, 0, u, v, R); q.addColorStop(0, c + 'e0'); q.addColorStop(0.3, c + '70'); q.addColorStop(1, c + '00'); g.fillStyle = q; g.fillRect(u - R, v - R, R * 2, R * 2); };
  if (hub) { glow(0, 0, 15, '#ffcf80'); glow(-29, 6, 7, '#ff8a30'); glow(29, -4.6, 6, '#d01c1c'); }
  else { glow(9.6, -142, 12, '#ffb850'); glow(0, 150, 30, '#d02018'); }
  for (const p of Z.portals) { const u = X(p.x), v = Y(p.z), R = 3.2 * k + 2; glow(p.x, p.z, hub ? 8 : 13, '#ffb850'); g.fillStyle = '#050304'; g.beginPath(); g.arc(u, v, R, 0, 7); g.fill(); g.strokeStyle = '#ffdc90'; g.lineWidth = 2.2; g.stroke(); }
  // moldura: papel queimado nas bordas
  const e = g.createRadialGradient(N / 2, N / 2, N * 0.36, N / 2, N / 2, N * 0.74); e.addColorStop(0, 'rgba(8,4,6,0)'); e.addColorStop(0.55, 'rgba(8,4,6,.3)'); e.addColorStop(1, 'rgba(5,2,4,.97)'); g.fillStyle = e; g.fillRect(0, 0, N, N);
  g.strokeStyle = 'rgba(214,166,84,.5)'; g.lineWidth = 1.5; g.strokeRect(5, 5, N - 10, N - 10); g.strokeStyle = 'rgba(214,166,84,.2)'; g.strokeRect(9.5, 9.5, N - 19, N - 19);
  cache.set(zoneId, cv); return cv;
}
