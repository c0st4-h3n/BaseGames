// Decoração visual das zonas + colisores sólidos. Puro e determinístico (sem THREE/DOM): a simulação importa.
// getDecor(zoneId)     -> [{prop, x, z, rot, scale, y?, lean?, leanDir?, sx?}]   (y = deslocamento vertical)
// getColliders(zoneId) -> [{x, z, r}]
import { ZONES } from './zones.js';
import { makeRng, fbm, valueNoise } from '../util.js';
import { roadDist, heightAt, WATER } from '../terrain.js';

/**
 * Metadados por prop.
 *  kit  'hub' | 'forest'
 *  dim  [larg, alt, prof] em metros (placeholder e raio de corte)
 *  col  colisores locais [[lx, lz, r], ...] (multiplicados pela escala)
 *  vis  distância máxima de desenho (m) em qualidade média
 *  lum  luzes falsas [{x,y,z, c:0xRRGGBB, r:alcance no chão, i:intensidade, h:tamanho do halo}]
 *  tall esmaece quando fica entre a câmera e o jogador
 *  sway balanço ao vento (0..1)
 */
const AMBER = 0xff9a3c, CYAN = 0x38e0e8, GREEN = 0x7dff6a, VIOLET = 0xb26bff, WINDOW = 0xffa94d;
const line = (half, step, r) => { const o = []; for (let v = -half; v <= half + 1e-6; v += step) o.push([v, 0, r]); return o; };
const box = (hx, hz, r) => { const o = []; const nx = Math.max(1, Math.round((hx * 2) / (r * 1.5))), nz = Math.max(1, Math.round((hz * 2) / (r * 1.5)));
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) if (i === 0 || j === 0 || i === nx || j === nz) o.push([-hx + r + ((hx - r) * 2 * i) / nx, -hz + r + ((hz - r) * 2 * j) / nz, r]);
  o.push([0, 0, Math.min(hx, hz)]); return o; };

