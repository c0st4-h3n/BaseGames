// Grama infinita: um único remendo de tufos instanciados que "enrola" em volta da câmera no vertex shader.
// Zero custo de CPU, 1 draw call; altura, densidade, sombra e luz falsa são lidas das texturas da zona.
import * as THREE from 'three';
import { U, pick, LIGHT_GLSL } from './uniforms.js';
import { GRID_UV } from './textures.js';
import { makeRng } from '../../shared/util.js';

const CFG = { low: { n: 1700, size: 30, blades: 4 }, medium: { n: 9500, size: 46, blades: 6 }, high: { n: 19000, size: 68, blades: 6 } };
const PAL = { bastiao: [0x120e10, 0x3a3234, 0x5c4a40], bosque: [0x100b0d, 0x3a2e30, 0x5e3a34] };

export function createGrass(zoneId, quality, hn) {
  const c = CFG[quality] || CFG.medium, rng = makeRng(5), g = new THREE.InstancedBufferGeometry();
  const pos = [], tip = [];
  for (let b = 0; b < c.blades; b++) {
    const a = rng() * 6.283, r = rng() * 0.26, x = Math.cos(a) * r, z = Math.sin(a) * r, f = rng() * 6.283, w = 0.036 + rng() * 0.024, h = 0.26 + rng() * 0.3, le = 0.08 + rng() * 0.18, dx = Math.cos(f) * w, dz = Math.sin(f) * w;
    pos.push(x - dx, 0, z - dz, x + dx, 0, z + dz, x + Math.cos(a) * le, h, z + Math.sin(a) * le); tip.push(0, 0, 1);
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aTip', new THREE.Float32BufferAttribute(tip, 1));
  const inst = new Float32Array(c.n * 4); for (let i = 0; i < c.n; i++) { inst[i * 4] = rng() * c.size; inst[i * 4 + 1] = rng() * c.size; inst[i * 4 + 2] = rng(); inst[i * 4 + 3] = rng(); }
  g.setAttribute('aInst', new THREE.InstancedBufferAttribute(inst, 4)); g.instanceCount = c.n;
  const p = PAL[zoneId] || PAL.bosque;
  const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...pick('uTime', 'uWind', 'uHalf', 'uFlick', 'uLight', 'uShadow', 'uHeight', 'uPlayer', 'uMoonCol', 'uSkyCol', 'uGndCol', 'uMoonDir', 'uTile'), uHN: { value: hn }, uCen: { value: new THREE.Vector2() }, uSize: { value: c.size }, cA: { value: new THREE.Color(p[0]) }, cB: { value: new THREE.Color(p[1]) }, cC: { value: new THREE.Color(p[2]) } },
    vertexShader: /* glsl */`attribute float aTip; attribute vec4 aInst; varying vec3 vC; uniform float uTime, uWind, uSize; uniform vec2 uCen; uniform vec3 uPlayer, uMoonCol, uSkyCol, uGndCol, uMoonDir, cA, cB, cC; uniform sampler2D uShadow, uTile;
      #include <fog_pars_vertex>
      ${LIGHT_GLSL} ${GRID_UV}
      void main(){
        vec2 p = aInst.xy + uSize * floor( ( uCen - aInst.xy ) / uSize + 0.5 );
        vec2 hg = groundInfo( p ); float dist = length( p - uCen ) / ( uSize * 0.5 );
        float s = step( aInst.z, hg.y ) * ( 1.0 - smoothstep( 0.72, 0.98, dist ) );
        if ( s < 0.02 ) { gl_Position = vec4( 0.0, 0.0, -2.0, 1.0 ); vC = vec3( 0.0 ); return; }
        float patch_ = texture2D( uTile, p / 31.0 ).g;
        float a = aInst.w * 6.283, ca = cos( a ), sa = sin( a ); s *= 0.62 + 0.55 * aInst.w + 0.75 * smoothstep( 0.45, 0.7, patch_ );
        vec3 q = vec3( position.x * ca - position.z * sa, position.y, position.x * sa + position.z * ca ) * s;
        float gust = texture2D( uTile, p / 46.0 - vec2( uTime * 0.021, uTime * 0.013 ) ).g;
        vec2 w = vec2( 0.8, 0.5 ) * ( ( gust - 0.36 ) * 0.62 + 0.05 * sin( uTime * 3.6 + p.x * 1.7 + p.y ) ) * uWind;
        vec2 away = p - uPlayer.xz; float pd = length( away ); w += away / max( pd, 0.05 ) * smoothstep( 1.15, 0.1, pd ) * 0.55;
        q.xz += w * aTip * s; q.y -= dot( w, w ) * 0.45 * aTip * s;
        vec3 wp = vec3( p.x, hg.x - 0.03, p.y ) + q;
        vec2 zuv = p / ( 2.0 * uHalf ) + 0.5; vec2 sh = texture2D( uShadow, zuv ).rg;
        vec3 col = mix( cA, mix( cB, cC, smoothstep( 0.42, 0.66, patch_ ) ) * ( 0.75 + 0.5 * aInst.w ), aTip * 0.9 + 0.1 );
        vec3 N = normalize( vec3( w.x * 0.6, 1.0, w.y * 0.6 ) );
        vec3 L = ( uSkyCol * 0.75 + uGndCol * 0.25 ) * sh.g + uMoonCol * ( 0.55 + 0.6 * aTip * max( gust, 0.3 ) ) * mix( 1.0, sh.r, 0.86 );
        vec3 lm = texture2D( uLight, zuv ).rgb * uFlick;
        vC = col * ( L + lm * ( 0.6 + 0.7 * aTip ) );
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
  const mesh = new THREE.Mesh(g, mat); mesh.name = 'grama'; mesh.frustumCulled = false; mesh.renderOrder = 1; mesh.matrixAutoUpdate = false;
  const d = new THREE.Vector3();
  return { mesh, tris: c.n * c.blades, update(cam) { cam.getWorldDirection(d); const l = Math.hypot(d.x, d.z) || 1, k = c.size * 0.36 * Math.min(1, l * 1.2); mat.uniforms.uCen.value.set(cam.matrixWorld.elements[12] + (d.x / l) * k, cam.matrixWorld.elements[14] + (d.z / l) * k); }, dispose() { g.dispose(); mat.dispose(); } };
}
