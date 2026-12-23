// Decoração instanciada. Uma InstancedMesh por prop (1 draw call, brilho incluído por atributo) preenchida a cada
// deslocamento da câmera só com as instâncias visíveis (frustum alargado + distância por tipo): poucos draw calls E
// culling por instância, melhor do que dividir cada prop em blocos fixos.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { assets } from '../assets.js';
import { PROPS } from '../../shared/data/decor.js';
import { makeRng, hashStr } from '../../shared/util.js';
import { U, pick, LIGHT_GLSL } from './uniforms.js';

const KIT = { hub: 'kit_hub', forest: 'kit_forest' };
const VIS_Q = { low: 0.66, medium: 1, high: 1.25 };
const srcCache = new Map(); // prop -> {geo, real, box, glow:[Vector3...]}

// ---------------------------------------------------------------- geometrias
function paint(geo, hex, glow = 0, grad = 0.55) {
  geo = geo.index ? geo.toNonIndexed() : geo; geo.deleteAttribute('uv'); geo.computeVertexNormals(); geo.computeBoundingBox();
  const p = geo.attributes.position, n = p.count, col = new Float32Array(n * 3), g = new Float32Array(n), c = new THREE.Color(hex), b = geo.boundingBox, h = Math.max(0.01, b.max.y - b.min.y), rng = makeRng(n + hex);
  for (let i = 0; i < n; i += 3) { const j = 0.88 + rng() * 0.24; for (let k = i; k < i + 3; k++) { const t = (p.getY(k) - b.min.y) / h, s = j * (1 - grad + grad * 1.5 * t); col[k * 3] = c.r * s; col[k * 3 + 1] = c.g * s; col[k * 3 + 2] = c.b * s; g[k] = glow; } }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setAttribute('aGlow', new THREE.BufferAttribute(g, 1));
  return geo;
}
const at = (g, x, y, z, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z));