export const PROPS = {
  // ---- kit_hub
  wall_segment: { kit: 'hub', dimmer: 0.85, dim: [8, 7, 2], col: line(3.4, 1.7, 1.25), vis: 170, tall: 1, tint: 0x4a4d5a },
  wall_tower: { kit: 'hub', dimmer: 0.85, dim: [7, 13, 7], col: [[0, 0, 3.6]], vis: 190, tall: 1, tint: 0x4a4d5a },
  gate_arch: { kit: 'hub', dimmer: 0.85, dim: [16, 11, 4], col: [[6.4, 0, 1.7], [-6.4, 0, 1.7], [7.8, 0, 1.7], [-7.8, 0, 1.7]], vis: 190, tall: 1, tint: 0x545666,
    lum: [{ x: 5.2, y: 3.4, z: 2.2, c: AMBER, r: 9, i: 1.1, h: 0 }, { x: -5.2, y: 3.4, z: 2.2, c: AMBER, r: 9, i: 1.1, h: 0 }, { x: 5.2, y: 3.4, z: -2.2, c: AMBER, r: 9, i: 1.1, h: 0 }, { x: -5.2, y: 3.4, z: -2.2, c: AMBER, r: 9, i: 1.1, h: 0 }] },
  house_a: { kit: 'hub', dimmer: 0.9, dim: [7, 8, 6], col: box(3.5, 3, 1.2), vis: 130, tall: 1, tint: 0x4b3f3a, lum: [{ x: 0, y: 2, z: 4, c: WINDOW, r: 7, i: 0.75, h: 0 }] },
  house_b: { kit: 'hub', dimmer: 0.9, dim: [7, 8, 6], col: box(3.5, 3, 1.2), vis: 130, tall: 1, tint: 0x46403f, lum: [{ x: 0, y: 2, z: 4, c: WINDOW, r: 7, i: 0.75, h: 0 }] },
  house_tall: { kit: 'hub', dimmer: 0.9, dim: [6, 12, 6], col: box(3, 3, 1.2), vis: 150, tall: 1, tint: 0x443c40, lum: [{ x: 0, y: 2.4, z: 4, c: WINDOW, r: 7.5, i: 0.8, h: 0 }] },
  forge: { kit: 'hub', dim: [8, 6, 6], col: box(3.8, 2.8, 1.2), vis: 120, tall: 1, tint: 0x4d4340, lum: [{ x: 0, y: 1.4, z: 2.2, c: 0xff6a1e, r: 11, i: 1.9, h: 3.2 }] },
  apothecary: { kit: 'hub', dim: [6, 5, 5], col: box(2.9, 2.4, 1.1), vis: 120, tall: 1, tint: 0x3f4450, lum: [{ x: 1.4, y: 1.5, z: 2.6, c: CYAN, r: 6.5, i: 0.8, h: 1.8 }, { x: -1.6, y: 1.6, z: 2.4, c: VIOLET, r: 6.5, i: 0.9, h: 1.8 }] },
  market_stall: { kit: 'hub', dim: [3.4, 3, 2.2], col: line(1.1, 1.1, 0.95), tall: 1, vis: 90, tint: 0x7a2f32 },
  shrine_brazier: { kit: 'hub', dim: [6.4, 2.6, 6.4], col: [[0, 0, 3.3]], vis: 150, tint: 0x5a5c68, lum: [{ x: 0, y: 3.4, z: 0, c: 0xff9440, r: 25, i: 1.75, h: 0 }] },
  statue_knight: { kit: 'hub', dimmer: 0.7, dim: [2, 5, 2], col: [[0, 0, 1.25]], vis: 110, tall: 1, tint: 0x6a6d78 },
  lamp_post: { kit: 'hub', dimmer: 0.62, dim: [0.6, 3.8, 0.6], col: [[0, 0, 0.32]], tall: 1, vis: 110, tint: 0x33343c, lum: [{ x: 0, y: 3.2, z: 0, c: AMBER, r: 9.5, i: 1.25, h: 1.9 }] },
  banner_pole: { kit: 'hub', dim: [1.4, 6, 0.4], col: [[0, 0, 0.3]], tall: 1, vis: 110, tint: 0x8a1f2a, sway: 0.4 },
  crate: { kit: 'hub', dim: [1, 1, 1], col: [[0, 0, 0.65]], vis: 55, tint: 0x5b4632 },
  barrel: { kit: 'hub', dim: [0.8, 1.1, 0.8], col: [[0, 0, 0.45]], vis: 55, tint: 0x553f2d },
  cart: { kit: 'hub', dim: [1.8, 1.6, 3.2], col: [[0, 0.9, 0.95], [0, -0.6, 0.95]], vis: 75, tint: 0x55432f },
  well: { kit: 'hub', dim: [2.4, 3, 2.4], col: [[0, 0, 1.3]], vis: 90, tint: 0x5c606c },
  bench: { kit: 'hub', dimmer: 0.8, dim: [2, 0.6, 0.6], col: line(0.6, 0.6, 0.4), vis: 50, tint: 0x4d3b2b },
  weapon_rack: { kit: 'hub', dim: [2.2, 1.7, 0.6], col: line(0.7, 0.7, 0.42), vis: 60, tint: 0x5c4a3c },
  hay_bale: { kit: 'hub', dim: [1.4, 1, 1], col: [[0, 0, 0.72]], vis: 60, tint: 0x8f7a42 },
  fence_iron: { kit: 'hub', dimmer: 0.7, dim: [4, 1.6, 0.2], col: line(1.8, 0.6, 0.28), vis: 70, tint: 0x2b2c34 },
  portal_arch: { kit: 'hub', dim: [5, 5, 1.2], col: [[2.25, 0, 0.75], [-2.25, 0, 0.75]], vis: 170, tall: 1, tint: 0x586070, lum: [{ x: 0, y: 2.3, z: 1.2, c: CYAN, r: 12, i: 1.5, h: 0 }] },
  flagstone: { kit: 'hub', dimmer: 0.42, dim: [3.6, 0.06, 3.6], col: [], vis: 60, tint: 0x565a66 },
  // ---- kit_forest
  tree_dead_a: { kit: 'forest', dimmer: 0.75, dim: [4, 8, 4], col: [[0, 0, 0.62]], vis: 125, tall: 1, tint: 0x2a2730, sway: 0.5, tree: 1 },
  tree_dead_b: { kit: 'forest', dimmer: 0.75, dim: [4, 9, 4], col: [[0, 0, 0.62]], vis: 125, tall: 1, tint: 0x292630, sway: 0.5, tree: 1 },
  tree_dead_c: { kit: 'forest', dimmer: 0.75, dim: [4, 7, 4], col: [[0, 0, 0.62]], vis: 125, tall: 1, tint: 0x2c2a33, sway: 0.5, tree: 1 },
  tree_pine_a: { kit: 'forest', dimmer: 0.55, dim: [4.5, 10, 4.5], col: [[0, 0, 0.6]], vis: 130, tall: 1, tint: 0x1d3a35, sway: 1, tree: 2 },
  tree_pine_b: { kit: 'forest', dimmer: 0.55, dim: [5, 12.5, 5], col: [[0, 0, 0.65]], vis: 130, tall: 1, tint: 0x1a342f, sway: 1, tree: 2 },
  tree_twisted: { kit: 'forest', dimmer: 0.72, dim: [9, 13, 9], col: [[0, 0, 1.35]], vis: 135, tall: 1, tint: 0x24332c, sway: 0.7, tree: 3 },
  tree_stump: { kit: 'forest', dimmer: 0.8, dim: [1.4, 0.9, 1.4], col: [[0, 0, 0.62]], vis: 60, tint: 0x3a322d },
  log_fallen: { kit: 'forest', dimmer: 0.75, dim: [5, 0.9, 0.9], col: line(2, 0.8, 0.5), vis: 65, tint: 0x332c29 },
  rock_a: { kit: 'forest', dimmer: 0.75, dim: [1.4, 1, 1.3], col: [[0, 0, 0.7]], vis: 65, tint: 0x4a525a },
  rock_b: { kit: 'forest', dimmer: 0.75, dim: [2.4, 1.7, 2.1], col: [[0, 0, 1.15]], vis: 85, tint: 0x465058 },
  rock_c: { kit: 'forest', dimmer: 0.75, dim: [3.6, 2.9, 3.2], col: [[0, 0, 1.65]], vis: 110, tint: 0x434d54 },
  rock_spire: { kit: 'forest', dimmer: 0.75, dim: [2.4, 5, 2.4], col: [[0, 0, 1.15]], vis: 120, tall: 1, tint: 0x414a55 },
  bush_a: { kit: 'forest', dimmer: 0.65, dim: [1.6, 1.1, 1.6], col: [], vis: 55, tint: 0x24402f, sway: 1.4 },
  bush_b: { kit: 'forest', dimmer: 0.65, dim: [1.8, 1.3, 1.8], col: [], vis: 55, tint: 0x2a3d33, sway: 1.4 },
  fern: { kit: 'forest', dimmer: 0.55, dim: [1.2, 0.7, 1.2], col: [], vis: 42, tint: 0x2c5a3c, sway: 1.8 },
  reed: { kit: 'forest', dim: [0.7, 1.7, 0.7], col: [], vis: 55, tint: 0x4d5f3a, sway: 3 },
  mushroom_glow_a: { kit: 'forest', dim: [1.2, 1.3, 1], col: [], vis: 70, tint: 0x9fd8cf, lum: [{ x: 0, y: 0.6, z: 0, c: CYAN, r: 4.2, i: 0.75, h: 1.2 }] },
  mushroom_glow_b: { kit: 'forest', dim: [0.9, 0.6, 0.7], col: [], vis: 75, tint: 0x9fd8cf, lum: [{ x: 0, y: 0.85, z: 0, c: 0x3fe6c4, r: 5.4, i: 0.85, h: 1.6 }] },
  root_arch: { kit: 'forest', dimmer: 0.7, dim: [8, 5, 1.6], col: [[3.95, 0, 0.85], [-3.95, 0, 0.85]], vis: 115, tall: 1, tint: 0x2f2a2e },
  gravestone_a: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x5a616b },
  gravestone_b: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x555d68 },
  gravestone_c: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x5f6570 },
  grave_cross: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.6, 0.3], col: [[0, 0, 0.36]], vis: 70, tint: 0x565c66 },
  crypt: { kit: 'forest', dim: [5, 5, 6], col: box(2.6, 3.1, 1.1), vis: 125, tall: 1, tint: 0x4d5461, lum: [{ x: 0, y: 1.4, z: 3.8, c: CYAN, r: 9, i: 1.3, h: 2.2 }] },
  ruin_pillar: { kit: 'forest', dim: [1.2, 5, 1.2], col: [[0, 0, 0.75]], vis: 110, tall: 1, tint: 0x565d69 },
  ruin_pillar_broken: { kit: 'forest', dim: [1.2, 2.4, 1.2], col: [[0, 0, 0.75]], vis: 85, tint: 0x565d69 },
  ruin_arch: { kit: 'forest', dim: [6, 5.5, 1.2], col: [[2.1, 0, 0.72], [-2.1, 0, 0.72]], vis: 120, tall: 1, tint: 0x565d69 },
  ruin_wall: { kit: 'forest', dim: [6, 2.6, 0.8], col: line(2.6, 0.87, 0.62), vis: 95, tint: 0x525966 },
  fence_broken: { kit: 'forest', dim: [4, 1.2, 0.2], col: line(1.7, 0.57, 0.26), vis: 65, tint: 0x3a3230 },
  web_cluster: { kit: 'forest', dimmer: 0.95, dim: [4, 3.4, 2], col: [], vis: 85, tint: 0xb9c2c9, sway: 0.4 },
  cocoon: { kit: 'forest', dim: [0.8, 1.7, 0.8], col: [[0, 0, 0.45]], vis: 65, tint: 0xb6b3a6 },
  bone_pile: { kit: 'forest', dimmer: 0.8, dim: [1.3, 0.5, 1.3], col: [], vis: 50, tint: 0xb8b09a },
  lantern_post: { kit: 'forest', dim: [0.9, 3, 0.6], col: [[0, 0, 0.3]], tall: 1, vis: 115, tint: 0x3b312b, lum: [{ x: 0.5, y: 2.3, z: 0, c: AMBER, r: 9.5, i: 1.35, h: 1.9 }] },
  tent: { kit: 'forest', dim: [3.6, 2.6, 4], col: [[0, 0.8, 1.5], [0, -0.8, 1.5]], vis: 95, tint: 0x5c4a3c },
  campfire: { kit: 'forest', dim: [1.6, 0.5, 1.6], col: [[0, 0, 0.8]], vis: 95, tint: 0x4d4038, lum: [{ x: 0, y: 0.9, z: 0, c: 0xff8a34, r: 13, i: 2, h: 0 }] },
  signpost: { kit: 'forest', dim: [1.1, 2.4, 0.3], col: [[0, 0, 0.28]], vis: 70, tint: 0x54432f },
  throne_roots: { kit: 'forest', dimmer: 0.8, dim: [15.4, 15, 7], col: [[0, 0, 3.1], [3.6, 0.4, 2.2], [-3.6, 0.4, 2.2], [6.2, 0.8, 1.5], [-6.2, 0.8, 1.5]], vis: 200, tint: 0x2a2429 },
  root_spike: { kit: 'forest', dimmer: 0.7, dim: [1.7, 6, 1.7], col: [[0, 0, 0.95]], vis: 120, tall: 1, tint: 0x2d262b },
};

