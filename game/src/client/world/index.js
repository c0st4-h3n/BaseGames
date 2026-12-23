// Módulo de mundo: terreno, céu, luz, água, decoração, portais e ambiente. Contrato em docs/CONTRACTS.md (ctx.world).
import * as THREE from 'three';
import { ZONES } from '../../shared/data/zones.js';
import { PROPS, getDecor, getColliders } from '../../shared/data/decor.js';
import { heightAt as terrainAt, heightGrid, HALF, WATER } from '../../shared/terrain.js';
import { assets } from '../assets.js';
import { U, LIGHT_GLSL } from './uniforms.js';
import { cur, lookFor, setLook, updateMood, lookName } from './moods.js';
import { tileTexture, splatTexture, heightTexture, lightTexture } from './textures.js';
import { groundMaterial, buildGround } from './ground.js';
import { buildProps, cullProps, resetCull, bakeShadows, propSource, itemMatrix } from './props.js';
import { createSky } from './sky.js';
import { createDream } from './dream.js';
import { createFlowers } from './flowers.js';
import { createGrass } from './grass.js';
import { createWater } from './water.js';
import * as fx from './fx.js';
import { drawMinimap, toMap } from './minimap.js';

const PARTICLES = { low: 150, medium: 420, high: 800 }, MIST = { low: 0, medium: 18, high: 28 }, RAYS = { low: 0, medium: 16, high: 24 };
// a luz-guia vem do eclipse, ao norte: quem caminha para ele vê tudo em contraluz
const SUN = { bastiao: [0.3, 0.72, 0.62], bosque: [-0.22, 0.66, 0.72] };

let ctx, scene, root = null, hemi, sun, sky, Z = null, token = 0, area = null, mood = null;
let ground, field, grass, flowers, dream, mist, rays, parts, birds, halos, shadowRT, needShadow = false, pollT = 0, real = false, hn = 2;
const dir = new THREE.Vector3(), _v = new THREE.Vector3(), _m = new THREE.Matrix4(), moonLight = { value: new THREE.Vector3(0, 1, 0) };
const W = {};

export async function init(c) {
  ctx = c; scene = ctx.scene;
  scene.fog = new THREE.FogExp2(0x210f11, 0.01); scene.background = null;
  hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1); sun = new THREE.DirectionalLight(0xffffff, 1); sun.target.position.set(0, 0, 0);
  scene.add(hemi, sun, sun.target);
  sky = createSky(); scene.add(sky.mesh);
  U.uTile.value = tileTexture();
  Object.assign(W, {
    zoneId: null, colliders: [], heightAt: (x, z) => (W.zoneId ? terrainAt(W.zoneId, x, z) : 0), collide, areaAt, minimap: drawMinimap,
    worldToMap: (x, z, zone) => toMap(zone || W.zoneId || 'bastiao', x, z),
    /** cor (linear) da luz falsa das tochas no ponto: útil para tingir personagens/efeitos */
    lightAt, applyLocalLight, stats,
  });
  Object.defineProperties(W, { look: { get: lookName }, mood: { get: () => mood } });
  ctx.world = W;
  ctx.bus?.on?.('quality:changed', () => { if (Z) buildAmbient(); });
  ctx.renderer?.domElement.addEventListener('webglcontextrestored', () => { needShadow = true; });
}

const breathe = () => new Promise((r) => setTimeout(r, 0));
/** texturas de chão e altura por zona (ficam em cache: voltar a uma zona é instantâneo) */
const maps = new Map();
function zoneMaps(id) {
  let m = maps.get(id); if (m) return m;
  const grid = heightGrid(id), splat = splatTexture(id), big = getColliders(id).filter((c) => c.r > 0.55);
  // sem grama dentro de construções e pedras
  const n = grid.n, bare = new Uint8Array(n * n); for (const c of big) for (let i = Math.ceil((c.x - c.r + grid.half) / grid.cell); i <= (c.x + c.r + grid.half) / grid.cell; i++) for (let j = Math.ceil((c.z - c.r + grid.half) / grid.cell); j <= (c.z + c.r + grid.half) / grid.cell; j++) if (i >= 0 && j >= 0 && i < n && j < n) bare[j * n + i] = 1;
  const isBare = (x, z) => bare[Math.max(0, Math.min(n - 1, Math.round((z + grid.half) / grid.cell))) * n + Math.max(0, Math.min(n - 1, Math.round((x + grid.half) / grid.cell)))];
  m = { isBare, splat, height: heightTexture(id, grid, splat, (x, z) => (isBare(x, z) ? 0 : 1)) };
  maps.set(id, m); return m;
}
const Q = () => ctx.state?.quality || 'medium';