const PI2 = Math.PI;
/** lírio-aranha: pétalas finas recurvadas e estames longos */
function flower() {
  const P = [], C = [], tri = (a, b, c, ca, cb, cc) => { P.push(...a, ...b, ...c); C.push(...ca, ...cb, ...cc); }, st = [0.05, 0.03, 0.03], lo = [0.2, 0.004, 0.006], hi = [0.85, 0.03, 0.03], ti = [1, 0.3, 0.12];
  tri([-0.014, 0, 0], [0.014, 0, 0], [0, 0.62, 0], st, st, st); tri([0, 0, -0.014], [0, 0, 0.014], [0, 0.62, 0], st, st, st);
  for (let i = 0; i < 7; i++) { const a = i * 0.8976, c = Math.cos(a), s = Math.sin(a), w = 0.036, L = (r, y, k) => [c * r - s * k, y, s * r + c * k]; const b0 = L(0.02, 0.6, 0), m0 = L(0.17, 0.72, -w), m1 = L(0.17, 0.72, w), e = L(0.27, 0.56, 0); tri(b0, m0, m1, lo, hi, hi); tri(m0, e, m1, hi, hi, hi); if (i % 2 === 0) { const q = a + 0.45, x = Math.cos(q), z = Math.sin(q); tri([0, 0.6, 0], [x * 0.2 - z * 0.008, 0.8, z * 0.2 + x * 0.008], [x * 0.3, 0.92, z * 0.3], lo, hi, ti); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); g.setAttribute('aGlow', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3), 1)); return g;
}
/** Substituto simples enquanto o modelo real não existe: tamanho e cor aproximados de docs/ART.md. */
function placeholder(name) {
  const P = PROPS[name], [w, h, d] = P.dim, t = P.tint, parts = [], B = (x, y, z, a, b, c, col = t, gl = 0) => parts.push(paint(at(new THREE.BoxGeometry(a, b, c), x, y, z), col, gl)), C = (x, y, z, r0, r1, hh, s, col = t, gl = 0) => parts.push(paint(at(new THREE.CylinderGeometry(r0, r1, hh, s), x, y, z), col, gl));
  if (name === 'flower_blood') return flower();
  if (name === 'hand_colossal' || /hand_ground/.test(name)) { const k = h / 12; parts.push(paint(at(new THREE.CylinderGeometry(1.9 * k, 2.4 * k, 4.6 * k, 7), 0, 2.2 * k, 0), t), paint(at(new THREE.BoxGeometry(5 * k, 3.6 * k, 1.9 * k), 0, 5.6 * k, 0.1 * k), t)); for (let i = 0; i < 5; i++) { const th = i === 4, x = th ? 3 : -1.9 + i * 1.27, L = th ? 2.4 : 2.5 + Math.sin(i * 1.2) * 0.7, b = th ? 4.4 : 7.2; parts.push(paint(at(new THREE.CylinderGeometry(0.5 * k, 0.62 * k, L * k, 5).translate(0, (L / 2) * k, 0), x * k, b * k, 0, 0.12, 0, th ? -0.7 : -x * 0.06), t), paint(at(new THREE.CylinderGeometry(0.2 * k, 0.5 * k, L * k, 5).translate(0, (L / 2) * k, 0), (x + (th ? L * 0.62 : x * 0.06 * L * 0.3)) * k, (b + L * (th ? 0.75 : 0.98)) * k, L * 0.12 * k, 0.75, 0, th ? -0.2 : 0), t)); } }
  else if (name === 'stair_floating') for (let i = 0; i < 12; i++) B(0, i * 0.33 + 0.1, -2.75 + i * 0.5, w, 0.34 + (i % 3) * 0.2, 0.52);
  else if (name === 'door_lone') { for (const s2 of [-1, 1]) B(s2 * 1.15, h * 0.45, 0, 0.3, h * 0.9, 0.5); B(0, h * 0.95, 0, 2.7, 0.35, 0.55); B(0.1, h * 0.45, -0.05, 1.7, h * 0.84, 0.06, 0xffd890, 1); B(-0.55, h * 0.45, 0.4, 1.1, h * 0.84, 0.1); }
  else if (/obelisk|monolith/.test(name)) { parts.push(paint(at(new THREE.CylinderGeometry(w * 0.22, w * 0.6, h * 0.88, 4), 0, h * 0.44, 0, 0, 0.785), t), paint(at(new THREE.ConeGeometry(w * 0.22, h * 0.12, 4), 0, h * 0.94, 0, 0, 0.785), t)); if (name === 'eye_obelisk') parts.push(paint(at(new THREE.SphereGeometry(0.42, 8, 6).scale(1.2, 0.7, 0.4), 0, 4.4, 0.42), 0xffc860, 1)); else B(0.1, h * 0.42, w * 0.38, 0.08, h * 0.6, 0.1, 0xffb040, 1); }
  else if (name === 'statue_weeping' || name === 'statue_knight') { C(0, h * 0.08, 0, w * 0.42, w * 0.5, h * 0.16, 8, 0x2c282a); C(0, h * 0.46, 0, w * 0.17, w * 0.38, h * 0.62, 8); parts.push(paint(at(new THREE.SphereGeometry(h * 0.075, 8, 6).scale(1, 1.35, 1), 0, h * 0.86, 0.05), t)); B(0, h * 0.62, w * 0.2, w * 0.3, h * 0.05, 0.3); if (name === 'statue_weeping') for (const s2 of [-1, 1]) B(s2 * 0.12, h * 0.76, h * 0.077, 0.05, h * 0.22, 0.05, 0xd01414, 1); }
  else if (name === 'candle_field' || /mushroom/.test(name)) { const r = makeRng(hashStr(name)), n = name === 'candle_field' ? 26 : 6; for (let i = 0; i < n; i++) { const a = r() * 6.28, q = Math.sqrt(r()) * w * 0.48, ch = 0.12 + r() * h * 0.6; C(Math.cos(a) * q, ch / 2, Math.sin(a) * q, 0.045, 0.055, ch, 5, 0xc8b89a); parts.push(paint(at(new THREE.ConeGeometry(0.035, 0.13, 4), Math.cos(a) * q, ch + 0.07, Math.sin(a) * q), 0xffc060, 1)); } }
  else if (name === 'chain_censer') { for (let i = 0; i < 22; i++) parts.push(paint(at(new THREE.TorusGeometry(0.16, 0.045, 3, 6).scale(0.7, 1.5, 0.7), 0, 3.4 + i * 0.49, 0, 0, i % 2 ? 1.57 : 0), t)); C(0, 2.5, 0, 0.14, 0.34, 0.6, 6, 0x8a6428); C(0, 2.12, 0, 0.3, 0.12, 0.2, 6, 0xffb040, 1); }
  else if (name === 'ruin_floating') { for (const s2 of [-1, 1]) B(s2 * 2.8, -0.8, 0, 1.3, 5.2, 1.6); for (let i = 0; i < 7; i++) { const a = (i / 6) * PI2; B(Math.cos(a) * 2.8, 1.8 + Math.sin(a) * 2.4, 0, 1.3, 1.5, 1.5); } parts.push(paint(at(new THREE.ConeGeometry(3.2, 2.6, 6).rotateX(Math.PI), -1, -4.2, 0), t)); }
  else if (name === 'spire_black') { C(0, h * 0.22, 0, 2.2, 3.3, h * 0.44, 8); C(0, h * 0.72, 0, 0, 2, h * 0.56, 8); for (let i = 0; i < 4; i++) { const a = i * 1.571 + 0.785; C(Math.cos(a) * 2.9, h * 0.22, Math.sin(a) * 2.9, 0.35, 0.6, h * 0.44, 5); C(Math.cos(a) * 2.9, h * 0.52, Math.sin(a) * 2.9, 0, 0.5, h * 0.16, 5); B(Math.cos(a + 0.785) * 2.35, h * 0.3, Math.sin(a + 0.785) * 2.35, 0.5, 3, 0.5, 0xffb850, 1); } }
  else if (name === 'mirror_tall') { parts.push(paint(at(new THREE.CylinderGeometry(w * 0.5, w * 0.5, 0.16, 14).rotateX(Math.PI / 2).scale(1, 2, 1), 0, h * 0.5, 0), 0x9a7434), paint(at(new THREE.CylinderGeometry(w * 0.42, w * 0.42, 0.05, 14).rotateX(Math.PI / 2).scale(1, 2, 1), 0, h * 0.5, 0.09), 0x8a7a60, 1)); }
  else if (name === 'face_buried') { parts.push(paint(at(new THREE.SphereGeometry(4, 12, 9).scale(0.92, 1.15, 0.85), 0, 1.6, 0, -0.35), t), paint(at(new THREE.ConeGeometry(0.7, 2.6, 4), 0, 2.4, 3.3, -0.35), t), paint(at(new THREE.SphereGeometry(0.62, 8, 6).scale(1.3, 0.7, 0.5), 1.4, 3.4, 2.75), 0xffc050, 1), paint(at(new THREE.SphereGeometry(0.62, 8, 6).scale(1.3, 0.3, 0.5), -1.4, 3.4, 2.75), 0x2a2224)); }
  else if (name === 'cage_hanging') { C(0, h * 0.5, 0, 0.08, 0.13, h, 5); B(0.5, h * 0.96, 0, 1.1, 0.1, 0.1); for (let i = 0; i < 6; i++) B(0.9 + Math.cos(i * 1.047) * 0.42, 2.7, Math.sin(i * 1.047) * 0.42, 0.05, 1.3, 0.05); C(0.9, 3.5, 0, 0, 0.5, 0.4, 6); C(0.9, 2.25, 0, 0.06, 0.07, 0.3, 5, 0xc8b89a); C(0.9, 2.5, 0, 0, 0.05, 0.2, 4, 0xffc060, 1); }
  else if (name === 'thorn_coil') for (let i = 0; i < 4; i++) parts.push(paint(at(new THREE.TorusGeometry(0.75, 0.07, 4, 9), -1 + i * 0.65, 0.7, 0, 0, 1.2 + i * 0.2), t));
  else if (name === 'rock_floating') parts.push(paint(new THREE.OctahedronGeometry(1, 0).scale(1.1, 2, 0.9), t));
  else if (name === 'ribcage_giant') { for (let i = 0; i < 6; i++) for (const s2 of [-1, 1]) for (let j = 0; j < 5; j++) { const a0 = j * 0.32, a1 = a0 + 0.32, X = (a) => Math.cos(a) * 4.6, Y = (a) => Math.sin(a) * 7.8; const dx = X(a1) - X(a0), dy = Y(a1) - Y(a0); parts.push(paint(at(new THREE.CylinderGeometry(0.2, 0.26, Math.hypot(dx, dy) * 1.08, 5), s2 * (X(a0) + dx / 2), Y(a0) + dy / 2, -3.6 + i * 1.44, 0, 0, s2 * Math.atan2(-dx, dy)), t)); } B(0, 7.9, 0, 0.7, 0.6, 8.4); }
  else if (name === 'eye_stalk') { C(0, h * 0.42, 0, 0.05, 0.1, h * 0.84, 5); parts.push(paint(at(new THREE.SphereGeometry(0.2, 7, 5), 0, h * 0.9, 0), 0xb8a890), paint(at(new THREE.SphereGeometry(0.13, 6, 5), 0, h * 0.9, 0.1), 0xffc050, 1)); }
  else if (P.tree === 2) { C(0, h * 0.12, 0, 0.2, 0.35, h * 0.25, 5, 0x2b2422); for (let i = 0; i < 4; i++) C(0, h * (0.28 + i * 0.19), 0, 0, (w / 2) * (1 - i * 0.2), h * 0.32, 7); }
  else if (P.tree) { C(0, h * 0.3, 0, 0.18, P.tree === 3 ? 0.9 : 0.42, h * 0.6, 6); const r = makeRng(hashStr(name)); for (let i = 0; i < 7; i++) { const a = r() * 6.28, l = h * (0.25 + r() * 0.2); parts.push(paint(at(new THREE.CylinderGeometry(0.02, 0.13, l, 4).translate(0, l / 2, 0), 0, h * (0.35 + r() * 0.22), 0, Math.cos(a) * 0.9, 0, Math.sin(a) * 0.9), t)); } if (P.tree === 3) for (let i = 0; i < 4; i++) { const a = i * 1.6; parts.push(paint(at(new THREE.IcosahedronGeometry(2, 0), Math.cos(a) * 2.6, h * 0.8 + (i % 2), Math.sin(a) * 2.6), t)); } }
  else if (/rock|bush|bone|hay/.test(name)) parts.push(paint(at(new THREE.IcosahedronGeometry(0.5, name === 'rock_c' ? 1 : 0).scale(w, h * 1.3, d), 0, h * 0.42, 0), t));
  else if (/fern|reed/.test(name)) { for (let i = 0; i < 5; i++) { const a = i * 1.26; parts.push(paint(at(new THREE.ConeGeometry(0.06, h, 3).translate(0, h / 2, 0), 0, 0, 0, Math.cos(a) * 0.6, 0, Math.sin(a) * 0.6), t)); } }
  else if (name === 'gate_arch') { for (const s of [-1, 1]) { B(s * 6.6, 5, 0, 4.2, 10, 4.4); parts.push(paint(at(new THREE.ConeGeometry(3.2, 3.6, 4), s * 6.6, 11.6, 0, 0, 0.785), 0x2c3140)); B(s * 5.2, 3.4, 2.4, 0.3, 0.6, 0.3, 0xffa040, 1); } B(0, 8.4, 0, 9.4, 2.6, 3); }
  else if (/arch/.test(name)) { for (const s of [-1, 1]) B(s * (w / 2 - 0.5), h * 0.42, 0, 0.9, h * 0.84, d * 0.7); B(0, h * 0.9, 0, w, h * 0.18, d * 0.75); if (name === 'portal_arch') for (const s of [-1, 1]) B(s * (w / 2 - 0.5), h * 0.45, d * 0.36, 0.16, h * 0.5, 0.06, 0xffc060, 1); }
  else if (/house|crypt|apoth|forge/.test(name)) { B(0, h * 0.3, 0, w * 0.86, h * 0.6, d * 0.86); parts.push(paint(at(new THREE.ConeGeometry(w * 0.72, h * 0.42, 4), 0, h * 0.8, 0, 0, 0.785), 0x2b3040)); const g = name === 'forge' ? 0xff5a14 : name === 'crypt' ? 0xffc060 : 0xffa94d; for (const s of [-1, 1]) B(s * w * 0.22, h * 0.26, d * 0.435, 0.8, 1.1, 0.08, g, 1); }
  else if (/tower/.test(name)) { C(0, h * 0.37, 0, w / 2, w / 2 + 0.3, h * 0.74, 10); C(0, h * 0.87, 0, 0, w * 0.6, h * 0.28, 10, 0x2c3140); B(0, h * 0.5, w / 2, 0.3, 1.2, 0.2, 0xffa040, 1); }
  else if (/lamp|lantern/.test(name)) { const lx = name === 'lantern_post' ? 0.5 : 0; C(0, h * 0.45, 0, 0.06, 0.09, h * 0.9, 5); B(lx, P.lum[0].y, 0, 0.3, 0.42, 0.3, 0xffa040, 1); if (lx) B(0.25, h * 0.9, 0, 0.7, 0.08, 0.08); }
  else if (/campfire|brazier/.test(name)) { C(0, h * 0.12, 0, w * 0.42, w / 2, h * 0.24, 9); if (/braz/.test(name)) C(0, h * 0.6, 0, 1.3, 0.7, h * 0.4, 8, 0x26272e); C(0, name === 'campfire' ? 0.2 : h * 0.8, 0, w * 0.16, w * 0.18, 0.2, 7, 0xff6a1e, 1); }
  else if (/spike|spire/.test(name)) parts.push(paint(at(new THREE.ConeGeometry(w / 2, h, 5), 0, h / 2, 0), t));
  else if (name === 'throne_roots') { C(0, h * 0.35, 0, 2, 5, h * 0.7, 7); for (let i = -4; i <= 4; i++) if (i) parts.push(paint(at(new THREE.ConeGeometry(1.1, h * (1.1 - Math.abs(i) * 0.12), 5).translate(0, h * 0.4, 0), i * 1.7, 0, 0, 0, 0, -i * 0.13), t)); }
  else if (name === 'tent') parts.push(paint(at(new THREE.ConeGeometry(w * 0.72, h, 4), 0, h / 2, 0, 0, 0.785), t));
  else if (/banner/.test(name)) { C(0, h / 2, 0, 0.05, 0.08, h, 5, 0x2b2422); B(0.5, h * 0.62, 0, 1, h * 0.5, 0.05); }
  else B(0, h / 2, 0, w, h, d);
  return mergeGeometries(parts);
}