const PI = Math.PI;
/** yaw que aponta o braço da lanterna (+X local) de (x,z) para (tx,tz) */
const hang = (x, z, tx, tz) => Math.atan2(z - tz, tx - x);

/** o ponto (com raio r) está livre de estradas, NPCs, portais, chegada e centros de jogabilidade? */
function makeFree(zoneId) {
  const Z = ZONES[zoneId], pts = [];
  for (const n of Z.npcs) pts.push([n.x, n.z, 2.2]);
  for (const p of Z.portals) pts.push([p.x, p.z, p.r + 1.5]);
  for (const o of Object.values(ZONES)) for (const p of o.portals) if (p.to === zoneId) pts.push([p.tx, p.tz, 5]);
  pts.push([Z.spawn.x, Z.spawn.z, 4]);
  for (const s of Z.spawns) { if (s.fixed) for (const f of s.fixed) pts.push([f[0], f[1], 2.6]); else pts.push([s.x, s.z, s.monster === 'treant' ? 6.5 : 3]); }
  return (x, z, r, road = 3.1) => {
    for (const p of pts) if ((x - p[0]) ** 2 + (z - p[1]) ** 2 < (p[2] + r) ** 2) return false;
    return roadDist(zoneId, x, z) > road + r;
  };
}

/** lanternas ao longo de uma polilinha, alternando os lados */
function alongRoad(road, step, start, fn) {
  let acc = start, side = 1;
  for (let i = 1; i < road.length; i++) {
    const [ax, az] = road[i - 1], [bx, bz] = road[i], len = Math.hypot(bx - ax, bz - az), dx = (bx - ax) / len, dz = (bz - az) / len;
    while (acc < len) { fn(ax + dx * acc, az + dz * acc, dx, dz, side); side = -side; acc += step; }
    acc -= len;
  }
}

