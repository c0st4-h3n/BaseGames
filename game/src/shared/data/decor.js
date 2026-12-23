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
 *       (fix: posição exata do modelo; sem ele, a luz é ancorada na média dos vértices de brilho)
 *  tall esmaece quando fica entre a câmera e o jogador
 *  sway balanço ao vento (0..1)
 *  float flutua: amplitude (m) do sobe-e-desce lento; swing pêndulo (rad) de coisas penduradas pelo alto
 *  far  silhueta: fora da área de jogo, sem sombra assada
 */
// luz = ouro (sagrado) ou sangue (perigo/vida); nada de verde, ciano, azul ou roxo (docs/ART2.md)
const AMBER = 0xffae48, WINDOW = 0xffb550, GOLD = 0xffc266, PALE = 0xffdfa6, BLOOD = 0xe0241a;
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
  forge: { kit: 'hub', dim: [8, 6, 6], col: box(3.8, 2.8, 1.2), vis: 120, tall: 1, tint: 0x4d4340, lum: [{ x: 0, y: 1.5, z: 1.2, c: 0xff9a3a, r: 11, i: 1.9, h: 2.6, fix: 1 }] },
  apothecary: { kit: 'hub', dim: [6, 5, 5], col: box(2.9, 2.4, 1.1), vis: 120, tall: 1, tint: 0x3f4450, lum: [{ x: 1.4, y: 1.5, z: 2.6, c: GOLD, r: 6.5, i: 0.9, h: 1.8 }, { x: -1.6, y: 1.6, z: 2.4, c: BLOOD, r: 7, i: 0.9, h: 1.8 }] },
  market_stall: { kit: 'hub', dim: [3.4, 3, 2.2], col: line(1.1, 1.1, 0.95), tall: 1, vis: 90, tint: 0x7a2f32 },
  shrine_brazier: { kit: 'hub', dim: [6.4, 2.6, 6.4], col: [[0, 0, 3.3]], vis: 150, tint: 0x5a5c68, lum: [{ x: 0, y: 3.4, z: 0, c: PALE, r: 27, i: 1.15, h: 0 }] },
  statue_knight: { kit: 'hub', dimmer: 0.7, dim: [2, 5, 2], col: [[0, 0, 1.25]], vis: 110, tall: 1, tint: 0x6a6d78 },
  lamp_post: { kit: 'hub', dimmer: 0.62, dim: [0.6, 3.8, 0.6], col: [[0, 0, 0.32]], tall: 1, vis: 110, tint: 0x33343c, lum: [{ x: 0, y: 3.4, z: 0, c: AMBER, r: 9.5, i: 1.25, h: 1.7, fix: 1 }] },
  banner_pole: { kit: 'hub', dim: [1.4, 6, 0.4], col: [[0, 0, 0.3]], tall: 1, vis: 110, tint: 0x8a1f2a, sway: 0.4 },
  crate: { kit: 'hub', dim: [1, 1, 1], col: [[0, 0, 0.65]], vis: 55, tint: 0x5b4632 },
  barrel: { kit: 'hub', dim: [0.8, 1.1, 0.8], col: [[0, 0, 0.45]], vis: 55, tint: 0x553f2d },
  cart: { kit: 'hub', dim: [1.8, 1.6, 3.2], col: [[0, 0.9, 0.95], [0, -0.6, 0.95]], vis: 75, tint: 0x55432f },
  well: { kit: 'hub', dim: [2.4, 3, 2.4], col: [[0, 0, 1.3]], vis: 90, tint: 0x5c606c, lum: [{ x: 0, y: 1.1, z: 0, c: GOLD, r: 7, i: 1.2, h: 2 }] },
  bench: { kit: 'hub', dimmer: 0.8, dim: [2, 0.6, 0.6], col: line(0.6, 0.6, 0.4), vis: 50, tint: 0x4d3b2b },
  weapon_rack: { kit: 'hub', dim: [2.2, 1.7, 0.6], col: line(0.7, 0.7, 0.42), vis: 60, tint: 0x5c4a3c },
  hay_bale: { kit: 'hub', dim: [1.4, 1, 1], col: [[0, 0, 0.72]], vis: 60, tint: 0x8f7a42 },
  fence_iron: { kit: 'hub', dimmer: 0.7, dim: [4, 1.6, 0.2], col: line(1.8, 0.6, 0.28), vis: 70, tint: 0x2b2c34 },
  portal_arch: { kit: 'hub', dim: [5, 5, 1.2], col: [[2.25, 0, 0.75], [-2.25, 0, 0.75]], vis: 170, tall: 1, tint: 0x586070, lum: [{ x: 0, y: 2.3, z: 1.2, c: GOLD, r: 13, i: 1.6, h: 0 }] },
  flagstone: { kit: 'hub', dimmer: 0.42, dim: [3.6, 0.06, 3.6], col: [], vis: 60, tint: 0x565a66 },
  sack_pile: { kit: 'hub', dim: [1.6, 0.8, 1.4], col: [[0, 0, 0.7]], vis: 55, tint: 0x9a9084 },
  // novos (v2)
  hand_colossal: { kit: 'hub', dim: [7, 12, 6], col: [[0, 0, 3]], vis: 230, tall: 1, tint: 0x3a3638, lum: [{ x: 0.1, y: 4.2, z: 1.1, c: GOLD, r: 8, i: 0.9, h: 2, fix: 1 }] },
  stair_floating: { kit: 'hub', dim: [2.4, 4, 6], col: [], tall: 1, vis: 190, tint: 0x3a3436, float: 0.35 },
  door_lone: { kit: 'hub', dim: [2.6, 4.4, 0.6], col: [[1.35, 0, 0.75], [0, 0, 0.7], [-1.35, 0, 0.75]], vis: 150, tall: 1, tint: 0x8a6428, lum: [{ x: 0, y: 1.8, z: 0.7, c: PALE, r: 9, i: 1.5, h: 2.6 }] },
  eye_obelisk: { kit: 'hub', dim: [1.6, 6, 1.6], col: [[0, 0, 0.95]], vis: 140, tall: 1, tint: 0x2c2a2e, lum: [{ x: 0, y: 3.55, z: 0.55, c: GOLD, r: 7, i: 0.8, h: 1.6, fix: 1 }, { x: 0, y: 3.55, z: -0.55, c: GOLD, r: 7, i: 0.5, h: 1.6, fix: 1 }] },
  statue_weeping: { kit: 'hub', dim: [2.4, 6, 2.4], col: [[0, 0, 1.35]], vis: 140, tall: 1, tint: 0x8d867e, lum: [{ x: 0, y: 1.5, z: 0.9, c: BLOOD, r: 4.5, i: 0.35, h: 0 }] },
  candle_field: { kit: 'hub', dim: [3, 0.6, 3], col: [], vis: 85, tint: 0xc8b48a, lum: [{ x: 0, y: 0.45, z: 0, c: GOLD, r: 7, i: 1.15, h: 1.7 }] },
  chain_censer: { kit: 'hub', dim: [0.8, 14, 0.8], col: [], vis: 150, tall: 1, tint: 0x2c282a, swing: 0.035, lum: [{ x: 0, y: 2.8, z: 0, c: AMBER, r: 8, i: 1, h: 1.7, fix: 1 }] },
  ruin_floating: { kit: 'hub', dim: [8, 7, 4], col: [], tall: 1, vis: 220, tint: 0x3c3638, float: 0.6 },
  spire_black: { kit: 'hub', dim: [7, 28, 7], col: [[0, 0, 3.4]], vis: 260, tall: 1, tint: 0x262326 },
  mirror_tall: { kit: 'hub', dim: [1.9, 4, 0.5], col: [[0.6, 0, 0.45], [-0.6, 0, 0.45]], vis: 110, tall: 1, tint: 0x9a7434, lum: [{ x: 0, y: 2, z: 0.6, c: PALE, r: 5.5, i: 0.7, h: 0 }] },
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
  mushroom_glow_a: { kit: 'forest', dim: [1.2, 1.3, 1], col: [], vis: 70, tint: 0x9fd8cf, lum: [{ x: 0, y: 0.6, z: 0, c: GOLD, r: 4.4, i: 0.8, h: 1.1 }] },
  mushroom_glow_b: { kit: 'forest', dim: [0.9, 0.6, 0.7], col: [], vis: 75, tint: 0x9fd8cf, lum: [{ x: 0, y: 0.85, z: 0, c: GOLD, r: 5.6, i: 0.95, h: 1.5 }] },
  root_arch: { kit: 'forest', dimmer: 0.7, dim: [8, 5, 1.6], col: [[4.6, 0, 0.95], [-4.6, 0, 0.95]], vis: 115, tall: 1, tint: 0x2f2a2e },
  gravestone_a: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x5a616b },
  gravestone_b: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x555d68 },
  gravestone_c: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.2, 0.3], col: [[0, 0, 0.42]], vis: 65, tint: 0x5f6570 },
  grave_cross: { kit: 'forest', dimmer: 0.85, dim: [0.9, 1.6, 0.3], col: [[0, 0, 0.36]], vis: 70, tint: 0x565c66 },
  crypt: { kit: 'forest', dim: [5, 5, 6], col: box(2.6, 3.1, 1.1), vis: 125, tall: 1, tint: 0x4d5461, lum: [{ x: 0, y: 1.4, z: 3.8, c: GOLD, r: 10, i: 1.4, h: 2.2 }] },
  ruin_pillar: { kit: 'forest', dim: [1.2, 5, 1.2], col: [[0, 0, 0.75]], vis: 110, tall: 1, tint: 0x565d69 },
  ruin_pillar_broken: { kit: 'forest', dim: [1.2, 2.4, 1.2], col: [[0, 0, 0.75]], vis: 85, tint: 0x565d69 },
  ruin_arch: { kit: 'forest', dim: [6, 5.5, 1.2], col: [[2.1, 0, 0.72], [-2.1, 0, 0.72]], vis: 120, tall: 1, tint: 0x565d69 },
  ruin_wall: { kit: 'forest', dim: [6, 2.6, 0.8], col: line(2.6, 0.87, 0.62), vis: 95, tint: 0x525966 },
  fence_broken: { kit: 'forest', dim: [4, 1.2, 0.2], col: line(1.7, 0.57, 0.26), vis: 65, tint: 0x3a3230 },
  web_cluster: { kit: 'forest', dimmer: 0.95, dim: [4, 3.4, 2], col: [], vis: 85, tint: 0xb9c2c9, sway: 0.4 },
  cocoon: { kit: 'forest', dim: [0.8, 1.7, 0.8], col: [[0, 0, 0.45]], vis: 65, tint: 0xb6b3a6 },
  bone_pile: { kit: 'forest', dimmer: 0.8, dim: [1.3, 0.5, 1.3], col: [], vis: 50, tint: 0xb8b09a },
  lantern_post: { kit: 'forest', dim: [0.9, 3, 0.6], col: [[0, 0, 0.3]], tall: 1, vis: 115, tint: 0x3b312b, lum: [{ x: 0.66, y: 2.45, z: 0, c: AMBER, r: 9.5, i: 1.35, h: 1.7, fix: 1 }] },
  tent: { kit: 'forest', dim: [3.6, 2.6, 4], col: [[0, 0.8, 1.5], [0, -0.8, 1.5]], vis: 95, tint: 0x5c4a3c },
  campfire: { kit: 'forest', dim: [1.6, 0.5, 1.6], col: [[0, 0, 0.8]], vis: 95, tint: 0x4d4038, lum: [{ x: 0, y: 0.9, z: 0, c: 0xffa844, r: 13, i: 1.9, h: 0 }] },
  signpost: { kit: 'forest', dim: [1.1, 2.4, 0.3], col: [[0, 0, 0.28]], vis: 70, tint: 0x54432f },
  throne_roots: { kit: 'forest', dimmer: 0.8, dim: [15.4, 15, 7], col: [[0, 0, 3.1], [3.6, 0.4, 2.2], [-3.6, 0.4, 2.2], [6.2, 0.8, 1.5], [-6.2, 0.8, 1.5]], vis: 200, tint: 0x2a2429, lum: [{ x: 0, y: 6.4, z: -0.9, c: GOLD, r: 16, i: 1.3, h: 3, fix: 1 }, { x: 0, y: 1.2, z: 3.4, c: BLOOD, r: 9, i: 0.8, h: 0, fix: 1 }] },
  root_spike: { kit: 'forest', dimmer: 0.7, dim: [1.7, 6, 1.7], col: [[0, 0, 0.95]], vis: 120, tall: 1, tint: 0x2d262b },
  rune_stone: { kit: 'forest', dim: [1.2, 2, 0.8], col: [[0, 0, 0.6]], vis: 85, tint: 0x3a3436 },
  // novos (v2)
  hand_ground_a: { kit: 'forest', dim: [1.6, 3, 1.4], col: [[0, 0, 0.7]], vis: 95, tint: 0x9a9086 },
  hand_ground_b: { kit: 'forest', dim: [1.8, 2.4, 1.6], col: [[0, 0, 0.75]], vis: 95, tint: 0x928880 },
  flower_blood: { kit: 'forest', dim: [0.5, 0.8, 0.5], col: [], vis: 60, tint: 0xc01818 },
  face_buried: { kit: 'forest', dim: [8, 6, 8], col: [[0, 0, 4.1]], vis: 170, tall: 1, tint: 0xa89e92, lum: [{ x: 1.7, y: 3.5, z: 0.4, c: GOLD, r: 9, i: 0.8, h: 2.6, fix: 1 }, { x: 0, y: 0.8, z: 3.7, c: GOLD, r: 10, i: 1.3, h: 1.8, fix: 1 }] },
  cage_hanging: { kit: 'forest', dim: [2, 5, 1.4], col: [[0, 0, 0.35]], vis: 105, tall: 1, tint: 0x2a2628, lum: [{ x: 0.9, y: 3, z: 0, c: AMBER, r: 8, i: 1.1, h: 1.6, fix: 1 }] },
  thorn_coil: { kit: 'forest', dim: [3, 1.6, 2.4], col: [[0, 0, 1.15]], vis: 80, tint: 0x221c1f },
  rock_floating: { kit: 'forest', dim: [2.6, 3, 2.4], col: [], tall: 1, vis: 170, tint: 0x2c282c, float: 0.5 },
  ribcage_giant: { kit: 'forest', dim: [10, 8, 8], col: [[4.4, -3, 0.9], [4.4, 0, 0.9], [4.4, 3, 0.9], [-4.4, -3, 0.9], [-4.4, 0, 0.9], [-4.4, 3, 0.9]], vis: 170, tall: 1, tint: 0xc4b8a4 },
  eye_stalk: { kit: 'forest', dim: [0.5, 2, 0.5], col: [[0, 0, 0.25]], vis: 80, tint: 0x5a2a28, sway: 0.8, lum: [{ x: 0, y: 1.87, z: 0.23, c: GOLD, r: 4, i: 0.7, h: 0.9, fix: 1 }] },
  monolith_gold: { kit: 'forest', dim: [1.8, 5, 1.2], col: [[0, 0, 1]], vis: 130, tall: 1, tint: 0x242126, lum: [{ x: 0, y: 2, z: 0.7, c: GOLD, r: 7, i: 0.95, h: 0 }] },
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