export async function loadZone(zoneId) {
  const my = ++token; await Promise.all([assets.load('kit_hub'), assets.load('kit_forest')]);
  // etapas pesadas com respiro entre elas: a tela de carregamento continua viva no celular
  for (const step of [() => heightGrid(zoneId), () => getDecor(zoneId), () => getColliders(zoneId), () => zoneMaps(zoneId)]) { if (my !== token) return; step(); await breathe(); }
  if (my !== token) return;
  disposeZone(); Z = ZONES[zoneId]; W.zoneId = zoneId; W.colliders = getColliders(zoneId); buildGridIndex(W.colliders);
  build(zoneId);
  area = null; mood = Z.mood; setLook(mood, true); area = undefined;
}

function build(zoneId) {
  const half = HALF[zoneId], grid = heightGrid(zoneId); hn = grid.n; root = new THREE.Group(); root.name = 'zona:' + zoneId; scene.add(root);
  U.uHalf.value = half;
  sun.position.fromArray(SUN[zoneId]).normalize(); moonLight.value.copy(sun.position); U.uMoonDir.value.copy(sun.position); sun.position.multiplyScalar(100);
  const zm = zoneMaps(zoneId); U.uSplat.value = zm.splat; U.uHeight.value = zm.height;
  ground = buildGround(grid, groundMaterial(zoneId)); root.add(ground);
  const decor = getDecor(zoneId), hAt = (x, z) => terrainAt(zoneId, x, z);
  field = buildProps(decor, hAt); root.add(field.group); resetCull();
  real = field.sets.every((s) => s.src.real) && propSource('flower_blood').real;
  // luzes falsas: mapa de luz, halos e chamas a partir dos props
  const lights = [], hl = [], fl = [], pt = [], sm = [];
  for (const it of decor) {
    const P = PROPS[it.prop], y = it._y; itemMatrix(it, y, _m);
    if (P.lum && !it.dim) for (const l of anchors(it.prop)) {
      _v.set(l.x, l.y, l.z).applyMatrix4(_m); const c = new THREE.Color(l.c), s = it.prop.startsWith('mush') ? it.scale : 1;
      lights.push({ x: _v.x, z: _v.z, r: l.r * (0.6 + 0.4 * s), c: c.g > 0.2 ? new THREE.Color(c.r, Math.min(1, c.g * 1.12 + 0.02), c.b * 0.85) : c, i: l.i * 0.5 });
      if (l.h) hl.push({ x: _v.x, y: _v.y, z: _v.z, c, s: l.h * it.scale * 0.8, flick: /eye|well|mirror/.test(it.prop) ? 0 : 1 });
    }
    if (P.kit === 'hub' && /house|forge/.test(it.prop)) { const c = chimney(it.prop); if (c && (it.x * 13 + it.z * 7 | 0) % 3) { _v.copy(c).applyMatrix4(_m); sm.push({ x: _v.x, y: _v.y + 0.1, z: _v.z, s: it.prop === 'forge' ? 1.25 : 0.8, w: it.prop === 'forge' ? 1 : 0.25 }); } }
    if (it.prop === 'campfire') sm.push({ x: it.x, y: y + 1.4, z: it.z, s: 0.8, w: 1 });
    if (it.prop === 'campfire') for (let i = 0; i < 2; i++) fl.push({ x: it.x, y: y + 0.12, z: it.z, w: 1.5 * it.scale, h: (2.3 - i * 0.6) * it.scale, seed: 0.3 + i * 0.37 });
    if (it.prop === 'shrine_brazier') {
      const top = y + braz(); for (const [w, h, s] of [[3.3, 5.4, 0.12], [2.5, 4.3, 0.53], [1.8, 3.1, 0.81]]) fl.push({ x: it.x, y: top - 0.25, z: it.z, w, h, seed: s, k: 1 });
      root.add(fx.createPillar(it.x, top + 0.4, it.z, 60, 1.5, 0x4a3214)); hl.push({ x: it.x, y: top + 1.5, z: it.z, c: new THREE.Color(0xffc060), s: 6.5, flick: 1 });
    }
    if (it.prop === 'portal_arch') { const o = portalHole(); pt.push({ x: it.x, y: y + o.y * it.scale, z: it.z, rot: it.rot, w: o.w * it.scale, h: o.h * it.scale }); hl.push({ x: it.x, y: y + 2.6 * it.scale, z: it.z, c: new THREE.Color(0xc07020), s: 5, flick: 0 }); }
  }
  const lt = lightTexture(zoneId, lights); U.uLight.value = lt; buildLightLookup(lt);
  halos = fx.createHalos(hl); const flames = fx.createFlames(fl), portals = fx.createPortals(pt), water = createWater(WATER[zoneId], hn, U.uSunAt);
  for (const o of [halos, flames, portals, fx.createSmoke(sm), water?.group]) if (o) root.add(o);
  needShadow = true; buildAmbient();
}