function buildBastion() {
  const out = [], rng = makeRng(4242), free = makeFree('bastiao');
  const add = (prop, x, z, rot = 0, scale = 1, extra) => { out.push({ prop, x, z, rot, scale, ...extra }); };
  const R = 46;
  // Muralha: portão ao norte e 7 torres, 4 panos de muro entre elas
  add('gate_arch', 0, 46, 0);
  const g = Math.asin(8.6 / R), secs = 8, arc = (2 * PI - 2 * g) / secs;
  for (let s = 0; s < secs; s++) {
    const a0 = g + s * arc;
    if (s > 0) add('wall_tower', Math.sin(a0) * R, Math.cos(a0) * R, a0 + PI, 1);
    const pad0 = s ? 2.9 / R : 0, pad1 = s < secs - 1 ? 2.9 / R : 0, span = arc - pad0 - pad1, n = 4;
    for (let k = 0; k < n; k++) { const a = a0 + pad0 + (span * (k + 0.5)) / n; add('wall_segment', Math.sin(a) * R, Math.cos(a) * R, a, 1, { sx: (span * R) / n / 7.85 }); }
  }
  // Praça
  add('shrine_brazier', 0, 0, 0);
  for (let i = 0; i < 8; i++) { const a = (i + 0.5) * (PI / 4), x = Math.sin(a) * 15.5, z = Math.cos(a) * 15.5; if (free(x, z, 0.3, 2.6)) add('lamp_post', x, z, a + PI); }
  for (const [x, z] of [[-6, -20], [6, -20], [-5.2, 19.5], [5.2, 19.5]]) add('banner_pole', x, z, z > 0 ? PI : 0);
  add('statue_knight', -5.6, -29, 0.25); add('statue_knight', 5.6, -29, -0.25);
  for (const [a, r] of [[0.9, 11.5], [2.3, 11.5], [3.95, 11.5], [5.35, 11.5]]) if (free(Math.sin(a) * r, Math.cos(a) * r, 0.9, 2.4)) add('bench', Math.sin(a) * r, Math.cos(a) * r, a + PI);
  add('well', -14.5, -10.5, 0.4); add('barrel', -12.4, -12.2, 0.2); add('crate', -16.7, -12.1, 0.5, 0.9);
  // Forja (oeste)
  add('forge', -30.6, 6, PI / 2);
  add('weapon_rack', -26.2, 12.4, 2.5); add('barrel', -27.6, 0.4, 0.3); add('barrel', -28.5, 1, 1.3, 0.9); add('crate', -26.4, -0.4, 0.2);
  add('crate', -29.5, 12.7, 0.9, 1.1); add('crate', -30.8, 13.5, 0.2, 0.9); add('banner_pole', -23.4, 10.6, PI / 2); add('lamp_post', -20.8, 2.2, 1);
  add('cart', -20.5, 13.8, 0.5);
  // Botica (leste)
  add('apothecary', 30.2, -4.6, -PI / 2);
  add('barrel', 27, 0.4, 0); add('crate', 28.2, 1.1, 0.7, 0.85); add('barrel', 27.4, -9.3, 0.5); add('lamp_post', 21, -8.2, -1);
  add('banner_pole', 24.2, -9.4, -PI / 2); add('bench', 20.6, 1.8, 2.6);
  // Pátio de treino (nordeste)
  add('fence_iron', 33.6, 18, 1.2); add('fence_iron', 35.6, 22, 1.45); add('fence_iron', 35.2, 26.6, 1.95); add('fence_iron', 21.2, 32.4, 0.35); add('fence_iron', 25.2, 33.6, 0.18);
  add('weapon_rack', 20.3, 27.6, 1.7); add('weapon_rack', 29.6, 31.2, 3.5); add('hay_bale', 32.6, 29.2, 0.5); add('hay_bale', 31.4, 30.3, 1.1, 0.95); add('hay_bale', 28.6, 18.2, 0.1);
  add('banner_pole', 34.4, 14.8, -2); add('lamp_post', 21.4, 18, 0.5); add('lamp_post', 32.7, 25.6, 2);
  add('barrel', 19.6, 30, 0.3); add('crate', 33.9, 16.6, 0.9);
  // Mercado e Velho Corvo (sudoeste)
  add('market_stall', -12.2, -25.6, 0.45); add('market_stall', -18.5, -22.4, 0.95); add('crate', -15.4, -25.3, 0.3, 0.8); add('barrel', -14.8, -24.1, 0.1, 0.9);
  add('market_stall', 12.5, -21.5, -0.6); add('cart', 17.2, -18.4, -0.9); add('crate', 14.9, -23.4, 0.4); add('crate', 15.7, -22.2, 1, 0.8); add('barrel', 10.2, -23.6, 0);
  // Casas encostadas na muralha, tortas, viradas para a praça
  const houses = [
    ['house_tall', 0, -38.4, 0, 1.05], ['house_b', -10.5, -37.2, 0.12, 1], ['house_a', 10.6, -37, -0.16, 1.02],
    ['house_a', -21.5, -31.6, 0.62, 1], ['house_tall', -29.4, -24.4, 0.9, 0.95], ['house_b', -35.2, -14.8, 1.22, 1], ['house_a', -37.3, -5.2, 1.5, 0.95],
    ['house_b', 21.8, -31.2, -0.66, 1], ['house_a', 30.2, -23.6, -0.86, 1.04], ['house_tall', 36.4, -14.4, -1.25, 0.95],
    ['house_tall', 37.4, 6.6, -1.75, 0.95], ['house_b', -36.4, 16.4, 1.95, 1], ['house_a', -30.6, 25, 2.3, 1.02], ['house_tall', -22, 32.4, 2.5, 1], ['house_b', -12.6, 37, 2.85, 1],
    ['house_a', 13.2, 36.8, -2.8, 1],
  ];
  for (const [p, x, z, r, s] of houses) add(p, x, z, r, s);
  for (const [x, z, r] of [[-24.6, -17.6, 1], [24.4, -17, -1], [-26.4, 18.6, 2], [-8.6, 28.6, 2.6], [-4.4, 36.4, 1.57], [4.4, 36.4, -1.57], [4.4, 27.5, -1.57], [-4.2, -23, 1.57], [4.2, -23, -1.57], [14.5, 29.3, -2.5]]) if (free(x, z, 0.3, 2.6)) add('lamp_post', x, z, r);
  add('cart', -26.8, -14.8, 2.2); add('hay_bale', -29.6, -13, 0.3); add('hay_bale', -28.6, -11.8, 0.9, 0.9);
  add('crate', -14.8, 31.6, 0.3); add('crate', -16.1, 31.3, 0.9, 0.85); add('barrel', -15.2, 30.3, 0); add('barrel', 27.5, -18.6, 0); add('crate', 28.7, -18.9, 0.6, 0.9);
  add('bench', -17.4, 20.6, 2.4); add('bench', 17.4, -12.6, -0.95);
  add('barrel', 8.3, 41.6, 0); add('crate', 9.5, 41.9, 0.4); add('weapon_rack', -9.3, 41.8, PI);
  add('tree_dead_a', -20.2, -5, 0.4, 0.72); add('tree_dead_c', 18.5, 10.4, 2.4, 0.7);
  // Lajes soltas em volta da praça e nas ruas
  for (let i = 0; i < 0; i++) {
    const a = rng() * PI * 2, r = 16 + rng() * 7, x = Math.sin(a) * r, z = Math.cos(a) * r;
    if (free(x, z, 0.4, 0.2) && clearOf(out, x, z, 1.4)) add('flagstone', x, z, rng() * 6.28, 0.45 + rng() * 0.4, { y: -0.015 });
  }
  // Mato, samambaias e pedras encostados nas casas e na muralha
  for (let i = 0; i < 150; i++) {
    const a = rng() * PI * 2, r = 20 + Math.sqrt(rng()) * 23, x = Math.sin(a) * r, z = Math.cos(a) * r, t = rng();
    if (Math.hypot(x - 27, z - 25) < 8 || Math.abs(r - 27.2) < 2.6 || !free(x, z, 0.9, 2.6) || !clearOf(out, x, z, r > 32 ? 3.6 : 2.2)) continue;
    add(t < 0.42 ? 'fern' : t < 0.66 ? 'bush_a' : t < 0.84 ? 'bush_b' : 'rock_a', x, z, rng() * 6.28, 0.6 + rng() * 0.45, { solid: 0 });
  }
  // Fora do portão: estrada iluminada até o arco
  for (const z of [52, 59.5, 67]) { add('lamp_post', -4.3, z, 0); add('lamp_post', 4.3, z, PI); }
  add('banner_pole', -5.4, 55.5, 0); add('banner_pole', 5.4, 55.5, 0);
  add('statue_knight', -7.6, 71.5, 2.6, 0.95); add('statue_knight', 7.6, 71.5, -2.6, 0.95);
  add('portal_arch', 0, 74, 0, 1.12);
  add('ruin_pillar_broken', -9.6, 63, 0.3); add('ruin_pillar', 10, 61, 0.1); add('ruin_wall', -13.4, 67, 1.1); add('signpost', 6.4, 63.4, -1.9);
  for (const o of out) if (o.prop === 'lamp_post' && o.z < 50) o.rot = hang(o.x, o.z, Math.abs(o.x) < 5 ? 0 : o.x * 0.4, Math.abs(o.x) < 5 ? o.z : o.z * 0.4); // braços voltados para a rua
  // Escuridão ao redor: pinheiros, árvores mortas, pedras
  const S = 5.4;
  for (let gx = -126; gx < 126; gx += S) for (let gz = -126; gz < 126; gz += S) {
    const x = gx + rng() * S, z = gz + rng() * S, k = rng(), t = rng(), sc = 0.8 + rng() * 0.55, rot = rng() * 6.28, d = Math.hypot(x, z);
    if (d < 53.5) continue;
    const dens = 0.42 + 0.4 * fbm(x / 22, z / 22, 3, 2) + (Math.max(Math.abs(x), Math.abs(z)) > 80 ? 0.15 : 0);
    if (k > dens) { if (t < 0.12 && free(x, z, 2, 3.5) && Math.abs(x) > 6) add(t < 0.04 ? 'rock_c' : t < 0.08 ? 'rock_b' : 'bush_b', x, z, rot, sc); continue; }
    if (!free(x, z, 1.2, 4.6) || !clearOf(out, x, z, 2.6, 60)) continue;
    if (Math.abs(x) < 13 && z > 48 && z < 82) continue;
    add(t < 0.36 ? 'tree_pine_a' : t < 0.72 ? 'tree_pine_b' : t < 0.82 ? 'tree_twisted' : t < 0.91 ? 'tree_dead_a' : 'tree_dead_b', x, z, rot, sc);
  }
  return out;
}

