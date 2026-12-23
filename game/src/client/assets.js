// Carregamento de modelos glTF + materiais padrão do jogo (o "look" é centralizado aqui).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

const loader = new GLTFLoader();
const cache = new Map();   // nome -> gltf
const pending = new Map(); // nome -> Promise
const BASE = new URL('../../assets/models/', import.meta.url).href;

/** Lista de modelos do M1 (nome do arquivo sem .glb). */
export const MODEL_LIST = ['hero', 'gear_mage', 'gear_assassin', 'mob_dummy', 'mob_wolf', 'mob_spider', 'mob_skeleton', 'mob_wisp', 'mob_treant', 'mob_morvak', 'kit_hub', 'kit_forest'];

const matCache = new Map();
/**
 * Material do jogo a partir do NOME do material do glTF (contrato em docs/ART.md):
 *  mat_vc: cor de vértice pura | mat_skin/mat_hair/mat_primary/mat_secondary: cor de vértice (sombreamento claro) × tint
 *  mat_metal: cor de vértice | mat_glow: emissivo, sem luz (brilha no bloom)
 * @param {string} name  @param {{tint?:number, skinned?:boolean}} [opts]
 */
export function gameMaterial(name, opts = {}) {
  const tint = opts.tint ?? 0xffffff;
  const key = `${name}|${tint}`;
  let m = matCache.get(key);
  if (m) return m;
  if (name && name.startsWith('mat_glow')) {
    m = new THREE.MeshBasicMaterial({ vertexColors: true, color: tint, fog: true, toneMapped: false });
  } else {
    m = new THREE.MeshLambertMaterial({ vertexColors: true, color: tint });
  }
  m.name = name || 'mat_vc';
  matCache.set(key, m);
  return m;
}

/** Troca todos os materiais de um objeto pelos materiais do jogo. tints: {mat_skin:0x.., mat_primary:0x.., ...} */
export function applyGameMaterials(root, tints = {}) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const conv = (mat) => { const base = (mat.name || 'mat_vc').replace(/\.\d+$/, ''); return gameMaterial(base, { tint: tints[base] }); };
    o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
  });
  return root;
}

export const assets = {
  base: BASE,
  /** Carrega (com cache) game/assets/models/<name>.glb. Resolve null se o arquivo não existir. */
  load(name) {
    if (cache.has(name)) return Promise.resolve(cache.get(name));
    if (pending.has(name)) return pending.get(name);
    const p = loader.loadAsync(BASE + name + '.glb').then((g) => { cache.set(name, g); return g; })
      .catch((e) => { console.warn(`[assets] falha ao carregar ${name}.glb:`, e.message || e); cache.set(name, null); return null; });
    pending.set(name, p);
    return p;
  },
  /** Já carregado? devolve o gltf (ou null/undefined). */
  get(name) { return cache.get(name); },
  async preload(names = MODEL_LIST, onProgress) {
    let done = 0;
    await Promise.all(names.map((n) => this.load(n).then(() => { done++; onProgress && onProgress(done / names.length, n); })));
  },
  /** Clone independente de um modelo com esqueleto. Devolve {scene, animations} ou null. Materiais já convertidos. */
  cloneSkinned(name, tints) {
    const g = cache.get(name); if (!g) return null;
    const scene = SkeletonUtils.clone(g.scene);
    applyGameMaterials(scene, tints);
    return { scene, animations: g.animations };
  },
  /** Malha-fonte de um prop dentro de um kit (para InstancedMesh). Devolve Object3D (Mesh ou grupo) ou null. */
  prop(kit, nodeName) {
    const g = cache.get(kit); if (!g) return null;
    return g.scene.getObjectByName(nodeName) || null;
  },
  /** Nomes dos props (filhos diretos da cena) de um kit. */
  propNames(kit) { const g = cache.get(kit); return g ? g.scene.children.map((c) => c.name) : []; },
};
