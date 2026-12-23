// Efeitos de ambiente: halos, chamas, véu dos portais, partículas, névoa rasteira e fachos de luar.
// Tudo em shader com poucas instâncias; cada classe de efeito é 1 draw call.
import * as THREE from 'three';
import { U, pick } from './uniforms.js';
import { GRID_UV } from './textures.js';
import { cur } from './moods.js';
import { makeRng } from '../../shared/util.js';

const quadGeo = (attrs, n) => { const g = new THREE.InstancedBufferGeometry(), b = new THREE.PlaneGeometry(1, 1); g.index = b.index; g.setAttribute('position', b.attributes.position); g.setAttribute('uv', b.attributes.uv); for (const [k, a, s] of attrs) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(a), s)); g.instanceCount = n; return g; };
const ADD = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation };
const OUT = '\n#include <colorspace_fragment>\n';
// luzes suaves aditivas: na rota direta (sem pós) a soma acontece já em sRGB e ficaria forte demais; uAdd compensa
const SOFT = 'gl_FragColor.rgb *= uAdd;' + OUT, soften = (m) => { m.material.uniforms.uAdd = FX.uAdd; m.onBeforeRender = (r) => { FX.uAdd.value = r.getRenderTarget() ? 1 : 0.42; }; return m; };
const mk = (geo, o, order = 8) => { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial(o)); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = order; return m; };
const FOGF = 'exp( -uDens * uDens * z * z )';
export const FX = { uDens: { value: 0.01 }, uAdd: { value: 1 } };

/** halos: [{x,y,z,c:Color,s,flick}] */
export function createHalos(list) {
  if (!list.length) return null;
  const P = [], C = []; for (const h of list) { P.push(h.x, h.y, h.z, h.s); C.push(h.c.r, h.c.g, h.c.b, h.flick); }
  return soften(mk(quadGeo([['aP', P, 4], ['aC', C, 4]], list.length), { ...ADD, uniforms: { ...pick('uTime'), uDens: FX.uDens },
    vertexShader: `attribute vec4 aP, aC; varying vec2 vU; varying vec3 vC; uniform float uTime, uDens;
      void main(){ vU = uv - 0.5; vec4 m = viewMatrix * vec4( aP.xyz, 1.0 ); float z = -m.z;
        float fl = 1.0 + aC.a * ( 0.10 * sin( uTime * 9.0 + aP.x * 3.0 ) + 0.07 * sin( uTime * 23.0 + aP.z ) ) + ( 1.0 - aC.a ) * 0.16 * sin( uTime * 1.4 + aP.x + aP.z );
        float s = aP.w * fl * ( 1.0 + z * 0.012 ); m.z += min( 0.35, z * 0.3 ); m.xy += position.xy * s * 2.0;
        vC = aC.rgb * mix( ${FOGF}, 1.0, 0.16 ) * smoothstep( 1.5, 8.0, z ) * smoothstep( 150.0, 90.0, z ) * fl; gl_Position = z > 150.0 ? vec4( 0.0, 0.0, -2.0, 1.0 ) : projectionMatrix * m; }`,
    fragmentShader: `uniform float uAdd; varying vec2 vU; varying vec3 vC; void main(){ float d = length( vU ) * 2.0; if ( d > 1.0 ) discard; float q = 1.0 - d; float a = q * q * 0.22 + pow( q, 7.0 ) * 0.75; gl_FragColor = vec4( vC * a, 1.0 ); ${SOFT} }` }, 9));
}