/** nenhum item (nos últimos `last`) a menos de d metros */
function clearOf(list, x, z, d, last = 1e9) {
  for (let i = list.length - 1, n = Math.max(0, list.length - last); i >= n; i--) { const o = list[i], dx = o.x - x, dz = o.z - z; if (dx * dx + dz * dz < d * d) return false; }
  return true;
}

function buildForest() {
  const out = [], rng = makeRng(77123), Z = ZONES.bosque, free0 = makeFree('bosque');
  // grade espacial para afastamento entre objetos (rápido com milhares de itens)
  const cells = new Map(), key = (x, z) => ((x + 256) >> 3) * 1024 + ((z + 256) >> 3);
  const add = (prop, x, z, rot = 0, scale = 1, extra) => {
    const it = { prop, x, z, rot, scale, ...extra }; out.push(it);
    const cols = PROPS[prop].col; let rad = 0; for (const c of cols) rad = Math.max(rad, Math.hypot(c[0], c[1]) + c[2]);
    const k = key(x, z); let l = cells.get(k); if (!l) cells.set(k, l = []); l.push([x, z, rad * scale]);
  };
  const near = (x, z, r) => { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const l = cells.get(key(x + i * 8, z + j * 8)); if (l) for (const o of l) if ((o[0] - x) ** 2 + (o[1] - z) ** 2 < (o[2] + r) ** 2) return true; } return false; };
  const free = (x, z, r, road) => free0(x, z, r, road) && !near(x, z, r);
  const D = (cx, cz, x, z) => Math.hypot(x - cx, z - cz);

  // ---- Acampamento da Batedora
  add('portal_arch', 0, -170, 0, 1.12);
  add('campfire', 9.6, -142.2, 0.4, 1.1);
  add('tent', 14.4, -145.4, -1.25, 1.1); add('tent', 12.6, -136.4, -2.5, 1.0);
  add('log_fallen', 6.9, -139.6, 0.75, 0.55); add('tree_stump', 11.9, -140.3, 0.4, 0.75);
  add('crate', 13.4, -149.2, 0.4); add('crate', 14.6, -150, 1.1, 0.85); add('barrel', 12.2, -150.4, 0); add('weapon_rack', 10, -150.8, 0.15);
  add('lantern_post', 3.9, -152, -0.3); add('lantern_post', -3.9, -160.5, PI); add('lantern_post', 4, -165, 0); add('lantern_post', 16.2, -141, 2.3);
  for (const o of out) if (o.prop === 'lantern_post') o.rot = hang(o.x, o.z, o.x > 10 ? 9 : 0, o.x > 10 ? -145 : o.z);
  add('banner_pole', 4.6, -145.6, PI * 0.9); add('signpost', -4.2, -141, 0.6);
  add('ruin_pillar', -6.8, -168.5, 0.2); add('ruin_pillar_broken', 6.8, -168.8, 1); add('ruin_pillar_broken', -8.6, -162, 0.4, 0.9); add('ruin_wall', 9.6, -161.5, 1.4);
  add('cart', -8.4, -148.6, 0.7); add('hay_bale', -10, -145.8, 0.4); add('rock_c', -14.5, -153, 1.2); add('rock_spire', -13, -157.6, 0.5, 0.9);

  // ---- Lanternas guiando pelas estradas
  Z.roads.forEach((road, ri) => alongRoad(road, 15.5, ri ? 13 : 40, (x, z, dx, dz, side) => {
    if (z > 122 || D(96, 104, x, z) < 14) return;
    const px = x + dz * side * 3.7, pz = z - dx * side * 3.7;
    if (free(px, pz, 0.3, 3.05)) add('lantern_post', px, pz, Math.atan2(-dx * side, -dz * side), 1, { lean: 0.06 * (rng() - 0.3), leanDir: rng() * 6.28, guide: 1 });
  }));
  for (const [x, z, r] of [[7.6, -63.5, 0.2], [-15.8, 23.6, 0.5], [-8.2, 73.6, -0.4]]) if (free(x, z, 0.3, 2.9)) add('signpost', x, z, r, 1.1);
  // Marcos: arcos de raiz sobre a estrada até a arena, colunas da via antiga
  const over = (prop, x, z, dx, dz, s) => add(prop, x, z, Math.atan2(dx, dz), s);
  over('root_arch', -4.6, 108, 8, 28, 1.25); over('root_arch', -1.4, 119, 8, 28, 1.35);
  over('root_arch', 0.4, -47.5, -10, 40, 1.25); over('root_arch', 28, -48, 40, 20, 1.2);
  over('ruin_arch', -25.8, 31.6, -14, 28, 1.72);
  for (let i = 0; i < 7; i++) { const t = i / 6, x = -20 + 8 * t, z = 26 + 42 * t; for (const s of [-1, 1]) { const px = x + s * 5.6, pz = z; if (D(-34, 48, px, pz) > 18 && rng() < 0.72 && free(px, pz, 0.8, 3.1)) add(rng() < 0.45 ? 'ruin_pillar' : 'ruin_pillar_broken', px, pz, rng() * 3, 0.95 + rng() * 0.2, { lean: rng() * 0.09, leanDir: rng() * 6.28 }); } }

  // ---- Clareira dos lobos: tocos, troncos, pedras, ossos
  for (const c of [[-38, -108, 27], [44, -92, 25]]) {
    for (let i = 0; i < 70; i++) {
      const a = rng() * 6.283, r = Math.sqrt(rng()) * c[2], x = c[0] + Math.cos(a) * r, z = c[1] + Math.sin(a) * r, t = rng(), rot = rng() * 6.28, s = 0.8 + rng() * 0.5;
      const p = t < 0.3 ? 'tree_stump' : t < 0.42 ? 'log_fallen' : t < 0.6 ? 'rock_a' : t < 0.68 ? 'rock_b' : t < 0.8 ? 'bone_pile' : 'fern';
      if (free(x, z, 1.3 + (p === 'log_fallen' ? 1.6 : 0), 3.4)) add(p, x, z, rot, s);
    }
    add('rock_c', c[0] + 5, c[1] + 9, rng() * 6, 1.15); add('rock_spire', c[0] + 7.6, c[1] + 11.4, rng() * 6, 0.85); add('rock_b', c[0] + 2.2, c[1] + 11, 1, 1.1); add('bone_pile', c[0] + 3.4, c[1] + 6, 1, 1.3);
  }

  // ---- Vale das Teias: teias, casulos, ossos
  const webAt = (x, z) => D(-5, -24, x, z) < 80 && D(0, -100, x, z) > 50 && D(-34, 48, x, z) > 36;
  for (let i = 0; i < 520; i++) {
    const a = rng() * 6.283, r = Math.sqrt(rng()) * 78, x = -5 + Math.cos(a) * r, z = -24 + Math.sin(a) * r, t = rng();
    const hot = D(-72, -30, x, z) < 34 || D(62, -18, x, z) < 30; if (!hot && rng() < 0.7) continue; if (!webAt(x, z)) continue;
    const p = t < 0.55 ? 'web_cluster' : t < 0.8 ? 'cocoon' : 'bone_pile';
    if (free(x, z, p === 'web_cluster' ? 1.8 : 0.7, 3)) add(p, x, z, rng() * 6.28, 0.85 + rng() * 0.6, p === 'cocoon' ? { lean: rng() * 0.25, leanDir: rng() * 6.28 } : undefined);
  }

  // ---- Cemitério: cripta ao fundo, fileiras tortas, cerca partida
  { const cx = -34, cz = 48, dx = -0.447, dz = 0.894, nx = -dz, nz = dx; // d = eixo da estrada; n = lateral
    add('crypt', cx + dx * 21, cz + dz * 21, Math.atan2(-dx, -dz), 1.25);
    add('tree_twisted', cx + dx * 18 + nx * 13, cz + dz * 18 + nz * 13, 1, 1.05); add('tree_dead_b', cx + dx * 20 - nx * 12, cz + dz * 20 - nz * 12, 2, 1.1);
    for (const s of [-1, 1]) { add('statue_knight', cx + dx * 13 + nx * s * 5.2, cz + dz * 13 + nz * s * 5.2, Math.atan2(-dx, -dz) - s * 0.3, 0.8); add('lantern_post', cx + dx * 6 + nx * s * 4.2, cz + dz * 6 + nz * s * 4.2, hang(cx + dx * 6 + nx * s * 4.2, cz + dz * 6 + nz * s * 4.2, cx + dx * 6, cz + dz * 6), 1); }
    for (let row = -5; row <= 4; row++) for (let col = -7; col <= 7; col++) {
      if (Math.abs(col) < 2) continue;
      const u = row * 3.9 + (rng() - 0.5) * 0.9, v = col * 2.75 + (rng() - 0.5) * 0.7, x = cx + dx * u + nx * v, z = cz + dz * u + nz * v;
      if (D(cx, cz, x, z) > 24 || rng() < 0.3 || !free(x, z, 0.6, 3)) continue;
      const t = rng(); add(t < 0.3 ? 'gravestone_a' : t < 0.55 ? 'gravestone_b' : t < 0.78 ? 'gravestone_c' : 'grave_cross', x, z, Math.atan2(-dx, -dz) + (rng() - 0.5) * 0.5, 0.95 + rng() * 0.4, { lean: rng() * 0.2, leanDir: rng() * 6.28 });
      if (rng() < 0.12) add('bone_pile', x + 1, z - 1.2, rng() * 6, 0.8);
    }
    for (let i = 0; i < 40; i++) { const a = (i / 40) * 6.283, x = cx + Math.sin(a) * 27, z = cz + Math.cos(a) * 27; if (rng() < 0.27 || !free(x, z, 1.6, 3.2)) continue; add('fence_broken', x, z, a, 1.04, { lean: rng() * 0.12, leanDir: rng() * 6.28 }); }
    for (const [a, r] of [[1.1, 24], [2.0, 25], [4.2, 23.5], [5.0, 25]]) { const x = cx + Math.sin(a) * r, z = cz + Math.cos(a) * r; if (free(x, z, 3, 3)) add('ruin_wall', x, z, a + 0.2, 1); }
  }
  // ruínas dos vigias (esqueletos b)
  for (const [p, x, z, r, s] of [['ruin_wall', 46, 71, 0.2, 1.1], ['ruin_wall', 58.5, 72, -0.35, 1.1], ['ruin_arch', 66, 65.5, 1.2, 1.1], ['ruin_pillar', 41, 66.5, 0, 1], ['ruin_pillar_broken', 63.5, 47, 0, 1], ['ruin_pillar', 57, 45.5, 0, 1.05], ['ruin_wall', 47, 44.6, 0.1, 1], ['ruin_pillar_broken', 40.5, 49, 0, 1.1], ['weapon_rack', 53, 69.4, PI, 1], ['bone_pile', 50.5, 50.5, 0, 1.2], ['bone_pile', 60, 63.5, 0, 1.1], ['gravestone_c', 44.6, 51.4, 0.4, 1.1], ['grave_cross', 47, 50.4, 0.3, 1.1]]) if (free(x, z, 0.8, 2.6)) add(p, x, z, r, s, { lean: 0.05, leanDir: r * 5 });

  // ---- Charco das Luzes e lagoa: juncos, cogumelos, árvores mortas
  for (const w of WATER.bosque) {
    for (let i = 0; i < 900; i++) {
      const a = rng() * 6.283, r = Math.sqrt(rng()) * (w.r + 3), x = w.x + Math.cos(a) * r, z = w.z + Math.sin(a) * r, h = heightAt('bosque', x, z) - w.y;
      const t = rng(), clump = valueNoise(x / 5, z / 5, 91);
      if (h > -0.38 && h < 0.35 && clump > 0.5 && t < 0.72) { if (free0(x, z, 0.3, 2.4)) add('reed', x, z, rng() * 6.28, 0.8 + rng() * 0.7); }
      else if (h > 0 && h < 1.2 && t > 0.8 && clump < 0.55) { if (free(x, z, 0.5, 2.6)) add(t > 0.92 ? 'mushroom_glow_b' : 'mushroom_glow_a', x, z, rng() * 6.28, 0.9 + rng() * 1.1); }
      else if (t < 0.035 && h < 0.8) { if (free(x, z, 3.2, 3.6)) add(rng() < 0.5 ? 'tree_dead_a' : 'tree_dead_c', x, z, rng() * 6.28, 0.8 + rng() * 0.4, { lean: rng() * 0.16, leanDir: rng() * 6.28 }); }
      else if (t < 0.055) { if (free(x, z, 1.6, 3.2)) add(rng() < 0.5 ? 'rock_a' : 'log_fallen', x, z, rng() * 6.28, 1); }
    }
  }
  // cogumelos gigantes: marcos do charco
  for (const [x, z, s] of [[107.5, 113, 3.3], [110.8, 110.4, 2.3], [84, 114.5, 2.9], [86.8, 117, 1.9], [103, 90, 2.6], [-108, 106, 3], [-105, 108.6, 2], [-88, 88, 2.4]]) if (free(x, z, 0.9, 2.6)) add('mushroom_glow_a', x, z, x, s * 0.95, { solid: 0.42 });

  // ---- Trono de Raízes: anel de espinhos, trono ao fundo
  { const cx = 0, cz = 150, n = 46;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 6.283, d = Math.abs(Math.atan2(Math.sin(a - PI), Math.cos(a - PI)));
      if (d < 0.2 || d > PI - 0.42) continue;
      const r = 30.6 + (rng() - 0.5) * 1.2; add('root_spike', cx + Math.sin(a) * r, cz + Math.cos(a) * r, a + PI + (rng() - 0.5) * 0.7, 0.85 + rng() * 0.5, { lean: 0.1 + rng() * 0.2, leanDir: a + PI });
      if (rng() < 0.75) { const r2 = r + 2.6 + rng() * 2.2, a2 = a + (rng() - 0.5) * 0.1; add('root_spike', cx + Math.sin(a2) * r2, cz + Math.cos(a2) * r2, rng() * 6, 1.05 + rng() * 0.55, { lean: 0.08 + rng() * 0.22, leanDir: a + PI + (rng() - 0.5) }); }
    }
    add('throne_roots', 0, 186.5, PI, 1.9);
    for (const s of [-1, 1]) { add('root_spike', s * 6.6, 119.6, s, 1.35, { lean: 0.22, leanDir: s > 0 ? -1.57 : 1.57 }); add('statue_knight', s * 7.4, 114.6, -s * 2.4 + 0, 0.9, { lean: 0.1, leanDir: s }); }
    for (let i = 0; i < 26; i++) { const a = rng() * 6.283, r = 21 + rng() * 7.5, x = Math.sin(a) * r, z = cz + Math.cos(a) * r; if (free(x, z, 0.8, 3)) add(rng() < 0.7 ? 'bone_pile' : 'grave_cross', x, z, rng() * 6, 0.9 + rng() * 0.5, { lean: rng() * 0.3, leanDir: rng() * 6, solid: 0 }); }
  }

  // ---- Floresta: árvores por sorteio em grade com densidade e espécies por região
  const S = 5.2, half = 212;
  for (let gx = -half; gx < half; gx += S) for (let gz = -half; gz < half; gz += S) {
    const x = gx + rng() * S, z = gz + rng() * S, k = rng(), t = rng(), rot = rng() * 6.28; let sc = 0.8 + rng() * 0.5;
    const e = Math.max(Math.abs(x), Math.abs(z)), rd = roadDist('bosque', x, z), nz = fbm(x / 24, z / 24, 13, 2);
    let dens = 0.3 + 0.75 * nz, mix = 'pine';
    if (rd < 13) dens += 0.12;
    const wolf = Math.min(D(-38, -108, x, z) / 27, D(44, -92, x, z) / 25);
    if (wolf < 1) dens = 0.05; else if (wolf < 1.25) dens += 0.2;
    if (webAt(x, z)) { mix = 'dead'; dens = 0.55 + 0.4 * nz; if (D(-72, -30, x, z) < 28 || D(62, -18, x, z) < 24) dens = 0.4; }
    if (D(-34, 48, x, z) < 30) continue; if (D(-34, 48, x, z) < 42) { dens += 0.2; mix = 'old'; }
    if (D(52, 58, x, z) < 20) dens = 0.06;
    if (D(96, 104, x, z) < 42 || D(-98, 98, x, z) < 33) continue;
    if (D(96, 104, x, z) < 56 || D(-98, 98, x, z) < 46) mix = 'old';
    const ar = D(0, 150, x, z); if (ar < 37.5 || (Math.abs(x) < 24 && z > 174)) continue; if (ar < 52) { mix = 'dead'; dens = 0.72; }
    if (D(4, -148, x, z) < 17) continue;
    if (e > 176) { dens = 0.85; if (mix === 'dead' && ar > 60) mix = 'pine'; sc *= 1.15; }
    if (k > dens) continue;
    let p;
    if (mix === 'pine') p = t < 0.42 ? 'tree_pine_a' : t < 0.78 ? 'tree_pine_b' : t < 0.87 ? 'tree_twisted' : t < 0.94 ? 'tree_dead_a' : 'tree_dead_c';
    else if (mix === 'dead') p = t < 0.3 ? 'tree_dead_a' : t < 0.58 ? 'tree_dead_b' : t < 0.84 ? 'tree_dead_c' : t < 0.93 ? 'tree_twisted' : 'tree_pine_b';
    else p = t < 0.3 ? 'tree_twisted' : t < 0.55 ? 'tree_dead_b' : t < 0.8 ? 'tree_pine_a' : 'tree_dead_a';
    const big = p === 'tree_twisted' ? 1.9 : 1;
    if (e < 178 ? !free(x, z, big * 1.15, big > 1.5 ? 4.6 : p.startsWith('tree_pine') ? 5.6 : 3.7) : near(x, z, big)) continue;
    add(p, x, z, rot, sc, { lean: rng() * 0.07, leanDir: rng() * 6.28 });
  }
  // ---- Sub-bosque
  const S2 = 4.1;
  for (let gx = -190; gx < 190; gx += S2) for (let gz = -190; gz < 190; gz += S2) {
    const x = gx + rng() * S2, z = gz + rng() * S2, k = rng(), t = rng(), rot = rng() * 6.28, sc = 0.75 + rng() * 0.6, rd = roadDist('bosque', x, z);
    const patch = fbm(x / 11, z / 11, 63, 2), ar = D(0, 150, x, z);
    if (ar < 34 || D(4, -148, x, z) < 13 || D(-34, 48, x, z) < 25 || D(96, 104, x, z) < 40 || D(-98, 98, x, z) < 30) continue;
    if (k > 0.18 + patch * 0.62 + (rd < 11 ? 0.18 : 0)) continue;
    const web = webAt(x, z);
    let p;
    if (t < 0.44) p = 'fern'; else if (t < 0.6) p = web ? 'bone_pile' : 'bush_a'; else if (t < 0.74) p = 'bush_b';
    else if (t < 0.83) p = 'rock_a'; else if (t < 0.875) p = 'rock_b'; else if (t < 0.89) p = 'rock_c'; else if (t < 0.91) p = 'log_fallen'; else if (t < 0.935) p = 'tree_stump';
    else p = patch > 0.42 ? (t < 0.975 ? 'mushroom_glow_a' : 'mushroom_glow_b') : 'fern';
    if (p === 'bone_pile' && rng() < 0.7) p = 'fern';
    const soft = PROPS[p].col.length === 0;
    if (!free(x, z, soft ? 0.5 : p === 'rock_c' || p === 'log_fallen' ? 2.5 : 1.1, soft ? 2.3 : 3.3)) continue;
    add(p, x, z, rot, sc);
    if (p.startsWith('mushroom')) for (let i = 0, n = 1 + (rng() * 3 | 0); i < n; i++) { const a = rng() * 6.28, r = 0.6 + rng() * 0.7; add('mushroom_glow_a', x + Math.cos(a) * r, z + Math.sin(a) * r, rng() * 6, 0.4 + rng() * 0.6, { dim: 1 }); }
  }
  return out;
}