/** Junta as malhas de um prop do glTF em uma geometria só: position, normal, color (rgb), aGlow. */
function fromModel(node) {
  const parts = []; node.updateWorldMatrix(true, true); const inv = new THREE.Matrix4().copy(node.matrixWorld).invert(), m4 = new THREE.Matrix4();
  // mantém escala/rotação próprias do nó raiz do prop, descarta só a posição
  const self = new THREE.Matrix4().compose(new THREE.Vector3(), node.quaternion, node.scale);
  node.traverse((o) => {
    if (!o.isMesh) return;
    const src = o.geometry, g = new THREE.BufferGeometry(), n = src.attributes.position.count, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3).fill(0.5), G = new Float32Array(n);
    const p = src.attributes.position, nn = src.attributes.normal, c = src.attributes.color, glow = /glow/.test(o.material?.name || '') || /__glow/.test(o.name) ? 1 : 0;
    for (let i = 0; i < n; i++) { P[i * 3] = p.getX(i); P[i * 3 + 1] = p.getY(i); P[i * 3 + 2] = p.getZ(i); if (nn) { N[i * 3] = nn.getX(i); N[i * 3 + 1] = nn.getY(i); N[i * 3 + 2] = nn.getZ(i); } if (c) { C[i * 3] = c.getX(i); C[i * 3 + 1] = c.getY(i); C[i * 3 + 2] = c.getZ(i); } G[i] = glow; }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aGlow', new THREE.BufferAttribute(G, 1));
    g.setIndex(src.index ? src.index.clone() : [...Array(n).keys()]);
    if (!nn) g.computeVertexNormals();
    g.applyMatrix4(m4.multiplyMatrices(self, inv).multiply(o.matrixWorld)); parts.push(g);
  });
  return parts.length ? mergeGeometries(parts) : null;
}

