// Malha do terreno em blocos (frustum culling por bloco) com material pintado por pesos + padrões, sombras de luar
// assadas na GPU e luz falsa das tochas.
import * as THREE from 'three';
import { U, pick, LIGHT_GLSL } from './uniforms.js';

const PAL = {
  bastiao: { grassA: 0x1c181b, grassB: 0x3a3336, dirtA: 0x1e1a1c, dirtB: 0x463c3a, stoneA: 0x121013, stoneB: 0x3c383d, burn: 0x120e10, ember: 0x000000, gold: 0x82591f, blood: 0x5e1012 },
  bosque: { grassA: 0x191316, grassB: 0x3c2f31, dirtA: 0x1d1718, dirtB: 0x4e4140, stoneA: 0x2b2523, stoneB: 0xa89a88, burn: 0x1d1214, ember: 0xff6a18, gold: 0x82591f, blood: 0x6a1012 },
};

export function groundMaterial(zoneId) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff }), P = PAL[zoneId];
  const own = {}; for (const [k, v] of Object.entries(P)) own['u_' + k] = { value: new THREE.Color(v) };
  const hub = zoneId === 'bastiao';
  m.defines = hub ? { PLAZA: 1 } : {};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, pick('uHalf', 'uFlick', 'uLight', 'uShadow', 'uSplat', 'uTile', 'uTime', 'uMist', 'uMistAmt', 'uGold', 'uSunAt', 'uHor'), own, { uPlaza: { value: new THREE.Vector3(...(hub ? [0, 0, 1] : [0, 150, 1.95])) } });
    s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vW;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\n vW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', /* glsl */`
      varying vec3 vW; uniform sampler2D uLight, uShadow, uSplat, uTile; uniform float uHalf, uFlick, uTime, uMistAmt; uniform vec3 uMist, uPlaza;
      uniform vec3 u_grassA, u_grassB, u_dirtA, u_dirtB, u_stoneA, u_stoneB, u_burn, u_ember, u_gold, u_blood, uGold, uSunAt, uHor;
      float hash1( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
      void main() {`)
      .replace('#include <map_fragment>', /* glsl */`
      vec2 zuv = vW.xz / ( 2.0 * uHalf ) + 0.5;
      vec4 W = texture2D( uSplat, zuv );
      vec4 T = texture2D( uTile, vW.xz / 6.0 );
      vec4 T2 = texture2D( uTile, vW.zx / 23.0 + 0.31 );
      float near = smoothstep( 90.0, 25.0, vViewPosition.z );
      // cinza e relva morta
      vec3 col = mix( u_grassA, u_grassB, clamp( 0.4 + ( T.g - 0.5 ) * 0.9 + ( T2.g - 0.5 ) * 0.6, 0.0, 1.0 ) );
      float polish = 0.0, vein = 0.0;
      // terra: borda recortada pelo ruído
      float dirt = smoothstep( 0.42, 0.58, W.g + ( T.g - 0.5 ) * 0.55 + ( T2.g - 0.5 ) * 0.35 );
      col = mix( col, mix( u_dirtA, u_dirtB, clamp( T.b * 0.95 + ( T2.g - 0.5 ) * 0.5, 0.0, 1.0 ) ), dirt );
      col = mix( col, u_blood * ( 0.5 + 0.8 * T.g ), smoothstep( 0.1, 0.75, W.a ) * 0.75 ); // chão sob os lírios
      // calçamento: pedras individuais somem na borda (peso x altura da pedra)
      float edge = W.r + ( T2.g - 0.5 ) * 0.16;
      float stone = smoothstep( 0.0, 0.14, edge - 0.72 - ( 1.0 - T.r ) * 0.16 ) ;
      float up = texture2D( uTile, vW.xz / 6.0 + vec2( 0.006, -0.009 ) ).r;
      vec3 sc = mix( u_stoneA, u_stoneB, T.r * T.r * 0.85 ) * ( 1.0 + ( T.r - up ) * 0.8 ) * ( 0.78 + 0.44 * T2.g );
      // kintsugi: rachaduras grossas remendadas com ouro
      vein = smoothstep( 0.62, 0.9, texture2D( uTile, vW.xz / 19.0 + 0.17 ).a ) * smoothstep( 0.46, 0.62, T2.g + 0.04 );
      polish = smoothstep( 0.25, 0.6, T.r );
      #ifndef PLAZA
      polish *= 0.4;
      #endif
      vec2 pc = ( vW.xz - uPlaza.xy ) / uPlaza.z; float inPl = 0.0;
      if ( dot( pc, pc ) < 210.0 ) { // o sol negro em ouro sobre lajes negras polidas: a praça da Chama e a arena
        float r = length( pc ), an = atan( pc.x, pc.y ) / 6.2831853;
        float ringW = 1.55, ri = floor( r / ringW ), n = floor( ri * 4.0 + 5.0 ), ap = ( an + 0.5 ) * n + ri * 0.37, ai = floor( ap );
        float fr = abs( fract( r / ringW ) - 0.5 ) * 2.0, fa = abs( fract( ap ) - 0.5 ) * 2.0, w1 = fwidth( r ), jw = 0.03 + w1 * 0.6;
        float joint = max( smoothstep( 1.0 - jw * 1.4, 1.0, fr ), smoothstep( 1.0 - jw * n / ( r * 3.6 + 0.1 ), 1.0, fa ) );
        float h = hash1( vec2( ri, mod( ai, n ) ) );
        vec3 slab = mix( vec3( 0.0065, 0.0055, 0.0068 ), vec3( 0.038, 0.033, 0.036 ), h * 0.8 ) * ( 0.75 + 0.45 * T.g );
        slab = mix( slab, vec3( 0.0035, 0.0028, 0.0035 ), smoothstep( 6.05, 5.95, r ) ); // o disco
        // coroa: 16 lâminas longas, 16 curtas, e chamas finas
        float k = abs( fract( an * 16.0 + 0.5 ) - 0.5 ) * 2.0, k2 = abs( fract( an * 16.0 ) - 0.5 ) * 2.0, arc = r * 6.2831853 / 32.0, e = 0.02 + w1;
        float odd = step( 0.5, fract( floor( an * 16.0 + 0.5 ) * 0.5 ) ), L = mix( 12.0, 10.2, odd );
        float d1 = k * arc - 0.5 * ( 1.0 - ( r - 6.9 ) / ( L - 6.9 ) ), d2 = k2 * arc - 0.24 * ( 1.0 - ( r - 6.9 ) / 1.9 );
        float g = smoothstep( e, -e, d1 ) * step( 6.9, r ) * step( r, L ); float core = smoothstep( e, -e, d1 + 0.17 ) * step( 7.3, r ) * step( r, L );
        g = max( g - core * 0.85, smoothstep( e, -e, d2 ) * step( 6.9, r ) * step( r, 8.8 ) );
        float eR = 0.02 + w1 * 0.8; g = max( g, smoothstep( eR, -eR, abs( r - 6.35 ) - 0.16 ) ); g = max( g, smoothstep( eR, -eR, abs( r - 6.75 ) - 0.04 ) );
        g = max( g, smoothstep( eR, -eR, abs( r - 12.75 ) - 0.1 ) ); g = max( g, smoothstep( eR, -eR, abs( r - 13.1 ) - 0.03 ) );
        vec2 m = vec2( ( fract( an * 32.0 ) - 0.5 ) * r * 0.19635, r - 12.3 ); g = max( g, smoothstep( eR, -eR, abs( m.x ) + abs( m.y ) - 0.16 ) ); // losangos
        g *= 0.62 + 0.38 * smoothstep( 0.25, 0.55, T.g + 0.12 * T.b ); // gasto pelos passos
        slab *= mix( 1.0, 0.3, joint );
        inPl = smoothstep( 0.35, -0.35, r - 13.9 + ( T2.g - 0.5 ) * 0.8 );
        sc = mix( sc, slab, inPl ); stone = max( stone, inPl ); polish = mix( polish, 1.0 - joint, inPl ); vein = mix( vein, max( g, vein * ( 1.0 - g ) * 0.8 ), inPl );
      }
      polish *= stone; vein *= stone; sc = mix( sc, u_gold * ( 0.7 + 0.5 * T.b ), vein ); col = mix( col, sc, stone );
      // queimado / fuligem, com rachaduras em brasa na arena
      float burn = smoothstep( 0.18, 0.62, W.b + ( T.g - 0.5 ) * 0.4 );
      float soot = burn * ( 1.0 - inPl * 0.9 );
      col = mix( col, u_burn * ( 0.55 + 1.1 * T.b ), soot * 0.9 ); polish *= 1.0 - soot; vein *= 1.0 - soot;
      float pulse = 0.65 + 0.35 * sin( uTime * 1.3 + T2.g * 14.0 );
      vec3 ember = u_ember * pow( texture2D( uTile, vW.xz / 15.0 ).a, 4.0 ) * burn * smoothstep( 0.54, 0.78, T2.g ) * pulse;
      vec2 sh = texture2D( uShadow, zuv, 0.4 ).rg;
      diffuseColor.rgb = col;`)
      .replace('#include <lights_fragment_end>', /* glsl */`#include <lights_fragment_end>
      // luar mascarado pela sombra projetada; céu mascarado pelo contato
      reflectedLight.directDiffuse *= mix( 1.0, sh.r, 0.8 );
      reflectedLight.indirectDiffuse *= sh.g;
      vec3 lm = texture2D( uLight, zuv ).rgb * uFlick;
      totalEmissiveRadiance += diffuseColor.rgb * lm * ( 0.82 + 0.4 * stone ) * mix( 1.0, sh.g, 0.7 ) + ember * 1.6;
      // pedra polida e veios: espelho comprido da coroa do sol negro e das velas
      if ( polish + vein > 0.02 ) {
        vec3 Vw = normalize( vW - cameraPosition ); vec3 Nw = normalize( vec3( ( T.g - 0.5 ) * 0.16 + ( T.r - 0.7 ) * 0.05, 1.0, ( T2.g - 0.5 ) * 0.12 ) ); vec3 Rw = reflect( Vw, Nw );
        vec2 h2 = normalize( Rw.xz + 1e-4 ); float az = max( dot( h2, normalize( uSunAt.xz ) ), 0.0 ); float gr = 1.0 - max( -Vw.y, 0.0 );
        float streak = pow( az, 38.0 ) * smoothstep( 0.8, 0.12, abs( Rw.y - uSunAt.y ) ) + 0.12 * pow( az, 5.0 ); float fres = 0.12 + 0.88 * gr * gr * gr;
        vec3 refl = uGold * streak * 0.7 + uHor * 0.22 * gr;
        totalEmissiveRadiance += refl * fres * polish * mix( 0.45, 1.0, sh.r ) * sh.g + ( u_gold * ( 0.04 + 0.7 * streak ) + uGold * lm * 0.09 ) * vein * sh.g;
      }`);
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