const SLIM = new Set(['root_spike', 'root_arch', 'ruin_arch', 'portal_arch', 'lamp_post', 'lantern_post', 'banner_pole', 'signpost', 'ruin_pillar', 'statue_knight', 'fence_iron', 'fence_broken']);
const BUILD = { bastiao: buildBastion, bosque: buildForest };
const decorCache = new Map(), colCache = new Map();

/** @returns {{prop:string,x:number,z:number,rot:number,scale:number,y?:number,lean?:number,leanDir?:number,sx?:number,solid?:number}[]} */
export function getDecor(zoneId) {
  let d = decorCache.get(zoneId);
  if (!d) { d = BUILD[zoneId] ? BUILD[zoneId]() : []; decorCache.set(zoneId, d); }
  return d;
}

/** @returns {{x:number, z:number, r:number, h:number}[]} círculos sólidos (determinístico, cacheado); h = altura para a câmera */
export function getColliders(zoneId) {
  let c = colCache.get(zoneId);
  if (c) return c;
  c = [];
  const b = ZONES[zoneId]?.bounds || { hx: 1e9, hz: 1e9 };
  for (const it of getDecor(zoneId)) {
    const P = PROPS[it.prop], cs = Math.cos(it.rot), sn = Math.sin(it.rot), s = it.scale;
    const list = it.solid !== undefined ? (it.solid ? [[0, 0, it.solid]] : []) : P.col;
    // h = altura que barra a câmera (0 = fino demais; o material some em trama quando fica na frente)
    const h = P.tree || SLIM.has(it.prop) ? 0 : Math.round(P.dim[1] * s * 8.5) / 10;
    for (const [lx0, lz, r] of list) {
      const lx = lx0 * (it.sx || 1), x = it.x + (lx * cs + lz * sn) * s, z = it.z + (-lx * sn + lz * cs) * s, R = r * s;
      if (Math.abs(x) - R > b.hx + 1 || Math.abs(z) - R > b.hz + 1) continue;
      c.push({ x: Math.round(x * 100) / 100, z: Math.round(z * 100) / 100, r: Math.round(R * 100) / 100, h });
    }
  }
  colCache.set(zoneId, c);
  return c;
}