/** pontos de luz do prop, ancorados nos vértices de brilho do modelo real quando existem */
const anchorCache = new Map();
function anchors(name) {
  const s = propSource(name), key = name + (s.real ? 1 : 0); let a = anchorCache.get(key); if (a) return a;
  a = PROPS[name].lum.map((l) => ({ ...l }));
  if (s.real && s.glow.length) {
    const g = a.map(() => [0, 0, 0, 0]); for (const v of s.glow) { let b = 0, bd = 1e9; a.forEach((l, i) => { const d = (l.x - v.x) ** 2 + (l.y - v.y) ** 2 + (l.z - v.z) ** 2; if (d < bd) { bd = d; b = i; } }); g[b][0] += v.x; g[b][1] += v.y; g[b][2] += v.z; g[b][3]++; }
    a.forEach((l, i) => { if (l.h && !l.fix && g[i][3]) { l.x = g[i][0] / g[i][3]; l.y = g[i][1] / g[i][3]; l.z = g[i][2] / g[i][3]; } });
  }
  anchorCache.set(key, a); return a;
}
/** topo da chaminé = brilho mais alto do modelo */
function chimney(name) { const s = propSource(name); if (!s.glow.length) return null; const top = s.box.max.y, o = new THREE.Vector3(); let n = 0; for (const v of s.glow) if (v.y > top * 0.88) { o.add(v); n++; } return n ? o.multiplyScalar(1 / n) : null; }
const braz = () => 2.39; // boca da taça
function portalHole() { return { y: 0.69, w: 3.32, h: 3.32 }; }

function buildAmbient() {
  const q = Q(); flowers?.dispose(); dream?.dispose(); if (flowers) root.remove(flowers.mesh); if (dream) root.remove(dream.group); for (const o of [grass, mist, rays, parts, birds]) if (o) { root.remove(o.mesh); o.dispose ? o.dispose() : (o.mesh.geometry.dispose(), o.mesh.material.dispose()); }
  grass = createGrass(W.zoneId, q, hn); parts = fx.createParticles(PARTICLES[q]); mist = MIST[q] ? fx.createMist(MIST[q]) : null; rays = RAYS[q] && Z.mood === 'forest' ? fx.createRays(RAYS[q], moonLight) : null; birds = q === 'low' ? null : fx.createBirds(q === 'high' ? 22 : 14, W.zoneId === 'bastiao' ? 19 : 15);
  flowers = createFlowers(W.zoneId, q, propSource('flower_blood'), zoneMaps(W.zoneId).isBare); if (flowers) root.add(flowers.mesh); dream = createDream(W.zoneId, q); root.add(dream.group);
  for (const o of [grass, parts, mist, rays, birds]) if (o) { if (o.u?.uHN) o.u.uHN.value = hn; root.add(o.mesh); }
  resetCull();
}