/** yaw que vira a frente (+Z local) de (x,z) para (tx,tz) */
const face = (x, z, tx = 0, tz = 0) => Math.atan2(tx - x, tz - z);

// Santuário-catedral sob o sol negro: uma ilha de pedra no vazio, simétrica como um rito, com um detalhe torto.
function buildBastion() {
  const out = [], rng = makeRng(4242), free = makeFree('bastiao');
  const add = (prop, x, z, rot = 0, scale = 1, extra) => { out.push({ prop, x, z, rot, scale, ...extra }); };
  const both = (prop, x, z, rot, scale, extra) => { add(prop, x, z, rot, scale, extra); add(prop, -x, z, -rot, scale, extra); };
  const candles = (x, z, s = 1) => { if (free(x, z, 0.7, 2.5)) add('candle_field', x, z, rng() * 6.28, s); };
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
  // Mãos colossais em volta da muralha, fechando-se sobre o santuário (a do sudoeste é grande demais)
  for (const [deg, r, s] of [[24, 59, 1.45], [-24, 59, 1.45], [68, 57, 1.7], [-68, 57, 1.7], [112, 58, 1.55], [-116, 63, 2.5], [160, 58, 1.7], [-162, 57, 1.5]]) { const a = deg * PI / 180, x = Math.sin(a) * r, z = Math.cos(a) * r; add('hand_colossal', x, z, face(x, z), s, { lean: 0.12, leanDir: a + PI }); }
  // Praça: a Chama nas mãos de pedra, círculo de candelabros, obeliscos de olho e estátuas que choram
  add('shrine_brazier', 0, 0, 0);
  for (let i = 0; i < 8; i++) { const a = (i + 0.5) * (PI / 4), x = Math.sin(a) * 15.5, z = Math.cos(a) * 15.5; if (free(x, z, 0.3, 2.6)) add('lamp_post', x, z, a + PI); }
  for (const deg of [45, 135, 225, 315]) { const a = deg * PI / 180, x = Math.sin(a) * 18.6, z = Math.cos(a) * 18.6; if (free(x, z, 1, 2.6)) add('eye_obelisk', x, z, face(x, z)); }
  for (let i = 0; i < 12; i++) { const a = (i + 0.5) * PI / 6; candles(Math.sin(a) * 5.4, Math.cos(a) * 5.4, 0.62); }
  for (const deg of [32, 58, 122, 148, 212, 238, 302, 328]) { const a = deg * PI / 180; candles(Math.sin(a) * 14.8, Math.cos(a) * 14.8, 0.8); }
  both('banner_pole', 5.6, 20.5, PI, 1.15); both('banner_pole', 6, -20, 0, 1.15); both('banner_pole', 5.8, 32.5, PI, 1.25);
  both('statue_weeping', 6.6, -27.6, -0.35, 1); both('statue_weeping', 8.8, 33.4, -PI + 0.45, 1.05);
  for (const [x, z] of [[6.6, -25], [-6.6, -25], [8.2, 31], [-8.2, 31]]) candles(x, z, 0.8);
  for (const [a, r] of [[0.9, 11.5], [2.3, 11.5], [3.95, 11.5], [5.35, 11.5]]) if (free(Math.sin(a) * r, Math.cos(a) * r, 0.9, 2.4)) add('bench', Math.sin(a) * r, Math.cos(a) * r, a + PI);
  add('well', -14.5, -10.5, 0.4); candles(-16.9, -11.6, 0.7);
  // A escada impossível: sobe em espiral em volta da Chama e termina no vazio
  for (let i = 0; i < 11; i++) { const a = 2.55 + i * 0.5, r = 29 - i * 0.75, y = 6.5 + i * 2.7; add('stair_floating', Math.sin(a) * r, Math.cos(a) * r, a + PI / 2, 1.15, { y, solid: 0 }); }
  // Pedaços de catedral suspensos, com incensários pendurados em correntes
  for (const [x, z, y, s, r] of [[-15, 17, 15.5, 1, 0.5], [15.5, 15.5, 16.5, 1.1, 2.1], [17, -17.5, 15, 0.9, 4], [-17.5, -17, 17, 1.15, 5.2], [-4, 41, 21, 1.2, 1.4], [31, 9.5, 19, 1, 0.3], [-33, -9, 20, 1.2, 2.7]]) add('ruin_floating', x, z, r, s, { y, solid: 0, lean: 0.22 * (rng() - 0.3), leanDir: rng() * 6 });
  for (const [x, z, s] of [[-13.4, 16.2, 1], [-16.8, 18.4, 1.1], [14, 16.6, 1.1], [17.4, 14.2, 1.05], [16.2, -16.4, 0.98], [-16, -17.8, 1.1], [-19, -15.6, 1.12]]) add('chain_censer', x, z, rng() * 6.28, s, { y: 1.1 });
  // Forja-altar (oeste)
  add('forge', -30.6, 6, PI / 2);
  add('weapon_rack', -26.2, 12.4, 2.5); add('barrel', -27.6, 0.4, 0.3); add('barrel', -28.5, 1, 1.3, 0.9); add('crate', -26.4, -0.4, 0.2);
  add('crate', -29.5, 12.7, 0.9, 1.1); add('crate', -30.8, 13.5, 0.2, 0.9); add('banner_pole', -23.4, 10.6, PI / 2); add('lamp_post', -20.8, 2.2, 1);
  add('cart', -20.5, 13.8, 0.5); candles(-24.5, 13.4, 0.8);
  // Relicário de sangue (leste): espelhos que não refletem ninguém
  add('apothecary', 30.2, -4.6, -PI / 2);
  add('mirror_tall', 26.6, 1.6, face(26.6, 1.6, 21, -3)); add('mirror_tall', 28.7, 2.7, face(28.7, 2.7, 22, -2), 1.15); add('mirror_tall', 27, -10.4, face(27, -10.4, 21, -4), 1.05);
  add('barrel', 28.6, -9.3, 0.5); add('lamp_post', 21, -8.2, -1); add('banner_pole', 24.2, -9.4, -PI / 2); add('bench', 20.6, 1.8, 2.6);
  candles(25.2, 0.4, 0.75); candles(25.6, -8.6, 0.85); candles(28.2, 0.6, 0.6);
  // Pátio de treino (nordeste)
  add('fence_iron', 33.6, 18, 1.2); add('fence_iron', 35.6, 22, 1.45); add('fence_iron', 35.2, 26.6, 1.95); add('fence_iron', 21.2, 32.4, 0.35); add('fence_iron', 25.2, 33.6, 0.18);
  add('weapon_rack', 20.3, 27.6, 1.7); add('weapon_rack', 29.6, 31.2, 3.5); add('hay_bale', 32.6, 29.2, 0.5); add('hay_bale', 28.6, 18.2, 0.1);
  add('banner_pole', 34.4, 14.8, -2); add('lamp_post', 21.4, 18, 0.5); add('lamp_post', 32.7, 25.6, 2); add('statue_knight', 33.2, 31.8, face(33.2, 31.8, 27, 25), 1.05);
  add('barrel', 19.6, 30, 0.3); add('crate', 33.9, 16.6, 0.9);
  // Mercado dos sussurros e Velho Corvo (sudoeste)
  add('market_stall', -12.2, -25.6, 0.45); add('market_stall', -18.5, -22.4, 0.95); add('crate', -15.4, -25.3, 0.3, 0.8); add('barrel', -14.8, -24.1, 0.1, 0.9); add('sack_pile', -11.6, -21.2, 0.6); add('sack_pile', -20.6, -20.4, 2);
  add('market_stall', 12.5, -21.5, -0.6); add('cart', 17.2, -18.4, -0.9); add('crate', 14.9, -23.4, 0.4); add('crate', 15.7, -22.2, 1, 0.8); add('barrel', 10.2, -23.6, 0);
  // Capelas encostadas na muralha, tortas, viradas para a Chama; atrás delas, um pináculo no eixo
  const houses = [
    ['house_tall', 0, -38.4, 0, 1.2], ['house_b', -10.5, -37.2, 0.12, 1], ['house_a', 10.6, -37, -0.16, 1.02],
    ['house_a', -21.5, -31.6, 0.62, 1], ['house_tall', -29.4, -24.4, 0.9, 0.95], ['house_b', -35.2, -14.8, 1.22, 1], ['house_a', -37.3, -5.2, 1.5, 0.95],
    ['house_b', 21.8, -31.2, -0.66, 1], ['house_a', 30.2, -23.6, -0.86, 1.04], ['house_tall', 36.4, -14.4, -1.25, 0.95],
    ['house_tall', 37.4, 6.6, -1.75, 0.95], ['house_b', -36.4, 16.4, 1.95, 1], ['house_a', -30.6, 25, 2.3, 1.02], ['house_tall', -22, 32.4, 2.5, 1], ['house_b', -12.6, 37, 2.85, 1],
    ['house_a', 13.2, 36.8, -2.8, 1],
  ];
  for (const [p, x, z, r, s] of houses) { add(p, x, z, r, s); if (rng() < 0.75) { const f = 5.6 * s, k = 2.3 * (rng() < 0.5 ? 1 : -1); candles(x + Math.sin(r) * f + Math.cos(r) * k, z + Math.cos(r) * f - Math.sin(r) * k, 0.7); } }
  for (const [x, z, r] of [[-24.6, -17.6, 1], [24.4, -17, -1], [-26.4, 18.6, 2], [-8.6, 28.6, 2.6], [-4.4, 38.6, 1.57], [4.4, 38.6, -1.57], [4.4, 26.5, -1.57], [-4.4, 26.5, 1.57], [-4.2, -23, 1.57], [4.2, -23, -1.57], [14.5, 29.3, -2.5]]) if (free(x, z, 0.3, 2.6)) add('lamp_post', x, z, r);
  // Portas que não pertencem a casa nenhuma
  for (const [x, z, tx, tz, s] of [[-21.4, 20.8, -6, 8, 1.1], [23.2, -20.4, 8, -8, 1], [-26.8, -14.6, -10, -6, 1.05]]) { add('door_lone', x, z, face(x, z, tx, tz), s); candles(x + 1.9, z - 0.4, 0.55); }
  add('crate', -14.8, 31.6, 0.3); add('barrel', -15.2, 30.3, 0); add('barrel', 27.5, -18.6, 0); add('crate', 28.7, -18.9, 0.6, 0.9);
  add('bench', 17.4, -12.6, -0.95); add('barrel', 8.3, 41.6, 0); add('crate', 9.5, 41.9, 0.4); add('weapon_rack', -9.3, 41.8, PI);
  add('tree_dead_a', -20.2, -5, 0.4, 0.78); add('tree_dead_c', 18.8, 9.8, 2.4, 0.75);
  // Espinhos, velas perdidas e lascas encostados nas capelas e na muralha
  for (let i = 0; i < 150; i++) {
    const a = rng() * PI * 2, r = 20 + Math.sqrt(rng()) * 23, x = Math.sin(a) * r, z = Math.cos(a) * r, t = rng();
    if (Math.hypot(x - 27, z - 25) < 8 || Math.abs(r - 27.2) < 2.6 || !free(x, z, 0.9, 2.6) || !clearOf(out, x, z, r > 32 ? 3.6 : 2.2)) continue;
    add(t < 0.3 ? 'fern' : t < 0.55 ? 'bush_a' : t < 0.75 ? 'bush_b' : t < 0.9 ? 'mushroom_glow_b' : 'rock_a', x, z, rng() * 6.28, 0.6 + rng() * 0.45, { solid: 0 });
  }
  // Fora do portão: procissão até o eclipse
  for (const z of [52, 59.5, 67]) both('lamp_post', 4.3, z, PI, 1);
  both('banner_pole', 5.4, 55.5, 0, 1.2); both('statue_weeping', 7.4, 63.2, -PI / 2 - 0.2, 1.1); both('statue_knight', 7.6, 71.5, -2.6, 1.05);
  for (const s of [-1, 1]) { candles(s * 5.6, 61.4, 0.8); candles(s * 5.4, 65.4, 0.7); candles(s * 5.8, 70, 0.8); candles(s * 5.6, 53.6, 0.7); }
  add('portal_arch', 0, 74, 0, 1.12);
  add('door_lone', 15.5, 66, face(15.5, 66, 0, 66), 1.2); add('door_lone', -20, 71, face(-20, 71, 0, 60), 1.35, { lean: 0.09, leanDir: 1 }); add('signpost', 6.4, 58, -1.9);
  for (let i = 0; i < 6; i++) add('stair_floating', (i % 2 ? 1 : -1) * (6 - i * 0.5), 80 + i * 6.5, 0, 1.3 + i * 0.12, { y: 3 + i * 4.4, solid: 0 }); // depois do arco, degraus até o sol negro
  for (const o of out) if (o.prop === 'lamp_post' && o.z < 50) o.rot = hang(o.x, o.z, Math.abs(o.x) < 5 ? 0 : o.x * 0.4, Math.abs(o.x) < 5 ? o.z : o.z * 0.4); // braços voltados para a rua
  // O vazio em volta: pináculos erguendo-se do abismo e pedras soltas
  for (let i = 0; i < 17; i++) { const a = 0.3 + i * (2 * PI - 0.6) / 16, r = 96 + rng() * 22; add('spire_black', Math.sin(a) * r, Math.cos(a) * r, a + PI + rng(), 1.3 + rng() * 0.9, { y: 4 + rng() * 6, solid: 0 }); }
  for (let i = 0; i < 26; i++) { const a = rng() * 6.283, r = 64 + rng() * 46, x = Math.sin(a) * r, z = Math.cos(a) * r; if (Math.abs(x) < 12 && z > 0 || !clearOf(out, x, z, 9)) continue; const h = heightAt('bastiao', x, z); add(rng() < 0.75 ? 'rock_floating' : 'ruin_floating', x, z, rng() * 6.28, 0.9 + rng() * 1.3, { y: -h + 5 + rng() * 14, solid: 0, lean: rng() * 0.6, leanDir: rng() * 6 }); }
  // Encosta externa: ciprestes negros, árvores-osso, mãos e espinhos, em ilhas (sobra vazio para ver o céu)
  const S = 6;
  for (let gx = -96; gx < 96; gx += S) for (let gz = -96; gz < 96; gz += S) {
    const x = gx + rng() * S, z = gz + rng() * S, k = rng(), t = rng(), sc = 0.8 + rng() * 0.55, rot = rng() * 6.28, d = Math.hypot(x, z), e = Math.max(Math.abs(x), Math.abs(z));
    if (d < 53.5 || e > 92) continue;
    const dens = 0.1 + 0.75 * smoothN(fbm(x / 19, z / 19, 3, 2));
    if (k > dens || (Math.abs(x) < 15 && z > 48)) continue;
    const p = t < 0.3 ? 'tree_pine_a' : t < 0.56 ? 'tree_pine_b' : t < 0.7 ? 'tree_dead_a' : t < 0.76 ? 'tree_dead_b' : t < 0.82 ? 'hand_ground_a' : t < 0.87 ? 'hand_ground_b' : t < 0.93 ? 'thorn_coil' : t < 0.97 ? 'rock_b' : 'mushroom_glow_a';
    if (!free(x, z, 1.2, 4.6) || !clearOf(out, x, z, 2.8) || out.some((o) => o.prop === 'hand_colossal' && Math.hypot(o.x - x, o.z - z) < 6 * o.scale)) continue;
    add(p, x, z, p.startsWith('hand') ? face(x, z) : rot, sc);
  }
  return out;
}
const smoothN = (v) => { const t = Math.max(0, Math.min(1, (v - 0.36) / 0.3)); return t * t * (3 - 2 * t); };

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
  const candles = (x, z, s = 1, road = 2.5) => { if (free(x, z, 0.6, road)) add('candle_field', x, z, rng() * 6.28, s); };
  const put = (prop, x, z, r, road, rot, s, extra) => { if (free(x, z, r, road)) { add(prop, x, z, rot, s, extra); return true; } return false; };
  /** pedra/ruína suspensa a y metros do chão */
  const sky = (prop, x, z, y, s) => add(prop, x, z, rng() * 6.28, s, { y: y + 2.5 * s, solid: 0, lean: rng() * 0.5, leanDir: rng() * 6.28 });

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

  // a palma aberta que abriga o acampamento, e uma porta por onde ninguém voltou
  add('hand_colossal', 26, -153, face(26, -153, 6, -146), 1.75, { lean: 0.2, leanDir: face(26, -153, 6, -146) }); add('hand_colossal', -25, -160, face(-25, -160, 0, -148), 1.35, { lean: 0.12, leanDir: 1.1 });
  add('door_lone', -14.6, -140, face(-14.6, -140, 0, -147), 1.1); candles(-12.6, -138.6, 0.7); candles(5.4, -169.6, 0.7, 2); candles(-5.4, -165, 0.7, 2); candles(17.6, -149.6, 0.9);
  for (const [x, z, y, s] of [[-9, -152, 12, 1.2], [9, -163, 14, 1.4], [18, -134, 13, 1.1]]) sky('rock_floating', x, z, y, s);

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
over('root_arch', 28, -48, 40, 20, 1.2);
  // túneis de costelas: a estrada passa por dentro de algo que já respirou
  over('ribcage_giant', -4.4, -118, -8, 40, 1.3); over('ribcage_giant', -6.4, -108, -8, 40, 1.42); over('ribcage_giant', -0.9, -39.6, -10, 40, 1.3); over('ribcage_giant', -3.2, -30.6, -10, 40, 1.18);
  // encruzilhada dos monólitos
  for (const [x, z, s] of [[-3.4, -63, 1.15], [9.6, -66, 1.4], [12, -53.4, 1], [-2.6, -53, 0.9]]) { if (put('monolith_gold', x, z, 1, 3, face(x, z, 4, -60), s, { lean: 0.07, leanDir: x })) candles(x + 1.8, z - 0.8, 0.6, 2.4); }
  over('ruin_arch', -25.8, 31.6, -14, 28, 1.72);
  for (let i = 0; i < 7; i++) { const t = i / 6, x = -20 + 8 * t, z = 26 + 42 * t; for (const s of [-1, 1]) { const px = x + s * 5.6, pz = z; if (D(-34, 48, px, pz) > 18 && rng() < 0.72 && free(px, pz, 0.8, 3.1)) add(rng() < 0.45 ? 'ruin_pillar' : 'ruin_pillar_broken', px, pz, rng() * 3, 0.95 + rng() * 0.2, { lean: rng() * 0.09, leanDir: rng() * 6.28 }); } }

  // ---- Clareira dos lobos: tocos, troncos, pedras, ossos
  for (const c of [[-38, -108, 27], [44, -92, 25]]) {
    for (let i = 0; i < 70; i++) {
      const a = rng() * 6.283, r = Math.sqrt(rng()) * c[2], x = c[0] + Math.cos(a) * r, z = c[1] + Math.sin(a) * r, t = rng(), rot = rng() * 6.28, s = 0.8 + rng() * 0.5;
      const p = t < 0.3 ? 'tree_stump' : t < 0.42 ? 'log_fallen' : t < 0.6 ? 'rock_a' : t < 0.68 ? 'rock_b' : t < 0.8 ? 'bone_pile' : 'fern';
      if (free(x, z, 1.3 + (p === 'log_fallen' ? 1.6 : 0), 3.4)) add(p, x, z, rot, s);
    }
    for (let i = 0; i < 16; i++) { const a = rng() * 6.283, r = 8 + rng() * (c[2] - 6), x = c[0] + Math.cos(a) * r, z = c[1] + Math.sin(a) * r; put(rng() < 0.5 ? 'hand_ground_a' : 'hand_ground_b', x, z, 1.2, 3.4, rng() * 6.28, 0.8 + rng() * 0.9, { lean: rng() * 0.2, leanDir: rng() * 6 }); }
    add('rock_c', c[0] + 5, c[1] + 9, rng() * 6, 1.15); add('rock_spire', c[0] + 7.6, c[1] + 11.4, rng() * 6, 0.85); add('rock_b', c[0] + 2.2, c[1] + 11, 1, 1.1); add('bone_pile', c[0] + 3.4, c[1] + 6, 1, 1.3);
  }

  // marcos: o Rosto adormecido no mar de lírios, com um olho que não fecha; a mão que tenta sair
  add('face_buried', -57, -119, face(-57, -119, -14, -101), 1.7); for (const [x, z, s] of [[-47, -124, 1], [-49.5, -109, 0.9], [-43, -119, 0.8], [-45, -111.5, 0.7], [-52, -128, 0.9]]) candles(x, z, s);
  add('hand_colossal', 61, -103, face(61, -103, 20, -84), 1.45, { lean: 0.25, leanDir: face(61, -103, 20, -84) }); for (const [x, z] of [[54, -99], [57, -95.5], [55.6, -107]]) candles(x, z, 0.9);
  for (const [x, z, y, s] of [[-30, -122, 9, 1.5], [-22, -90, 12, 1.1], [30, -104, 11, 1.5], [52, -80, 9, 1.2], [-60, -96, 14, 2], [16, -118, 13, 1.3], [-14, -78, 15, 1.6]]) sky('rock_floating', x, z, y, s);
  sky('stair_floating', -34, -100, 8, 1.4); sky('ruin_floating', 38, -78, 15, 1.4); sky('door_lone', -20, -112, 7.5, 1.1);

  // ---- Vale das Teias: teias, casulos, ossos
  const webAt = (x, z) => D(-5, -24, x, z) < 80 && D(0, -100, x, z) > 50 && D(-34, 48, x, z) > 36;
  for (let i = 0; i < 520; i++) {
    const a = rng() * 6.283, r = Math.sqrt(rng()) * 78, x = -5 + Math.cos(a) * r, z = -24 + Math.sin(a) * r, t = rng();
    const hot = D(-72, -30, x, z) < 34 || D(62, -18, x, z) < 30; if (!hot && rng() < 0.7) continue; if (!webAt(x, z)) continue;
    const p = t < 0.55 ? 'web_cluster' : t < 0.8 ? 'cocoon' : 'bone_pile';
    if (free(x, z, p === 'web_cluster' ? 1.8 : 0.7, 3)) add(p, x, z, rng() * 6.28, 0.85 + rng() * 0.6, p === 'cocoon' ? { lean: rng() * 0.25, leanDir: rng() * 6.28 } : undefined);
  }

  // marcos do vale: a Mão que tece (teias entre os dedos), hastes que olham, gaiolas
  add('hand_colossal', -86, -40, face(-86, -40, -60, -26), 1.8, { lean: 0.1, leanDir: 1.2 }); add('hand_colossal', 76, -32, face(76, -32, 50, -26), 1.5, { lean: 0.15, leanDir: -1 });
  for (const [hx, hz, k] of [[-81, -36, 1], [71, -29, 1]]) for (let i = 0; i < 9; i++) { const a = rng() * 6.283, r = 3 + rng() * 5; add('web_cluster', hx + Math.cos(a) * r, hz + Math.sin(a) * r, rng() * 6.28, 1.3 + rng() * 0.7 * k, { y: rng() * 8, solid: 0 }); }
  for (let i = 0; i < 130; i++) { const a = rng() * 6.283, r = 14 + Math.sqrt(rng()) * 62, x = -5 + Math.cos(a) * r, z = -24 + Math.sin(a) * r, q = valueNoise(x / 12, z / 12, 57); if (!webAt(x, z) || q < 0.5) continue; put('eye_stalk', x, z, 0.5, 2.6, face(x, z, -5, -24) + rng(), 0.7 + rng() * 0.7); }
  for (const [x, z] of [[-14, -36], [3.6, -14], [-20, -2], [24, -34], [40, -30], [-60, -22], [-66, -44], [54, -10]]) put('cage_hanging', x, z, 0.8, 2.8, rng() * 6.28, 1 + rng() * 0.3, { lean: rng() * 0.12, leanDir: rng() * 6 });
  for (const [x, z, y, s] of [[-24, -20, 13, 1.8], [12, -10, 11, 1.3], [-50, -40, 14, 2], [40, -4, 12, 1.5], [-10, -52, 14, 1.4]]) sky('rock_floating', x, z, y, s);

  // ---- Cemitério: cripta ao fundo, fileiras tortas, cerca partida
  { const cx = -34, cz = 48, dx = -0.447, dz = 0.894, nx = -dz, nz = dx; // d = eixo da estrada; n = lateral
    add('crypt', cx + dx * 21, cz + dz * 21, Math.atan2(-dx, -dz), 1.25);
    add('tree_twisted', cx + dx * 18 + nx * 13, cz + dz * 18 + nz * 13, 1, 1.05); add('tree_dead_b', cx + dx * 20 - nx * 12, cz + dz * 20 - nz * 12, 2, 1.1);
    for (const s of [-1, 1]) { add('statue_weeping', cx + dx * 13 + nx * s * 5.4, cz + dz * 13 + nz * s * 5.4, Math.atan2(-dx, -dz) - s * 0.3, 1.15); candles(cx + dx * 10.4 + nx * s * 5.2, cz + dz * 10.4 + nz * s * 5.2, 0.9); candles(cx + dx * 15.4 + nx * s * 3.4, cz + dz * 15.4 + nz * s * 3.4, 0.7); add('lantern_post', cx + dx * 6 + nx * s * 4.2, cz + dz * 6 + nz * s * 4.2, hang(cx + dx * 6 + nx * s * 4.2, cz + dz * 6 + nz * s * 4.2, cx + dx * 6, cz + dz * 6), 1); }
    // catedral afundada atrás da cripta; ruínas e uma porta suspensas sobre as covas
    for (const [u, v, k] of [[31, 0, 1.05], [28, 8.5, 0.78], [28, -8.5, 0.78], [36, 5, 0.9], [36, -5, 0.9]]) add('spire_black', cx + dx * u + nx * v, cz + dz * u + nz * v, Math.atan2(-dx, -dz), k);
    for (const [u, v, y, k, pr] of [[8, 9, 11, 1.1, 'ruin_floating'], [-4, -12, 13, 1.3, 'ruin_floating'], [2, 0, 16, 1.2, 'stair_floating'], [-12, 9, 10, 1.4, 'rock_floating'], [14, -13, 9, 1.3, 'rock_floating']]) sky(pr, cx + dx * u + nx * v, cz + dz * u + nz * v, y, k);
    add('door_lone', cx - dx * 2 + nx * 13, cz - dz * 2 + nz * 13, Math.atan2(-nx, -nz), 1.1);
    for (let i = 0; i < 26; i++) { const u = (rng() - 0.45) * 40, v = (rng() - 0.5) * 40; if (Math.hypot(u, v) < 24) candles(cx + dx * u + nx * v, cz + dz * u + nz * v, 0.5 + rng() * 0.45); }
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

  // sala de espelhos sem paredes
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283 + 0.2, x = 52 + Math.sin(a) * 13.5, z = 58 + Math.cos(a) * 13.5; if (put('mirror_tall', x, z, 1, 3, a + PI, 1.1 + (i % 3) * 0.12, { lean: 0.05, leanDir: a * 3 }) && i % 2) candles(x + 1.6, z + 0.6, 0.55); }
  sky('ruin_floating', 46, 66, 12, 1.4); sky('stair_floating', 60, 52, 9, 1.3); sky('rock_floating', 38, 58, 11, 1.4);

  // ---- Charco de sangue e lagoa: juncos, velas, mãos que se afogam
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
  for (const [cx, cz, R] of [[96, 104, 32], [-98, 98, 26]]) for (let i = 0; i < 60; i++) { const a = rng() * 6.283, r = 6 + Math.sqrt(rng()) * R, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; put(rng() < 0.6 ? 'hand_ground_a' : 'hand_ground_b', x, z, 1.1, 2.9, rng() * 6.28, 0.7 + rng() * 0.8, { y: -0.35, lean: rng() * 0.35, leanDir: rng() * 6.28 }); }
  // marcos do charco: a mão que segura a noite, a porta no meio do sangue, obeliscos que vigiam; na lagoa, o Rosto afogado
  add('hand_colossal', 117, 119, face(117, 119, 92, 100), 1.9, { lean: 0.14, leanDir: face(117, 119, 92, 100) }); add('door_lone', 82, 117, face(82, 117, 90, 104), 1.5); add('hand_colossal', 74, 100, face(74, 100, 96, 104), 1.1, { lean: 0.3, leanDir: 1.6 });
  for (const [x, z] of [[108, 95], [88, 90], [104, 124], [71, 114]]) put('eye_obelisk', x, z, 1.2, 2.8, face(x, z, 96, 104), 1.1, { lean: 0.08, leanDir: x });
  for (const [x, z, s] of [[84.6, 115, 0.9], [79.6, 114.4, 0.8], [111, 113.4, 1], [113, 110, 0.8], [100, 93, 0.8], [92, 114, 0.9]]) candles(x, z, s);
  add('face_buried', -112, 112, face(-112, 112, -94, 96), 1.5, { y: -0.6 }); for (const [x, z] of [[-101, 107], [-104, 101], [-92, 88]]) candles(x, z, 0.9);
  for (const [x, z, y, s] of [[100, 112, 13, 2], [86, 100, 11, 1.3], [112, 100, 12, 1.4], [-92, 104, 12, 1.7], [-106, 90, 10, 1.2]]) sky('rock_floating', x, z, y, s); sky('stair_floating', 92, 122, 9, 1.6); sky('ruin_floating', 110, 86, 15, 1.4);
  // os Suplicantes: círculos de mãos em volta de quem reza
  for (const [cx, cz, R] of [[-8, 96, 9.5], [112, 14, 9]]) { for (let i = 0; i < 13; i++) { const a = i / 13 * 6.283, x = cx + Math.sin(a) * R, z = cz + Math.cos(a) * R; if (put(i % 2 ? 'hand_ground_a' : 'hand_ground_b', x, z, 0.8, 3, a + PI, 1.25 + rng() * 0.5, { lean: 0.18, leanDir: a + PI })) { const x2 = cx + Math.sin(a + 0.24) * (R - 1.6), z2 = cz + Math.cos(a + 0.24) * (R - 1.6); if (rng() < 0.6) candles(x2, z2, 0.6, 2.6); } } sky('rock_floating', cx + 5, cz + 3, 12, 1.5); }
  add('monolith_gold', 121, 21, face(121, 21, 112, 14), 1.7); add('monolith_gold', 104, 25, face(104, 25, 112, 14), 1.3);

  // ---- Trono: anel de dedos de pedra, trono ao fundo
  { const cx = 0, cz = 150, n = 46;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 6.283, d = Math.abs(Math.atan2(Math.sin(a - PI), Math.cos(a - PI)));
      if (d < 0.2 || d > PI - 0.42) continue;
      const r = 30.6 + (rng() - 0.5) * 1.2; add('root_spike', cx + Math.sin(a) * r, cz + Math.cos(a) * r, a + PI + (rng() - 0.5) * 0.7, 0.85 + rng() * 0.5, { lean: 0.1 + rng() * 0.2, leanDir: a + PI });
      if (rng() < 0.75) { const r2 = r + 2.6 + rng() * 2.2, a2 = a + (rng() - 0.5) * 0.1; add('root_spike', cx + Math.sin(a2) * r2, cz + Math.cos(a2) * r2, rng() * 6, 1.05 + rng() * 0.55, { lean: 0.08 + rng() * 0.22, leanDir: a + PI + (rng() - 0.5) }); }
    }
    add('throne_roots', 0, 186.5, PI, 1.9);
    for (const s of [-1, 1]) { add('root_spike', s * 6.6, 119.6, s, 1.35, { lean: 0.22, leanDir: s > 0 ? -1.57 : 1.57 }); add('statue_weeping', s * 7.6, 114.6, -s * 2.4, 1.15);
      // as mãos que erguem o eclipse, correntes e velas do rito
      add('hand_colossal', s * 27, 181, face(s * 27, 181, 0, 156), 2.2, { lean: 0.12, leanDir: face(s * 27, 181, 0, 156) }); add('hand_colossal', s * 38, 152, face(s * 38, 152, 0, 150), 1.6, { lean: 0.16, leanDir: -s * 1.57 }); }
    for (let i = 0; i < 9; i++) { const a = (i + 0.5) / 9 * 6.283, x = cx + Math.sin(a) * 24.5, z = cz + Math.cos(a) * 24.5; if (Math.abs(x) < 9 && z < cz) continue; add('chain_censer', x, z, a, 1.5); sky('ruin_floating', x * 1.02, z + 1, 20 + rng() * 3, 1 + rng() * 0.4); }
    for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 + 0.1; candles(cx + Math.sin(a) * 27.4, cz + Math.cos(a) * 27.4, 0.7 + rng() * 0.4, 3); }
    for (let i = 0; i < 26; i++) { const a = rng() * 6.283, r = 21 + rng() * 7.5, x = Math.sin(a) * r, z = cz + Math.cos(a) * r; if (free(x, z, 0.8, 3)) add(rng() < 0.7 ? 'bone_pile' : 'grave_cross', x, z, rng() * 6, 0.9 + rng() * 0.5, { lean: rng() * 0.3, leanDir: rng() * 6, solid: 0 }); }
  }

  // corredores de visão até os marcos: nada alto cresce entre a trilha e eles
  const VIEW = [[-57, -119, -8, -102, 7], [61, -103, 12, -80, 7], [-86, -40, -46, -22, 7], [76, -32, 44, -32, 6], [117, 119, 90, 102, 8], [82, 117, 92, 104, 5], [-112, 112, -88, 92, 8], [-34, 48, -20, 22, 9], [26, -153, 0, -148, 8]];
  const open = (x, z) => VIEW.some(([ax, az, bx, bz, w]) => { const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - ax - dx * t, z - az - dz * t) < w; });

  // ---- Floresta: árvores por sorteio em grade com densidade e espécies por região
  const S = 5.2, half = 212;
  for (let gx = -half; gx < half; gx += S) for (let gz = -half; gz < half; gz += S) {
    const x = gx + rng() * S, z = gz + rng() * S, k = rng(), t = rng(), rot = rng() * 6.28; let sc = 0.8 + rng() * 0.5;
    const e = Math.max(Math.abs(x), Math.abs(z)), rd = roadDist('bosque', x, z), nz = fbm(x / 24, z / 24, 13, 2);
    let dens = 0.18 + 0.72 * nz, mix = 'pine'; // menos troncos do que um bosque: o céu precisa aparecer
    if (rd < 13) dens -= 0.04; if (e > 188) continue;
    const wolf = Math.min(D(-38, -108, x, z) / 27, D(44, -92, x, z) / 25);
    if (wolf < 1) dens = 0.05; else if (wolf < 1.25) dens += 0.2;
    if (webAt(x, z)) { mix = 'dead'; dens = 0.55 + 0.4 * nz; if (D(-72, -30, x, z) < 28 || D(62, -18, x, z) < 24) dens = 0.4; }
    if (D(-34, 48, x, z) < 30) continue; if (D(-34, 48, x, z) < 42) { dens += 0.2; mix = 'old'; }
    if (D(52, 58, x, z) < 20) dens = 0.06;
    if (D(96, 104, x, z) < 42 || D(-98, 98, x, z) < 33) continue;
    if (D(96, 104, x, z) < 56 || D(-98, 98, x, z) < 46) mix = 'old';
    const ar = D(0, 150, x, z); if (ar < 37.5 || (Math.abs(x) < 24 && z > 174)) continue; if (ar < 52) { mix = 'dead'; dens = 0.72; }
    if (D(4, -148, x, z) < 17) continue;
    if (e > 176) { dens = 0.4; if (mix === 'dead' && ar > 60) mix = 'pine'; sc *= 1.15; }
    if (k > dens || open(x, z)) continue;
    let p;
    if (mix === 'pine') p = t < 0.27 ? 'tree_pine_a' : t < 0.5 ? 'tree_pine_b' : t < 0.6 ? 'tree_twisted' : t < 0.76 ? 'tree_dead_a' : t < 0.88 ? 'tree_dead_b' : 'tree_dead_c';
    else if (mix === 'dead') p = t < 0.3 ? 'tree_dead_a' : t < 0.58 ? 'tree_dead_b' : t < 0.84 ? 'tree_dead_c' : t < 0.93 ? 'tree_twisted' : 'tree_pine_b';
    else p = t < 0.3 ? 'tree_twisted' : t < 0.55 ? 'tree_dead_b' : t < 0.8 ? 'tree_pine_a' : 'tree_dead_a';
    const big = p === 'tree_twisted' ? 1.9 : 1;
    if (!free(x, z, big * 1.15, big > 1.5 ? 4.6 : p.startsWith('tree_pine') ? 5.6 : 3.7)) continue;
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
    if (t < 0.25) p = 'fern'; else if (t < 0.3) p = 'thorn_coil'; else if (t < 0.34) p = rng() < 0.5 ? 'hand_ground_a' : 'hand_ground_b'; else if (t < 0.355) p = 'monolith_gold'; else if (t < 0.37) p = 'cage_hanging'; else if (t < 0.385) p = 'rune_stone'; else if (t < 0.6) p = web ? 'bone_pile' : 'bush_a'; else if (t < 0.74) p = 'bush_b';
    else if (t < 0.83) p = 'rock_a'; else if (t < 0.875) p = 'rock_b'; else if (t < 0.89) p = 'rock_c'; else if (t < 0.91) p = 'log_fallen'; else if (t < 0.935) p = 'tree_stump';
    else p = patch > 0.42 ? (t < 0.975 ? 'mushroom_glow_a' : 'mushroom_glow_b') : 'fern';
    if (p === 'bone_pile' && rng() < 0.7) p = 'fern';
    const soft = PROPS[p].col.length === 0;
    if (!free(x, z, soft ? 0.5 : p === 'rock_c' || p === 'log_fallen' || p === 'thorn_coil' ? 2.5 : 1.1, soft ? 2.3 : 3.3)) continue;
    add(p, x, z, rot, sc);
    if (p.startsWith('mushroom')) for (let i = 0, n = 1 + (rng() * 3 | 0); i < n; i++) { const a = rng() * 6.28, r = 0.6 + rng() * 0.7; add('mushroom_glow_a', x + Math.cos(a) * r, z + Math.sin(a) * r, rng() * 6, 0.4 + rng() * 0.6, { dim: 1 }); }
  }
  // pináculos subindo do abismo em volta do jardim
  for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 + 0.12, k = 208 / Math.max(Math.abs(Math.sin(a)), Math.abs(Math.cos(a))), x = Math.sin(a) * k, z = Math.cos(a) * k; add('spire_black', x, z, rng() * 6, 1.5 + rng() * 0.9, { y: 4, solid: 0 }); }
  return out;
}

const SLIM = new Set(['root_spike', 'root_arch', 'ruin_arch', 'portal_arch', 'lamp_post', 'lantern_post', 'banner_pole', 'signpost', 'ruin_pillar', 'statue_knight', 'fence_iron', 'fence_broken', 'ribcage_giant', 'eye_stalk', 'cage_hanging', 'eye_obelisk', 'mirror_tall', 'door_lone']);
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
