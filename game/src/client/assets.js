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

// ---------------------------------------------------------------- o "look" do jogo: um só modelo de luz
// O sombreamento Lambert do three é substituído aqui, no próprio chunk: TODO MeshLambertMaterial do jogo (personagens,
// monstros, props instanciados, chão) ganha faixas suaves de luz e ouro que brilha, sem draw call nem textura a mais.
//  - faixas: meia-luz, luz e luz cheia com transição curta (gravura/ilustração), misturadas ao difuso normal;
//  - ouro/metal: brilho especular do luar + reflexo falso de horizonte que corre pela peça quando a câmera gira.
//    O metal vem de `mat_metal` (vdcMetal = 1) ou é reconhecido pela própria cor (ouro velho saturado), então
//    filigranas pintadas em `mat_vc` e ornamentos do cenário brilham de graça. Ver vdcGold().
THREE.ShaderChunk.lights_lambert_pars_fragment = /* glsl */`
varying vec3 vViewPosition;
struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
float vdcMetal = 0.0; // 0..1; o material pode escrever antes da luz (ver stylize)
float vdcGold( const in vec3 c ) { // cor linear -> 0..1 "isto é ouro"
  float m = max( c.r, 1e-3 );
  return smoothstep( 0.42, 0.2, c.b / m ) * smoothstep( 0.34, 0.5, c.g / m ) * smoothstep( 1.02, 0.84, c.g / m ) * smoothstep( 0.14, 0.38, c.r );
}
float vdcBands( const in float x ) {
  return 0.16 * smoothstep( 0.0, 0.07, x ) + 0.34 * smoothstep( 0.2, 0.31, x ) + 0.5 * smoothstep( 0.54, 0.7, x );
}
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  float ndl = saturate( dot( geometryNormal, directLight.direction ) );
  float lit = mix( ndl, vdcBands( ndl ), 0.6 );
  float metal = max( vdcMetal, vdcGold( material.diffuseColor ) );
  reflectedLight.directDiffuse += lit * directLight.color * BRDF_Lambert( material.diffuseColor ) * ( 1.0 - 0.5 * metal );
  if ( metal > 0.01 ) {
    float ndh = saturate( dot( geometryNormal, normalize( directLight.direction + geometryViewDir ) ) );
    float s = pow( ndh, 26.0 ); s = 0.45 * s + 0.75 * smoothstep( 0.42, 0.78, s );
    reflectedLight.directDiffuse += directLight.color * mix( material.diffuseColor, vec3( 0.75 ), 0.12 ) * s * metal * 1.1;
  }
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
  float metal = max( vdcMetal, vdcGold( material.diffuseColor ) );
  if ( metal > 0.01 ) { // céu negro em cima, faixa quente no horizonte, chão escuro
    float up = dot( reflect( - geometryViewDir, geometryNormal ), viewMatrix[1].xyz );
    float e = smoothstep( -0.22, 0.06, up ) * ( 1.0 - smoothstep( 0.2, 0.62, up ) ) + 0.35 * smoothstep( 0.86, 0.97, up );
    float f = 1.0 - saturate( dot( geometryNormal, geometryViewDir ) );
    reflectedLight.indirectDiffuse += material.diffuseColor * vec3( 1.0, 0.86, 0.66 ) * ( e * 0.95 + f * f * 0.6 ) * metal;
  }
}
#define RE_Direct RE_Direct_Lambert
#define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert
`;

/** Contraluz dourada compartilhada (cor linear). O core pode modulá-la por clima. */
export const RIM = { value: new THREE.Color(1.0, 0.66, 0.27) };
/**
 * Acabamento do jogo num MeshLambertMaterial: contraluz dourada que recorta a silhueta e metal explícito.
 * Encadeável com world.applyLocalLight. metal: 0..1 fixo, ou 'alpha' = 1 - alfa da cor de vértice (malhas fundidas).
 */
export function stylize(m, { metal = 0, rim = 1, lift = 0 } = {}) {
  const u = { uRim: RIM, uRimAmt: { value: rim }, uMetal: { value: metal === 'alpha' ? 0 : metal }, uLift: { value: lift } };
  m.userData.vdc = u;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.fragmentShader = s.fragmentShader
      .replace('void main() {', 'uniform vec3 uRim; uniform float uRimAmt, uMetal, uLift;\nvoid main() {')
      .replace('#include <color_fragment>', `#include <color_fragment>
        vdcMetal = ${metal === 'alpha' ? '1.0 - vColor.a; diffuseColor.a = opacity' : 'uMetal'};
        diffuseColor.rgb = diffuseColor.rgb * ( 1.0 + uLift * ( 1.0 - max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ) ) ) + 0.012 * uLift;`)
      .replace('#include <opaque_fragment>', `
        { // o sol negro está sempre atrás: borda dourada fina, mais forte em cima
          float nv = saturate( dot( normalize( vViewPosition ), normal ) ), up = dot( normal, viewMatrix[1].xyz );
          float r = smoothstep( 0.52, 0.86, 1.0 - nv ) * ( 0.22 + 0.78 * smoothstep( -0.35, 0.7, up ) );
          outgoingLight += uRim * r * uRimAmt * ( 0.16 + 0.9 * sqrt( max( diffuseColor.rgb, 0.0 ) ) );
        }
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `vdc-look|${metal === 'alpha' ? 'a' : 'u'}`;
  return m;
}

const matCache = new Map();
/**
 * Material do jogo a partir do NOME do material do glTF (contrato em docs/ART.md / ART2.md):
 *  mat_vc: cor de vértice pura | mat_skin/mat_hair/mat_primary/mat_secondary: cor de vértice (sombreamento claro) × tint
 *  mat_metal: metal com brilho especular | mat_glow: emissivo, sem luz (brilha no bloom)
 * Serve para malhas comuns, skinned e InstancedMesh.
 * @param {string} name  @param {{tint?:number, skinned?:boolean}} [opts]
 */
export function gameMaterial(name, opts = {}) {
  const tint = opts.tint ?? 0xffffff;
  const key = `${name}|${tint}`;
  let m = matCache.get(key);
  if (m) return m;
  if (name && name.startsWith('mat_glow')) {
    m = new THREE.MeshBasicMaterial({ vertexColors: true, color: tint, fog: true });
    m.color.multiplyScalar(GLOW);
  } else {
    m = stylize(new THREE.MeshLambertMaterial({ vertexColors: true, color: tint }), { metal: name && name.startsWith('mat_metal') ? 1 : 0, rim: 0.8, lift: 0.3 });
  }
  m.name = name || 'mat_vc';
  matCache.set(key, m);
  return m;
}
/** Intensidade HDR dos emissivos: acima de 1 para o bloom pegar (o tone mapping preserva o matiz). */
export const GLOW = 1.9;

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