function disposeZone() {
  if (!root) return; scene.remove(root); flowers?.dispose(); dream?.dispose(); if (flowers) root.remove(flowers.mesh); if (dream) root.remove(dream.group);
  const keep = new Set(field.sets.map((s) => s.src.geo)); // geometrias dos kits ficam em cache
  root.traverse((o) => { if (o.isInstancedMesh) o.dispose(); if (o.geometry && !keep.has(o.geometry)) o.geometry.dispose(); if (o.material) o.material.dispose(); });
  U.uLight.value.dispose(); shadowRT?.dispose(); shadowRT = null; root = grass = flowers = dream = birds = mist = rays = parts = halos = field = null;
}

export function debugFog(d) { fx.FX.uDens.value = d; }
export function debugEye(o) { sky.force(o); }

export function update(dt) {
  if (!root || !ctx.camera) return;
  const cam = ctx.camera; U.uTime.value = (U.uTime.value + dt) % 3600; const t = U.uTime.value;
  U.uFlick.value = 1 + 0.05 * Math.sin(t * 7.3) + 0.035 * Math.sin(t * 13.7 + 1) + 0.03 * Math.sin(t * 3.1);
  cam.updateMatrixWorld(); cam.getWorldDirection(dir);
  const me = ctx.state?.me?.(); if (me) { U.uPlayer.value.set(me.x, terrainAt(W.zoneId, me.x, me.z), me.z); track(me.x, me.z); }
  updateMood(dt, scene, hemi, sun); fx.FX.uDens.value = cur.dens; sky.update(dt, me ? me.x / Z.bounds.hx : 0, me ? me.z / Z.bounds.hz : 0); dream.update(cam);
  const h = ctx.renderer.domElement.height || 720; U.uPix.value = h / (2 * Math.tan((cam.fov * Math.PI) / 360));
  if (needShadow) { needShadow = false; shadowRT?.dispose(); shadowRT = bakeShadows(ctx.renderer, field, W.colliders, HALF[W.zoneId], moonLight.value, Q() === 'low' ? 1024 : 2048); U.uShadow.value = shadowRT.texture; }
  grass.update(cam); parts.update(dt, cam, dir); mist?.update(cam, dir); rays?.update(cam, dir); birds?.update(cam);
  if (cullProps(field, cam, Q())) { flowers?.cull(cam); const e = cam.matrixWorld.elements, far = Math.max(60, 2.25 / scene.fog.density); for (const m of ground.children) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - e[12], s.center.z - e[14]) < far + s.radius; } }
  // modelos chegaram depois? troca os substitutos (só relevante no desenvolvimento)
  if (!real && (pollT += dt) > 2) { pollT = 0; if (field.sets.some((s) => !s.src.real && assets.prop(PROPS[s.name].kit === 'hub' ? 'kit_hub' : 'kit_forest', s.name))) { const id = W.zoneId, look = lookName(); disposeZone(); build(id); setLook(look, true); } }
}

/** detecta troca de área (com folga de 2 m para não piscar na borda) e muda o clima */
function track(x, z) {
  const a = areaAt(x, z); let next = a;
  if (area && a !== area && Math.hypot(x - area.x, z - area.z) < area.r + 2 && (!a || a.r >= area.r)) next = area;
  if (next === area) return;
  const m = next?.mood || Z.mood; setLook(lookFor(next, m)); area = next;
  if (next) ctx.bus?.emit('area:enter', { id: next.id, name: next.name, mood: m });
  else if (m !== mood) ctx.bus?.emit('area:enter', { id: Z.id, name: Z.name, mood: m }); // saiu da arena: volta ao clima da zona
  mood = m;
}
function areaAt(x, z) { let b = null; if (Z) for (const a of Z.areas) if ((x - a.x) ** 2 + (z - a.z) ** 2 < a.r * a.r && (!b || a.r < b.r)) b = a; return b; }