export function propSource(name) {
  const P = PROPS[name], node = assets.prop(KIT[P.kit], name); let s = srcCache.get(name);
  if (s && (s.real || !node)) return s;
  const geo = (node && fromModel(node)) || placeholder(name); geo.computeBoundingBox(); geo.computeBoundingSphere();
  // aglomerados do brilho: usados para ancorar halos no lugar certo
  const glow = [], g = geo.attributes.aGlow, p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) if (g.getX(i) > 0.5) glow.push(new THREE.Vector3().fromBufferAttribute(p, i));
  s = { geo, real: !!node, box: geo.boundingBox, glow, tris: (geo.index ? geo.index.count : p.count) / 3 };
  srcCache.set(name, s); return s;
}

// ---------------------------------------------------------------- material
export function propMaterial({ tall = 0, sway = 0, web = 0, dim = 1, float = 0, swing = 0 } = {}) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, color: new THREE.Color(dim, dim, dim), side: web || sway > 1.2 ? THREE.DoubleSide : THREE.FrontSide }), uSway = { value: sway };
  m.defines = {}; if (tall) m.defines.SEE_THROUGH = 1; if (float) m.defines.FLOATING = float.toFixed(2); if (swing) m.defines.SWING = swing.toFixed(3);
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, pick('uHalf', 'uFlick', 'uLight', 'uTime', 'uWind', 'uPlayer', 'uMoonCol', 'uGold', 'uSunAt'), { uSway });
    s.vertexShader = s.vertexShader.replace('void main() {', /* glsl */`
      attribute float aGlow; varying float vGlow; varying vec3 vWarm; varying float vTone; uniform float uTime, uWind, uSway;
      #ifdef SEE_THROUGH
        varying vec3 vEye; varying vec3 vPl; uniform vec3 uPlayer;
      #endif
      ${LIGHT_GLSL}
      void main() {`)
      .replace('#include <begin_vertex>', /* glsl */`#include <begin_vertex>
        vec3 iPos = instanceMatrix[3].xyz; float iS = length( instanceMatrix[0].xyz );
        float ph = iPos.x * 0.21 + iPos.z * 0.17;
        #ifdef FLOATING // à deriva: sobe, desce e gira muito devagar
          { float fa = 0.22 * sin( uTime * 0.11 + ph * 3.0 ), fc = cos( fa ), fs = sin( fa ); transformed.xz = vec2( transformed.x * fc + transformed.z * fs, transformed.z * fc - transformed.x * fs ); transformed.y += FLOATING * sin( uTime * 0.37 + ph * 4.0 ); }
        #endif
        #ifdef SWING // pêndulo preso no alto
          { float fl = 14.0 - transformed.y; transformed.x += fl * SWING * sin( uTime * 0.62 + ph * 4.0 ); transformed.z += fl * SWING * 0.7 * cos( uTime * 0.51 + ph * 3.0 ); }
        #endif
        float gust = sin( uTime * 0.9 + ph ) + 0.5 * sin( uTime * 2.3 + ph * 2.7 );
        float bend = uSway * uWind * transformed.y * transformed.y * iS;
        transformed.x += bend * gust * 0.0016 + uSway * uWind * sin( uTime * 3.1 + position.x * 2.0 + position.y * 1.3 + ph * 5.0 ) * 0.012 * step( 0.5, transformed.y );
        transformed.z += bend * cos( uTime * 0.7 + ph * 1.3 ) * 0.0012;`)
      .replace('#include <project_vertex>', /* glsl */`#include <project_vertex>
        vec3 wPos = ( instanceMatrix * vec4( transformed, 1.0 ) ).xyz;
        vec3 wN = normalize( mat3( instanceMatrix ) * objectNormal );
        vGlow = aGlow; vTone = 0.86 + 0.28 * fract( sin( dot( iPos.xz, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
        vWarm = worldGlow( wPos, wN, iPos.y );
        #ifdef SEE_THROUGH
          vEye = mvPosition.xyz; vPl = ( viewMatrix * vec4( uPlayer + vec3( 0.0, 1.1, 0.0 ), 1.0 ) ).xyz;
        #endif`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', /* glsl */`
      varying float vGlow; varying vec3 vWarm; varying float vTone; uniform float uFlick; uniform vec3 uMoonCol, uGold, uSunAt;
      #ifdef SEE_THROUGH
        varying vec3 vEye; varying vec3 vPl;
      #endif
      void main() {
      #ifdef SEE_THROUGH
      { // o que estiver entre a câmera e o jogador vira trama pontilhada
        float pd = length( vPl ); vec3 d = vPl / max( pd, 0.001 ); float t = dot( vEye, d );
        float a = smoothstep( 0.7, 3.2, length( vEye ) ); // colado na câmera também esmaece
        if ( t > 0.0 && t < pd - 0.9 ) {
          float r = length( vEye - d * t ), lim = 0.35 + 1.5 * t / pd;
          float b = max( smoothstep( lim * 0.55, lim * 1.25, r ), 0.12 ); a = min( a, max( b, smoothstep( pd - 2.2, pd - 0.9, t ) ) );
        }
        if ( a < 1.0 ) {
          float dn = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
          if ( dn > a ) discard;
        }
      }
      #endif`)
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= mix( vTone, 1.0, vGlow );')
      .replace('#include <emissivemap_fragment>', /* glsl */`
        // contraluz: a coroa do sol negro acende as bordas de quem está entre ela e a câmera
        float rim = 1.0 - abs( dot( normal, normalize( vViewPosition ) ) ); rim *= rim * rim; vec3 sunV = mat3( viewMatrix ) * uSunAt; float back = pow( max( dot( -normalize( vViewPosition ), sunV ), 0.0 ), 2.0 );
        totalEmissiveRadiance += ( diffuseColor.rgb * ( vWarm + uMoonCol * rim * 0.7 ) + uGold * rim * back * ( 0.03 + diffuseColor.rgb * 0.8 ) ) * ( 1.0 - vGlow );`)
      .replace('#include <opaque_fragment>', 'outgoingLight = mix( outgoingLight, diffuseColor.rgb * 1.3 * mix( 1.0, uFlick, 0.6 ), vGlow );\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'vdc-prop-' + JSON.stringify(m.defines);
  return m;
}

// ---------------------------------------------------------------- campo de decoração
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _s = new THREE.Vector3(), _p = new THREE.Vector3(), _ax = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);

export function itemMatrix(it, y, out) {
  _q.setFromAxisAngle(UP, it.rot);
  if (it.lean) { _ax.set(Math.cos(it.leanDir), 0, -Math.sin(it.leanDir)); _q.premultiply(_q2.setFromAxisAngle(_ax, it.lean)); }
  _s.set(it.scale * (it.sx || 1), it.scale, it.scale); _p.set(it.x, y + (it.y || 0), it.z);
  return out.compose(_p, _q, _s);
}
/** quanto afundar para não flutuar em terreno inclinado */
function sink(it, hAt) {
  const P = PROPS[it.prop], r = Math.min(3.2, Math.max(P.dim[0], P.dim[2]) * 0.4 * it.scale) * (P.tree ? 0.22 : 1), h = hAt(it.x, it.z);
  if (it.prop === 'flagstone' || it.y > 1) return h;
  const lo = Math.min(h, hAt(it.x + r, it.z), hAt(it.x - r, it.z), hAt(it.x, it.z + r), hAt(it.x, it.z - r));
  return h + (lo - h) * 0.85 - (P.tree ? 0.06 : 0);
}

export function buildProps(decor, hAt) {
  const byProp = new Map();
  for (const it of decor) { let l = byProp.get(it.prop); if (!l) byProp.set(it.prop, l = []); l.push(it); }
  const group = new THREE.Group(); group.name = 'decoracao'; const sets = [];
  for (const [name, items] of byProp) {
    const src = propSource(name), P = PROPS[name], n = items.length, mats = new Float32Array(n * 16), sph = new Float32Array(n * 4), bs = src.geo.boundingSphere;
    items.forEach((it, i) => {
      const y = sink(it, hAt); it._y = y; itemMatrix(it, y, _m).toArray(mats, i * 16);
      _p.copy(bs.center).applyMatrix4(_m); sph[i * 4] = _p.x; sph[i * 4 + 1] = _p.y; sph[i * 4 + 2] = _p.z; sph[i * 4 + 3] = bs.radius * it.scale * Math.max(1, it.sx || 1);
    });
    const mat = propMaterial({ dim: P.dimmer || 1, tall: P.tall, sway: P.sway || 0, float: P.float, swing: P.swing, web: name === 'web_cluster' || name === 'banner_pole' || name === 'fern' });
    const mesh = new THREE.InstancedMesh(src.geo, mat, n); mesh.name = name; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.count = 0; mesh.visible = false;
    if (name === 'flagstone') { mat.polygonOffset = true; mat.polygonOffsetFactor = -1; }
    mesh.renderOrder = P.tall ? 0 : 1; group.add(mesh);
    sets.push({ name, items, mesh, mats, sph, n, vis: P.vis, tris: src.tris, src });
  }
  return { group, sets, byProp };
}

const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), wide = new THREE.PerspectiveCamera(), last = { x: 1e9, y: 0, z: 0, d: new THREE.Vector3(), q: '' };
const _d = new THREE.Vector3();
export function resetCull() { last.x = 1e9; }
/** Atualiza as instâncias visíveis quando a câmera se moveu/girou o bastante. */
export function cullProps(field, cam, quality) {
  cam.getWorldDirection(_d); const p = cam.matrixWorld.elements, x = p[12], y = p[13], z = p[14];
  const moved = (x - last.x) ** 2 + (y - last.y) ** 2 + (z - last.z) ** 2;
  if (moved < 0.36 && _d.dot(last.d) > 0.9985 && last.q === quality + cam.aspect) return false;
  last.x = x; last.y = y; last.z = z; last.d.copy(_d); last.q = quality + cam.aspect;
  const kq = VIS_Q[quality] || 1;
  wide.fov = Math.min(cam.fov + 7, 120); wide.aspect = cam.aspect * 1.04; wide.near = 0.1; wide.far = 400; wide.updateProjectionMatrix();
  fr.setFromProjectionMatrix(pm.multiplyMatrices(wide.projectionMatrix, cam.matrixWorldInverse));
  const pl = fr.planes;
  for (const s of field.sets) {
    const R = s.vis * kq, R2 = R * R, F = R * 0.82, F2 = F * F, a = s.mesh.instanceMatrix.array; let k = 0;
    for (let i = 0; i < s.n; i++) {
      const j = i * 4, sx = s.sph[j], sy = s.sph[j + 1], sz = s.sph[j + 2], sr = s.sph[j + 3] + 0.7, d2 = (sx - x) ** 2 + (sz - z) ** 2;
      if (d2 > R2) continue;
      let ok = true; for (let q = 0; q < 5; q++) { const P = pl[q === 4 ? 5 : q]; if (P.normal.x * sx + P.normal.y * sy + P.normal.z * sz + P.constant < -sr) { ok = false; break; } }
      if (!ok) continue;
      const o = i * 16, t = k * 16; for (let q = 0; q < 16; q++) a[t + q] = s.mats[o + q];
      if (d2 > F2) { const f = 1 - (Math.sqrt(d2) - F) / (R - F); for (let q = 0; q < 11; q++) a[t + q] *= f; }
      k++;
    }
    s.mesh.count = k; s.mesh.visible = k > 0;
    if (k) { const im = s.mesh.instanceMatrix; im.clearUpdateRanges(); im.addUpdateRange(0, k * 16); im.needsUpdate = true; }
  }
  return true;
}

