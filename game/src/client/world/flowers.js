// Tapetes de lírio-aranha: milhares de flores de sangue, 1 draw call. As posições são sorteadas uma vez por zona e
// guardadas em células de 8 m; quando a câmera se move, só as células visíveis vão para o buffer (e as distantes, ralas).
import * as THREE from 'three';
import { roadDist, heightAt, WATER } from '../../shared/terrain.js';
import { ZONES } from '../../shared/data/zones.js';
import { valueNoise, fbm, clamp, makeRng } from '../../shared/util.js';
import { pick, LIGHT_GLSL } from './uniforms.js';

const D = (x, z, a, b) => Math.hypot(x - a, z - b), dot = (d, r0, r1) => clamp((r1 - d) / (r1 - r0), 0, 1);
/** densidade 0..1 do tapete vermelho em (x,z): também tinge o chão */
export function flowerDensity(zone, x, z) {
  const n = fbm(x / 13, z / 13, 211, 3), m = valueNoise(x / 4.5, z / 4.5, 87); let d = 0;
  if (zone === 'bastiao') {
    const r = Math.hypot(x, z); if (r < 50) d = r > 30 && r < 44 ? clamp((n - 0.56) * 5, 0, 0.8) : 0;
    else d = clamp((n - 0.5) * 6, 0, 1) * 0.8 + 0.85 * dot(Math.abs(x) + (n - 0.5) * 14, 9, 17) * clamp((z - 47) / 4, 0, 1) * dot(z, 78, 86);
  } else {
    d = clamp((n - 0.56) * 5, 0, 1) * 0.55;
    d = Math.max(d, dot(D(x, z, -42, -112), 24, 38) * clamp(0.45 + (n - 0.42) * 4, 0, 1), dot(D(x, z, 46, -94), 20, 33) * clamp(0.35 + (n - 0.42) * 4, 0, 1));
    for (const [a, b] of [[-8, 96], [112, 14]]) d = Math.max(d, dot(D(x, z, a, b), 9, 17) * dot(-D(x, z, a, b), -6.5, -4.5));
    d = Math.max(d, dot(D(x, z, 0, -160), 8, 18) * 0.7, dot(D(x, z, 0, 113), 6, 13) * 0.8);
    d *= 1 - 0.75 * dot(D(x, z, -34, 48), 26, 34); d *= dot(-D(x, z, 0, 150), -33, -31) * dot(-D(x, z, 9, -144), -13, -9);
    for (const w of WATER.bosque) if (D(x, z, w.x, w.z) < w.r + 14 && heightAt(zone, x, z) < w.y + 0.15) return 0;
  }
  d *= clamp((roadDist(zone, x, z) - 2.6) / 1.6, 0, 1) * clamp(m * 2.4 - 0.25, 0, 1);
  return clamp(d, 0, 1);
}

const CELL = 8, STEP = 0.52, KEEP = { low: 0.4, medium: 0.8, high: 1 }, RANGE = { low: 30, medium: 58, high: 84 }, MAX = { low: 500, medium: 2700, high: 5200 };
const seeds = new Map();
function scatter(zone, blocked) {
  let s = seeds.get(zone); if (s) return s;
  const rng = makeRng(909), H = Math.min(ZONES[zone].size / 2, 184), cells = [];
  for (let cx = -H; cx < H; cx += CELL) for (let cz = -H; cz < H; cz += CELL) {
    const l = []; let lo = 1e9, hi = -1e9;
    for (let x = cx; x < cx + CELL; x += STEP) for (let z = cz; z < cz + CELL; z += STEP) {
      const px = x + rng() * STEP, pz = z + rng() * STEP, k = rng(), sc = rng(), a = rng(); if (k > flowerDensity(zone, px, pz) * 0.92 || blocked(px, pz)) continue;
      const y = heightAt(zone, px, pz); lo = Math.min(lo, y); hi = Math.max(hi, y); l.push([px, y, pz, Math.floor(a * 64) + 0.3 + sc * 0.6]); // w = giro (inteiro) + tamanho (fração)
    }
    if (!l.length) continue; for (let i = l.length - 1; i > 0; i--) { const j = rng() * (i + 1) | 0; [l[i], l[j]] = [l[j], l[i]]; }
    cells.push({ x: cx + CELL / 2, z: cz + CELL / 2, y: (lo + hi) / 2, r: 6.2 + (hi - lo) / 2, n: l.length, d: new Float32Array(l.flat()) });
  }
  seeds.set(zone, cells); return cells;
}

