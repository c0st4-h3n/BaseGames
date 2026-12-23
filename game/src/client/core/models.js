// Modelos de personagem prontos para muitas entidades na tela.
//
// O hero.glb é modular (corpo, cabelo, peitoral, elmo, arma) e cada peça tem vários materiais: desenhado cru daria
// ~10 draw calls por herói. Aqui as peças visíveis de um visual são FUNDIDAS numa única malha com a cor escolhida
// multiplicada na cor de vértice: 1 draw call (+1 se houver partes `mat_glow`). Visuais iguais dividem a geometria.
import * as THREE from 'three';
import { assets } from '../assets.js';
import { LOOK_SKIN, LOOK_HAIR, LOOK_DYE } from '../../shared/protocol.js';

// ---------------------------------------------------------------- materiais
const rim = { value: new THREE.Color(0x5a6c96) };
export const rimColor = rim.value; // contraluz: destaca as silhuetas do fundo escuro; segue a cor da névoa

function charMaterial(emissive, boost = 1) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, emissive });
  m.name = 'char'; const uBoost = { value: boost };
  m.onBeforeCompile = (s) => {
    s.uniforms.uRim = rim; s.uniforms.uBoost = uBoost;
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', 'uniform vec3 uRim; uniform float uBoost;\nvoid main() {')
      // personagens ficam um pouco acima do cenário em luminosidade: leitura clara no escuro
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = diffuseColor.rgb * ( 1.32 - 0.62 * max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ) ) + 0.01;')
      .replace('#include <opaque_fragment>', `
        float rimF = 1.0 - saturate( dot( normalize( vViewPosition ), normal ) );
        rimF = rimF * rimF * rimF * ( 0.45 + 0.55 * saturate( normal.y + 0.35 ) );
        outgoingLight += uRim * rimF * ( 0.35 + diffuseColor.rgb * 1.6 ) * uBoost;
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'vdc-char';
  return m;
}
const glow = () => new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
function set(emissive, boost, glowTint) { const g = glow(); if (glowTint) g.color.setRGB(...glowTint); return [charMaterial(emissive, boost), g]; }
/** Estados visuais compartilhados por todas as entidades: trocar o material custa zero e não quebra o cache. */
export const LOOKS = {
  base: set(0x000000, 1),
  hover: set(0x16181d, 1.8),
  hit: set(0x9a8f86, 2.4, [1.5, 1.5, 1.5]),
  hurt: set(0x8a1a14, 1.6),
  enrage: set(0x3d0a04, 2.2, [1.7, 0.8, 0.6]),
};

/** O mundo oferece a luz falsa das tochas para personagens (world.applyLocalLight): liga uma vez, quando existir. */
let lit = false;
export function linkWorldLight(world) { if (lit || !world?.applyLocalLight) return; lit = true; for (const k in LOOKS) world.applyLocalLight(LOOKS[k][0]); }

/** Contorno (casco invertido com normais suavizadas) para o alvo e a entidade sob o cursor. */
export function outlineMaterial(color) {
  const m = new THREE.MeshBasicMaterial({ color, side: THREE.BackSide, fog: false, toneMapped: false });
  const u = { value: 0.03 }, b = { value: 0.6 }; m.userData.width = u; m.userData.back = b;
  m.onBeforeCompile = (s) => {
    s.uniforms.uWidth = u; s.uniforms.uBack = b;
    s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec3 smoothN; uniform float uWidth, uBack;\nvoid main() {')
      .replace('#include <begin_vertex>', 'vec3 transformed = position + smoothN * uWidth;')
      // profundidade empurrada para trás: só a silhueta externa aparece, sem riscos por dentro do modelo
      .replace('#include <project_vertex>', '#include <project_vertex>\nvec4 qz = projectionMatrix * vec4( mvPosition.xyz - vec3( 0.0, 0.0, uBack ), 1.0 ); gl_Position.z = qz.z / qz.w * gl_Position.w;');
  };
  m.customProgramCacheKey = () => 'vdc-outline';
  return m;
}

// ---------------------------------------------------------------- análise do glTF (uma vez por modelo)
const infos = new Map();
const _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _c = new THREE.Color();

function analyze(name) {
  const g = assets.get(name); if (!g) return null;
  let info = infos.get(name); if (info) return info;
  g.scene.updateMatrixWorld(true);
  let skel = null; g.scene.traverse((o) => { if (!skel && o.isSkinnedMesh) skel = o.skeleton; });
  info = { name, gltf: g, skel, parts: new Map(), clips: new Map(), geos: new Map(), height: 0 };
  for (const a of g.animations) info.clips.set(a.name.replace(/^.*\|/, ''), a);
  if (skel) {
    const idx = new Map(skel.bones.map((b, i) => [b.name, i]));
    const walk = (o, part) => {
      // uma malha com vários materiais vira um Group com o nome da peça e filhos numerados
      const p = part || (o.isMesh || (o.children.length && !o.isBone && o.children.every((c) => c.isMesh)) ? o.name : null);
      if (o.isMesh) { let a = info.parts.get(p); if (!a) info.parts.set(p, (a = [])); a.push(prepare(o, skel, idx)); }
      for (const c of o.children) walk(c, o.isBone || !p ? null : p);
    };
    walk(g.scene, null);
  }
  const box = new THREE.Box3().setFromObject(g.scene); info.height = box.max.y;
  infos.set(name, info);
  return info;
}

/** Converte uma malha-fonte para arrays simples no espaço de amarração do esqueleto comum. */
function prepare(mesh, skel, idx) {
  const g = mesh.geometry, pos = g.attributes.position, n = pos.count, nor = g.attributes.normal, col = g.attributes.color;
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), J = new Uint8Array(n * 4), W = new Uint16Array(n * 4);
  const rel = new THREE.Matrix4(); let rigid = -1;
  if (!mesh.isSkinnedMesh) {
    // malha solta presa a um osso: vira peso 100% naquele osso
    let b = mesh.parent; while (b && !b.isBone) b = b.parent;
    rigid = b ? idx.get(b.name) ?? 0 : 0;
    const bone = skel.bones[rigid];
    rel.copy(skel.boneInverses[rigid]).invert().multiply(_m.copy(bone.matrixWorld).invert()).multiply(mesh.matrixWorld);
  }
  const remap = mesh.isSkinnedMesh ? mesh.skeleton.bones.map((b) => idx.get(b.name) ?? 0) : null;
  const nm = new THREE.Matrix3().getNormalMatrix(rel);
  for (let i = 0; i < n; i++) {
    _v.fromBufferAttribute(pos, i); if (rigid >= 0) _v.applyMatrix4(rel); P[i * 3] = _v.x; P[i * 3 + 1] = _v.y; P[i * 3 + 2] = _v.z;
    if (nor) { _v.fromBufferAttribute(nor, i); if (rigid >= 0) _v.applyMatrix3(nm).normalize(); N[i * 3] = _v.x; N[i * 3 + 1] = _v.y; N[i * 3 + 2] = _v.z; }
    if (col) { C[i * 3] = col.getX(i); C[i * 3 + 1] = col.getY(i); C[i * 3 + 2] = col.getZ(i); } else C[i * 3] = C[i * 3 + 1] = C[i * 3 + 2] = 0.6;
    if (rigid >= 0) { J[i * 4] = rigid; W[i * 4] = 65535; } else {
      const si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
      let s = 0; for (let k = 0; k < 4; k++) s += sw.getComponent(i, k); s = s || 1;
      for (let k = 0; k < 4; k++) { J[i * 4 + k] = remap[si.getComponent(i, k)] || 0; W[i * 4 + k] = Math.round(sw.getComponent(i, k) / s * 65535); }
    }
  }
  const I = g.index ? Uint32Array.from(g.index.array) : Uint32Array.from({ length: n }, (_, i) => i);
  const mat = ((Array.isArray(mesh.material) ? mesh.material[0] : mesh.material).name || 'mat_vc').replace(/\.\d+$/, '');
  return { P, N, C, J, W, I, n, mat, S: smoothNormals(P, N, n) };
}
/** Média das normais de vértices coincidentes: o contorno não abre fendas nas arestas facetadas. */
function smoothNormals(P, N, n) {
  const map = new Map(), S = new Float32Array(n * 3), key = (i) => ((P[i * 3] * 500 | 0) * 73856093) ^ ((P[i * 3 + 1] * 500 | 0) * 19349663) ^ ((P[i * 3 + 2] * 500 | 0) * 83492791);
  for (let i = 0; i < n; i++) { const k = key(i); let a = map.get(k); if (!a) map.set(k, (a = [0, 0, 0])); a[0] += N[i * 3]; a[1] += N[i * 3 + 1]; a[2] += N[i * 3 + 2]; }
  for (let i = 0; i < n; i++) { const a = map.get(key(i)), l = Math.hypot(a[0], a[1], a[2]) || 1; S[i * 3] = a[0] / l; S[i * 3 + 1] = a[1] / l; S[i * 3 + 2] = a[2] / l; }
  return S;
}

/** Funde as peças em uma geometria com até 2 grupos: 0 = iluminado, 1 = brilho. */
function bake(info, key, partNames, tints) {
  let e = info.geos.get(key); if (e) { e.refs++; return e; }
  const list = []; for (const p of partNames) for (const s of info.parts.get(p) || []) list.push(s);
  let nv = 0, ni = 0; for (const s of list) { nv += s.n; ni += s.I.length; }
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), C = new Uint16Array(nv * 4), J = new Uint8Array(nv * 4), W = new Uint16Array(nv * 4), S = new Int8Array(nv * 4);
  const I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let ii = 0, split = 0;
  for (let pass = 0; pass < 2; pass++) {
    let base = 0;
    for (const s of list) {
      if (s.mat.startsWith('mat_glow') === (pass === 1)) {
        const t = tints[s.mat]; _c.set(0xffffff); if (t !== undefined) _c.setHex(t);
        P.set(s.P, base * 3); J.set(s.J, base * 4); W.set(s.W, base * 4);
        for (let i = 0; i < s.n; i++) {
          const o = (base + i) * 4, q = i * 3;
          for (let k = 0; k < 3; k++) { N[o + k] = Math.round(s.N[q + k] * 127); S[o + k] = Math.round(s.S[q + k] * 127); }
          C[o] = Math.min(65535, s.C[q] * _c.r * 65535); C[o + 1] = Math.min(65535, s.C[q + 1] * _c.g * 65535); C[o + 2] = Math.min(65535, s.C[q + 2] * _c.b * 65535); C[o + 3] = 65535;
        }
        for (let i = 0; i < s.I.length; i++) I[ii++] = s.I[i] + base;
      }
      base += s.n;
    }
    if (pass === 0) split = ii;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('smoothN', new THREE.BufferAttribute(S, 4, true));
  g.setAttribute('color', new THREE.BufferAttribute(C, 4, true));
  g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4, true));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  g.addGroup(0, split, 0); if (split < ni) g.addGroup(split, ni - split, 1);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, info.height / 2, 0), info.height);
  e = { geo: g, refs: 1, key, info };
  info.geos.set(key, e);
  return e;
}
/** Libera visuais que ninguém usa mais (chamado na troca de zona). */
export function purgeModels() { for (const info of infos.values()) for (const [k, e] of info.geos) if (e.refs <= 0) { e.geo.dispose(); info.geos.delete(k); } }

// copia só a hierarquia de ossos/nós (as malhas viram uma única malha fundida)
function cloneNodes(src, bones) {
  if (src.isMesh) return null;
  const o = src.isBone ? new THREE.Bone() : new THREE.Object3D();
  o.name = src.name; o.position.copy(src.position); o.quaternion.copy(src.quaternion); o.scale.copy(src.scale);
  if (src.isBone) bones.set(src.name, o);
  for (const c of src.children) { if (!src.isBone && c.children.length && c.children.every((k) => k.isMesh) && !c.isBone) continue; const k = cloneNodes(c, bones); if (k) o.add(k); }
  return o;
}

function instance(info, entry) {
  const bones = new Map(), scene = cloneNodes(info.gltf.scene, bones);
  const skeleton = new THREE.Skeleton(info.skel.bones.map((b) => bones.get(b.name)), info.skel.boneInverses);
  const mesh = new THREE.SkinnedMesh(entry.geo, LOOKS.base);
  mesh.name = 'char'; mesh.castShadow = true; mesh.boundingSphere = entry.geo.boundingSphere.clone();
  scene.add(mesh); scene.updateMatrixWorld(true);
  mesh.bind(skeleton, new THREE.Matrix4());
  return { scene, mesh, bones, skeleton, entry, info, height: info.height, clips: info.clips, dispose() { entry.refs--; skeleton.dispose(); } };
}

const at = (a, i) => a[((i | 0) % a.length + a.length) % a.length];
/** Herói modular. Devolve null se o hero.glb não existir. */
export function makeHero(look) {
  const info = analyze('hero'); if (!info || !info.skel) return null;
  const L = look || {}, gear = L.gear || {}, parts = [], has = (p) => p && info.parts.has(p);
  if (has('body')) parts.push('body');
  const chest = has(gear.chest) ? gear.chest : 'chest_cloth'; if (has(chest)) parts.push(chest);
  if (has(gear.helm)) parts.push(gear.helm); else if (L.hairStyle > 0 && has('hair_' + L.hairStyle)) parts.push('hair_' + L.hairStyle);
  if (has(gear.weapon)) parts.push(gear.weapon);
  const tints = { mat_skin: at(LOOK_SKIN, L.skin), mat_hair: at(LOOK_HAIR, L.hair), mat_primary: at(LOOK_DYE, L.primary), mat_secondary: at(LOOK_DYE, L.secondary) };
  const key = parts.join(',') + '|' + [L.skin, L.hair, L.primary, L.secondary].join(',');
  return instance(info, bake(info, key, parts, tints));
}
/** Monstro. Devolve null se o arquivo não existir. */
export function makeMob(model) {
  const info = analyze('mob_' + model); if (!info) return null;
  if (!info.skel) { // sem esqueleto: usa a cena como veio
    const c = assets.cloneSkinned('mob_' + model); const bones = new Map(); c.scene.traverse((o) => { if (!o.isMesh && o.name) bones.set(o.name, o); });
    return { scene: c.scene, mesh: null, bones, info, height: info.height, clips: info.clips, dispose() {} };
  }
  return instance(info, bake(info, 'mob', [...info.parts.keys()], {}));
}
export const modelReady = (name) => !!assets.get(name);

// ---------------------------------------------------------------- substitutos enquanto o arquivo não existe
const phCache = new Map();
function phGeo(kind, color) {
  const key = kind + color; let g = phCache.get(key); if (g) return g;
  const geos = [], c = new THREE.Color(color);
  const add = (geo, x, y, z, hex, k = 1) => {
    geo = geo.toNonIndexed(); geo.translate(x, y, z); geo.computeVertexNormals(); const p = geo.attributes.position, a = new Float32Array(p.count * 3); const cc = hex === undefined ? c : new THREE.Color(hex);
    for (let i = 0; i < p.count; i++) { const s = k * (0.55 + 0.55 * Math.min(1, Math.max(0, p.getY(i)))); a[i * 3] = cc.r * s; a[i * 3 + 1] = cc.g * s; a[i * 3 + 2] = cc.b * s; }
    geos.push([p.array, geo.attributes.normal.array, a]);
  };
  add(new THREE.CapsuleGeometry(0.3, 0.5, 3, 8), 0, 0.56, 0); // corpo normalizado: ~1 de altura
  add(new THREE.IcosahedronGeometry(0.24, 1), 0, 1.0, 0.03, kind === 'mob' ? color : 0xe0b890);
  for (const s of [-1, 1]) { add(new THREE.SphereGeometry(0.05, 6, 5), s * 0.1, 1.04, 0.24, kind === 'mob' ? 0xffb030 : 0x15161c, 1.6); add(new THREE.BoxGeometry(0.16, 0.14, 0.24), s * 0.16, 0.07, 0.05, 0x23262e); }
  if (kind !== 'mob') add(new THREE.BoxGeometry(0.05, 0.75, 0.11), -0.42, 0.75, 0.22, 0xaab2c0);
  g = new THREE.BufferGeometry();
  for (const [i, nm] of [[0, 'position'], [1, 'normal'], [2, 'color']]) { const l = geos.reduce((s, q) => s + q[i].length, 0), a = new Float32Array(l); let o = 0; for (const q of geos) { a.set(q[i], o); o += q[i].length; } g.setAttribute(nm, new THREE.BufferAttribute(a, 3)); }
  g.setAttribute('smoothN', g.attributes.normal);
  phCache.set(key, g); return g;
}
export function makePlaceholder(kind, color, height) {
  const scene = new THREE.Object3D(), mesh = new THREE.Mesh(phGeo(kind, color), LOOKS.base[0]); mesh.scale.setScalar(height / 1.24); scene.add(mesh);
  const hand = new THREE.Object3D(); hand.position.set(-0.42 * height, 0.6 * height, 0.2 * height); hand.name = 'hand_r'; scene.add(hand);
  return { scene, mesh, bones: new Map([['hand_r', hand]]), placeholder: true, height, clips: new Map(), dispose() {} };
}