// ---------------------------------------------------------------- colisão (grade de 8 m)
let index = new Map(); const CS = 8, gk = (i, j) => (i + 512) * 2048 + j + 512, out = { x: 0, z: 0 };
function buildGridIndex(list) {
  index = new Map(); for (const c of list) { const R = c.r + 1.5; for (let i = Math.floor((c.x - R) / CS); i <= Math.floor((c.x + R) / CS); i++) for (let j = Math.floor((c.z - R) / CS); j <= Math.floor((c.z + R) / CS); j++) { const k = gk(i, j); let l = index.get(k); if (!l) index.set(k, l = []); l.push(c); } }
}
/** Empurra o círculo (x,z,r) para fora dos sólidos e dos limites. Devolve um objeto reutilizado {x,z}. */
function collide(x, z, r = 0.5) {
  if (Z) {
    for (let it = 0; it < 4; it++) {
      let hit = false; const l = index.get(gk(Math.floor(x / CS), Math.floor(z / CS))); if (!l) break;
      for (let i = 0; i < l.length; i++) { const c = l[i], dx = x - c.x, dz = z - c.z, R = c.r + r, d2 = dx * dx + dz * dz; if (d2 >= R * R) continue; const d = Math.sqrt(d2); if (d < 1e-4) { x = c.x + R; } else { x = c.x + (dx / d) * R; z = c.z + (dz / d) * R; } hit = true; }
      if (!hit) break;
    }
    const b = Z.bounds; if (b.type === 'circle') { const d = Math.hypot(x, z), m = b.r - r; if (d > m) { x *= m / d; z *= m / d; } } else { x = Math.max(-b.hx + r, Math.min(b.hx - r, x)); z = Math.max(-b.hz + r, Math.min(b.hz - r, z)); }
  }
  out.x = x; out.z = z; return out;
}

// ---------------------------------------------------------------- luz local para outros módulos
let lk = null;
function buildLightLookup(tex) { lk = tex.image; }
const h2f = THREE.DataUtils.fromHalfFloat;
function lightAt(x, z, target = new THREE.Color()) {
  if (!lk) return target.setRGB(0, 0, 0); const H = HALF[W.zoneId], N = lk.width, i = Math.min(N - 1, Math.max(0, ((x + H) / (2 * H)) * N | 0)), j = Math.min(N - 1, Math.max(0, ((z + H) / (2 * H)) * N | 0)), k = (j * N + i) * 4;
  return target.setRGB(h2f(lk.data[k]), h2f(lk.data[k + 1]), h2f(lk.data[k + 2]));
}
/** Faz um MeshLambertMaterial (personagens, monstros) receber a mesma luz falsa das tochas do cenário. Idempotente; encadeia onBeforeCompile existente. */
function applyLocalLight(mat) {
  if (!mat?.isMeshLambertMaterial || mat.userData.vdcLit) return mat; mat.userData.vdcLit = true;
  const prev = mat.onBeforeCompile, key = mat.customProgramCacheKey?.bind(mat);
  mat.onBeforeCompile = function (s, r) {
    prev?.call(this, s, r); Object.assign(s.uniforms, { uLight: U.uLight, uHalf: U.uHalf, uFlick: U.uFlick });
    s.vertexShader = s.vertexShader.replace('void main() {', `varying vec3 vLocalLight;\n${LIGHT_GLSL}\nvoid main() {`).replace('#include <fog_vertex>', `#include <fog_vertex>
      { vec4 lw = vec4( transformed, 1.0 );
      #ifdef USE_INSTANCING
        lw = instanceMatrix * lw;
      #endif
      lw = modelMatrix * lw; vLocalLight = worldGlow( lw.xyz, inverseTransformDirection( normalize( transformedNormal ), viewMatrix ), modelMatrix[3].y ); }`);
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'varying vec3 vLocalLight;\nvoid main() {').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * vLocalLight;');
  };
  mat.customProgramCacheKey = () => 'vdc-lit|' + (key ? key() : ''); mat.needsUpdate = true; return mat;
}

function stats() { let inst = 0, tris = 0, sets = 0; if (field) for (const s of field.sets) { inst += s.mesh.count; tris += s.mesh.count * s.tris; if (s.mesh.count) sets++; } return { zone: W.zoneId, look: lookName(), propCalls: sets, instances: inst, propTris: tris, grassTris: grass?.tris || 0, flowerTris: flowers?.tris || 0, skyTris: dream?.tris || 0, realModels: real, missing: field ? field.sets.filter((s) => !s.src.real).map((s) => s.name) : [] }; }