const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), sp = new THREE.Sphere();
export function createFlowers(zone, quality, src, blocked) {
  const cells = scatter(zone, blocked), cap = MAX[quality], R = RANGE[quality], keep = KEEP[quality]; if (!cells.length) return null;
  const g = new THREE.InstancedBufferGeometry(); g.index = src.geo.index; for (const k of ['position', 'normal', 'color', 'aGlow']) g.setAttribute(k, src.geo.attributes[k]);
  const buf = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); buf.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aI', buf); g.instanceCount = 0;
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: true, vertexColors: true, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...pick('uTime', 'uWind', 'uHalf', 'uFlick', 'uLight', 'uShadow', 'uPlayer', 'uMoonCol', 'uSkyCol', 'uTile', 'uGold', 'uSunAt') },
    vertexShader: /* glsl */`attribute vec4 aI; attribute float aGlow; varying vec3 vC; uniform float uTime, uWind; uniform vec3 uPlayer, uMoonCol, uSkyCol, uGold, uSunAt; uniform sampler2D uShadow, uTile;
      #include <fog_pars_vertex>
      ${LIGHT_GLSL}
      void main(){ float s = 0.55 + fract( aI.w ) * 0.75, a = floor( aI.w ) * 0.0982, ca = cos( a ), sa = sin( a ); vec3 q = vec3( position.x * ca + position.z * sa, position.y, position.z * ca - position.x * sa ) * s;
        vec3 n = vec3( normal.x * ca + normal.z * sa, normal.y, normal.z * ca - normal.x * sa ); float t = clamp( position.y, 0.0, 1.0 );
        float gust = texture2D( uTile, aI.xz / 46.0 - vec2( uTime * 0.021, uTime * 0.013 ) ).g; vec2 w = vec2( 0.8, 0.5 ) * ( ( gust - 0.36 ) * 0.5 + 0.05 * sin( uTime * 2.6 + aI.x * 1.7 + aI.z ) ) * uWind;
        vec2 away = aI.xz - uPlayer.xz; float pd = length( away ); w += away / max( pd, 0.05 ) * smoothstep( 1.1, 0.1, pd ) * 0.6; q.xz += w * t * t * s; q.y -= dot( w, w ) * 0.4 * t;
        vec3 wp = aI.xyz + q; vec2 zuv = aI.xz / ( 2.0 * uHalf ) + 0.5; vec2 sh = texture2D( uShadow, zuv ).rg; vec3 V = normalize( cameraPosition - wp );
        float back = pow( max( dot( -V, uSunAt ), 0.0 ), 3.0 ); // pétalas translúcidas contra o sol negro
        vec3 L = uSkyCol * ( 0.5 + 0.3 * n.y ) * sh.g + uMoonCol * ( 0.5 + 0.5 * t ) * mix( 1.0, sh.r, 0.7 ) + texture2D( uLight, zuv ).rgb * uFlick * ( 0.35 + 0.4 * t );
        vC = color.rgb * ( L + aGlow * 0.12 ) * ( 0.7 + 0.5 * fract( aI.w * 7.0 ) ) + color.rgb * mix( vec3( 1.0 ), uGold, 0.5 ) * back * t * 0.5; float pk = max( vC.r, 0.001 ); vC *= min( 1.0, 0.62 / pk ); vC.gb *= 0.7;
        vec4 mvPosition = viewMatrix * vec4( wp, 1.0 ); gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`varying vec3 vC;
      #include <common>
      #include <fog_pars_fragment>
      void main(){ gl_FragColor = vec4( vC, 1.0 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  const mesh = new THREE.Mesh(g, mat); mesh.name = 'lirios'; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 1; const near = [];
  return { mesh, get tris() { return g.instanceCount * src.tris; },
    cull(cam) {
      fr.setFromProjectionMatrix(pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const e = cam.matrixWorld.elements; near.length = 0;
      for (const c of cells) { const d = Math.hypot(c.x - e[12], c.z - e[14]); if (d > R + 5) continue; sp.center.set(c.x, c.y + 0.4, c.z); sp.radius = c.r + 1.2; if (!fr.intersectsSphere(sp)) continue; c.dist = d; near.push(c); }
      near.sort((a, b) => a.dist - b.dist); let k = 0; const a = buf.array;
      for (const c of near) { const f = clamp(1.15 - c.dist / R, 0.12, 1), m = Math.min(Math.ceil(c.n * keep * f), cap - k); if (m <= 0) break; a.set(c.d.subarray(0, m * 4), k * 4); k += m; }
      g.instanceCount = k; mesh.visible = k > 0; buf.clearUpdateRanges(); buf.addUpdateRange(0, k * 4); buf.needsUpdate = true;
    }, dispose() { g.index = null; for (const k of ['position', 'normal', 'color', 'aGlow']) g.deleteAttribute(k); g.dispose(); mat.dispose(); } };
}
