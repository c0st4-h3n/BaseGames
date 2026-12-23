// Malha do terreno em blocos (frustum culling por bloco) com material pintado por pesos + padrões, sombras de luar
// assadas na GPU e luz falsa das tochas.
import * as THREE from 'three';
import { U, pick, LIGHT_GLSL } from './uniforms.js';

const PAL = {
  bastiao: { grassA: 0x1d2a2b, grassB: 0x34443a, dirtA: 0x2b2a29, dirtB: 0x5a5246, stoneA: 0x1f2428, stoneB: 0x818a8e, burn: 0x17131a, ember: 0x000000 },
  bosque: { grassA: 0x14261f, grassB: 0x2f4c33, dirtA: 0x241f22, dirtB: 0x4b4038, stoneA: 0x1e2324, stoneB: 0x697370, burn: 0x33211f, ember: 0xff4a12 },
};

export function groundMaterial(zoneId) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff }), P = PAL[zoneId];
  const own = {}; for (const [k, v] of Object.entries(P)) own['u_' + k] = { value: new THREE.Color(v) };
  const hub = zoneId === 'bastiao';
  m.defines = hub ? { PLAZA: 1 } : {};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, pick('uHalf', 'uFlick', 'uLight', 'uShadow', 'uSplat', 'uTile', 'uTime', 'uMist', 'uMistAmt'), own);
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vW;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\n vW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', /* glsl */`
      varying vec3 vW; uniform sampler2D uLight, uShadow, uSplat, uTile; uniform float uHalf, uFlick, uTime, uMistAmt; uniform vec3 uMist;
      uniform vec3 u_grassA, u_grassB, u_dirtA, u_dirtB, u_stoneA, u_stoneB, u_burn, u_ember;
      float hash1( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
      void main() {`)
      .replace('#include <map_fragment>', /* glsl */`
      vec2 zuv = vW.xz / ( 2.0 * uHalf ) + 0.5;
      vec4 W = texture2D( uSplat, zuv );
      vec4 T = texture2D( uTile, vW.xz / 6.0 );
      vec4 T2 = texture2D( uTile, vW.zx / 23.0 + 0.31 );
      float near = smoothstep( 90.0, 25.0, vViewPosition.z );
      // grama / musgo
      vec3 col = mix( u_grassA, u_grassB, clamp( W.a * 0.75 + ( T.g - 0.5 ) * 0.9 + ( T2.g - 0.5 ) * 0.5, 0.0, 1.0 ) );
      // terra: borda recortada pelo ruído
      float dirt = smoothstep( 0.42, 0.58, W.g + ( T.g - 0.5 ) * 0.55 + ( T2.g - 0.5 ) * 0.35 );
      col = mix( col, mix( u_dirtA, u_dirtB, clamp( T.b * 0.95 + ( T2.g - 0.5 ) * 0.5, 0.0, 1.0 ) ), dirt );
      // calçamento: pedras individuais somem na borda (peso x altura da pedra)
      float edge = W.r + ( T2.g - 0.5 ) * 0.16;
      float stone = smoothstep( 0.0, 0.14, edge - 0.72 - ( 1.0 - T.r ) * 0.16 ) ;
      float up = texture2D( uTile, vW.xz / 6.0 + vec2( 0.006, -0.009 ) ).r;
      vec3 sc = mix( u_stoneA, u_stoneB, T.r * T.r * 0.85 ) * ( 1.0 + ( T.r - up ) * 0.8 ) * ( 0.78 + 0.44 * T2.g );
      sc = mix( sc, u_grassB * 0.8, smoothstep( 0.55, 0.85, T2.g + W.a * 0.3 - T.r * 0.45 ) * 0.55 );
      #ifdef PLAZA
      { // praça: anéis de lajes em volta da Chama e estrela de pedra escura
        float r = length( vW.xz ), an = atan( vW.x, vW.z );
        float ringW = 1.55, ri = floor( r / ringW ), n = floor( ri * 4.0 + 5.0 ), ap = ( an / 6.2831853 + 0.5 ) * n + ri * 0.37, ai = floor( ap );
        float fr = abs( fract( r / ringW ) - 0.5 ) * 2.0, fa = abs( fract( ap ) - 0.5 ) * 2.0;
        float jw = 0.045 + fwidth( r ) * 0.6;
        float joint = max( smoothstep( 1.0 - jw * 1.4, 1.0, fr ), smoothstep( 1.0 - jw * n / ( r * 3.6 + 0.1 ), 1.0, fa ) );
        float h = hash1( vec2( ri, mod( ai, n ) ) );
        vec3 slab = mix( u_stoneB * 0.5, u_stoneB * 0.88, h ) * ( 0.72 + 0.5 * T.g ) * ( 0.9 + 0.2 * T.b );
        float star = abs( mod( an + 0.3926991, 0.7853982 ) - 0.3926991 );
        float sr = mix( 9.2, 5.2, star / 0.3926991 );
        float inStar = smoothstep( 0.12, -0.12, r - sr );
        slab = mix( slab, vec3( 0.16, 0.055, 0.05 ) * ( 0.6 + 0.8 * h ), inStar * 0.75 * step( 3.0, r ) );
        slab = mix( slab, vec3( 0.62, 0.42, 0.2 ) * 0.55, smoothstep( 0.16, 0.06, abs( r - sr ) ) );
        slab = mix( slab, vec3( 0.62, 0.42, 0.2 ) * 0.5, smoothstep( 0.14, 0.05, abs( r - 12.4 ) ) );
        slab *= mix( 1.0, 0.34, joint );
        float inPl = smoothstep( 0.35, -0.35, r - 13.9 + ( T2.g - 0.5 ) * 0.8 );
        sc = mix( sc, slab, inPl ); stone = max( stone, inPl );
      }
      #endif
      col = mix( col, sc, stone );
      // queimado / fuligem, com rachaduras em brasa na arena
      float burn = smoothstep( 0.18, 0.62, W.b + ( T.g - 0.5 ) * 0.4 );
      col = mix( col, u_burn * ( 0.55 + 1.1 * T.b ), burn * 0.9 );
      float pulse = 0.65 + 0.35 * sin( uTime * 1.3 + T2.g * 14.0 );
      vec3 ember = u_ember * pow( texture2D( uTile, vW.xz / 15.0 ).a, 4.0 ) * burn * smoothstep( 0.54, 0.78, T2.g ) * pulse;
      vec2 sh = texture2D( uShadow, zuv, 0.4 ).rg;
      diffuseColor.rgb = col;`)
      .replace('#include <lights_fragment_end>', /* glsl */`#include <lights_fragment_end>
      // luar mascarado pela sombra projetada; céu mascarado pelo contato
      reflectedLight.directDiffuse *= mix( 1.0, sh.r, 0.8 );
      reflectedLight.indirectDiffuse *= sh.g;
      vec3 lm = texture2D( uLight, zuv ).rgb * uFlick;
      totalEmissiveRadiance += diffuseColor.rgb * lm * ( 0.82 + 0.4 * stone ) * mix( 1.0, sh.g, 0.7 ) + ember * 1.6;`);
  };
  m.customProgramCacheKey = () => 'vdc-ground-' + (hub ? 'hub' : 'wild');
  return m;
}

/** Constrói o grupo de blocos do terreno a partir da grade de alturas. */
export function buildGround(grid, material) {
  const { n, half, cell, data } = grid, C = 24, group = new THREE.Group(); group.name = 'terreno';
  const nrm = new Float32Array(n * n * 3), v = new THREE.Vector3(), at = (i, j) => data[Math.min(n - 1, Math.max(0, j)) * n + Math.min(n - 1, Math.max(0, i))];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { v.set(at(i - 1, j) - at(i + 1, j), 2 * cell, at(i, j - 1) - at(i, j + 1)).normalize(); const k = (j * n + i) * 3; nrm[k] = v.x; nrm[k + 1] = v.y; nrm[k + 2] = v.z; }
  for (let cj = 0; cj < n - 1; cj += C) for (let ci = 0; ci < n - 1; ci += C) {
    const w = Math.min(C, n - 1 - ci) + 1, h = Math.min(C, n - 1 - cj) + 1, pos = new Float32Array(w * h * 3), no = new Float32Array(w * h * 3), idx = new Uint16Array((w - 1) * (h - 1) * 6);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = (j * w + i) * 3, g = (cj + j) * n + ci + i; pos[k] = (ci + i) * cell - half; pos[k + 1] = data[g]; pos[k + 2] = (cj + j) * cell - half; no[k] = nrm[g * 3]; no[k + 1] = nrm[g * 3 + 1]; no[k + 2] = nrm[g * 3 + 2]; }
    let q = 0; for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i, b = a + 1, c = a + w, d = c + 1; idx[q++] = a; idx[q++] = c; idx[q++] = b; idx[q++] = b; idx[q++] = c; idx[q++] = d; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(no, 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1)); geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, material); m.matrixAutoUpdate = false; m.receiveShadow = true; m.frustumCulled = true; m.renderOrder = 2; group.add(m);
  }
  return group;
}