/** chamas: [{x,y,z,w,h,seed,k}]  k = 1 Chama Cinzenta (núcleo pálido), 0 = fogo comum */
export function createFlames(list) {
  if (!list.length) return null;
  const P = [], S = []; for (const f of list) { P.push(f.x, f.y, f.z, f.seed); S.push(f.w, f.h, f.k || 0); }
  return soften(mk(quadGeo([['aP', P, 4], ['aS', S, 3]], list.length), { ...ADD, side: THREE.DoubleSide, uniforms: { ...pick('uTime', 'uTile', 'uFlick'), uDens: FX.uDens },
    vertexShader: `attribute vec4 aP; attribute vec3 aS; varying vec2 vU; varying vec2 vK; varying float vF; uniform float uDens;
      void main(){ vU = uv; vK = vec2( aP.w, aS.z ); vec3 r = normalize( vec3( viewMatrix[0][0], 0.0, viewMatrix[2][0] ) ); vec3 p = aP.xyz + r * position.x * aS.x + vec3( 0.0, ( position.y + 0.5 ) * aS.y, 0.0 );
        vec3 f = vec3( r.z, 0.0, -r.x ); p += f * ( fract( aP.w * 7.7 ) - 0.5 ) * aS.x * 0.35; vec4 m = viewMatrix * vec4( p, 1.0 ); float z = -m.z; vF = mix( ${FOGF}, 1.0, 0.25 ); gl_Position = projectionMatrix * m; }`,
    fragmentShader: `uniform float uAdd; varying vec2 vU; varying vec2 vK; varying float vF; uniform sampler2D uTile; uniform float uTime, uFlick;
      void main(){ float y = vU.y, x = ( vU.x - 0.5 ) * 2.0; float t = uTime * 0.42 + vK.x * 3.1;
        float n = texture2D( uTile, vec2( vU.x * 0.16 + vK.x, y * 0.13 - t * 0.55 ) ).g; float n2 = texture2D( uTile, vec2( vU.x * 0.34 - vK.x, y * 0.24 - t * 1.05 ) ).g;
        x += ( n - 0.5 ) * 1.5 * y + ( n2 - 0.5 ) * 0.6 * y; float w = mix( 0.62, 0.05, pow( y, 0.85 ) ) * smoothstep( -0.05, 0.16, y );
        float body = 1.0 - abs( x ) / max( w, 0.001 ); float tear = ( n * 0.44 + n2 * 0.44 ) + 0.17 - y * 0.66; float f = clamp( min( body * 1.3, tear * 3.2 + body * 0.5 ), 0.0, 1.0 ) * smoothstep( 1.0, 0.7, y );
        if ( f < 0.01 ) discard;
        vec3 c = mix( vec3( 0.75, 0.09, 0.012 ), vec3( 1.0, 0.36, 0.05 ), smoothstep( 0.05, 0.4, f ) ); c = mix( c, vec3( 1.0, 0.72, 0.28 ), smoothstep( 0.35, 0.75, f ) ); c = mix( c, mix( vec3( 1.0, 0.9, 0.6 ), vec3( 0.86, 0.92, 1.0 ), vK.y ), smoothstep( 0.62, 1.0, f ) );
        gl_FragColor = vec4( c * smoothstep( 0.0, 0.3, f ) * ( 0.8 + 0.45 * f ) * vF * pow( uAdd, 0.85 ), 1.0 ); ${OUT} }` }, 10));
}