// ---------------------------------------------------------------- sombras de luar assadas
/** Desenha (uma vez) todos os props achatados na direção do luar + discos de contato numa textura da zona. */
export function bakeShadows(renderer, field, colliders, half, moonDir, size) {
  const rt = new THREE.WebGLRenderTarget(size, size, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat });
  const scene = new THREE.Scene(), cam = new THREE.Camera(), k = Math.min(1.7, Math.hypot(moonDir.x, moonDir.z) / moonDir.y), l = Math.hypot(moonDir.x, moonDir.z);
  const dir = new THREE.Vector2((-moonDir.x / l) * k, (-moonDir.z / l) * k);
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { uHalf: U.uHalf, uDir: { value: dir } },
    vertexShader: 'uniform float uHalf; uniform vec2 uDir; void main(){ vec3 p = ( instanceMatrix * vec4( position, 1.0 ) ).xyz; vec2 q = p.xz + uDir * max( p.y - instanceMatrix[3].y, 0.0 ); gl_Position = vec4( q / uHalf, 0.0, 1.0 ); }',
    fragmentShader: 'void main(){ gl_FragColor = vec4( 0.0, 1.0, 1.0, 1.0 ); }' });
  const tmp = [];
  for (const s of field.sets) { if (PROPS[s.name].dim[1] < 0.9 || PROPS[s.name].float || /spire_black|chain|reed|web|grass|fern/.test(s.name)) continue; const im = new THREE.InstancedMesh(s.src.geo, mat, s.n); im.instanceMatrix.array.set(s.mats); im.frustumCulled = false; scene.add(im); tmp.push(im); }
  // contato
  const cm = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MinEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { uHalf: U.uHalf },
    vertexShader: 'uniform float uHalf; varying vec2 v; varying float vR; void main(){ v = position.xy; vR = instanceMatrix[0].x; vec2 q = vec2( instanceMatrix[3].x, instanceMatrix[3].z ) + position.xy * ( vR * 1.25 + 0.9 ); gl_Position = vec4( q / uHalf, 0.0, 1.0 ); }',
    fragmentShader: 'varying vec2 v; varying float vR; void main(){ float d = length( v ) * ( vR * 1.25 + 0.9 ); float a = smoothstep( vR * 0.7, vR * 1.25 + 0.9, d ); gl_FragColor = vec4( 1.0, mix( 0.4, 1.0, a ), 1.0, 1.0 ); }' });
  const quad = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), cm, colliders.length); quad.frustumCulled = false;
  colliders.forEach((c, i) => { _m.makeScale(c.r, c.r, c.r).setPosition(c.x, 0, c.z); quad.setMatrixAt(i, _m); }); quad.material.side = THREE.DoubleSide; scene.add(quad); tmp.push(quad);
  const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha(), old = renderer.getRenderTarget(), ar = renderer.autoClear;
  renderer.setRenderTarget(rt); renderer.setClearColor(0xffffff, 1); renderer.autoClear = true; renderer.clear(); renderer.render(scene, cam); renderer.setRenderTarget(old); renderer.setClearColor(cc, ca); renderer.autoClear = ar;
  for (const o of tmp) o.dispose(); mat.dispose(); cm.dispose(); quad.geometry.dispose();
  return rt;
}