/** coluna de luz e fuligem luminosa sobre a Chama */
export function createPillar(x, y, z, h, w, color) {
  const g = new THREE.CylinderGeometry(w * 1.5, w, h, 20, 1, true).translate(x, y + h / 2, z);
  return soften(mk(g, { ...ADD, side: THREE.DoubleSide, uniforms: { ...pick('uTime', 'uTile', 'uFlick'), uC: { value: new THREE.Color(color) }, uO: { value: new THREE.Vector3(x, y, z) } },
    vertexShader: 'varying vec2 vU; varying vec3 vN, vV; void main(){ vU = uv; vN = normalize( normal ); vec4 w = vec4( position, 1.0 ); vV = cameraPosition - w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uAdd; varying vec2 vU; varying vec3 vN, vV; uniform vec3 uC; uniform float uTime, uFlick; uniform sampler2D uTile;
      void main(){ float e = abs( dot( normalize( vV.xz ), vN.xz ) ); float n = texture2D( uTile, vec2( vU.x * 0.6 + uTime * 0.006, vU.y * 0.35 - uTime * 0.035 ) ).g;
        float a = e * e * e * pow( 1.0 - vU.y, 1.7 ) * smoothstep( 0.0, 0.05, vU.y ) * ( 0.35 + n ); gl_FragColor = vec4( uC * a * uFlick, 1.0 ); ${SOFT} }` }, 7));
}

/** véu do portal: [{x,y,z,rot,w,h}] */
export function createPortals(list) {
  if (!list.length) return null;
  const P = [], S = []; for (const p of list) { P.push(p.x, p.y, p.z, p.rot); S.push(p.w, p.h); }
  return mk(quadGeo([['aP', P, 4], ['aS', S, 2]], list.length), { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, uniforms: { ...pick('uTime', 'uTile'), uDens: FX.uDens },
    vertexShader: `attribute vec4 aP; attribute vec2 aS; varying vec2 vU; varying float vF; uniform float uDens; void main(){ vU = uv; float c = cos( aP.w ), s = sin( aP.w ); vec2 q = position.xy * aS + vec2( 0.0, aS.y * 0.5 ); vec4 m = viewMatrix * vec4( aP.xyz + vec3( q.x * c, q.y, -q.x * s ), 1.0 ); float z = -m.z; vF = mix( ${FOGF}, 1.0, 0.3 ); gl_Position = projectionMatrix * m; }`,
    fragmentShader: `varying vec2 vU; varying float vF; uniform sampler2D uTile; uniform float uTime;
      void main(){ vec2 p = ( vU - vec2( 0.5, 0.46 ) ) * vec2( 1.0, 1.32 ); vec2 q = abs( vU - 0.5 ) * 2.0;
        float arch = vU.y < 0.56 ? q.x : length( vec2( q.x, ( vU.y - 0.56 ) / 0.44 ) ); if ( arch > 1.0 ) discard;
        float r = length( p ) * 2.0, a = atan( p.y, p.x ); float tw = a / 6.2831853 + 0.55 / ( r + 0.35 ) - uTime * 0.045;
        float n = texture2D( uTile, vec2( tw * 2.0, r * 0.22 - uTime * 0.03 ) ).g, n2 = texture2D( uTile, vec2( tw * 3.0 + 0.4, r * 0.4 + uTime * 0.05 ) ).g;
        float s = smoothstep( 0.42, 0.78, n * 0.62 + n2 * 0.46 ); float edge = smoothstep( 0.62, 1.0, arch + ( n2 - 0.5 ) * 0.2 );
        vec3 c = mix( vec3( 0.004, 0.05, 0.085 ), vec3( 0.03, 0.42, 0.5 ), s ); c += vec3( 0.5, 1.0, 0.96 ) * pow( s, 3.0 ) * 0.75; c += vec3( 0.12, 0.85, 0.9 ) * edge * ( 0.8 + 0.5 * n ); c += vec3( 0.35, 0.9, 1.0 ) * exp( -r * 5.5 ) * 0.65;
        gl_FragColor = vec4( c * vF, 0.86 ); ${OUT} }` }, 7);
}

/** partículas de ambiente numa caixa que acompanha a câmera */
export function createParticles(n) {
  const rng = makeRng(31), a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = rng();
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aR', new THREE.BufferAttribute(a, 4));
  const u = { ...pick('uTime', 'uPix', 'uHeight', 'uHalf'), uDens: FX.uDens, uHN: { value: 2 }, uBox: { value: new THREE.Vector3(38, 13, 38) }, uC: { value: new THREE.Vector3() }, uA: { value: cur.ash }, uB: { value: cur.ash2 }, uK: { value: new THREE.Vector4() }, uSz: { value: 0.05 }, uT2: { value: 0 } };
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: u,
    vertexShader: `attribute vec4 aR; varying vec3 vC; varying float vS; uniform float uTime, uPix, uDens, uSz, uT2, uHalf; uniform vec3 uBox, uC, uA, uB; uniform vec4 uK; ${GRID_UV}
      void main(){ vec3 o = aR.xyz * uBox; float ff = uK.y * step( aR.w, 0.55 ); float sp = 0.5 + aR.w; // ff = vaga-lume
        o.y += uT2 * sp * ( 1.0 - ff ); o.x += sin( uTime * 0.5 * sp + aR.y * 40.0 ) * ( 0.7 + ff * 1.6 ) + uTime * 0.22; o.z += cos( uTime * 0.43 * sp + aR.x * 40.0 ) * ( 0.7 + ff * 1.6 ); o.y += sin( uTime * 0.8 * sp + aR.z * 30.0 ) * ( 0.25 + ff * 0.4 );
        vec3 p = o + uBox * floor( ( uC - o ) / uBox + 0.5 ); 
        if ( ff > 0.5 ) p.y = groundInfo( p.xz ).x + 0.35 + aR.z * 2.4 + sin( uTime * 0.8 * sp + aR.z * 30.0 ) * 0.5;
        vec4 mv = viewMatrix * vec4( p, 1.0 ); float z = -mv.z; float bl = ff > 0.5 ? smoothstep( 0.1, 0.8, sin( uTime * ( 0.8 + aR.y ) + aR.x * 50.0 ) ) : 0.45 + 0.55 * sin( uTime * ( 2.0 + aR.y * 4.0 ) + aR.x * 50.0 ) * 0.6;
        vC = mix( uB, uA, ff > 0.5 ? 1.0 : step( 0.45, aR.w ) ) * bl * ${FOGF} * smoothstep( 0.6, 2.4, z ) * uK.x * smoothstep( uBox.x * 0.5, uBox.x * 0.36, length( p.xz - uC.xz ) ) * ( ff > 0.5 ? 1.5 : 0.8 );
        vS = 1.0; gl_PointSize = clamp( ( uSz * ( 0.6 + aR.x ) * ( 1.0 + ff * 2.6 ) ) * uPix / z, 1.5, 40.0 ); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec3 vC; void main(){ float d = length( gl_PointCoord - 0.5 ) * 2.0; float a = smoothstep( 1.0, 0.0, d ); a = a * a * 0.6 + smoothstep( 0.45, 0.2, d ); gl_FragColor = vec4( vC * a, 1.0 ); ${OUT} }` }));
  m.name = 'particulas'; m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = 11;
  return { mesh: m, u, update(dt, cam, dir) { u.uT2.value += dt * cur.rise; u.uSz.value = cur.pSize; u.uK.value.set(cur.pAmt, cur.firefly, 0, 0); const e = cam.matrixWorld.elements; u.uC.value.set(e[12] + dir.x * 15, e[13] + 2, e[14] + dir.z * 15); } };
}

/** névoa rasteira: grandes nuvens baixas que enrolam em volta da câmera */
export function createMist(n) {
  const rng = makeRng(71), a = []; for (let i = 0; i < n * 4; i++) a.push(rng());
  const u = { ...pick('uTime', 'uTile', 'uHeight', 'uHalf', 'uMist', 'uMistAmt'), uDens: FX.uDens, uHN: { value: 2 }, uC: { value: new THREE.Vector2() }, uSize: { value: 76 } };
  const m = mk(quadGeo([['aR', a, 4]], n), { transparent: true, depthWrite: false, uniforms: u,
    vertexShader: `attribute vec4 aR; varying vec2 vU; varying float vA, vG; varying vec2 vO; uniform float uTime, uSize, uDens, uHalf; uniform vec2 uC; ${GRID_UV}
      void main(){ vU = uv; vec2 o = aR.xy * uSize + vec2( uTime * ( 0.25 + aR.z * 0.4 ), uTime * 0.12 ); vec2 p = o + uSize * floor( ( uC - o ) / uSize + 0.5 ); float g = groundInfo( p ).x; float w = 11.0 + aR.z * 11.0, h = 2.6 + aR.w * 2.6;
        vec4 m = viewMatrix * vec4( p.x, g + h * 0.32, p.y, 1.0 ); float z = -m.z; vec3 up = ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz; m.x += position.x * w; m.xyz += up * position.y * h; 
        vG = 0.0; vA = smoothstep( 5.0, 16.0, z ) * smoothstep( uSize * 0.5, uSize * 0.32, length( p - uC ) ); vO = aR.zw * 7.0; gl_Position = vA <= 0.0 ? vec4( 0.0, 0.0, -2.0, 1.0 ) : projectionMatrix * m; }`,
    fragmentShader: `varying vec2 vU; varying float vA; varying vec2 vO; uniform vec3 uMist; uniform float uTime, uMistAmt; uniform sampler2D uTile;
      void main(){ vec2 p = ( vU - 0.5 ) * 2.0; float d = 1.0 - dot( p, p ); if ( d < 0.0 ) discard; float n = texture2D( uTile, vU * vec2( 0.34, 0.12 ) + vO + vec2( uTime * 0.006, 0.0 ) ).g; float a = d * d * smoothstep( 0.25, 0.8, n ) * vA * uMistAmt * 0.36; gl_FragColor = vec4( uMist, a ); ${OUT} }` }, 7);
  m.name = 'nevoa';
  return { mesh: m, u, update(cam, dir) { const e = cam.matrixWorld.elements; u.uC.value.set(e[12] + dir.x * 26, e[14] + dir.z * 26); } };
}

/** fachos de luar */
export function createRays(n, dirU) {
  const rng = makeRng(171), a = []; for (let i = 0; i < n * 4; i++) a.push(rng());
  const u = { ...pick('uTime', 'uTile', 'uHeight', 'uHalf', 'uMoonCol'), uDens: FX.uDens, uHN: { value: 2 }, uC: { value: new THREE.Vector2() }, uSize: { value: 84 }, uDir: dirU, uAmt: { value: 0 } };
  const m = soften(mk(quadGeo([['aR', a, 4]], n), { ...ADD, side: THREE.DoubleSide, uniforms: u,
    vertexShader: `attribute vec4 aR; varying vec2 vU; varying float vA; varying float vS; uniform float uSize, uDens, uHalf, uTime; uniform vec2 uC; uniform vec3 uDir; ${GRID_UV}
      void main(){ vU = uv; vec2 p = aR.xy * uSize; p += uSize * floor( ( uC - p ) / uSize + 0.5 ); vec3 b = vec3( p.x, groundInfo( p ).x - 0.5, p.y ); float w = 1.1 + aR.z * 3.4, h = 24.0; vec3 mid = b + uDir * h * 0.5; vec3 side = normalize( cross( uDir, cameraPosition - mid ) );
        vec3 q = b + uDir * ( position.y + 0.5 ) * h + side * position.x * w * ( 1.0 + 0.5 * ( 0.5 - position.y ) ); vec4 mv = viewMatrix * vec4( q, 1.0 ); float z = -( viewMatrix * vec4( mid, 1.0 ) ).z;
        vA = smoothstep( 6.0, 20.0, -mv.z ) * smoothstep( uSize * 0.5, uSize * 0.3, length( p - uC ) ) * ( 0.55 + 0.45 * sin( uTime * 0.25 + aR.w * 30.0 ) ); vS = aR.w; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uAdd; varying vec2 vU; varying float vA, vS; uniform vec3 uMoonCol; uniform float uTime, uAmt; uniform sampler2D uTile; void main(){ float e = 1.0 - abs( vU.x - 0.5 ) * 2.0; float n = texture2D( uTile, vec2( vU.x * 0.22 + vS + uTime * 0.002, vS ) ).g; float a = e * e * smoothstep( 0.3, 0.75, n ) * smoothstep( 1.0, 0.45, vU.y ) * smoothstep( 0.0, 0.16, vU.y ) * vA * uAmt; gl_FragColor = vec4( uMoonCol * a * 0.15, 1.0 ); ${SOFT} }` }, 8));
  m.name = 'fachos';
  return { mesh: m, u, update(cam, dir) { const e = cam.matrixWorld.elements; u.uC.value.set(e[12] + dir.x * 32, e[14] + dir.z * 32); u.uAmt.value = cur.ray; } };
}

/** fumaça das chaminés e fogueiras: fontes [{x,y,z,s,w}] (s = tamanho, w = quão quente é a base) */
export function createSmoke(src) {
  if (!src.length) return null;
  const P = [], R = [], K = 7; for (const s of src) for (let i = 0; i < K; i++) { P.push(s.x, s.y, s.z, s.s); R.push((i + (s.x * 7.7 % 1)) / K, s.w || 0); }
  return mk(quadGeo([['aP', P, 4], ['aR', R, 2]], src.length * K), { transparent: true, depthWrite: false, uniforms: { ...pick('uTime', 'uTile', 'uSkyCol', 'uWind'), uDens: FX.uDens },
    vertexShader: `attribute vec4 aP; attribute vec2 aR; varying vec2 vU; varying float vA, vT, vR, vW; uniform float uTime, uDens, uWind;
      void main(){ vU = uv; float t = fract( uTime * 0.055 + aR.x ); vT = t; vR = aR.x * 17.0; vW = aR.y; vec3 p = aP.xyz + vec3( ( t * t * 3.6 + sin( uTime * 0.4 + aR.x * 20.0 ) * 0.3 * t ) * uWind, t * 7.5, t * 1.4 ) * aP.w;
        float s = ( 0.55 + t * 2.7 ) * aP.w; vec4 m = viewMatrix * vec4( p, 1.0 ); float z = -m.z; m.xy += position.xy * s * 1.6; vA = smoothstep( 0.0, 0.12, t ) * ( 1.0 - t ) * ${FOGF}; gl_Position = projectionMatrix * m; }`,
    fragmentShader: `varying vec2 vU; varying float vA, vT, vR, vW; uniform sampler2D uTile; uniform vec3 uSkyCol; void main(){ vec2 p = ( vU - 0.5 ) * 2.0; float d = 1.0 - dot( p, p ); if ( d < 0.0 ) discard; float n = texture2D( uTile, vU * 0.17 + vR ).g; float a = d * smoothstep( 0.22, 0.75, n * 0.8 + d * 0.3 ) * vA * 0.42;
      vec3 c = uSkyCol * 0.16 * ( 0.6 + n ) + vec3( 0.5, 0.16, 0.04 ) * vW * pow( 1.0 - vT, 5.0 ); gl_FragColor = vec4( c, a ); ${OUT} }` }, 7);
}

/** corvos em voo largo: planam em círculos em volta da câmera, um triângulo por asa */
export function createBirds(n, y) {
  const rng = makeRng(404), g = new THREE.InstancedBufferGeometry(), a = [];
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.42, 0, 0, -0.38, 1, 0, -0.12, 0, 0, 0.42, -1, 0, -0.12, 0, 0, -0.38, 0.05, 0, -0.3, -0.05, 0, -0.3, 0, 0, -0.75], 3));
  for (let i = 0; i < n; i++) a.push(rng(), rng(), rng(), rng()); g.setAttribute('aR', new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); g.instanceCount = n;
  const m = mk(g, { side: THREE.DoubleSide, uniforms: { ...pick('uTime', 'uHeight', 'uHalf'), uDens: FX.uDens, uHN: { value: 2 }, uC: { value: new THREE.Vector2() }, uY: { value: y }, uF: { value: cur.fog } },
    vertexShader: `attribute vec4 aR; varying float vF; uniform float uTime, uY, uDens, uHalf; uniform vec2 uC;
      void main(){ vec2 c = aR.xy * 120.0; c += 120.0 * floor( ( uC - c ) / 120.0 + 0.5 ); float R = 7.0 + aR.z * 12.0, dirn = aR.w > 0.5 ? 1.0 : -1.0, a = dirn * uTime * ( 0.34 + aR.w * 0.2 ) + aR.x * 6.283;
        vec3 p = vec3( c.x + cos( a ) * R, uY + aR.z * 8.0 + sin( uTime * 0.6 + aR.x * 9.0 ) * 1.4, c.y + sin( a ) * R ); vec2 f = vec2( -sin( a ), cos( a ) ) * dirn; float beat = smoothstep( -0.2, 0.5, sin( uTime * 0.7 + aR.y * 20.0 ) ); float w = sin( uTime * 11.0 + aR.y * 30.0 ) * 0.75 * beat + 0.18;
        vec3 q = position * ( 0.75 + aR.w * 0.35 ); q.y = abs( position.x ) * w * 0.8 - q.x * dirn * 0.35; vec3 o = vec3( f.x * q.z + f.y * q.x, q.y, f.y * q.z - f.x * q.x );
        vec4 mv = viewMatrix * vec4( p + o, 1.0 ); float z = mv.z; vF = ${FOGF}; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying float vF; uniform vec3 uF; void main(){ gl_FragColor = vec4( mix( uF, vec3( 0.006, 0.007, 0.012 ), max( vF, 0.35 ) ), 1.0 ); ${OUT} }` }, 3);
  m.name = 'corvos'; return { mesh: m, u: m.material.uniforms, update(cam) { const e = cam.matrixWorld.elements; m.material.uniforms.uC.value.set(e[12], e[14]); } };
}
